"""Rolling-origin backtest: pretend to stand at many past dates, forecast with only the
data available then, and compare with what actually happened.

Scored only against days or weeks with a real reported price (`observed = True`).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .models import MODEL_NAMES, predict


def origins(n: int, spec: dict) -> list[int]:
    """Positions of the forecast origins inside a series of length n."""
    max_h = max(spec["horizons"])
    start = max(spec["min_train"], n - spec["backtest_len"] - max_h)
    stop = n - max_h  # the last origin still has an actual for every horizon
    return list(range(start, stop, spec["backtest_step"]))


def run_backtest(
    series: pd.DataFrame,
    spec: dict,
    view: str,
    ref_price: pd.Series | None = None,
    models: list[str] | None = None,
) -> pd.DataFrame:
    """One row per (origin, model, horizon) with forecast and actual (Rs per quintal)."""
    models = models or MODEL_NAMES
    price = series["price"]
    observed = series["observed"].to_numpy()
    horizons = spec["horizons"]
    records = []
    for o in origins(len(series), spec):
        hist = price.iloc[: o + 1]
        ref_hist = ref_price.loc[: hist.index[-1]] if ref_price is not None and not ref_price.empty else None
        last = float(hist.iloc[-1])
        for model in models:
            fc = predict(model, hist, horizons, spec, view, ref_hist)
            for h in horizons:
                if not observed[o + h]:
                    continue
                records.append(
                    {
                        "origin": hist.index[-1],
                        "target_date": price.index[o + h],
                        "model": model,
                        "h": h,
                        "last": last,
                        "forecast": fc[h],
                        "actual": float(price.iloc[o + h]),
                    }
                )
    return pd.DataFrame.from_records(records)


def score(preds: pd.DataFrame) -> pd.DataFrame:
    """Accuracy per model and horizon, plus skill against the seasonal-naive baseline."""
    if preds.empty:
        return pd.DataFrame()
    p = preds.copy()
    p["abs_err"] = (p["forecast"] - p["actual"]).abs()
    p["ape"] = p["abs_err"] / p["actual"]
    p["sq_err"] = (p["forecast"] - p["actual"]) ** 2
    moved = (p["actual"] - p["last"]).abs() / p["last"] > 0.01
    p["dir_hit"] = np.where(moved, np.sign(p["forecast"] - p["last"]) == np.sign(p["actual"] - p["last"]), np.nan)
    g = p.groupby(["model", "h"])
    table = pd.DataFrame(
        {
            "n": g.size(),
            "mape_pct": g["ape"].mean() * 100,
            "mae_rs_qtl": g["abs_err"].mean(),
            "rmse_rs_qtl": np.sqrt(g["sq_err"].mean()),
            "direction_hit_pct": g["dir_hit"].mean() * 100,
        }
    ).reset_index()
    base = table[table["model"] == "seasonal_naive"].set_index("h")["mae_rs_qtl"]
    table["skill_vs_seasonal_naive_pct"] = (1 - table["mae_rs_qtl"] / table["h"].map(base)) * 100
    return table


def choose_model(table: pd.DataFrame) -> str:
    """Lowest average MAPE across horizons. Ties go to the simpler model (earlier in MODEL_NAMES)."""
    avg = table.groupby("model")["mape_pct"].mean()
    order = {m: i for i, m in enumerate(MODEL_NAMES)}
    ranked = sorted(avg.items(), key=lambda kv: (round(kv[1], 6), order.get(kv[0], 99)))
    return ranked[0][0]


def error_quantiles(
    preds: pd.DataFrame, model: str, interval: float, horizons: list[int]
) -> dict[int, tuple[float, float]]:
    """Range for each horizon from past forecast errors: quantiles of log(actual / forecast).

    A horizon with fewer than 8 past errors borrows from its neighbours (h-1, h+1), then from all
    horizons pooled, so every forecast gets a range.
    """
    lo_q, hi_q = (1 - interval) / 2, 1 - (1 - interval) / 2
    p = preds[preds["model"] == model].copy()
    p["log_err"] = np.log(p["actual"] / p["forecast"])
    out = {}
    for h in horizons:
        src = p.loc[p["h"] == h, "log_err"]
        if len(src) < 8:
            src = p.loc[(p["h"] - h).abs() <= 1, "log_err"]
        if len(src) < 8:
            src = p["log_err"]
        if len(src) == 0:
            out[h] = (0.0, 0.0)
            continue
        out[h] = (float(np.quantile(src, lo_q)), float(np.quantile(src, hi_q)))
    return out
