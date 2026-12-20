"""Forecasting models. Each takes the price history up to the origin and returns
a point forecast for every horizon. Prices are modelled in logs, so forecasts stay positive.

| Model           | Idea                                                         | Why it is here                  |
| --------------- | ------------------------------------------------------------ | ------------------------------- |
| naive           | Tomorrow (or next week) = today                              | The floor every model must beat |
| seasonal_naive  | Same day / week last year, scaled to today's level           | Captures the yearly crop cycle  |
| ets             | Exponential smoothing with damped trend (+ yearly season)    | Classic statistical baseline    |
| gbm             | Gradient boosting on lags, seasonality, calendar, lead mandi | Learns non-linear patterns      |
| ensemble        | Average of ets and gbm in log space                          | Often steadier than either      |
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from .features import origin_rows, supervised_rows

MODEL_NAMES = ["naive", "seasonal_naive", "ets", "gbm", "ensemble"]


def naive(log_price: pd.Series, horizons: list[int], **_) -> dict[int, float]:
    last = float(log_price.iloc[-1])
    return {h: last for h in horizons}


def seasonal_naive(log_price: pd.Series, horizons: list[int], spec: dict, **_) -> dict[int, float]:
    """Last year's value at the target date, shifted by how much the level has moved since then."""
    season = spec["season_length"]
    n = len(log_price)
    values = log_price.to_numpy()
    out = {}
    for h in horizons:
        pos_target = n - 1 + h - season
        pos_origin = n - 1 - season
        if pos_origin >= 0:
            level_shift = values[-1] - values[pos_origin]
            out[h] = float(values[pos_target] + level_shift)
        else:
            out[h] = float(values[-1])
    return out


def ets(log_price: pd.Series, horizons: list[int], spec: dict, view: str, **_) -> dict[int, float]:
    season = spec["season_length"]
    use_season = view == "weekly" and len(log_price) >= 2 * season + 4
    model = ExponentialSmoothing(
        log_price.to_numpy(),
        trend="add",
        damped_trend=True,
        seasonal="add" if use_season else None,
        seasonal_periods=season if use_season else None,
        initialization_method="estimated",
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = model.fit(optimized=True)
    path = fit.forecast(max(horizons))
    return {h: float(path[h - 1]) for h in horizons}


def gbm(
    log_price: pd.Series,
    horizons: list[int],
    spec: dict,
    view: str,
    ref_log_price: pd.Series | None = None,
    **_,
) -> dict[int, float]:
    X, y = supervised_rows(log_price, spec, view, horizons, ref_log_price)
    reg = HistGradientBoostingRegressor(
        max_iter=150, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=20, random_state=7
    )
    reg.fit(X, y)
    Xo = origin_rows(log_price, spec, view, horizons, ref_log_price)[X.columns]
    change = reg.predict(Xo)
    last = float(log_price.iloc[-1])
    return {h: last + float(c) for h, c in zip(horizons, change)}


def ensemble(log_price: pd.Series, horizons: list[int], spec: dict, view: str, **kw) -> dict[int, float]:
    a = ets(log_price, horizons, spec=spec, view=view)
    b = gbm(log_price, horizons, spec=spec, view=view, **kw)
    return {h: (a[h] + b[h]) / 2 for h in horizons}


_REGISTRY = {
    "naive": naive,
    "seasonal_naive": seasonal_naive,
    "ets": ets,
    "gbm": gbm,
    "ensemble": ensemble,
}


def predict(
    model: str,
    price: pd.Series,
    horizons: list[int],
    spec: dict,
    view: str,
    ref_price: pd.Series | None = None,
) -> dict[int, float]:
    """Point forecasts in Rs per quintal for each horizon."""
    log_price = np.log(price.astype(float))
    ref_log = np.log(ref_price.astype(float)) if ref_price is not None and not ref_price.empty else None
    log_fc = _REGISTRY[model](log_price, horizons, spec=spec, view=view, ref_log_price=ref_log)
    return {h: float(np.exp(v)) for h, v in log_fc.items()}
