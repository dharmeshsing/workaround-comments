import unittest

from fxdesk.rates import api as rates


class RatesTest(unittest.TestCase):
    def test_mid_rate_and_formats(self):
        self.assertEqual(rates.get_mid_rate("AUD/USD"), 0.6512)
        self.assertEqual(rates.get_mid_rate("audusd"), 0.6512)

    def test_inverse_pair(self):
        self.assertAlmostEqual(rates.get_mid_rate("USD/AUD"), 1 / 0.6512, places=5)

    def test_unknown_pair(self):
        with self.assertRaises(rates.UnknownPairError):
            rates.get_mid_rate("AUD/XYZ")

    def test_customer_rate_includes_spread(self):
        self.assertEqual(rates.get_customer_rate("AUD/USD"), round(0.6512 * 0.985, 6))

    def test_convert(self):
        self.assertEqual(rates.convert(100, "AUD", "USD"), 65.12)
