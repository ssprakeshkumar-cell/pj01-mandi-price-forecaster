"""Turn raw mandi records into clean daily and weekly price series.

Rules (each one is tested in tests/test_data_clean.py):
- Dates are parsed from ISO (2024-01-31) or Indian (31/01/2024, 31-01-2024, 31 Jan 2024) formats.
- Rows with a missing or non-positive modal price are dropped.
- Rows whose modal price lies outside their own min-max range are dropped (data entry errors).
- A daily price more than `outlier_ratio` times above or below the median of the previous
  15 days for the same market is dropped. Only past days are used, so cleaning never peeks
  into the future.
- Several varieties or markets on one day are combined: arrival-weighted mean when arrivals are
  reported for every row that day, otherwise the median.
- Short gaps (Sundays, holidays) are carried forward up to `max_ffill` steps; longer gaps are
  interpolated. Every filled value is flagged `observed = False`, and the backtest only scores
  forecasts against observed values.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

_DATE_FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d %b %Y", "%d-%b-%Y", "%Y/%m/%d"]


def parse_dates(values: pd.Series) -> pd.Series:
    """Parse mixed date strings without guessing day/month order."""
    text = values.astype("string").str.strip()
    parsed = pd.Series(pd.NaT, index=values.index, dtype="datetime64[ns]")
    for fmt in _DATE_FORMATS:
        missing = parsed.isna()
        if not missing.any():
            break
        parsed.loc[missing] = pd.to_datetime(text[missing], format=fmt, errors="coerce")
    return parsed


def to_number(values: pd.Series) -> pd.Series:
    text = values.astype("string").str.replace(",", "", regex=False).str.strip()
    return pd.to_numeric(text, errors="coerce")


def _key(values: pd.Series) -> pd.Series:
    return values.astype("string").str.strip().str.casefold()


@dataclass
class CleaningReport:
    rows_in: int = 0
    dropped: dict = field(default_factory=dict)
    rows_out: int = 0

    def drop(self, reason: str, n: int) -> None:
        if n:
            self.dropped[reason] = self.dropped.get(reason, 0) + int(n)

    def as_dict(self) -> dict:
        return {"rows_in": self.rows_in, "rows_out": self.rows_out, "dropped": dict(self.dropped)}


def clean_records(
    df: pd.DataFrame,
    target_markets: list[str],
    reference_markets: list[str],
    commodities: list[str],
    outlier_ratio: float = 3.0,
) -> tuple[pd.DataFrame, CleaningReport]:
    """Return cleaned rows with a `role` column ('target' or 'reference')."""
    report = CleaningReport(rows_in=len(df))
    out = df.copy()
    out["date"] = parse_dates(out["date"])
    for col in ("min_price", "max_price", "modal_price", "arrivals"):
        out[col] = to_number(out[col])

    out["commodity_key"] = _key(out["commodity"])
    wanted = {c.casefold() for c in commodities}
    keep = out["commodity_key"].isin(wanted)
    report.drop("other commodity", (~keep).sum())
    out = out[keep]

    market_key = _key(out["market"])
    target_keys = {m.casefold() for m in target_markets}
    ref_keys = {m.casefold() for m in reference_markets if m}
    # Reference markets are matched by name prefix, so "Lasalgaon" also matches "Lasalgaon(Niphad)".
    is_target = market_key.isin(target_keys)
    is_ref = pd.Series(False, index=out.index)
    for ref in ref_keys:
        is_ref |= market_key.str.startswith(ref).fillna(False)
    out["role"] = np.where(is_target, "target", np.where(is_ref, "reference", None))
    report.drop("other market", out["role"].isna().sum())
    out = out[out["role"].notna()]

    bad_date = out["date"].isna()
    report.drop("unreadable date", bad_date.sum())
    out = out[~bad_date]

    bad_price = out["modal_price"].isna() | (out["modal_price"] <= 0)
    report.drop("missing or zero modal price", bad_price.sum())
    out = out[~bad_price]

    has_range = out["min_price"].notna() & out["max_price"].notna() & (out["max_price"] >= out["min_price"])
    outside = has_range & (
        (out["modal_price"] < out["min_price"] * 0.999) | (out["modal_price"] > out["max_price"] * 1.001)
    )
    report.drop("modal outside min-max", outside.sum())
    out = out[~outside]

    dup = out.duplicated(subset=["date", "market", "commodity_key", "variety", "modal_price"])
    report.drop("duplicate row", dup.sum())
    out = out[~dup]

    out = out.sort_values("date")
    keep_rows = []
    for _, group in out.groupby(["commodity_key", "market"], sort=False):
        daily = group.groupby("date")["modal_price"].median()
        past_median = daily.rolling("15D", min_periods=3).median().shift(1)
        ratio = daily / past_median
        bad_days = ratio[(ratio > outlier_ratio) | (ratio < 1 / outlier_ratio)].index
        mask = group["date"].isin(bad_days)
        report.drop("outlier vs past 15 days", mask.sum())
        keep_rows.append(group[~mask])
    out = pd.concat(keep_rows) if keep_rows else out.iloc[0:0]

    report.rows_out = len(out)
    return out.reset_index(drop=True), report


def daily_observations(clean: pd.DataFrame, commodity: str, role: str = "target") -> pd.Series:
    """One price per reporting day (Rs per quintal) for a commodity and role."""
    rows = clean[(clean["commodity_key"] == commodity.casefold()) & (clean["role"] == role)]
    if rows.empty:
        return pd.Series(dtype=float, name="price")

    def combine(day: pd.DataFrame) -> float:
        weights = day["arrivals"]
        if weights.notna().all() and (weights > 0).all():
            return float(np.average(day["modal_price"], weights=weights))
        return float(day["modal_price"].median())

    prices = rows.groupby("date")[["modal_price", "arrivals"]].apply(combine)
    prices.name = "price"
    return prices.sort_index()


def build_series(obs: pd.Series, view: str, max_ffill: int) -> pd.DataFrame:
    """Regular daily or weekly series with an `observed` flag. Columns: price, observed."""
    if obs.empty:
        return pd.DataFrame(columns=["price", "observed"])
    if view == "daily":
        idx = pd.date_range(obs.index.min(), obs.index.max(), freq="D")
        series = obs.reindex(idx)
    elif view == "weekly":
        series = obs.resample("W-SUN").median()
        days_reported = obs.resample("W-SUN").count()
        # A final week with fewer than 3 trading days is too thin to stand for the whole week.
        if len(series) and days_reported.iloc[-1] < 3:
            series = series.iloc[:-1]
    else:
        raise ValueError(f"unknown view {view!r}")
    observed = series.notna()
    filled = series.ffill(limit=max_ffill)
    filled = filled.interpolate(method="time", limit_area="inside")
    frame = pd.DataFrame({"price": filled, "observed": observed})
    frame = frame.dropna(subset=["price"])
    frame.index.name = "date"
    return frame


def retail_series(retail: pd.DataFrame | None, centre: str, commodity: str) -> pd.Series:
    """Daily retail price (Rs per kg) for one centre and commodity; empty if not available."""
    if retail is None or retail.empty:
        return pd.Series(dtype=float, name="retail_price")
    rows = retail.copy()
    rows["date"] = parse_dates(rows["date"])
    rows["retail_price"] = to_number(rows["retail_price"])
    mask = (_key(rows["commodity"]) == commodity.casefold()) & rows["retail_price"].gt(0) & rows["date"].notna()
    if rows["centre"].notna().any():
        mask &= _key(rows["centre"]).fillna("").str.startswith(centre.casefold())
    series = rows[mask].groupby("date")["retail_price"].median().sort_index()
    series.name = "retail_price"
    return series
