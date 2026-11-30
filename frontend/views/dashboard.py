"""Executive light-mode Dashboard with 8 live KPIs and 5 visual analytics sections."""
from typing import Any

import reflex as rx

from frontend.state import AppState
from frontend.styles import (
    ACCENT_BLUE,
    ACCENT_BLUE_BG,
    ACCENT_PURPLE,
    ACCENT_PURPLE_BG,
    BG_MAIN,
    BG_TABLE,
    BORDER,
    BTN_GREEN_STYLE,
    BTN_PRIMARY_STYLE,
    BTN_SECONDARY_STYLE,
    CARD_STYLE,
    GREEN,
    GREEN_BG,
    ORANGE,
    ORANGE_BG,
    RED,
    RED_BG,
    TEAL,
    TEAL_BG,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    empty_state,
    page_banner,
)


def kpi_card(
    title: str,
    value: Any,
    subtitle: str,
    icon_tag: str,
    icon_color: str,
    icon_bg: str,
    prefix: str = "",
    suffix: str = "",
) -> rx.Component:
    val_display = rx.hstack(
        rx.text(prefix, font_size="1.35rem", font_weight="700", color=TEXT_PRIMARY)
        if prefix
        else rx.fragment(),
        rx.text(value, font_size="1.35rem", font_weight="700", color=TEXT_PRIMARY),
        rx.text(suffix, font_size="0.95rem", font_weight="600", color=TEXT_MUTED)
        if suffix
        else rx.fragment(),
        spacing="1",
        align="baseline",
    )
    return rx.box(
        rx.hstack(
            rx.vstack(
                rx.text(title, font_size="0.75rem", font_weight="500", color=TEXT_MUTED),
                val_display,
                rx.text(subtitle, font_size="0.6875rem", color=TEXT_MUTED),
                spacing="1",
                align="start",
            ),
            rx.spacer(),
            rx.box(
                rx.icon(tag=icon_tag, size=18, color=icon_color),
                background_color=icon_bg,
                padding="0.55rem",
                border_radius="0.625rem",
            ),
            justify="between",
            align="start",
            width="100%",
        ),
        style=CARD_STYLE,
        border_top=f"3px solid {icon_color}",
        transition="transform 0.15s ease, box-shadow 0.15s ease",
        _hover={"transform": "translateY(-2px)", "box_shadow": "0 8px 20px rgba(15, 23, 42, 0.08)"},
    )


def dashboard_view() -> rx.Component:
    return rx.vstack(
        page_banner(
            "Inventory & Demand Overview",
            "Live stock balances, sales analytics, demand forecasts, and replenishment alerts.",
            action=rx.hstack(
                rx.button(
                    rx.hstack(rx.icon(tag="boxes", size=14), rx.text("Stock Operations"), spacing="2", align="center"),
                    style=BTN_GREEN_STYLE,
                    on_click=lambda: AppState.set_view("inventory"),
                ),
                rx.button(
                    rx.hstack(rx.icon(tag="trending-up", size=14), rx.text("Record Sale"), spacing="2", align="center"),
                    style=BTN_PRIMARY_STYLE,
                    on_click=lambda: AppState.set_view("sales"),
                ),
                spacing="2",
            ),
        ),
        # 8 Live KPI Cards (4-column responsive grid)
        rx.grid(
            kpi_card("Total Products", AppState.total_products_count, "Active catalog SKUs", "package", ACCENT_BLUE, ACCENT_BLUE_BG),
            kpi_card("Total Stock Units", AppState.total_stock_units, "Available on hand", "boxes", TEAL, TEAL_BG),
            kpi_card("Inventory Valuation", AppState.inventory_valuation, "Current stock value", "dollar-sign", GREEN, GREEN_BG, prefix="$"),
            kpi_card("Sales Revenue", AppState.total_sales_revenue, "Cumulative logged sales", "trending-up", ACCENT_PURPLE, ACCENT_PURPLE_BG, prefix="$"),
            kpi_card("Low Stock Items", AppState.low_stock_count, "Approaching threshold", "triangle_alert", ORANGE, ORANGE_BG),
            kpi_card("Critical Stock Items", AppState.critical_stock_count, "At or below reorder level", "octagon-alert", RED, RED_BG),
            kpi_card("Pending Purchase Orders", AppState.pending_pos_count, "Open vendor orders", "shopping-bag", ACCENT_BLUE, ACCENT_BLUE_BG),
            kpi_card("Forecasted Demand", AppState.total_forecast_units, "Projected across runs", "line-chart", ACCENT_PURPLE, ACCENT_PURPLE_BG, suffix="units"),
            columns=rx.breakpoints(initial="1", sm="2", lg="4"),
            spacing="4",
            width="100%",
        ),
        # Charts Row 1: Historical Sales vs Forecasted Demand + Inventory Distribution
        rx.grid(
            rx.box(
                rx.vstack(
                    rx.hstack(
                        rx.vstack(
                            rx.text("Historical Sales vs. Forecasted Demand", font_size="0.9375rem", font_weight="700", color=TEXT_PRIMARY),
                            rx.text("Recent forecast runs compared against historical window totals", font_size="0.75rem", color=TEXT_MUTED),
                            spacing="0",
                            align="start",
                        ),
                        rx.spacer(),
                        rx.button(
                            "Open Forecasting",
                            style=BTN_SECONDARY_STYLE,
                            size="1",
                            on_click=lambda: AppState.set_view("forecasting"),
                        ),
                        width="100%",
                        align="center",
                    ),
                    rx.cond(
                        AppState.forecast_chart_data.length() > 0,
                        rx.recharts.bar_chart(
                            rx.recharts.cartesian_grid(stroke_dasharray="3 3", stroke=BORDER),
                            rx.recharts.x_axis(data_key="name", stroke=TEXT_MUTED, font_size=11),
                            rx.recharts.y_axis(stroke=TEXT_MUTED, font_size=11),
                            rx.recharts.tooltip(),
                            rx.recharts.legend(),
                            rx.recharts.bar(data_key="Historical Sales", fill=ACCENT_BLUE, radius=[4, 4, 0, 0]),
                            rx.recharts.bar(data_key="Predicted Demand", fill=ACCENT_PURPLE, radius=[4, 4, 0, 0]),
                            data=AppState.forecast_chart_data,
                            width="100%",
                            height=250,
                        ),
                        empty_state("line-chart", "No forecasts yet", "Run a forecast in the Forecasting module to compare demand."),
                    ),
                    spacing="3",
                    width="100%",
                ),
                style=CARD_STYLE,
                grid_column=rx.breakpoints(initial="span 1", lg="span 2"),
            ),
            rx.box(
                rx.vstack(
                    rx.vstack(
                        rx.text("Inventory Distribution", font_size="0.9375rem", font_weight="700", color=TEXT_PRIMARY),
                        rx.text("Stock units held by product category", font_size="0.75rem", color=TEXT_MUTED),
                        spacing="0",
                        align="start",
                    ),
                    rx.cond(
                        AppState.inventory_distribution_data.length() > 0,
                        rx.recharts.bar_chart(
                            rx.recharts.cartesian_grid(stroke_dasharray="3 3", stroke=BORDER),
                            rx.recharts.x_axis(data_key="category", stroke=TEXT_MUTED, font_size=10),
                            rx.recharts.y_axis(stroke=TEXT_MUTED, font_size=11),
                            rx.recharts.tooltip(),
                            rx.recharts.legend(),
                            rx.recharts.bar(data_key="Units", fill=TEAL, radius=[4, 4, 0, 0]),
                            data=AppState.inventory_distribution_data,
                            width="100%",
                            height=250,
                        ),
                        empty_state("boxes", "No inventory records", "Add products or import M5 data to view distribution."),
                    ),
                    spacing="3",
                    width="100%",
                ),
                style=CARD_STYLE,
            ),
            columns=rx.breakpoints(initial="1", lg="3"),
            spacing="4",
            width="100%",
        ),
        # Row 2: Top Selling Products + Low Stock Alerts
        rx.grid(
            rx.box(
                rx.vstack(
                    rx.hstack(
                        rx.vstack(
                            rx.text("Top Selling Products", font_size="0.9375rem", font_weight="700", color=TEXT_PRIMARY),
                            rx.text("Highest cumulative unit volume in sales ledger", font_size="0.75rem", color=TEXT_MUTED),
                            spacing="0",
                            align="start",
                        ),
                        rx.spacer(),
                        rx.button(
                            "View Sales",
                            style=BTN_SECONDARY_STYLE,
                            size="1",
                            on_click=lambda: AppState.set_view("sales"),
                        ),
                        width="100%",
                        align="center",
                    ),
                    rx.cond(
                        AppState.top_selling_products.length() > 0,
                        rx.recharts.bar_chart(
                            rx.recharts.cartesian_grid(stroke_dasharray="3 3", stroke=BORDER),
                            rx.recharts.x_axis(data_key="name", stroke=TEXT_MUTED, font_size=10),
                            rx.recharts.y_axis(stroke=TEXT_MUTED, font_size=11),
                            rx.recharts.tooltip(),
                            rx.recharts.legend(),
                            rx.recharts.bar(data_key="units", name="Units Sold", fill=ACCENT_BLUE, radius=[4, 4, 0, 0]),
                            data=AppState.top_selling_products,
                            width="100%",
                            height=240,
                        ),
                        empty_state("trending-up", "No sales recorded", "Record sales or import M5 CSVs to rank top products."),
                    ),
                    spacing="3",
                    width="100%",
                ),
                style=CARD_STYLE,
            ),
            rx.box(
                rx.vstack(
                    rx.hstack(
                        rx.hstack(
                            rx.icon(tag="triangle_alert", size=16, color=RED),
                            rx.text("Low Stock Alerts", font_size="0.9375rem", font_weight="700", color=TEXT_PRIMARY),
                            spacing="2",
                            align="center",
                        ),
                        rx.spacer(),
                        rx.badge("Action Needed", color_scheme="red", variant="soft", size="1"),
                        width="100%",
                        align="center",
                    ),
                    rx.cond(
                        AppState.recent_recommendations.length() > 0,
                        rx.vstack(
                            rx.foreach(
                                AppState.recent_recommendations,
                                lambda r: rx.hstack(
                                    rx.vstack(
                                        rx.text(
                                            r["product_name"],
                                            font_size="0.8125rem",
                                            font_weight="600",
                                            color=TEXT_PRIMARY,
                                            max_width="14rem",
                                            is_truncated=True,
                                        ),
                                        rx.text(
                                            "Stock: ",
                                            r["current_stock"],
                                            " / Reorder: ",
                                            r["reorder_level"],
                                            font_size="0.7rem",
                                            color=TEXT_MUTED,
                                        ),
                                        spacing="0",
                                        align="start",
                                    ),
                                    rx.spacer(),
                                    rx.hstack(
                                        rx.badge(
                                            r["priority"],
                                            color_scheme=rx.cond(
                                                r["priority"] == "CRITICAL",
                                                "red",
                                                rx.cond(r["priority"] == "HIGH", "orange", "blue"),
                                            ),
                                            variant="soft",
                                            size="1",
                                        ),
                                        rx.badge("+", r["recommended_quantity"], " u", color_scheme="teal", variant="soft", size="1"),
                                        spacing="2",
                                    ),
                                    width="100%",
                                    padding="0.6rem 0.75rem",
                                    background_color=BG_MAIN,
                                    border=f"1px solid {BORDER}",
                                    border_radius="0.5rem",
                                    align="center",
                                ),
                            ),
                            spacing="2",
                            width="100%",
                        ),
                        empty_state("circle-check", "All stock levels healthy", "No products currently breach reorder thresholds."),
                    ),
                    rx.button(
                        "Review Reorder Guidance",
                        style=BTN_PRIMARY_STYLE,
                        width="100%",
                        on_click=lambda: AppState.set_view("reorder"),
                    ),
                    spacing="3",
                    width="100%",
                ),
                style=CARD_STYLE,
            ),
            columns=rx.breakpoints(initial="1", lg="2"),
            spacing="4",
            width="100%",
        ),
        # Row 3: Recent Inventory Transactions
        rx.box(
            rx.vstack(
                rx.hstack(
                    rx.vstack(
                        rx.text("Recent Inventory Transactions", font_size="0.9375rem", font_weight="700", color=TEXT_PRIMARY),
                        rx.text("Latest audited stock movements", font_size="0.75rem", color=TEXT_MUTED),
                        spacing="0",
                        align="start",
                    ),
                    rx.spacer(),
                    rx.button(
                        "Full Ledger",
                        style=BTN_SECONDARY_STYLE,
                        size="1",
                        on_click=lambda: AppState.set_view("inventory"),
                    ),
                    width="100%",
                    align="center",
                ),
                rx.cond(
                    AppState.recent_transactions.length() > 0,
                    rx.table.root(
                        rx.table.header(
                            rx.table.row(
                                rx.table.column_header_cell("Txn ID"),
                                rx.table.column_header_cell("Product"),
                                rx.table.column_header_cell("Type"),
                                rx.table.column_header_cell("Qty", justify="end"),
                                rx.table.column_header_cell("Reason"),
                                rx.table.column_header_cell("Timestamp"),
                            )
                        ),
                        rx.table.body(
                            rx.foreach(
                                AppState.recent_transactions,
                                lambda t: rx.table.row(
                                    rx.table.cell(rx.text(t["transaction_id"], font_family="monospace", font_weight="600", color=TEXT_PRIMARY, font_size="0.75rem")),
                                    rx.table.cell(rx.text(t["product_name"], max_width="14rem", is_truncated=True, color=TEXT_PRIMARY, font_size="0.8125rem")),
                                    rx.table.cell(
                                        rx.badge(
                                            t["transaction_type"],
                                            color_scheme=rx.cond(
                                                (t["transaction_type"] == "STOCK_IN")
                                                | (t["transaction_type"] == "RETURN")
                                                | (t["transaction_type"] == "PO_RECEIPT"),
                                                "teal",
                                                rx.cond(t["transaction_type"] == "MANUAL_ADJUSTMENT", "blue", "red"),
                                            ),
                                            variant="soft",
                                            size="1",
                                        )
                                    ),
                                    rx.table.cell(
                                        rx.text(
                                            t["quantity"],
                                            font_family="monospace",
                                            font_weight="700",
                                            color=rx.cond(t["is_positive"], TEAL, RED),
                                            font_size="0.8125rem",
                                        ),
                                        justify="end",
                                    ),
                                    rx.table.cell(rx.text(t["reason"], color=TEXT_SECONDARY, font_size="0.75rem", max_width="16rem", is_truncated=True)),
                                    rx.table.cell(rx.text(t["transaction_date"], color=TEXT_MUTED, font_size="0.75rem")),
                                ),
                            )
                        ),
                        width="100%",
                        size="2",
                    ),
                    empty_state("boxes", "No transactions yet", "Inventory movements will appear here automatically."),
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
