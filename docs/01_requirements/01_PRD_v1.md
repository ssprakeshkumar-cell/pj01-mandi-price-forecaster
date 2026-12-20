# 01 Product Requirements Document: PJ01 Mandi Price Forecaster (v1, 20 Dec 2026)

Owner: Rakesh Kumar (playing Product Manager and Business Analyst) · Status: draft, frozen after Phase 0 interviews

## 1. Summary
A free web app and weekly WhatsApp alert that forecast **onion, potato and tomato** prices in **Amritsar** for the **next 7 days** and **next 1–4 weeks**, with an 80% likely range and a visible accuracy record. Businesses (mainly dhabas, restaurants, the campus mess and vendors) see mandi prices; households and students see shop prices.

## 2. Goals and non-goals
**Goals (v1)**
1. Give buyers a trustworthy forward view to time purchases.
2. Be honest about uncertainty (ranges, track record, synthetic-data labels).
3. Run at Rs 0 and about 15 minutes a week of upkeep once live.
4. Produce a complete, interview-ready case study of the full build cycle.

**Non-goals (v1): the "Won't do" list**
- No ordering or quick-commerce integration (Zepto, Blinkit): decision #4.
- No Hindi or Punjabi interface: decision #7.
- No crops beyond onion, potato and tomato; no mandis outside Amritsar district (Lasalgaon is used only as an input signal).
- No user accounts, logins or payments.
- No Android or iOS app; the web app works on phones.
- No automated WhatsApp API sending (paid); the message is generated and sent by hand.

## 3. Users and needs
- **Primary users:** dhabas, restaurants, the campus mess and vendors.
- **Lower priority in v1:** hotels and app-first households (those who mostly order vegetables through quick-commerce apps). They can still use the app, but they don't drive the v1 scope.

> This priority order comes from **SYNTHETIC practice interviews** (`docs/00_discovery/00_SYNTHETIC_interview_synthesis_v1.md`, decision #14), not real users. Confirm it with real interviews before treating it as final.

| Persona | Need | What PJ01 shows |
| --- | --- | --- |
| **Gurpreet, dhaba / restaurant owner** (primary) | "Should I buy 2 weeks of onion today or wait?" | Weekly mandi forecast in Rs/kg, range, rise / fall signal |
| **Campus mess purchase manager** (primary) | Plan the weekly purchase budget | 4-week outlook for all three vegetables |
| **Vendor / trader** (primary) | Next few days | 7-day mandi forecast |
| **Household (Neha, family of 5)** | "Is this a good week to buy a 10 kg bag?" | Shop price forecast in Rs/kg |
| **Student** | Mostly curiosity / mess feedback | Same as household |
| **Hotel purchase manager** (lower priority) | Plan the weekly purchase budget | Same as campus mess |
| **App-first household** (lower priority) | Orders when needed; rarely plans around price | Same as household |

## 4. Scope: features (MoSCoW)
| ID | Feature | Priority |
| --- | --- | --- |
| F1 | Weekly forecast, 1–4 weeks, three vegetables, with 80% range | Must |
| F2 | Daily forecast, next 7 days, with range and "mandi usually closed" flag | Must |
| F3 | Mandi price view (Rs/kg) and shop price view (Rs/kg) | Must |
| F4 | Rise / fall / steady signal in plain words | Must |
| F5 | Accuracy panel (backtest error and direction hit rate per method) | Must |
| F6 | Weekly WhatsApp message text generated automatically, in the order onion, potato, tomato; tomato framed for menu planning (decision #15) | Must |
| F7 | Clear banner whenever data is synthetic | Must |
| F8 | Weekly automatic refresh (GitHub Actions) | Should |
| F9 | Anonymous usage tracking (Mixpanel) and feedback form link | Should |
| F10 | "How much you might save by timing" estimate | Could (v1.1) |
| F11 | Quick-commerce "buy now" deep link | Won't (v1) |

## 5. Functional requirements
- **Data:** import Agmarknet / CEDA CSVs and data.gov.in API records; import Consumer Affairs retail prices; clean per the rules in `src/mandi_forecaster/data_clean.py`.
- **Forecasting:** for each vegetable and view, backtest five methods (naive, seasonal naive, ETS, gradient boosting, ensemble), choose the lowest average error, and refit on all data.
- **Range:** from the chosen method's past errors at each horizon (80%).
- **Retail conversion:** retail Rs/kg = mandi Rs/kg × the median retail/mandi ratio over the last 8 weeks; if retail data is missing, use the configured markup and label it "estimate".
- **App:** vegetable selector, audience selector (household / business), view selector (7 days / 4 weeks), three headline numbers, signal, chart, table, accuracy panel, about and feedback section.

## 6. Non-functional requirements
| Area | Requirement |
| --- | --- |
| Cost | Rs 0 per month (free tiers only) |
| Speed | App loads in under 3 seconds on a 4G phone; pipeline finishes in under 10 minutes on GitHub Actions |
| Freshness | Forecasts at most 7 days old; the app shows "last updated" |
| Reliability | If a refresh fails, the app keeps showing the last good forecast with its date |
| Privacy | No personal data in the app; analytics anonymous; phone numbers for WhatsApp kept only in the WhatsApp Business app with consent; follow India's DPDP Act principles (consent, purpose limitation, deletion on request) |
| Accessibility | Readable on a 360 px wide phone; plain English; numbers in Rs/kg |
| Honesty | Synthetic data always labelled; accuracy always visible; "not financial advice" note |

## 7. Success metrics
**North Star:** number of users who say a forecast changed when or how much they bought (asked weekly in the beta).

| Metric | Target for the beta | Measured by |
| --- | --- | --- |
| Weekly forecast error (MAPE, 1–4 weeks, real data) | At least 10% lower than seasonal naive, per vegetable | Backtest (Phase 5 / 6) |
| Direction hit rate (weekly) | ≥ 60% | Backtest |
| Activated users (opened the app or replied to the alert at least once) | 40 of 100 invited | Mixpanel + WhatsApp |
| Week-2 return | ≥ 30% of activated | Mixpanel |
| "Very disappointed" if PJ01 disappeared (Sean Ellis test) | ≥ 40% of survey respondents | Day-21 survey |

## 8. Assumptions and dependencies
- Amritsar mandis report enough onion, potato and tomato prices (to verify, task 0.8).
- A retail price source for Amritsar exists or a measured markup is available (tasks 0.9, 0.10).
- Streamlit Community Cloud, GitHub Actions and data.gov.in stay free for this usage.

## 9. Release plan
v0.1 (built on synthetic data) → v0.2 real data and backtest → v0.3 deployed with 5 UAT users → v1.0 beta with up to 100 users → decision memo.

## 10. Open questions
See `docs/00_discovery/00_project_decisions_v1.md`, "Open questions".
