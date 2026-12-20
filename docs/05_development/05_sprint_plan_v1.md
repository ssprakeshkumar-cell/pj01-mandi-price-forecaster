# 05 Sprint plan (v1)

Most code was built in v0.1 on synthetic data. Remaining development is about **real data, checking and tuning**, planned for 1–2 hours a week. One sprint = 2 weeks (about 3 hours).

| Sprint | Weeks | Goal | Stories / tasks | Done when |
| --- | --- | --- | --- | --- |
| S0 | done | Build v0.1 on synthetic data | US01–US10 built; 25 tests passing | ✅ 20 Dec 2026 |
| S1 | 1–2 | Setup + real data | Setup guide parts A–C; download Amritsar + Lasalgaon history (D1–D2) | Pipeline runs on real data; `run_meta.json` shows coverage |
| S2 | 3–4 | Understand the data | Run `01_eda.ipynb` on real data; write observations; decide markets (Amritsar only, or + Rayya) | EDA observations written; settings updated |
| S3 | 5–6 | Model check | Run `02_model_comparison.ipynb`; check the PRD accuracy targets; check range coverage; keep or drop the Lasalgaon feature | Model card "Real-data results" filled |
| S4 | 7–8 | Retail prices + polish | Retail data or measured markup (tasks 0.9–0.10); fix top usability issues from Phase 2 | Household view uses measured or estimated retail, labelled |
| S5 | 9–10 | Release prep | Phase 6 test plan + Phase 7 deploy | Live link working |

## Daily log format (`05_sprint_log_v1.md`)
```
Date | Phase/step | Done | Next | Blocked by | Hours
```

## Definition of done (every task)
- Tests pass (`python -m pytest -q`).
- No synthetic number presented as real.
- Committed with a Conventional Commit message and pushed.
- Tracker (`PJ01_TRACKER.md`) updated.
