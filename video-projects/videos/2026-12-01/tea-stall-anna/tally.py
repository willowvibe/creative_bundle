# tally.py
"""The ₹15 tea-cup model. Every rupee on screen comes from here."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Params:
    cup_price: float = 15.0          # F1, Hyderabad roadside cup
    cups_day: int = 400              # F2, pilot
    milk_rs_l: float = 70.0          # F3, Vijaya standardised
    milk_ml: float = 60.0            # F4, pilot recipe
    farmer_share: float = 0.75       # F5, low end of cooperative reports
    tea_rs_kg: float = 189.0         # F6, Tata Agni 1 kg
    tea_g: float = 2.5               # F7, pilot recipe
    leaf_per_made: float = 4.3       # F8, green leaf per kg made tea
    plucker_wage: float = 280.0      # F9, Assam plucker/day
    plucker_kg_day: float = 25.0     # F10, leaf plucked/day
    sugar_rs_kg: float = 45.0        # F11, bulk sugar
    sugar_g: float = 8.0             # F12, pilot recipe
    frp_rs_qtl: float = 365.0        # F13, sugarcane FRP 2026-27
    recovery: float = 0.1025         # F13, at 10.25% recovery
    lpg_rs: float = 3094.0           # F14, commercial LPG 19 kg
    lpg_gst: float = 0.18            # F15, GST inside the price
    cylinder_days: float = 5.0       # F16, pilot
    cup_rs: float = 0.60             # F17, paper cup
    helper_day: float = 600.0        # F18, helper
    rent_month: float = 9000.0       # F19, spot rent
    days_month: int = 30             # F19, rent per day
    hours_day: int = 16              # F20, 5 AM-9 PM
    water_day: float = 50.0          # left out of split by default
    include_water: bool = False


def milk_cost(p: Params = Params()) -> float:
    return p.milk_ml / 1000.0 * p.milk_rs_l


def milk_farmer(p: Params = Params()) -> float:
    return milk_cost(p) * p.farmer_share


def milk_dairy(p: Params = Params()) -> float:
    return milk_cost(p) - milk_farmer(p)


def tea_cost(p: Params = Params()) -> float:
    return p.tea_g / 1000.0 * p.tea_rs_kg


def tea_plucker(p: Params = Params()) -> float:
    return (
        p.tea_g / 1000.0 * p.leaf_per_made * p.plucker_wage / p.plucker_kg_day
    )


def sugar_cost(p: Params = Params()) -> float:
    return p.sugar_g / 1000.0 * p.sugar_rs_kg


def sugar_farmer(p: Params = Params()) -> float:
    return p.sugar_g / 1000.0 / p.recovery * p.frp_rs_qtl / 100.0


def gas_cost(p: Params = Params()) -> float:
    return p.lpg_rs / p.cylinder_days / p.cups_day


def gas_gst(p: Params = Params()) -> float:
    return gas_cost(p) * p.lpg_gst / (1.0 + p.lpg_gst)


def cup_cost(p: Params = Params()) -> float:
    return p.cup_rs


def helper_cost(p: Params = Params()) -> float:
    return p.helper_day / p.cups_day


def rent_cost(p: Params = Params()) -> float:
    return p.rent_month / p.days_month / p.cups_day


def water_cost(p: Params = Params()) -> float:
    return p.water_day / p.cups_day


def costs_per_cup(p: Params = Params()) -> float:
    total = (
        milk_cost(p)
        + tea_cost(p)
        + sugar_cost(p)
        + gas_cost(p)
        + cup_cost(p)
        + helper_cost(p)
        + rent_cost(p)
    )
    if p.include_water:
        total += water_cost(p)
    return total


def anna_per_cup(p: Params = Params()) -> float:
    return p.cup_price - costs_per_cup(p)


def split(p: Params = Params()) -> list[tuple[str, str, float]]:
    rows = [
        ("anna", "అన్న", anna_per_cup(p)),
        ("milk_farmer", "పాల రైతు", milk_farmer(p)),
        ("gas", "గ్యాస్", gas_cost(p)),
        ("helper", "హెల్పర్", helper_cost(p)),
        ("milk_dairy", "డెయిరీ", milk_dairy(p)),
        ("rent", "అద్దె", rent_cost(p)),
        ("cup", "పేపర్ కప్పు", cup_cost(p)),
        ("tea_rest", "టీ పొడి కంపెనీ", tea_cost(p) - tea_plucker(p)),
        (
            "sugar_rest",
            "చక్కెర మిల్లు",
            sugar_cost(p) - sugar_farmer(p),
        ),
        ("sugar_farmer", "చెరకు రైతు", sugar_farmer(p)),
        ("tea_plucker", "టీ ఆకు కోసే అక్క", tea_plucker(p)),
    ]
    return sorted(rows, key=lambda row: row[2], reverse=True)


def day_anna(p: Params = Params()) -> float:
    return anna_per_cup(p) * p.cups_day


def month_anna(p: Params = Params()) -> float:
    return day_anna(p) * p.days_month


def anna_per_hour(p: Params = Params()) -> float:
    return day_anna(p) / p.hours_day


def plucker_day_in_cups(p: Params = Params()) -> float:
    return p.plucker_wage / anna_per_cup(p)


def milk_hike_month(p: Params = Params(), rs: float = 2.0) -> float:
    """How much anna's month drops if milk rises by ``rs`` per litre."""
    return p.milk_ml / 1000.0 * rs * p.cups_day * p.days_month


def share_pct(key: str, p: Params = Params()) -> float:
    for row_key, _label, rupees in split(p):
        if row_key == key:
            return rupees / p.cup_price * 100.0
    raise KeyError(key)


def paise(x: float) -> float:
    """Round a rupee amount to whole paise for display."""
    return round(x * 100.0) / 100.0


def display_split(p: Params = Params()) -> list[tuple[str, str, float]]:
    """Split rounded to paise; the anna row absorbs any rounding drift."""
    rows = split(p)
    kept = [
        (key, label, paise(rupees))
        for key, label, rupees in rows
        if key != "anna"
    ]
    cup_paise = round(p.cup_price * 100)
    anna_paise = cup_paise - sum(round(rupees * 100) for _, _, rupees in kept)
    shown = []
    for key, label, rupees in rows:
        if key == "anna":
            shown.append((key, label, anna_paise / 100.0))
        else:
            shown.append((key, label, paise(rupees)))
    return shown


def _money(value: float) -> str:
    return f"{value:,.2f}"


def table(p: Params = Params()) -> str:
    lines = ["| Who | ₹ | % |", "|---|---:|---:|"]
    for _key, label, rupees in display_split(p):
        pct = rupees / p.cup_price * 100.0
        lines.append(f"| {label} | {_money(rupees)} | {pct:.1f}% |")

    lines += [
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Anna per day ({p.cups_day} cups) | ₹{_money(day_anna(p))} |",
        f"| Anna per month (×{p.days_month}) | ₹{_money(month_anna(p))} |",
        f"| Anna per hour ({p.hours_day} h) | ₹{_money(anna_per_hour(p))} |",
        f"| Plucker's day wage in cups | {plucker_day_in_cups(p):.1f} cups |",
        f"| Anna's month if milk rises ₹2/L | −₹{_money(milk_hike_month(p))} |",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    import sys

    if "--table" in sys.argv:
        print(table(Params()))
