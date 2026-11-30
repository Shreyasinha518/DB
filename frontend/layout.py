"""Clean light-mode sidebar, responsive header, mobile drawer, and toast alerts."""
import reflex as rx

from frontend.state import AppState
from .styles import (
    ACCENT_BLUE,
    ACCENT_BLUE_BG,
    ACCENT_PURPLE,
    ACCENT_PURPLE_BG,
    BG_CARD,
    BG_MAIN,
    BG_SIDEBAR,
    BG_TABLE,
    BORDER,
    BLUE,
    GREEN,
    RED,
    SHADOW_MD,
    SIDEBAR_ACTIVE_BG,
    SIDEBAR_ACTIVE_TEXT,
    SIDEBAR_BORDER,
    SIDEBAR_HOVER,
    SIDEBAR_MUTED,
    SIDEBAR_TEXT,
    TEAL,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)


def sidebar_item(label: str, view_id: str, icon_tag: str, badge: rx.Var = None) -> rx.Component:
    """Render a persistent sidebar navigation link."""
    is_active = AppState.current_view == view_id
    badge_el = (
        rx.cond(
            badge > 0,
            rx.badge(badge, color_scheme="red", variant="solid", size="1", radius="full"),
            rx.fragment(),
        )
        if badge is not None
        else rx.fragment()
    )

    return rx.button(
        rx.hstack(
            rx.hstack(
                rx.icon(
                    tag=icon_tag,
                    size=16,
                    color=rx.cond(is_active, SIDEBAR_ACTIVE_TEXT, SIDEBAR_MUTED),
                ),
                rx.text(
                    label,
                    font_size="0.8125rem",
                    font_weight=rx.cond(is_active, "600", "500"),
                ),
                spacing="3",
                align="center",
            ),
            badge_el,
            justify="between",
            width="100%",
            align="center",
        ),
        width="100%",
        padding="0.55rem 0.75rem",
        border_radius="0.5rem",
        background_color=rx.cond(is_active, SIDEBAR_ACTIVE_BG, "transparent"),
        border_left=rx.cond(is_active, f"3px solid {SIDEBAR_ACTIVE_TEXT}", "3px solid transparent"),
        color=rx.cond(is_active, "#FFFFFF", SIDEBAR_TEXT),
        cursor="pointer",
        _hover={"background_color": SIDEBAR_HOVER, "color": "#FFFFFF"},
        on_click=lambda: AppState.set_view(view_id),
    )


def _nav_links() -> rx.Component:
    return rx.vstack(
        rx.text(
            "CORE SYSTEM",
            font_size="0.65rem",
            font_weight="700",
            color=SIDEBAR_MUTED,
            letter_spacing="0.06em",
            padding_x="0.75rem",
            padding_top="0.35rem",
        ),
        sidebar_item("Dashboard", "dashboard", "layout-dashboard"),
        sidebar_item("Products", "products", "package"),
        sidebar_item("Inventory", "inventory", "boxes"),
        sidebar_item("Sales", "sales", "trending-up"),
        sidebar_item("Forecasting", "forecasting", "line-chart"),
        rx.text(
            "PROCUREMENT & SUPPLY",
            font_size="0.65rem",
            font_weight="700",
            color=SIDEBAR_MUTED,
            letter_spacing="0.06em",
            padding_x="0.75rem",
            padding_top="0.9rem",
        ),
        sidebar_item("Reorder Alerts", "reorder", "refresh-cw", badge=AppState.critical_stock_count),
        sidebar_item("Purchase Orders", "purchase_orders", "shopping-bag", badge=AppState.pending_pos_count),
        sidebar_item("Suppliers", "suppliers", "truck"),
        rx.text(
            "ANALYTICS & ENGINE",
            font_size="0.65rem",
            font_weight="700",
            color=SIDEBAR_MUTED,
            letter_spacing="0.06em",
            padding_x="0.75rem",
            padding_top="0.9rem",
        ),
        sidebar_item("Reports & Analytics", "reports", "file-bar-chart"),
        sidebar_item("Database Explorer", "database_explorer", "database"),
        sidebar_item("Settings & M5 Import", "settings", "settings"),
        spacing="1",
        padding="0.75rem",
        width="100%",
        flex="1",
        overflow_y="auto",
    )


def _brand_header() -> rx.Component:
    return rx.hstack(
        rx.box(
            rx.icon(tag="database", size=19, color="#FFFFFF"),
            background="linear-gradient(135deg, #4F46E5 0%, #0891B2 100%)",
            padding="0.5rem",
            border_radius="0.625rem",
            box_shadow="0 2px 8px rgba(79, 70, 229, 0.35)",
        ),
        rx.vstack(
            rx.hstack(
                rx.text(
                    "StockCast",
                    font_weight="700",
                    font_size="0.95rem",
                    color="#FFFFFF",
                    letter_spacing="-0.01em",
                ),
                rx.badge("DBMS", color_scheme="indigo", variant="solid", size="1"),
                spacing="2",
                align="center",
            ),
            rx.text("Inventory & Forecasting", font_size="0.6875rem", color=SIDEBAR_MUTED),
            spacing="0",
            align="start",
        ),
        padding="1.1rem 1.25rem",
        border_bottom=f"1px solid {SIDEBAR_BORDER}",
        width="100%",
        align="center",
    )


def sidebar() -> rx.Component:
    return rx.box(
        rx.vstack(
            _brand_header(),
            _nav_links(),
            rx.hstack(
                rx.hstack(
                    rx.box(width="8px", height="8px", border_radius="50%", background_color="#10B981"),
                    rx.text("Cloud DB Active", font_size="0.6875rem", color=SIDEBAR_TEXT, font_weight="500"),
                    spacing="2",
                    align="center",
                ),
                rx.text("v2.0", font_size="0.625rem", color=SIDEBAR_MUTED, font_family="monospace"),
                justify="between",
                padding="0.75rem 1rem",
                border_top=f"1px solid {SIDEBAR_BORDER}",
                width="100%",
                align="center",
            ),
            spacing="0",
            height="100%",
        ),
        width="16rem",
        height="100vh",
        background_color=BG_SIDEBAR,
        border_right=f"1px solid {SIDEBAR_BORDER}",
        flex_shrink="0",
        display=rx.breakpoints(initial="none", lg="block"),
    )


def mobile_drawer() -> rx.Component:
    """Responsive navigation drawer for small screens."""
    return rx.drawer.root(
        rx.drawer.overlay(z_index="50"),
        rx.drawer.portal(
            rx.drawer.content(
                rx.vstack(
                    rx.hstack(
                        _brand_header(),
                        rx.button(
                            rx.icon(tag="x", size=16, color=SIDEBAR_TEXT),
                            variant="ghost",
                            on_click=AppState.toggle_mobile_nav,
                            margin_right="0.5rem",
                        ),
                        width="100%",
                        align="center",
                    ),
                    _nav_links(),
                    height="100%",
                    width="100%",
                    spacing="0",
                ),
                top="0",
                left="0",
                height="100%",
                width="16.5rem",
                background_color=BG_SIDEBAR,
                border_right=f"1px solid {SIDEBAR_BORDER}",
                z_index="51",
            )
        ),
        open=AppState.mobile_nav_open,
        on_open_change=lambda _: AppState.toggle_mobile_nav(),
        direction="left",
    )


def header() -> rx.Component:
    return rx.hstack(
        rx.hstack(
            rx.button(
                rx.icon(tag="menu", size=18, color=TEXT_PRIMARY),
                variant="ghost",
                display=rx.breakpoints(initial="flex", lg="none"),
                on_click=AppState.toggle_mobile_nav,
                padding="0.35rem",
            ),
            rx.hstack(
                rx.icon(tag="search", size=15, color=TEXT_MUTED),
                rx.input(
                    placeholder="Search products, suppliers, orders, IDs...",
                    value=AppState.global_search,
                    on_change=AppState.set_global_search,
                    border="none",
                    background="transparent",
                    color=TEXT_PRIMARY,
                    font_size="0.8125rem",
                    width=rx.breakpoints(initial="11rem", sm="16rem", md="20rem"),
                    _focus={"outline": "none"},
                ),
                rx.cond(
                    AppState.global_search != "",
                    rx.button(
                        rx.icon(tag="x", size=12, color=TEXT_MUTED),
                        variant="ghost",
                        size="1",
                        on_click=lambda: AppState.set_global_search(""),
                    ),
                    rx.fragment(),
                ),
                background_color=BG_MAIN,
                border=f"1px solid {BORDER}",
                border_radius="0.5rem",
                padding="0.25rem 0.65rem",
                align="center",
            ),
            spacing="2",
            align="center",
        ),
        rx.hstack(
            rx.hstack(
                rx.icon(tag="calendar", size=13, color=ACCENT_BLUE),
                rx.text(AppState.current_date_display, font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                background_color=BG_MAIN,
                border=f"1px solid {BORDER}",
                border_radius="0.5rem",
                padding="0.35rem 0.7rem",
                align="center",
                display=rx.breakpoints(initial="none", md="flex"),
            ),
            rx.button(
                rx.box(
                    rx.icon(tag="bell", size=16, color=TEXT_SECONDARY),
                    rx.cond(
                        AppState.critical_stock_count > 0,
                        rx.badge(
                            AppState.critical_stock_count,
                            color_scheme="red",
                            size="1",
                            variant="solid",
                            radius="full",
                            position="absolute",
                            top="-6px",
                            right="-6px",
                        ),
                        rx.fragment(),
                    ),
                    position="relative",
                ),
                background_color=BG_CARD,
                border=f"1px solid {BORDER}",
                padding="0.45rem 0.6rem",
                border_radius="0.5rem",
                cursor="pointer",
                _hover={"background_color": BG_TABLE},
                on_click=lambda: AppState.set_view("reorder"),
            ),
            rx.button(
                rx.hstack(
                    rx.avatar(
                        fallback=rx.cond(AppState.is_admin, "SS", "GU"),
                        size="1",
                        color_scheme=rx.cond(AppState.is_admin, "purple", "blue"),
                        variant="soft",
                    ),
                    rx.vstack(
                        rx.text(AppState.current_user_name, font_size="0.75rem", font_weight="600", color=TEXT_PRIMARY),
                        rx.hstack(
                            rx.icon(
                                tag=rx.cond(AppState.is_admin, "shield-check", "user"),
                                size=11,
                                color=rx.cond(AppState.is_admin, TEAL, ACCENT_BLUE),
                            ),
                            rx.text(
                                AppState.current_user_role,
                                font_size="0.5625rem",
                                font_weight="700",
                                color=TEXT_MUTED,
                            ),
                            spacing="1",
                            align="center",
                        ),
                        spacing="0",
                        align="start",
                    ),
                    spacing="2",
                    align="center",
                ),
                variant="ghost",
                padding="0.25rem 0.5rem",
                border_radius="0.5rem",
                border_left=f"1px solid {BORDER}",
                on_click=AppState.toggle_role,
                title="Click to toggle between Administrator and General User roles",
                display=rx.breakpoints(initial="none", sm="flex"),
            ),
            spacing="3",
            align="center",
        ),
        justify="between",
        padding="0.75rem 1.5rem",
        background_color=BG_CARD,
        border_bottom=f"1px solid {BORDER}",
        width="100%",
        align="center",
    )


def toast_alert() -> rx.Component:
    return rx.cond(
        AppState.toast_open,
        rx.box(
            rx.hstack(
                rx.icon(
                    tag=rx.cond(
                        AppState.toast_type == "success",
                        "circle-check",
                        rx.cond(
                            AppState.toast_type == "error",
                            "octagon-alert",
                            rx.cond(AppState.toast_type == "warning", "triangle_alert", "info"),
                        ),
                    ),
                    size=18,
                    color=rx.cond(
                        AppState.toast_type == "success",
                        GREEN,
                        rx.cond(
                            AppState.toast_type == "error",
                            RED,
                            rx.cond(AppState.toast_type == "warning", "#D97706", BLUE),
                        ),
                    ),
                ),
                rx.vstack(
                    rx.text(AppState.toast_title, font_weight="600", font_size="0.8125rem", color=TEXT_PRIMARY),
                    rx.text(AppState.toast_message, font_size="0.75rem", color=TEXT_MUTED),
                    spacing="0",
                    align="start",
                ),
                rx.spacer(),
                rx.button(
                    rx.icon(tag="x", size=13, color=TEXT_MUTED),
                    variant="ghost",
                    size="1",
                    on_click=AppState.close_toast,
                ),
                spacing="3",
                align="center",
                width="100%",
            ),
            position="fixed",
            bottom="1.5rem",
            right="1.5rem",
            background_color=BG_CARD,
            border=f"1px solid {BORDER}",
            border_radius="0.75rem",
            padding="0.85rem 1.1rem",
            box_shadow=SHADOW_MD,
            max_width="24rem",
            z_index="9999",
        ),
        rx.fragment(),
    )
