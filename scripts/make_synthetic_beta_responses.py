"""Generate 100 SYNTHETIC beta-user responses for practice (decision #13).

THESE ARE NOT REAL USERS. Use them to build and rehearse the beta analysis before the real beta.
Never quote them as results in the case study, resume or interviews.

    python scripts/make_synthetic_beta_responses.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "08_beta" / "08_SYNTHETIC_beta_responses_v1.csv"
RNG = np.random.default_rng(1001)

# segment: (count, base engagement 0-1, is_business)
SEGMENTS = {
    "restaurant_dhaba": (30, 0.62, True),
    "hotel": (8, 0.55, True),
    "mess": (4, 0.70, True),
    "household": (30, 0.42, False),
    "student": (18, 0.30, False),
    "trader_vendor": (10, 0.50, True),
}
REQUESTS = [
    "Hindi or Punjabi messages", "More vegetables (green chilli, garlic, ginger)", "Daily WhatsApp alert",
    "Estimate of money saved", "Link to order from an app", "Mandi arrivals info", "Nothing / fine as is",
]
COMMENTS = {
    "high": ["Helped me buy onion before the jump", "Good to see where tomato is going",
             "I check it every Monday before ordering", "The range makes it believable"],
    "mid": ["Useful but I still ask my vendor", "Would like kg prices for my shop area",
            "Weekly is enough for me", "Sometimes the shop price is different"],
    "low": ["Forgot to open it", "My vendor fixes the price anyway", "Not relevant for small quantities",
            "Too many numbers"],
}


def main() -> None:
    rows = []
    i = 0
    for segment, (count, engage, business) in SEGMENTS.items():
        for _ in range(count):
            i += 1
            e = float(np.clip(engage + RNG.normal(0, 0.18), 0.02, 0.98))
            activated = RNG.random() < min(0.95, e + 0.2)
            weeks = [bool(activated and RNG.random() < e * (0.95 ** w)) for w in range(4)]
            if activated:
                weeks[0] = True
            active_weeks = sum(weeks)
            changed_timing = activated and RNG.random() < (e * (0.8 if business else 0.45))
            sat = int(np.clip(round(1.5 + 3.5 * e + RNG.normal(0, 0.6)), 1, 5)) if activated else None
            nps = int(np.clip(round(10 * e + RNG.normal(0, 1.8)), 0, 10)) if activated else None
            if not activated:
                ellis = "did not use"
            elif e > 0.62:
                ellis = "very disappointed"
            elif e > 0.38:
                ellis = "somewhat disappointed"
            else:
                ellis = "not disappointed"
            band = "high" if e > 0.62 else "mid" if e > 0.38 else "low"
            wtp_options = [0, 49, 99, 199, 499] if business else [0, 0, 0, 19, 49]
            wtp = int(RNG.choice(wtp_options, p=[0.35, 0.25, 0.2, 0.15, 0.05])) if activated else 0
            rows.append({
                "response_id": f"S{i:03d}",
                "data_label": "SYNTHETIC",
                "segment": segment,
                "recruited_via": RNG.choice(["in-person visit", "IIM network", "referral"],
                                            p=[0.5, 0.3, 0.2] if business else [0.1, 0.6, 0.3]),
                "channel": RNG.choice(["whatsapp", "web", "both"], p=[0.55, 0.15, 0.30] if business else [0.4, 0.3, 0.3]),
                "activated": activated,
                "active_week1": weeks[0], "active_week2": weeks[1], "active_week3": weeks[2], "active_week4": weeks[3],
                "active_weeks": active_weeks,
                "app_sessions": int(RNG.poisson(1 + 6 * e)) if activated else 0,
                "most_viewed": RNG.choice(["Onion", "Tomato", "Potato"], p=[0.45, 0.35, 0.20]),
                "view_preferred": RNG.choice(["weekly", "daily"], p=[0.6, 0.4] if business else [0.75, 0.25]),
                "changed_purchase_timing": "yes" if changed_timing else ("no" if activated else ""),
                "est_monthly_saving_rs": int(max(0, RNG.normal(900 if business else 120, 400 if business else 60)))
                if changed_timing else 0,
                "satisfaction_1_5": sat,
                "trust_1_5": int(np.clip(round(1.2 + 3.5 * e + RNG.normal(0, 0.7)), 1, 5)) if activated else None,
                "nps_0_10": nps,
                "sean_ellis": ellis,
                "preferred_unit": "kg" if (not business or RNG.random() < 0.6) else "quintal",
                "willingness_to_pay_rs_month": wtp,
                "top_request": RNG.choice(REQUESTS) if activated else "",
                "comment": RNG.choice(COMMENTS[band]) if activated else "",
            })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT, index=False)
    print(f"Wrote {len(rows)} SYNTHETIC responses -> {OUT}")


if __name__ == "__main__":
    main()
