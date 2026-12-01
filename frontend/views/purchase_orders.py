"""Purchase order creation, status filtering, and lifecycle management view."""
import reflex as rx

from frontend.state import AppState
from frontend.styles import (
    ACCENT_BLUE,
    BTN_GREEN_STYLE,
    BTN_PRIMARY_STYLE,
    BTN_PURPLE_STYLE,
    BTN_SECONDARY_STYLE,
    CARD_STYLE,
    INPUT_STYLE,
    MODAL_STYLE,
    RED,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    empty_state,
    page_banner,
)


def create_po_modal() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.trigger(
            rx.button(
                rx.hstack(rx.icon(tag="plus", size=14), rx.text("Create Purchase Order"), spacing="2", align="center"),
                style=BTN_PRIMARY_STYLE,
            )
        ),
        rx.dialog.content(
            rx.vstack(
                rx.dialog.title("Create Purchase Order", color=TEXT_PRIMARY),
                rx.dialog.description(
                    "Draft a vendor purchase order and commit it to the procurement schedule.",
                    color=TEXT_MUTED,
                    font_size="0.8125rem",
                ),
                rx.grid(
                    rx.vstack(
                        rx.text("Supplier (Vendor) *", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.select(
                            AppState.supplier_id_options,
                            value=AppState.po_supplier_id,
                            on_change=AppState.set_po_supplier_id,
                            style=INPUT_STYLE,
                            width="100%",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Expected Delivery Date *", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(
                            type="date",
                            value=AppState.po_delivery_date,
                            on_change=AppState.set_po_delivery_date,
                            style=INPUT_STYLE,
                            width="100%",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    columns="2",
                    spacing="3",
                    width="100%",
                ),
                rx.grid(
                    rx.vstack(
                        rx.text("Product Item *", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.select(
                            AppState.product_id_options,
                            value=AppState.po_item_product_id,
                            on_change=AppState.set_po_item_product_id,
                            style=INPUT_STYLE,
                            width="100%",
                        ),
                        rx.text(AppState.selected_po_product_info, font_size="0.6875rem", color=ACCENT_BLUE),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Order Quantity *", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(
                            type="number",
                            value=AppState.po_item_quantity,
                            on_change=AppState.set_po_item_quantity,
                            style=INPUT_STYLE,
                            width="100%",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    columns="2",
                    spacing="3",
                    width="100%",
                ),
                rx.vstack(
                    rx.text("Notes", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                    rx.input(
                        placeholder="Contract reference, delivery dock...",
                        value=AppState.po_notes,
                        on_change=AppState.set_po_notes,
                        style=INPUT_STYLE,
                        width="100%",
                    ),
                    spacing="1",
                    align="start",
                    width="100%",
                ),
                rx.hstack(
                    rx.dialog.close(rx.button("Cancel", style=BTN_SECONDARY_STYLE)),
                    rx.button("Submit Purchase Order", style=BTN_PRIMARY_STYLE, on_click=AppState.submit_po),
                    justify="end",
                    width="100%",
                    spacing="2",
                ),
                spacing="3",
            ),
            style=MODAL_STYLE,
            max_width="32rem",
        ),
        open=AppState.is_create_po_open,
        on_open_change=AppState.set_is_create_po_open,
    )


def purchase_orders_view() -> rx.Component:
    return rx.vstack(
        page_banner(
            "Purchase Order Lifecycle & Procurement",
            "Workflow: Pending → Approved → Ordered → Received (auto-replenishes stock and logs PO_RECEIPT).",
            action=create_po_modal(),
        ),
        # Filter bar
        rx.flex(
            rx.text("Showing ", AppState.filtered_purchase_orders.length(), " purchase orders", font_size="0.75rem", color=TEXT_MUTED, font_weight="500"),
            rx.spacer(),
            rx.hstack(
                rx.text("Status:", font_size="0.75rem", color=TEXT_MUTED, font_weight="600"),
                rx.select(
                    ["ALL", "Pending", "Approved", "Ordered", "Received", "Cancelled"],
                    value=AppState.po_status_filter,
                    on_change=AppState.set_po_status_filter,
                    style=INPUT_STYLE,
                ),
                spacing="2",
                align="center",
            ),
            direction=rx.breakpoints(initial="column", sm="row"),
            align=rx.breakpoints(initial="start", sm="center"),
            gap="2",
            style=CARD_STYLE,
            width="100%",
            padding="0.85rem 1.25rem",
        ),
        # PO Table
        rx.box(
            rx.cond(
                AppState.filtered_purchase_orders.length() > 0,
                rx.table.root(
                    rx.table.header(
                        rx.table.row(
                            rx.table.column_header_cell("PO Number"),
                            rx.table.column_header_cell("Supplier"),
                            rx.table.column_header_cell("Items"),
                            rx.table.column_header_cell("Order Date"),
                            rx.table.column_header_cell("Expected Delivery"),
                            rx.table.column_header_cell("Total", justify="end"),
                            rx.table.column_header_cell("Status"),
                            rx.table.column_header_cell("Lifecycle Actions", justify="center"),
                        )
                    ),
                    rx.table.body(
                        rx.foreach(
                            AppState.filtered_purchase_orders,
                            lambda po: rx.table.row(
                                rx.table.cell(rx.text(po["po_id"], font_family="monospace", font_weight="600", color=TEXT_PRIMARY, font_size="0.75rem")),
                                rx.table.cell(rx.text(po["supplier_name"], font_weight="500", color=TEXT_PRIMARY, font_size="0.8125rem", max_width="12rem", is_truncated=True)),
                                rx.table.cell(rx.text(po["items_summary"], color=TEXT_SECONDARY, font_size="0.75rem", max_width="13rem", is_truncated=True)),
                                rx.table.cell(rx.text(po["order_date"], color=TEXT_MUTED, font_size="0.75rem")),
                                rx.table.cell(rx.text(po["expected_delivery"], color=TEXT_MUTED, font_size="0.75rem")),
                                rx.table.cell(rx.text(po["total_amount_display"], font_family="monospace", font_weight="700", color=TEXT_PRIMARY, font_size="0.8125rem"), justify="end"),
                                rx.table.cell(
                                    rx.badge(
                                        po["status"],
                                        color_scheme=rx.cond(
                                            po["status"] == "Received",
                                            "teal",
                                            rx.cond(
                                                po["status"] == "Approved",
                                                "blue",
                                                rx.cond(
                                                    po["status"] == "Ordered",
                                                    "purple",
                                                    rx.cond(po["status"] == "Cancelled", "red", "orange"),
                                                ),
                                            ),
                                        ),
                                        variant="soft",
                                        size="1",
                                    )
                                ),
                                rx.table.cell(
                                    rx.hstack(
                                        rx.cond(
                                            po["status"] == "Pending",
                                            rx.button("Approve", style=BTN_PRIMARY_STYLE, on_click=lambda: AppState.update_po_status(po["po_id"], "Approved")),
                                            rx.fragment(),
                                        ),
                                        rx.cond(
                                            po["status"] == "Approved",
                                            rx.button("Dispatch", style=BTN_PURPLE_STYLE, on_click=lambda: AppState.update_po_status(po["po_id"], "Ordered")),
                                            rx.fragment(),
                                        ),
                                        rx.cond(
                                            po["status"] == "Ordered",
                                            rx.button("Receive Goods", style=BTN_GREEN_STYLE, on_click=lambda: AppState.update_po_status(po["po_id"], "Received")),
                                            rx.fragment(),
                                        ),
                                        rx.cond(
                                            (po["status"] != "Received") & (po["status"] != "Cancelled"),
                                            rx.button("Cancel", variant="ghost", color=RED, white_space="nowrap", on_click=lambda: AppState.update_po_status(po["po_id"], "Cancelled")),
                                            rx.fragment(),
                                        ),
                                        spacing="2",
                                        justify="center",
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
                empty_state("shopping-bag", "No matching purchase orders", "Create a new PO or adjust your status filter."),
            ),
            style=CARD_STYLE,
            width="100%",
            overflow_x="auto",
        ),
        spacing="4",
        width="100%",
    )
