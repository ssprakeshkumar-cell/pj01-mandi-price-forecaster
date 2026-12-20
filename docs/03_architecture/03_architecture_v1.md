# 03 Architecture (v1)

PJ01 is a **batch forecasting pipeline plus a read-only web app**. Nothing runs on user requests except reading pre-computed CSV files, which keeps it free, fast and hard to break.

## Overview
```mermaid
flowchart TB
  subgraph Sources
    A1[Agmarknet portal / CEDA<br>historical CSV downloads]
    A2[data.gov.in API<br>weekly top-up]
    A3[Consumer Affairs PMS<br>retail prices CSV]
  end
  subgraph Repo["GitHub repo (single source of truth)"]
    R1[data/raw/*.csv]
    R2[config/settings.toml]
    P[src/mandi_forecaster<br>pipeline]
    O[outputs/*.csv, run_meta.json,<br>whatsapp_message.txt]
  end
  subgraph Automation
    GA[GitHub Actions<br>weekly_forecast.yml, Mon 09:00 IST]
    CI[GitHub Actions<br>ci.yml: tests on every push]
  end
  subgraph Users
    S[Streamlit Community Cloud<br>app/streamlit_app.py]
    W[WhatsApp Business app<br>manual broadcast]
    M[Mixpanel free plan<br>anonymous events]
  end
  A1 --> R1
  A3 --> R1
  A2 --> GA --> P
  R1 --> P
  R2 --> P
  P --> O
  GA -->|commit| O
  O -->|auto redeploy| S
  O --> W
  S --> M
```

## Pipeline stages
| Stage | Module | Input → output |
| --- | --- | --- |
| Fetch | `data_fetch.py` | CSVs / API → standard columns |
| Clean | `data_clean.py` | raw rows → clean rows + cleaning report |
| Series | `data_clean.build_series` | clean rows → daily and weekly series with `observed` flags |
| Features | `features.py` | series → lags, rolling stats, season, calendar, Lasalgaon signal |
| Models | `models.py` | history → point forecasts (5 methods) |
| Backtest | `backtest.py` | rolling origins → errors, accuracy table, ranges |
| Forecast | `forecast.py` | best method → final forecasts + ranges + retail conversion |
| Publish | `pipeline.py`, `whatsapp.py` | → `outputs/` files and message text |

## Why this shape
- **Batch, not live:** prices change daily and forecasts weekly, so live computation adds cost and risk for no benefit.
- **Files, not a database:** fewer than 100,000 rows; CSV in Git is free, versioned and readable. A database (Supabase) becomes worthwhile only with user accounts or many markets (ADR-002).
- **One repo:** code, data, outputs and docs together. Streamlit Cloud deploys straight from it.

## Security and privacy
- No user accounts; no personal data stored by the app.
- Secrets: data.gov.in key in GitHub Actions secrets and local `.env`; Mixpanel token in Streamlit secrets.
- WhatsApp numbers live only in the WhatsApp Business app on the owner's phone, collected with consent.
- Dependencies pinned to minimum versions; GitHub Dependabot alerts on.

## Monthly running cost
| Item | 100 users | 10,000 users |
| --- | --- | --- |
| Streamlit Community Cloud | Rs 0 | Rs 0 while within community limits; otherwise a paid host (rough estimate, price it when needed) |
| GitHub + Actions (public repo) | Rs 0 | Rs 0 |
| Data (Agmarknet, data.gov.in, Consumer Affairs) | Rs 0 | Rs 0 |
| WhatsApp | Rs 0 (manual broadcast) | Paid WhatsApp Business API needed: per-message charges apply (estimate when relevant) |
| Mixpanel | Rs 0 (free plan) | Rs 0 up to the free plan's event limit |

At 10,000 users the binding constraint is WhatsApp delivery, not computing.
