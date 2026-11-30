"""Database Explorer, ERD Visualizer, Schema Inspector, and Live Table Browser."""
import reflex as rx

from frontend.state import AppState
from frontend.styles import (
    ACCENT_BLUE,
    ACCENT_PURPLE,
    BG_MAIN,
    BORDER,
    CARD_STYLE,
    INPUT_STYLE,
    ORANGE,
    RED,
    TEAL,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    empty_state,
    page_banner,
)


def erd_table_box(title: str, pk_name: str, fields: list[str], accent_color: str) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.text(title, font_weight="700", font_size="0.75rem", color=accent_color, font_family="monospace"),
                rx.spacer(),
                rx.badge("PK: " + pk_name, size="1", variant="outline"),
                width="100%",
                padding_bottom="0.4rem",
                border_bottom=f"1px solid {BORDER}",
                align="center",
            ),
            rx.vstack(
                *[rx.text(f, font_size="0.6875rem", color=TEXT_SECONDARY, font_family="monospace") for f in fields],
                spacing="1",
                align="start",
            ),
            spacing="2",
            width="100%",
        ),
        background_color=BG_MAIN,
        border=f"1px solid {BORDER}",
        border_top=f"3px solid {accent_color}",
        border_radius="0.625rem",
        padding="0.85rem",
    )


def database_explorer_view() -> rx.Component:
    return rx.vstack(
        page_banner(
            "Relational Database Explorer & ERD",
            "Live SQLite schema dictionary, 8-table 3NF Entity-Relationship Diagram, and table row browser.",
        ),
        # Database Engine Statistics
        rx.grid(
            rx.box(
                rx.text("Relational Tables", font_size="0.75rem", color=TEXT_MUTED),
                rx.text(AppState.db_stats["total_tables"], font_size="1.35rem", font_weight="700", color=TEXT_PRIMARY, font_family="monospace"),
                style=CARD_STYLE,
            ),
            rx.box(
                rx.text("Total SQLite Tuples", font_size="0.75rem", color=TEXT_MUTED),
                rx.text(AppState.db_stats["total_records"], font_size="1.35rem", font_weight="700", color=TEAL, font_family="monospace"),
                style=CARD_STYLE,
            ),
            rx.box(
                rx.text("Products (Sample / M5)", font_size="0.75rem", color=TEXT_MUTED),
                rx.text(AppState.db_stats["sample_products"], " / ", AppState.db_stats["m5_products"], font_size="1.35rem", font_weight="700", color=ACCENT_BLUE, font_family="monospace"),
                style=CARD_STYLE,
            ),
            rx.box(
                rx.text("Sales (Sample / M5)", font_size="0.75rem", color=TEXT_MUTED),
                rx.text(AppState.db_stats["sample_sales"], " / ", AppState.db_stats["m5_sales"], font_size="1.35rem", font_weight="700", color=ACCENT_PURPLE, font_family="monospace"),
                style=CARD_STYLE,
            ),
            columns=rx.breakpoints(initial="1", sm="2", lg="4"),
            spacing="4",
            width="100%",
        ),
        # Visual ERD
        rx.box(
            rx.vstack(
                rx.text("Entity-Relationship Diagram (8 Normalized Tables - 3NF)", font_size="0.9375rem", font_weight="700", color=TEXT_PRIMARY),
                rx.grid(
                    erd_table_box("suppliers", "supplier_id", ["supplier_id (PK)", "supplier_name", "contact_person", "email", "data_source"], ACCENT_BLUE),
                    erd_table_box("products", "product_id", ["product_id (PK)", "product_name", "category", "unit_price", "supplier_id (FK)", "data_source"], TEAL),
                    erd_table_box("inventory", "inventory_id", ["inventory_id (PK)", "product_id (FK, UK)", "current_stock", "last_updated"], ORANGE),
                    erd_table_box("sales", "sale_id", ["sale_id (PK)", "product_id (FK)", "quantity_sold", "total_amount", "sale_date", "data_source"], ACCENT_PURPLE),
                    erd_table_box("inventory_transactions", "transaction_id", ["transaction_id (PK)", "product_id (FK)", "transaction_type", "quantity", "reason"], ACCENT_BLUE),
                    erd_table_box("forecasts", "forecast_id", ["forecast_id (PK)", "product_id (FK)", "forecast_period", "predicted_demand", "mae / rmse"], TEAL),
                    erd_table_box("purchase_orders", "po_id", ["po_id (PK)", "supplier_id (FK)", "order_date", "status", "total_amount"], ORANGE),
                    erd_table_box("purchase_order_items", "item_id", ["item_id (PK)", "po_id (FK)", "product_id (FK)", "quantity", "subtotal"], RED),
                    columns=rx.breakpoints(initial="1", sm="2", lg="4"),
                    spacing="3",
                    width="100%",
                ),
                spacing="3",
                width="100%",
            ),
            style=CARD_STYLE,
            width="100%",
        ),
        # Live Table Data Browser
        rx.box(
            rx.vstack(
                rx.flex(
                    rx.text("Live Table Preview (First 15 Rows)", font_size="0.9375rem", font_weight="700", color=TEXT_PRIMARY),
                    rx.spacer(),
                    rx.select(
                        [
                            "products",
                            "suppliers",
                            "inventory",
                            "sales",
                            "inventory_transactions",
                            "forecasts",
                            "purchase_orders",
                            "purchase_order_items",
                        ],
                        value=AppState.db_selected_table,
                        on_change=AppState.set_db_selected_table,
                        style=INPUT_STYLE,
                    ),
                    direction=rx.breakpoints(initial="column", sm="row"),
                    align=rx.breakpoints(initial="start", sm="center"),
                    gap="2",
                    width="100%",
                ),
                rx.cond(
                    AppState.db_preview_rows.length() > 0,
                    rx.table.root(
                        rx.table.header(
                            rx.table.row(
                                rx.table.column_header_cell("Primary Key"),
                                rx.table.column_header_cell("Entity / Ref"),
                                rx.table.column_header_cell("Details"),
                                rx.table.column_header_cell("Metadata"),
                            )
                        ),
                        rx.table.body(
                            rx.foreach(
                                AppState.db_preview_rows,
                                lambda r: rx.table.row(
                                    rx.table.cell(rx.text(r["col1"], font_family="monospace", font_weight="600", color=TEXT_PRIMARY, font_size="0.75rem")),
                                    rx.table.cell(rx.text(r["col2"], color=TEXT_PRIMARY, font_size="0.8125rem", max_width="16rem", is_truncated=True)),
                                    rx.table.cell(rx.text(r["col3"], color=TEXT_SECONDARY, font_size="0.75rem")),
                                    rx.table.cell(rx.text(r["col4"], color=TEXT_MUTED, font_size="0.75rem")),
                                ),
                            )
                        ),
                        width="100%",
                        size="2",
                    ),
                    empty_state("database", "Table is empty", "No rows present in the selected table."),
                ),
                spacing="3",
                width="100%",
            ),
            style=CARD_STYLE,
            width="100%",
            overflow_x="auto",
        ),
        # Schema Inspector
        rx.box(
            rx.vstack(
                rx.text("Table Schema Inspector (SQLite Data Dictionary)", font_size="0.9375rem", font_weight="700", color=TEXT_PRIMARY),
                rx.table.root(
                    rx.table.header(
                        rx.table.row(
                            rx.table.column_header_cell("Table Name"),
                            rx.table.column_header_cell("Description"),
                            rx.table.column_header_cell("Columns"),
                        )
                    ),
                    rx.table.body(
                        rx.foreach(
                            AppState.table_schemas,
                            lambda t: rx.table.row(
                                rx.table.cell(rx.text(t["tableName"], font_family="monospace", font_weight="700", color=ACCENT_BLUE, font_size="0.8125rem")),
                                rx.table.cell(rx.text(t["description"], color=TEXT_SECONDARY, font_size="0.8125rem")),
                                rx.table.cell(rx.badge(t["column_count"], " columns", color_scheme="purple", variant="soft", size="1")),
                            ),
                        )
                    ),
                    width="100%",
                    size="2",
                ),
                spacing="3",
                width="100%",
            ),
            style=CARD_STYLE,
            width="100%",
            overflow_x="auto",
        ),
        spacing="4",
        width="100%",
    )
