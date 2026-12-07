# StockCast — Inventory & Demand Forecasting System

A full-stack Python **Inventory Management, Sales Tracking, Procurement, and Demand Forecasting** web application built with **Reflex**, **SQLModel**, **Pandas/NumPy**, and **Neon Serverless PostgreSQL** (with automatic local SQLite fallback).

---

## Architecture Overview

StockCast runs as a unified Python application where Reflex compiles the React frontend and serves the stateful backend API over WebSockets/HTTP:

```text
┌──────────────┐       HTTP / WS        ┌──────────────────────────────────────┐
│   Browser    │ ─────────────────────▶ │  Caddy Reverse Proxy (:$PORT)        │
└──────────────┘                        │  ├─ Static SPA  ──▶ /srv             │
                                        │  └─ /_event*, /ping, /_upload*       │
                                        │         ──▶ Reflex Backend (:8000)   │
                                        └──────────────────┬───────────────────┘
                                                           │ SQLModel / SQLAlchemy 2.0
                                                           ▼
                                        ┌──────────────────────────────────────┐
                                        │  Neon Serverless PostgreSQL          │
                                        │  (or local SQLite inventory.db)      │
                                        └──────────────────────────────────────┘
```

---

## Application Modules (11 Views)

1. **Dashboard:** 8 live KPI cards (Total Products, Stock Units, Inventory Valuation in `₹`, Sales Revenue in `₹`, Low/Critical Stock counts, Pending POs, Forecasted Demand) + Recharts analytics (Forecast vs. Historical Sales, Category Distribution, Top Selling Products, Low Stock Alerts, Recent Transactions).
2. **Products:** Master SKU catalog with category/status/source filters, CSV export, and Admin-only Add / Edit / Delete modals (with referential integrity checks against Sales and Purchase Orders).
3. **Inventory:** Real-time stock ledger with manual adjustments (`STOCK_IN`, `STOCK_OUT`, `RETURN`, `MANUAL_ADJUSTMENT`) and full audited transaction history.
4. **Sales:** Atomic checkout workflow that validates available stock with row-level locking (`with_for_update()`), records `Sale` invoices in `₹`, deducts `Inventory`, and logs `SALE_DEDUCTION` transactions.
5. **Forecasting:** Demand forecasting engine supporting `7_DAYS`, `30_DAYS`, `90_DAYS`, and `6_MONTHS` horizons using **Moving Average** or **Simple Exponential Smoothing** ($\alpha = 0.3$), outputting MAE, RMSE, empirical accuracy, and 95% prediction intervals.
6. **Reorder Alerts:** Automated replenishment recommendations prioritizing `CRITICAL`, `HIGH`, `MEDIUM`, and `NORMAL` SKUs with one-click Purchase Order preparation.
7. **Purchase Orders:** End-to-end procurement lifecycle (`Pending` → `Approved` → `Ordered` → `Received` / `Cancelled`). Receiving a PO automatically increments stock and logs `PO_RECEIPT` transactions.
8. **Suppliers:** Authorized vendor directory with contact details, supplied item counts, and Admin-only Add / Edit / Delete controls.
9. **Reports & Analytics:** Cross-module filtering across products, sales, forecasts, and purchase orders with CSV exports.
10. **Database Explorer:** Live schema inspector displaying all table columns, primary/foreign keys, and sample records.
11. **Settings & M5 Import:** Import real-world M5 retail dataset subsets (automatically scaled to INR), inspect CSV directories, create SQLite backups, or reset the database to initial seed data (Admin-only).

---

## Role-Based Access Control (RBAC)

Access is gated by a PBKDF2-HMAC-SHA256 login screen (`users` table). Unauthenticated visitors cannot view or load application data.

| Action | Administrator | General User (Staff) |
|---|---|---|
| View Dashboard, Reports, DB Explorer, Forecasts | Yes | Yes |
| Record Sales & Stock Adjustments | Yes | Yes |
| Create Purchase Orders / Dispatch / Receive Goods | Yes | Yes |
| **Approve or Cancel Purchase Orders** | Yes | No |
| **Add / Edit / Delete Products & Suppliers** | Yes | No |
| **Import M5 Dataset, Backup, or Reset Database** | Yes | No |

### Default Accounts
Created automatically by `ensure_default_users()` in [`backend/database.py`](backend/database.py) if the `users` table is empty:
- **Administrator:** `admin` / `admin123` (override via `ADMIN_USERNAME` and `ADMIN_PASSWORD`)
- **General User:** `staff` / `staff123` (override via `STAFF_USERNAME` and `STAFF_PASSWORD`)

---

## Forecasting & Reorder Logic

- **Demand Forecasting ([`backend/forecasting.py`](backend/forecasting.py)):**
  - Anchors to the product's latest historical sale date and aggregates daily demand over a configurable lookback window (minimum 7 days).
  - Evaluates accuracy via chronological train-validation split (`MAE`, `RMSE`, and empirical accuracy score) with 95% confidence bounds (`ci_lower`, `ci_upper`).
- **Reorder Guidance ([`backend/reorder.py`](backend/reorder.py)):**
  - `Safety Stock = ceil(Reorder Level × 0.5)`
  - `Lead-Time Demand = ceil(Daily Demand × 7)`
  - `Target Stock = (2 × Reorder Level) + Lead-Time Demand + Safety Stock`
  - `Recommended Quantity = Target Stock - Current Stock`

---

## Database Schema

All 9 tables are defined in [`backend/models.py`](backend/models.py) using SQLModel and created automatically on startup by `init_db()` in [`backend/database.py`](backend/database.py) (`SQLModel.metadata.create_all(engine)` — no Prisma required):

| Table | Primary Key | Key Relationships & Purpose |
|---|---|---|
| `suppliers` | `supplier_id` | Vendor master directory |
| `products` | `product_id` | SKU catalog (`FK -> suppliers.supplier_id`) |
| `inventory` | `inventory_id` | 1:1 current stock balance (`FK -> products.product_id`, unique) |
| `sales` | `sale_id` | Outbound sales invoices (`FK -> products.product_id`) |
| `inventory_transactions` | `transaction_id` | Immutable stock movement audit log (`FK -> products.product_id`) |
| `forecasts` | `forecast_id` | Saved demand forecasts & error metrics (`FK -> products.product_id`) |
| `purchase_orders` | `po_id` | Procurement headers (`FK -> suppliers.supplier_id`) |
| `purchase_order_items` | `item_id` | PO line items (`FK -> purchase_orders.po_id`, `products.product_id`) |
| `users` | `username` | User accounts with salted PBKDF2 password hashes and roles |

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Frontend & App Server** | [Reflex](https://reflex.dev/) (`>=0.9.5`) |
| **ORM & Schema** | SQLModel (`>=0.0.14`) + SQLAlchemy (`>=2.0.0`) |
| **Database** | Neon Serverless PostgreSQL (`psycopg[binary]`, `psycopg2-binary`) / SQLite fallback |
| **Analytics & Forecasting** | Pandas (`>=2.0.0`), NumPy (`>=1.24.0`) |
| **Production Reverse Proxy** | Caddy + Docker (`Dockerfile`, `Caddyfile`, `start.sh`) |

---

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection string (Neon DB) or SQLite URI | `sqlite:///inventory.db` |
| `ADMIN_USERNAME` | Initial Administrator username | `admin` |
| `ADMIN_PASSWORD` | Initial Administrator password | `admin123` |
| `STAFF_USERNAME` | Initial General User username | `staff` |
| `STAFF_PASSWORD` | Initial General User password | `staff123` |
| `API_URL` | Public backend URL for Reflex client | `RENDER_EXTERNAL_URL` or `http://localhost:8000` |
| `DB_PATH` | Local SQLite filename when `DATABASE_URL` is unset | `inventory.db` |
| `BACKUP_DIR` | Directory for pre-migration / manual SQLite backups | `backups` |

---

## Local Setup & Running

1. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

2. **Create `backend/.env`:**
   ```env
   DATABASE_URL="postgresql://<user>:<password>@<neon-host>/neondb?sslmode=require"
   ADMIN_USERNAME="admin"
   ADMIN_PASSWORD="your-strong-admin-password"
   STAFF_USERNAME="staff"
   STAFF_PASSWORD="your-strong-staff-password"
   ```

3. **Run the application:**
   ```powershell
   python -m reflex run
   ```
   - Frontend: `http://localhost:3000`
   - Backend API: `http://localhost:8000`

---

## Running Tests

Tests run in isolation against a local SQLite database (`test_inventory.db`) so cloud data is never modified:

```powershell
python -m unittest discover tests
```

Test suites in [`tests/`](tests):
- `test_auth.py` — PBKDF2 password hashing, verification, default user seeding, and login rejection
- `test_srs_requirements.py` — Core inventory, sales, forecasting, reorder, and PO flows
- `test_enhanced_features.py` — M5 import, validation, and concurrency/edge cases

---

## Single-Container Deployment (Render)

The repository includes [`Dockerfile`](Dockerfile), [`Caddyfile`](Caddyfile), and [`start.sh`](start.sh) to serve both the static exported Reflex frontend and the FastAPI backend on Render's single `$PORT`:

1. Create a **Web Service** on Render connected to this GitHub repository (**Environment: Docker**).
2. Configure Environment Variables on Render:
   - `DATABASE_URL` (Neon PostgreSQL URI)
   - `ADMIN_PASSWORD` and `STAFF_PASSWORD`
3. Deploy — Docker exports the frontend to `/srv`, validates `Caddyfile`, and runs `start.sh` to start the Reflex backend on port `8000` behind Caddy on `$PORT`.
