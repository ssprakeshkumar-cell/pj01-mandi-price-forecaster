# Changelog

All notable changes to PJ01. Format: newest first; versions follow semantic versioning (MAJOR.MINOR.PATCH).

## [Unreleased]
### Added
- App theme from the design tokens (`.streamlit/config.toml`).
- "Fair price this week" range in the app's restaurant view (US13).

### Changed
- App layout for 360 px phones: headline numbers side by side, 44 px tap targets, likely ranges always visible; price rises are red and falls are green.
- WhatsApp message lists onion, potato, then tomato, with a menu-planning note for tomato.
- WhatsApp message and the app's business view say the vendor's rate is likely to move the same way.
- Requirements: primary users narrowed, user story US13 and decisions #14–#17 added. All come from SYNTHETIC practice interviews.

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
