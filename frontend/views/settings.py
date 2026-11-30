"""Settings, M5 Real Dataset Import, SQLite Backups, and Database Reset view."""
import reflex as rx

from frontend.state import AppState
from frontend.styles import (
    ACCENT_BLUE,
    ACCENT_BLUE_BG,
    ACCENT_PURPLE_BG,
    BG_MAIN,
    BORDER,
    BTN_GREEN_STYLE,
    BTN_PRIMARY_STYLE,
    BTN_PURPLE_STYLE,
    BTN_RED_STYLE,
    BTN_SECONDARY_STYLE,
    CARD_STYLE,
    INPUT_STYLE,
    MODAL_STYLE,
    TEAL,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    page_banner,
)


def reset_confirm_modal() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.trigger(
            rx.button(
                rx.hstack(rx.icon(tag="rotate-ccw", size=14), rx.text("Reset Database to Seed Data"), spacing="2", align="center"),
                style=BTN_RED_STYLE,
            )
        ),
        rx.dialog.content(
            rx.vstack(
                rx.dialog.title("Confirm Database Reset", color=TEXT_PRIMARY),
                rx.dialog.description(
                    "This will back up inventory.db into backups/, then drop all tables and restore the baseline sample dataset (22 products, 8 suppliers, 40 sales).",
                    color=TEXT_SECONDARY,
                    font_size="0.8125rem",
                ),
                rx.hstack(
                    rx.dialog.close(rx.button("Cancel", style=BTN_SECONDARY_STYLE)),
                    rx.button("Confirm Reset", style=BTN_RED_STYLE, on_click=AppState.reset_to_seed),
                    justify="end",
                    width="100%",
                    spacing="2",
                ),
                spacing="4",
            ),
            style=MODAL_STYLE,
            max_width="28rem",
        ),
        open=AppState.is_reset_confirm_open,
        on_open_change=AppState.set_is_reset_confirm_open,
    )


def settings_view() -> rx.Component:
    return rx.vstack(
        page_banner(
            "Settings, M5 Dataset Integration & Backups",
            "Import Kaggle M5 CSVs with automatic SQLite backup, inspect schema readiness, or reset sample seed data.",
        ),
        # M5 Dataset Integration Card
        rx.box(
            rx.vstack(
                rx.flex(
                    rx.vstack(
                        rx.text("M5 Forecasting Dataset Integration (Real Sales CSVs)", font_size="1rem", font_weight="700", color=TEXT_PRIMARY),
                        rx.text(
                            "Place sales_train_validation.csv, calendar.csv, and optional sell_prices.csv in data/m5/ (or upload below). "
                            "A SQLite backup is created automatically before importing.",
                            font_size="0.75rem",
                            color=TEXT_MUTED,
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.spacer(),
                    rx.badge(
                        rx.cond(AppState.m5_ready, "CSVs Ready", "Waiting for CSVs"),
                        color_scheme=rx.cond(AppState.m5_ready, "teal", "orange"),
                        variant="soft",
                    ),
                    direction=rx.breakpoints(initial="column", md="row"),
                    align=rx.breakpoints(initial="start", md="center"),
                    gap="2",
                    width="100%",
                ),
                # Path + Upload controls
                rx.grid(
                    rx.vstack(
                        rx.text("M5 CSV Folder Path", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.hstack(
                            rx.input(
                                value=AppState.m5_data_dir,
                                on_change=AppState.set_m5_data_dir,
                                style=INPUT_STYLE,
                                width="100%",
                            ),
                            rx.button("Inspect Folder", style=BTN_SECONDARY_STYLE, on_click=AppState.inspect_m5_folder),
                            spacing="2",
                            width="100%",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Or Upload M5 CSV Files (.csv)", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.upload(
                            rx.hstack(
                                rx.icon(tag="upload", size=14, color=ACCENT_BLUE),
                                rx.text("Drop or select M5 CSV files", font_size="0.75rem", color=TEXT_SECONDARY),
                                spacing="2",
                                align="center",
                            ),
                            id="m5_csv_upload",
                            multiple=True,
                            accept={"text/csv": [".csv"]},
                            border=f"1px dashed {ACCENT_BLUE}",
                            border_radius="0.5rem",
                            padding="0.55rem 0.9rem",
                            background_color=ACCENT_BLUE_BG,
                            width="100%",
                            on_drop=AppState.handle_m5_upload(rx.upload_files(upload_id="m5_csv_upload")),
                        ),
                        spacing="1",
                        align="start",
                    ),
                    columns=rx.breakpoints(initial="1", md="2"),
                    spacing="3",
                    width="100%",
                ),
                # Inspection status panel
                rx.box(
                    rx.grid(
                        rx.hstack(
                            rx.text("sales_train_validation.csv:", font_size="0.75rem", color=TEXT_MUTED),
                            rx.badge(
                                rx.cond(AppState.m5_has_sales, "Found", "Missing"),
                                color_scheme=rx.cond(AppState.m5_has_sales, "teal", "red"),
                                variant="soft",
                                size="1",
                            ),
                            spacing="2",
                        ),
                        rx.hstack(
                            rx.text("calendar.csv:", font_size="0.75rem", color=TEXT_MUTED),
                            rx.badge(
                                rx.cond(AppState.m5_has_calendar, "Found", "Missing"),
                                color_scheme=rx.cond(AppState.m5_has_calendar, "teal", "red"),
                                variant="soft",
                                size="1",
                            ),
                            spacing="2",
                        ),
                        rx.hstack(
                            rx.text("sell_prices.csv (optional):", font_size="0.75rem", color=TEXT_MUTED),
                            rx.badge(
                                rx.cond(AppState.m5_has_prices, "Found", "Optional / Absent"),
                                color_scheme=rx.cond(AppState.m5_has_prices, "teal", "gray"),
                                variant="soft",
                                size="1",
                            ),
                            spacing="2",
                        ),
                        columns=rx.breakpoints(initial="1", sm="3"),
                        spacing="2",
                        width="100%",
                    ),
                    background_color=BG_MAIN,
                    border=f"1px solid {BORDER}",
                    border_radius="0.5rem",
                    padding="0.75rem 1rem",
                    width="100%",
                ),
                # Subset parameters + Import button
                rx.grid(
                    rx.vstack(
                        rx.text("Store ID", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.select(
                            AppState.m5_stores_options,
                            value=AppState.m5_store_id,
                            on_change=AppState.set_m5_store_id,
                            style=INPUT_STYLE,
                            width="100%",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Products Subset (5–100)", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(
                            type="number",
                            value=AppState.m5_num_products,
                            on_change=AppState.set_m5_num_products,
                            style=INPUT_STYLE,
                            width="100%",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("History Window Days (30–1095)", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.input(
                            type="number",
                            value=AppState.m5_history_days,
                            on_change=AppState.set_m5_history_days,
                            style=INPUT_STYLE,
                            width="100%",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Execute Batch Import", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.button(
                            rx.hstack(rx.icon(tag="database", size=14), rx.text("Import M5 Subset"), spacing="2", align="center"),
                            style=BTN_PURPLE_STYLE,
                            width="100%",
                            on_click=AppState.run_m5_import,
                            loading=AppState.is_importing_m5,
                        ),
                        spacing="1",
                        align="start",
                    ),
                    columns=rx.breakpoints(initial="1", sm="2", lg="4"),
                    spacing="3",
                    width="100%",
                ),
                # Import summary callout
                rx.cond(
                    AppState.has_m5_summary,
                    rx.box(
                        rx.vstack(
                            rx.text("Last M5 Import Summary", font_size="0.8125rem", font_weight="700", color=TEAL),
                            rx.text(
                                "Store: ",
                                AppState.m5_import_summary["store_id"],
                                " | Products Imported: ",
                                AppState.m5_import_summary["products_inserted"],
                                " | Sales Imported: ",
                                AppState.m5_import_summary["sales_inserted"],
                                " | Date Range: ",
                                AppState.m5_import_summary["date_range"],
                                font_size="0.75rem",
                                color=TEXT_PRIMARY,
                            ),
                            rx.text(
                                "Backup saved at: ",
                                AppState.m5_import_summary["backup_path"],
                                font_size="0.6875rem",
                                color=TEXT_MUTED,
                                font_family="monospace",
                            ),
                            spacing="1",
                            align="start",
                        ),
                        background_color=ACCENT_PURPLE_BG,
                        border=f"1px solid {BORDER}",
                        border_radius="0.5rem",
                        padding="0.75rem 1rem",
                        width="100%",
                    ),
                    rx.fragment(),
                ),
                spacing="3",
                width="100%",
            ),
            style=CARD_STYLE,
            width="100%",
        ),
        # Backup & Reset Card
        rx.box(
            rx.vstack(
                rx.text("Database Backups & Maintenance", font_size="1rem", font_weight="700", color=TEXT_PRIMARY),
                rx.text(
                    "Create an on-demand SQLite backup in backups/ or restore the sample demonstration dataset (with automatic pre-reset backup).",
                    font_size="0.75rem",
                    color=TEXT_MUTED,
                ),
                rx.hstack(
                    rx.button(
                        rx.hstack(rx.icon(tag="hard-drive", size=14), rx.text("Create SQLite Backup Now"), spacing="2", align="center"),
                        style=BTN_GREEN_STYLE,
                        on_click=AppState.create_backup_now,
                    ),
                    reset_confirm_modal(),
                    spacing="3",
                    flex_wrap="wrap",
                ),
                rx.cond(
                    AppState.last_backup_path != "",
                    rx.text("Latest backup: ", AppState.last_backup_path, font_size="0.75rem", color=TEXT_SECONDARY, font_family="monospace"),
                    rx.fragment(),
                ),
                spacing="3",
                align="start",
                width="100%",
            ),
            style=CARD_STYLE,
            width="100%",
        ),
        spacing="4",
        width="100%",
    )
