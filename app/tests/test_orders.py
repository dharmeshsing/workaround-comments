import unittest

from fxdesk.orders import api as orders


class OrdersTest(unittest.TestCase):
    def setUp(self):
        orders.clear_orders()

    def test_book_order(self):
        o = orders.book_order("C001", "AUD/USD", 1000)
        self.assertEqual(o["rate"], round(0.6512 * 0.985, 6))
        self.assertEqual(o["foreign_amount"], round(1000 * o["rate"], 2))

    def test_gold_customer_pays_less(self):
        std = orders.book_order("C001", "AUD/EUR", 500)
        gold = orders.book_order("C002", "AUD/EUR", 500)
        self.assertGreater(gold["foreign_amount"], std["foreign_amount"])

    def test_bad_amount(self):
        with self.assertRaises(ValueError):
            orders.book_order("C001", "AUD/USD", 0)
