"""Reorder alerts and automated replenishment recommendations view."""
import reflex as rx

from frontend.state import AppState
from frontend.styles import (
    ACCENT_BLUE,
    BTN_PRIMARY_STYLE,
    CARD_STYLE,
    INPUT_STYLE,
    TEAL,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    empty_state,
    page_banner,
)


def reorder_view() -> rx.Component:
    return rx.vstack(
        page_banner(
            "Low Stock Alerts & Reorder Guidance",
            "Target Stock = (2 × Reorder Level) + Lead-Time Demand (7d) + Safety Stock (50% Reorder Level).",
            action=rx.hstack(
                rx.text("Priority:", font_size="0.75rem", color=TEXT_MUTED, font_weight="600"),
                rx.select(
                    ["ALL", "CRITICAL", "HIGH", "MEDIUM"],
                    value=AppState.reorder_priority_filter,
                    on_change=AppState.set_reorder_priority_filter,
                    style=INPUT_STYLE,
                ),
                spacing="2",
                align="center",
            ),
        ),
        rx.box(
            rx.cond(
                AppState.filtered_recommendations.length() > 0,
                rx.table.root(
                    rx.table.header(
                        rx.table.row(
                            rx.table.column_header_cell("Priority"),
                            rx.table.column_header_cell("Product Name"),
                            rx.table.column_header_cell("SKU"),
                            rx.table.column_header_cell("Stock", justify="end"),
                            rx.table.column_header_cell("Reorder Lvl", justify="end"),
                            rx.table.column_header_cell("Safety Stock", justify="end"),
                            rx.table.column_header_cell("Lead Demand", justify="end"),
                            rx.table.column_header_cell("30D Forecast", justify="end"),
                            rx.table.column_header_cell("Suggested Qty", justify="end"),
                            rx.table.column_header_cell("PO Status"),
                            rx.table.column_header_cell("Action", justify="center"),
                        )
                    ),
                    rx.table.body(
                        rx.foreach(
                            AppState.filtered_recommendations,
                            lambda r: rx.table.row(
                                rx.table.cell(
                                    rx.badge(
                                        r["priority"],
                                        color_scheme=rx.cond(
                                            r["priority"] == "CRITICAL",
                                            "red",
                                            rx.cond(r["priority"] == "HIGH", "orange", "blue"),
                                        ),
                                        variant="soft",
                                        size="1",
                                    )
                                ),
                                rx.table.cell(rx.text(r["product_name"], font_weight="600", color=TEXT_PRIMARY, font_size="0.8125rem", max_width="13rem", is_truncated=True)),
                                rx.table.cell(rx.text(r["product_id"], font_family="monospace", color=TEXT_MUTED, font_size="0.75rem")),
                                rx.table.cell(rx.text(r["current_stock"], font_family="monospace", font_weight="700", color=TEXT_PRIMARY, font_size="0.8125rem"), justify="end"),
                                rx.table.cell(rx.text(r["reorder_level"], font_family="monospace", color=TEXT_MUTED, font_size="0.75rem"), justify="end"),
                                rx.table.cell(rx.text(r["safety_stock"], font_family="monospace", color=TEXT_SECONDARY, font_size="0.75rem"), justify="end"),
                                rx.table.cell(rx.text(r["lead_time_demand"], font_family="monospace", color=TEXT_SECONDARY, font_size="0.75rem"), justify="end"),
                                rx.table.cell(rx.text(r["forecasted_demand"], font_family="monospace", color=ACCENT_BLUE, font_size="0.75rem"), justify="end"),
                                rx.table.cell(rx.text("+", r["recommended_quantity"], font_family="monospace", font_weight="700", color=TEAL, font_size="0.875rem"), justify="end"),
                                rx.table.cell(
                                    rx.badge(
                                        r["status"],
                                        color_scheme=rx.cond(r["status"] == "ORDERED", "teal", "gray"),
                                        variant="soft",
                                        size="1",
                                    )
                                ),
                                rx.table.cell(
                                    rx.button(
                                        "Create PO",
                                        style=BTN_PRIMARY_STYLE,
                                        on_click=lambda: AppState.prepare_po_from_recommendation(
                                            r["product_id"],
                                            r["supplier_id"],
                                            r["recommended_quantity"],
                                        ),
                                    ),
                                    justify="center",
                                ),
                            ),
                        )
                    ),
                    width="100%",
                    min_width="max-content",
                    white_space="nowrap",
                    size="2",
                ),
                empty_state("circle-check", "No reorder alerts match filter", "All filtered items are adequately stocked."),
            ),
            style=CARD_STYLE,
            width="100%",
            overflow_x="auto",
        ),
        spacing="4",
        width="100%",
    )
