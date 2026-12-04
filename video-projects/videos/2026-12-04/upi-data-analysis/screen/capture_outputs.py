"""Run every UPI demo for real in a scratch copy of ../demo (shown as ~/upi) and save what the terminal shows.

usage: python3 capture_outputs.py   ->  outputs.json  {key: {cmd, out}}
Nothing on screen is typed by hand; numbers come from data/upi_monthly.csv (NPCI, pulled 2026-12-04).
"""
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEMO = HERE.parent / "demo"
STEPS = [
    ("head", "head -4 data/upi_monthly.csv"),
    ("tail", "tail -3 data/upi_monthly.csv"),
    ("rows", "wc -l data/upi_monthly.csv"),
    ("upi", "uv run upi.py"),
    ("chart", "uv run chart.py"),
    ("per_day", "uv run per_day.py"),
    ("pandas", "uv run upi_pandas.py"),
    ("versions", "uv run python --version && uv run --with pandas --with matplotlib python -c \"import pandas, matplotlib; print('pandas', pandas.__version__, '| matplotlib', matplotlib.__version__)\""),
]


def main() -> None:
    work = Path(tempfile.mkdtemp(prefix="upi-")) / "upi"
    shutil.copytree(DEMO, work, ignore=shutil.ignore_patterns("upi_chart.png", "__pycache__"))
    env = dict(os.environ, NO_COLOR="1", COLUMNS="100", UV_NO_PROGRESS="1")
    out = {}
    for key, cmd in STEPS:
        r = subprocess.run(cmd, shell=True, cwd=work, env=env, capture_output=True, text=True,
                           executable="/bin/bash")
        text = (r.stdout + r.stderr).strip()
        text = "\n".join(l for l in text.splitlines() if not l.startswith(("Installed ", "Resolved ", "Prepared ", "warning:")))
        out[key] = {"cmd": cmd, "out": text, "rc": r.returncode}
        print(f"$ {cmd}\n{text}\n")
    shutil.copy(work / "upi_chart.png", HERE / "upi_chart.png")
    (HERE / "outputs.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
