# test_tally.py
import sys
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tally import (
    Params,
    anna_per_cup,
    day_anna,
    display_split,
    gas_cost,
    milk_cost,
    milk_farmer,
    milk_hike_month,
    month_anna,
    split,
    sugar_farmer,
    tea_plucker,
)


def test_split_sums_to_cup_price():
    p = Params()
    assert abs(sum(rupees for _k, _l, rupees in split(p)) - p.cup_price) < 1e-9


def test_display_split_sums_to_exactly_15():
    total = sum(rupees for _k, _l, rupees in display_split(Params()))
    assert round(total, 2) == 15.00


def test_milk_cost_default():
    assert milk_cost(Params()) == 4.20


def test_tea_plucker_default():
    assert abs(tea_plucker(Params()) - 0.1204) < 1e-3


def test_sugar_farmer_default():
    assert abs(sugar_farmer(Params()) - 0.2849) < 1e-3


def test_gas_cost_default():
    assert abs(gas_cost(Params()) - 1.547) < 1e-3


def test_anna_per_cup_default():
    assert abs(anna_per_cup(Params()) - 5.57) < 0.01


def test_anna_largest_and_mill_share_smallest():
    rows = split(Params())
    assert rows[0][0] == "anna"
    assert rows[-1][0] == "sugar_rest"
    by_key = {key: rupees for key, _label, rupees in rows}
    assert by_key["tea_plucker"] < by_key["tea_rest"]


def test_milk_hike_month_default():
    assert milk_hike_month(Params()) == 1440


def test_milk_hike_lowers_month_anna_exactly():
    p = Params()
    hiked = replace(p, milk_rs_l=p.milk_rs_l + 2.0)
    assert abs((month_anna(p) - month_anna(hiked)) - milk_hike_month(p)) < 1e-9


def test_include_water_lowers_anna_by_one_eighth():
    p = Params()
    wet = replace(p, include_water=True)
    assert abs((anna_per_cup(p) - anna_per_cup(wet)) - 0.125) < 1e-9


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
