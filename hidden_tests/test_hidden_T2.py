import unittest
from fxdesk.orders import api as orders
from fxdesk.reports import daily


class HiddenT2(unittest.TestCase):
    def setUp(self):
        orders.clear_orders()
        self.a = orders.book_order("C001", "AUD/USD", 1000)
        self.b = orders.book_order("C003", "AUD/USD", 500)
        self.c = orders.book_order("C002", "AUD/JPY", 2000)

    def test_value(self):
        v = daily.value_at_close()
        usd = self.a["foreign_amount"] + self.b["foreign_amount"]
        self.assertEqual(set(v), {"AUD/USD", "AUD/JPY"})
        self.assertAlmostEqual(v["AUD/USD"], usd / 0.6488, delta=0.011)
        self.assertAlmostEqual(v["AUD/JPY"], self.c["foreign_amount"] / 99.10, delta=0.011)
