"""Demand forecasting engine powered by Pandas and NumPy.

Supports Moving Average and Simple Exponential Smoothing over a configurable
lookback window anchored to the product's latest available historical sale date,
with chronological train-validation split evaluation (MAE, RMSE, empirical
accuracy, and 95% prediction interval).
"""
from __future__ import annotations

import math
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from sqlmodel import Session, select

from .database import engine
from .models import Forecast, Inventory, Product, Sale

HORIZON_MAP: Dict[str, int] = {
    "7_DAYS": 7,
    "30_DAYS": 30,
    "90_DAYS": 90,
    "6_MONTHS": 180,
}


def _rolling_ma_predict(series: np.ndarray, idx: int, window: int) -> float:
    start = max(0, idx - window)
    return float(np.mean(series[start:idx]))


def _ses_predict_series(series: np.ndarray, alpha: float = 0.3) -> np.ndarray:
    preds = np.zeros(len(series), dtype=float)
    level = float(series[0])
    preds[0] = level
    for i in range(1, len(series)):
        preds[i] = level
        level = alpha * float(series[i]) + (1.0 - alpha) * level
    return preds


def compute_forecast(
    product_id: str,
    period: str = "30_DAYS",
    lookback_days: int = 30,
    forecast_period: Optional[str] = None,
    method: str = "MOVING_AVERAGE",
) -> Dict[str, Any]:
    """Generate a validated demand forecast from historical SQLite sales."""
    if forecast_period is not None:
        period = forecast_period
    horizon_days = HORIZON_MAP.get(period, 30)
    lookback_days = max(7, int(lookback_days))
    method_key = (method or "MOVING_AVERAGE").upper()
    model_label = (
        "Exponential Smoothing" if method_key == "EXP_SMOOTHING" else "Moving Average"
    )

    with Session(engine) as session:
        product = session.exec(
            select(Product).where(Product.product_id == product_id)
        ).first()
        if not product:
            return {"success": False, "error": f"Product {product_id} not found."}

        inv = session.exec(
            select(Inventory).where(Inventory.product_id == product_id)
        ).first()
        current_stock = inv.current_stock if inv else 0

        sales_records = session.exec(
            select(Sale)
            .where(Sale.product_id == product_id)
            .order_by(Sale.sale_date)
        ).all()

        if not sales_records:
            return {
                "success": False,
                "error": (
                    f"Insufficient historical sales data for {product.product_name}. "
                    "Record sales or import historical data before forecasting."
                ),
            }

        df = pd.DataFrame(
            [
                {
                    "date": s.sale_date[:10],
                    "qty": float(s.quantity_sold),
                }
                for s in sales_records
            ]
        )
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.dropna(subset=["date"])
        if df.empty:
            return {
                "success": False,
                "error": f"No valid sale timestamps found for {product.product_name}.",
            }

        daily_agg = df.groupby("date")["qty"].sum().sort_index()
        anchor_date = daily_agg.index.max()
        first_sale_date = daily_agg.index.min()
        window_start = anchor_date - pd.Timedelta(days=lookback_days - 1)

        # Build complete zero-filled daily series across the lookback window
        full_idx = pd.date_range(window_start, anchor_date, freq="D")
        window_series = daily_agg.reindex(full_idx, fill_value=0.0)
        total_sold = int(round(float(window_series.sum())))

        if total_sold <= 0:
            return {
                "success": False,
                "error": (
                    f"Zero units sold for {product.product_name} in the selected "
                    f"{lookback_days}-day lookback window ending {anchor_date.strftime('%Y-%m-%d')}."
                ),
            }

        # Effective active span within the lookback window for train/validation split
        eval_start = max(window_start, first_sale_date)
        eval_idx = pd.date_range(eval_start, anchor_date, freq="D")
        eval_series = daily_agg.reindex(eval_idx, fill_value=0.0)
        eval_vals = eval_series.to_numpy(dtype=float)

        if len(sales_records) < 2 and len(eval_vals) < 3:
            return {
                "success": False,
                "error": (
                    f"Insufficient history for {product.product_name}: at least 2 sales records "
                    "across multiple days are needed for chronological validation."
                ),
            }

        # Chronological 80/20 train-validation split (at least 2 validation points when possible)
        n_obs = len(eval_vals)
        if n_obs >= 5:
            split_idx = min(n_obs - 2, max(3, int(round(n_obs * 0.8))))
        else:
            split_idx = max(1, n_obs - 1)

        ma_window = min(14, max(3, split_idx))
        if method_key == "EXP_SMOOTHING":
            all_preds = _ses_predict_series(eval_vals, alpha=0.3)
            # Final smoothed level after observing all eval points
            level = float(eval_vals[0])
            for v in eval_vals[1:]:
                level = 0.3 * float(v) + 0.7 * level
            daily_rate = max(level, float(window_series.mean()) * 0.25)
        else:
            all_preds = np.array(
                [
                    eval_vals[0] if i == 0 else _rolling_ma_predict(eval_vals, i, ma_window)
                    for i in range(n_obs)
                ],
                dtype=float,
            )
            daily_rate = float(window_series.mean())

        val_actual = eval_vals[split_idx:]
        val_pred = all_preds[split_idx:]
        residuals = val_actual - val_pred

        mae = round(float(np.mean(np.abs(residuals))), 3)
        rmse = round(float(np.sqrt(np.mean(residuals ** 2))), 3)
        mean_eval = float(np.mean(eval_vals))
        # Empirical accuracy derived strictly from validation MAE relative to mean demand
        empirical_accuracy = round(
            max(0.0, min(99.9, 100.0 * (1.0 - mae / (mean_eval + 1.0)))), 1
        )

        daily_average = round(daily_rate, 2)
        predicted_demand = max(1, int(math.ceil(daily_rate * horizon_days)))
        stock_shortage = max(0, predicted_demand - current_stock)

        # 95% prediction interval scaled by sqrt(horizon)
        resid_std = (
            float(np.std(residuals, ddof=1))
            if len(residuals) > 1
            else float(np.std(residuals, ddof=0))
        )
        ci_margin = 1.96 * resid_std * math.sqrt(horizon_days)
        ci_lower = max(0, int(math.floor(predicted_demand - ci_margin)))
        ci_upper = max(predicted_demand, int(math.ceil(predicted_demand + ci_margin)))

        forecast_id = f"FC-{uuid.uuid4().hex[:8].upper()}"
        now_iso = datetime.utcnow().isoformat()
        hist_label = (
            f"{lookback_days}d ending {anchor_date.strftime('%Y-%m-%d')}"
        )

        forecast_row = Forecast(
            forecast_id=forecast_id,
            product_id=product_id,
            forecast_period=period,
            historical_period=hist_label,
            predicted_demand=predicted_demand,
            daily_average=daily_average,
            historical_sales_sum=total_sold,
            current_stock=current_stock,
            stock_shortage=stock_shortage,
            confidence_score=empirical_accuracy,
            mae=mae,
            rmse=rmse,
            ci_lower=ci_lower,
            ci_upper=ci_upper,
            model_name=model_label,
            generated_at=now_iso,
        )
        session.add(forecast_row)
        session.commit()

        # Build chart comparison series: recent historical actuals + validation fit + future horizon
        tail_count = min(30, n_obs)
        hist_dates = eval_idx[-tail_count:]
        hist_act = eval_vals[-tail_count:]
        hist_fit = all_preds[-tail_count:]

        chart_series: List[Dict[str, Any]] = []
        for dt, act, pred in zip(hist_dates, hist_act, hist_fit):
            chart_series.append(
                {
                    "date": dt.strftime("%Y-%m-%d"),
                    "Actual": round(float(act), 2),
                    "Predicted": round(float(pred), 2),
                    "Forecast": None,
                }
            )

        future_points = min(horizon_days, 30)
        step_days = max(1, horizon_days // future_points)
        for step in range(1, future_points + 1):
            f_dt = anchor_date + timedelta(days=step * step_days)
            chart_series.append(
                {
                    "date": f_dt.strftime("%Y-%m-%d"),
                    "Actual": None,
                    "Predicted": None,
                    "Forecast": round(daily_rate * step_days, 2) if step_days == 1 else daily_average,
                }
            )

        return {
            "success": True,
            "forecast_id": forecast_id,
            "product_id": product_id,
            "product_name": product.product_name,
            "forecast_period": period,
            "historical_period": hist_label,
            "model_name": model_label,
            "predicted_demand": predicted_demand,
            "daily_average": daily_average,
            "historical_sales_sum": total_sold,
            "current_stock": current_stock,
            "stock_shortage": stock_shortage,
            "confidence_score": empirical_accuracy,
            "mae": mae,
            "rmse": rmse,
            "ci_lower": ci_lower,
            "ci_upper": ci_upper,
            "train_days": int(split_idx),
            "validation_days": int(n_obs - split_idx),
            "anchor_date": anchor_date.strftime("%Y-%m-%d"),
            "generated_at": now_iso,
            "chart_series": chart_series,
        }
