"""Reactive Reflex application state managing SQLite transactions and UI views."""
from __future__ import annotations

import csv
import io
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

import reflex as rx
from sqlmodel import Session, select

from backend.database import (
    create_database_backup,
    engine,
    get_database_stats,
    get_table_schemas,
    init_db,
    reset_database,
)
from backend.forecasting import compute_forecast
from backend.m5_importer import import_m5_subset, inspect_m5_files
from backend.models import (
    PRODUCT_CATEGORIES,
    Forecast,
    Inventory,
    InventoryTransaction,
    Product,
    PurchaseOrder,
    PurchaseOrderItem,
    Sale,
    Supplier,
)
from backend.reorder import compute_reorder_recommendations
from backend.services import InventoryBackendService


def format_inr(amount: Any) -> str:
    """Format a numeric monetary value using Indian grouping and two decimals."""
    value = f"{float(amount):.2f}"
    whole, decimal = value.split(".")
    if len(whole) <= 3:
        grouped = whole
    else:
        last_three = whole[-3:]
        remaining = whole[:-3]
        grouped = remaining[-2:] + "," + last_three if len(remaining) <= 2 else _format_indian_prefix(remaining) + "," + last_three
    return f"₹{grouped}.{decimal}"


def _format_indian_prefix(value: str) -> str:
    groups = []
    while len(value) > 2:
        groups.insert(0, value[-2:])
        value = value[:-2]
    if value:
        groups.insert(0, value)
    return ",".join(groups)


def _csv_string(headers: List[str], rows: List[List[Any]]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(headers)
    writer.writerows(rows)
    return buf.getvalue()


class AppState(rx.State):
    """Reflex reactive state managing database transactions and UI bindings."""

    # Navigation & UI chrome
    current_view: str = "dashboard"
    global_search: str = ""
    current_date_display: str = datetime.now().strftime("%A, %b %d, %Y")
    is_loading: bool = False
    is_importing_m5: bool = False
    mobile_nav_open: bool = False

    # Role-Based User Access (SRS Section 3.4)
    current_user_name: str = "Shreya Sinha"
    current_user_role: str = "Administrator"  # "Administrator" or "General User"

    @rx.var
    def is_admin(self) -> bool:
        return self.current_user_role == "Administrator"

    def switch_user_role(self, role: str):
        self.current_user_role = role
        if role == "Administrator":
            self.current_user_name = "Shreya Sinha"
            self.notify("Role Switched", "Switched to Administrator mode (Full Catalog & Supplier permissions).", "success")
        else:
            self.current_user_name = "Operational Staff"
            self.notify("Role Switched", "Switched to General User mode (Sales, Inquiries & Reports only).", "info")

    def toggle_role(self):
        if self.current_user_role == "Administrator":
            self.switch_user_role("General User")
        else:
            self.switch_user_role("Administrator")

    # Toast Notifications
    toast_title: str = ""
    toast_message: str = ""
    toast_type: str = "info"  # success, error, warning, info
    toast_open: bool = False

    # Datasets loaded from SQLite
    products: List[Dict[str, Any]] = []
    suppliers: List[Dict[str, Any]] = []
    inventory: List[Dict[str, Any]] = []
    sales: List[Dict[str, Any]] = []
    transactions: List[Dict[str, Any]] = []
    purchase_orders: List[Dict[str, Any]] = []
    purchase_order_items: List[Dict[str, Any]] = []
    forecasts: List[Dict[str, Any]] = []
    recommendations: List[Dict[str, Any]] = []
    recent_transactions: List[Dict[str, Any]] = []
    recent_recommendations: List[Dict[str, Any]] = []
    db_stats: Dict[str, Any] = {}
    table_schemas: List[Dict[str, Any]] = []

    # Dashboard chart series (computed from SQLite)
    inventory_distribution_data: List[Dict[str, Any]] = []
    health_distribution_data: List[Dict[str, Any]] = []
    top_selling_products: List[Dict[str, Any]] = []

    # KPI Summaries
    total_products_count: int = 0
    total_stock_units: int = 0
    inventory_valuation: float = 0.0
    total_sales_revenue: float = 0.0
    low_stock_count: int = 0
    critical_stock_count: int = 0
    pending_pos_count: int = 0
    total_forecast_units: int = 0

    @rx.var
    def inventory_valuation_display(self) -> str:
        return format_inr(self.inventory_valuation)

    @rx.var
    def total_sales_revenue_display(self) -> str:
        return format_inr(self.total_sales_revenue)

    # Modal dialog states
    is_add_product_open: bool = False
    is_edit_product_open: bool = False
    is_stock_modal_open: bool = False
    is_sale_modal_open: bool = False
    is_create_po_open: bool = False
    is_add_supplier_open: bool = False
    is_edit_supplier_open: bool = False
    is_reset_confirm_open: bool = False

    # Form Fields: Product (Add & Edit)
    form_product_id: str = ""
    form_product_name: str = ""
    form_category: str = "Electronics"
    form_description: str = ""
    form_unit_price: float = 1659.17
    form_initial_stock: int = 25
    form_reorder_level: int = 15
    form_supplier_id: str = "SUP-101"

    edit_product_id: str = ""
    edit_product_name: str = ""
    edit_category: str = "Electronics"
    edit_description: str = ""
    edit_unit_price: float = 0.0
    edit_reorder_level: int = 10
    edit_supplier_id: str = "SUP-101"

    # Form Fields: Stock Operation
    stock_op_product_id: str = "PRD-EL-01"
    stock_op_type: str = "STOCK_IN"
    stock_op_quantity: int = 10
    stock_op_reason: str = "Routine warehouse replenishment"
    stock_op_notes: str = ""

    # Form Fields: Sale
    sale_form_product_id: str = "PRD-EL-01"
    sale_form_quantity: int = 1

    # Form Fields: Forecasting
    fc_product_id: str = "PRD-EL-01"
    fc_period: str = "30_DAYS"
    fc_lookback: int = 30
    fc_method: str = "MOVING_AVERAGE"
    fc_error: str = ""
    has_fc_result: bool = False
    fc_last_result: Dict[str, str] = {}
    fc_detail_chart_data: List[Dict[str, Any]] = []

    # Form Fields: Purchase Order
    po_supplier_id: str = "SUP-101"
    po_delivery_date: str = "2026-12-10"
    po_item_product_id: str = "PRD-EL-01"
    po_item_quantity: int = 20
    po_notes: str = ""

    # Form Fields: Supplier (Add & Edit)
    sup_id: str = ""
    sup_name: str = ""
    sup_contact: str = ""
    sup_email: str = ""
    sup_phone: str = ""
    sup_address: str = ""

    edit_sup_id: str = ""
    edit_sup_name: str = ""
    edit_sup_contact: str = ""
    edit_sup_email: str = ""
    edit_sup_phone: str = ""
    edit_sup_address: str = ""

    # Filters & Explorers
    product_category_filter: str = "ALL"
    product_status_filter: str = "ALL"
    product_source_filter: str = "ALL"
    inventory_type_filter: str = "ALL"
    sale_filter_product: str = "ALL"
    sale_start_date: str = ""
    sale_end_date: str = ""
    po_status_filter: str = "ALL"
    reorder_priority_filter: str = "ALL"
    report_type: str = "INVENTORY"
    report_product_filter: str = "ALL"
    report_start_date: str = ""
    report_end_date: str = ""
    db_selected_table: str = "products"

    # M5 Dataset Importer State
    m5_data_dir: str = "data/m5"
    m5_inspection: Dict[str, Any] = {}
    m5_ready: bool = False
    m5_has_sales: bool = False
    m5_has_calendar: bool = False
    m5_has_prices: bool = False
    m5_store_id: str = "CA_1"
    m5_num_products: int = 30
    m5_history_days: int = 365
    has_m5_summary: bool = False
    m5_import_summary: Dict[str, str] = {}
    last_backup_path: str = ""

    # ------------------------------------------------------------------
    # Basic setters
    # ------------------------------------------------------------------
    def set_view(self, view: str):
        self.current_view = view
        self.mobile_nav_open = False

    def toggle_mobile_nav(self):
        self.mobile_nav_open = not self.mobile_nav_open

    def set_global_search(self, value: str):
        self.global_search = value

    def set_is_add_product_open(self, open_: bool):
        self.is_add_product_open = open_

    def set_is_edit_product_open(self, open_: bool):
        self.is_edit_product_open = open_

    def set_is_stock_modal_open(self, open_: bool):
        self.is_stock_modal_open = open_

    def set_is_sale_modal_open(self, open_: bool):
        self.is_sale_modal_open = open_

    def set_is_create_po_open(self, open_: bool):
        self.is_create_po_open = open_

    def set_is_add_supplier_open(self, open_: bool):
        self.is_add_supplier_open = open_

    def set_is_edit_supplier_open(self, open_: bool):
        self.is_edit_supplier_open = open_

    def set_is_reset_confirm_open(self, open_: bool):
        self.is_reset_confirm_open = open_

    def set_product_category_filter(self, value: str):
        self.product_category_filter = value

    def set_product_status_filter(self, value: str):
        self.product_status_filter = value

    def set_product_source_filter(self, value: str):
        self.product_source_filter = value

    def set_inventory_type_filter(self, value: str):
        self.inventory_type_filter = value

    def set_sale_filter_product(self, value: str):
        self.sale_filter_product = value

    def set_sale_start_date(self, value: str):
        self.sale_start_date = value

    def set_sale_end_date(self, value: str):
        self.sale_end_date = value

    def set_po_status_filter(self, value: str):
        self.po_status_filter = value

    def set_reorder_priority_filter(self, value: str):
        self.reorder_priority_filter = value

    def set_report_type(self, value: str):
        self.report_type = value

    def set_report_product_filter(self, value: str):
        self.report_product_filter = value

    def set_report_start_date(self, value: str):
        self.report_start_date = value

    def set_report_end_date(self, value: str):
        self.report_end_date = value

    def clear_report_filters(self):
        self.report_product_filter = "ALL"
        self.report_start_date = ""
        self.report_end_date = ""

    def clear_sale_filters(self):
        self.sale_filter_product = "ALL"
        self.sale_start_date = ""
        self.sale_end_date = ""

    def set_db_selected_table(self, value: str):
        self.db_selected_table = value

    def set_form_product_id(self, value: str):
        self.form_product_id = value

    def set_form_product_name(self, value: str):
        self.form_product_name = value

    def set_form_category(self, value: str):
        self.form_category = value

    def set_form_description(self, value: str):
        self.form_description = value

    def set_form_unit_price(self, value: str):
        try:
            self.form_unit_price = float(value)
        except (ValueError, TypeError):
            self.form_unit_price = 0.0

    def set_form_initial_stock(self, value: str):
        try:
            self.form_initial_stock = int(value)
        except (ValueError, TypeError):
            self.form_initial_stock = 0

    def set_form_reorder_level(self, value: str):
        try:
            self.form_reorder_level = int(value)
        except (ValueError, TypeError):
            self.form_reorder_level = 0

    def set_form_supplier_id(self, value: str):
        self.form_supplier_id = value

    def set_edit_product_name(self, value: str):
        self.edit_product_name = value

    def set_edit_category(self, value: str):
        self.edit_category = value

    def set_edit_description(self, value: str):
        self.edit_description = value

    def set_edit_unit_price(self, value: str):
        try:
            self.edit_unit_price = float(value)
        except (ValueError, TypeError):
            self.edit_unit_price = 0.0

    def set_edit_reorder_level(self, value: str):
        try:
            self.edit_reorder_level = int(value)
        except (ValueError, TypeError):
            self.edit_reorder_level = 0

    def set_edit_supplier_id(self, value: str):
        self.edit_supplier_id = value

    def set_stock_op_product_id(self, value: str):
        self.stock_op_product_id = value

    def set_stock_op_type(self, value: str):
        self.stock_op_type = value

    def set_stock_op_quantity(self, value: str):
        try:
            self.stock_op_quantity = int(value)
        except (ValueError, TypeError):
            self.stock_op_quantity = 0

    def set_stock_op_reason(self, value: str):
        self.stock_op_reason = value

    def set_stock_op_notes(self, value: str):
        self.stock_op_notes = value

    def set_sale_form_product_id(self, value: str):
        self.sale_form_product_id = value

    def set_sale_form_quantity(self, value: str):
        try:
            self.sale_form_quantity = int(value)
        except (ValueError, TypeError):
            self.sale_form_quantity = 1

    def set_fc_product_id(self, value: str):
        self.fc_product_id = value

    def set_fc_period(self, value: str):
        self.fc_period = value

    def set_fc_lookback(self, value: str):
        try:
            self.fc_lookback = int(value)
        except (ValueError, TypeError):
            self.fc_lookback = 30

    def set_fc_method(self, value: str):
        self.fc_method = value

    def set_po_supplier_id(self, value: str):
        self.po_supplier_id = value

    def set_po_delivery_date(self, value: str):
        self.po_delivery_date = value

    def set_po_item_product_id(self, value: str):
        self.po_item_product_id = value

    def set_po_item_quantity(self, value: str):
        try:
            self.po_item_quantity = int(value)
        except (ValueError, TypeError):
            self.po_item_quantity = 1

    def set_po_notes(self, value: str):
        self.po_notes = value

    def set_sup_id(self, value: str):
        self.sup_id = value

    def set_sup_name(self, value: str):
        self.sup_name = value

    def set_sup_contact(self, value: str):
        self.sup_contact = value

    def set_sup_email(self, value: str):
        self.sup_email = value

    def set_sup_phone(self, value: str):
        self.sup_phone = value

    def set_sup_address(self, value: str):
        self.sup_address = value

    def set_edit_sup_name(self, value: str):
        self.edit_sup_name = value

    def set_edit_sup_contact(self, value: str):
        self.edit_sup_contact = value

    def set_edit_sup_email(self, value: str):
        self.edit_sup_email = value

    def set_edit_sup_phone(self, value: str):
        self.edit_sup_phone = value

    def set_edit_sup_address(self, value: str):
        self.edit_sup_address = value

    def set_m5_data_dir(self, value: str):
        self.m5_data_dir = value

    def set_m5_store_id(self, value: str):
        self.m5_store_id = value

    def set_m5_num_products(self, value: str):
        try:
            self.m5_num_products = max(5, min(100, int(value)))
        except (ValueError, TypeError):
            self.m5_num_products = 30

    def set_m5_history_days(self, value: str):
        try:
            self.m5_history_days = max(30, min(1095, int(value)))
        except (ValueError, TypeError):
            self.m5_history_days = 365

    def notify(self, title: str, message: str = "", type_: str = "info"):
        self.toast_title = title
        self.toast_message = message
        self.toast_type = type_
        self.toast_open = True

    def close_toast(self):
        self.toast_open = False

    # ------------------------------------------------------------------
    # Lifecycle & SQLite hydration
    # ------------------------------------------------------------------
    def _apply_m5_inspection(self, info: Dict[str, Any]):
        self.m5_inspection = info
        self.m5_ready = bool(info.get("ready", False))
        self.m5_has_sales = bool(info.get("has_sales_file", False))
        self.m5_has_calendar = bool(info.get("has_calendar_file", False))
        self.m5_has_prices = bool(info.get("has_prices_file", False))
        stores = info.get("stores", [])
        if stores and self.m5_store_id not in stores:
            self.m5_store_id = stores[0]

    def on_load(self):
        """Initialize database, refresh live data, and inspect M5 directory."""
        self.is_loading = True
        self.current_date_display = datetime.now().strftime("%A, %b %d, %Y")
        init_db()
        self.refresh_all_data()
        self._apply_m5_inspection(inspect_m5_files(self.m5_data_dir))
        self.is_loading = False

    def refresh_all_data(self):
        """Pull fresh data from SQLite into reactive state."""
        with Session(engine) as session:
            prods = session.exec(select(Product)).all()
            supps = session.exec(select(Supplier)).all()
            invs = session.exec(select(Inventory)).all()
            sales_rows = session.exec(select(Sale).order_by(Sale.sale_date.desc())).all()
            txns = session.exec(
                select(InventoryTransaction).order_by(
                    InventoryTransaction.transaction_date.desc()
                )
            ).all()
            recent_txn_rows = session.exec(
                select(InventoryTransaction)
                .order_by(InventoryTransaction.transaction_date.desc())
                .limit(6)
            ).all()
            pos = session.exec(
                select(PurchaseOrder).order_by(PurchaseOrder.order_date.desc())
            ).all()
            pois = session.exec(select(PurchaseOrderItem)).all()
            fcs = session.exec(
                select(Forecast).order_by(Forecast.generated_at.desc())
            ).all()

            inv_dict = {i.product_id: i.current_stock for i in invs}
            supp_dict = {s.supplier_id: s.supplier_name for s in supps}
            prod_map = {p.product_id: p for p in prods}

            self.products = [
                {
                    "product_id": p.product_id,
                    "product_name": p.product_name,
                    "category": p.category,
                    "description": p.description or "",
                    "unit_price": p.unit_price,
                    "unit_price_display": format_inr(p.unit_price),
                    "reorder_level": p.reorder_level,
                    "supplier_id": p.supplier_id,
                    "supplier_name": supp_dict.get(p.supplier_id, p.supplier_id),
                    "data_source": getattr(p, "data_source", "SAMPLE"),
                    "store_id": getattr(p, "store_id", None) or "",
                    "department": getattr(p, "department", None) or "",
                    "current_stock": inv_dict.get(p.product_id, 0),
                    "status": (
                        "OUT_OF_STOCK"
                        if inv_dict.get(p.product_id, 0) == 0
                        else "CRITICAL"
                        if inv_dict.get(p.product_id, 0) <= p.reorder_level
                        else "LOW"
                        if inv_dict.get(p.product_id, 0) <= p.reorder_level * 1.5
                        else "HEALTHY"
                    ),
                    "created_at": p.created_at,
                }
                for p in prods
            ]

            self.suppliers = [
                {
                    "supplier_id": s.supplier_id,
                    "supplier_name": s.supplier_name,
                    "contact_person": s.contact_person,
                    "email": s.email,
                    "phone": s.phone,
                    "address": s.address,
                    "notes": s.notes or "",
                    "data_source": getattr(s, "data_source", "SAMPLE"),
                    "product_count": sum(
                        1 for p in prods if p.supplier_id == s.supplier_id
                    ),
                }
                for s in supps
            ]

            self.inventory = [
                {
                    "inventory_id": i.inventory_id,
                    "product_id": i.product_id,
                    "product_name": (
                        prod_map[i.product_id].product_name
                        if i.product_id in prod_map
                        else i.product_id
                    ),
                    "category": (
                        prod_map[i.product_id].category
                        if i.product_id in prod_map
                        else ""
                    ),
                    "current_stock": i.current_stock,
                    "reorder_level": (
                        prod_map[i.product_id].reorder_level
                        if i.product_id in prod_map
                        else 10
                    ),
                    "status": (
                        "OUT_OF_STOCK"
                        if i.current_stock == 0
                        else "CRITICAL"
                        if i.current_stock
                        <= (
                            prod_map[i.product_id].reorder_level
                            if i.product_id in prod_map
                            else 10
                        )
                        else "LOW"
                        if i.current_stock
                        <= (
                            prod_map[i.product_id].reorder_level
                            if i.product_id in prod_map
                            else 10
                        )
                        * 1.5
                        else "HEALTHY"
                    ),
                    "last_updated": i.last_updated[:19].replace("T", " "),
                }
                for i in invs
            ]

            self.sales = [
                {
                    "sale_id": s.sale_id,
                    "product_id": s.product_id,
                    "product_name": (
                        prod_map[s.product_id].product_name
                        if s.product_id in prod_map
                        else s.product_id
                    ),
                    "quantity_sold": s.quantity_sold,
                    "unit_price": s.unit_price,
                    "total_amount": s.total_amount,
                    "unit_price_display": format_inr(s.unit_price),
                    "total_amount_display": format_inr(s.total_amount),
                    "sale_date": s.sale_date[:10],
                    "sale_timestamp": s.sale_date[:19].replace("T", " "),
                    "data_source": getattr(s, "data_source", "SAMPLE"),
                }
                for s in sales_rows
            ]

            self.transactions = [
                {
                    "transaction_id": t.transaction_id,
                    "product_id": t.product_id,
                    "product_name": (
                        prod_map[t.product_id].product_name
                        if t.product_id in prod_map
                        else t.product_id
                    ),
                    "transaction_type": t.transaction_type,
                    "quantity": t.quantity,
                    "is_positive": t.quantity >= 0,
                    "transaction_date": t.transaction_date[:19].replace("T", " "),
                    "reason": t.reason,
                    "notes": t.notes or "",
                    "user": t.user,
                }
                for t in txns
            ]

            self.recent_transactions = [
                {
                    "transaction_id": t.transaction_id,
                    "product_id": t.product_id,
                    "product_name": (
                        prod_map[t.product_id].product_name
                        if t.product_id in prod_map
                        else t.product_id
                    ),
                    "transaction_type": t.transaction_type,
                    "quantity": t.quantity,
                    "is_positive": t.quantity >= 0,
                    "transaction_date": t.transaction_date[:19].replace("T", " "),
                    "reason": t.reason,
                    "notes": t.notes or "",
                    "user": t.user,
                }
                for t in recent_txn_rows
            ]

            po_items_by_po: Dict[str, List[PurchaseOrderItem]] = {}
            for poi in pois:
                po_items_by_po.setdefault(poi.po_id, []).append(poi)

            self.purchase_orders = [
                {
                    "po_id": po.po_id,
                    "supplier_id": po.supplier_id,
                    "supplier_name": supp_dict.get(po.supplier_id, po.supplier_id),
                    "order_date": po.order_date,
                    "expected_delivery": po.expected_delivery,
                    "status": po.status,
                    "total_amount": round(po.total_amount, 2),
                    "total_amount_display": format_inr(po.total_amount),
                    "notes": po.notes or "",
                    "items_summary": ", ".join(
                        f"{it.product_id} (x{it.quantity})"
                        for it in po_items_by_po.get(po.po_id, [])
                    )
                    or "No items",
                }
                for po in pos
            ]

            self.purchase_order_items = [
                {
                    "item_id": poi.item_id,
                    "po_id": poi.po_id,
                    "product_id": poi.product_id,
                    "quantity": poi.quantity,
                    "unit_price": poi.unit_price,
                    "subtotal": poi.subtotal,
                    "unit_price_display": format_inr(poi.unit_price),
                    "subtotal_display": format_inr(poi.subtotal),
                }
                for poi in pois
            ]

            self.forecasts = [
                {
                    "forecast_id": f.forecast_id,
                    "product_id": f.product_id,
                    "product_name": (
                        prod_map[f.product_id].product_name
                        if f.product_id in prod_map
                        else f.product_id
                    ),
                    "forecast_period": f.forecast_period,
                    "historical_period": f.historical_period,
                    "predicted_demand": f.predicted_demand,
                    "historical_sales_sum": f.historical_sales_sum,
                    "daily_average": f.daily_average,
                    "confidence_score": f.confidence_score,
                    "mae": (
                        round(f.mae, 2)
                        if getattr(f, "mae", None) is not None
                        else "N/A"
                    ),
                    "rmse": (
                        round(f.rmse, 2)
                        if getattr(f, "rmse", None) is not None
                        else "N/A"
                    ),
                    "interval": (
                        f"{f.ci_lower}–{f.ci_upper}"
                        if getattr(f, "ci_lower", None) is not None
                        and getattr(f, "ci_upper", None) is not None
                        else "N/A"
                    ),
                    "model_name": getattr(f, "model_name", "Moving Average"),
                    "generated_at": f.generated_at[:10],
                    "generated_timestamp": f.generated_at[:19].replace("T", " "),
                }
                for f in fcs
            ]

            self.recommendations = compute_reorder_recommendations()
            self.db_stats = get_database_stats()
            self.table_schemas = get_table_schemas()

            # Ensure form defaults point to valid existing IDs
            valid_pids = [p["product_id"] for p in self.products]
            valid_sids = [s["supplier_id"] for s in self.suppliers]
            if valid_pids:
                if self.stock_op_product_id not in valid_pids:
                    self.stock_op_product_id = valid_pids[0]
                if self.sale_form_product_id not in valid_pids:
                    self.sale_form_product_id = valid_pids[0]
                if self.fc_product_id not in valid_pids:
                    self.fc_product_id = valid_pids[0]
                if self.po_item_product_id not in valid_pids:
                    self.po_item_product_id = valid_pids[0]
            if valid_sids:
                if self.form_supplier_id not in valid_sids:
                    self.form_supplier_id = valid_sids[0]
                if self.po_supplier_id not in valid_sids:
                    self.po_supplier_id = valid_sids[0]

            # KPIs (100% derived from SQLite)
            self.total_products_count = len(self.products)
            self.total_stock_units = sum(p["current_stock"] for p in self.products)
            self.inventory_valuation = round(
                sum(p["current_stock"] * p["unit_price"] for p in self.products), 2
            )
            self.total_sales_revenue = round(
                sum(s["total_amount"] for s in self.sales), 2
            )
            self.low_stock_count = sum(
                1 for p in self.products if p["status"] == "LOW"
            )
            self.critical_stock_count = sum(
                1 for p in self.products if p["status"] in ["CRITICAL", "OUT_OF_STOCK"]
            )
            self.pending_pos_count = sum(
                1
                for po in self.purchase_orders
                if po["status"] in ["Pending", "Draft", "Approved", "Ordered"]
            )
            self.total_forecast_units = sum(
                f["predicted_demand"] for f in self.forecasts
            )
            self.recent_recommendations = self.recommendations[:5]

            # Inventory Distribution by Category
            cat_totals: Dict[str, Dict[str, Any]] = {}
            for p in self.products:
                cat = p["category"]
                if cat not in cat_totals:
                    cat_totals[cat] = {"category": cat, "Units": 0, "Products": 0}
                cat_totals[cat]["Units"] += p["current_stock"]
                cat_totals[cat]["Products"] += 1
            self.inventory_distribution_data = sorted(
                cat_totals.values(), key=lambda x: x["Units"], reverse=True
            )

            # Health Distribution
            self.health_distribution_data = [
                {
                    "status": "Healthy",
                    "count": sum(1 for p in self.products if p["status"] == "HEALTHY"),
                },
                {
                    "status": "Low Stock",
                    "count": self.low_stock_count,
                },
                {
                    "status": "Critical",
                    "count": sum(1 for p in self.products if p["status"] == "CRITICAL"),
                },
                {
                    "status": "Out of Stock",
                    "count": sum(
                        1 for p in self.products if p["status"] == "OUT_OF_STOCK"
                    ),
                },
            ]

            # Top Selling Products (aggregated from SQLite sales)
            sales_agg: Dict[str, Dict[str, Any]] = {}
            for s in sales_rows:
                pid = s.product_id
                if pid not in sales_agg:
                    pname = (
                        prod_map[pid].product_name if pid in prod_map else pid
                    )
                    short_name = pname[:22] + ("…" if len(pname) > 22 else "")
                    sales_agg[pid] = {
                        "product_id": pid,
                        "name": short_name,
                        "product_name": pname,
                        "units": 0,
                        "revenue": 0.0,
                    }
                sales_agg[pid]["units"] += s.quantity_sold
                sales_agg[pid]["revenue"] = round(
                    sales_agg[pid]["revenue"] + s.total_amount, 2
                )
            self.top_selling_products = sorted(
                sales_agg.values(), key=lambda x: x["units"], reverse=True
            )[:6]

    # ------------------------------------------------------------------
    # Computed dropdown options & filtered collections
    # ------------------------------------------------------------------
    @rx.var
    def product_id_options(self) -> List[str]:
        return [p["product_id"] for p in self.products]

    @rx.var
    def product_filter_options(self) -> List[str]:
        return ["ALL"] + [p["product_id"] for p in self.products]

    @rx.var
    def supplier_id_options(self) -> List[str]:
        return [s["supplier_id"] for s in self.suppliers]

    @rx.var
    def product_category_options(self) -> List[str]:
        return sorted(set(PRODUCT_CATEGORIES + [p["category"] for p in self.products]))

    @rx.var
    def category_filter_options(self) -> List[str]:
        return ["ALL"] + sorted(
            set(PRODUCT_CATEGORIES + [p["category"] for p in self.products])
        )

    @rx.var
    def selected_stock_product_info(self) -> str:
        for p in self.products:
            if p["product_id"] == self.stock_op_product_id:
                return f"{p['product_name']} — Current Stock: {p['current_stock']} units"
        return ""

    @rx.var
    def selected_sale_product_info(self) -> str:
        for p in self.products:
            if p["product_id"] == self.sale_form_product_id:
                return f"{p['product_name']} — {format_inr(p['unit_price'])} | Available: {p['current_stock']} units"
        return ""

    @rx.var
    def selected_fc_product_info(self) -> str:
        for p in self.products:
            if p["product_id"] == self.fc_product_id:
                return f"{p['product_name']} ({p['data_source']}) — Stock: {p['current_stock']}"
        return ""

    @rx.var
    def selected_po_product_info(self) -> str:
        for p in self.products:
            if p["product_id"] == self.po_item_product_id:
                return f"{p['product_name']} — Unit Price: {format_inr(p['unit_price'])}"
        return ""

    @rx.var
    def filtered_products(self) -> List[Dict[str, Any]]:
        q = self.global_search.strip().lower()
        cat = self.product_category_filter
        st = self.product_status_filter
        src = self.product_source_filter
        return [
            p
            for p in self.products
            if (cat == "ALL" or p["category"] == cat)
            and (st == "ALL" or p["status"] == st)
            and (src == "ALL" or p["data_source"] == src)
            and (
                not q
                or q in p["product_id"].lower()
                or q in p["product_name"].lower()
                or q in p["category"].lower()
                or q in p["supplier_name"].lower()
            )
        ]

    @rx.var
    def filtered_inventory(self) -> List[Dict[str, Any]]:
        q = self.global_search.strip().lower()
        if not q:
            return self.inventory
        return [
            i
            for i in self.inventory
            if q in i["product_id"].lower() or q in i["product_name"].lower()
        ]

    @rx.var
    def filtered_transactions(self) -> List[Dict[str, Any]]:
        q = self.global_search.strip().lower()
        t_filter = self.inventory_type_filter
        return [
            t
            for t in self.transactions
            if (t_filter == "ALL" or t["transaction_type"] == t_filter)
            and (
                not q
                or q in t["transaction_id"].lower()
                or q in t["product_id"].lower()
                or q in t["product_name"].lower()
                or q in t["reason"].lower()
            )
        ]

    @rx.var
    def filtered_sales(self) -> List[Dict[str, Any]]:
        q = self.global_search.strip().lower()
        pid = self.sale_filter_product
        s_date = self.sale_start_date.strip()
        e_date = self.sale_end_date.strip()
        return [
            s
            for s in self.sales
            if (pid == "ALL" or s["product_id"] == pid)
            and (not s_date or s["sale_date"] >= s_date)
            and (not e_date or s["sale_date"] <= e_date)
            and (
                not q
                or q in s["sale_id"].lower()
                or q in s["product_id"].lower()
                or q in s["product_name"].lower()
            )
        ][:200]

    @rx.var
    def filtered_recommendations(self) -> List[Dict[str, Any]]:
        q = self.global_search.strip().lower()
        prio = self.reorder_priority_filter
        return [
            r
            for r in self.recommendations
            if (prio == "ALL" or r["priority"] == prio)
            and (
                not q
                or q in r["product_id"].lower()
                or q in r["product_name"].lower()
                or q in r["supplier_name"].lower()
            )
        ]

    @rx.var
    def filtered_purchase_orders(self) -> List[Dict[str, Any]]:
        q = self.global_search.strip().lower()
        st = self.po_status_filter
        return [
            po
            for po in self.purchase_orders
            if (st == "ALL" or po["status"] == st)
            and (
                not q
                or q in po["po_id"].lower()
                or q in po["supplier_name"].lower()
                or q in po["items_summary"].lower()
            )
        ]

    @rx.var
    def filtered_suppliers(self) -> List[Dict[str, Any]]:
        q = self.global_search.strip().lower()
        if not q:
            return self.suppliers
        return [
            s
            for s in self.suppliers
            if q in s["supplier_id"].lower()
            or q in s["supplier_name"].lower()
            or q in s["contact_person"].lower()
            or q in s["email"].lower()
        ]

    @rx.var
    def forecast_chart_data(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": f["product_id"] + " (" + f["forecast_period"] + ")",
                "Historical Sales": f.get("historical_sales_sum", 0),
                "Predicted Demand": f["predicted_demand"],
            }
            for f in self.forecasts[:8]
        ]

    @rx.var
    def report_inventory_rows(self) -> List[Dict[str, Any]]:
        pid = self.report_product_filter
        return [p for p in self.products if pid == "ALL" or p["product_id"] == pid]

    @rx.var
    def report_sales_rows(self) -> List[Dict[str, Any]]:
        pid = self.report_product_filter
        s_date = self.report_start_date.strip()
        e_date = self.report_end_date.strip()
        return [
            s
            for s in self.sales
            if (pid == "ALL" or s["product_id"] == pid)
            and (not s_date or s["sale_date"] >= s_date)
            and (not e_date or s["sale_date"] <= e_date)
        ][:200]

    @rx.var
    def report_demand_rows(self) -> List[Dict[str, Any]]:
        pid = self.report_product_filter
        s_date = self.report_start_date.strip()
        e_date = self.report_end_date.strip()
        return [
            f
            for f in self.forecasts
            if (pid == "ALL" or f["product_id"] == pid)
            and (not s_date or f["generated_at"] >= s_date)
            and (not e_date or f["generated_at"] <= e_date)
        ]

    @rx.var
    def report_purchase_rows(self) -> List[Dict[str, Any]]:
        s_date = self.report_start_date.strip()
        e_date = self.report_end_date.strip()
        return [
            po
            for po in self.purchase_orders
            if (not s_date or po["order_date"] >= s_date)
            and (not e_date or po["order_date"] <= e_date)
        ]

    @rx.var
    def db_preview_rows(self) -> List[Dict[str, str]]:
        """Return up to 15 summary rows for the selected table in Database Explorer."""
        tbl = self.db_selected_table
        if tbl == "products":
            return [
                {
                    "col1": p["product_id"],
                    "col2": p["product_name"],
                    "col3": f"{p['category']} | {p['data_source']}",
                    "col4": f"Stock: {p['current_stock']} @ {format_inr(p['unit_price'])}",
                }
                for p in self.products[:15]
            ]
        if tbl == "suppliers":
            return [
                {
                    "col1": s["supplier_id"],
                    "col2": s["supplier_name"],
                    "col3": s["contact_person"],
                    "col4": s["email"],
                }
                for s in self.suppliers[:15]
            ]
        if tbl == "inventory":
            return [
                {
                    "col1": i["inventory_id"],
                    "col2": i["product_id"],
                    "col3": f"Stock: {i['current_stock']}",
                    "col4": i["last_updated"],
                }
                for i in self.inventory[:15]
            ]
        if tbl == "sales":
            return [
                {
                    "col1": s["sale_id"],
                    "col2": s["product_id"],
                    "col3": f"Qty: {s['quantity_sold']} ({format_inr(s['total_amount'])})",
                    "col4": f"{s['sale_date']} [{s['data_source']}]",
                }
                for s in self.sales[:15]
            ]
        if tbl == "inventory_transactions":
            return [
                {
                    "col1": t["transaction_id"],
                    "col2": t["product_id"],
                    "col3": f"{t['transaction_type']} ({t['quantity']})",
                    "col4": t["transaction_date"],
                }
                for t in self.transactions[:15]
            ]
        if tbl == "forecasts":
            return [
                {
                    "col1": f["forecast_id"],
                    "col2": f["product_id"],
                    "col3": f"{f['forecast_period']}: {f['predicted_demand']} units",
                    "col4": f"Acc: {f['confidence_score']}% (MAE: {f['mae']})",
                }
                for f in self.forecasts[:15]
            ]
        if tbl == "purchase_orders":
            return [
                {
                    "col1": po["po_id"],
                    "col2": po["supplier_id"],
                    "col3": f"{po['status']} ({format_inr(po['total_amount'])})",
                    "col4": f"Due: {po['expected_delivery']}",
                }
                for po in self.purchase_orders[:15]
            ]
        return [
            {
                "col1": poi["item_id"],
                "col2": poi["po_id"],
                "col3": poi["product_id"],
                "col4": f"Qty: {poi['quantity']} ({format_inr(poi['subtotal'])})",
            }
            for poi in self.purchase_order_items[:15]
        ]

    @rx.var
    def m5_stores_options(self) -> List[str]:
        stores = self.m5_inspection.get("stores", [])
        return stores if stores else ["CA_1"]

    # ------------------------------------------------------------------
    # PRODUCT CRUD OPERATIONS
    # ------------------------------------------------------------------
    def add_product(self):
        p_id = self.form_product_id.strip()
        name = self.form_product_name.strip()
        if not p_id or not name:
            self.notify("Validation Error", "Product ID and Name are required.", "error")
            return
        if self.form_unit_price < 0 or self.form_initial_stock < 0 or self.form_reorder_level < 0:
            self.notify("Validation Error", "Price, stock, and reorder level cannot be negative.", "error")
            return

        with Session(engine) as session:
            if session.exec(select(Product).where(Product.product_id == p_id)).first():
                self.notify("Duplicate ID", f"Product ID '{p_id}' already exists.", "error")
                return
            if not session.exec(select(Supplier).where(Supplier.supplier_id == self.form_supplier_id)).first():
                self.notify("Invalid Supplier", "Please select an existing supplier.", "error")
                return

            now_iso = datetime.utcnow().isoformat()
            prod = Product(
                product_id=p_id,
                product_name=name,
                category=self.form_category,
                description=self.form_description,
                unit_price=round(float(self.form_unit_price), 2),
                reorder_level=int(self.form_reorder_level),
                supplier_id=self.form_supplier_id,
                data_source="SAMPLE",
                created_at=now_iso,
                updated_at=now_iso,
            )
            session.add(prod)

            inv = Inventory(
                inventory_id=f"INV-{uuid.uuid4().hex[:8].upper()}",
                product_id=p_id,
                current_stock=int(self.form_initial_stock),
                last_updated=now_iso,
            )
            session.add(inv)

            if int(self.form_initial_stock) > 0:
                txn = InventoryTransaction(
                    transaction_id=f"TXN-{uuid.uuid4().hex[:8].upper()}",
                    product_id=p_id,
                    transaction_type="STOCK_IN",
                    quantity=int(self.form_initial_stock),
                    transaction_date=now_iso,
                    reason="Initial stock load",
                    user="Administrator",
                )
                session.add(txn)

            session.commit()

        self.form_product_id = ""
        self.form_product_name = ""
        self.form_description = ""
        self.is_add_product_open = False
        self.refresh_all_data()
        self.notify("Product Created", f"Registered {name} ({p_id}).", "success")

    def open_edit_product(self, product_id: str):
        for p in self.products:
            if p["product_id"] == product_id:
                self.edit_product_id = p["product_id"]
                self.edit_product_name = p["product_name"]
                self.edit_category = p["category"]
                self.edit_description = p["description"]
                self.edit_unit_price = float(p["unit_price"])
                self.edit_reorder_level = int(p["reorder_level"])
                self.edit_supplier_id = p["supplier_id"]
                self.is_edit_product_open = True
                return

    def save_product_edit(self):
        name = self.edit_product_name.strip()
        if not name:
            self.notify("Validation Error", "Product Name cannot be empty.", "error")
            return
        if self.edit_unit_price < 0 or self.edit_reorder_level < 0:
            self.notify("Validation Error", "Unit price and reorder level must be non-negative.", "error")
            return

        with Session(engine) as session:
            prod = session.exec(
                select(Product).where(Product.product_id == self.edit_product_id)
            ).first()
            if not prod:
                self.notify("Not Found", "Product no longer exists.", "error")
                return
            if not session.exec(
                select(Supplier).where(Supplier.supplier_id == self.edit_supplier_id)
            ).first():
                self.notify("Invalid Supplier", "Selected supplier does not exist.", "error")
                return

            prod.product_name = name
            prod.category = self.edit_category
            prod.description = self.edit_description
            prod.unit_price = round(float(self.edit_unit_price), 2)
            prod.reorder_level = int(self.edit_reorder_level)
            prod.supplier_id = self.edit_supplier_id
            prod.updated_at = datetime.utcnow().isoformat()
            session.add(prod)
            session.commit()

        self.is_edit_product_open = False
        self.refresh_all_data()
        self.notify("Product Updated", f"Saved changes to {name}.", "success")

    def delete_product(self, product_id: str):
        if not self.is_admin:
            self.notify("Permission Denied", "Only Administrators can delete catalog products.", "error")
            return
        with Session(engine) as session:
            if session.exec(select(Sale).where(Sale.product_id == product_id)).first():
                self.notify(
                    "Referential Constraint",
                    "Cannot delete: Historical sales records reference this product.",
                    "error",
                )
                return
            if session.exec(
                select(PurchaseOrderItem).where(PurchaseOrderItem.product_id == product_id)
            ).first():
                self.notify(
                    "Referential Constraint",
                    "Cannot delete: Purchase order items reference this product.",
                    "error",
                )
                return

            for txn in session.exec(
                select(InventoryTransaction).where(
                    InventoryTransaction.product_id == product_id
                )
            ).all():
                session.delete(txn)
            for fc in session.exec(
                select(Forecast).where(Forecast.product_id == product_id)
            ).all():
                session.delete(fc)
            inv = session.exec(
                select(Inventory).where(Inventory.product_id == product_id)
            ).first()
            if inv:
                session.delete(inv)
            prod = session.exec(
                select(Product).where(Product.product_id == product_id)
            ).first()
            if prod:
                session.delete(prod)
            session.commit()

        self.refresh_all_data()
        self.notify("Product Removed", f"Deleted product {product_id}.", "success")

    def export_products_csv(self):
        headers = [
            "product_id",
            "product_name",
            "category",
            "unit_price",
            "current_stock",
            "reorder_level",
            "status",
            "supplier_id",
            "supplier_name",
            "data_source",
        ]
        rows = [
            [
                p["product_id"],
                p["product_name"],
                p["category"],
                format_inr(p["unit_price"]),
                p["current_stock"],
                p["reorder_level"],
                p["status"],
                p["supplier_id"],
                p["supplier_name"],
                p["data_source"],
            ]
            for p in self.filtered_products
        ]
        return rx.download(data=_csv_string(headers, rows), filename="stockcast_products.csv")

    # ------------------------------------------------------------------
    # INVENTORY OPERATIONS
    # ------------------------------------------------------------------
    def execute_stock_operation(self):
        p_id = self.stock_op_product_id
        qty = int(self.stock_op_quantity)
        op = self.stock_op_type
        reason = self.stock_op_reason.strip() or "Warehouse operation"

        res = InventoryBackendService.execute_stock_operation(
            product_id=p_id,
            op_type=op,
            quantity=qty,
            reason=reason,
            notes=self.stock_op_notes,
            user="Administrator",
        )
        if not res["success"]:
            self.notify("Stock Operation Rejected", res["error"], "error")
            return

        self.is_stock_modal_open = False
        self.refresh_all_data()
        self.notify(
            "Stock Updated",
            f"{op.replace('_', ' ')}: {qty} units on {p_id} (New balance: {res['new_stock']}).",
            "success",
        )

    # ------------------------------------------------------------------
    # SALES MANAGEMENT
    # ------------------------------------------------------------------
    def commit_sale(self):
        p_id = self.sale_form_product_id
        qty = int(self.sale_form_quantity)

        res = InventoryBackendService.record_sale(product_id=p_id, quantity=qty)
        if not res["success"]:
            self.notify("Sale Rejected", res["error"], "error")
            return

        self.is_sale_modal_open = False
        self.refresh_all_data()
        self.notify(
            "Sale Logged",
            f"Invoice #{res['sale_id']} issued for {format_inr(res['total_amount'])}.",
            "success",
        )

    def export_sales_csv(self):
        headers = ["sale_id", "product_id", "product_name", "quantity_sold", "unit_price", "total_amount", "sale_date", "data_source"]
        rows = [
            [
                s["sale_id"],
                s["product_id"],
                s["product_name"],
                s["quantity_sold"],
                format_inr(s["unit_price"]),
                format_inr(s["total_amount"]),
                s["sale_date"],
                s["data_source"],
            ]
            for s in self.filtered_sales
        ]
        return rx.download(data=_csv_string(headers, rows), filename="stockcast_sales.csv")

    # ------------------------------------------------------------------
    # DEMAND FORECASTING
    # ------------------------------------------------------------------
    def run_forecast(self):
        self.fc_error = ""
        res = compute_forecast(
            self.fc_product_id,
            self.fc_period,
            int(self.fc_lookback),
            method=self.fc_method,
        )
        if not res["success"]:
            self.fc_error = res["error"]
            self.notify("Forecast Notice", res["error"], "warning")
            return

        self.has_fc_result = True
        self.fc_last_result = {
            "forecast_id": str(res["forecast_id"]),
            "product_name": str(res["product_name"]),
            "model_name": str(res["model_name"]),
            "predicted_demand": str(res["predicted_demand"]),
            "daily_average": str(res["daily_average"]),
            "historical_sales_sum": str(res["historical_sales_sum"]),
            "stock_shortage": str(res["stock_shortage"]),
            "confidence_score": str(res["confidence_score"]),
            "mae": str(res["mae"]),
            "rmse": str(res["rmse"]),
            "ci_lower": str(res["ci_lower"]),
            "ci_upper": str(res["ci_upper"]),
            "train_days": str(res["train_days"]),
            "validation_days": str(res["validation_days"]),
            "anchor_date": str(res["anchor_date"]),
        }
        self.fc_detail_chart_data = res.get("chart_series", [])
        self.refresh_all_data()
        self.notify(
            "Forecast Generated",
            f"{res['model_name']}: {res['predicted_demand']} units for {res['product_name']}.",
            "success",
        )

    # ------------------------------------------------------------------
    # REORDER & PURCHASE ORDERS
    # ------------------------------------------------------------------
    def prepare_po_from_recommendation(self, product_id: str, supplier_id: str, qty: int):
        self.po_item_product_id = product_id
        self.po_supplier_id = supplier_id
        self.po_item_quantity = max(1, int(qty))
        self.po_notes = f"Generated from Reorder Alert for {product_id}"
        self.current_view = "purchase_orders"
        self.is_create_po_open = True

    def submit_po(self):
        qty = int(self.po_item_quantity)
        if qty <= 0:
            self.notify("Validation Error", "Order quantity must be at least 1.", "error")
            return

        with Session(engine) as session:
            prod = session.exec(
                select(Product).where(Product.product_id == self.po_item_product_id)
            ).first()
            if not prod:
                self.notify("Error", "Product not found.", "error")
                return
            if not session.exec(
                select(Supplier).where(Supplier.supplier_id == self.po_supplier_id)
            ).first():
                self.notify("Error", "Supplier not found.", "error")
                return

            subtotal = round(qty * prod.unit_price, 2)
            po_id = f"PO-2026-{uuid.uuid4().hex[:6].upper()}"

            po = PurchaseOrder(
                po_id=po_id,
                supplier_id=self.po_supplier_id,
                order_date=datetime.utcnow().strftime("%Y-%m-%d"),
                expected_delivery=self.po_delivery_date,
                status="Pending",
                total_amount=subtotal,
                notes=self.po_notes,
            )
            session.add(po)

            poi = PurchaseOrderItem(
                item_id=f"POI-{uuid.uuid4().hex[:6].upper()}",
                po_id=po_id,
                product_id=self.po_item_product_id,
                quantity=qty,
                unit_price=prod.unit_price,
                subtotal=subtotal,
            )
            session.add(poi)
            session.commit()

        self.po_notes = ""
        self.is_create_po_open = False
        self.refresh_all_data()
        self.notify("Purchase Order Created", f"PO {po_id} submitted.", "success")

    def update_po_status(self, po_id: str, new_status: str):
        with Session(engine) as session:
            po = session.exec(
                select(PurchaseOrder).where(PurchaseOrder.po_id == po_id)
            ).first()
            if not po:
                return

            old_status = po.status
            if old_status == new_status:
                return

            if old_status == "Received" and new_status != "Received":
                self.notify(
                    "Immutable Order",
                    "Cannot modify status of an already received order.",
                    "error",
                )
                return

            if new_status == "Received" and old_status != "Received":
                items = session.exec(
                    select(PurchaseOrderItem).where(PurchaseOrderItem.po_id == po_id)
                ).all()
                now_iso = datetime.utcnow().isoformat()

                for item in items:
                    inv = session.exec(
                        select(Inventory).where(Inventory.product_id == item.product_id)
                    ).first()
                    if inv:
                        inv.current_stock += item.quantity
                        inv.last_updated = now_iso
                        session.add(inv)

                    txn = InventoryTransaction(
                        transaction_id=f"TXN-PO-{uuid.uuid4().hex[:8].upper()}",
                        product_id=item.product_id,
                        transaction_type="PO_RECEIPT",
                        quantity=item.quantity,
                        transaction_date=now_iso,
                        reason=f"Receipt of PO {po_id}",
                        notes="Automated procurement receipt",
                        user="Procurement Clerk",
                    )
                    session.add(txn)

            po.status = new_status
            session.add(po)
            session.commit()

        self.refresh_all_data()
        self.notify("Order Updated", f"PO {po_id} transitioned to {new_status}.", "success")

    # ------------------------------------------------------------------
    # SUPPLIERS CRUD
    # ------------------------------------------------------------------
    def add_supplier(self):
        s_id = self.sup_id.strip()
        name = self.sup_name.strip()
        if not s_id or not name:
            self.notify("Validation Error", "Supplier ID and Name are required.", "error")
            return

        with Session(engine) as session:
            if session.exec(select(Supplier).where(Supplier.supplier_id == s_id)).first():
                self.notify("Duplicate ID", f"Supplier ID '{s_id}' already exists.", "error")
                return

            sup = Supplier(
                supplier_id=s_id,
                supplier_name=name,
                contact_person=self.sup_contact.strip() or "N/A",
                email=self.sup_email.strip() or "N/A",
                phone=self.sup_phone.strip() or "N/A",
                address=self.sup_address.strip() or "N/A",
                data_source="SAMPLE",
                created_at=datetime.utcnow().isoformat(),
            )
            session.add(sup)
            session.commit()

        self.sup_id = ""
        self.sup_name = ""
        self.sup_contact = ""
        self.sup_email = ""
        self.sup_phone = ""
        self.sup_address = ""
        self.is_add_supplier_open = False
        self.refresh_all_data()
        self.notify("Supplier Enrolled", f"Vendor {name} added.", "success")

    def open_edit_supplier(self, supplier_id: str):
        for s in self.suppliers:
            if s["supplier_id"] == supplier_id:
                self.edit_sup_id = s["supplier_id"]
                self.edit_sup_name = s["supplier_name"]
                self.edit_sup_contact = s["contact_person"]
                self.edit_sup_email = s["email"]
                self.edit_sup_phone = s["phone"]
                self.edit_sup_address = s["address"]
                self.is_edit_supplier_open = True
                return

    def save_supplier_edit(self):
        name = self.edit_sup_name.strip()
        if not name:
            self.notify("Validation Error", "Supplier Name is required.", "error")
            return

        with Session(engine) as session:
            sup = session.exec(
                select(Supplier).where(Supplier.supplier_id == self.edit_sup_id)
            ).first()
            if not sup:
                self.notify("Not Found", "Supplier not found.", "error")
                return

            sup.supplier_name = name
            sup.contact_person = self.edit_sup_contact.strip()
            sup.email = self.edit_sup_email.strip()
            sup.phone = self.edit_sup_phone.strip()
            sup.address = self.edit_sup_address.strip()
            session.add(sup)
            session.commit()

        self.is_edit_supplier_open = False
        self.refresh_all_data()
        self.notify("Supplier Updated", f"Saved details for {name}.", "success")

    def delete_supplier(self, supplier_id: str):
        if not self.is_admin:
            self.notify("Permission Denied", "Only Administrators can delete supplier records.", "error")
            return
        with Session(engine) as session:
            if session.exec(select(Product).where(Product.supplier_id == supplier_id)).first():
                self.notify(
                    "Referential Constraint",
                    "Cannot delete supplier: Catalog products reference this vendor.",
                    "error",
                )
                return
            if session.exec(
                select(PurchaseOrder).where(PurchaseOrder.supplier_id == supplier_id)
            ).first():
                self.notify(
                    "Referential Constraint",
                    "Cannot delete supplier: Purchase orders reference this vendor.",
                    "error",
                )
                return

            sup = session.exec(
                select(Supplier).where(Supplier.supplier_id == supplier_id)
            ).first()
            if sup:
                session.delete(sup)
                session.commit()

        self.refresh_all_data()
        self.notify("Supplier Removed", f"Deleted supplier {supplier_id}.", "success")

    # ------------------------------------------------------------------
    # REPORTS EXPORT
    # ------------------------------------------------------------------
    def export_active_report_csv(self):
        rtype = self.report_type
        if rtype == "INVENTORY":
            headers = ["product_id", "product_name", "category", "current_stock", "reorder_level", "status", "data_source"]
            rows = [
                [r["product_id"], r["product_name"], r["category"], r["current_stock"], r["reorder_level"], r["status"], r["data_source"]]
                for r in self.report_inventory_rows
            ]
            return rx.download(data=_csv_string(headers, rows), filename="inventory_report.csv")
        if rtype == "SALES":
            headers = ["sale_id", "product_id", "product_name", "quantity_sold", "unit_price", "total_amount", "sale_date", "data_source"]
            rows = [
                [r["sale_id"], r["product_id"], r["product_name"], r["quantity_sold"], format_inr(r["unit_price"]), format_inr(r["total_amount"]), r["sale_date"], r["data_source"]]
                for r in self.report_sales_rows
            ]
            return rx.download(data=_csv_string(headers, rows), filename="sales_report.csv")
        if rtype == "DEMAND":
            headers = ["forecast_id", "product_id", "product_name", "forecast_period", "model_name", "predicted_demand", "mae", "rmse", "confidence_score", "generated_at"]
            rows = [
                [r["forecast_id"], r["product_id"], r["product_name"], r["forecast_period"], r["model_name"], r["predicted_demand"], r["mae"], r["rmse"], r["confidence_score"], r["generated_at"]]
                for r in self.report_demand_rows
            ]
            return rx.download(data=_csv_string(headers, rows), filename="demand_forecast_report.csv")

        headers = ["po_id", "supplier_name", "order_date", "expected_delivery", "total_amount", "status", "items"]
        rows = [
            [r["po_id"], r["supplier_name"], r["order_date"], r["expected_delivery"], format_inr(r["total_amount"]), r["status"], r["items_summary"]]
            for r in self.report_purchase_rows
        ]
        return rx.download(data=_csv_string(headers, rows), filename="purchase_orders_report.csv")

    # ------------------------------------------------------------------
    # M5 DATASET INSPECTION, UPLOAD & IMPORT + BACKUP / RESET
    # ------------------------------------------------------------------
    def inspect_m5_folder(self):
        self._apply_m5_inspection(inspect_m5_files(self.m5_data_dir))
        stores = self.m5_inspection.get("stores", [])
        if self.m5_ready:
            self.notify(
                "M5 CSVs Detected",
                f"Found {len(stores)} stores and {self.m5_inspection.get('day_columns_count', 0)} daily columns.",
                "success",
            )
        else:
            self.notify(
                "M5 CSVs Not Ready",
                "; ".join(self.m5_inspection.get("errors", [])) or "Place M5 CSVs in data/m5/.",
                "warning",
            )

    async def handle_m5_upload(self, files: list[rx.UploadFile]):
        """Save uploaded M5 CSV files into data/m5/ and re-inspect."""
        target_dir = Path(self.m5_data_dir.strip() or "data/m5")
        target_dir.mkdir(parents=True, exist_ok=True)
        saved_names: List[str] = []
        for f in files:
            filename = Path(f.filename or "").name
            if not filename.endswith(".csv"):
                continue
            dest = target_dir / filename
            data = await f.read()
            dest.write_bytes(data)
            saved_names.append(filename)

        self._apply_m5_inspection(inspect_m5_files(str(target_dir)))
        if saved_names:
            self.notify("CSV Files Uploaded", f"Saved {', '.join(saved_names)} to {target_dir}.", "success")
        else:
            self.notify("Upload Skipped", "Please upload valid .csv files.", "warning")

    def run_m5_import(self):
        self.is_importing_m5 = True
        res = import_m5_subset(
            data_dir=self.m5_data_dir,
            store_id=self.m5_store_id,
            num_products=int(self.m5_num_products),
            history_days=int(self.m5_history_days),
        )
        self.is_importing_m5 = False

        if not res.get("success"):
            self.notify("M5 Import Error", res.get("error", "Import failed."), "error")
            return

        self.has_m5_summary = True
        self.m5_import_summary = {
            "store_id": str(res.get("store_id", "")),
            "products_inserted": str(res.get("products_inserted", 0)),
            "sales_inserted": str(res.get("sales_inserted", 0)),
            "date_range": str(res.get("date_range", "")),
            "backup_path": str(res.get("backup_path", "")),
        }
        self.last_backup_path = res.get("backup_path", "")
        self.refresh_all_data()
        self.notify(
            "M5 Dataset Imported",
            f"Imported {res['products_inserted']} products and {res['sales_inserted']} daily sales records.",
            "success",
        )

    def create_backup_now(self):
        path = create_database_backup("manual")
        if path:
            self.last_backup_path = path
            self.notify("Backup Created", f"Saved SQLite backup to {path}.", "success")
        else:
            self.notify("Backup Notice", "Database file not found yet.", "warning")

    def reset_to_seed(self):
        if not self.is_admin:
            self.notify("Permission Denied", "Only Administrators can reset the database.", "error")
            self.is_reset_confirm_open = False
            return
        backup_path = create_database_backup("pre_reset")
        if backup_path:
            self.last_backup_path = backup_path
        reset_database(create_backup=False)
        self.is_reset_confirm_open = False
        self.has_fc_result = False
        self.fc_last_result = {}
        self.fc_detail_chart_data = []
        self.has_m5_summary = False
        self.m5_import_summary = {}
        self.refresh_all_data()
        self.notify(
            "Database Reset Complete",
            "Backup created and sample seed dataset restored.",
            "success",
        )
