"""Demand forecasting view with model selection, chronological validation metrics, and comparison charts."""
import reflex as rx

from frontend.state import AppState
from frontend.styles import (
    ACCENT_BLUE,
    ACCENT_BLUE_BG,
    ACCENT_PURPLE,
    ACCENT_PURPLE_BG,
    BG_MAIN,
    BORDER,
    BTN_PRIMARY_STYLE,
    CARD_STYLE,
    INPUT_STYLE,
    TEAL,
    TEAL_BG,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    empty_state,
    page_banner,
)


def _metric_pill(label: str, value: rx.Var, bg: str, color: str) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.text(label, font_size="0.6875rem", color=TEXT_MUTED, font_weight="500"),
            rx.text(value, font_size="1.05rem", font_weight="700", color=color, font_family="monospace"),
            spacing="1",
            align="start",
        ),
        background_color=bg,
        border=f"1px solid {BORDER}",
        border_radius="0.625rem",
        padding="0.75rem 1rem",
    )


def forecasting_view() -> rx.Component:
    return rx.vstack(
        page_banner(
            "Demand Forecasting & Validation Analytics",
            "Time-series forecasting anchored to latest historical sales with chronological train-validation MAE, RMSE, and 95% prediction intervals.",
        ),
        # Controls & Generator Form
        rx.box(
            rx.vstack(
                rx.text("Forecast Model Parameters", font_size="0.9375rem", font_weight="700", color=TEXT_PRIMARY),
                rx.grid(
                    rx.vstack(
                        rx.text("Target Product SKU", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.select(
                            AppState.product_id_options,
                            value=AppState.fc_product_id,
                            on_change=AppState.set_fc_product_id,
                            style=INPUT_STYLE,
                            width="100%",
                        ),
                        rx.text(AppState.selected_fc_product_info, font_size="0.6875rem", color=ACCENT_BLUE),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Model Method", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.select(
                            ["MOVING_AVERAGE", "EXP_SMOOTHING"],
                            value=AppState.fc_method,
                            on_change=AppState.set_fc_method,
                            style=INPUT_STYLE,
                            width="100%",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Forecast Horizon", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.select(
                            ["7_DAYS", "30_DAYS", "90_DAYS", "6_MONTHS"],
                            value=AppState.fc_period,
                            on_change=AppState.set_fc_period,
                            style=INPUT_STYLE,
                            width="100%",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Lookback Window (Days)", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.select(
                            ["14", "30", "60", "90", "180"],
                            value=AppState.fc_lookback.to_string(),
                            on_change=AppState.set_fc_lookback,
                            style=INPUT_STYLE,
                            width="100%",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.vstack(
                        rx.text("Run Prediction", font_size="0.75rem", color=TEXT_SECONDARY, font_weight="500"),
                        rx.button(
                            rx.hstack(rx.icon(tag="play", size=14), rx.text("Generate Forecast"), spacing="2", align="center"),
                            style=BTN_PRIMARY_STYLE,
                            width="100%",
                            on_click=AppState.run_forecast,
                        ),
                        spacing="1",
                        align="start",
                    ),
                    columns=rx.breakpoints(initial="1", sm="2", lg="5"),
                    spacing="3",
                    width="100%",
                ),
                rx.cond(
                    AppState.fc_error != "",
                    rx.callout(AppState.fc_error, icon="triangle_alert", color_scheme="red", size="1", width="100%"),
                    rx.fragment(),
                ),
                spacing="3",
                width="100%",
            ),
            style=CARD_STYLE,
            width="100%",
        ),
        # Latest Forecast Evaluation Summary (when generated)
        rx.cond(
            AppState.has_fc_result,
            rx.box(
                rx.vstack(
                    rx.flex(
                        rx.vstack(
                            rx.text("Latest Evaluation: ", AppState.fc_last_result["product_name"], font_size="0.9375rem", font_weight="700", color=TEXT_PRIMARY),
                            rx.text(
                                "Model: ",
                                AppState.fc_last_result["model_name"],
                                " | Train/Val Split: ",
                                AppState.fc_last_result["train_days"],
                                "d / ",
                                AppState.fc_last_result["validation_days"],
                                "d | Latest Sale Anchor: ",
                                AppState.fc_last_result["anchor_date"],
                                font_size="0.75rem",
                                color=TEXT_MUTED,
                            ),
                            spacing="0",
                            align="start",
                        ),
                        rx.spacer(),
                        rx.badge(AppState.fc_last_result["forecast_id"], color_scheme="purple", variant="soft"),
                        direction=rx.breakpoints(initial="column", md="row"),
                        align=rx.breakpoints(initial="start", md="center"),
                        width="100%",
                        gap="2",
                    ),
                    rx.grid(
                        _metric_pill("Predicted Demand", AppState.fc_last_result["predicted_demand"], ACCENT_PURPLE_BG, ACCENT_PURPLE),
                        _metric_pill("Daily Rate", AppState.fc_last_result["daily_average"], ACCENT_BLUE_BG, ACCENT_BLUE),
                        _metric_pill("Validation Accuracy (%)", AppState.fc_last_result["confidence_score"], TEAL_BG, TEAL),
                        _metric_pill("MAE (units/day)", AppState.fc_last_result["mae"], BG_MAIN, TEXT_PRIMARY),
                        _metric_pill("RMSE (units/day)", AppState.fc_last_result["rmse"], BG_MAIN, TEXT_PRIMARY),
                        columns=rx.breakpoints(initial="2", sm="3", lg="5"),
                        spacing="3",
                        width="100%",
                    ),
                    rx.text(
                        "95% Prediction Interval: [",
                        AppState.fc_last_result["ci_lower"],
                        ", ",
                        AppState.fc_last_result["ci_upper"],
                        "] units  |  Projected Stock Shortage: ",
                        AppState.fc_last_result["stock_shortage"],
                        " units",
                        font_size="0.75rem",
                        color=TEXT_SECONDARY,
                    ),
                    spacing="3",
                    width="100%",
                ),
                style=CARD_STYLE,
                width="100%",
            ),
            rx.fragment(),
        ),
        # Charts Row: Daily Actual vs Predicted Line Chart + Stored Forecasts Bar Comparison
        rx.grid(
            rx.box(
                rx.vstack(
                    rx.text("Actual vs. Predicted Daily Demand Trajectory", font_size="0.9375rem", font_weight="700", color=TEXT_PRIMARY),
                    rx.cond(
                        AppState.fc_detail_chart_data.length() > 0,
                        rx.recharts.line_chart(
                            rx.recharts.cartesian_grid(stroke_dasharray="3 3", stroke=BORDER),
                            rx.recharts.x_axis(data_key="date", stroke=TEXT_MUTED, font_size=10),
                            rx.recharts.y_axis(stroke=TEXT_MUTED, font_size=11),
                            rx.recharts.tooltip(),
                            rx.recharts.legend(),
                            rx.recharts.line(type_="monotone", data_key="Actual", stroke=ACCENT_BLUE, stroke_width=2, dot=False),
                            rx.recharts.line(type_="monotone", data_key="Predicted", stroke=TEAL, stroke_width=2, dot=False),
                            rx.recharts.line(type_="monotone", data_key="Forecast", stroke=ACCENT_PURPLE, stroke_width=2, stroke_dasharray="5 5", dot=False),
                            data=AppState.fc_detail_chart_data,
                            width="100%",
                            height=260,
                        ),
                        empty_state("line-chart", "Run a forecast above", "Select a SKU and click Generate Forecast to inspect daily actual vs predicted trajectories."),
                    ),
                    spacing="3",
                    width="100%",
                ),
                style=CARD_STYLE,
            ),
            rx.box(
                rx.vstack(
                    rx.text("Historical Window Totals vs. Forecast Horizon", font_size="0.9375rem", font_weight="700", color=TEXT_PRIMARY),
                    rx.cond(
                        AppState.forecast_chart_data.length() > 0,
                        rx.recharts.bar_chart(
                            rx.recharts.cartesian_grid(stroke_dasharray="3 3", stroke=BORDER),
                            rx.recharts.x_axis(data_key="name", stroke=TEXT_MUTED, font_size=10),
                            rx.recharts.y_axis(stroke=TEXT_MUTED, font_size=11),
                            rx.recharts.tooltip(),
                            rx.recharts.legend(),
                            rx.recharts.bar(data_key="Historical Sales", fill=ACCENT_BLUE, radius=[4, 4, 0, 0]),
                            rx.recharts.bar(data_key="Predicted Demand", fill=ACCENT_PURPLE, radius=[4, 4, 0, 0]),
                            data=AppState.forecast_chart_data,
                            width="100%",
                            height=260,
                        ),
                        empty_state("line-chart", "No saved forecasts", "Generated forecasts will be compared here."),
                    ),
                    spacing="3",
                    width="100%",
                ),
                style=CARD_STYLE,
            ),
            columns=rx.breakpoints(initial="1", lg="2"),
            spacing="4",
            width="100%",
        ),
        # Forecast History Table
        rx.box(
            rx.vstack(
                rx.text("Saved Forecast Projections Log", font_size="0.9375rem", font_weight="700", color=TEXT_PRIMARY),
                rx.cond(
                    AppState.forecasts.length() > 0,
                    rx.table.root(
                        rx.table.header(
                            rx.table.row(
                                rx.table.column_header_cell("Forecast ID"),
                                rx.table.column_header_cell("Product"),
                                rx.table.column_header_cell("Model"),
                                rx.table.column_header_cell("Horizon"),
                                rx.table.column_header_cell("Predicted", justify="end"),
                                rx.table.column_header_cell("95% Interval", justify="end"),
                                rx.table.column_header_cell("MAE / RMSE", justify="end"),
                                rx.table.column_header_cell("Val Accuracy", justify="end"),
                                rx.table.column_header_cell("Generated"),
                            )
                        ),
                        rx.table.body(
                            rx.foreach(
                                AppState.forecasts,
                                lambda f: rx.table.row(
                                    rx.table.cell(rx.text(f["forecast_id"], font_family="monospace", font_weight="600", color=TEXT_PRIMARY, font_size="0.75rem")),
                                    rx.table.cell(rx.text(f["product_name"], font_weight="500", color=TEXT_PRIMARY, font_size="0.8125rem", max_width="14rem", is_truncated=True)),
                                    rx.table.cell(rx.badge(f["model_name"], color_scheme="blue", variant="soft", size="1")),
                                    rx.table.cell(rx.badge(f["forecast_period"], variant="outline", size="1")),
                                    rx.table.cell(rx.text(f["predicted_demand"], " u", font_family="monospace", font_weight="700", color=ACCENT_PURPLE, font_size="0.8125rem"), justify="end"),
                                    rx.table.cell(rx.text(f["interval"], font_family="monospace", color=TEXT_SECONDARY, font_size="0.75rem"), justify="end"),
                                    rx.table.cell(rx.text(f["mae"], " / ", f["rmse"], font_family="monospace", color=TEXT_MUTED, font_size="0.75rem"), justify="end"),
                                    rx.table.cell(rx.text(f["confidence_score"], "%", font_family="monospace", font_weight="700", color=TEAL, font_size="0.75rem"), justify="end"),
                                    rx.table.cell(rx.text(f["generated_at"], color=TEXT_MUTED, font_size="0.75rem")),
                                ),
                            )
                        ),
                        width="100%",
                        size="2",
                    ),
                    empty_state("line-chart", "No forecast history", "Run a forecast to persist projections and error metrics."),
                ),
                spacing="3",
                width="100%",
            ),
            style=CARD_STYLE,
            width="100%",
            overflow_x="auto",
        ),
        spacing="4",
        width="100%",
    )
