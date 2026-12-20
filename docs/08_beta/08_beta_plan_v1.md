# 08 Beta plan: up to 100 users, 4 weeks (v1)

**Goal:** learn whether Amritsar buyers use the forecast and whether it changes when or how much they buy (North Star). **Start:** after the Phase 7 release checklist is complete. **Length:** 4 weeks.

## Practice first (now)
Until the real beta runs, rehearse with the synthetic data:
```
python scripts/analyse_beta.py docs/08_beta/08_SYNTHETIC_beta_responses_v1.csv
```
This writes `08_beta_report_SYNTHETIC_v1.md`. Use it to practise the analysis and the decision memo. **Never** quote its numbers as results (decision #13).

## Recruitment: invite about 120 people to get about 100 who join
| Segment | Invite | Where (decision #9) |
| --- | --- | --- |
| Restaurants and dhabas first; hotels only if places remain (lower priority, decision #14) | 40 | In-person visits around Amritsar; IIM Amritsar contacts |
| Campus mess and hostel purchasers | 5 | IIM Amritsar mess committee |
| Households and families | 40 | Batchmates' families, friends, referrals |
| Students | 20 | IIM Amritsar batch groups |
| Traders and vendors | 15 | Mandi visits |

At sign-up: get consent (privacy notice), ask them to **save the WhatsApp number** (otherwise broadcasts don't arrive), add them to the broadcast list, and note their segment in the private roster (on your phone, not in the repo).

## Weekly rhythm (about 30 minutes a week during the beta)
| Day | Action |
| --- | --- |
| Monday 09:30 | Check the weekly refresh ran; send the WhatsApp broadcast |
| Wednesday | Glance at Mixpanel: opens, views by vegetable |
| Sunday | Log notable replies and feedback in `08_feedback_log_v1.csv` |

## Measurement
- **Mixpanel** (anonymous): `app_opened`, `forecast_viewed` (vegetable, audience, view). See `08_tracking_plan_v1.csv`.
- **WhatsApp:** replies, STOP requests, forwards people mention.
- **Surveys:** short check at day 7 and full survey at day 21 (`08_survey_v1.md`).
- **Interviews:** 8–10 people at the end: the 4 most active, 4 who dropped off, 2 mixed.

## Success criteria (from the PRD)
Activated ≥ 40 · week-2 return ≥ 30% of activated · "very disappointed" ≥ 40% · North Star tracked.

## End of beta
Export the survey responses to `08_beta_responses_v1.csv` (same columns as the synthetic file), run `scripts/analyse_beta.py` on it, write the real report, then move to the Phase 9 decision memo.
