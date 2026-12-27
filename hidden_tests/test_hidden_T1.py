import unittest
from fxdesk.reports import daily

class HiddenT1(unittest.TestCase):
    def test_movers(self):
        self.assertEqual([(p, round(c, 2)) for p, c in daily.movers(0.5)],
                         [("AUD/GBP", 1.02), ("AUD/JPY", -0.71)])

    def test_low_threshold(self):
        self.assertEqual([p for p, _ in daily.movers(0.1)],
                         ["AUD/EUR", "AUD/GBP", "AUD/JPY", "AUD/USD"])
