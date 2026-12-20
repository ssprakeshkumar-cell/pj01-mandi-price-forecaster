"""Generate SYNTHETIC sample data that imitates Agmarknet and Department of Consumer Affairs downloads.

THIS IS NOT REAL PRICE DATA. It exists so the pipeline, tests and app can run before real data
is downloaded. Patterns built in (so the models have something to learn):
- a yearly crop cycle per vegetable (onion peaks Sep-Nov, tomato peaks Jun-Aug, potato peaks Oct-Dec)
- Amritsar onion follows Lasalgaon onion with a 2-week delay plus a transport margin
- random shocks (weather, policy), Sunday closures, holidays, a few typos and outliers
- retail (shop) prices = mandi price per kg x a markup, with noise

Run:  python scripts/make_synthetic_data.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT_MANDI = ROOT / "data" / "sample" / "SYNTHETIC_agmarknet_amritsar.csv"
OUT_RETAIL = ROOT / "data" / "sample" / "SYNTHETIC_doca_retail_amritsar.csv"

START, END = "2019-01-01", "2026-12-15"
RNG = np.random.default_rng(2026)

# base Rs/qtl, seasonal amplitude (log), peak day of year, shock volatility
PROFILE = {
    "Onion": (1900, 0.35, 300, 0.012),
    "Potato": (1300, 0.25, 320, 0.008),
    "Tomato": (1600, 0.55, 200, 0.020),
}
MARKUP = {"Onion": 1.45, "Potato": 1.40, "Tomato": 1.60}


def log_path(days: pd.DatetimeIndex, base: float, amp: float, peak: int, vol: float) -> np.ndarray:
    doy = days.day_of_year.to_numpy()
    season = amp * np.cos(2 * np.pi * (doy - peak) / 365.25)
    shocks = np.zeros(len(days))
    for i in range(1, len(days)):  # mean-reverting random walk
        shocks[i] = 0.985 * shocks[i - 1] + RNG.normal(0, vol)
    trend = np.linspace(0, 0.25, len(days))  # slow inflation
    return np.log(base) + season + shocks + trend


def main() -> None:
    days = pd.date_range(START, END, freq="D")
    rows = []
    retail_rows = []
    holidays = set(RNG.choice(len(days), size=int(len(days) * 0.04), replace=False))

    for commodity, (base, amp, peak, vol) in PROFILE.items():
        lp = log_path(days, base, amp, peak, vol)
        if commodity == "Onion":
            lasalgaon = lp - np.log(1.18)  # producing-region price, lower than Amritsar
            amritsar = np.roll(lp, 14)  # Amritsar follows 2 weeks later
            amritsar[:14] = lp[:14]
            series = {"Lasalgaon": lasalgaon, "Amritsar(Amritsar Mewa Mandi)": amritsar, "Rayya": amritsar - 0.03}
        else:
            series = {"Amritsar(Amritsar Mewa Mandi)": lp, "Rayya": lp - 0.02}

        for market, path in series.items():
            district, state = ("Nashik", "Maharashtra") if market == "Lasalgaon" else ("Amritsar", "Punjab")
            for i, day in enumerate(days):
                if day.day_of_week == 6 or i in holidays:  # closed Sundays and holidays
                    continue
                if market == "Rayya" and RNG.random() < 0.5:  # smaller mandi reports less often
                    continue
                for variety in ("Red", "Local") if commodity == "Onion" else ("Local",):
                    modal = float(np.exp(path[i] + RNG.normal(0, 0.03) + (0.04 if variety == "Red" else 0)))
                    spread = modal * RNG.uniform(0.05, 0.15)
                    min_p, max_p = modal - spread, modal + spread
                    arrivals = round(float(RNG.gamma(4, 8 if market != "Lasalgaon" else 120)), 1)
                    if RNG.random() < 0.002:  # rare data-entry error: extra zero
                        modal *= 10
                        max_p = modal
                    rows.append(
                        {
                            "State Name": state,
                            "District Name": district,
                            "Market Name": market,
                            "Commodity": commodity,
                            "Variety": variety,
                            "Arrivals (Tonnes)": arrivals,
                            "Min Price (Rs./Quintal)": round(min_p),
                            "Max Price (Rs./Quintal)": round(max_p),
                            "Modal Price (Rs./Quintal)": round(modal),
                            "Reported Date": day.strftime("%d/%m/%Y"),
                        }
                    )

        amritsar_path = series["Amritsar(Amritsar Mewa Mandi)"]
        for i, day in enumerate(days):
            if i % 1 == 0 and RNG.random() < 0.85:  # retail reported on most days
                retail = np.exp(amritsar_path[i]) / 100 * MARKUP[commodity] * np.exp(RNG.normal(0, 0.05))
                retail_rows.append(
                    {
                        "Date": day.strftime("%d/%m/%Y"),
                        "Centre": "Amritsar",
                        "Commodity": commodity,
                        "Retail Price (Rs/kg)": round(float(retail), 1),
                    }
                )

    OUT_MANDI.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT_MANDI, index=False)
    pd.DataFrame(retail_rows).to_csv(OUT_RETAIL, index=False)
    print(f"Wrote {len(rows):,} SYNTHETIC mandi rows -> {OUT_MANDI}")
    print(f"Wrote {len(retail_rows):,} SYNTHETIC retail rows -> {OUT_RETAIL}")


if __name__ == "__main__":
    main()
