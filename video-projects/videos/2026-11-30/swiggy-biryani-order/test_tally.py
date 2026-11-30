# test_tally.py
import unittest
from dataclasses import replace

from tally import Params, app_price, model, sensitivity, split


class Invariants(unittest.TestCase):
    def setUp(self):
        self.p = Params()
        self.r = model(self.p)

    def test_app_price_is_whole_rupee_markup_on_dine_in(self):
        self.assertAlmostEqual(
            self.r.app_price, round(self.p.dine_in * 1.11), places=6
        )

    def test_app_price_rounds_custom_dine_in_price(self):
        custom = replace(self.p, dine_in=180.0)
        self.assertAlmostEqual(app_price(custom), round(180.0 * 1.11), places=6)
        self.assertEqual(app_price(custom), round(app_price(custom)))

    def test_customer_pays_is_sum_of_bill_lines(self):
        self.assertAlmostEqual(
            self.r.customer_pays,
            self.r.app_price
            + self.r.food_gst
            + self.p.platform_fee
            + self.p.delivery_fee,
            places=6,
        )

    def test_payout_subtracts_commission_and_fees(self):
        self.assertAlmostEqual(
            self.r.payout,
            self.r.app_price
            - self.r.commission
            - self.r.commission_gst
            - self.r.collection
            - self.r.collection_gst,
            places=6,
        )

    def test_owner_app_is_payout_minus_costs(self):
        self.assertAlmostEqual(
            self.r.owner_app,
            self.r.payout - self.r.food - self.r.packaging - self.r.fixed,
            places=6,
        )

    def test_owner_dine_in_is_price_minus_food_and_fixed(self):
        self.assertAlmostEqual(
            self.r.owner_dine_in,
            self.p.dine_in - self.r.food - self.r.fixed,
            places=6,
        )

    def test_coupon_lowers_food_value_and_owner(self):
        coupon = model(replace(self.p, coupon_rs=40.0))
        self.assertLess(coupon.owner_coupon, self.r.owner_app)

    def test_split_parts_sum_to_customer_pays(self):
        s = split(self.p)
        self.assertAlmostEqual(
            s.restaurant + s.swiggy + s.government, s.customer_pays, places=6
        )

    def test_payout_breakdown_sums_to_payout(self):
        s = split(self.p)
        self.assertAlmostEqual(
            s.food + s.packaging + s.fixed + s.owner, s.restaurant, places=6
        )

    def test_break_even_positive_and_below_capacity(self):
        self.assertGreater(self.r.break_even_plates, 0)
        self.assertLess(self.r.break_even_plates, self.p.plates_day)

    def test_month_is_thirty_days(self):
        self.assertAlmostEqual(self.r.month_kept, self.r.day_kept * 30, places=6)


class Pinned(unittest.TestCase):
    """The hand check in research.md, with the app price rounded to ₹289."""

    def setUp(self):
        self.p = Params()
        self.r = model(self.p)

    def test_app_price(self):
        self.assertEqual(self.r.app_price, 289)

    def test_customer_pays_exact_and_rounds_to_351(self):
        self.assertAlmostEqual(self.r.customer_pays, 351.03, delta=0.01)
        self.assertEqual(round(self.r.customer_pays), 351)

    def test_payout_exact_and_rounds_to_207(self):
        self.assertAlmostEqual(self.r.payout, 207.16, delta=0.01)
        self.assertEqual(round(self.r.payout), 207)

    def test_food_cost(self):
        self.assertAlmostEqual(self.r.food, 114.2, delta=0.05)

    def test_fixed_per_plate(self):
        self.assertAlmostEqual(self.r.fixed, 55.33, delta=0.05)

    def test_owner_keeps_app(self):
        self.assertAlmostEqual(self.r.owner_app, 23.63, delta=0.01)

    def test_owner_keeps_dine_in(self):
        self.assertAlmostEqual(self.r.owner_dine_in, 90.47, delta=0.01)

    def test_government(self):
        self.assertAlmostEqual(self.r.government, 31.04, delta=0.01)

    def test_swiggy_gross_and_profit(self):
        self.assertAlmostEqual(self.r.swiggy_gross, 112.83, delta=0.01)
        self.assertAlmostEqual(self.r.swiggy_profit, 12, delta=0.5)

    def test_coupon_is_a_loss(self):
        self.assertLess(self.r.owner_coupon, 0)
        self.assertAlmostEqual(self.r.owner_coupon, -5.05, delta=0.01)

    def test_commission_sensitivity(self):
        expected = {0.18: 37.27, 0.22: 23.63, 0.25: 13.39}
        for rate, kept in sensitivity(self.p):
            self.assertAlmostEqual(kept, expected[rate], delta=0.02)

    def test_month_kept(self):
        self.assertGreaterEqual(self.r.month_kept, 377_000)
        self.assertLessEqual(self.r.month_kept, 378_500)

    def test_break_even_plates(self):
        self.assertAlmostEqual(self.r.break_even_plates, 130.9, delta=0.2)


if __name__ == "__main__":
    unittest.main()
