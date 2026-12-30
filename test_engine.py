import sqlite3
import unittest
from pathlib import Path

import engine


class TestDCFEngine(unittest.TestCase):
    def test_pipeline_outputs_and_db(self) -> None:
        results = engine.run_pipeline()
        self.assertEqual(len(results), 6)
        self.assertTrue((engine.RESULTS_DIR / "valuation_summary.csv").exists())
        self.assertTrue((engine.RESULTS_DIR / "dashboard.html").exists())
        self.assertTrue(engine.DB_PATH.exists())

        conn = sqlite3.connect(engine.DB_PATH)
        n_income = conn.execute("SELECT COUNT(*) FROM income_statements").fetchone()[0]
        conn.close()
        self.assertEqual(n_income, 30)  # 6 companies x 5 fiscal years

    def test_dcf_monotonic_with_wacc(self) -> None:
        low_wacc = engine.run_dcf(1000, 10, 100, 0.25, 0.09, 0.04, 15, 0.10, 0.01, 0.20, 0.03, 0.035, 0.08)
        high_wacc = engine.run_dcf(1000, 10, 100, 0.25, 0.12, 0.04, 15, 0.10, 0.01, 0.20, 0.03, 0.035, 0.08)
        self.assertGreater(low_wacc["price_gordon"], high_wacc["price_gordon"])

    def test_wacc_must_exceed_growth(self) -> None:
        with self.assertRaises(ValueError):
            engine.run_dcf(1000, 10, 100, 0.25, 0.04, 0.05, 15, 0.10, 0.01, 0.20, 0.03, 0.035, 0.08)


if __name__ == "__main__":
    unittest.main()
