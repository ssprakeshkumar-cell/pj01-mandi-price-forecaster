# 00 Interview synthesis: SYNTHETIC practice (v1)

> **SYNTHETIC PRACTICE.** Built from 10 hypothetical interviews (`00_SYNTHETIC_interviews_v1.csv`), not real conversations. Use it to rehearse the analysis and to plan the next phases. Never quote it as research in the case study, resume or interviews. Redo this synthesis with real interviews before the Phase 0 gate counts as passed.

## Summary
In this practice set, the problem is real for **restaurants, dhabas, the mess and vendors**, and weak for hotels, app-first households and students. Onion and potato forecasts are the most actionable because they can be stored; tomato is mostly handled by menu changes. Both tests are met only at the minimum, so the signal is real but thin. Practice decision: **Go, with four adjustments** (below).

## Scorecard against the Phase 0 hypotheses
| Hypothesis | Test | Practice result | Verdict |
| --- | --- | --- | --- |
| H1: price swings hurt | Avg pain ≥ 3.5 among restaurant / dhaba / mess (6 interviews) | (4 + 5 + 3 + 4 + 2 + 4) / 6 = **3.7** | Supported |
| H2: buyers act on expected prices | ≥ 4 of 10 describe a real past instance | **4 of 10** (S-I02, S-I04, S-I06, S-I10); S-I01 says it could | Just met |
| Kill check | ≥ 4 of 10 with pain ≥ 4 | **4 of 10** (S-I01, S-I02, S-I04, S-I06) | Just passed |

## Pain by segment
| Segment | Interviews | Avg pain | Pull |
| --- | --- | --- | --- |
| Dhabas, restaurants, stalls | 4 (S-I02, I03, I04, I06) | 4.0 | Strong |
| Campus mess | 1 | 4.0 | Strong |
| Vendor / trader | 1 | 3.0 | Medium, demanding |
| Hotel | 1 | 2.0 | Weak |
| Households | 2 | 2.5 | Mixed |
| Student | 1 | 1.0 | None as a buyer |

## Key insights
1. **Storable beats perishable.** Onion (7–14 days) and potato are bought ahead; tomato is managed by menu changes and puree. → Lead with onion and potato in alerts; frame tomato as "expect high / low" for menu planning.
2. **Many businesses pay a delivered price, not the mandi price** (S-I01, I03, I04, I05). → Show the mandi trend plus "expect your vendor's rate to move the same way".
3. **A new use case: negotiation leverage** (S-I04): "if your chart says price is falling, the vendor can't overcharge". → Add a one-line "fair price this week" range.
4. **Credit ties buyers to vendors** (S-I03), which limits switching. Timing and quantity still help.
5. **Experts already watch Lasalgaon** (S-I10), which supports the lead-indicator idea (ADR-007) and raises the accuracy bar for vendors.
6. **Units:** businesses and households want kg; only the vendor wants quintal. → Keep Rs/kg in the app and the message (already the design).
7. **Channel:** 9 of 10 mention WhatsApp (one also wants the web app); only the app-first couple prefers the web app alone. → Confirms the weekly alert as the main channel.
8. **Tolerable error:** most say about ±10%; the vendor says ±5%; households say 15–25%. → PRD accuracy target stays relative to baselines; the alert should show ranges.

## Adjustments for Phase 1 (practice decisions)
| # | Change | Where |
| --- | --- | --- |
| A1 | Primary segment narrowed to **dhabas, restaurants, the campus mess and vendors**; hotels and app-first households deprioritised | PRD §3, decisions log |
| A2 | Alert order: onion → potato → tomato; tomato framed for menu planning | `whatsapp.py`, PRD F6 |
| A3 | Add "fair price this week" wording for negotiation | PRD (new story US13) |
| A4 | Copy: "your vendor's rate is likely to move the same way" next to the mandi trend | App + message |

## What would change the decision
If real interviews show average pain under 3.5 for restaurants and dhabas, or fewer than 4 of 10 past actions, pivot to the vendor segment (who already act on price signals) before building further.
