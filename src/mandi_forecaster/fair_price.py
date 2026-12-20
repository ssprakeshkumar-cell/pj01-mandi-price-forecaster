"""The "fair price this week" range a buyer can use to negotiate (user story US13)."""

from __future__ import annotations

import pandas as pd


def fair_price_this_week(forecasts: pd.DataFrame, commodity: str, today: pd.Timestamp) -> dict | None:
    """Likely mandi range (Rs/kg) for the week containing `today`, or None if no forecast covers it.

    Weekly target dates are the last day of each week, so the first one on or after today is this week.
    """
    rows = forecasts[(forecasts["commodity"] == commodity) & (forecasts["view"] == "weekly")]
    days_left = (pd.to_datetime(rows["target_date"]) - today.normalize()).dt.days
    rows = rows[(days_left >= 0) & (days_left < 7)]
    if rows.empty:
        return None
    row = rows.iloc[0]
    return {
        "low": row["mandi_low_rs_qtl"] / 100,
        "high": row["mandi_high_rs_qtl"] / 100,
        "week_to": pd.to_datetime(row["target_date"]),
    }
