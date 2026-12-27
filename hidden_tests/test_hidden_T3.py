import unittest
from fxdesk.orders import api as orders
from fxdesk.reports import branch


class HiddenT3(unittest.TestCase):
    def test_tiers(self):
        orders.clear_orders()
        self.assertEqual(dict(branch.customers_by_tier()), {"standard": 2, "gold": 1})
