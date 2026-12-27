import unittest

from fxdesk.orders import api as orders
from fxdesk.reports import daily


class DailyReportTest(unittest.TestCase):
    def setUp(self):
        orders.clear_orders()
        orders.book_order("C001", "AUD/USD", 1000)
        orders.book_order("C003", "AUD/USD", 500)
        orders.book_order("C002", "AUD/JPY", 2000)

    def test_summary_totals(self):
        s = daily.daily_summary()
        self.assertEqual(s["AUD/USD"]["orders"], 2)
        self.assertEqual(s["AUD/USD"]["aud_in"], 1500)
        self.assertEqual(s["AUD/JPY"]["orders"], 1)

    def test_margin_is_positive(self):
        s = daily.daily_summary()
        self.assertAlmostEqual(s["AUD/USD"]["margin_aud"], 22.5, places=1)
        self.assertGreater(s["AUD/JPY"]["margin_aud"], 0)

    def test_format(self):
        text = daily.format_summary(daily.daily_summary())
        self.assertIn("AUD/USD", text)


from fxdesk.reports import branch


class BranchReportTest(unittest.TestCase):
    def setUp(self):
        orders.clear_orders()
        orders.book_order("C001", "AUD/USD", 1000)
        orders.book_order("C002", "AUD/USD", 200)

    def test_cash_position(self):
        self.assertEqual(branch.cash_position()["AUD/USD"]["aud_in"], 1200)

    def test_customers_served(self):
        self.assertEqual(branch.customers_served(), ["Priya Nair", "Tom Walsh"])

    def test_header(self):
        self.assertIn("5 pairs", branch.report_header())
