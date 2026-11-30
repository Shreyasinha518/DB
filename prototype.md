# Inventory Forecasting Database Prototype Specification & Documentation

**Project Title:** Inventory Forecasting Database  
**Author / Academic Attribution:** Shreya Sinha, Techno Main Salt Lake (Approved Version 1.1, 27/11/2026)  
**Target Environment:** Full-Stack Python Web (Reflex + SQLModel + SQLite)  
**Persistence Architecture:** Relational SQLite Database Engine with SQLModel ORM, transactional concurrency management & mathematical moving-average forecasting  

---

## 1. Executive Summary & SRS Alignment

This prototype realizes the **Inventory Forecasting Database** software engineering & DBMS project. It addresses the fundamental flaw of legacy spreadsheets and static billing software: the lack of forward-looking demand estimation coupled with transactional inventory tracking.

### Core Objectives:
1. Provide a single source of truth for stock quantities, transactional stock movements (Stock In, Stock Out, Returns, Adjustments), sales logs, purchase orders, and supplier relations.
2. Automate low-stock alerts based on user-configured reorder thresholds.
3. Compute data-driven demand forecasts using moving-average historical sales aggregation (7-day, 30-day, 90-day, 6-month windows) without generating arbitrary or synthetic random figures.
4. Generate intelligent reorder recommendations linking supplier lead times, current inventory, and projected stockout risk.
5. Provide a transparent **Database Explorer** with interactive Entity-Relationship Diagrams (ERD), full schema inspection (Data Types, PKs, FKs, Nullability, Defaults), live table querying, sorting, filtering, and statistical aggregation.

---

## 2. Design System & Theme Specifications

The application strictly implements a **Full Dark Theme** tailored for mission-critical enterprise database operations:

| Element | Hex Code | Purpose / Application |
|---|---|---|
| **Main Background** | `#090B0F` | Outer application container & page body |
| **Sidebar Background** | `#0D1016` | Persistent navigation rail |
| **Card Background** | `#151922` | Metrics widgets, dashboards, modal dialogues |
| **Table Background** | `#11151C` | Data grid headers, body rows, inspection views |
| **Border / Dividers** | `#272D37` | High-contrast structural boundaries (1px solid) |
| **Primary Text** | `#FFFFFF` | Headings, primary cell values, bold labels |
| **Secondary Text** | `#9CA3AF` | Subtitles, metadata, timestamps, input placeholders |
| **Success / Green** | `#16A34A` | Stock In, Healthy stock, Approved/Received states |
| **Danger / Red** | `#DC2626` | Stock Out, Critical/Out of Stock alerts, Deletions |
| **Accent / White** | `#FFFFFF` | Primary actions, Search, Export, Generate Report |

### Semantic Button Rules
- **White Buttons** (`bg-white text-black hover:bg-neutral-200`): Primary actions (e.g., Save, Add Product, Search, Generate Report, New Order).
- **Green Buttons** (`bg-[#16A34A] text-white hover:bg-green-700`): Stock In, Confirm, Approve, Mark as Received.
- **Red Buttons** (`bg-[#DC2626] text-white hover:bg-red-700`): Stock Out, Delete, Critical alerts, Cancel Order.
- **Dark / Transparent Buttons** (`bg-[#151922] border border-[#272D37] text-gray-300 hover:bg-[#272D37]`): Cancel, Modal dismiss, Secondary actions.

---

## 3. Relational Database Schema & Architecture

The database engine adheres to 3NF (Third Normal Form) relational standards with strict foreign key integrity, uniqueness constraints, and transaction atomicity.

```mermaid
erDiagram
    SUPPLIERS ||--o{ PRODUCTS : "supplies"
    SUPPLIERS ||--o{ PURCHASE_ORDERS : "receives"
    PRODUCTS ||--|| INVENTORY : "maintains balance"
    PRODUCTS ||--o{ SALES : "generates"
    PRODUCTS ||--o{ INVENTORY_TRANSACTIONS : "logs movement"
    PRODUCTS ||--o{ FORECASTS : "has"
    PRODUCTS ||--o{ PURCHASE_ORDER_ITEMS : "included in"
    PURCHASE_ORDERS ||--|{ PURCHASE_ORDER_ITEMS : "contains"

    SUPPLIERS {
        string supplier_id PK
        string supplier_name
        string contact_person
        string email
        string phone
        string address
        string created_at
    }

    PRODUCTS {
        string product_id PK
        string product_name
        string category
        string description
        float unit_price
        int reorder_level
        string supplier_id FK
        string created_at
        string updated_at
    }

    INVENTORY {
        string inventory_id PK
        string product_id FK, UK
        int current_stock
        string last_updated
    }

    SALES {
        string sale_id PK
        string product_id FK
        int quantity_sold
        float unit_price
        float total_amount
        string sale_date
    }

    INVENTORY_TRANSACTIONS {
        string transaction_id PK
        string product_id FK
        string transaction_type
        int quantity
        string transaction_date
        string reason
        string notes
    }

    FORECASTS {
        string forecast_id PK
        string product_id FK
        string forecast_period
        string historical_period
        float predicted_demand
        string generated_at
    }

    PURCHASE_ORDERS {
        string po_id PK
        string supplier_id FK
        string order_date
        string expected_delivery
        string status
        float total_amount
    }

    PURCHASE_ORDER_ITEMS {
        string item_id PK
        string po_id FK
        string product_id FK
        int quantity
        float unit_price
        float subtotal
    }
```

### Data Dictionary & Integrity Rules:
1. **Referential Integrity**: Deleting a product checks for dependent sales or inventory records.
2. **Stock Invariant**: `current_stock >= 0`. Any sale, manual adjustment, or stock-out operation that would yield negative stock is rejected and rolled back.
3. **Atomic Multi-Entity Updates**:
   - `recordSale`: Inserts `SALES` row, updates `INVENTORY.current_stock`, logs an `INVENTORY_TRANSACTIONS` (type: `SALE_DEDUCTION`), and updates real-time analytics.
   - `receivePurchaseOrder`: Updates `PURCHASE_ORDERS.status` to `Received`, increments `INVENTORY.current_stock` for each item, and logs corresponding `STOCK_IN` transaction records. Idempotency guarantees prevent duplicate stock additions.

---

## 4. Complete Functional Modules (11 Modules Implemented)

### 4.1 Module 1: Dashboard
- **Executive KPI Cards**: Total Products, Total Stock Units, Inventory Value ($), Total Sales ($), Low Stock Items, Out of Stock Items, Pending Purchase Orders, Forecasted Demand Units.
- **Stock Distribution Chart**: Healthy vs Low vs Out of Stock breakdown.
- **Sales Trend**: Interactive multi-interval view (7 days, 30 days, 12 months).
- **Demand Forecast Chart**: Dual-series visualization comparing actual historical daily sales against predicted demand curves.
- **Category Distribution**: Donut breakdown of inventory share across departments.
- **Inventory Movement**: Bar chart comparing Stock In, Stock Out, Returns, and Adjustments.
- **Recent Transaction Feed**: Live tabular log of recent database activity with user audit trail.
- **Low Stock Priority Alerts**: Direct callouts for items breaching reorder thresholds.

### 4.2 Module 2: Product Management
- Searchable, sortable, paginated data table.
- Multi-criteria filtering by category and stock health.
- Full CRUD operations:
  - Add Product with strict ID uniqueness, non-negative price, non-negative initial stock, and required supplier selection.
  - Edit Product with immediate foreign key re-validation.
  - Delete Product with confirmation dialog and foreign key constraint safeguard.
- Product Details Drawer / Modal showing item history, associated supplier, and sales velocity.
- CSV export for reporting and analysis.

### 4.3 Module 3: Inventory Management
- Dedicated stock balance monitoring grid (`available_stock`, `reorder_level`, status badges).
- Standardized stock operations:
  - **Stock In**: Replenishment from supplier or inbound receipt.
  - **Stock Out**: Usage, dispatch, or internal shrinkage.
  - **Return**: Customer return processing back into active stock.
  - **Manual Adjustment**: Stock take reconciliation with mandatory reason & audit notes.
- Historical stock movement log with transaction type filters and keyword search.

### 4.4 Module 4: Low Stock Alert System
- Dynamic categorization into 4 alert tiers:
  - `GREEN`: Healthy Stock (`stock > reorder_level * 1.5`)
  - `YELLOW`: Approaching Reorder (`reorder_level < stock <= reorder_level * 1.5`)
  - `RED`: Critical Low Stock (`0 < stock <= reorder_level`)
  - `DARK RED`: Out of Stock (`stock == 0`)
- Dedicated alert dashboard with priority sorting and direct "Create Purchase Order" action shortcut.

### 4.5 Module 5: Sales Management
- Sales transaction registration:
  - Automatic product pricing lookup.
  - Quantity entry with real-time stock balance validation.
  - Immediate stock deduction and transaction recording.
- Filterable sales ledger with customer/date breakdowns and CSV export.

### 4.6 Module 6: Demand Forecasting
- Mathematical model: Transparent Moving Average over selected lookback window ($7$, $30$, $90$, or $180$ days).
- Formula:
  $$\text{Daily Velocity} = \frac{\sum_{i=1}^{N} \text{Quantity Sold}_i}{N}$$
  $$\text{Projected Demand} = \lceil \text{Daily Velocity} \times \text{Forecast Horizon Days} \rceil$$
- Safety Stock and Stockout Shortage Calculation:
  $$\text{Stock Shortage} = \max(0, \text{Projected Demand} - \text{Current Stock})$$
- Visualization: Multi-line chart juxtaposing actual historical velocity and projected trajectory.
- Forecast history log recording generated forecasts with parameters and outputs.

### 4.7 Module 7: Reorder Recommendations
- Automated calculation table listing all products needing replenishment.
- Priority ranking:
  - `CRITICAL`: Out of stock or current stock <= 25% of reorder level.
  - `HIGH`: Current stock <= 100% of reorder level.
  - `MEDIUM`: Projected demand within forecast horizon exceeds current stock.
  - `NORMAL`: Stock adequate.
- One-click transformation of recommendation into a structured Purchase Order.

### 4.8 Module 8: Purchase Order Management
- Multi-item Purchase Order creation with supplier selection, date calculation, and itemized subtotal generation.
- Lifecycle state transitions: `Draft` → `Pending` → `Approved` → `Ordered` → `Received` or `Cancelled`.
- **Atomic Receiving Workflow**: Marking a PO as `Received` automatically replenishes inventory for all line items, writes transactional receipts, and seals the PO against duplicate execution.

### 4.9 Module 9: Supplier Management
- Full Supplier registry with contact person, email, phone, physical address, and linked catalog products.
- View all active purchase orders and historical fulfillment records per supplier.
- Add / Edit / Remove suppliers with referential integrity protection.

### 4.10 Module 10: Reports & Analytics
- Comprehensive report generator supporting:
  - **Inventory Movement Report**: Opening balance, In, Out, Returns, Adjustments, Closing balance.
  - **Sales Performance Report**: Revenue, units sold, top performing categories.
  - **Demand Variance Report**: Historical sales vs predicted demand.
  - **Stock Health Report**: Valuation, turnover rate, breakdown by health status.
  - **Procurement & PO Report**: Order values, fulfillment rates, supplier lead metrics.
- Export to CSV and formatted browser Print capabilities.

### 4.11 Module 11: Database Explorer & ERD Visualizer
- Visual Entity-Relationship Diagram (ERD) mapping primary and foreign keys across all 8 tables.
- Interactive Table Browser:
  - Select any table (`products`, `suppliers`, `sales`, `inventory`, `inventory_transactions`, `forecasts`, `purchase_orders`, `purchase_order_items`).
  - View column names, relational types, PK/FK flags, nullability, and defaults.
  - Live data grid with pagination, sorting, text search, and record counts.
- Database Engine Statistics (total tables, total row count, storage estimation, foreign key integrity audit).

---

## 5. Non-Functional Requirements Verification

1. **Correctness**: 100% adherence to stock invariants (`stock >= 0`), strict mathematical forecast projection, and transactional consistency.
2. **Efficiency**: In-memory relational index structures ensure sub-50ms query latency for search, sorting, and charting.
3. **Usability**: Fully guided dark UI with toast notifications, confirmation modals, intuitive breadcrumbs, and zero jargon barriers.
4. **Reliability**: Graceful error handling with state rollback on invalid inputs; persistent localStorage recovery across browser refreshes.
5. **Maintainability & Portability**: Clean React/TypeScript separation into distinct database services, models, components, and views; zero proprietary platform lock-in.

---

## 6. Seed Data Specifications

The prototype initializes with a rich, realistic enterprise dataset:
- **22 Products** across 6 standard categories (*Electronics, Grocery, Clothing, Office Supplies, Home & Kitchen, Healthcare*) with deliberate variance in stock health (Healthy, Low Stock, Critical, and Out of Stock).
- **8 Vetted Suppliers** with realistic contact info and geographic coverage.
- **60+ Historical Sales Records** spanning multiple weeks to enable accurate moving-average forecasting without synthetic placeholders.
- **35+ Inventory Transactions** documenting replenishment, returns, sales deductions, and inventory adjustments.
- **8 Purchase Orders** representing diverse states (`Pending`, `Approved`, `Ordered`, `Received`).
- **6 Stored Forecasts** demonstrating historical analytical records.

---

## 7. Ponytail Engineering Ledger (`shortcut:` and Review Notes)

Per the `/ponytail` and `/ponytail-review` guidelines:
- Minimal external dependencies: React, Lucide-React, Recharts, Tailwind CSS.
- In-memory database persistence with localStorage fallback handles the prototype without demanding an external PostgreSQL container setup while strictly mirroring PostgreSQL/Supabase schema design.
- Documented deferrals are marked with `shortcut: <ceiling>, <upgrade path>` in the source code.

---

## 8. Python Full-Stack Implementation (Reflex + SQLModel + SQLite)

In addition to the React/TypeScript frontend, the system is fully implemented in Python using **Reflex 0.9.5** and **SQLModel**, creating a clean two-tier architecture where backend logic, database tables, and state transactions are cleanly decoupled from the UI layer.

### 8.1 Distinct Folder Architecture

```text
shreayaDB/
├── rxconfig.py                     # Reflex configuration (app_name="frontend", db_url)
├── inventory.db                    # SQLite persistent relational database (165 records)
│
├── backend/                        # ROOT BACKEND FOLDER (Decoupled from UI)
│   ├── __init__.py
│   ├── models.py                   # SQLModel entity definitions (8 normalized tables)
│   ├── database.py                 # SQLite engine, session manager, seed loader, schema dictionary
│   ├── seed_data.py                # Enterprise seed data tuples (22 products, 8 suppliers, etc.)
│   ├── services.py                 # High-level backend business service facade
│   ├── forecasting.py              # Mathematical moving-average demand calculation engine
│   └── reorder.py                  # Priority scoring & reorder recommendation engine
│
└── frontend/                       # ROOT FRONTEND FOLDER (Reflex Full-Stack UI)
    ├── __init__.py
    ├── frontend.py                 # Main Reflex app entry point & route registration
    ├── state.py                    # AppState: Stock guard invariants, transactions, PO lifecycle
    ├── layout.py                   # Sidebar (11 modules + badges), Header (Search + User), Toast alerts
    ├── styles.py                   # Enterprise Dark Theme constants (#090B0F, #0D1016, #151922)
    └── views/                      # 11 Dedicated Functional Modules
        ├── __init__.py
        ├── dashboard.py            # Module 1: Dashboard with 8 KPI cards & alerts
        ├── products.py             # Module 2: Products catalog & Add Product modal
        ├── inventory.py            # Module 3: Active warehouse balances & Stock In/Out modal
        ├── sales.py                # Module 4: Sales order ledger & atomic billing modal
        ├── forecasting.py          # Module 5: Lookback window selector & forecast generator
        ├── reorder.py              # Module 6: Restock priority recommendations (Critical/High/Normal)
        ├── purchase_orders.py      # Module 7: Multi-status PO lifecycle (Draft -> Received)
        ├── suppliers.py            # Module 8: Supplier directory & CRUD
        ├── reports.py              # Module 9: 4 Tabular report formats with print stylesheet
        ├── database_explorer.py    # Module 10: Visual ERD & SQLite Schema Inspector
        └── settings.py             # Module 11: Database stats & one-click seed reset
```

### 8.2 Execution Instructions

- **Run Python Reflex Application:**
  ```powershell
  # One-click startup:
  .\run.bat

  # Or manually:
  pip install -r requirements.txt
  reflex run
  # Accessible at: http://localhost:3000 (Backend API on http://localhost:8000)
  ```

- **Run SRS Requirements Automated Test Suite:**
  ```powershell
  python -m unittest tests/test_srs_requirements.py -v
  # Executes 14 functional and non-functional test cases against SQLite
  ```

