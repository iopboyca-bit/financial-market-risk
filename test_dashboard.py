import unittest
from demo import demo_page


class DashboardTests(unittest.TestCase):
    def test_render_includes_quantile_loss_and_volatility(self):
        page = demo_page()
        self.assertIn("Quantile loss", page)
        self.assertIn("250-observation rolling SD", page)
        self.assertIn("EWMA forecast SD", page)

    def test_period_filter_is_wired(self):
        page = demo_page()
        self.assertIn('id="period"', page)
        self.assertIn('selector.addEventListener("change",filterRows)', page)
        self.assertIn('row.hidden=row.dataset.split!==selector.value', page)

    def test_all_periods_and_rights_caveat_visible(self):
        page = demo_page()
        for period in ("development", "validation", "test"):
            self.assertIn(f'data-split="{period}"', page)
        self.assertIn("Invented inputs only", page)
        self.assertIn("not a real-time or point-in-time strategy test", page)

    def test_no_external_assets(self):
        page = demo_page()
        self.assertNotIn("<script src=", page)
        self.assertNotIn("<link rel=", page)


if __name__ == "__main__":
    unittest.main()
