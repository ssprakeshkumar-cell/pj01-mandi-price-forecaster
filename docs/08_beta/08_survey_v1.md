# 08 Beta surveys (Google Forms, free)

Build these two forms in Google Forms. Column names in brackets match `08_SYNTHETIC_beta_responses_v1.csv`, so the real export runs through `scripts/analyse_beta.py` unchanged. Rename the exported columns to these names.

## Day-7 check (2 questions, 30 seconds)
1. Did you look at the price outlook this week? (Yes / No)
2. Did it change when or how much you bought any vegetable? (Yes / No / Not sure) `[changed_purchase_timing]`

## Day-21 survey (10 questions, 2 minutes)
1. You are a… (Restaurant / dhaba · Hotel · Mess · Household · Student · Trader / vendor) `[segment]`
2. How did you mostly see the forecasts? (WhatsApp · Web app · Both) `[channel]`
3. Which vegetable did you look at most? `[most_viewed]`
4. Which view helps more? (Next 7 days · Next 4 weeks) `[view_preferred]`
5. Did a forecast change when or how much you bought? (Yes / No) `[changed_purchase_timing]`
6. If yes, roughly how much did that save you in a month? (Rs) `[est_monthly_saving_rs]`
7. How satisfied are you? (1–5) `[satisfaction_1_5]` · How much do you trust the forecasts? (1–5) `[trust_1_5]`
8. How likely are you to recommend this to a friend or another business? (0–10) `[nps_0_10]`
9. How would you feel if you could no longer use it? (Very disappointed · Somewhat disappointed · Not disappointed) `[sean_ellis]`
10. Would you pay for it? (Rs 0 · 19 · 49 · 99 · 199 · 499 per month) `[willingness_to_pay_rs_month]` · What one thing should we add? `[top_request]` · Any comment? `[comment]`

The activity columns (`activated`, `active_week1`–`4`, `active_weeks`, `app_sessions`) come from Mixpanel and WhatsApp replies, joined by a short code you give each tester (for example, the last 4 digits of their number, kept only on your phone).
