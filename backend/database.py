import os
import sqlite3
from pathlib import Path
from typing import List, Dict, Any
from sqlmodel import SQLModel, create_engine, Session, select
from datetime import datetime
from dotenv import load_dotenv

# Load .env from backend/.env or root
_env_path = Path(__file__).resolve().parent / ".env"
if _env_path.exists():
    load_dotenv(dotenv_path=_env_path)
else:
    load_dotenv()

from .models import (
    Supplier,
    Product,
    Inventory,
    Sale,
    InventoryTransaction,
    Forecast,
    PurchaseOrder,
    PurchaseOrderItem,
)
from .seed_data import (
    SEED_SUPPLIERS,
    SEED_PRODUCTS,
    SEED_SALES,
    SEED_PURCHASE_ORDERS,
    SEED_FORECASTS,
)

DB_PATH = os.getenv("DB_PATH", "inventory.db")
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DB_PATH}")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

BACKUP_DIR = Path(os.getenv("BACKUP_DIR", "backups"))

# shortcut: SQLite with check_same_thread=False is ideal for prototype and desktop load; upgrade to PostgreSQL with connection pooling when multi-user concurrent write throughput exceeds 50 req/s.
is_sqlite = DATABASE_URL.startswith("sqlite")
connect_args = {"check_same_thread": False} if is_sqlite else {}
engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=not is_sqlite,
)


def get_session() -> Session:
    return Session(engine)


def _resolve_sqlite_file() -> Path:
    """Resolve the active SQLite file path from DATABASE_URL or DB_PATH."""
    if DATABASE_URL.startswith("sqlite:///"):
        return Path(DATABASE_URL[len("sqlite:///"):])
    return Path(DB_PATH)


def create_database_backup(reason: str = "manual") -> str:
    """Create a consistent SQLite backup copy before migrations or bulk imports."""
    if not DATABASE_URL.startswith("sqlite"):
        return ""
    src_path = _resolve_sqlite_file()
    if not src_path.exists():
        return ""

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    safe_reason = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in reason)
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    backup_path = BACKUP_DIR / f"inventory_backup_{timestamp}_{safe_reason}.db"

    with sqlite3.connect(str(src_path)) as src_conn:
        with sqlite3.connect(str(backup_path)) as dst_conn:
            src_conn.backup(dst_conn)
    return str(backup_path)


def ensure_schema_migrations():
    """Safely add newly introduced columns to an existing SQLite database without losing rows."""
    if not DATABASE_URL.startswith("sqlite"):
        return
    expected_columns: Dict[str, List[tuple]] = {
        "suppliers": [
            ("data_source", "VARCHAR NOT NULL DEFAULT 'SAMPLE'"),
        ],
        "products": [
            ("data_source", "VARCHAR NOT NULL DEFAULT 'SAMPLE'"),
            ("store_id", "VARCHAR"),
            ("department", "VARCHAR"),
        ],
        "sales": [
            ("data_source", "VARCHAR NOT NULL DEFAULT 'SAMPLE'"),
        ],
        "forecasts": [
            ("mae", "FLOAT"),
            ("rmse", "FLOAT"),
            ("ci_lower", "INTEGER"),
            ("ci_upper", "INTEGER"),
            ("model_name", "VARCHAR NOT NULL DEFAULT 'Moving Average'"),
        ],
    }

    src_path = _resolve_sqlite_file()
    if not src_path.exists():
        return

    with sqlite3.connect(str(src_path)) as conn:
        pending_alters: List[str] = []
        for table_name, cols in expected_columns.items():
            table_exists = conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
                (table_name,),
            ).fetchone()
            if not table_exists:
                continue
            existing = {
                row[1]
                for row in conn.execute(f"PRAGMA table_info({table_name})").fetchall()
            }
            for col_name, col_def in cols:
                if col_name not in existing:
                    pending_alters.append(
                        f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_def}"
                    )

        if pending_alters:
            create_database_backup("pre_schema_migration")
            for stmt in pending_alters:
                conn.execute(stmt)
            conn.commit()


def init_db():
    """Initializes tables, runs non-destructive migrations, and seeds data if empty."""
    ensure_schema_migrations()
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        # Check if already seeded
        existing_products = session.exec(select(Product)).first()
        if existing_products is None:
            seed_database(session)


def seed_database(session: Session):
    """Populates initial realistic demo dataset into SQLite."""
    # 1. Suppliers
    for s_data in SEED_SUPPLIERS:
        session.add(Supplier(**s_data))
    session.commit()

    # 2. Products
    now_iso = datetime.utcnow().isoformat()
    stock_map = {}
    for p_data in SEED_PRODUCTS:
        p_copy = dict(p_data)
        stock = p_copy.pop("stock", 0)
        p_copy["unit_price"] = round(p_copy["unit_price"] * 83.0, 2)
        prod = Product(**p_copy, created_at=now_iso, updated_at=now_iso)
        session.add(prod)
        stock_map[prod.product_id] = stock
    session.commit()

    # 3. Inventory and Initial Transactions
    for prod_id, stock in stock_map.items():
        inv = Inventory(
            inventory_id=f"INV-{prod_id[-5:]}",
            product_id=prod_id,
            current_stock=stock,
            last_updated=now_iso,
        )
        session.add(inv)

        if stock > 0:
            txn = InventoryTransaction(
                transaction_id=f"TXN-INIT-{prod_id[-5:]}",
                product_id=prod_id,
                transaction_type="STOCK_IN",
                quantity=stock,
                transaction_date=now_iso,
                reason="Initial baseline stock initialization",
                notes="Catalog creation load",
                user="System Admin",
            )
            session.add(txn)
    session.commit()

    # 4. Sales
    for s_data in SEED_SALES:
        s_copy = dict(s_data)
        s_copy["unit_price"] = round(s_copy["unit_price"] * 83.0, 2)
        s_copy["total_amount"] = round(s_copy["total_amount"] * 83.0, 2)
        session.add(Sale(**s_copy))
        # Log corresponding transaction
        session.add(
            InventoryTransaction(
                transaction_id=f"TXN-{s_copy['sale_id']}",
                product_id=s_copy["product_id"],
                transaction_type="SALE_DEDUCTION",
                quantity=-s_copy["quantity_sold"],
                transaction_date=s_copy["sale_date"],
                reason=f"Customer Sale #{s_copy['sale_id']}",
                notes=f"Sold {s_copy['quantity_sold']} units @ ₹{s_copy['unit_price']:.2f}",
                user="Cashier",
            )
        )
    session.commit()

    # 5. Purchase Orders & Items
    po_items_to_add = []
    for po_data in SEED_PURCHASE_ORDERS:
        po_copy = dict(po_data)
        items = po_copy.pop("items", [])
        po_copy["total_amount"] = round(po_copy["total_amount"] * 83.0, 2)
        po = PurchaseOrder(**po_copy)
        session.add(po)

        for idx, item in enumerate(items):
            item_copy = dict(item)
            item_copy["unit_price"] = round(item_copy["unit_price"] * 83.0, 2)
            item_copy["subtotal"] = round(item_copy["subtotal"] * 83.0, 2)
            poi = PurchaseOrderItem(
                item_id=f"POI-{po.po_id[-3:]}-{idx+1}",
                po_id=po.po_id,
                product_id=item_copy["product_id"],
                quantity=item_copy["quantity"],
                unit_price=item_copy["unit_price"],
                subtotal=item_copy["subtotal"],
            )
            po_items_to_add.append(poi)
    session.flush()
    for poi in po_items_to_add:
        session.add(poi)
    session.commit()

    # 5. Forecasts
    for f_data in SEED_FORECASTS:
        session.add(Forecast(**f_data))
    session.commit()


def reset_database(create_backup: bool = False):
    """Drops and re-creates all tables with seed data."""
    if create_backup:
        create_database_backup("pre_reset")
    SQLModel.metadata.drop_all(engine)
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        seed_database(session)


def get_database_stats() -> Dict[str, Any]:
    with Session(engine) as session:
        prods = session.exec(select(Product)).all()
        sales_rows = session.exec(select(Sale)).all()
        total_products = len(prods)
        total_suppliers = len(session.exec(select(Supplier)).all())
        total_inventory = len(session.exec(select(Inventory)).all())
        total_sales = len(sales_rows)
        total_txns = len(session.exec(select(InventoryTransaction)).all())
        total_forecasts = len(session.exec(select(Forecast)).all())
        total_pos = len(session.exec(select(PurchaseOrder)).all())
        total_po_items = len(session.exec(select(PurchaseOrderItem)).all())

        sample_products = sum(1 for p in prods if getattr(p, "data_source", "SAMPLE") == "SAMPLE")
        m5_products = sum(1 for p in prods if getattr(p, "data_source", "SAMPLE") == "M5_REAL")
        sample_sales = sum(1 for s in sales_rows if getattr(s, "data_source", "SAMPLE") == "SAMPLE")
        m5_sales = sum(1 for s in sales_rows if getattr(s, "data_source", "SAMPLE") == "M5_REAL")

        return {
            "total_tables": 8,
            "total_records": (
                total_products
                + total_suppliers
                + total_inventory
                + total_sales
                + total_txns
                + total_forecasts
                + total_pos
                + total_po_items
            ),
            "total_products": total_products,
            "total_suppliers": total_suppliers,
            "total_sales": total_sales,
            "total_transactions": total_txns,
            "total_purchase_orders": total_pos,
            "total_forecasts": total_forecasts,
            "sample_products": sample_products,
            "m5_products": m5_products,
            "sample_sales": sample_sales,
            "m5_sales": m5_sales,
        }


def get_table_schemas() -> List[Dict[str, Any]]:
    """Returns database schema information for the Database Explorer."""
    schemas = [
        {
            "tableName": "products",
            "description": "Catalog master table storing specifications, unit prices, categories, and thresholds.",
            "columns": [
                {"name": "product_id", "type": "VARCHAR(32)", "isPK": True, "isFK": False, "nullable": False, "defaultValue": "None", "fkTarget": "None"},
                {"name": "product_name", "type": "VARCHAR(255)", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "None", "fkTarget": "None"},
                {"name": "category", "type": "VARCHAR(100)", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "General", "fkTarget": "None"},
                {"name": "description", "type": "TEXT", "isPK": False, "isFK": False, "nullable": True, "defaultValue": "NULL", "fkTarget": "None"},
                {"name": "unit_price", "type": "FLOAT", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "0.0", "fkTarget": "None"},
                {"name": "reorder_level", "type": "INTEGER", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "10", "fkTarget": "None"},
                {"name": "supplier_id", "type": "VARCHAR(32)", "isPK": False, "isFK": True, "nullable": False, "defaultValue": "None", "fkTarget": "suppliers(supplier_id)"},
                {"name": "data_source", "type": "VARCHAR(32)", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "SAMPLE", "fkTarget": "None"},
                {"name": "store_id", "type": "VARCHAR(32)", "isPK": False, "isFK": False, "nullable": True, "defaultValue": "NULL", "fkTarget": "None"},
                {"name": "department", "type": "VARCHAR(64)", "isPK": False, "isFK": False, "nullable": True, "defaultValue": "NULL", "fkTarget": "None"},
                {"name": "created_at", "type": "TIMESTAMP", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "CURRENT_TIMESTAMP", "fkTarget": "None"},
                {"name": "updated_at", "type": "TIMESTAMP", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "CURRENT_TIMESTAMP", "fkTarget": "None"},
            ],
        },
        {
            "tableName": "suppliers",
            "description": "Authorized vendor directory with points of contact, email channels, and addresses.",
            "columns": [
                {"name": "supplier_id", "type": "VARCHAR(32)", "isPK": True, "isFK": False, "nullable": False, "defaultValue": "None", "fkTarget": "None"},
                {"name": "supplier_name", "type": "VARCHAR(255)", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "None", "fkTarget": "None"},
                {"name": "contact_person", "type": "VARCHAR(150)", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "None", "fkTarget": "None"},
                {"name": "email", "type": "VARCHAR(150)", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "None", "fkTarget": "None"},
                {"name": "phone", "type": "VARCHAR(50)", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "None", "fkTarget": "None"},
                {"name": "address", "type": "TEXT", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "None", "fkTarget": "None"},
                {"name": "data_source", "type": "VARCHAR(32)", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "SAMPLE", "fkTarget": "None"},
                {"name": "created_at", "type": "TIMESTAMP", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "CURRENT_TIMESTAMP", "fkTarget": "None"},
            ],
        },
        {
            "tableName": "inventory",
            "description": "Real-time stock ledger maintaining 1:1 balance mapping with products.",
            "columns": [
                {"name": "inventory_id", "type": "VARCHAR(32)", "isPK": True, "isFK": False, "nullable": False, "defaultValue": "None", "fkTarget": "None"},
                {"name": "product_id", "type": "VARCHAR(32)", "isPK": False, "isFK": True, "nullable": False, "defaultValue": "None", "fkTarget": "products(product_id)"},
                {"name": "current_stock", "type": "INTEGER", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "0", "fkTarget": "None"},
                {"name": "last_updated", "type": "TIMESTAMP", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "CURRENT_TIMESTAMP", "fkTarget": "None"},
            ],
        },
        {
            "tableName": "sales",
            "description": "Outbound sales invoices tracking quantities sold, unit prices, and revenue.",
            "columns": [
                {"name": "sale_id", "type": "VARCHAR(32)", "isPK": True, "isFK": False, "nullable": False, "defaultValue": "None", "fkTarget": "None"},
                {"name": "product_id", "type": "VARCHAR(32)", "isPK": False, "isFK": True, "nullable": False, "defaultValue": "None", "fkTarget": "products(product_id)"},
                {"name": "quantity_sold", "type": "INTEGER", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "1", "fkTarget": "None"},
                {"name": "unit_price", "type": "FLOAT", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "0.0", "fkTarget": "None"},
                {"name": "total_amount", "type": "FLOAT", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "0.0", "fkTarget": "None"},
                {"name": "sale_date", "type": "TIMESTAMP", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "CURRENT_TIMESTAMP", "fkTarget": "None"},
                {"name": "data_source", "type": "VARCHAR(32)", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "SAMPLE", "fkTarget": "None"},
            ],
        },
        {
            "tableName": "inventory_transactions",
            "description": "Audited transaction history of all stock additions, deductions, adjustments, and receipts.",
            "columns": [
                {"name": "transaction_id", "type": "VARCHAR(32)", "isPK": True, "isFK": False, "nullable": False, "defaultValue": "None", "fkTarget": "None"},
                {"name": "product_id", "type": "VARCHAR(32)", "isPK": False, "isFK": True, "nullable": False, "defaultValue": "None", "fkTarget": "products(product_id)"},
                {"name": "transaction_type", "type": "VARCHAR(50)", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "STOCK_IN", "fkTarget": "None"},
                {"name": "quantity", "type": "INTEGER", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "0", "fkTarget": "None"},
                {"name": "transaction_date", "type": "TIMESTAMP", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "CURRENT_TIMESTAMP", "fkTarget": "None"},
                {"name": "reason", "type": "VARCHAR(255)", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "None", "fkTarget": "None"},
                {"name": "notes", "type": "TEXT", "isPK": False, "isFK": False, "nullable": True, "defaultValue": "NULL", "fkTarget": "None"},
            ],
        },
        {
            "tableName": "forecasts",
            "description": "Calculated demand forecasts generated from moving-average historical velocities.",
            "columns": [
                {"name": "forecast_id", "type": "VARCHAR(32)", "isPK": True, "isFK": False, "nullable": False, "defaultValue": "None", "fkTarget": "None"},
                {"name": "product_id", "type": "VARCHAR(32)", "isPK": False, "isFK": True, "nullable": False, "defaultValue": "None", "fkTarget": "products(product_id)"},
                {"name": "forecast_period", "type": "VARCHAR(30)", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "30_DAYS", "fkTarget": "None"},
                {"name": "historical_period", "type": "VARCHAR(50)", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "Last 30 Days", "fkTarget": "None"},
                {"name": "predicted_demand", "type": "INTEGER", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "0", "fkTarget": "None"},
                {"name": "daily_average", "type": "FLOAT", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "0.0", "fkTarget": "None"},
                {"name": "confidence_score", "type": "FLOAT", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "0.0", "fkTarget": "None"},
                {"name": "mae", "type": "FLOAT", "isPK": False, "isFK": False, "nullable": True, "defaultValue": "NULL", "fkTarget": "None"},
                {"name": "rmse", "type": "FLOAT", "isPK": False, "isFK": False, "nullable": True, "defaultValue": "NULL", "fkTarget": "None"},
                {"name": "ci_lower", "type": "INTEGER", "isPK": False, "isFK": False, "nullable": True, "defaultValue": "NULL", "fkTarget": "None"},
                {"name": "ci_upper", "type": "INTEGER", "isPK": False, "isFK": False, "nullable": True, "defaultValue": "NULL", "fkTarget": "None"},
                {"name": "model_name", "type": "VARCHAR(64)", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "Moving Average", "fkTarget": "None"},
                {"name": "generated_at", "type": "TIMESTAMP", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "CURRENT_TIMESTAMP", "fkTarget": "None"},
            ],
        },
        {
            "tableName": "purchase_orders",
            "description": "Procurement orders issued to external suppliers with delivery schedules and statuses.",
            "columns": [
                {"name": "po_id", "type": "VARCHAR(32)", "isPK": True, "isFK": False, "nullable": False, "defaultValue": "None", "fkTarget": "None"},
                {"name": "supplier_id", "type": "VARCHAR(32)", "isPK": False, "isFK": True, "nullable": False, "defaultValue": "None", "fkTarget": "suppliers(supplier_id)"},
                {"name": "order_date", "type": "DATE", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "CURRENT_DATE", "fkTarget": "None"},
                {"name": "expected_delivery", "type": "DATE", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "None", "fkTarget": "None"},
                {"name": "status", "type": "VARCHAR(30)", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "Pending", "fkTarget": "None"},
                {"name": "total_amount", "type": "FLOAT", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "0.0", "fkTarget": "None"},
            ],
        },
        {
            "tableName": "purchase_order_items",
            "description": "Itemized line items belonging to a purchase order requisition.",
            "columns": [
                {"name": "item_id", "type": "VARCHAR(32)", "isPK": True, "isFK": False, "nullable": False, "defaultValue": "None", "fkTarget": "None"},
                {"name": "po_id", "type": "VARCHAR(32)", "isPK": False, "isFK": True, "nullable": False, "defaultValue": "None", "fkTarget": "purchase_orders(po_id)"},
                {"name": "product_id", "type": "VARCHAR(32)", "isPK": False, "isFK": True, "nullable": False, "defaultValue": "None", "fkTarget": "products(product_id)"},
                {"name": "quantity", "type": "INTEGER", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "1", "fkTarget": "None"},
                {"name": "unit_price", "type": "FLOAT", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "0.0", "fkTarget": "None"},
                {"name": "subtotal", "type": "FLOAT", "isPK": False, "isFK": False, "nullable": False, "defaultValue": "0.0", "fkTarget": "None"},
            ],
        },
    ]
    for s in schemas:
        s["column_count"] = len(s["columns"])
    return schemas
