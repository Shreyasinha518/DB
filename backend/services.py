"""Backend service layer providing high-level business operations and transactional APIs."""
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlmodel import Session, select

from .models import (
    Product,
    Supplier,
    Inventory,
    Sale,
    InventoryTransaction,
    Forecast,
    PurchaseOrder,
    PurchaseOrderItem,
)
from .database import engine, init_db, reset_database, get_database_stats, get_table_schemas, is_sqlite
from .forecasting import compute_forecast
from .reorder import compute_reorder_recommendations


class InventoryBackendService:
    """Enterprise backend service executing database transactions and maintaining business invariants."""

    @staticmethod
    def initialize():
        init_db()

    @staticmethod
    def get_stats() -> Dict[str, Any]:
        return get_database_stats()

    @staticmethod
    def get_schemas() -> List[Dict[str, Any]]:
        return get_table_schemas()

    @staticmethod
    def list_products() -> List[Dict[str, Any]]:
        with Session(engine) as session:
            prods = session.exec(select(Product)).all()
            invs = session.exec(select(Inventory)).all()
            supps = session.exec(select(Supplier)).all()

            inv_map = {i.product_id: i.current_stock for i in invs}
            supp_map = {s.supplier_id: s.supplier_name for s in supps}

            result = []
            for p in prods:
                stock = inv_map.get(p.product_id, 0)
                status = (
                    "OUT_OF_STOCK" if stock == 0
                    else "CRITICAL" if stock <= p.reorder_level
                    else "LOW" if stock <= (p.reorder_level * 1.5)
                    else "HEALTHY"
                )
                result.append({
                    "product_id": p.product_id,
                    "product_name": p.product_name,
                    "category": p.category,
                    "description": p.description or "",
                    "unit_price": p.unit_price,
                    "reorder_level": p.reorder_level,
                    "supplier_id": p.supplier_id,
                    "supplier_name": supp_map.get(p.supplier_id, p.supplier_id),
                    "data_source": getattr(p, "data_source", "SAMPLE"),
                    "store_id": getattr(p, "store_id", None) or "",
                    "department": getattr(p, "department", None) or "",
                    "current_stock": stock,
                    "status": status,
                    "created_at": str(p.created_at),
                })
            return result

    @staticmethod
    def execute_stock_operation(
        product_id: str,
        op_type: str,
        quantity: int,
        reason: str = "",
        notes: str = "",
        user: str = "Admin",
    ) -> Dict[str, Any]:
        if op_type != "MANUAL_ADJUSTMENT" and quantity <= 0:
            return {"success": False, "error": "Quantity must be greater than zero."}
        if op_type == "MANUAL_ADJUSTMENT" and quantity == 0:
            return {"success": False, "error": "Adjustment delta cannot be zero."}

        with Session(engine) as session:
            inv_query = select(Inventory).where(Inventory.product_id == product_id)
            if not is_sqlite:
                inv_query = inv_query.with_for_update()
            inv = session.exec(inv_query).first()
            prod = session.exec(select(Product).where(Product.product_id == product_id)).first()
            if not inv or not prod:
                return {"success": False, "error": f"Product {product_id} not found."}

            old_stock = inv.current_stock
            if op_type in ["STOCK_OUT", "USAGE", "SALE_DEDUCTION"]:
                if old_stock < quantity:
                    return {"success": False, "error": f"Insufficient stock. Available: {old_stock}, Requested: {quantity}."}
                new_stock = old_stock - quantity
                delta_qty = -quantity
            elif op_type in ["STOCK_IN", "RETURN", "PO_RECEIPT"]:
                new_stock = old_stock + quantity
                delta_qty = quantity
            elif op_type == "MANUAL_ADJUSTMENT":
                new_stock = old_stock + quantity
                if new_stock < 0:
                    return {"success": False, "error": "Adjustment would produce negative stock."}
                delta_qty = quantity
            elif op_type == "ADJUSTMENT":
                new_stock = quantity
                delta_qty = quantity - old_stock
            else:
                return {"success": False, "error": f"Invalid operation type: {op_type}"}

            now_iso = datetime.utcnow().isoformat()
            inv.current_stock = new_stock
            inv.last_updated = now_iso
            session.add(inv)

            txn = InventoryTransaction(
                transaction_id=f"TXN-{uuid.uuid4().hex[:8].upper()}",
                product_id=product_id,
                transaction_type=op_type,
                quantity=delta_qty,
                reason=reason or f"Manual {op_type}",
                notes=notes,
                user=user,
                transaction_date=now_iso,
            )
            session.add(txn)
            session.commit()

            return {
                "success": True,
                "product_id": product_id,
                "previous_stock": old_stock,
                "new_stock": new_stock,
                "transaction_id": txn.transaction_id,
            }

    @staticmethod
    def record_sale(product_id: str, quantity: int) -> Dict[str, Any]:
        if quantity <= 0:
            return {"success": False, "error": "Sale quantity must be at least 1."}

        with Session(engine) as session:
            inv_query = select(Inventory).where(Inventory.product_id == product_id)
            if not is_sqlite:
                inv_query = inv_query.with_for_update()
            inv = session.exec(inv_query).first()
            prod = session.exec(select(Product).where(Product.product_id == product_id)).first()
            if not prod or not inv:
                return {"success": False, "error": "Product not found."}

            if inv.current_stock < quantity:
                return {"success": False, "error": f"Insufficient stock! Available: {inv.current_stock}, Requested: {quantity}."}

            now_iso = datetime.utcnow().isoformat()
            inv.current_stock -= quantity
            inv.last_updated = now_iso
            session.add(inv)

            total_amt = round(prod.unit_price * quantity, 2)
            sale = Sale(
                sale_id=f"SL-{uuid.uuid4().hex[:8].upper()}",
                product_id=product_id,
                quantity_sold=quantity,
                unit_price=prod.unit_price,
                total_amount=total_amt,
                sale_date=now_iso,
            )
            session.add(sale)

            txn = InventoryTransaction(
                transaction_id=f"TXN-{uuid.uuid4().hex[:8].upper()}",
                product_id=product_id,
                transaction_type="SALE_DEDUCTION",
                quantity=-quantity,
                reason=f"Sale order {sale.sale_id}",
                notes=f"Customer checkout. Total: ${total_amt:.2f}",
                user="Sales Clerk",
                transaction_date=now_iso,
            )
            session.add(txn)
            session.commit()

            return {"success": True, "sale_id": sale.sale_id, "total_amount": total_amt, "remaining_stock": inv.current_stock}

    @staticmethod
    def generate_forecast(
        product_id: str,
        period: str = "30_DAYS",
        lookback_days: int = 30,
        method: str = "MOVING_AVERAGE",
    ) -> Dict[str, Any]:
        return compute_forecast(product_id, period, lookback_days, method=method)

    @staticmethod
    def get_reorder_recommendations(lead_time_days: int = 7) -> List[Dict[str, Any]]:
        return compute_reorder_recommendations(lead_time_days=lead_time_days)

    @staticmethod
    def reset_to_seed(create_backup: bool = False):
        reset_database(create_backup=create_backup)
