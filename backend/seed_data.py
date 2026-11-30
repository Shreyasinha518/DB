from typing import List, Dict, Any

SEED_SUPPLIERS = [
    {
        "supplier_id": "SUP-101",
        "supplier_name": "Apex Semiconductor & Displays",
        "contact_person": "Marcus Vance",
        "email": "marcus.v@apexsemi.com",
        "phone": "+1 (555) 234-8901",
        "address": "450 Technology Parkway, San Jose, CA 95110",
        "notes": "Primary supplier for high-end microchips, monitors, and precision electronics.",
        "created_at": "2026-01-15T09:00:00Z",
    },
    {
        "supplier_id": "SUP-102",
        "supplier_name": "BioHealth Laboratories Ltd.",
        "contact_person": "Dr. Sarah Jenkins",
        "email": "sjenkins@biohealthlab.org",
        "phone": "+1 (555) 456-1122",
        "address": "88 Innovation Way, Boston, MA 02115",
        "notes": "Certified medical & diagnostic supplies vendor. Strict cold-chain logistics.",
        "created_at": "2026-01-20T10:30:00Z",
    },
    {
        "supplier_id": "SUP-103",
        "supplier_name": "Verdant Organic Foods Corp",
        "contact_person": "Elena Rostova",
        "email": "supply@verdantorganics.com",
        "phone": "+1 (555) 789-3344",
        "address": "12 Harvest Valley Rd, Portland, OR 97201",
        "notes": "Premium organic grocery, artisan grains, and bulk dried pantry goods.",
        "created_at": "2026-02-01T08:15:00Z",
    },
    {
        "supplier_id": "SUP-104",
        "supplier_name": "OmniCraft Apparel Works",
        "contact_person": "Julian Thorne",
        "email": "jthorne@omnicraft.net",
        "phone": "+1 (555) 901-4455",
        "address": "77 Fashion Avenue, New York, NY 10018",
        "notes": "Sustainable organic cotton apparel, workwear, and athletic fabrics.",
        "created_at": "2026-02-10T11:00:00Z",
    },
    {
        "supplier_id": "SUP-105",
        "supplier_name": "Nordic Living Essentials",
        "contact_person": "Freja Lindqvist",
        "email": "orders@nordicliving.se",
        "phone": "+1 (555) 345-6677",
        "address": "310 Design District, Minneapolis, MN 55401",
        "notes": "Minimalist kitchenware, cookware sets, and ergonomic home decor.",
        "created_at": "2026-02-18T14:20:00Z",
    },
    {
        "supplier_id": "SUP-106",
        "supplier_name": "Summit Office Solutions",
        "contact_person": "Kenneth Wu",
        "email": "kwu@summitofficesupply.com",
        "phone": "+1 (555) 678-8899",
        "address": "500 Enterprise Blvd, Austin, TX 78701",
        "notes": "Commercial ergonomics, recycled paper, printer consumables, and desks.",
        "created_at": "2026-03-01T09:45:00Z",
    },
    {
        "supplier_id": "SUP-107",
        "supplier_name": "Quantum Logic Systems",
        "contact_person": "Deepak Patel",
        "email": "dpatel@quantumlogic.io",
        "phone": "+1 (555) 890-1234",
        "address": "120 Silicon Alley, Seattle, WA 98101",
        "notes": "High-speed networking gear, enterprise SSDs, and power accessories.",
        "created_at": "2026-03-12T13:10:00Z",
    },
    {
        "supplier_id": "SUP-108",
        "supplier_name": "PureLife Personal Care",
        "contact_person": "Alicia Morales",
        "email": "amorales@purelifecare.com",
        "phone": "+1 (555) 123-9900",
        "address": "22 Ocean Drive, Miami, FL 33139",
        "notes": "Dermatological skincare, sanitizers, and wellness consumables.",
        "created_at": "2026-03-22T16:00:00Z",
    },
]

SEED_PRODUCTS = [
    # Electronics
    {"product_id": "PRD-EL-01", "product_name": "UltraSharp 27\" 4K IPS Monitor", "category": "Electronics", "description": "Factory-calibrated 4K UHD display with 99% sRGB, USB-C 90W PD hub.", "unit_price": 449.99, "reorder_level": 15, "supplier_id": "SUP-101", "stock": 42},
    {"product_id": "PRD-EL-02", "product_name": "Enterprise NVMe M.2 2TB SSD", "category": "Electronics", "description": "PCIe Gen 4.0 ultra-speed solid state drive with thermal heatsink.", "unit_price": 189.50, "reorder_level": 25, "supplier_id": "SUP-107", "stock": 12},
    {"product_id": "PRD-EL-03", "product_name": "Noise-Canceling Wireless Headset", "category": "Electronics", "description": "Over-ear active noise cancellation with 40-hour battery.", "unit_price": 129.99, "reorder_level": 30, "supplier_id": "SUP-101", "stock": 0},
    {"product_id": "PRD-EL-04", "product_name": "GaN 100W Multi-Port Fast Charger", "category": "Electronics", "description": "Compact 3x USB-C + 1x USB-A universal wall adapter.", "unit_price": 49.99, "reorder_level": 40, "supplier_id": "SUP-107", "stock": 48},

    # Healthcare
    {"product_id": "PRD-HC-01", "product_name": "Digital Upper Arm BP Monitor", "category": "Healthcare", "description": "Clinical grade blood pressure monitor with arrhythmia indicator.", "unit_price": 59.95, "reorder_level": 20, "supplier_id": "SUP-102", "stock": 35},
    {"product_id": "PRD-HC-02", "product_name": "Hospital-Grade Pulse Oximeter", "category": "Healthcare", "description": "Fingertip SpO2 oxygen saturation monitor with OLED waveform.", "unit_price": 24.50, "reorder_level": 35, "supplier_id": "SUP-102", "stock": 18},
    {"product_id": "PRD-HC-03", "product_name": "Nitrile Examination Gloves (Box 100)", "category": "Healthcare", "description": "Powder-free, latex-free medical examination gloves.", "unit_price": 14.99, "reorder_level": 50, "supplier_id": "SUP-102", "stock": 120},
    {"product_id": "PRD-HC-04", "product_name": "Infrared Non-Contact Thermometer", "category": "Healthcare", "description": "Instant 1-second temperature detection with high fever alarm.", "unit_price": 34.00, "reorder_level": 25, "supplier_id": "SUP-102", "stock": 0},

    # Grocery
    {"product_id": "PRD-GR-01", "product_name": "Organic Fair-Trade Espresso Beans (1kg)", "category": "Grocery", "description": "Single-origin Ethiopian highland dark roast Arabica beans.", "unit_price": 22.50, "reorder_level": 45, "supplier_id": "SUP-103", "stock": 85},
    {"product_id": "PRD-GR-02", "product_name": "Cold-Pressed Extra Virgin Olive Oil (750ml)", "category": "Grocery", "description": "Estate-bottled unrefined Greek Koroneiki olives.", "unit_price": 18.75, "reorder_level": 30, "supplier_id": "SUP-103", "stock": 38},
    {"product_id": "PRD-GR-03", "product_name": "Organic Raw Wildflower Honey (500g)", "category": "Grocery", "description": "Unfiltered, unpasteurized meadow honey.", "unit_price": 12.80, "reorder_level": 40, "supplier_id": "SUP-103", "stock": 22},
    {"product_id": "PRD-GR-04", "product_name": "Artisan Sourdough Flour Blend (5kg)", "category": "Grocery", "description": "Stone-milled non-GMO heirloom unbleached bread flour.", "unit_price": 16.50, "reorder_level": 25, "supplier_id": "SUP-103", "stock": 60},

    # Clothing
    {"product_id": "PRD-CL-01", "product_name": "Heavyweight Heavy-Cotton Oversized Tee", "category": "Clothing", "description": "Pre-shrunk 260 GSM organic combed ring-spun cotton unisex tee.", "unit_price": 28.00, "reorder_level": 50, "supplier_id": "SUP-104", "stock": 140},
    {"product_id": "PRD-CL-02", "product_name": "All-Weather Technical Windbreaker", "category": "Clothing", "description": "Waterproof breathable shell with taped seams and packable hood.", "unit_price": 89.00, "reorder_level": 20, "supplier_id": "SUP-104", "stock": 8},
    {"product_id": "PRD-CL-03", "product_name": "Thermal Merino Wool Crew Socks (3-Pack)", "category": "Clothing", "description": "Cushioned sole trail performance wool socks.", "unit_price": 21.99, "reorder_level": 35, "supplier_id": "SUP-104", "stock": 42},

    # Home & Kitchen
    {"product_id": "PRD-HK-01", "product_name": "Tri-Ply Stainless Steel Sauté Pan 3.5Qt", "category": "Home & Kitchen", "description": "Induction-compatible triple layer encapsulated aluminum skillet.", "unit_price": 74.99, "reorder_level": 18, "supplier_id": "SUP-105", "stock": 24},
    {"product_id": "PRD-HK-02", "product_name": "Precision Gooseneck Electric Kettle", "category": "Home & Kitchen", "description": "1.0L variable temperature electric pour-over kettle.", "unit_price": 68.50, "reorder_level": 15, "supplier_id": "SUP-105", "stock": 32},
    {"product_id": "PRD-HK-03", "product_name": "Ceramic Pour-Over Coffee Dripper Set", "category": "Home & Kitchen", "description": "Handmade ribbed matte ceramic conical brewer with decanter.", "unit_price": 32.00, "reorder_level": 20, "supplier_id": "SUP-105", "stock": 5},

    # Office Supplies
    {"product_id": "PRD-OF-01", "product_name": "Ergonomic Mesh Task Chair with Lumbar", "category": "Office Supplies", "description": "Multi-tilt 3D armrest breathable high-density mesh office chair.", "unit_price": 249.00, "reorder_level": 10, "supplier_id": "SUP-106", "stock": 16},
    {"product_id": "PRD-OF-02", "product_name": "Recycled Heavyweight Copy Paper (5 Reams)", "category": "Office Supplies", "description": "92 bright 20lb acid-free FSC-certified copy paper.", "unit_price": 38.99, "reorder_level": 30, "supplier_id": "SUP-106", "stock": 0},
    {"product_id": "PRD-OF-03", "product_name": "Dual Monitor Heavy-Duty Spring Arm", "category": "Office Supplies", "description": "Gas spring counterbalance clamp mount up to 32\" screens.", "unit_price": 79.50, "reorder_level": 12, "supplier_id": "SUP-106", "stock": 14},

    # Personal Care
    {"product_id": "PRD-PC-01", "product_name": "Hydrating Botanical Hand Sanitizer (500ml)", "category": "Healthcare", "description": "70% sugarcane ethanol with aloe vera, tea tree, and essential oils.", "unit_price": 9.99, "reorder_level": 60, "supplier_id": "SUP-108", "stock": 180},
]

SEED_SALES = [
    {"sale_id": "SAL-1001", "product_id": "PRD-EL-01", "quantity_sold": 2, "unit_price": 449.99, "total_amount": 899.98, "sale_date": "2026-11-02T10:15:00Z"},
    {"sale_id": "SAL-1002", "product_id": "PRD-EL-01", "quantity_sold": 1, "unit_price": 449.99, "total_amount": 449.99, "sale_date": "2026-11-05T14:20:00Z"},
    {"sale_id": "SAL-1003", "product_id": "PRD-EL-01", "quantity_sold": 3, "unit_price": 449.99, "total_amount": 1349.97, "sale_date": "2026-11-10T11:00:00Z"},
    {"sale_id": "SAL-1004", "product_id": "PRD-EL-01", "quantity_sold": 2, "unit_price": 449.99, "total_amount": 899.98, "sale_date": "2026-11-16T16:45:00Z"},
    {"sale_id": "SAL-1005", "product_id": "PRD-EL-01", "quantity_sold": 4, "unit_price": 449.99, "total_amount": 1799.96, "sale_date": "2026-11-22T13:30:00Z"},
    {"sale_id": "SAL-1006", "product_id": "PRD-EL-01", "quantity_sold": 2, "unit_price": 449.99, "total_amount": 899.98, "sale_date": "2026-11-26T15:10:00Z"},

    {"sale_id": "SAL-1007", "product_id": "PRD-EL-02", "quantity_sold": 5, "unit_price": 189.50, "total_amount": 947.50, "sale_date": "2026-11-01T09:30:00Z"},
    {"sale_id": "SAL-1008", "product_id": "PRD-EL-02", "quantity_sold": 8, "unit_price": 189.50, "total_amount": 1516.00, "sale_date": "2026-11-06T12:15:00Z"},
    {"sale_id": "SAL-1009", "product_id": "PRD-EL-02", "quantity_sold": 6, "unit_price": 189.50, "total_amount": 1137.00, "sale_date": "2026-11-12T17:00:00Z"},
    {"sale_id": "SAL-1010", "product_id": "PRD-EL-02", "quantity_sold": 10, "unit_price": 189.50, "total_amount": 1895.00, "sale_date": "2026-11-18T10:45:00Z"},
    {"sale_id": "SAL-1011", "product_id": "PRD-EL-02", "quantity_sold": 7, "unit_price": 189.50, "total_amount": 1326.50, "sale_date": "2026-11-23T14:50:00Z"},
    {"sale_id": "SAL-1012", "product_id": "PRD-EL-02", "quantity_sold": 4, "unit_price": 189.50, "total_amount": 758.00, "sale_date": "2026-11-27T08:30:00Z"},

    {"sale_id": "SAL-1013", "product_id": "PRD-EL-03", "quantity_sold": 4, "unit_price": 129.99, "total_amount": 519.96, "sale_date": "2026-11-03T11:20:00Z"},
    {"sale_id": "SAL-1014", "product_id": "PRD-EL-03", "quantity_sold": 6, "unit_price": 129.99, "total_amount": 779.94, "sale_date": "2026-11-09T15:10:00Z"},
    {"sale_id": "SAL-1015", "product_id": "PRD-EL-03", "quantity_sold": 8, "unit_price": 129.99, "total_amount": 1039.92, "sale_date": "2026-11-17T13:40:00Z"},
    {"sale_id": "SAL-1016", "product_id": "PRD-EL-03", "quantity_sold": 12, "unit_price": 129.99, "total_amount": 1559.88, "sale_date": "2026-11-26T16:20:00Z"},

    {"sale_id": "SAL-1017", "product_id": "PRD-HC-01", "quantity_sold": 3, "unit_price": 59.95, "total_amount": 179.85, "sale_date": "2026-11-04T10:00:00Z"},
    {"sale_id": "SAL-1018", "product_id": "PRD-HC-01", "quantity_sold": 5, "unit_price": 59.95, "total_amount": 299.75, "sale_date": "2026-11-11T12:30:00Z"},
    {"sale_id": "SAL-1019", "product_id": "PRD-HC-01", "quantity_sold": 4, "unit_price": 59.95, "total_amount": 239.80, "sale_date": "2026-11-19T14:15:00Z"},
    {"sale_id": "SAL-1020", "product_id": "PRD-HC-01", "quantity_sold": 6, "unit_price": 59.95, "total_amount": 359.70, "sale_date": "2026-11-24T13:10:00Z"},

    {"sale_id": "SAL-1021", "product_id": "PRD-HC-02", "quantity_sold": 6, "unit_price": 24.50, "total_amount": 147.00, "sale_date": "2026-11-02T16:20:00Z"},
    {"sale_id": "SAL-1022", "product_id": "PRD-HC-02", "quantity_sold": 10, "unit_price": 24.50, "total_amount": 245.00, "sale_date": "2026-11-08T09:40:00Z"},
    {"sale_id": "SAL-1023", "product_id": "PRD-HC-02", "quantity_sold": 12, "unit_price": 24.50, "total_amount": 294.00, "sale_date": "2026-11-15T11:55:00Z"},
    {"sale_id": "SAL-1024", "product_id": "PRD-HC-02", "quantity_sold": 9, "unit_price": 24.50, "total_amount": 220.50, "sale_date": "2026-11-22T15:20:00Z"},
    {"sale_id": "SAL-1025", "product_id": "PRD-HC-02", "quantity_sold": 8, "unit_price": 24.50, "total_amount": 196.00, "sale_date": "2026-11-27T10:00:00Z"},

    {"sale_id": "SAL-1026", "product_id": "PRD-HC-03", "quantity_sold": 15, "unit_price": 14.99, "total_amount": 224.85, "sale_date": "2026-11-05T14:00:00Z"},
    {"sale_id": "SAL-1027", "product_id": "PRD-HC-03", "quantity_sold": 20, "unit_price": 14.99, "total_amount": 299.80, "sale_date": "2026-11-13T10:30:00Z"},
    {"sale_id": "SAL-1028", "product_id": "PRD-HC-03", "quantity_sold": 18, "unit_price": 14.99, "total_amount": 269.82, "sale_date": "2026-11-21T16:45:00Z"},
    {"sale_id": "SAL-1029", "product_id": "PRD-HC-03", "quantity_sold": 25, "unit_price": 14.99, "total_amount": 374.75, "sale_date": "2026-11-27T17:45:00Z"},

    {"sale_id": "SAL-1030", "product_id": "PRD-GR-01", "quantity_sold": 10, "unit_price": 22.50, "total_amount": 225.00, "sale_date": "2026-11-03T08:30:00Z"},
    {"sale_id": "SAL-1031", "product_id": "PRD-GR-01", "quantity_sold": 14, "unit_price": 22.50, "total_amount": 315.00, "sale_date": "2026-11-10T14:15:00Z"},
    {"sale_id": "SAL-1032", "product_id": "PRD-GR-01", "quantity_sold": 12, "unit_price": 22.50, "total_amount": 270.00, "sale_date": "2026-11-17T09:20:00Z"},
    {"sale_id": "SAL-1033", "product_id": "PRD-GR-01", "quantity_sold": 16, "unit_price": 22.50, "total_amount": 360.00, "sale_date": "2026-11-25T14:20:00Z"},

    {"sale_id": "SAL-1034", "product_id": "PRD-OF-02", "quantity_sold": 8, "unit_price": 38.99, "total_amount": 311.92, "sale_date": "2026-11-05T09:30:00Z"},
    {"sale_id": "SAL-1035", "product_id": "PRD-OF-02", "quantity_sold": 14, "unit_price": 38.99, "total_amount": 545.86, "sale_date": "2026-11-13T12:00:00Z"},
    {"sale_id": "SAL-1036", "product_id": "PRD-OF-02", "quantity_sold": 16, "unit_price": 38.99, "total_amount": 623.84, "sale_date": "2026-11-21T16:15:00Z"},
    {"sale_id": "SAL-1037", "product_id": "PRD-OF-02", "quantity_sold": 12, "unit_price": 38.99, "total_amount": 467.88, "sale_date": "2026-11-27T09:20:00Z"},

    {"sale_id": "SAL-1038", "product_id": "PRD-PC-01", "quantity_sold": 25, "unit_price": 9.99, "total_amount": 249.75, "sale_date": "2026-11-08T10:40:00Z"},
    {"sale_id": "SAL-1039", "product_id": "PRD-PC-01", "quantity_sold": 35, "unit_price": 9.99, "total_amount": 349.65, "sale_date": "2026-11-17T13:20:00Z"},
    {"sale_id": "SAL-1040", "product_id": "PRD-PC-01", "quantity_sold": 40, "unit_price": 9.99, "total_amount": 399.60, "sale_date": "2026-11-27T12:30:00Z"},
]

SEED_PURCHASE_ORDERS = [
    {
        "po_id": "PO-2026-001",
        "supplier_id": "SUP-101",
        "order_date": "2026-11-10",
        "expected_delivery": "2026-11-18",
        "status": "Received",
        "total_amount": 6749.85,
        "notes": "Q4 Monitor restocking. Inbound verified.",
        "items": [{"product_id": "PRD-EL-01", "quantity": 15, "unit_price": 449.99, "subtotal": 6749.85}],
    },
    {
        "po_id": "PO-2026-002",
        "supplier_id": "SUP-102",
        "order_date": "2026-11-20",
        "expected_delivery": "2026-11-30",
        "status": "Approved",
        "total_amount": 1824.50,
        "notes": "Urgent restocking for medical monitors.",
        "items": [
            {"product_id": "PRD-HC-02", "quantity": 50, "unit_price": 24.50, "subtotal": 1225.00},
            {"product_id": "PRD-HC-01", "quantity": 10, "unit_price": 59.95, "subtotal": 599.50},
        ],
    },
    {
        "po_id": "PO-2026-003",
        "supplier_id": "SUP-107",
        "order_date": "2026-11-22",
        "expected_delivery": "2026-12-02",
        "status": "Ordered",
        "total_amount": 5685.00,
        "notes": "Enterprise SSD shipment. Tracking #FDX-99881.",
        "items": [{"product_id": "PRD-EL-02", "quantity": 30, "unit_price": 189.50, "subtotal": 5685.00}],
    },
    {
        "po_id": "PO-2026-004",
        "supplier_id": "SUP-106",
        "order_date": "2026-11-25",
        "expected_delivery": "2026-12-05",
        "status": "Pending",
        "total_amount": 1559.60,
        "notes": "Recycled paper replenishment.",
        "items": [{"product_id": "PRD-OF-02", "quantity": 40, "unit_price": 38.99, "subtotal": 1559.60}],
    },
    {
        "po_id": "PO-2026-005",
        "supplier_id": "SUP-101",
        "order_date": "2026-11-27",
        "expected_delivery": "2026-12-08",
        "status": "Pending",
        "total_amount": 3899.70,
        "notes": "Emergency reorder for Wireless Noise-Canceling Headsets (0 stock).",
        "items": [{"product_id": "PRD-EL-03", "quantity": 30, "unit_price": 129.99, "subtotal": 3899.70}],
    },
]

SEED_FORECASTS = [
    {
        "forecast_id": "FC-801",
        "product_id": "PRD-EL-01",
        "forecast_period": "30_DAYS",
        "historical_period": "Last 30 Days",
        "predicted_demand": 14,
        "daily_average": 0.47,
        "historical_sales_sum": 14,
        "current_stock": 42,
        "stock_shortage": 0,
        "confidence_score": 94.5,
        "generated_at": "2026-11-27T08:00:00Z",
    },
    {
        "forecast_id": "FC-802",
        "product_id": "PRD-EL-02",
        "forecast_period": "30_DAYS",
        "historical_period": "Last 30 Days",
        "predicted_demand": 40,
        "daily_average": 1.33,
        "historical_sales_sum": 40,
        "current_stock": 12,
        "stock_shortage": 28,
        "confidence_score": 92.0,
        "generated_at": "2026-11-27T08:15:00Z",
    },
    {
        "forecast_id": "FC-803",
        "product_id": "PRD-EL-03",
        "forecast_period": "30_DAYS",
        "historical_period": "Last 30 Days",
        "predicted_demand": 30,
        "daily_average": 1.00,
        "historical_sales_sum": 30,
        "current_stock": 0,
        "stock_shortage": 30,
        "confidence_score": 96.0,
        "generated_at": "2026-11-27T08:30:00Z",
    },
]
