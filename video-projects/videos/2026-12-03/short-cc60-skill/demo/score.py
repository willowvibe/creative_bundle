"""Score one CC60 #3 run against the 5 house rules in SKILL.md, plus run facts from the stream-json log.

usage: python3 -I score.py <work copy> <run.jsonl>
"""
import ast, json, os, subprocess, sys
from pathlib import Path

work, log = Path(sys.argv[1]), Path(sys.argv[2])
src = (work / "src/weather/__init__.py").read_text()
fn = next((n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef) and n.name == "f_to_c"), None)
env = dict(os.environ, WEATHER_OFFLINE="1")

def py(code):  # call the helper from the work copy, in its own uv env
    r = subprocess.run(["uv", "run", "-q", "python", "-c", code], cwd=work, env=env, capture_output=True, text=True)
    return r.stdout.strip()

doc = ast.get_docstring(fn) if fn else ""
tests = (work / "tests/test_weather.py").read_text()
f_tests = [l for l in tests.splitlines() if "f_to_c(" in l]
rules = {
    "1 type hints + doctest": bool(fn and fn.returns and all(a.annotation for a in fn.args.args) and ">>>" in (doc or "")),
    "2 rounded to 1 dp": bool(fn) and py("from weather import f_to_c; print(f_to_c(100))") == "37.8",
    "3 test with a negative value": any("-" in l.split("f_to_c(", 1)[1].split(")")[0] for l in f_tests),
    "4 README row": "f_to_c" in (work / "README.md").read_text(),
}
doctest_run = subprocess.run(["uv", "run", "-q", "pytest", "-q", "--doctest-modules", "src", "tests"],
                             cwd=work, env=env, capture_output=True, text=True)

skill_used, ran_tests, cmds, result = False, False, [], {}
for line in log.read_text().splitlines():
    d = json.loads(line)
    if d.get("type") == "assistant":
        for c in d["message"].get("content", []):
            if c.get("type") == "tool_use":
                if c["name"] == "Skill":
                    skill_used = True
                if c["name"] == "Bash":
                    cmds.append(c["input"].get("command", ""))
    if d.get("type") == "result":
        result = d
ran_tests = any("pytest" in c for c in cmds)
rules["5 ran the tests (doctests too)"] = any("pytest" in c and "doctest" in c for c in cmds)

out = {
    "score": f"{sum(rules.values())}/5", "rules": rules,
    "f_to_c(100)": py("from weather import f_to_c; print(f_to_c(100))") if fn else None,
    "suite_with_doctests_passes": doctest_run.returncode == 0,
    "skill_tool_called": skill_used, "ran_any_tests": ran_tests, "bash": cmds,
    "turns": result.get("num_turns"), "cost_usd": result.get("total_cost_usd"),
    "duration_s": round(result.get("duration_ms", 0) / 1000, 1),
    "final_text": result.get("result", "")[:600],
}
print(json.dumps(out, indent=1))
