"""Clean light-mode design tokens and reusable style definitions for StockCast."""
import reflex as rx

# Utilitarian Palette (Black + Deep Green + Red)
BG_MAIN = "#F4F4F5"        # Clean neutral light gray canvas
BG_SIDEBAR = "#0B0D0E"     # Matte black sidebar
BG_CARD = "#FFFFFF"        # Crisp white card surface
BG_TABLE = "#F4F4F5"       # Neutral gray tint for table headers / nested panels
BG_HOVER = "#FAFAFA"       # Row / button hover background
BORDER = "#D4D4D8"         # Sharp crisp border
BORDER_STRONG = "#A1A1AA"

SIDEBAR_TEXT = "#D4D4D8"
SIDEBAR_MUTED = "#71717A"
SIDEBAR_BORDER = "#27272A"
SIDEBAR_HOVER = "#18181B"
SIDEBAR_ACTIVE_BG = "#064E3B"   # Deep green active item
SIDEBAR_ACTIVE_TEXT = "#FFFFFF"

TEXT_PRIMARY = "#09090B"   # True black
TEXT_SECONDARY = "#27272A"
TEXT_MUTED = "#52525B"

# Semantic & Accent Colors (Red, Deep Green, Black)
ACCENT_BLUE = "#064E3B"    # Deep Green primary accent
ACCENT_BLUE_BG = "#ECFDF5"
ACCENT_PURPLE = "#18181B"  # Matte Black secondary accent
ACCENT_PURPLE_BG = "#F4F4F5"

TEAL = "#065F46"           # Deep Forest Green
TEAL_BG = "#ECFDF5"
GREEN = "#14532D"          # Deep Green
GREEN_BG = "#DCFCE7"
AMBER = "#B91C1C"          # Crimson Red
AMBER_BG = "#FEF2F2"
ORANGE = "#B91C1C"         # Crimson Red
ORANGE_BG = "#FEF2F2"
RED = "#B91C1C"            # Deep Crimson Red
RED_BG = "#FEF2F2"
BLUE = "#064E3B"           # Deep Green

SHADOW_SM = "none"
SHADOW_MD = "0 4px 12px rgba(0, 0, 0, 0.12)"

# Flat Solid Button Styles (no gradients, crisp corners)
BTN_PRIMARY_STYLE = {
    "background_color": "#064E3B",
    "color": "#FFFFFF",
    "font_weight": "600",
    "padding": "0.5rem 1rem",
    "border_radius": "0.375rem",
    "font_size": "0.8125rem",
    "cursor": "pointer",
    "_hover": {"background_color": "#047857"},
}

BTN_WHITE_STYLE = BTN_PRIMARY_STYLE

BTN_PURPLE_STYLE = {
    "background_color": "#18181B",
    "color": "#FFFFFF",
    "font_weight": "600",
    "padding": "0.5rem 1rem",
    "border_radius": "0.375rem",
    "font_size": "0.8125rem",
    "cursor": "pointer",
    "_hover": {"background_color": "#27272A"},
}

BTN_GREEN_STYLE = {
    "background_color": "#065F46",
    "color": "#FFFFFF",
    "font_weight": "600",
    "padding": "0.5rem 1rem",
    "border_radius": "0.375rem",
    "font_size": "0.8125rem",
    "cursor": "pointer",
    "_hover": {"background_color": "#047857"},
}

BTN_RED_STYLE = {
    "background_color": RED,
    "color": "#FFFFFF",
    "font_weight": "600",
    "padding": "0.5rem 1rem",
    "border_radius": "0.375rem",
    "font_size": "0.8125rem",
    "cursor": "pointer",
    "_hover": {"background_color": "#991B1B"},
}

BTN_SECONDARY_STYLE = {
    "background_color": "#FFFFFF",
    "border": f"1px solid {BORDER_STRONG}",
    "color": TEXT_PRIMARY,
    "font_weight": "500",
    "padding": "0.5rem 1rem",
    "border_radius": "0.375rem",
    "font_size": "0.8125rem",
    "cursor": "pointer",
    "_hover": {"background_color": BG_TABLE},
}

CARD_STYLE = {
    "background_color": BG_CARD,
    "border": f"1px solid {BORDER}",
    "border_radius": "0.375rem",
    "padding": "1.25rem",
}

INPUT_STYLE = {
    "background_color": "#FFFFFF",
    "border": f"1px solid {BORDER_STRONG}",
    "color": TEXT_PRIMARY,
    "border_radius": "0.375rem",
    "font_size": "0.8125rem",
    "_focus": {"border_color": "#064E3B", "outline": "none"},
}

MODAL_STYLE = {
    "background_color": "#FFFFFF",
    "border": f"1px solid {BORDER_STRONG}",
    "border_radius": "0.375rem",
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
        border_left=f"4px solid {RED}",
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
