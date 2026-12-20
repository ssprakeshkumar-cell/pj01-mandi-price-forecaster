# 07 Release checklist (v1.0 beta)

Version: **1.0.0** (semantic versioning: MAJOR.MINOR.PATCH). Tick every box before sending the beta invite.

## Product
- [ ] Real data in use; DEMO banner gone; `run_meta.json` → `data_mode: REAL`
- [ ] Real-data accuracy reviewed; model card "Real-data results" filled
- [ ] Accuracy panel numbers match `backtest_metrics.csv`
- [ ] Household view says "estimate" if retail is not measured
- [ ] Top 3 usability issues from Phase 2 fixed

## Quality
- [ ] `pytest` green locally and in CI
- [ ] TC18–TC26 done (`06_test_cases_v1.csv`); no Critical / High bugs open
- [ ] App opens in under 3 seconds on a 4G phone
- [ ] UAT: 3–5 target users completed tasks T1–T5

## Operations
- [ ] App deployed; link in `settings.toml` → `app_url`
- [ ] Weekly workflow ran successfully once by hand
- [ ] WhatsApp Business number, profile and broadcast list ready
- [ ] Mixpanel project created; token in Streamlit secrets; a test event seen in Mixpanel
- [ ] Feedback form created; link in `settings.toml` → `feedback_form_url`

## Legal and trust
- [ ] Privacy notice (`07_privacy_notice_v1.md`) linked from the feedback form and pinned in the WhatsApp profile
- [ ] Data sources credited in the app's About section
- [ ] "Forecasts can be wrong, not financial advice" visible

## Release
- [ ] `CHANGELOG.md` → add `[1.0.0]` with date
- [ ] Git tag: `git tag v1.0.0` then `git push --tags`
- [ ] GitHub Release created with notes
- [ ] Production smoke test: open the link → every vegetable → both views → both audiences → feedback button
