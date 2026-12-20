# PJ01 tracker: Mandi Price Forecaster

Project-level tracker (kept here, not in the MASTER DEV SOP). Overall progress = Σ weight × phase completion. Completion: 0% not started · 50% in progress · 100% gate passed. "Done (practice, synthetic)" means the phase was rehearsed with SYNTHETIC interviews; its real exit gate is still open, so it stays at 50%.

**Start:** 20 Dec 2026 · **Pace:** 1–2 h/week · **Work drafted: 42.5%** · **Gates passed: 10%** (Phase 3 only)

| # | Phase | Weight | Completion | Status | Built so far | What you still need to do (exit gate) |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | Discovery | 5 | 50% | Done (practice, synthetic) | Decisions log, problem statement, desk research, interview guide, interview log template, competitors, lean canvas, 10 SYNTHETIC practice interviews and synthesis | Run 10+ real interviews; tasks 0.8–0.10; write the go / pivot decision |
| 1 | Requirements | 10 | 50% | Done (practice, synthetic) | PRD, 13 user stories, risk register; practice adjustments A1–A4 applied | Freeze the PRD after real interviews (accuracy tolerance, units) |
| 2 | Design | 10 | 50% | In progress | User flows, wireframe, design tokens, usability test plan; app theme and 360 px layout | Usability test with 5 people; fix the top 3 issues |
| 3 | Architecture | 10 | 100% | Done | Architecture, 7 ADRs, schema, data dictionary | — (revisit only if ADR-002 conditions change) |
| 4 | Setup | 5 | 50% | In progress | Repo files, CLAUDE.md, environment.yml, CI, setup guide | Setup guide parts A–C on your laptop; first push to GitHub |
| 5 | Development | 25 | 50% | In progress | Full pipeline, 5 methods, backtest, app, WhatsApp, analytics, notebooks, model card | Real data (sprints S1–S4); fill the model card's real results |
| 6 | Testing | 10 | 50% | In progress | 30 automated tests, 26 test cases, test report | TC18–TC26; UAT |
| 7 | Release | 10 | 0% | Not started | Deploy guide, release checklist, privacy notice, weekly workflow | Deploy; workflow test; WhatsApp Business setup |
| 8 | Beta | 10 | 0% | Not started | Beta plan, tracking plan, surveys, messages, synthetic practice data + report | Run the real 4-week beta |
| 9 | Decide | 5 | 0% | Not started | Decision memo and case study templates, runbook, retrospective | Write the decision memo and case study with real numbers |

Calculation: 0.05×50 + 0.10×50 + 0.10×50 + 0.10×100 + 0.05×50 + 0.25×50 + 0.10×50 = 2.5 + 5 + 5 + 10 + 2.5 + 12.5 + 5 = **42.5% drafted**. Strictly, only Phase 3 has passed its exit gate (**10%**). Code and documents exist for every phase, but the real-world steps (interviews, real data, users) are still ahead.

## Your next 5 actions (about 2 weeks at 1–2 h/week)
1. Setup guide part A: unzip, open in VS Code, create the GitHub repo, first push.
2. Setup guide parts B–C: conda environment, `pytest`, sample pipeline, open the app.
3. Book 3 restaurant / dhaba interviews this week (interview guide).
4. Download Amritsar onion, potato and tomato history plus Lasalgaon onion (setup guide D1–D2).
5. Check whether Amritsar is a Consumer Affairs retail centre (D3).

## Phase 0 task list
- [ ] 0.1 Problem line reviewed after 3 interviews
- [ ] 0.2 Personas updated with real details
- [x] 0.3 Desk research: onion context and data sources (potato / tomato seasons still to add)
- [ ] 0.4 10 interviews logged (6 business, 2 household / student, 2 trader / vendor)
- [ ] 0.5 Pain points ranked (frequency × severity)
- [ ] 0.6 Lean canvas v2 after interviews
- [ ] 0.7 Kill check passed (≥ 4 of 10 with strong pain)
- [ ] 0.8 Amritsar data coverage checked (reporting days per year per vegetable)
- [ ] 0.9 Consumer Affairs: is Amritsar a retail centre?
- [ ] 0.10 Shop vs mandi price check for 2–3 weeks (markup)
