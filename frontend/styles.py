"""Clean light-mode design tokens and reusable style definitions for StockCast."""
import reflex as rx

# Light Palette (White / Off-white + Light Blue & Soft Purple Accents)
BG_MAIN = "#F8FAFC"        # Soft off-white canvas
BG_SIDEBAR = "#FFFFFF"     # Crisp white sidebar & header
BG_CARD = "#FFFFFF"        # Card surface
BG_TABLE = "#F1F5F9"       # Subtle slate tint for table headers / nested panels
BG_HOVER = "#F8FAFC"       # Row / button hover background
BORDER = "#E2E8F0"         # Clean subtle border
BORDER_STRONG = "#CBD5E1"

TEXT_PRIMARY = "#0F172A"   # Deep slate (readable, not pure black)
TEXT_SECONDARY = "#334155"
TEXT_MUTED = "#64748B"

# Semantic & Accent Colors
ACCENT_BLUE = "#3B82F6"
ACCENT_BLUE_BG = "#EFF6FF"
ACCENT_PURPLE = "#7C3AED"
ACCENT_PURPLE_BG = "#F5F3FF"

TEAL = "#0D9488"
TEAL_BG = "#F0FDFA"
GREEN = "#16A34A"
GREEN_BG = "#ECFDF5"
AMBER = "#D97706"
AMBER_BG = "#FFFBEB"
ORANGE = "#EA580C"
ORANGE_BG = "#FFF7ED"
RED = "#DC2626"
RED_BG = "#FEF2F2"
BLUE = "#2563EB"

SHADOW_SM = "0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04)"
SHADOW_MD = "0 4px 12px rgba(15, 23, 42, 0.08), 0 2px 4px rgba(15, 23, 42, 0.04)"

# Button Styles
BTN_PRIMARY_STYLE = {
    "background_color": BLUE,
    "color": "#FFFFFF",
    "font_weight": "600",
    "padding": "0.5rem 1rem",
    "border_radius": "0.5rem",
    "font_size": "0.8125rem",
    "cursor": "pointer",
    "box_shadow": "0 1px 2px rgba(37, 99, 235, 0.18)",
    "_hover": {"background_color": "#1D4ED8"},
}

BTN_WHITE_STYLE = BTN_PRIMARY_STYLE

BTN_PURPLE_STYLE = {
    "background_color": ACCENT_PURPLE,
    "color": "#FFFFFF",
    "font_weight": "600",
    "padding": "0.5rem 1rem",
    "border_radius": "0.5rem",
    "font_size": "0.8125rem",
    "cursor": "pointer",
    "_hover": {"background_color": "#6D28D9"},
}

BTN_GREEN_STYLE = {
    "background_color": TEAL,
    "color": "#FFFFFF",
    "font_weight": "600",
    "padding": "0.5rem 1rem",
    "border_radius": "0.5rem",
    "font_size": "0.8125rem",
    "cursor": "pointer",
    "_hover": {"background_color": "#0F766E"},
}

BTN_RED_STYLE = {
    "background_color": RED,
    "color": "#FFFFFF",
    "font_weight": "600",
    "padding": "0.5rem 1rem",
    "border_radius": "0.5rem",
    "font_size": "0.8125rem",
    "cursor": "pointer",
    "_hover": {"background_color": "#B91C1C"},
}

BTN_SECONDARY_STYLE = {
    "background_color": "#FFFFFF",
    "border": f"1px solid {BORDER_STRONG}",
    "color": TEXT_SECONDARY,
    "font_weight": "500",
    "padding": "0.5rem 1rem",
    "border_radius": "0.5rem",
    "font_size": "0.8125rem",
    "cursor": "pointer",
    "_hover": {"background_color": BG_TABLE, "color": TEXT_PRIMARY},
}

CARD_STYLE = {
    "background_color": BG_CARD,
    "border": f"1px solid {BORDER}",
    "border_radius": "0.75rem",
    "padding": "1.25rem",
    "box_shadow": SHADOW_SM,
}

INPUT_STYLE = {
    "background_color": "#FFFFFF",
    "border": f"1px solid {BORDER_STRONG}",
    "color": TEXT_PRIMARY,
    "border_radius": "0.5rem",
    "font_size": "0.8125rem",
    "_focus": {"border_color": ACCENT_BLUE, "outline": "none"},
}

MODAL_STYLE = {
    "background_color": "#FFFFFF",
    "border": f"1px solid {BORDER}",
    "border_radius": "0.875rem",
    "padding": "1.5rem",
    "box_shadow": SHADOW_MD,
}


def page_banner(title: str, subtitle: str, action: rx.Component = None) -> rx.Component:
    """Standard top page header card with optional right-aligned action control."""
    children = [
        rx.vstack(
            rx.text(title, font_size="1.25rem", font_weight="700", color=TEXT_PRIMARY, letter_spacing="-0.01em"),
            rx.text(subtitle, font_size="0.8125rem", color=TEXT_MUTED),
            spacing="1",
            align="start",
        ),
    ]
    if action is not None:
        children.extend([rx.spacer(), action])

    return rx.flex(
        *children,
        direction=rx.breakpoints(initial="column", md="row"),
        align=rx.breakpoints(initial="start", md="center"),
        gap="3",
        style=CARD_STYLE,
        width="100%",
    )


def empty_state(icon_tag: str, title: str, message: str) -> rx.Component:
    """Clean empty state placeholder for tables and charts."""
    return rx.center(
        rx.vstack(
            rx.box(
                rx.icon(tag=icon_tag, size=24, color=ACCENT_BLUE),
                background_color=ACCENT_BLUE_BG,
                padding="0.75rem",
                border_radius="9999px",
            ),
            rx.text(title, font_size="0.875rem", font_weight="600", color=TEXT_PRIMARY),
            rx.text(message, font_size="0.75rem", color=TEXT_MUTED, text_align="center", max_width="24rem"),
            spacing="2",
            align="center",
        ),
        padding="2.5rem 1rem",
        width="100%",
    )
