"""Count functions and how many have a docstring, across shop/*.py. Prints JSON."""
import ast, json, sys
from pathlib import Path
root = Path(sys.argv[1]) / "shop"
fns = docs = 0
per = {}
for f in sorted(root.glob("*.py")):
    if f.name == "__init__.py":
        continue
    tree = ast.parse(f.read_text())
    fs = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
    d = sum(1 for n in fs if ast.get_docstring(n))
    fns += len(fs); docs += d; per[f.stem] = [d, len(fs)]
print(json.dumps({"functions": fns, "with_docstring": docs, "per_file": per}))
