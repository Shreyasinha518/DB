"""Inventory balances and audited stock movement ledger view."""
import reflex as rx

from frontend.state import AppState
from frontend.styles import (
    ACCENT_BLUE,
    BTN_GREEN_STYLE,
    BTN_SECONDARY_STYLE,
    CARD_STYLE,
    INPUT_STYLE,
    MODAL_STYLE,
    RED,
    TEAL,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    empty_state,
    page_banner,
)


def stock_op_modal() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.trigger(
            rx.button(
                rx.hstack(rx.icon(tag="boxes", size=14), rx.text("Perform Stock Operation"), spacing="2", align="center"),
                style=BTN_GREEN_STYLE,
            )
        ),
        rx.dialog.content(
            rx.vstack(
                rx.dialog.title("Execute Stock Operation", color=TEXT_PRIMARY),
                rx.dialog.description(
                    "Audited inventory modification enforcing non-negative stock invariants.",
                    color=TEXT_MUTED,
                    font_size="0.8125rem",
                ),
                rx.vstack(
                    rx.text("Transaction Type *", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                    rx.select(
                        ["STOCK_IN", "STOCK_OUT", "RETURN", "MANUAL_ADJUSTMENT"],
                        value=AppState.stock_op_type,
                        on_change=AppState.set_stock_op_type,
                        style=INPUT_STYLE,
                        width="100%",
                    ),
                    spacing="1",
                    align="start",
                    width="100%",
                ),
                rx.vstack(
                    rx.text("Product *", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                    rx.select(
                        AppState.product_id_options,
                        value=AppState.stock_op_product_id,
                        on_change=AppState.set_stock_op_product_id,
                        style=INPUT_STYLE,
                        width="100%",
                    ),
                    rx.text(AppState.selected_stock_product_info, font_size="0.75rem", color=ACCENT_BLUE, font_weight="500"),
                    spacing="1",
                    align="start",
                    width="100%",
                ),
                rx.vstack(
                    rx.text("Quantity (signed delta for manual adjustment) *", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                    rx.input(
                        type="number",
                        value=AppState.stock_op_quantity,
                        on_change=AppState.set_stock_op_quantity,
                        style=INPUT_STYLE,
                        width="100%",
                    ),
                    spacing="1",
                    align="start",
                    width="100%",
                ),
                rx.vstack(
                    rx.text("Reason *", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                    rx.input(
                        placeholder="e.g. Supplier delivery, damaged unit, audit reconciliation",
                        value=AppState.stock_op_reason,
                        on_change=AppState.set_stock_op_reason,
                        style=INPUT_STYLE,
                        width="100%",
                    ),
                    spacing="1",
                    align="start",
                    width="100%",
                ),
                rx.hstack(
                    rx.dialog.close(rx.button("Cancel", style=BTN_SECONDARY_STYLE)),
                    rx.button("Commit Operation", style=BTN_GREEN_STYLE, on_click=AppState.execute_stock_operation),
                    justify="end",
                    width="100%",
                    spacing="2",
                ),
                spacing="3",
            ),
            style=MODAL_STYLE,
            max_width="30rem",
        ),
        open=AppState.is_stock_modal_open,
        on_open_change=AppState.set_is_stock_modal_open,
    )


def inventory_view() -> rx.Component:
    return rx.vstack(
        page_banner(
            "Inventory Balances & Audit Ledger",
            "Monitor real-time stock quantities, execute audited stock-ins/outs, and inspect movement history.",
            action=stock_op_modal(),
        ),
        # Warehouse Balances Table
        rx.box(
            rx.vstack(
                rx.hstack(
                    rx.text("Active Warehouse Balances", font_size="0.9375rem", font_weight="700", color=TEXT_PRIMARY),
                    rx.spacer(),
                    rx.badge(AppState.filtered_inventory.length(), " SKUs", color_scheme="blue", variant="soft", size="1"),
                    width="100%",
                    align="center",
                ),
                rx.cond(
                    AppState.filtered_inventory.length() > 0,
                    rx.table.root(
                        rx.table.header(
                            rx.table.row(
                                rx.table.column_header_cell("Product Name"),
                                rx.table.column_header_cell("SKU / ID"),
                                rx.table.column_header_cell("Category"),
                                rx.table.column_header_cell("Available Stock", justify="end"),
                                rx.table.column_header_cell("Reorder Level", justify="end"),
                                rx.table.column_header_cell("Status"),
                                rx.table.column_header_cell("Last Updated"),
                            )
                        ),
                        rx.table.body(
                            rx.foreach(
                                AppState.filtered_inventory,
                                lambda inv: rx.table.row(
                                    rx.table.cell(rx.text(inv["product_name"], font_weight="600", color=TEXT_PRIMARY, font_size="0.8125rem", max_width="16rem", is_truncated=True)),
                                    rx.table.cell(rx.text(inv["product_id"], font_family="monospace", color=TEXT_MUTED, font_size="0.75rem")),
                                    rx.table.cell(rx.badge(inv["category"], color_scheme="blue", variant="soft", size="1")),
                                    rx.table.cell(rx.text(inv["current_stock"], font_family="monospace", font_weight="700", color=TEXT_PRIMARY, font_size="0.875rem"), justify="end"),
                                    rx.table.cell(rx.text(inv["reorder_level"], font_family="monospace", color=TEXT_MUTED, font_size="0.75rem"), justify="end"),
                                    rx.table.cell(
                                        rx.badge(
                                            inv["status"],
                                            color_scheme=rx.cond(
                                                inv["status"] == "HEALTHY",
                                                "teal",
                                                rx.cond(inv["status"] == "LOW", "orange", "red"),
                                            ),
                                            variant="soft",
                                            size="1",
                                        )
                                    ),
                                    rx.table.cell(rx.text(inv["last_updated"], color=TEXT_MUTED, font_size="0.75rem")),
                                ),
                            )
                        ),
                        width="100%",
                        size="2",
                    ),
                    empty_state("boxes", "No inventory records", "Add products to track warehouse balances."),
                ),
                spacing="3",
                width="100%",
            ),
            style=CARD_STYLE,
            width="100%",
            overflow_x="auto",
        ),
        # Movement History Ledger
        rx.box(
            rx.vstack(
                rx.flex(
                    rx.text("Stock Movement Audit Ledger", font_size="0.9375rem", font_weight="700", color=TEXT_PRIMARY),
                    rx.spacer(),
                    rx.select(
                        ["ALL", "STOCK_IN", "STOCK_OUT", "RETURN", "MANUAL_ADJUSTMENT", "SALE_DEDUCTION", "PO_RECEIPT"],
                        value=AppState.inventory_type_filter,
                        on_change=AppState.set_inventory_type_filter,
                        style=INPUT_STYLE,
                    ),
                    direction=rx.breakpoints(initial="column", sm="row"),
                    align=rx.breakpoints(initial="start", sm="center"),
                    gap="2",
                    width="100%",
                ),
                rx.cond(
                    AppState.filtered_transactions.length() > 0,
                    rx.table.root(
                        rx.table.header(
                            rx.table.row(
                                rx.table.column_header_cell("Txn ID"),
                                rx.table.column_header_cell("Product"),
                                rx.table.column_header_cell("Operation"),
                                rx.table.column_header_cell("Units", justify="end"),
                                rx.table.column_header_cell("Reason"),
                                rx.table.column_header_cell("User"),
                                rx.table.column_header_cell("Timestamp"),
                            )
                        ),
                        rx.table.body(
                            rx.foreach(
                                AppState.filtered_transactions,
                                lambda t: rx.table.row(
                                    rx.table.cell(rx.text(t["transaction_id"], font_family="monospace", font_weight="600", color=TEXT_PRIMARY, font_size="0.75rem")),
                                    rx.table.cell(rx.text(t["product_name"], color=TEXT_PRIMARY, font_size="0.8125rem", max_width="14rem", is_truncated=True)),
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
                                    rx.table.cell(rx.text(t["reason"], color=TEXT_SECONDARY, font_size="0.75rem")),
                                    rx.table.cell(rx.text(t["user"], color=TEXT_MUTED, font_size="0.75rem")),
                                    rx.table.cell(rx.text(t["transaction_date"], color=TEXT_MUTED, font_size="0.75rem")),
                                ),
                            )
                        ),
                        width="100%",
                        size="2",
                    ),
                    empty_state("boxes", "No matching transactions", "Try changing the operation type filter."),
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
