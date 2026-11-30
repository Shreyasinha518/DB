"""StockCast - Inventory Forecasting Database.

Full-stack Python implementation built with Reflex, SQLModel, and SQLite.
"""
import reflex as rx

from frontend.layout import header, mobile_drawer, sidebar, toast_alert
from frontend.state import AppState
from frontend.styles import BG_MAIN, TEXT_PRIMARY
from frontend.views import (
    dashboard_view,
    database_explorer_view,
    forecasting_view,
    inventory_view,
    products_view,
    purchase_orders_view,
    reorder_view,
    reports_view,
    sales_view,
    settings_view,
    suppliers_view,
)


def index() -> rx.Component:
    """Main responsive application shell switching views via AppState.current_view."""
    return rx.box(
        rx.hstack(
            sidebar(),
            rx.vstack(
                header(),
                rx.box(
                    rx.cond(
                        AppState.is_loading,
                        rx.center(
                            rx.vstack(
                                rx.spinner(size="3", color="red"),
                                rx.text("Loading inventory data...", font_size="0.8125rem", color="#64748B"),
                                spacing="2",
                                align="center",
                            ),
                            padding="4rem",
                            width="100%",
                        ),
                        rx.match(
                            AppState.current_view,
                            ("dashboard", dashboard_view()),
                            ("products", products_view()),
                            ("inventory", inventory_view()),
                            ("sales", sales_view()),
                            ("forecasting", forecasting_view()),
                            ("reorder", reorder_view()),
                            ("purchase_orders", purchase_orders_view()),
                            ("suppliers", suppliers_view()),
                            ("reports", reports_view()),
                            ("database_explorer", database_explorer_view()),
                            ("settings", settings_view()),
                            dashboard_view(),
                        ),
                    ),
                    flex="1",
                    padding=rx.breakpoints(initial="1rem", md="1.5rem"),
                    overflow_y="auto",
                    width="100%",
                    max_width="1600px",
                    margin_x="auto",
                ),
                spacing="0",
                height="100vh",
                flex="1",
                min_width="0",
                overflow="hidden",
                background_color=BG_MAIN,
            ),
            spacing="0",
            width="100%",
            height="100vh",
            background_color=BG_MAIN,
            color=TEXT_PRIMARY,
        ),
        mobile_drawer(),
        toast_alert(),
        background_color=BG_MAIN,
        min_height="100vh",
        width="100%",
    )


app = rx.App(
    theme=rx.theme(
        appearance="light",
        has_background=True,
        accent_color="red",
        radius="small",
    ),
    style={
        "background_color": BG_MAIN,
        "color": TEXT_PRIMARY,
        "font_family": "Inter, system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
    },
)

app.add_page(
    index,
    route="/",
    title="StockCast - Inventory Forecasting Database",
    on_load=AppState.on_load,
)
