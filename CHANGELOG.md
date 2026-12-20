# Changelog

All notable changes to PJ01. Format: newest first; versions follow semantic versioning (MAJOR.MINOR.PATCH).

## [0.1.0] - 2026-12-20
### Added
- Project documents for phases 0–9 (`docs/`).
- Data import for Agmarknet / CEDA CSVs and the data.gov.in API; Consumer Affairs retail price import.
- Cleaning rules (date formats, invalid prices, duplicates, past-only outlier filter, gap filling with flags).
- Daily (7-day) and weekly (4-week) forecasts for onion, potato and tomato; five methods with rolling-origin backtest and automatic selection; 80% ranges from past errors; mandi-to-retail conversion.
- Streamlit app with household / business views and an accuracy panel.
- Weekly WhatsApp message generator; anonymous Mixpanel events (off unless a token is set).
- Test suite (25 tests, including a future-leakage test); GitHub Actions CI and weekly forecast workflow.
- Synthetic sample data and synthetic beta responses for practice, clearly labelled.
