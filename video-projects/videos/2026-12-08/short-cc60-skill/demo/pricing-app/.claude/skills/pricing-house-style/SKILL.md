---
name: pricing-house-style
description: Use whenever you write or change code in this pricing app - money handling, function style and error rules.
---

# House style for the pricing app

These four rules are not visible in the code. Follow them in every file you write here.

## 1. Money is Decimal, never float

Prices, totals, discounts and tax are `decimal.Decimal`. Never use `float` for money.

```python
from decimal import Decimal

def apply_discount(total: Decimal, percent: Decimal) -> Decimal:
    ...
```

## 2. Round money to 2 decimal places, half up

A price never has more than two decimals. Round with `Decimal.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`.
Never rely on `round()`, which rounds half to even.

## 3. Every public function has type hints and a one-line docstring

- Type hints on every parameter and on the return value.
- One-line docstring that starts with a verb, e.g. "Apply a percentage discount to a total.".

## 4. Discount helpers validate their input and are exported

- A percent outside 0-100 raises `ValueError`.
- New public functions are exported from `src/pricing/__init__.py`.
