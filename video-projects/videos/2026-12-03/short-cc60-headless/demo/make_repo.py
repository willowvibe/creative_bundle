"""Build the demo repo: 20 small, working Python modules (a tiny shop toolkit) with NO docstrings, plus tests.

usage: python make_repo.py <dir>
"""
import subprocess, sys, textwrap
from pathlib import Path

MODULES = {
    "money": "def to_paise(rupees):\n    return round(rupees * 100)\n\ndef from_paise(paise):\n    return paise / 100\n",
    "tax": "def gst(amount, rate=0.18):\n    return round(amount * rate, 2)\n\ndef with_gst(amount, rate=0.18):\n    return round(amount + gst(amount, rate), 2)\n",
    "discount": "def percent_off(total, pct):\n    return round(total * (1 - pct / 100), 2)\n\ndef flat_off(total, off):\n    return max(0.0, round(total - off, 2))\n",
    "cart": "def subtotal(items):\n    return round(sum(p * q for p, q in items), 2)\n\ndef count(items):\n    return sum(q for _, q in items)\n",
    "shipping": "def fee(weight_kg, express=False):\n    base = 40 if weight_kg <= 1 else 40 + 20 * (weight_kg - 1)\n    return base * (2 if express else 1)\n",
    "coupons": "def is_valid(code, valid):\n    return code.strip().upper() in valid\n\ndef normalise(code):\n    return code.strip().upper()\n",
    "stock": "def available(stock, sku, qty):\n    return stock.get(sku, 0) >= qty\n\ndef reserve(stock, sku, qty):\n    stock[sku] = stock.get(sku, 0) - qty\n    return stock[sku]\n",
    "orders": "def order_id(n):\n    return f\"ORD-{n:06d}\"\n\ndef parse_id(oid):\n    return int(oid.split('-')[1])\n",
    "invoice": "def line(name, qty, price):\n    return f\"{name:<20}{qty:>3} x {price:>8.2f}\"\n\ndef total_line(total):\n    return f\"{'TOTAL':<26}{total:>8.2f}\"\n",
    "phone": "def clean(number):\n    digits = ''.join(c for c in number if c.isdigit())\n    return digits[-10:]\n\ndef is_mobile(number):\n    return len(clean(number)) == 10 and clean(number)[0] in '6789'\n",
    "pincode": "def is_valid(pin):\n    return len(pin) == 6 and pin.isdigit() and pin[0] != '0'\n\ndef region(pin):\n    return int(pin[0])\n",
    "slug": "def slugify(text):\n    out = ''.join(c.lower() if c.isalnum() else '-' for c in text)\n    return '-'.join(p for p in out.split('-') if p)\n",
    "dates": "from datetime import date, timedelta\n\ndef delivery_date(order_day, days):\n    return order_day + timedelta(days=days)\n\ndef is_weekend(d):\n    return d.weekday() >= 5\n",
    "ratings": "def average(stars):\n    return round(sum(stars) / len(stars), 1) if stars else 0.0\n\ndef histogram(stars):\n    return {s: stars.count(s) for s in range(1, 6)}\n",
    "search": "def matches(query, name):\n    return query.lower() in name.lower()\n\ndef filter_names(query, names):\n    return [n for n in names if matches(query, n)]\n",
    "loyalty": "def points(amount):\n    return int(amount // 100)\n\ndef redeem(points_have, points_use):\n    return max(0, points_have - points_use)\n",
    "refunds": "def refundable(days_since, limit=7):\n    return days_since <= limit\n\ndef refund_amount(paid, restocking=0.1):\n    return round(paid * (1 - restocking), 2)\n",
    "emails": "def mask(email):\n    name, _, domain = email.partition('@')\n    return name[:2] + '***@' + domain\n",
    "sizes": "SIZES = ['XS', 'S', 'M', 'L', 'XL']\n\ndef next_size(size):\n    i = SIZES.index(size)\n    return SIZES[min(i + 1, len(SIZES) - 1)]\n",
    "report": "def daily_total(orders):\n    return round(sum(o['total'] for o in orders), 2)\n\ndef best_seller(orders):\n    names = [o['item'] for o in orders]\n    return max(set(names), key=names.count) if names else None\n",
}

def main(root: Path) -> None:
    src = root / "shop"; tests = root / "tests"
    src.mkdir(parents=True); tests.mkdir()
    (src / "__init__.py").write_text("")
    for name, body in MODULES.items():
        (src / f"{name}.py").write_text(body)
    (tests / "test_smoke.py").write_text(textwrap.dedent("""
        from shop import money, tax, discount, cart, slug, phone
        def test_smoke():
            assert money.to_paise(19.99) == 1999
            assert tax.with_gst(100) == 118.0
            assert discount.percent_off(200, 10) == 180.0
            assert cart.subtotal([(10, 2), (5, 1)]) == 25.0
            assert slug.slugify("Hello, World!") == "hello-world"
            assert phone.is_mobile("+91 98765 43210")
    """))
    for c in (["git", "init", "-q", "-b", "main"], ["git", "add", "-A"],
              ["git", "-c", "user.name=Demo", "-c", "user.email=demo@example.invalid", "commit", "-qm", "Shop toolkit"]):
        subprocess.run(c, cwd=root, check=True)

if __name__ == "__main__":
    main(Path(sys.argv[1]))
