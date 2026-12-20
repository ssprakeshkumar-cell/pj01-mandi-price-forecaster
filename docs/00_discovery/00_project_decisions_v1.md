# PJ01 Mandi Price Forecaster: project decisions log

Every scope decision for PJ01, who made it, and why. Add new rows at the bottom; never delete old ones (mark them "Replaced by #n").

Decisions 1–12 were made by Rakesh on 20 Dec 2026 at project kickoff.

| # | Decision | Choice | Reason / implication |
| --- | --- | --- | --- |
| 1 | Main user | Restaurants, dhabas and hotels (bulk buyers) | Buy onion, potato and tomato every few days in kg-to-quintal lots, so timing a purchase saves real money |
| 2 | Secondary users | Households and families, students (hostels, mess), wholesale traders / arhtiyas, small retailers / sabzi vendors | Households and students need retail prices, not mandi prices (see #8) |
| 3 | Objectives (all four) | Learn the full build cycle; test a startup idea; real product with real users; placement portfolio | Every phase produces a document worth showing in an interview |
| 4 | Quick-commerce link (Zepto, Blinkit) | Not in v1; revisit after the beta | As far as we know, neither offers a public ordering API, and their app prices are retail prices set by them, not mandi prices |
| 5 | MVP scope | Onion, potato and tomato; Amritsar district | The three most-bought vegetables; about 3x the data work of one crop |
| 6 | Channels | Web app link + weekly WhatsApp alert | Web app via Streamlit Community Cloud (free). WhatsApp: the pipeline writes the message; Rakesh sends it through a free WhatsApp Business app broadcast list (manual, no paid API) |
| 7 | Language | English only in v1 | Hindi / Punjabi revisited after the beta |
| 8 | What households see | "Real price at purchase time", meaning the retail price | Source: Department of Consumer Affairs daily retail prices if Amritsar is a reporting centre (to verify, task 0.9); otherwise estimated from the mandi price using a markup measured by shop price checks |
| 9 | Beta testers | Restaurants and dhabas Rakesh can visit; batchmates, families and the campus mess; individual users | Recruitment plan in Phase 8 |
| 10 | Forecast outputs | Daily price for the next 7 days, plus weekly price for the next 1–4 weeks with a likely range | Daily mandi prices are noisy, so the 7-day forecast carries wider ranges; accuracy is reported separately for each |
| 11 | Budget | Rs 0: free tiers only | Streamlit Community Cloud, GitHub, data.gov.in / Agmarknet / CEDA data, Google Forms, Mixpanel free plan, WhatsApp Business app (free) |
| 12 | Time available | 1–2 hours per week | The code base is pre-built, so Rakesh's hours go to interviews, data downloads, review, deployment and the beta. Realistic pace: about 12–16 calendar weeks to a live beta |
| 13 | Beta date and 100-user responses | No fixed date. A synthetic sheet of 100 hypothetical user responses is generated for practice | `docs/08_beta/08_SYNTHETIC_beta_responses_v1.csv` is simulated data for building the analysis and dashboards only. It must never be presented as real users in the case study, resume or interviews. Real beta numbers replace it when the beta runs |

## Open questions (answer as the project reaches each phase)

| Phase | Question | Why it matters |
| --- | --- | --- |
| 0 | Do restaurants actually change *when* they buy based on price, or do they buy on a fixed schedule from one supplier? | If schedules are fixed, a forecast has little value for them; the product should then target quantity (buy extra now) rather than timing |
| 0 | Where do dhabas buy: the mandi directly, a commission agent, or a vendor who delivers? | Decides which price (mandi or delivered) the forecast should show |
| 0 | Is Amritsar a Department of Consumer Affairs retail price centre? | Decides the household price source (#8) |
| 1 | What forecast error would users still find useful (±5%? ±10%?) | Sets the model accuracy target in the PRD |
| 2 | Do users want kg prices or quintal prices? | Restaurants likely kg; traders quintal |
| 3 | Is the Lasalgaon price a useful early signal for Amritsar onion prices? | Tested in Phase 5 analysis; kept only if it improves backtest accuracy |
| 7 | Which WhatsApp number sends the weekly alert? | Use a separate WhatsApp Business number, not a personal one |
| 8 | What counts as an "active" user for a weekly alert product? | Defines the beta success metric |
