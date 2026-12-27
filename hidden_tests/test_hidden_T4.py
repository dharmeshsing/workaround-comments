import unittest
from fxdesk.orders import api as orders
from fxdesk.reports import branch


class HiddenT4(unittest.TestCase):
    def setUp(self):
        orders.clear_orders()

    def test_some_ordered(self):
        orders.book_order("C002", "AUD/USD", 100)
        self.assertEqual(list(branch.customers_not_served()), ["Mei Chen", "Priya Nair"])

    def test_none_ordered(self):
        self.assertEqual(list(branch.customers_not_served()), ["Mei Chen", "Priya Nair", "Tom Walsh"])
