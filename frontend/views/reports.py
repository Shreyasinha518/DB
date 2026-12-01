"""Reports & Analytics view with product/date filters, CSV export, and print support."""
import reflex as rx

from frontend.state import AppState
from frontend.styles import (
    ACCENT_PURPLE,
    BTN_PRIMARY_STYLE,
    BTN_SECONDARY_STYLE,
    CARD_STYLE,
    GREEN,
    INPUT_STYLE,
    TEAL,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    empty_state,
    page_banner,
)


def reports_view() -> rx.Component:
    return rx.vstack(
        page_banner(
            "Reports & Analytics Engine",
            "Generate structured inventory, sales, demand forecast, and purchase order reports with CSV export.",
            action=rx.hstack(
                rx.button(
                    rx.hstack(rx.icon(tag="download", size=14), rx.text("Export CSV"), spacing="2", align="center"),
                    style=BTN_SECONDARY_STYLE,
                    on_click=AppState.export_active_report_csv,
                ),
                rx.button(
                    rx.hstack(rx.icon(tag="printer", size=14), rx.text("Print View"), spacing="2", align="center"),
                    style=BTN_PRIMARY_STYLE,
                    on_click=rx.call_script("window.print()"),
                ),
                spacing="2",
            ),
        ),
        # Report Selector & Filters
        rx.flex(
            rx.hstack(
                rx.text("Report:", font_size="0.75rem", color=TEXT_MUTED, font_weight="600"),
                rx.select(
                    ["INVENTORY", "SALES", "DEMAND", "PURCHASE"],
                    value=AppState.report_type,
                    on_change=AppState.set_report_type,
                    style=INPUT_STYLE,
                ),
                rx.text("Product:", font_size="0.75rem", color=TEXT_MUTED, font_weight="600"),
                rx.select(
                    AppState.product_filter_options,
                    value=AppState.report_product_filter,
                    on_change=AppState.set_report_product_filter,
                    style=INPUT_STYLE,
                ),
                spacing="2",
                align="center",
                flex_wrap="wrap",
            ),
            rx.hstack(
                rx.text("From:", font_size="0.75rem", color=TEXT_MUTED, font_weight="600"),
                rx.input(type="date", value=AppState.report_start_date, on_change=AppState.set_report_start_date, style=INPUT_STYLE),
                rx.text("To:", font_size="0.75rem", color=TEXT_MUTED, font_weight="600"),
                rx.input(type="date", value=AppState.report_end_date, on_change=AppState.set_report_end_date, style=INPUT_STYLE),
                rx.button("Clear", style=BTN_SECONDARY_STYLE, size="1", on_click=AppState.clear_report_filters),
                spacing="2",
                align="center",
                flex_wrap="wrap",
            ),
            direction=rx.breakpoints(initial="column", xl="row"),
            align=rx.breakpoints(initial="start", xl="center"),
            justify="between",
            gap="3",
            style=CARD_STYLE,
            width="100%",
            padding="0.85rem 1.25rem",
        ),
        # Active Report Table
        rx.box(
            rx.cond(
                AppState.report_type == "INVENTORY",
                rx.cond(
                    AppState.report_inventory_rows.length() > 0,
                    rx.table.root(
                        rx.table.header(
                            rx.table.row(
                                rx.table.column_header_cell("Product Name"),
                                rx.table.column_header_cell("SKU"),
                                rx.table.column_header_cell("Category"),
                                rx.table.column_header_cell("Source"),
                                rx.table.column_header_cell("Current Stock", justify="end"),
                                rx.table.column_header_cell("Reorder Level", justify="end"),
                                rx.table.column_header_cell("Status"),
                            )
                        ),
                        rx.table.body(
                            rx.foreach(
                                AppState.report_inventory_rows,
                                lambda p: rx.table.row(
                                    rx.table.cell(rx.text(p["product_name"], font_weight="600", color=TEXT_PRIMARY, font_size="0.8125rem")),
                                    rx.table.cell(rx.text(p["product_id"], font_family="monospace", color=TEXT_MUTED, font_size="0.75rem")),
                                    rx.table.cell(rx.text(p["category"], color=TEXT_SECONDARY, font_size="0.75rem")),
                                    rx.table.cell(rx.badge(p["data_source"], color_scheme=rx.cond(p["data_source"] == "M5_REAL", "purple", "gray"), variant="soft", size="1")),
                                    rx.table.cell(rx.text(p["current_stock"], font_family="monospace", font_weight="700", color=TEXT_PRIMARY, font_size="0.8125rem"), justify="end"),
                                    rx.table.cell(rx.text(p["reorder_level"], font_family="monospace", color=TEXT_MUTED, font_size="0.75rem"), justify="end"),
                                    rx.table.cell(
                                        rx.badge(
                                            p["status"],
                                            color_scheme=rx.cond(p["status"] == "HEALTHY", "teal", rx.cond(p["status"] == "LOW", "orange", "red")),
                                            variant="soft",
                                            size="1",
                                        )
                                    ),
                                ),
                            )
                        ),
                        width="100%",
                        size="2",
                    ),
                    empty_state("file-bar-chart", "No matching inventory rows", "Adjust product filter to view inventory."),
                ),
                rx.cond(
                    AppState.report_type == "SALES",
                    rx.cond(
                        AppState.report_sales_rows.length() > 0,
                        rx.table.root(
                            rx.table.header(
                                rx.table.row(
                                    rx.table.column_header_cell("Sale ID"),
                                    rx.table.column_header_cell("Product Name"),
                                    rx.table.column_header_cell("Source"),
                                    rx.table.column_header_cell("Units Sold", justify="end"),
                                    rx.table.column_header_cell("Unit Price", justify="end"),
                                    rx.table.column_header_cell("Total Revenue", justify="end"),
                                    rx.table.column_header_cell("Date"),
                                )
                            ),
                            rx.table.body(
                                rx.foreach(
                                    AppState.report_sales_rows,
                                    lambda s: rx.table.row(
                                        rx.table.cell(rx.text(s["sale_id"], font_family="monospace", font_weight="600", color=TEXT_PRIMARY, font_size="0.75rem")),
                                        rx.table.cell(rx.text(s["product_name"], font_weight="500", color=TEXT_PRIMARY, font_size="0.8125rem")),
                                        rx.table.cell(rx.badge(s["data_source"], color_scheme=rx.cond(s["data_source"] == "M5_REAL", "purple", "gray"), variant="soft", size="1")),
                                        rx.table.cell(rx.text(s["quantity_sold"], font_family="monospace", font_weight="700", color=TEXT_PRIMARY, font_size="0.8125rem"), justify="end"),
                                        rx.table.cell(rx.text(s["unit_price_display"], font_family="monospace", color=TEXT_MUTED, font_size="0.75rem"), justify="end"),
                                        rx.table.cell(rx.text(s["total_amount_display"], font_family="monospace", font_weight="700", color=GREEN, font_size="0.8125rem"), justify="end"),
                                        rx.table.cell(rx.text(s["sale_date"], color=TEXT_MUTED, font_size="0.75rem")),
                                    ),
                                )
                            ),
                            width="100%",
                            size="2",
                        ),
                        empty_state("file-bar-chart", "No matching sales rows", "Relax date or product filters."),
                    ),
                    rx.cond(
                        AppState.report_type == "DEMAND",
                        rx.cond(
                            AppState.report_demand_rows.length() > 0,
                            rx.table.root(
                                rx.table.header(
                                    rx.table.row(
                                        rx.table.column_header_cell("Forecast ID"),
                                        rx.table.column_header_cell("Product Name"),
                                        rx.table.column_header_cell("Model"),
                                        rx.table.column_header_cell("Horizon"),
                                        rx.table.column_header_cell("Predicted", justify="end"),
                                        rx.table.column_header_cell("MAE", justify="end"),
                                        rx.table.column_header_cell("Val Accuracy", justify="end"),
                                        rx.table.column_header_cell("Generated"),
                                    )
                                ),
                                rx.table.body(
                                    rx.foreach(
                                        AppState.report_demand_rows,
                                        lambda f: rx.table.row(
                                            rx.table.cell(rx.text(f["forecast_id"], font_family="monospace", font_weight="600", color=TEXT_PRIMARY, font_size="0.75rem")),
                                            rx.table.cell(rx.text(f["product_name"], font_weight="500", color=TEXT_PRIMARY, font_size="0.8125rem")),
                                            rx.table.cell(rx.badge(f["model_name"], color_scheme="blue", variant="soft", size="1")),
                                            rx.table.cell(rx.badge(f["forecast_period"], variant="outline", size="1")),
                                            rx.table.cell(rx.text(f["predicted_demand"], " u", font_family="monospace", font_weight="700", color=ACCENT_PURPLE, font_size="0.8125rem"), justify="end"),
                                            rx.table.cell(rx.text(f["mae"], font_family="monospace", color=TEXT_MUTED, font_size="0.75rem"), justify="end"),
                                            rx.table.cell(rx.text(f["confidence_score"], "%", font_family="monospace", color=TEAL, font_size="0.75rem"), justify="end"),
                                            rx.table.cell(rx.text(f["generated_at"], color=TEXT_MUTED, font_size="0.75rem")),
                                        ),
                                    )
                                ),
                                width="100%",
                                size="2",
                            ),
                            empty_state("file-bar-chart", "No matching forecast rows", "Generate forecasts or relax filters."),
                        ),
                        rx.cond(
                            AppState.report_purchase_rows.length() > 0,
                            rx.table.root(
                                rx.table.header(
                                    rx.table.row(
                                        rx.table.column_header_cell("PO Number"),
                                        rx.table.column_header_cell("Supplier"),
                                        rx.table.column_header_cell("Items"),
                                        rx.table.column_header_cell("Order Date"),
                                        rx.table.column_header_cell("Expected Delivery"),
                                        rx.table.column_header_cell("Total Amount", justify="end"),
                                        rx.table.column_header_cell("Status"),
                                    )
                                ),
                                rx.table.body(
                                    rx.foreach(
                                        AppState.report_purchase_rows,
                                        lambda po: rx.table.row(
                                            rx.table.cell(rx.text(po["po_id"], font_family="monospace", font_weight="600", color=TEXT_PRIMARY, font_size="0.75rem")),
                                            rx.table.cell(rx.text(po["supplier_name"], font_weight="500", color=TEXT_PRIMARY, font_size="0.8125rem")),
                                            rx.table.cell(rx.text(po["items_summary"], color=TEXT_SECONDARY, font_size="0.75rem")),
                                            rx.table.cell(rx.text(po["order_date"], color=TEXT_MUTED, font_size="0.75rem")),
                                            rx.table.cell(rx.text(po["expected_delivery"], color=TEXT_MUTED, font_size="0.75rem")),
                                            rx.table.cell(rx.text(po["total_amount_display"], font_family="monospace", font_weight="700", color=TEXT_PRIMARY, font_size="0.8125rem"), justify="end"),
                                            rx.table.cell(rx.badge(po["status"], color_scheme="blue", variant="soft", size="1")),
                                        ),
                                    )
                                ),
                                width="100%",
                                size="2",
                            ),
                            empty_state("file-bar-chart", "No matching purchase orders", "Relax date range filters."),
                        ),
                    ),
                ),
            ),
            style=CARD_STYLE,
            width="100%",
            overflow_x="auto",
        ),
        spacing="4",
        width="100%",
    )
