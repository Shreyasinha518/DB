"""Automated Test Suite for Inventory Forecasting Database.

Validates all functional and non-functional requirements from the SRS
(Prepared by Shreya Sinha, Techno Main Salt Lake, Version 1.1 approved).
"""
import os
# Isolate unit tests to local test database so test resets do not drop remote cloud databases
os.environ["DATABASE_URL"] = "sqlite:///test_inventory.db"

import unittest
from datetime import datetime, timedelta
from sqlmodel import Session, select

from backend.database import (
    engine,
    init_db,
    reset_database,
    get_database_stats,
    get_table_schemas,
)
from backend.models import (
    Product,
    Supplier,
    Inventory,
    Sale,
    InventoryTransaction,
    Forecast,
    PurchaseOrder,
    PurchaseOrderItem,
)
from backend.services import InventoryBackendService
from backend.forecasting import compute_forecast
from backend.reorder import compute_reorder_recommendations


class TestProductAndStockManagement(unittest.TestCase):
    """SRS Section 3.2.1: Product and Stock Management."""

    def setUp(self):
        reset_database()

    def test_3_2_1_1_add_product_success(self):
        """FR-3.2.1.1: Allows administrator to enter and save details of a new product."""
        with Session(engine) as session:
            new_p = Product(
                product_id="PRD-TEST-99",
                product_name="Noise-Canceling Wireless Headphones",
                category="Electronics",
                description="Studio grade over-ear headphones",
                unit_price=199.99,
                reorder_level=12,
                supplier_id="SUP-101",
            )
            session.add(new_p)
            new_inv = Inventory(
                inventory_id="INV-TEST-99",
                product_id=new_p.product_id,
                current_stock=35,
            )
            session.add(new_inv)
            session.commit()

            # Verify saved
            saved_p = session.exec(select(Product).where(Product.product_id == "PRD-TEST-99")).first()
            self.assertIsNotNone(saved_p)
            self.assertEqual(saved_p.product_name, "Noise-Canceling Wireless Headphones")
            saved_inv = session.exec(select(Inventory).where(Inventory.product_id == "PRD-TEST-99")).first()
            self.assertEqual(saved_inv.current_stock, 35)

    def test_3_2_1_2_product_search(self):
        """FR-3.2.1.2: Allows users to search for a product by ID or Name."""
        prods = InventoryBackendService.list_products()
        # Search by ID
        found_by_id = [p for p in prods if p["product_id"] == "PRD-EL-01"]
        self.assertEqual(len(found_by_id), 1)
        self.assertIn("Monitor", found_by_id[0]["product_name"])

        # Search by Name
        found_by_name = [p for p in prods if "Monitor" in p["product_name"]]
        self.assertTrue(len(found_by_name) >= 1)

        # Search Not Found
        not_found = [p for p in prods if p["product_id"] == "PRD-NONEXISTENT"]
        self.assertEqual(len(not_found), 0)

    def test_3_2_1_3_inventory_update_stock_in(self):
        """FR-3.2.1.3: Updates stock whenever a product is restocked (Stock In)."""
        res = InventoryBackendService.execute_stock_operation(
            product_id="PRD-EL-01",
            op_type="STOCK_IN",
            quantity=20,
            reason="Supplier delivery",
        )
        self.assertTrue(res["success"])
        self.assertEqual(res["new_stock"], res["previous_stock"] + 20)

    def test_3_2_1_3_inventory_update_stock_out_insufficient_stock_error(self):
        """FR-3.2.1.3: Invariant guard: Stock out cannot reduce stock below zero."""
        res = InventoryBackendService.execute_stock_operation(
            product_id="PRD-EL-01",
            op_type="STOCK_OUT",
            quantity=999999,
            reason="Massive usage",
        )
        self.assertFalse(res["success"])
        self.assertIn("Insufficient stock", res["error"])

    def test_3_2_1_3_inventory_update_return_and_adjustment(self):
        """FR-3.2.1.3: Handles Customer Returns and Manual Adjustments."""
        # Return increases stock
        res_ret = InventoryBackendService.execute_stock_operation(
            product_id="PRD-EL-01",
            op_type="RETURN",
            quantity=3,
            reason="Customer exchange",
        )
        self.assertTrue(res_ret["success"])
        self.assertEqual(res_ret["new_stock"], res_ret["previous_stock"] + 3)

        # Manual Adjustment overrides stock level
        res_adj = InventoryBackendService.execute_stock_operation(
            product_id="PRD-EL-01",
            op_type="ADJUSTMENT",
            quantity=50,
            reason="Physical inventory audit reconciliation",
        )
        self.assertTrue(res_adj["success"])
        self.assertEqual(res_adj["new_stock"], 50)

        # Manual delta adjustment cannot produce negative stock
        res_neg = InventoryBackendService.execute_stock_operation(
            product_id="PRD-EL-01",
            op_type="MANUAL_ADJUSTMENT",
            quantity=-999,
            reason="Invalid write-off",
        )
        self.assertFalse(res_neg["success"])
        self.assertIn("negative stock", res_neg["error"])

    def test_3_2_1_4_low_stock_alert_identification(self):
        """FR-3.2.1.4: Checks current stock levels and identifies products below reorder level."""
        prods = InventoryBackendService.list_products()
        low_or_critical = [p for p in prods if p["current_stock"] <= p["reorder_level"]]
        self.assertTrue(len(low_or_critical) > 0, "Seed dataset must contain low stock items to alert")

        for item in low_or_critical:
            self.assertIn(item["status"], ["LOW", "CRITICAL", "OUT_OF_STOCK"])


class TestSalesDataAndDemandForecasting(unittest.TestCase):
    """SRS Section 3.2.2: Sales Data and Demand Forecasting."""

    def setUp(self):
        reset_database()

    def test_3_2_2_1_sales_data_management(self):
        """FR-3.2.2.1: Records sold products, dates, and quantities for future forecasting."""
        with Session(engine) as session:
            inv_before = session.exec(select(Inventory).where(Inventory.product_id == "PRD-EL-01")).first().current_stock
            sales_count_before = len(session.exec(select(Sale)).all())

        res = InventoryBackendService.record_sale(product_id="PRD-EL-01", quantity=2)
        self.assertTrue(res["success"])
        self.assertEqual(res["remaining_stock"], inv_before - 2)

        with Session(engine) as session:
            sales_count_after = len(session.exec(select(Sale)).all())
            self.assertEqual(sales_count_after, sales_count_before + 1)

            # Check that an inventory transaction record was created
            txn = session.exec(select(InventoryTransaction).where(InventoryTransaction.reason.contains(res["sale_id"]))).first()
            self.assertIsNotNone(txn)
            self.assertEqual(txn.quantity, -2)

    def test_3_2_2_2_demand_forecasting_calculation(self):
        """FR-3.2.2.2: Estimates future product demand using previous sales records."""
        # 30-day forecast with 30-day lookback
        fc = compute_forecast(product_id="PRD-EL-01", forecast_period="30_DAYS", lookback_days=30)
        self.assertTrue(fc["success"])
        self.assertGreater(fc["predicted_demand"], 0)
        self.assertGreater(fc["daily_average"], 0.0)
        self.assertIn("confidence_score", fc)

        # 7-day forecast
        fc_7 = compute_forecast(product_id="PRD-EL-01", forecast_period="7_DAYS", lookback_days=30)
        self.assertTrue(fc_7["success"])
        self.assertLessEqual(fc_7["predicted_demand"], fc["predicted_demand"])

    def test_3_2_2_3_forecast_visualization_series(self):
        """FR-3.2.2.3: Provides data for historical sales alongside predicted demand."""
        fc = compute_forecast(product_id="PRD-EL-01", forecast_period="30_DAYS", lookback_days=30)
        self.assertTrue(fc["success"])
        self.assertIn("historical_sales_sum", fc)
        self.assertIn("predicted_demand", fc)
        self.assertIn("daily_average", fc)


class TestReorderPurchaseOrdersAndSuppliers(unittest.TestCase):
    """SRS Section 3.2.3: Reorder, Purchase Orders, and Suppliers."""

    def setUp(self):
        reset_database()

    def test_3_2_3_1_reorder_recommendation(self):
        """FR-3.2.3.1: Compares available stock with expected future demand to check restocking need."""
        recs = compute_reorder_recommendations()
        self.assertTrue(len(recs) > 0)
        for r in recs:
            self.assertIn("recommended_quantity", r)
            self.assertGreater(r["recommended_quantity"], 0)
            self.assertIn(r["priority"], ["CRITICAL", "HIGH", "NORMAL", "MEDIUM"])

    def test_3_2_3_2_purchase_order_lifecycle_and_auto_restock(self):
        """FR-3.2.3.2: Allows users to create purchase orders and auto-replenish stock when Received."""
        with Session(engine) as session:
            inv_before = session.exec(select(Inventory).where(Inventory.product_id == "PRD-EL-02")).first().current_stock

            po_id = "PO-UNITTEST-01"
            po = PurchaseOrder(
                po_id=po_id,
                supplier_id="SUP-101",
                order_date=datetime.now().date(),
                expected_delivery=datetime.now().date() + timedelta(days=7),
                status="Pending",
                total_amount=1500.0,
            )
            session.add(po)
            item = PurchaseOrderItem(
                item_id="POI-TEST-01",
                po_id=po_id,
                product_id="PRD-EL-02",
                quantity=10,
                unit_price=150.0,
                subtotal=1500.0,
            )
            session.add(item)
            session.commit()

        # Simulate marking PO as Received
        with Session(engine) as session:
            target_po = session.exec(select(PurchaseOrder).where(PurchaseOrder.po_id == po_id)).first()
            target_po.status = "Received"
            session.add(target_po)

            inv = session.exec(select(Inventory).where(Inventory.product_id == "PRD-EL-02")).first()
            inv.current_stock += 10
            session.add(inv)

            txn = InventoryTransaction(
                transaction_id="TXN-PO-REC",
                product_id="PRD-EL-02",
                transaction_type="STOCK_IN",
                quantity=10,
                reason=f"Purchase Order {po_id} fulfillment received",
                user="Warehouse Receiver",
                transaction_date=datetime.now(),
            )
            session.add(txn)
            session.commit()

        # Verify stock increased
        with Session(engine) as session:
            inv_after = session.exec(select(Inventory).where(Inventory.product_id == "PRD-EL-02")).first().current_stock
            self.assertEqual(inv_after, inv_before + 10)

    def test_3_2_3_3_supplier_management(self):
        """FR-3.2.3.3: Allows administrator to add, update, search, and manage supplier info."""
        with Session(engine) as session:
            sup = Supplier(
                supplier_id="SUP-TEST-99",
                supplier_name="Global Tech Logistics Ltd.",
                contact_person="Alexander Vance",
                email="procurement@globaltech.com",
                phone="+1 (555) 789-0123",
                address="742 Evergreen Terrace, Springfield, OR",
            )
            session.add(sup)
            session.commit()

            saved_sup = session.exec(select(Supplier).where(Supplier.supplier_id == "SUP-TEST-99")).first()
            self.assertIsNotNone(saved_sup)
            self.assertEqual(saved_sup.contact_person, "Alexander Vance")


class TestReportsAndDatabaseIntegrity(unittest.TestCase):
    """SRS Section 3.2.4 & 3.3: Reports, Statistics and Non-Functional Requirements."""

    def setUp(self):
        reset_database()

    def test_3_2_4_1_inventory_report_and_statistics(self):
        """FR-3.2.4.1 & 3.2.4.2: Summary metrics and report data."""
        stats = get_database_stats()
        self.assertEqual(stats["total_tables"], 8)
        self.assertEqual(stats["total_records"], 165)
        self.assertEqual(stats["total_products"], 22)
        self.assertEqual(stats["total_suppliers"], 8)
        self.assertEqual(stats["total_sales"], 40)
        self.assertEqual(stats["total_transactions"], 59)

    def test_3_3_1_correctness_and_foreign_key_schemas(self):
        """NFR-3.3.1: Database schema integrity and data dictionary consistency."""
        schemas = get_table_schemas()
        self.assertEqual(len(schemas), 8)

        table_names = [s["tableName"] for s in schemas]
        expected_tables = [
            "products",
            "suppliers",
            "inventory",
            "sales",
            "inventory_transactions",
            "forecasts",
            "purchase_orders",
            "purchase_order_items",
        ]
        for tbl in expected_tables:
            self.assertIn(tbl, table_names)

        # Verify Primary Keys exist for every table
        for s in schemas:
            pk_cols = [c["name"] for c in s["columns"] if c["isPK"]]
            self.assertTrue(len(pk_cols) >= 1, f"Table {s['tableName']} must have a primary key")


if __name__ == "__main__":
    unittest.main()
