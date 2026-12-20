"""Write the weekly WhatsApp alert text.

Rs 0 budget: there is no paid WhatsApp API. The pipeline writes outputs/whatsapp_message.txt and
you paste it into a WhatsApp Business app broadcast list (free; recipients must have saved your
number to receive broadcasts).
"""

from __future__ import annotations

import pandas as pd

_ARROW = {"up": "rising", "down": "falling", "flat": "steady"}

# Vegetables that can be stored come first: a forecast can change when people buy them (decision #15).
_ORDER = ["Onion", "Potato", "Tomato"]
_NOTES = {"Tomato": "Tomato spoils fast: use this for menu planning."}
VENDOR_NOTE = "Your vendor's rate is likely to move the same way."  # also shown in the app (decision #17)


def _direction(now: float, nxt: float, threshold: float = 0.05) -> str:
    """Same 5% threshold as the app's rise / fall / steady signal."""
    change = nxt / now - 1
    if change > threshold:
        return "up"
    if change < -threshold:
        return "down"
    return "flat"


def compose(forecasts: pd.DataFrame, latest: dict[str, float], app_url: str = "", synthetic: bool = False) -> str:
    """latest: commodity -> latest weekly mandi price (Rs/qtl)."""
    weekly = forecasts[forecasts["view"] == "weekly"]
    if weekly.empty:
        return ""
    def week(d) -> str:
        return pd.to_datetime(d).strftime("%d %b")

    issued = pd.Timestamp.today().strftime("%d %b %Y")
    lines = [f"*Amritsar vegetable price outlook* ({issued})", ""]
    if synthetic:
        lines += ["TEST MESSAGE: built from SAMPLE data, not real prices.", ""]
    groups = dict(list(weekly.groupby("commodity", sort=False)))
    ordered = [c for c in _ORDER if c in groups] + [c for c in groups if c not in _ORDER]
    for commodity in ordered:
        grp = groups[commodity]
        nxt = grp.sort_values("horizon").iloc[0]
        last = grp.sort_values("horizon").iloc[-1]
        now = latest.get(commodity)
        trend = _ARROW[_direction(now, last["mandi_rs_qtl"])] if now else "n/a"
        lines.append(f"*{commodity}*: prices likely {trend} over the next {len(grp)} weeks")
        lines.append(
            f"  Mandi, week to {week(nxt['target_date'])}: "
            f"Rs {nxt['mandi_low_rs_qtl'] / 100:.0f}-{nxt['mandi_high_rs_qtl'] / 100:.0f}/kg"
        )
        lines.append(
            f"  Shop price, same week: about Rs {nxt['retail_low_rs_kg']:.0f}-{nxt['retail_high_rs_kg']:.0f}/kg"
            + (" (estimate)" if nxt["retail_basis"] == "estimated" else "")
        )
        lines.append(
            f"  Mandi, week to {week(last['target_date'])}: "
            f"Rs {last['mandi_low_rs_qtl'] / 100:.0f}-{last['mandi_high_rs_qtl'] / 100:.0f}/kg"
        )
        if commodity in _NOTES:
            lines.append(f"  {_NOTES[commodity]}")
        lines.append("")
    lines.append(VENDOR_NOTE)
    lines.append("Ranges show where the price is likely to fall 8 times out of 10. Forecasts can be wrong.")
    if app_url:
        lines.append(f"Daily view and details: {app_url}")
    lines.append("Reply STOP to leave this list.")
    return "\n".join(lines)
