"""Product catalog management view with dynamic filters, CRUD modals, and CSV export."""
import reflex as rx

from frontend.state import AppState
from frontend.styles import (
    ACCENT_BLUE,
    BG_TABLE,
    BORDER,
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


def add_product_modal() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.trigger(
            rx.button(
                rx.hstack(rx.icon(tag="plus", size=14), rx.text("Add Product"), spacing="2", align="center"),
                style=BTN_PRIMARY_STYLE,
            )
        ),
        rx.dialog.content(
            rx.vstack(
                rx.dialog.title("Register New Product", color=TEXT_PRIMARY),
                rx.dialog.description(
                    "Add a catalog SKU and set its initial inventory balance in SQLite.",
                    color=TEXT_MUTED,
                    font_size="0.8125rem",
                ),
                rx.grid(
                    rx.vstack(
                        rx.text("Product ID (Unique PK) *", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(
                            placeholder="PRD-XX-01",
                            value=AppState.form_product_id,
                            on_change=AppState.set_form_product_id,
                            style=INPUT_STYLE,
                            width="100%",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Product Name *", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(
                            placeholder="e.g. 4K Monitor",
                            value=AppState.form_product_name,
                            on_change=AppState.set_form_product_name,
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
                        rx.text("Category", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.select(
                            AppState.product_category_options,
                            value=AppState.form_category,
                            on_change=AppState.set_form_category,
                            style=INPUT_STYLE,
                            width="100%",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Supplier (FK)", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.select(
                            AppState.supplier_id_options,
                            value=AppState.form_supplier_id,
                            on_change=AppState.set_form_supplier_id,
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
                        rx.text("Unit Price (₹)", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(
                            type="number",
                            value=AppState.form_unit_price,
                            on_change=AppState.set_form_unit_price,
                            style=INPUT_STYLE,
                            width="100%",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Initial Stock", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(
                            type="number",
                            value=AppState.form_initial_stock,
                            on_change=AppState.set_form_initial_stock,
                            style=INPUT_STYLE,
                            width="100%",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Reorder Level", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(
                            type="number",
                            value=AppState.form_reorder_level,
                            on_change=AppState.set_form_reorder_level,
                            style=INPUT_STYLE,
                            width="100%",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    columns="3",
                    spacing="3",
                    width="100%",
                ),
                rx.vstack(
                    rx.text("Description", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                    rx.text_area(
                        placeholder="Product specifications...",
                        value=AppState.form_description,
                        on_change=AppState.set_form_description,
                        style=INPUT_STYLE,
                        width="100%",
                    ),
                    spacing="1",
                    align="start",
                    width="100%",
                ),
                rx.hstack(
                    rx.dialog.close(rx.button("Cancel", style=BTN_SECONDARY_STYLE)),
                    rx.button("Save Product", style=BTN_PRIMARY_STYLE, on_click=AppState.add_product),
                    justify="end",
                    width="100%",
                    spacing="2",
                ),
                spacing="3",
            ),
            style=MODAL_STYLE,
            max_width="34rem",
        ),
        open=AppState.is_add_product_open,
        on_open_change=AppState.set_is_add_product_open,
    )


def edit_product_modal() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.vstack(
                rx.dialog.title("Edit Product Details", color=TEXT_PRIMARY),
                rx.dialog.description(
                    "Updating SKU: ",
                    AppState.edit_product_id,
                    color=TEXT_MUTED,
                    font_size="0.8125rem",
                ),
                rx.vstack(
                    rx.text("Product Name *", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                    rx.input(
                        value=AppState.edit_product_name,
                        on_change=AppState.set_edit_product_name,
                        style=INPUT_STYLE,
                        width="100%",
                    ),
                    spacing="1",
                    align="start",
                    width="100%",
                ),
                rx.grid(
                    rx.vstack(
                        rx.text("Category", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.select(
                            AppState.product_category_options,
                            value=AppState.edit_category,
                            on_change=AppState.set_edit_category,
                            style=INPUT_STYLE,
                            width="100%",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Supplier (FK)", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.select(
                            AppState.supplier_id_options,
                            value=AppState.edit_supplier_id,
                            on_change=AppState.set_edit_supplier_id,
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
                        rx.text("Unit Price (₹)", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(
                            type="number",
                            value=AppState.edit_unit_price,
                            on_change=AppState.set_edit_unit_price,
                            style=INPUT_STYLE,
                            width="100%",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Reorder Level", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(
                            type="number",
                            value=AppState.edit_reorder_level,
                            on_change=AppState.set_edit_reorder_level,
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
                    rx.text("Description", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                    rx.text_area(
                        value=AppState.edit_description,
                        on_change=AppState.set_edit_description,
                        style=INPUT_STYLE,
                        width="100%",
                    ),
                    spacing="1",
                    align="start",
                    width="100%",
                ),
                rx.hstack(
                    rx.dialog.close(rx.button("Cancel", style=BTN_SECONDARY_STYLE)),
                    rx.button("Save Changes", style=BTN_PRIMARY_STYLE, on_click=AppState.save_product_edit),
                    justify="end",
                    width="100%",
                    spacing="2",
                ),
                spacing="3",
            ),
            style=MODAL_STYLE,
            max_width="32rem",
        ),
        open=AppState.is_edit_product_open,
        on_open_change=AppState.set_is_edit_product_open,
    )


def products_view() -> rx.Component:
    return rx.vstack(
        page_banner(
            "Product Catalog & Master Records",
            "Manage SKU specifications, supplier links, pricing, and reorder thresholds.",
            action=rx.hstack(
                rx.button(
                    rx.hstack(rx.icon(tag="download", size=14), rx.text("Export CSV"), spacing="2", align="center"),
                    style=BTN_SECONDARY_STYLE,
                    on_click=AppState.export_products_csv,
                ),
                add_product_modal(),
                spacing="2",
            ),
        ),
        edit_product_modal(),
        # Filter bar
        rx.flex(
            rx.text(
                "Showing ",
                AppState.filtered_products.length(),
                " of ",
                AppState.total_products_count,
                " items",
                font_size="0.75rem",
                color=TEXT_MUTED,
                font_weight="500",
            ),
            rx.spacer(),
            rx.hstack(
                rx.select(
                    AppState.category_filter_options,
                    value=AppState.product_category_filter,
                    on_change=AppState.set_product_category_filter,
                    style=INPUT_STYLE,
                ),
                rx.select(
                    ["ALL", "HEALTHY", "LOW", "CRITICAL", "OUT_OF_STOCK"],
                    value=AppState.product_status_filter,
                    on_change=AppState.set_product_status_filter,
                    style=INPUT_STYLE,
                ),
                rx.select(
                    ["ALL", "SAMPLE", "M5_REAL"],
                    value=AppState.product_source_filter,
                    on_change=AppState.set_product_source_filter,
                    style=INPUT_STYLE,
                ),
                spacing="2",
                flex_wrap="wrap",
            ),
            direction=rx.breakpoints(initial="column", md="row"),
            align=rx.breakpoints(initial="start", md="center"),
            gap="3",
            style=CARD_STYLE,
            width="100%",
            padding="0.85rem 1.25rem",
        ),
        # Products Table
        rx.box(
            rx.cond(
                AppState.filtered_products.length() > 0,
                rx.table.root(
                    rx.table.header(
                        rx.table.row(
                            rx.table.column_header_cell("SKU / ID"),
                            rx.table.column_header_cell("Product Name"),
                            rx.table.column_header_cell("Category"),
                            rx.table.column_header_cell("Source"),
                            rx.table.column_header_cell("Unit Price", justify="end"),
                            rx.table.column_header_cell("Stock", justify="end"),
                            rx.table.column_header_cell("Reorder", justify="end"),
                            rx.table.column_header_cell("Supplier"),
                            rx.table.column_header_cell("Status"),
                            rx.table.column_header_cell("Actions", justify="center"),
                        )
                    ),
                    rx.table.body(
                        rx.foreach(
                            AppState.filtered_products,
                            lambda p: rx.table.row(
                                rx.table.cell(rx.text(p["product_id"], font_family="monospace", font_weight="600", color=TEXT_PRIMARY, font_size="0.75rem")),
                                rx.table.cell(rx.text(p["product_name"], font_weight="500", color=TEXT_PRIMARY, font_size="0.8125rem", max_width="15rem", is_truncated=True)),
                                rx.table.cell(rx.badge(p["category"], color_scheme="blue", variant="soft", size="1")),
                                rx.table.cell(
                                    rx.badge(
                                        p["data_source"],
                                        color_scheme=rx.cond(p["data_source"] == "M5_REAL", "purple", "gray"),
                                        variant="soft",
                                        size="1",
                                    )
                                ),
                                rx.table.cell(rx.text(p["unit_price_display"], font_family="monospace", color=TEXT_PRIMARY, font_size="0.8125rem"), justify="end"),
                                rx.table.cell(rx.text(p["current_stock"], font_family="monospace", font_weight="700", color=TEXT_PRIMARY, font_size="0.8125rem"), justify="end"),
                                rx.table.cell(rx.text(p["reorder_level"], font_family="monospace", color=TEXT_MUTED, font_size="0.75rem"), justify="end"),
                                rx.table.cell(rx.text(p["supplier_name"], color=TEXT_SECONDARY, font_size="0.75rem", max_width="10rem", is_truncated=True)),
                                rx.table.cell(
                                    rx.badge(
                                        p["status"],
                                        color_scheme=rx.cond(
                                            p["status"] == "HEALTHY",
                                            "teal",
                                            rx.cond(p["status"] == "LOW", "orange", "red"),
                                        ),
                                        variant="soft",
                                        size="1",
                                    )
                                ),
                                rx.table.cell(
                                    rx.hstack(
                                        rx.button(
                                            rx.icon(tag="pencil", size=13, color=ACCENT_BLUE),
                                            variant="ghost",
                                            size="1",
                                            on_click=lambda: AppState.open_edit_product(p["product_id"]),
                                        ),
                                        rx.button(
                                            rx.icon(tag="trash-2", size=13, color=RED),
                                            variant="ghost",
                                            size="1",
                                            on_click=lambda: AppState.delete_product(p["product_id"]),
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
                empty_state("package", "No matching products", "Adjust your search or category/status filters."),
            ),
            style=CARD_STYLE,
            width="100%",
            overflow_x="auto",
        ),
        spacing="4",
        width="100%",
    )
