# PJ01 Mandi Price Forecaster

**Know when onion, potato and tomato prices in Amritsar are likely to rise or fall: next 7 days and next 4 weeks, with a likely price range.**

Live app: *(add Streamlit link after Phase 7)* · WhatsApp weekly alert: *(add join instructions after Phase 8)*

> **Status:** v0.1, built and tested on SYNTHETIC sample data. Real Agmarknet data, deployment and the beta are next (see `PJ01_TRACKER.md`).

## Problem
Restaurants, dhabas and households in Amritsar buy onion, potato and tomato every week, but prices swing sharply with harvest seasons, weather and government export decisions. Buyers have today's price (Agmarknet, apps) but no view of where it is heading, so they cannot time bulk purchases.

## Solution
- **Daily forecast** for the next 7 days and **weekly forecast** for the next 1–4 weeks, each with an 80% likely range.
- **Two price views:** mandi price (restaurants, traders) and shop price (households, students).
- **Plain-language signal:** "likely to rise / fall / stay the same".
- **Accuracy shown openly:** every forecast method is backtested on past data, and the error is displayed in the app.
- **Weekly WhatsApp alert** text generated automatically.

## How it works
```mermaid
flowchart LR
  A[Agmarknet / CEDA CSVs<br>data.gov.in API] --> B[Clean & combine<br>daily + weekly series]
  R[Consumer Affairs<br>retail prices] --> E
  B --> C[Backtest 5 methods<br>pick the most accurate]
  C --> D[Forecast + 80% range]
  D --> E[Mandi → retail<br>price conversion]
  E --> F[outputs/*.csv]
  F --> G[Streamlit web app]
  F --> H[WhatsApp message text]
```

| Method | Idea |
| --- | --- |
| Naive | Next price = today's price (the floor to beat) |
| Seasonal naive | Last year's price at the same time, adjusted to today's level |
| ETS | Exponential smoothing with damped trend and yearly season |
| Gradient boosting | Learns from recent prices, season, calendar and the Lasalgaon (Nashik) onion price |
| Ensemble | Average of ETS and gradient boosting |

## Tech stack (and why)
Python + pandas (data) · statsmodels + scikit-learn (models; no paid services) · Streamlit (web app in pure Python, free hosting) · GitHub Actions (weekly automatic refresh, tests on every change) · Mixpanel free plan (anonymous usage). Total cost: Rs 0.

## Run locally (Windows, Anaconda)
```bash
conda env create -f environment.yml    # once
conda activate pj01
pip install -e .                       # once: makes the package importable
python scripts/make_synthetic_data.py  # once: demo data
python -m mandi_forecaster.pipeline --sample
streamlit run app/streamlit_app.py
python -m pytest -q
```
Real data steps: `docs/04_setup/04_setup_guide_v1.md`.

## Project documents (one folder per phase)
| Phase | Folder | Key files |
| --- | --- | --- |
| 0 Discovery | `docs/00_discovery` | decisions log, problem statement, desk research, interview guide, competitors, lean canvas |
| 1 Requirements | `docs/01_requirements` | PRD, user stories, risks |
| 2 Design | `docs/02_design` | user flows, wireframe, design tokens, usability test plan |
| 3 Architecture | `docs/03_architecture` | architecture, ADRs, data schema and dictionary |
| 4 Setup | `docs/04_setup` | step-by-step setup and real-data guide |
| 5 Development | `docs/05_development` | sprint plan, model card |
| 6 Testing | `docs/06_testing` | test plan, test cases, test report |
| 7 Release | `docs/07_release` | release checklist, deploy guide, privacy notice |
| 8 Beta | `docs/08_beta` | beta plan, tracking plan, survey, messages, synthetic practice responses |
| 9 Decision | `docs/09_decision` | decision memo, case study, runbook, retrospective |

## Results
*(Fill after the real-data backtest and the beta. Synthetic-data results are not results.)*

## Data sources
- Agmarknet (Ministry of Agriculture & Farmers Welfare) daily mandi prices, via the Agmarknet portal, data.gov.in (Open Government Data licence, India) and the CEDA Ashoka Agmarknet tool
- Department of Consumer Affairs, Price Monitoring System: daily retail prices

## License
MIT. See `LICENSE`.
