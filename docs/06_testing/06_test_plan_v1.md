# 06 Test plan (v1)

Exit gate (SOP Phase 6): zero Critical / High bugs open; UAT passed by 3–5 target users.

## What is tested, and how
| Layer | What | How | When |
| --- | --- | --- | --- |
| Unit | Date parsing, column mapping, cleaning rules, gap filling, each model, backtest scoring, ranges | `pytest` (`tests/`) | Every commit (CI) |
| Leakage | No model can see prices after its origin | `test_no_model_can_see_the_future` | Every commit |
| Integration | Full pipeline on sample data → valid outputs | `test_pipeline_runs_on_sample` | Every commit |
| App | Every vegetable × audience × view renders without errors | Streamlit AppTest script (`06_test_report_v1.md`) + manual phone check | Before each release |
| Data quality | Real-data coverage, outliers dropped, observed share | `run_meta.json` review | Every real-data run |
| Accuracy | PRD targets vs seasonal naive; range coverage | `02_model_comparison.ipynb` | Sprint S3, then monthly |
| Devices | Low-end Android (Chrome), iPhone (Safari), laptop (Chrome / Edge), 360 px width | Manual | Before beta |
| UAT | 3–5 target users complete real tasks | Usability tasks T1–T5 (`02_usability_test_plan_v1.md`) on the live link | Phase 6 exit |
| Security / privacy | No secrets in the repo; no personal data in the app or analytics | `git log -p` grep for keys; GitHub secret scanning; review analytics payload | Before going public |

## Severity scale
| Severity | Example | Rule |
| --- | --- | --- |
| Critical | App down; synthetic data shown without the DEMO label; leakage test fails | Fix before any release |
| High | Wrong unit (quintal shown as kg); range missing; wrong vegetable shown | Fix before beta |
| Medium | Confusing wording; slow load (>3 s) | Fix during beta |
| Low | Cosmetic | Backlog |

## Bug log
Log bugs as GitHub Issues with labels `bug` + `critical` / `high` / `medium` / `low`. Close each with the commit that fixed it.
