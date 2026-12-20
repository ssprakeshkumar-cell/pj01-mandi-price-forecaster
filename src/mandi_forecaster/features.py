"""Features for the gradient-boosting model.

Everything is built from values at or before the forecast origin t, so no feature can see
the future. The model predicts the change in log price from t to t+h ("direct" strategy:
one pooled model, with the horizon h as a feature).
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def _calendar(dates: pd.DatetimeIndex, view: str) -> pd.DataFrame:
    doy = dates.day_of_year.to_numpy()
    cal = pd.DataFrame(
        {
            "doy_sin": np.sin(2 * np.pi * doy / 365.25),
            "doy_cos": np.cos(2 * np.pi * doy / 365.25),
        },
        index=dates,
    )
    if view == "daily":
        cal["dow"] = dates.day_of_week
    return cal


def feature_frame(
    log_price: pd.Series,
    spec: dict,
    view: str,
    ref_log_price: pd.Series | None = None,
) -> pd.DataFrame:
    """Features known at each origin t (one row per date of `log_price`)."""
    feats = pd.DataFrame(index=log_price.index)
    feats["lag_0"] = log_price
    for k in spec["lags"]:
        feats[f"lag_{k}"] = log_price.shift(k)
    for w in spec["roll_windows"]:
        feats[f"roll_mean_{w}"] = log_price.rolling(w, min_periods=max(2, w // 2)).mean()
        feats[f"roll_std_{w}"] = log_price.rolling(w, min_periods=max(2, w // 2)).std()
    feats["chg_1"] = log_price - log_price.shift(1)
    if ref_log_price is not None and not ref_log_price.empty:
        ref = ref_log_price.reindex(log_price.index).ffill(limit=spec.get("max_ffill", 2))
        feats["ref_lag_0"] = ref
        feats["ref_chg_1"] = ref - ref.shift(1)
        feats["ref_chg_4"] = ref - ref.shift(4)
        feats["ref_gap"] = log_price - ref
    return feats


def supervised_rows(
    log_price: pd.Series,
    spec: dict,
    view: str,
    horizons: list[int],
    ref_log_price: pd.Series | None = None,
) -> tuple[pd.DataFrame, pd.Series]:
    """Training rows: features at t plus horizon h; target = log p(t+h) - log p(t)."""
    base = feature_frame(log_price, spec, view, ref_log_price)
    season = spec["season_length"]
    xs, ys = [], []
    values = log_price.to_numpy()
    n = len(values)
    for h in horizons:
        if n <= h:
            continue
        x = base.iloc[: n - h].copy()
        x["h"] = h
        # Same point in the season, one year before the target date (known at t because h < season).
        x["seasonal_ref"] = log_price.shift(season - h).iloc[: n - h].to_numpy() - x["lag_0"].to_numpy()
        target_dates = log_price.index[h:]
        x = x.join(_calendar(pd.DatetimeIndex(target_dates), view).set_axis(x.index), how="left")
        y = pd.Series(values[h:] - values[: n - h], index=x.index)
        xs.append(x)
        ys.append(y)
    X = pd.concat(xs)
    y = pd.concat(ys)
    ok = X["lag_0"].notna() & y.notna()
    return X[ok], y[ok]


def origin_rows(
    log_price: pd.Series,
    spec: dict,
    view: str,
    horizons: list[int],
    ref_log_price: pd.Series | None = None,
) -> pd.DataFrame:
    """Feature rows at the last available date (the forecast origin), one per horizon."""
    base = feature_frame(log_price, spec, view, ref_log_price).iloc[[-1]]
    season = spec["season_length"]
    step = pd.Timedelta(days=1 if view == "daily" else 7)
    origin = log_price.index[-1]
    rows = []
    for h in horizons:
        row = base.copy()
        row["h"] = h
        pos = len(log_price) - 1 + h - season
        seasonal = log_price.iloc[pos] if pos >= 0 else np.nan
        row["seasonal_ref"] = seasonal - row["lag_0"].iloc[0]
        target_date = origin + step * h
        cal = _calendar(pd.DatetimeIndex([target_date]), view)
        for col in cal.columns:
            row[col] = cal[col].iloc[0]
        rows.append(row)
    return pd.concat(rows)
