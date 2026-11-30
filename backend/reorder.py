"""Automated reorder recommendation engine."""
import math
from datetime import datetime, timedelta
from typing import Any, Dict, List

from sqlmodel import Session, select

from .database import engine
from .models import Inventory, Product, PurchaseOrder, PurchaseOrderItem, Sale, Supplier


def compute_reorder_recommendations(lead_time_days: int = 7) -> List[Dict[str, Any]]:
    """Calculate restock requirements across catalog products using SQLite sales velocity."""
    results: List[Dict[str, Any]] = []
    priority_order = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "NORMAL": 1}

    with Session(engine) as session:
        products = session.exec(select(Product)).all()
        suppliers_map = {
            s.supplier_id: s.supplier_name for s in session.exec(select(Supplier)).all()
        }
        inventory_map = {
            i.product_id: i.current_stock for i in session.exec(select(Inventory)).all()
        }
        # Query lightweight column tuples rather than hydrating full ORM entity objects across the network
        sales_records = session.exec(
            select(Sale.product_id, Sale.sale_date, Sale.quantity_sold)
        ).all()

        # Open POs check
        open_pos = session.exec(
            select(PurchaseOrder).where(
                PurchaseOrder.status.in_(["Pending", "Approved", "Ordered"])
            )
        ).all()
        open_po_ids = [po.po_id for po in open_pos]
        ordered_products = (
            {
                poi.product_id
                for poi in session.exec(
                    select(PurchaseOrderItem).where(
                        PurchaseOrderItem.po_id.in_(open_po_ids)
                    )
                ).all()
            }
            if open_po_ids
            else set()
        )

        # Group sales by product so each product anchors to its latest sale date
        sales_by_product: Dict[str, List[tuple]] = {}
        for pid, s_date, qty in sales_records:
            sales_by_product.setdefault(pid, []).append((s_date, qty))

        for p in products:
            current_stock = inventory_map.get(p.product_id, 0)
            supplier_name = suppliers_map.get(p.supplier_id, "Unknown Supplier")

            prod_sales = sales_by_product.get(p.product_id, [])
            if prod_sales:
                latest_str = max(s[0][:10] for s in prod_sales)
                try:
                    anchor_dt = datetime.strptime(latest_str, "%Y-%m-%d")
                except ValueError:
                    anchor_dt = datetime.utcnow()
                cutoff_str = (anchor_dt - timedelta(days=30)).strftime("%Y-%m-%d")
                total_sold = sum(
                    s[1] for s in prod_sales if s[0][:10] >= cutoff_str
                )
            else:
                total_sold = 0

            daily_demand = total_sold / 30.0
            forecasted_30d = max(
                math.ceil(daily_demand * 30), math.ceil(p.reorder_level * 1.2)
            )
            lead_time_demand = math.ceil(daily_demand * lead_time_days)
            safety_stock = math.ceil(p.reorder_level * 0.5)

            target_stock = p.reorder_level * 2 + lead_time_demand + safety_stock
            recommended_qty = max(0, target_stock - current_stock)

            priority = "NORMAL"
            if current_stock == 0 or current_stock <= p.reorder_level * 0.5:
                priority = "CRITICAL"
            elif current_stock <= p.reorder_level:
                priority = "HIGH"
            elif (
                current_stock <= p.reorder_level * 1.5
                or current_stock < forecasted_30d
            ):
                priority = "MEDIUM"

            status = "ORDERED" if p.product_id in ordered_products else "PENDING_REVIEW"

            if priority != "NORMAL" or recommended_qty > 0:
                results.append(
                    {
                        "product_id": p.product_id,
                        "product_name": p.product_name,
                        "category": p.category,
                        "data_source": getattr(p, "data_source", "SAMPLE"),
                        "current_stock": current_stock,
                        "reorder_level": p.reorder_level,
                        "safety_stock": safety_stock,
                        "lead_time_demand": lead_time_demand,
                        "target_stock": target_stock,
                        "forecasted_demand": forecasted_30d,
                        "recommended_quantity": (
                            recommended_qty if recommended_qty > 0 else p.reorder_level
                        ),
                        "supplier_id": p.supplier_id,
                        "supplier_name": supplier_name,
                        "priority": priority,
                        "status": status,
                        "lead_time_days": lead_time_days,
                    }
                )

    return sorted(
        results, key=lambda x: priority_order.get(x["priority"], 0), reverse=True
    )
