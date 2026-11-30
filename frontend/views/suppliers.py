"""Supplier directory and vendor CRUD management view."""
import reflex as rx

from frontend.state import AppState
from frontend.styles import (
    ACCENT_BLUE,
    BTN_PRIMARY_STYLE,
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


def add_supplier_modal() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.trigger(
            rx.button(
                rx.hstack(rx.icon(tag="plus", size=14), rx.text("Add Supplier"), spacing="2", align="center"),
                style=BTN_PRIMARY_STYLE,
            )
        ),
        rx.dialog.content(
            rx.vstack(
                rx.dialog.title("Enroll New Supplier", color=TEXT_PRIMARY),
                rx.dialog.description(
                    "Register vendor entity, contact channel, and physical address.",
                    color=TEXT_MUTED,
                    font_size="0.8125rem",
                ),
                rx.grid(
                    rx.vstack(
                        rx.text("Supplier ID (PK) *", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(placeholder="SUP-109", value=AppState.sup_id, on_change=AppState.set_sup_id, style=INPUT_STYLE, width="100%"),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Company Name *", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(placeholder="Apex Logistics Ltd.", value=AppState.sup_name, on_change=AppState.set_sup_name, style=INPUT_STYLE, width="100%"),
                        spacing="1",
                        align="start",
                    ),
                    columns="2",
                    spacing="3",
                    width="100%",
                ),
                rx.grid(
                    rx.vstack(
                        rx.text("Contact Person", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(placeholder="Jane Doe", value=AppState.sup_contact, on_change=AppState.set_sup_contact, style=INPUT_STYLE, width="100%"),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Email", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(type="email", placeholder="orders@vendor.com", value=AppState.sup_email, on_change=AppState.set_sup_email, style=INPUT_STYLE, width="100%"),
                        spacing="1",
                        align="start",
                    ),
                    columns="2",
                    spacing="3",
                    width="100%",
                ),
                rx.grid(
                    rx.vstack(
                        rx.text("Phone", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(placeholder="+1 (555) 000-0000", value=AppState.sup_phone, on_change=AppState.set_sup_phone, style=INPUT_STYLE, width="100%"),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Address", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(placeholder="City, State, Zip", value=AppState.sup_address, on_change=AppState.set_sup_address, style=INPUT_STYLE, width="100%"),
                        spacing="1",
                        align="start",
                    ),
                    columns="2",
                    spacing="3",
                    width="100%",
                ),
                rx.hstack(
                    rx.dialog.close(rx.button("Cancel", style=BTN_SECONDARY_STYLE)),
                    rx.button("Save Supplier", style=BTN_PRIMARY_STYLE, on_click=AppState.add_supplier),
                    justify="end",
                    width="100%",
                    spacing="2",
                ),
                spacing="3",
            ),
            style=MODAL_STYLE,
            max_width="32rem",
        ),
        open=AppState.is_add_supplier_open,
        on_open_change=AppState.set_is_add_supplier_open,
    )


def edit_supplier_modal() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.vstack(
                rx.dialog.title("Edit Supplier", color=TEXT_PRIMARY),
                rx.dialog.description("Updating vendor: ", AppState.edit_sup_id, color=TEXT_MUTED, font_size="0.8125rem"),
                rx.vstack(
                    rx.text("Company Name *", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                    rx.input(value=AppState.edit_sup_name, on_change=AppState.set_edit_sup_name, style=INPUT_STYLE, width="100%"),
                    spacing="1",
                    align="start",
                    width="100%",
                ),
                rx.grid(
                    rx.vstack(
                        rx.text("Contact Person", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(value=AppState.edit_sup_contact, on_change=AppState.set_edit_sup_contact, style=INPUT_STYLE, width="100%"),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Email", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(value=AppState.edit_sup_email, on_change=AppState.set_edit_sup_email, style=INPUT_STYLE, width="100%"),
                        spacing="1",
                        align="start",
                    ),
                    columns="2",
                    spacing="3",
                    width="100%",
                ),
                rx.grid(
                    rx.vstack(
                        rx.text("Phone", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(value=AppState.edit_sup_phone, on_change=AppState.set_edit_sup_phone, style=INPUT_STYLE, width="100%"),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Address", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(value=AppState.edit_sup_address, on_change=AppState.set_edit_sup_address, style=INPUT_STYLE, width="100%"),
                        spacing="1",
                        align="start",
                    ),
                    columns="2",
                    spacing="3",
                    width="100%",
                ),
                rx.hstack(
                    rx.dialog.close(rx.button("Cancel", style=BTN_SECONDARY_STYLE)),
                    rx.button("Save Changes", style=BTN_PRIMARY_STYLE, on_click=AppState.save_supplier_edit),
                    justify="end",
                    width="100%",
                    spacing="2",
                ),
                spacing="3",
            ),
            style=MODAL_STYLE,
            max_width="32rem",
        ),
        open=AppState.is_edit_supplier_open,
        on_open_change=AppState.set_is_edit_supplier_open,
    )


def suppliers_view() -> rx.Component:
    return rx.vstack(
        page_banner(
            "Supplier Directory & Vendor Relations",
            "Maintain authorized vendors, contact details, and supplied catalog item counts.",
            action=add_supplier_modal(),
        ),
        edit_supplier_modal(),
        rx.box(
            rx.cond(
                AppState.filtered_suppliers.length() > 0,
                rx.table.root(
                    rx.table.header(
                        rx.table.row(
                            rx.table.column_header_cell("Supplier ID"),
                            rx.table.column_header_cell("Company Name"),
                            rx.table.column_header_cell("Contact"),
                            rx.table.column_header_cell("Email"),
                            rx.table.column_header_cell("Phone"),
                            rx.table.column_header_cell("Address"),
                            rx.table.column_header_cell("Catalog Items", justify="center"),
                            rx.table.column_header_cell("Actions", justify="center"),
                        )
                    ),
                    rx.table.body(
                        rx.foreach(
                            AppState.filtered_suppliers,
                            lambda s: rx.table.row(
                                rx.table.cell(rx.text(s["supplier_id"], font_family="monospace", font_weight="600", color=TEXT_PRIMARY, font_size="0.75rem")),
                                rx.table.cell(rx.text(s["supplier_name"], font_weight="600", color=TEXT_PRIMARY, font_size="0.8125rem")),
                                rx.table.cell(rx.text(s["contact_person"], color=TEXT_SECONDARY, font_size="0.75rem")),
                                rx.table.cell(rx.text(s["email"], font_family="monospace", color=TEXT_MUTED, font_size="0.75rem")),
                                rx.table.cell(rx.text(s["phone"], color=TEXT_MUTED, font_size="0.75rem")),
                                rx.table.cell(rx.text(s["address"], color=TEXT_MUTED, font_size="0.75rem", max_width="13rem", is_truncated=True)),
                                rx.table.cell(rx.badge(s["product_count"], " items", color_scheme="blue", variant="soft", size="1"), justify="center"),
                                rx.table.cell(
                                    rx.hstack(
                                        rx.button(
                                            rx.icon(tag="pencil", size=13, color=ACCENT_BLUE),
                                            variant="ghost",
                                            size="1",
                                            on_click=lambda: AppState.open_edit_supplier(s["supplier_id"]),
                                        ),
                                        rx.button(
                                            rx.icon(tag="trash-2", size=13, color=RED),
                                            variant="ghost",
                                            size="1",
                                            on_click=lambda: AppState.delete_supplier(s["supplier_id"]),
                                        ),
                                        spacing="1",
                                        justify="center",
                                    ),
                                    justify="center",
                                ),
                            ),
                        )
                    ),
                    width="100%",
                    size="2",
                ),
                empty_state("truck", "No matching suppliers", "Enroll a supplier or clear your search query."),
            ),
            style=CARD_STYLE,
            width="100%",
            overflow_x="auto",
        ),
        spacing="4",
        width="100%",
    )
