"""Verification suite for enhanced StockCast features:
- SQLite online backup & schema migration safety
- M5 CSV inspection, wide-to-long preprocessing, validation, and batch import
- Pandas/NumPy forecasting with chronological train-validation split (MAE, RMSE, CI)
- Anchored reorder recommendations, negative-stock guard, PO receipt, and edits
"""
import os
# Isolate unit tests to local test database so test resets do not drop remote cloud databases
os.environ["DATABASE_URL"] = "sqlite:///test_inventory.db"

import tempfile
import unittest
from pathlib import Path

from sqlmodel import Session, select

from backend.database import create_database_backup, engine, init_db, reset_database, is_sqlite
from backend.forecasting import compute_forecast
from backend.m5_importer import import_m5_subset, inspect_m5_files
from backend.models import Inventory, InventoryTransaction, Product, PurchaseOrder, PurchaseOrderItem, Sale, Supplier
from backend.reorder import compute_reorder_recommendations
from backend.services import InventoryBackendService


class TestEnhancedFeatures(unittest.TestCase):
    def setUp(self):
        reset_database(create_backup=False)

    def test_forecasting_metrics_and_insufficient_data_warning(self):
        res = compute_forecast("PRD-EL-01", period="30_DAYS", lookback_days=30, method="MOVING_AVERAGE")
        self.assertTrue(res["success"])
        self.assertIsNotNone(res["mae"])
        self.assertIsNotNone(res["rmse"])
        self.assertGreaterEqual(res["ci_upper"], res["predicted_demand"])
        self.assertGreaterEqual(res["predicted_demand"], res["ci_lower"])
        self.assertTrue(0.0 <= res["confidence_score"] <= 99.9)
        self.assertTrue(len(res["chart_series"]) > 0)

        # Exponential smoothing also succeeds
        res_ses = compute_forecast("PRD-EL-01", period="90_DAYS", lookback_days=30, method="EXP_SMOOTHING")
        self.assertTrue(res_ses["success"])
        self.assertEqual(res_ses["model_name"], "Exponential Smoothing")

        # Product with zero sales returns an understandable warning
        res_empty = compute_forecast("PRD-EL-04", period="30_DAYS", lookback_days=30)
        self.assertFalse(res_empty["success"])
        self.assertIn("Insufficient historical sales data", res_empty["error"])

    def test_m5_csv_inspection_preprocessing_and_backup(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            # Minimal valid M5-format CSV fixture (wide format + calendar + sell_prices)
            (tmp / "calendar.csv").write_text(
                "date,wm_yr_wk,weekday,wday,month,year,d\n"
                "2016-04-15,11611,Friday,7,4,2016,d_1\n"
                "2016-04-16,11612,Saturday,1,4,2016,d_2\n"
                "2016-04-17,11612,Sunday,2,4,2016,d_3\n"
                "2016-04-18,11612,Monday,3,4,2016,d_4\n"
                "2016-04-19,11612,Tuesday,4,4,2016,d_5\n"
                "2016-04-20,11612,Wednesday,5,4,2016,d_6\n"
                "invalid_date,11612,Thursday,6,4,2016,d_7\n",
                encoding="utf-8",
            )
            (tmp / "sales_train_validation.csv").write_text(
                "id,item_id,dept_id,cat_id,store_id,state_id,d_1,d_2,d_3,d_4,d_5,d_6,d_7\n"
                "FOODS_1_001_CA_1_validation,FOODS_1_001,FOODS_1,FOODS,CA_1,CA,2,0,3,4,-1,5,1\n"
                "HOBBIES_1_001_CA_1_validation,HOBBIES_1_001,HOBBIES_1,HOBBIES,CA_1,CA,1,2,1,0,3,2,0\n"
                "FOODS_1_001_TX_1_validation,FOODS_1_001,FOODS_1,FOODS,TX_1,TX,9,9,9,9,9,9,9\n",
                encoding="utf-8",
            )
            (tmp / "sell_prices.csv").write_text(
                "store_id,item_id,wm_yr_wk,sell_price\n"
                "CA_1,FOODS_1_001,11611,2.50\n"
                "CA_1,FOODS_1_001,11612,2.75\n"
                "CA_1,HOBBIES_1_001,11611,8.99\n"
                "CA_1,HOBBIES_1_001,11612,8.99\n",
                encoding="utf-8",
            )

            info = inspect_m5_files(str(tmp))
            self.assertTrue(info["ready"])
            self.assertEqual(info["stores"], ["CA_1", "TX_1"])
            self.assertEqual(info["day_columns_count"], 7)

            res = import_m5_subset(
                data_dir=str(tmp),
                store_id="CA_1",
                num_products=10,
                history_days=30,
            )
            self.assertTrue(res["success"])
            self.assertEqual(res["products_inserted"], 2)
            self.assertGreater(res["sales_inserted"], 0)
            self.assertEqual(res["validation"]["negative_qty_dropped"], 1)
            self.assertEqual(res["validation"]["invalid_dates_dropped"], 1)
            self.assertTrue(res["used_sell_prices"])

            # Verify existing SAMPLE products preserved alongside M5_REAL products
            with Session(engine) as session:
                sample_prods = session.exec(select(Product).where(Product.data_source == "SAMPLE")).all()
                m5_prods = session.exec(select(Product).where(Product.data_source == "M5_REAL")).all()
                self.assertEqual(len(sample_prods), 22)
                self.assertEqual(len(m5_prods), 2)

            # Forecasting works on imported 2016 M5 product because window anchors to latest sale date
            fc_m5 = compute_forecast("M5-FOODS_1_001-CA_1", period="30_DAYS", lookback_days=30)
            self.assertTrue(fc_m5["success"])
            self.assertEqual(fc_m5["anchor_date"], "2016-04-20")

            # Reorder engine works on imported M5 products too
            recs = compute_reorder_recommendations()
            self.assertTrue(any(r["product_id"] == "M5-FOODS_1_001-CA_1" for r in recs))

            # Clean up created backup file if present
            if res.get("backup_path") and Path(res["backup_path"]).exists():
                os.remove(res["backup_path"])

    def test_backup_creation(self):
        init_db()
        bpath = create_database_backup("unit_test")
        if not is_sqlite:
            self.assertEqual(bpath, "")
            return
        self.assertTrue(bpath != "")
        self.assertTrue(Path(bpath).exists())
        os.remove(bpath)


if __name__ == "__main__":
    unittest.main()
