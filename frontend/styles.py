"""Clean light-mode design tokens and reusable style definitions for StockCast."""
import reflex as rx

# Dark Black + Dark Red + Deep Green Palette
BG_MAIN = "#F4F4F5"        # Clean neutral light gray canvas
BG_SIDEBAR = "#050506"     # Deep matte black sidebar
BG_CARD = "#FFFFFF"        # Crisp white card surface
BG_TABLE = "#F4F4F5"       # Neutral gray tint for table headers / nested panels
BG_HOVER = "#FAFAFA"       # Row / button hover background
BORDER = "#D4D4D8"         # Sharp crisp border
BORDER_STRONG = "#A1A1AA"

SIDEBAR_TEXT = "#E4E4E7"
SIDEBAR_MUTED = "#71717A"
SIDEBAR_BORDER = "#1F1F23"
SIDEBAR_HOVER = "#141416"
SIDEBAR_ACTIVE_BG = "#7F1D1D"   # Dark red active item
SIDEBAR_ACTIVE_TEXT = "#FFFFFF"

TEXT_PRIMARY = "#050506"   # Dark black
TEXT_SECONDARY = "#18181B"
TEXT_MUTED = "#52525B"

# Semantic & Accent Colors (Dark Black, Dark Red, Deep Green)
ACCENT_BLUE = "#7F1D1D"    # Dark Red primary accent
ACCENT_BLUE_BG = "#FEF2F2"
ACCENT_PURPLE = "#09090B"  # Dark Black secondary accent
ACCENT_PURPLE_BG = "#F4F4F5"

TEAL = "#064E3B"           # Deep Forest Green
TEAL_BG = "#ECFDF5"
GREEN = "#14532D"          # Deep Green
GREEN_BG = "#DCFCE7"
AMBER = "#991B1B"          # Dark Red
AMBER_BG = "#FEF2F2"
ORANGE = "#991B1B"         # Dark Red
ORANGE_BG = "#FEF2F2"
RED = "#7F1D1D"            # Dark Red
RED_BG = "#FEF2F2"
BLUE = "#7F1D1D"           # Dark Red

SHADOW_SM = "none"
SHADOW_MD = "0 4px 12px rgba(0, 0, 0, 0.16)"

# Flat Solid Button Styles (single-line, never clipped)
BTN_PRIMARY_STYLE = {
    "background_color": "#7F1D1D",
    "color": "#FFFFFF",
    "font_weight": "600",
    "padding": "0.4rem 0.85rem",
    "border_radius": "0.375rem",
    "font_size": "0.8125rem",
    "line_height": "1.2",
    "height": "auto",
    "min_height": "2rem",
    "white_space": "nowrap",
    "flex_shrink": "0",
    "cursor": "pointer",
    "_hover": {"background_color": "#991B1B"},
}

BTN_WHITE_STYLE = BTN_PRIMARY_STYLE

BTN_PURPLE_STYLE = {
    "background_color": "#09090B",
    "color": "#FFFFFF",
    "font_weight": "600",
    "padding": "0.4rem 0.85rem",
    "border_radius": "0.375rem",
    "font_size": "0.8125rem",
    "line_height": "1.2",
    "height": "auto",
    "min_height": "2rem",
    "white_space": "nowrap",
    "flex_shrink": "0",
    "cursor": "pointer",
    "_hover": {"background_color": "#27272A"},
}

BTN_GREEN_STYLE = {
    "background_color": "#064E3B",
    "color": "#FFFFFF",
    "font_weight": "600",
    "padding": "0.4rem 0.85rem",
    "border_radius": "0.375rem",
    "font_size": "0.8125rem",
    "line_height": "1.2",
    "height": "auto",
    "min_height": "2rem",
    "white_space": "nowrap",
    "flex_shrink": "0",
    "cursor": "pointer",
    "_hover": {"background_color": "#065F46"},
}

BTN_RED_STYLE = {
    "background_color": "#991B1B",
    "color": "#FFFFFF",
    "font_weight": "600",
    "padding": "0.4rem 0.85rem",
    "border_radius": "0.375rem",
    "font_size": "0.8125rem",
    "line_height": "1.2",
    "height": "auto",
    "min_height": "2rem",
    "white_space": "nowrap",
    "flex_shrink": "0",
    "cursor": "pointer",
    "_hover": {"background_color": "#7F1D1D"},
}

BTN_SECONDARY_STYLE = {
    "background_color": "#FFFFFF",
    "border": f"1px solid {BORDER_STRONG}",
    "color": TEXT_PRIMARY,
    "font_weight": "500",
    "padding": "0.4rem 0.85rem",
    "border_radius": "0.375rem",
    "font_size": "0.8125rem",
    "line_height": "1.2",
    "height": "auto",
    "min_height": "2rem",
    "white_space": "nowrap",
    "flex_shrink": "0",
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
