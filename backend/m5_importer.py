"""M5 Forecasting dataset inspector, preprocessor, and SQLite batch importer.

Handles wide-to-long transformation of Kaggle M5 CSV files:
- sales_train_validation.csv (required)
- calendar.csv (required)
- sell_prices.csv (optional, used for unit price mapping when available)

Real historical sales are tagged with data_source='M5_REAL'.
Operational fields not present in M5 (suppliers, initial stock, reorder levels)
are clearly tagged as sample operational defaults.
"""
from __future__ import annotations

import math
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sqlmodel import Session, select

from .database import create_database_backup, engine, ensure_schema_migrations
from .models import Inventory, InventoryTransaction, Product, Sale, Supplier

DEFAULT_M5_DIRS = [Path("data/m5"), Path("data"), Path(".")]

M5_SAMPLE_SUPPLIERS = {
    "FOODS": {
        "supplier_id": "SUP-M5-FOODS",
        "supplier_name": "Sample Foods Distribution (M5 Demo)",
        "contact_person": "Sample Coordinator",
        "email": "sample-foods@demo.local",
        "phone": "N/A (Sample)",
        "address": "Sample Regional Hub — M5 Store Supply",
        "notes": "Sample operational vendor for imported M5 FOODS items (not actual Walmart supplier data).",
        "data_source": "SAMPLE",
    },
    "HOBBIES": {
        "supplier_id": "SUP-M5-HOBBIES",
        "supplier_name": "Sample Hobbies Wholesale (M5 Demo)",
        "contact_person": "Sample Coordinator",
        "email": "sample-hobbies@demo.local",
        "phone": "N/A (Sample)",
        "address": "Sample Regional Hub — M5 Store Supply",
        "notes": "Sample operational vendor for imported M5 HOBBIES items (not actual Walmart supplier data).",
        "data_source": "SAMPLE",
    },
    "HOUSEHOLD": {
        "supplier_id": "SUP-M5-HOUSEHOLD",
        "supplier_name": "Sample Household Goods (M5 Demo)",
        "contact_person": "Sample Coordinator",
        "email": "sample-household@demo.local",
        "phone": "N/A (Sample)",
        "address": "Sample Regional Hub — M5 Store Supply",
        "notes": "Sample operational vendor for imported M5 HOUSEHOLD items (not actual Walmart supplier data).",
        "data_source": "SAMPLE",
    },
}


def resolve_m5_files(data_dir: Optional[str] = None) -> Dict[str, Optional[Path]]:
    """Locate M5 CSV files in the requested directory or standard fallback paths."""
    search_dirs: List[Path] = []
    if data_dir and data_dir.strip():
        search_dirs.append(Path(data_dir.strip()))
    for d in DEFAULT_M5_DIRS:
        if d not in search_dirs:
            search_dirs.append(d)

    resolved: Dict[str, Optional[Path]] = {
        "sales_train_validation.csv": None,
        "calendar.csv": None,
        "sell_prices.csv": None,
        "resolved_dir": None,
    }

    for folder in search_dirs:
        if not folder.exists() or not folder.is_dir():
            continue
        stv = folder / "sales_train_validation.csv"
        cal = folder / "calendar.csv"
        prices = folder / "sell_prices.csv"
        if stv.exists() or cal.exists():
            resolved["resolved_dir"] = folder
            if stv.exists():
                resolved["sales_train_validation.csv"] = stv
            if cal.exists():
                resolved["calendar.csv"] = cal
            if prices.exists():
                resolved["sell_prices.csv"] = prices
            break

    return resolved


def inspect_m5_files(data_dir: Optional[str] = None) -> Dict[str, Any]:
    """Inspect M5 CSV files without loading the full dataset into memory."""
    files = resolve_m5_files(data_dir)
    stv_path = files["sales_train_validation.csv"]
    cal_path = files["calendar.csv"]
    prices_path = files["sell_prices.csv"]

    result: Dict[str, Any] = {
        "ready": False,
        "resolved_dir": str(files["resolved_dir"] or (data_dir or "data/m5")),
        "has_sales_file": stv_path is not None,
        "has_calendar_file": cal_path is not None,
        "has_prices_file": prices_path is not None,
        "stores": [],
        "categories": [],
        "day_columns_count": 0,
        "date_min": "",
        "date_max": "",
        "sales_columns_preview": [],
        "calendar_columns": [],
        "prices_columns": [],
        "errors": [],
    }

    if not stv_path:
        result["errors"].append("Missing sales_train_validation.csv")
    if not cal_path:
        result["errors"].append("Missing calendar.csv")
    if result["errors"]:
        return result

    try:
        cal_df = pd.read_csv(cal_path, usecols=lambda c: c in {"d", "date", "wm_yr_wk"})
        result["calendar_columns"] = list(pd.read_csv(cal_path, nrows=0).columns)
        if not {"d", "date"}.issubset(cal_df.columns):
            result["errors"].append("calendar.csv must contain 'd' and 'date' columns.")
            return result
        parsed_dates = pd.to_datetime(cal_df["date"], errors="coerce").dropna()
        if not parsed_dates.empty:
            result["date_min"] = parsed_dates.min().strftime("%Y-%m-%d")
            result["date_max"] = parsed_dates.max().strftime("%Y-%m-%d")

        stv_header = list(pd.read_csv(stv_path, nrows=0).columns)
        required_meta = {"id", "item_id", "dept_id", "cat_id", "store_id"}
        if not required_meta.issubset(stv_header):
            missing = sorted(required_meta - set(stv_header))
            result["errors"].append(f"sales_train_validation.csv missing columns: {missing}")
            return result

        d_cols = [c for c in stv_header if c.startswith("d_") and c[2:].isdigit()]
        result["day_columns_count"] = len(d_cols)
        result["sales_columns_preview"] = stv_header[:10] + (["...", d_cols[-1]] if d_cols else [])

        stores_set = set()
        cats_set = set()
        for chunk in pd.read_csv(stv_path, usecols=["store_id", "cat_id"], chunksize=10000):
            stores_set.update(chunk["store_id"].dropna().astype(str).unique().tolist())
            cats_set.update(chunk["cat_id"].dropna().astype(str).unique().tolist())
        result["stores"] = sorted(stores_set)
        result["categories"] = sorted(cats_set)

        if prices_path:
            result["prices_columns"] = list(pd.read_csv(prices_path, nrows=0).columns)

        result["ready"] = len(d_cols) > 0 and len(result["stores"]) > 0
        return result
    except Exception as exc:
        result["errors"].append(f"Inspection failed: {exc}")
        return result


def _select_balanced_products(df_store: pd.DataFrame, d_cols: List[str], num_products: int) -> pd.DataFrame:
    """Select an active, category-balanced subset of products from the chosen store."""
    df_store = df_store.copy()
    numeric_sales = df_store[d_cols].apply(pd.to_numeric, errors="coerce").fillna(0.0)
    df_store["_total_vol"] = numeric_sales.clip(lower=0).sum(axis=1)
    df_store["_active_days"] = (numeric_sales > 0).sum(axis=1)

    active = df_store[df_store["_total_vol"] > 0].copy()
    if active.empty:
        return df_store.head(num_products)

    categories = sorted(active["cat_id"].dropna().unique().tolist())
    per_cat = max(1, math.ceil(num_products / max(1, len(categories))))

    selected_parts: List[pd.DataFrame] = []
    for cat in categories:
        cat_rows = active[active["cat_id"] == cat].sort_values(
            by=["_active_days", "_total_vol"], ascending=[False, False]
        )
        selected_parts.append(cat_rows.head(per_cat))

    combined = pd.concat(selected_parts, ignore_index=True).drop_duplicates(subset=["item_id"])
    if len(combined) < num_products:
        remaining = active[~active["item_id"].isin(combined["item_id"])].sort_values(
            by=["_active_days", "_total_vol"], ascending=[False, False]
        )
        combined = pd.concat([combined, remaining.head(num_products - len(combined))], ignore_index=True)

    return combined.head(num_products)


def _load_sell_prices(
    prices_path: Optional[Path],
    store_id: str,
    item_ids: List[str],
) -> Optional[pd.DataFrame]:
    """Stream sell_prices.csv filtering to the selected store and items."""
    if not prices_path or not prices_path.exists():
        return None
    header = set(pd.read_csv(prices_path, nrows=0).columns)
    if not {"store_id", "item_id", "wm_yr_wk", "sell_price"}.issubset(header):
        return None

    item_set = set(item_ids)
    matched: List[pd.DataFrame] = []
    for chunk in pd.read_csv(
        prices_path,
        usecols=["store_id", "item_id", "wm_yr_wk", "sell_price"],
        chunksize=50000,
    ):
        sub = chunk[(chunk["store_id"] == store_id) & (chunk["item_id"].isin(item_set))]
        if not sub.empty:
            matched.append(sub)

    if not matched:
        return None
    prices_df = pd.concat(matched, ignore_index=True)
    prices_df["sell_price"] = pd.to_numeric(prices_df["sell_price"], errors="coerce")
    prices_df = prices_df.dropna(subset=["sell_price"])
    return prices_df[prices_df["sell_price"] >= 0]


def import_m5_subset(
    data_dir: Optional[str] = None,
    store_id: str = "CA_1",
    num_products: int = 30,
    history_days: int = 365,
) -> Dict[str, Any]:
    """Preprocess and batch-import a manageable subset of M5 CSV sales into SQLite."""
    ensure_schema_migrations()
    inspection = inspect_m5_files(data_dir)
    if not inspection["ready"]:
        return {
            "success": False,
            "error": "; ".join(inspection["errors"]) or "M5 CSV files not found or invalid.",
            "inspection": inspection,
        }

    files = resolve_m5_files(data_dir)
    stv_path = files["sales_train_validation.csv"]
    cal_path = files["calendar.csv"]
    prices_path = files["sell_prices.csv"]
    assert stv_path is not None and cal_path is not None

    if store_id not in inspection["stores"]:
        store_id = inspection["stores"][0]

    num_products = max(5, min(int(num_products), 100))
    history_days = max(30, min(int(history_days), 1095))

    # 1. Backup existing database before bulk import
    backup_path = create_database_backup("pre_m5_import")

    # 2. Load and validate calendar.csv
    cal_cols = ["d", "date"] + (
        ["wm_yr_wk"] if "wm_yr_wk" in inspection["calendar_columns"] else []
    )
    cal_df = pd.read_csv(cal_path, usecols=cal_cols)
    cal_rows_raw = len(cal_df)
    cal_df["parsed_date"] = pd.to_datetime(cal_df["date"], errors="coerce")
    invalid_dates_count = int(cal_df["parsed_date"].isna().sum())
    cal_df = cal_df.dropna(subset=["d", "parsed_date"]).drop_duplicates(subset=["d"])
    cal_df["sale_date"] = cal_df["parsed_date"].dt.strftime("%Y-%m-%d")

    stv_header = list(pd.read_csv(stv_path, nrows=0).columns)
    all_d_cols = sorted(
        [c for c in stv_header if c.startswith("d_") and c[2:].isdigit()],
        key=lambda c: int(c[2:]),
    )
    valid_d_set = set(cal_df["d"].astype(str))
    usable_d_cols = [c for c in all_d_cols if c in valid_d_set]
    selected_d_cols = usable_d_cols[-history_days:]
    if not selected_d_cols:
        return {"success": False, "error": "No overlapping d_* day columns between sales and calendar CSVs."}

    meta_cols = ["id", "item_id", "dept_id", "cat_id", "store_id", "state_id"]
    use_cols = [c for c in meta_cols if c in stv_header] + selected_d_cols

    # 3. Stream sales_train_validation.csv filtered by store_id
    store_chunks: List[pd.DataFrame] = []
    rows_scanned = 0
    for chunk in pd.read_csv(stv_path, usecols=use_cols, chunksize=5000):
        rows_scanned += len(chunk)
        filtered = chunk[chunk["store_id"] == store_id]
        if not filtered.empty:
            store_chunks.append(filtered)

    if not store_chunks:
        return {"success": False, "error": f"No rows found for store_id '{store_id}'."}

    df_store = pd.concat(store_chunks, ignore_index=True)
    missing_meta_dropped = int(df_store[["item_id", "cat_id", "store_id"]].isna().any(axis=1).sum())
    df_store = df_store.dropna(subset=["item_id", "cat_id", "store_id"])

    selected_df = _select_balanced_products(df_store, selected_d_cols, num_products)
    selected_items = selected_df["item_id"].astype(str).tolist()

    # 4. Wide-to-long melt
    id_vars = [c for c in meta_cols if c in selected_df.columns]
    long_df = selected_df[id_vars + selected_d_cols].melt(
        id_vars=id_vars,
        value_vars=selected_d_cols,
        var_name="d",
        value_name="quantity_raw",
    )

    long_df["quantity_num"] = pd.to_numeric(long_df["quantity_raw"], errors="coerce")
    missing_qty_count = int(long_df["quantity_num"].isna().sum())
    negative_qty_count = int((long_df["quantity_num"] < 0).sum())
    long_df = long_df.dropna(subset=["quantity_num"])
    long_df = long_df[long_df["quantity_num"] >= 0].copy()
    long_df["quantity_sold"] = long_df["quantity_num"].astype(int)

    # Merge calendar dates
    long_df = long_df.merge(cal_df[["d", "sale_date"] + (["wm_yr_wk"] if "wm_yr_wk" in cal_df.columns else [])], on="d", how="inner")

    # Deduplicate (item_id, store_id, sale_date)
    before_dedup = len(long_df)
    long_df = long_df.drop_duplicates(subset=["item_id", "store_id", "sale_date"], keep="first")
    duplicates_removed = before_dedup - len(long_df)

    # Optional sell_prices join
    prices_df = _load_sell_prices(prices_path, store_id, selected_items)
    if prices_df is not None and "wm_yr_wk" in long_df.columns:
        long_df = long_df.merge(
            prices_df,
            on=["store_id", "item_id", "wm_yr_wk"],
            how="left",
        )
        latest_price_map = (
            prices_df.sort_values("wm_yr_wk")
            .groupby("item_id")["sell_price"]
            .last()
            .to_dict()
        )
        long_df["unit_price"] = long_df["sell_price"].fillna(
            long_df["item_id"].map(latest_price_map)
        ).fillna(0.0)
    else:
        latest_price_map = {}
        long_df["unit_price"] = 0.0

    long_df["product_id"] = "M5-" + long_df["item_id"].astype(str) + "-" + long_df["store_id"].astype(str)

    # 5. Persist into SQLite in batches while keeping existing SAMPLE records intact
    now_iso = datetime.utcnow().isoformat()
    products_inserted = 0
    products_skipped = 0
    sales_inserted = 0

    with Session(engine) as session:
        existing_supps = {s.supplier_id for s in session.exec(select(Supplier)).all()}
        for cat_key, sup_data in M5_SAMPLE_SUPPLIERS.items():
            if sup_data["supplier_id"] not in existing_supps:
                session.add(Supplier(**sup_data, created_at=now_iso))
                existing_supps.add(sup_data["supplier_id"])
        session.commit()

        existing_prod_ids = {p.product_id for p in session.exec(select(Product)).all()}
        existing_sale_ids = {s.sale_id for s in session.exec(select(Sale)).all()}

        # Compute summary per selected product for realistic sample stock/reorder defaults
        prod_stats = (
            long_df.groupby("product_id")["quantity_sold"]
            .agg(["mean", "sum"])
            .to_dict("index")
        )

        new_products: List[Product] = []
        new_invs: List[Inventory] = []
        new_txns: List[InventoryTransaction] = []

        for _, row in selected_df.iterrows():
            item_id = str(row["item_id"])
            dept_id = str(row.get("dept_id", ""))
            cat_id = str(row["cat_id"])
            pid = f"M5-{item_id}-{store_id}"

            if pid in existing_prod_ids:
                products_skipped += 1
                continue

            supplier_id = M5_SAMPLE_SUPPLIERS.get(cat_id, M5_SAMPLE_SUPPLIERS["FOODS"])["supplier_id"]
            unit_price = round(float(latest_price_map.get(item_id, 0.0)) * 83.0, 2)

            mean_daily = float(prod_stats.get(pid, {}).get("mean", 1.0))
            reorder_lvl = max(5, int(math.ceil(mean_daily * 7)))
            # Sample baseline stock clearly marked as non-Walmart demo inventory
            sample_stock = max(0, int(math.ceil(mean_daily * 14)))

            prod = Product(
                product_id=pid,
                product_name=f"{item_id} ({store_id})",
                category=cat_id,
                description=(
                    f"Real M5 item {item_id} | Store: {store_id} | Dept: {dept_id}. "
                    "Sales are real M5 records; stock, reorder level & supplier are sample operational defaults."
                ),
                unit_price=unit_price,
                reorder_level=reorder_lvl,
                supplier_id=supplier_id,
                data_source="M5_REAL",
                store_id=store_id,
                department=dept_id,
                created_at=now_iso,
                updated_at=now_iso,
            )
            new_products.append(prod)
            new_invs.append(
                Inventory(
                    inventory_id=f"INV-{pid[:24]}",
                    product_id=pid,
                    current_stock=sample_stock,
                    last_updated=now_iso,
                )
            )
            new_txns.append(
                InventoryTransaction(
                    transaction_id=f"TXN-M5INIT-{item_id}-{store_id}",
                    product_id=pid,
                    transaction_type="STOCK_IN",
                    quantity=sample_stock,
                    transaction_date=now_iso,
                    reason="Sample initial stock for M5 catalog item",
                    notes="Sample operational stock (M5 dataset does not provide Walmart inventory levels)",
                    user="M5 Importer (Sample Stock)",
                )
            )
            existing_prod_ids.add(pid)
            products_inserted += 1

        if new_products:
            session.add_all(new_products)
            session.commit()
            session.add_all(new_invs)
            session.add_all(new_txns)
            session.commit()

        # Store non-zero daily sales records into sales table
        positive_sales = long_df[long_df["quantity_sold"] > 0].copy()
        batch: List[Sale] = []
        for row in positive_sales.itertuples(index=False):
            sale_id = f"M5S-{row.item_id}-{row.store_id}-{row.sale_date}"
            if sale_id in existing_sale_ids:
                continue
            qty = int(row.quantity_sold)
            u_price = round(float(row.unit_price) * 83.0, 2)
            total_amt = round(qty * u_price, 2)
            batch.append(
                Sale(
                    sale_id=sale_id,
                    product_id=str(row.product_id),
                    quantity_sold=qty,
                    unit_price=u_price,
                    total_amount=total_amt,
                    sale_date=f"{row.sale_date}T00:00:00Z",
                    data_source="M5_REAL",
                )
            )
            existing_sale_ids.add(sale_id)
            sales_inserted += 1

            if len(batch) >= 1000:
                session.add_all(batch)
                session.commit()
                batch.clear()

        if batch:
            session.add_all(batch)
            session.commit()

    return {
        "success": True,
        "backup_path": backup_path,
        "store_id": store_id,
        "products_inserted": products_inserted,
        "products_skipped": products_skipped,
        "sales_inserted": sales_inserted,
        "date_range": f"{long_df['sale_date'].min()} to {long_df['sale_date'].max()}" if not long_df.empty else "",
        "used_sell_prices": prices_df is not None,
        "validation": {
            "calendar_rows": cal_rows_raw,
            "rows_scanned": rows_scanned,
            "invalid_dates_dropped": invalid_dates_count,
            "missing_meta_dropped": missing_meta_dropped,
            "missing_qty_dropped": missing_qty_count,
            "negative_qty_dropped": negative_qty_count,
            "duplicates_removed": duplicates_removed,
        },
    }
