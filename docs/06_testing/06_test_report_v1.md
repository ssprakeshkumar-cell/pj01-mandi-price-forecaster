# 06 Test report (v1, 20 Dec 2026, synthetic data)

**Summary:** all automated tests pass, and the app renders for every vegetable, audience and view. Real-data, device, workflow and UAT tests are still to do (TC18–TC26). **Phase 6 gate: not yet passed** (needs real data and UAT).

## Automated tests
```
python -m pytest -q
25 passed in 14.7s
```
Covers TC01–TC15 (`06_test_cases_v1.csv`), including the future-leakage test for all five methods.

## App smoke test (Streamlit AppTest)
Script run (from the project root):
```python
from streamlit.testing.v1 import AppTest
at = AppTest.from_file("app/streamlit_app.py", default_timeout=60).run()
for veg in ["Onion", "Potato", "Tomato"]:
    at.selectbox[0].set_value(veg).run()
    at.radio[0].set_value("Restaurant / trader").run()
    at.radio[1].set_value("Next 4 weeks").run()
    assert not at.exception
```
Result: no exceptions; DEMO MODE warning shown; metrics and signal rendered for each vegetable (TC16, TC17).

## Full pipeline run (synthetic sample)
- 18,983 raw rows → 14,301 clean rows (4,637 other-market rows; 45 outliers dropped, matching the typos built into the sample).
- Runtime about 3.5 minutes on 2 CPU cores.
- Every forecast has a range; Sunday flagged as "mandi usually closed" in the daily view.

## Issues found and fixed during testing
| # | Issue | Severity | Fix |
| --- | --- | --- | --- |
| 1 | Pipeline crashed building forecast dates | Critical | Corrected the date step calculation in `features.origin_rows` |
| 2 | Daily backtest always started on the same weekday, so the 4-day-ahead forecast always landed on a closed Sunday and got no range | High | Backtest step changed to 5 days; ranges borrow from neighbouring horizons when one has too few errors |
| 3 | The last "week" could contain only 1–2 trading days | Medium | A final week with fewer than 3 trading days is dropped |
| 4 | Deprecated Streamlit option (`use_container_width`) | Low | Replaced with `width="stretch"`; minimum Streamlit version raised to 1.50 |

## Open risks carried forward
- Range coverage below 80% for some methods on synthetic data (model card, limitation 1): re-check on real data (TC25).
