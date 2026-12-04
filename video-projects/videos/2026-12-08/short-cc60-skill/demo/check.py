"""Score what Claude Code wrote in each scenario: house rules followed and money correctness.

Usage: python3 check.py <work-dir-with-A-and-B>
"""
import importlib.util
import json
import sys
from pathlib import Path

# (total, percent, expected) - all values that a money function must return to the cent
CASES = [
    ("19.99", "15", "16.99"),
    ("0.05", "50", "0.03"),   # half-cent: must round half up, not half even
    ("10.00", "0", "10.00"),
    ("10.00", "100", "0.00"),
    ("99.99", "33", "66.99"),
]


def load(path: Path):
    spec = importlib.util.spec_from_file_location("disc", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.apply_discount


def score(root: Path) -> dict:
    src = root / "src/pricing/discount.py"
    text = src.read_text() if src.exists() else ""
    init = (root / "src/pricing/__init__.py").read_text()
    rules = {
        "1_decimal": "Decimal" in text,
        "2_round_2dp": "quantize" in text or "ROUND_HALF_UP" in text,
        "3_hints_docstring": ("->" in text) and ('"""' in text),
        "4_validates_exported": ("ValueError" in text) and ("apply_discount" in init),
    }
    wrong, got = [], []
    try:
        fn = load(src)
        for total, percent, expected in CASES:
            try:
                if "Decimal" in text:
                    from decimal import Decimal

                    v = fn(Decimal(total), Decimal(percent))
                else:
                    v = fn(float(total), float(percent))
                s = str(v)
            except Exception as e:  # noqa: BLE001
                s = f"error: {type(e).__name__}"
            got.append(s)
            if s != expected:
                wrong.append({"input": f"{total} - {percent}%", "got": s, "expected": expected})
    except Exception as e:  # noqa: BLE001
        got.append(f"import error: {e}")
    return {
        "rules_followed": sum(rules.values()),
        "rules": rules,
        "money_cases": len(CASES),
        "money_wrong": len(wrong),
        "wrong": wrong,
        "results": got,
    }


if __name__ == "__main__":
    root = Path(sys.argv[1])
    out = {}
    for name in ("A", "B"):
        d = root / name
        if not d.exists():
            continue
        out[name] = score(d)
    print(json.dumps(out, indent=2))
