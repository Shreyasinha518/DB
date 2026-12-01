"""Sales invoicing and revenue ledger view with date/product filters and CSV export."""
import reflex as rx

from frontend.state import AppState
from frontend.styles import (
    ACCENT_BLUE,
    BTN_PRIMARY_STYLE,
    BTN_SECONDARY_STYLE,
    CARD_STYLE,
    GREEN,
    INPUT_STYLE,
    MODAL_STYLE,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    empty_state,
    page_banner,
)


def record_sale_modal() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.trigger(
            rx.button(
                rx.hstack(rx.icon(tag="plus", size=14), rx.text("Record New Sale"), spacing="2", align="center"),
                style=BTN_PRIMARY_STYLE,
            )
        ),
        rx.dialog.content(
            rx.vstack(
                rx.dialog.title("Record Customer Sale", color=TEXT_PRIMARY),
                rx.dialog.description(
                    "Verifies stock availability, decrements inventory atomically, and issues a sales invoice.",
                    color=TEXT_MUTED,
                    font_size="0.8125rem",
                ),
                rx.vstack(
                    rx.text("Product Sold *", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                    rx.select(
                        AppState.product_id_options,
                        value=AppState.sale_form_product_id,
                        on_change=AppState.set_sale_form_product_id,
                        style=INPUT_STYLE,
                        width="100%",
                    ),
                    rx.text(AppState.selected_sale_product_info, font_size="0.75rem", color=ACCENT_BLUE, font_weight="500"),
                    spacing="1",
                    align="start",
                    width="100%",
                ),
                rx.vstack(
                    rx.text("Quantity Sold *", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                    rx.input(
                        type="number",
                        value=AppState.sale_form_quantity,
                        on_change=AppState.set_sale_form_quantity,
                        style=INPUT_STYLE,
                        width="100%",
                    ),
                    spacing="1",
                    align="start",
                    width="100%",
                ),
                rx.hstack(
                    rx.dialog.close(rx.button("Cancel", style=BTN_SECONDARY_STYLE)),
                    rx.button("Confirm & Invoice", style=BTN_PRIMARY_STYLE, on_click=AppState.commit_sale),
                    justify="end",
                    width="100%",
                    spacing="2",
                ),
                spacing="3",
            ),
            style=MODAL_STYLE,
            max_width="28rem",
        ),
        open=AppState.is_sale_modal_open,
        on_open_change=AppState.set_is_sale_modal_open,
    )


def sales_view() -> rx.Component:
    return rx.vstack(
        page_banner(
            "Sales Invoicing & Revenue Ledger",
            "Atomic sales pipeline: verifies available stock, creates invoices, and feeds demand forecasting.",
            action=rx.hstack(
                rx.button(
                    rx.hstack(rx.icon(tag="download", size=14), rx.text("Export CSV"), spacing="2", align="center"),
                    style=BTN_SECONDARY_STYLE,
                    on_click=AppState.export_sales_csv,
                ),
                record_sale_modal(),
                spacing="2",
            ),
        ),
        # Filters bar
        rx.flex(
            rx.hstack(
                rx.text("Product:", font_size="0.75rem", color=TEXT_MUTED, font_weight="600"),
                rx.select(
                    AppState.product_filter_options,
                    value=AppState.sale_filter_product,
                    on_change=AppState.set_sale_filter_product,
                    style=INPUT_STYLE,
                ),
                spacing="2",
                align="center",
            ),
            rx.hstack(
                rx.text("From:", font_size="0.75rem", color=TEXT_MUTED, font_weight="600"),
                rx.input(type="date", value=AppState.sale_start_date, on_change=AppState.set_sale_start_date, style=INPUT_STYLE),
                rx.text("To:", font_size="0.75rem", color=TEXT_MUTED, font_weight="600"),
                rx.input(type="date", value=AppState.sale_end_date, on_change=AppState.set_sale_end_date, style=INPUT_STYLE),
                rx.button("Clear", style=BTN_SECONDARY_STYLE, size="1", on_click=AppState.clear_sale_filters),
                spacing="2",
                align="center",
                flex_wrap="wrap",
            ),
            direction=rx.breakpoints(initial="column", lg="row"),
            align=rx.breakpoints(initial="start", lg="center"),
            justify="between",
            gap="3",
            style=CARD_STYLE,
            width="100%",
            padding="0.85rem 1.25rem",
        ),
        # Sales Table
        rx.box(
            rx.cond(
                AppState.filtered_sales.length() > 0,
                rx.table.root(
                    rx.table.header(
                        rx.table.row(
                            rx.table.column_header_cell("Sale ID"),
                            rx.table.column_header_cell("Product Name"),
                            rx.table.column_header_cell("SKU"),
                            rx.table.column_header_cell("Source"),
                            rx.table.column_header_cell("Quantity", justify="end"),
                            rx.table.column_header_cell("Unit Price", justify="end"),
                            rx.table.column_header_cell("Total Amount", justify="end"),
                            rx.table.column_header_cell("Sale Date"),
                        )
                    ),
                    rx.table.body(
                        rx.foreach(
                            AppState.filtered_sales,
                            lambda s: rx.table.row(
                                rx.table.cell(rx.text(s["sale_id"], font_family="monospace", font_weight="600", color=TEXT_PRIMARY, font_size="0.75rem")),
                                rx.table.cell(rx.text(s["product_name"], font_weight="500", color=TEXT_PRIMARY, font_size="0.8125rem", max_width="15rem", is_truncated=True)),
                                rx.table.cell(rx.text(s["product_id"], font_family="monospace", color=TEXT_MUTED, font_size="0.75rem")),
                                rx.table.cell(
                                    rx.badge(
                                        s["data_source"],
                                        color_scheme=rx.cond(s["data_source"] == "M5_REAL", "purple", "gray"),
                                        variant="soft",
                                        size="1",
                                    )
                                ),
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
                empty_state("trending-up", "No matching sales records", "Record a new sale or relax your date/product filters."),
            ),
            style=CARD_STYLE,
            width="100%",
            overflow_x="auto",
        ),
        spacing="4",
        width="100%",
    )
