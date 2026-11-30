# tally.py
"""The Swiggy chicken-biryani model. Every rupee on screen comes from here."""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace


FIXED_LINES = {
    "rent": 100000.0,
    "staff": 200000.0,
    "power/water": 40000.0,
    "ads+misc": 35000.0,
    "owner's time": 40000.0,
}


@dataclass(frozen=True)
class Params:
    dine_in: float = 260.0                    # F8
    app_markup: float = 0.11                  # F7
    food_gst_pct: float = 0.05                # F2
    platform_fee: float = 17.58               # F1, incl. GST
    delivery_fee: float = 30.0                # F16, incl. GST
    commission_pct: float = 0.22              # F4
    fee_gst_pct: float = 0.18                 # F5
    collection_pct: float = 0.02              # F6
    chicken_kg: float = 0.2
    chicken_rs_kg: float = 280.0              # F9
    basmati_kg: float = 0.16
    basmati_rs_kg: float = 100.0              # F10
    oil_rs: float = 8.0
    spices_rs: float = 14.0
    salan_raita_rs: float = 10.0
    wastage_pct: float = 0.05
    gas_rs: float = 5.0                       # F11
    packaging_rs: float = 14.0                # F12
    fixed_month: float = 415000.0
    fixed_lines: dict[str, float] = field(default_factory=lambda: dict(FIXED_LINES))
    plates_day: int = 250
    app_plates: int = 150
    dine_in_plates: int = 100
    days: int = 30
    coupon_rs: float = 40.0
    platform_gst_pct: float = 0.18            # F5
    delivery_gst_pct: float = 0.05            # F3
    rider_rs: float = 50.0                    # F14
    swiggy_profit_pct: float = 0.034          # F15


def ex_gst(gross: float, gst_pct: float) -> float:
    """The value before GST when ``gross`` includes GST at ``gst_pct``."""
    return gross / (1.0 + gst_pct)


def gst_inside(gross: float, gst_pct: float) -> float:
    """The GST portion of a GST-inclusive price."""
    return gross - ex_gst(gross, gst_pct)


def app_price(p: Params) -> float:
    return round(p.dine_in * (1.0 + p.app_markup))


def food_cost(p: Params) -> float:
    ingredients = (
        p.chicken_kg * p.chicken_rs_kg
        + p.basmati_kg * p.basmati_rs_kg
        + p.oil_rs
        + p.spices_rs
        + p.salan_raita_rs
    )
    return ingredients * (1.0 + p.wastage_pct) + p.gas_rs


def fixed_per_plate(p: Params) -> float:
    return p.fixed_month / (p.plates_day * p.days)


def payout_for(food_value: float, p: Params) -> float:
    commission = food_value * p.commission_pct
    collection = food_value * p.collection_pct
    return (
        food_value
        - commission
        - commission * p.fee_gst_pct
        - collection
        - collection * p.fee_gst_pct
    )


@dataclass(frozen=True)
class Split:
    customer_pays: float
    restaurant: float
    swiggy: float
    government: float
    food: float
    packaging: float
    fixed: float
    owner: float

    def shares(self) -> dict[str, float]:
        return {
            "restaurant": self.restaurant,
            "swiggy": self.swiggy,
            "government": self.government,
        }

    def payout_breakdown(self) -> dict[str, float]:
        return {
            "food": self.food,
            "packaging": self.packaging,
            "fixed": self.fixed,
            "owner": self.owner,
        }


@dataclass(frozen=True)
class Result:
    p: Params
    app_price: float
    food_gst: float
    customer_pays: float
    commission: float
    commission_gst: float
    collection: float
    collection_gst: float
    payout: float
    food: float
    packaging: float
    fixed: float
    platform_ex_gst: float
    platform_gst: float
    delivery_ex_gst: float
    delivery_gst: float
    government: float
    swiggy_gross: float
    rider: float
    swiggy_profit: float
    owner_app: float
    owner_dine_in: float
    owner_coupon: float

    @property
    def app_contribution(self) -> float:
        return self.payout - self.food - self.packaging

    @property
    def dine_in_contribution(self) -> float:
        return self.p.dine_in - self.food

    @property
    def weighted_contribution(self) -> float:
        mix = self.p.app_plates / self.p.plates_day
        return mix * self.app_contribution + (1.0 - mix) * self.dine_in_contribution

    @property
    def break_even_plates(self) -> float:
        if self.weighted_contribution <= 0:
            return math.inf
        return (self.p.fixed_month / self.p.days) / self.weighted_contribution

    @property
    def day_kept(self) -> float:
        return (
            self.p.app_plates * self.owner_app
            + self.p.dine_in_plates * self.owner_dine_in
        )

    @property
    def month_kept(self) -> float:
        return self.day_kept * self.p.days

    def split(self) -> Split:
        return Split(
            customer_pays=self.customer_pays,
            restaurant=self.payout,
            swiggy=self.swiggy_gross,
            government=self.government,
            food=self.food,
            packaging=self.packaging,
            fixed=self.fixed,
            owner=self.owner_app,
        )


def model(p: Params) -> Result:
    price = app_price(p)
    food = food_cost(p)
    packaging = p.packaging_rs
    fixed = fixed_per_plate(p)

    commission = price * p.commission_pct
    commission_gst = commission * p.fee_gst_pct
    collection = price * p.collection_pct
    collection_gst = collection * p.fee_gst_pct
    payout = price - commission - commission_gst - collection - collection_gst

    food_gst = price * p.food_gst_pct
    platform_ex_gst = ex_gst(p.platform_fee, p.platform_gst_pct)
    platform_gst = gst_inside(p.platform_fee, p.platform_gst_pct)
    delivery_ex_gst = ex_gst(p.delivery_fee, p.delivery_gst_pct)
    delivery_gst = gst_inside(p.delivery_fee, p.delivery_gst_pct)
    customer_pays = price + food_gst + p.platform_fee + p.delivery_fee

    government = (
        food_gst + commission_gst + collection_gst + platform_gst + delivery_gst
    )
    swiggy_gross = commission + collection + platform_ex_gst + delivery_ex_gst
    swiggy_profit = p.swiggy_profit_pct * customer_pays

    owner_app = payout - food - packaging - fixed
    owner_dine_in = p.dine_in - food - fixed
    owner_coupon = payout_for(price - p.coupon_rs, p) - food - packaging - fixed

    return Result(
        p=p,
        app_price=price,
        food_gst=food_gst,
        customer_pays=customer_pays,
        commission=commission,
        commission_gst=commission_gst,
        collection=collection,
        collection_gst=collection_gst,
        payout=payout,
        food=food,
        packaging=packaging,
        fixed=fixed,
        platform_ex_gst=platform_ex_gst,
        platform_gst=platform_gst,
        delivery_ex_gst=delivery_ex_gst,
        delivery_gst=delivery_gst,
        government=government,
        swiggy_gross=swiggy_gross,
        rider=p.rider_rs,
        swiggy_profit=swiggy_profit,
        owner_app=owner_app,
        owner_dine_in=owner_dine_in,
        owner_coupon=owner_coupon,
    )


def split(p: Params = Params()) -> Split:
    return model(p).split()


def sensitivity(p: Params = Params()) -> list[tuple[float, float]]:
    return [
        (rate, model(replace(p, commission_pct=rate)).owner_app)
        for rate in (0.18, 0.22, 0.25)
    ]


def _money(value: float) -> str:
    return f"{value:,.2f}"


def table(p: Params = Params()) -> str:
    r = model(p)
    rows = [
        ("F8", "Dine-in price", r.p.dine_in),
        ("F7", "App mark-up (11%)", r.app_price - r.p.dine_in),
        ("", "App price", r.app_price),
        ("F2", "Food GST (5%)", r.food_gst),
        ("F1", "Platform fee (incl. GST)", r.p.platform_fee),
        ("F16", "Delivery fee (incl. GST)", r.p.delivery_fee),
        ("", "**Customer pays**", r.customer_pays),
        ("F4", "Commission (22%)", r.commission),
        ("F5", "GST on commission (18%)", r.commission_gst),
        ("F6", "Collection fee (2%)", r.collection),
        ("F5", "GST on collection fee (18%)", r.collection_gst),
        ("", "**Restaurant payout**", r.payout),
        ("", "Food cost (ingredients + gas)", r.food),
        ("", "Packaging", r.packaging),
        ("", "Fixed per plate", r.fixed),
        ("", "**Owner keeps, app**", r.owner_app),
        ("", "**Owner keeps, dine-in**", r.owner_dine_in),
        ("", "Government (all GST)", r.government),
        ("F14", "Rider", r.rider),
        ("", "Swiggy gross (ex-GST)", r.swiggy_gross),
        ("F15", "Swiggy profit (3.4% of customer pays)", r.swiggy_profit),
        ("", "Owner keeps with ₹40 coupon", r.owner_coupon),
        ("", "App contribution (ex fixed)", r.app_contribution),
        ("", "Dine-in contribution (ex fixed)", r.dine_in_contribution),
        ("", "Weighted contribution per plate (60/40)", r.weighted_contribution),
        ("", "Break-even plates/day", r.break_even_plates),
        ("", "Kept per day (150 app + 100 dine-in)", r.day_kept),
        ("", "Kept per month (×30)", r.month_kept),
        ("", "Fixed costs per month", r.p.fixed_month),
    ]
    for name, value in r.p.fixed_lines.items():
        rows.append(("", f"Fixed: {name}/month", value))
    for rate, kept in sensitivity(r.p):
        rows.append(("", f"Owner keeps, app @ {rate:.0%} commission", kept))

    lines = ["| Line | ₹ |", "|---|---:|"]
    for fid, label, value in rows:
        prefix = f"{fid} " if fid else ""
        lines.append(f"| {prefix}{label} | {_money(value)} |")
    return "\n".join(lines)


if __name__ == "__main__":
    import sys

    if "--table" in sys.argv:
        print(table(Params()))
