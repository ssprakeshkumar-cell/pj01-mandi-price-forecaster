# 01 Risks and assumptions register (v1)

Likelihood and impact: H / M / L. Review at every phase gate.

| # | Risk | L | I | Mitigation | Owner / phase |
| --- | --- | --- | --- | --- | --- |
| R1 | Amritsar mandis report too few days for one or more vegetables | M | H | Check reporting coverage first (task 0.8); fall back to a nearby mandi or the Consumer Affairs Amritsar wholesale series | Rakesh / 0 |
| R2 | Real-data forecasts don't beat simple baselines | M | H | Report it honestly; ship the best baseline with ranges; the accuracy panel makes the limit visible | Rakesh / 5 |
| R3 | Sudden policy or weather shocks make forecasts wrong | H | M | 80% ranges from real past errors; plain "forecasts can be wrong" text; review big misses monthly | Rakesh / 9 |
| R4 | Users treat forecasts as certain and lose money | L | H | Ranges, track record, "not financial advice", no single-number promises | Rakesh / 2, 7 |
| R5 | No Amritsar retail data | M | M | Measured markup from shop checks (task 0.10), labelled "estimate" | Rakesh / 0 |
| R6 | data.gov.in API changes or is down | M | M | Manual CSV import path; app keeps the last good forecast; workflow failure emails you | Rakesh / 7 |
| R7 | 1–2 hours a week is not enough | H | M | Code pre-built; checklist ordered by impact; target beta about 12–16 weeks out | Rakesh |
| R8 | WhatsApp broadcast reaches only contacts who saved the number | H | M | Ask every tester to save the number at sign-up; web link as a backup | Rakesh / 8 |
| R9 | Synthetic beta responses mistaken for real results | L | H | Every synthetic file starts with SYNTHETIC in its name; the README and case study state it explicitly | Rakesh / 8, 9 |
| R10 | Personal data (phone numbers) mishandled | L | H | Numbers only in the WhatsApp Business app with consent; none in the repo; delete on request | Rakesh / 8 |

## Key assumptions
| # | Assumption | How we'll know |
| --- | --- | --- |
| A1 | Restaurants can shift purchase timing by 2–7 days and store onion and potato | Interviews Q5, Q7 |
| A2 | A ±10% forecast is useful enough to act on | Interview Q12 |
| A3 | Lasalgaon onion prices lead Amritsar prices | Phase 5 backtest with and without the feature |
| A4 | Mandi-to-shop markup is stable over a few weeks | Weekly shop price checks during the beta |
