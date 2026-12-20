# CLAUDE.md: PJ01 Mandi Price Forecaster

Claude Code reads this file at the start of every session in this repo. Keep it short and current.

## What this project is
Daily (next 7 days) and weekly (next 1–4 weeks) price forecasts for onion, potato and tomato in Amritsar
mandis, with a likely price range. Main users: dhabas, restaurants, the campus mess and vendors
(provisional, decision #14: from SYNTHETIC practice interviews). Secondary: households, students. Lower priority:
hotels and app-first households. Households see shop (retail) prices; businesses see mandi prices. Channels: Streamlit web app
plus a weekly WhatsApp message (sent by hand from a WhatsApp Business broadcast list). Budget: Rs 0.

## How to run (Windows, Anaconda)
- Environment: `conda activate pj01` (create once with `conda env create -f environment.yml`)
- Demo on synthetic data: `python -m mandi_forecaster.pipeline --sample`  (run from the repo root; `pip install -e .` once)
- Real data: put Agmarknet / CEDA CSVs in `data/raw/`, then `python -m mandi_forecaster.pipeline`
- Tests: `python -m pytest -q`  (must pass before every commit)
- App: `streamlit run app/streamlit_app.py`

## Code map
- `config/settings.toml`: every tunable value (commodities, markets, horizons, backtest sizes). Change settings here, not in code.
- `src/mandi_forecaster/`: data_fetch → data_clean → features → models → backtest → forecast → pipeline; whatsapp, analytics
- `app/streamlit_app.py`: reads `outputs/` and the design tokens only; never runs models
- `.streamlit/config.toml`: app theme; must match `docs/02_design/02_design_tokens_v1.json` (the source of truth)
- `docs/00_…09_…`: one folder per SDLC phase (see MASTER DEV SOP)

## Rules
- Never let a model see data after its forecast origin. `tests/test_models.py::test_no_model_can_see_the_future` guards this; keep it passing.
- Score accuracy only on observed (reported) prices, never on filled gaps.
- Anything built from `data/sample/SYNTHETIC_*` must be labelled synthetic in the app, messages and documents.
- `docs/08_beta/08_SYNTHETIC_beta_responses_v1.csv` is simulated; never describe it as real users.
- No secrets in code or commits: keys live in `.env` (local) or GitHub / Streamlit secrets.
- Branch from `main`, one pull request per task, commit messages in Conventional Commits style (`feat:`, `fix:`, `docs:`).
- Explain each command in one line before running it (the owner is learning).
