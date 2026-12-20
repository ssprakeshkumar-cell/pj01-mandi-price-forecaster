"""Produce the final forecast tables for every commodity and view.

For each commodity and view (daily / weekly):
1. backtest all models, 2. pick the most accurate, 3. refit it on all history,
4. add a likely range from its past errors, 5. convert to retail Rs per kg for households.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .backtest import choose_model, error_quantiles, run_backtest, score
from .models import predict


def retail_ratio(weekly_mandi: pd.Series, retail_daily: pd.Series, fallback: float) -> tuple[float, str]:
    """Retail Rs/kg divided by mandi Rs/kg, median of the last 8 weeks with both prices.

    Returns (ratio, basis), where basis is 'measured' or 'estimated'.
    """
    if retail_daily is None or retail_daily.empty:
        return fallback, "estimated"
    retail_weekly = retail_daily.resample("W-SUN").median()
    both = pd.concat([weekly_mandi / 100, retail_weekly], axis=1, keys=["mandi_kg", "retail"]).dropna()
    if len(both) < 4:
        return fallback, "estimated"
    ratio = float((both["retail"] / both["mandi_kg"]).tail(8).median())
    return ratio, "measured"


def forecast_view(
    commodity: str,
    view: str,
    series: pd.DataFrame,
    spec: dict,
    ref_price: pd.Series | None,
    ratio: float,
    basis: str,
) -> dict:
    """Backtest, choose and forecast one commodity-view. Returns tables for the outputs folder."""
    preds = run_backtest(series, spec, view, ref_price)
    table = score(preds)
    best = choose_model(table)
    bands = error_quantiles(preds, best, spec["interval"], spec["horizons"])
    point = predict(best, series["price"], spec["horizons"], spec, view, ref_price)

    origin = series.index[-1]
    step = pd.Timedelta(days=1 if view == "daily" else 7)
    # Share of past days with a reported price, by weekday (mandis close on Sundays and holidays).
    open_share = series["observed"].groupby(series.index.day_of_week).mean()
    rows = []
    for h in spec["horizons"]:
        lo_err, hi_err = bands.get(h, (0.0, 0.0))
        mid = point[h]
        lo, hi = mid * float(np.exp(lo_err)), mid * float(np.exp(hi_err))
        target = origin + step * h
        usually_open = True if view == "weekly" else bool(open_share.get(target.day_of_week, 1.0) >= 0.3)
        rows.append(
            {
                "commodity": commodity,
                "view": view,
                "origin_date": origin.date(),
                "target_date": target.date(),
                "horizon": h,
                "mandi_usually_open": usually_open,
                "model": best,
                "mandi_rs_qtl": round(mid),
                "mandi_low_rs_qtl": round(min(lo, mid)),
                "mandi_high_rs_qtl": round(max(hi, mid)),
                "retail_rs_kg": round(mid / 100 * ratio, 1),
                "retail_low_rs_kg": round(min(lo, mid) / 100 * ratio, 1),
                "retail_high_rs_kg": round(max(hi, mid) / 100 * ratio, 1),
                "retail_basis": basis,
            }
        )
    for frame in (preds, table):
        frame.insert(0, "view", view)
        frame.insert(0, "commodity", commodity)
    return {"forecast": pd.DataFrame(rows), "metrics": table, "predictions": preds, "model": best}
