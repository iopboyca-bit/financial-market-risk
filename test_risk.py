import unittest, math
from datetime import date
import risk

class Tests(unittest.TestCase):

    def test_loss_sign(self):
        self.assertLess(risk.returns([(date(2020, 1, 1), 1), (date(2020, 1, 2), 2)])[0][1], 0)

    def test_missing(self):
        self.assertEqual(risk.returns([(date(2020, 1, 1), 1), (date(2020, 1, 2), None), (date(2020, 1, 3), 2)])[0][2], 2)

    def test_leakage(self):
        x = [i / 10000 for i in range(260)]
        y = x[:]
        y[250:] = [9] * 10
        self.assertEqual(next(risk.forecasts(x)), next(risk.forecasts(y)))

    def test_tail(self):
        x = list(range(251))
        _, sd, ew, m = next(risk.forecasts(x))
        self.assertEqual(m['historical_0.95'][0], 237)
        self.assertEqual(m['historical_0.99'][1], 248)
        self.assertTrue(all((e >= v for v, e in m.values())))

    def test_degenerate(self):
        m = risk.metrics([(0, 1, 2)] * 100, 0.95)
        self.assertEqual(m['exceedances'], 0)
        self.assertIsNone(m['independence_p'])

    def test_strict(self):
        self.assertEqual(risk.metrics([(1, 1, 2), (2, 1, 2)], 0.95)['exceedances'], 1)
if __name__ == '__main__':
    unittest.main()
