"""Clean light-mode design tokens and reusable style definitions for StockCast."""
import reflex as rx

# Executive Palette (Cool Ice-Slate Canvas + Midnight Navy Sidebar + Indigo/Emerald Accents)
BG_MAIN = "#F4F7FB"        # Crisp cool ice-slate canvas
BG_SIDEBAR = "#0F172A"     # Deep midnight slate sidebar
BG_CARD = "#FFFFFF"        # Crisp white card surface
BG_TABLE = "#F1F5F9"       # Subtle slate tint for table headers / nested panels
BG_HOVER = "#F8FAFC"       # Row / button hover background
BORDER = "#E2E8F0"         # Clean subtle border
BORDER_STRONG = "#CBD5E1"

SIDEBAR_TEXT = "#CBD5E1"
SIDEBAR_MUTED = "#64748B"
SIDEBAR_BORDER = "#1E293B"
SIDEBAR_HOVER = "#1E293B"
SIDEBAR_ACTIVE_BG = "rgba(99, 102, 241, 0.16)"
SIDEBAR_ACTIVE_TEXT = "#818CF8"

TEXT_PRIMARY = "#0F172A"   # Deep slate (readable, not pure black)
TEXT_SECONDARY = "#334155"
TEXT_MUTED = "#64748B"

# Semantic & Accent Colors
ACCENT_BLUE = "#4F46E5"    # Vibrant Indigo primary brand
ACCENT_BLUE_BG = "#EEF2FF"
ACCENT_PURPLE = "#7C3AED"  # Royal Violet for AI/Forecasting
ACCENT_PURPLE_BG = "#F5F3FF"

TEAL = "#0891B2"           # Crisp Cyan-Teal for Stock Ops
TEAL_BG = "#ECFEFF"
GREEN = "#059669"          # Emerald for Revenue & Healthy Status
GREEN_BG = "#ECFDF5"
AMBER = "#D97706"
AMBER_BG = "#FFFBEB"
ORANGE = "#EA580C"
ORANGE_BG = "#FFF7ED"
RED = "#E11D48"            # Vivid Rose-Red for Critical Alerts
RED_BG = "#FFF1F2"
BLUE = "#4F46E5"

SHADOW_SM = "0 1px 3px rgba(15, 23, 42, 0.05), 0 1px 2px rgba(15, 23, 42, 0.03)"
SHADOW_MD = "0 6px 18px rgba(15, 23, 42, 0.08), 0 2px 6px rgba(15, 23, 42, 0.04)"

# Button Styles
BTN_PRIMARY_STYLE = {
    "background": "linear-gradient(135deg, #4F46E5 0%, #6366F1 100%)",
    "color": "#FFFFFF",
    "font_weight": "600",
    "padding": "0.5rem 1rem",
    "border_radius": "0.5rem",
    "font_size": "0.8125rem",
    "cursor": "pointer",
    "box_shadow": "0 2px 6px rgba(79, 70, 229, 0.28)",
    "transition": "all 0.15s ease",
    "_hover": {"background": "linear-gradient(135deg, #4338CA 0%, #4F46E5 100%)", "transform": "translateY(-1px)"},
}

BTN_WHITE_STYLE = BTN_PRIMARY_STYLE

BTN_PURPLE_STYLE = {
    "background": "linear-gradient(135deg, #7C3AED 0%, #8B5CF6 100%)",
    "color": "#FFFFFF",
    "font_weight": "600",
    "padding": "0.5rem 1rem",
    "border_radius": "0.5rem",
    "font_size": "0.8125rem",
    "cursor": "pointer",
    "box_shadow": "0 2px 6px rgba(124, 58, 237, 0.25)",
    "_hover": {"background": "linear-gradient(135deg, #6D28D9 0%, #7C3AED 100%)"},
}

BTN_GREEN_STYLE = {
    "background": "linear-gradient(135deg, #0891B2 0%, #0D9488 100%)",
    "color": "#FFFFFF",
    "font_weight": "600",
    "padding": "0.5rem 1rem",
    "border_radius": "0.5rem",
    "font_size": "0.8125rem",
    "cursor": "pointer",
    "box_shadow": "0 2px 6px rgba(8, 145, 178, 0.25)",
    "_hover": {"background": "linear-gradient(135deg, #0E7490 0%, #0F766E 100%)"},
}

BTN_RED_STYLE = {
    "background_color": RED,
    "color": "#FFFFFF",
    "font_weight": "600",
    "padding": "0.5rem 1rem",
    "border_radius": "0.5rem",
    "font_size": "0.8125rem",
    "cursor": "pointer",
    "_hover": {"background_color": "#BE123C"},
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
        border_left=f"4px solid {ACCENT_BLUE}",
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
