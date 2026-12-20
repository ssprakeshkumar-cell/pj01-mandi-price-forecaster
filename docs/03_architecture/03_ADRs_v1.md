# 03 Architecture Decision Records (v1)

Each ADR records one significant choice: context, options, decision, consequences. Never edit an accepted ADR; supersede it with a new one.

## ADR-001: Python + Streamlit for the whole product
- **Context:** solo builder, 1–2 hours a week, Rs 0, data and ML at the core.
- **Options:** (a) Next.js front end + Python API; (b) Streamlit app in Python; (c) static site + JavaScript charts.
- **Decision:** (b) Streamlit.
- **Consequences:** one language, free hosting on Streamlit Community Cloud, fast to build. Less control over look and mobile layout than Next.js; revisit if users ask for a richer app.

## ADR-002: CSV files in Git instead of a database
- **Context:** fewer than 100k rows; weekly updates; no user accounts.
- **Options:** (a) Supabase Postgres; (b) SQLite file; (c) CSV files in the repo.
- **Decision:** (c) CSV. `03_data_schema_v1.sql` documents the tables, so moving to SQLite or Supabase later is mechanical.
- **Consequences:** free, versioned, transparent. Repo size must be watched (`scripts/trim_raw.py` keeps only needed rows).

## ADR-003: Five methods, chosen by rolling backtest per vegetable and view
- **Context:** we don't know in advance which method suits Amritsar data; honesty matters more than sophistication.
- **Decision:** naive, seasonal naive, ETS, gradient boosting and ensemble; pick the lowest average MAPE in a rolling-origin backtest; ties go to the simpler method.
- **Consequences:** the app can show a track record; the choice can differ by vegetable and refreshes every run. Prophet and LightGBM were left out to keep installs simple on Windows and Streamlit Cloud; add them only if they win a backtest.

## ADR-004: Prediction ranges from empirical backtest errors
- **Decision:** the 80% range = forecast × quantiles of past log errors at the same horizon.
- **Consequences:** ranges reflect real-world misses, including shocks in the test window; no distribution assumptions. Ranges widen automatically after volatile periods.

## ADR-005: Python 3.12 in a dedicated conda environment
- **Context:** the laptop has Anaconda Python 3.14 in `base`; cloud services support 3.12 fully.
- **Decision:** `environment.yml` creates `pj01` with Python 3.12.
- **Consequences:** the same version locally, in CI and on Streamlit Cloud; `base` stays clean.

## ADR-006: WhatsApp by manual broadcast in v1
- **Context:** Rs 0 budget; the WhatsApp Business API charges for business-initiated messages.
- **Decision:** the pipeline writes the message; the owner sends it through a WhatsApp Business app broadcast list.
- **Consequences:** about 5 minutes a week of manual work; recipients must save the number. Move to the API only if the beta shows demand.

## ADR-007: Lasalgaon onion price as an optional lead feature
- **Context:** Punjab imports onion; benchmark-market prices may move first.
- **Decision:** include Lasalgaon features in gradient boosting when data exists; keep them only if the real-data backtest improves.
- **Consequences:** a measurable, explainable hypothesis, which makes good interview material either way.
