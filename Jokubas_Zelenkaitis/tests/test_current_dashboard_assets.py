import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import dashboard_data

class TestCurrentDashboardAssets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot,cls.gdp,cls.cpi,cls.yields,cls.conclusions=dashboard_data.load_current_assets()
    def test_current_data_are_not_empty(self):
        self.assertGreater(len(self.snapshot),10); self.assertEqual(len(self.gdp),6); self.assertEqual(len(self.cpi),12); self.assertEqual(len(self.yields),5)
    def test_key_values_match_source_releases(self):
        get=lambda name: float(self.snapshot.loc[self.snapshot.indicator.eq(name),'value'].iloc[0])
        self.assertAlmostEqual(get('Real GDP growth (annualized)'),4.3)
        self.assertAlmostEqual(get('Unemployment rate'),4.0)
        self.assertAlmostEqual(get('CPI inflation (year-on-year)'),3.7)
        self.assertAlmostEqual(get('10-year minus 2-year Treasury spread'),0.15)
    def test_treasury_spread_is_calculated(self):
        diff=(self.yields.ten_year_yield-self.yields.two_year_yield).round(2)
        self.assertTrue((diff==self.yields.ten_year_minus_two_year.round(2)).all())
    def test_all_current_observations_have_source_links(self):
        self.assertTrue(self.snapshot.source_url.str.startswith('https://').all())
        self.assertTrue(self.gdp.source_url.str.startswith('https://').all())
    def test_static_current_charts_exist(self):
        for name in ['08_current_gdp_growth.png','09_current_cpi_monthly_change.png','10_current_treasury_yields.png','11_current_yield_spread.png']:
            path=ROOT/'results'/name
            self.assertTrue(path.exists(), name)
            self.assertGreater(path.stat().st_size, 5000, name)
    def test_conclusions_warn_against_current_model_probability(self):
        self.assertIn('not been trained or validated on 2026',self.conclusions['model_warning'])
        self.assertEqual(len(self.conclusions['predictions']),3)

if __name__=='__main__': unittest.main()
