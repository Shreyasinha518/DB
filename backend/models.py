from typing import Optional, List
from datetime import datetime
from sqlmodel import SQLModel, Field, Relationship

PRODUCT_CATEGORIES: List[str] = [
    "Electronics",
    "Healthcare",
    "Grocery",
    "Clothing",
    "Home & Kitchen",
    "Office Supplies",
]

class Supplier(SQLModel, table=True):
    __tablename__ = "suppliers"
    supplier_id: str = Field(primary_key=True, index=True)
    supplier_name: str = Field(index=True)
    contact_person: str
    email: str
    phone: str
    address: str
    notes: Optional[str] = None
    data_source: str = Field(default="SAMPLE", index=True)
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class Product(SQLModel, table=True):
    __tablename__ = "products"
    product_id: str = Field(primary_key=True, index=True)
    product_name: str = Field(index=True)
    category: str = Field(index=True)
    description: Optional[str] = None
    unit_price: float = Field(default=0.0)
    reorder_level: int = Field(default=10)
    supplier_id: str = Field(foreign_key="suppliers.supplier_id", index=True)
    data_source: str = Field(default="SAMPLE", index=True)
    store_id: Optional[str] = Field(default=None)
    department: Optional[str] = Field(default=None)
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class Inventory(SQLModel, table=True):
    __tablename__ = "inventory"
    inventory_id: str = Field(primary_key=True, index=True)
    product_id: str = Field(foreign_key="products.product_id", unique=True, index=True)
    current_stock: int = Field(default=0)
    last_updated: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class Sale(SQLModel, table=True):
    __tablename__ = "sales"
    sale_id: str = Field(primary_key=True, index=True)
    product_id: str = Field(foreign_key="products.product_id", index=True)
    quantity_sold: int = Field(default=1)
    unit_price: float = Field(default=0.0)
    total_amount: float = Field(default=0.0)
    sale_date: str = Field(default_factory=lambda: datetime.utcnow().isoformat(), index=True)
    data_source: str = Field(default="SAMPLE", index=True)


class InventoryTransaction(SQLModel, table=True):
    __tablename__ = "inventory_transactions"
    transaction_id: str = Field(primary_key=True, index=True)
    product_id: str = Field(foreign_key="products.product_id", index=True)
    transaction_type: str = Field(index=True)  # STOCK_IN, STOCK_OUT, RETURN, MANUAL_ADJUSTMENT, SALE_DEDUCTION, PO_RECEIPT
    quantity: int = Field(default=0)
    transaction_date: str = Field(default_factory=lambda: datetime.utcnow().isoformat(), index=True)
    reason: str
    notes: Optional[str] = None
    user: str = Field(default="Administrator")


class Forecast(SQLModel, table=True):
    __tablename__ = "forecasts"
    forecast_id: str = Field(primary_key=True, index=True)
    product_id: str = Field(foreign_key="products.product_id", index=True)
    forecast_period: str = Field(default="30_DAYS")
    historical_period: str = Field(default="Last 30 Days")
    predicted_demand: int = Field(default=0)
    daily_average: float = Field(default=0.0)
    historical_sales_sum: int = Field(default=0)
    current_stock: int = Field(default=0)
    stock_shortage: int = Field(default=0)
    confidence_score: float = Field(default=0.0)
    mae: Optional[float] = Field(default=None)
    rmse: Optional[float] = Field(default=None)
    ci_lower: Optional[int] = Field(default=None)
    ci_upper: Optional[int] = Field(default=None)
    model_name: str = Field(default="Moving Average")
    generated_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat(), index=True)


class PurchaseOrder(SQLModel, table=True):
    __tablename__ = "purchase_orders"
    po_id: str = Field(primary_key=True, index=True)
    supplier_id: str = Field(foreign_key="suppliers.supplier_id", index=True)
    order_date: str = Field(default_factory=lambda: datetime.utcnow().strftime("%Y-%m-%d"))
    expected_delivery: str
    status: str = Field(default="Pending", index=True)  # Draft, Pending, Approved, Ordered, Received, Cancelled
    total_amount: float = Field(default=0.0)
    notes: Optional[str] = None


class PurchaseOrderItem(SQLModel, table=True):
    __tablename__ = "purchase_order_items"
    item_id: str = Field(primary_key=True, index=True)
    po_id: str = Field(foreign_key="purchase_orders.po_id", index=True)
    product_id: str = Field(foreign_key="products.product_id", index=True)
    quantity: int = Field(default=1)
    unit_price: float = Field(default=0.0)
    subtotal: float = Field(default=0.0)
