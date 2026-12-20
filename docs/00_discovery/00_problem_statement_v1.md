# 00 Problem statement: PJ01 Mandi Price Forecaster (v1, 20 Dec 2026)

Status: **hypothesis**. It becomes a validated problem only after the 10+ interviews in `00_interviews_log_v1.csv`.

## The problem in one line
Restaurants, dhabas and households in Amritsar struggle to decide **when and how much** onion, potato and tomato to buy because prices swing sharply week to week and nobody tells them where prices are heading. A badly timed purchase raises food costs for a business and grocery bills for a family.

## Who has the problem

| Segment | Role in PJ01 | What they buy | Price they pay | Hypothesis to test |
| --- | --- | --- | --- | --- |
| Restaurants, dhabas, hotels | **Primary** | 20–200 kg a week of each vegetable (estimate, to verify) | Mandi price, or a vendor's delivered price | They can shift purchases by a few days and store onion and potato for 1–3 weeks, so a reliable 1–4 week view saves money |
| Households, families | Secondary | 2–10 kg a week | Shop / app retail price | They mostly want to know "is now a good time to buy a larger bag?" |
| Students, hostel mess | Secondary | Mess buys in bulk; students eat out | Mess: mandi / vendor price | The mess purchaser behaves like a small restaurant |
| Wholesale traders, arhtiyas | Secondary | Tonnes | Mandi price | They already have informal market knowledge; may value a second opinion or not at all |
| Small retailers, sabzi vendors | Secondary | 50–500 kg a week | Mandi price | Buy daily; may care more about the 7-day view |

## Why it happens (desk research, sources in `00_desk_research_v1.md`)
- Onion has three harvests (kharif, late kharif, rabi); prices usually climb in the lean months of September to December, when stored rabi stock runs out.
- Government actions such as export duties, export bans and buffer-stock releases move prices suddenly.
- Punjab is mainly a consuming state for onion, so Amritsar prices depend on supply from distant producing regions such as Nashik (Maharashtra).
- Price data exists (Agmarknet, Consumer Affairs, apps) but shows **today and the past**, not the likely future.

## Current workarounds (to verify in interviews)
- Ask the regular vendor or arhtiya, or rely on gut feel.
- Buy the same quantity on a fixed schedule regardless of price.
- Check today's price in an app (for example NaPanta) or Agmarknet.

## Value proposition (draft)
For Amritsar restaurants and households who buy vegetables every week, PJ01 is a free price outlook that shows whether onion, potato and tomato prices are likely to rise or fall over the next 7 days and 4 weeks, with an honest range and a track record, so they can buy at better times. Unlike price apps that only show today's rate, it shows where the price is heading and how often it has been right.

## Hypotheses this project must test

| # | Hypothesis | Test | Pass mark |
| --- | --- | --- | --- |
| H1 | Price swings are a real, frequent pain for restaurants and households | Interviews: pain score 1–5 | Average ≥ 3.5 among at least 6 restaurant / dhaba interviews |
| H2 | Buyers can and would change timing or quantity if they trusted a forecast | Interviews: "When did you last buy extra because you expected a price rise?" | At least 4 of 10 describe a real past instance |
| H3 | Forecasts can beat simple rules on Amritsar data | Real-data backtest (Phase 5) | Best method error at least 10% lower than seasonal naive on 1–4 week weekly forecasts |
| H4 | Users come back without being pushed | Beta (Phase 8) | ≥ 30% of activated users return in week 2 |

## Kill / pivot criteria (Phase 0 gate)
- If fewer than 4 of 10 interviewees feel the pain strongly (score ≥ 4), pivot the segment (for example to vendors or the mess) before building further.
- If restaurants buy only through a fixed-price contract with one vendor, pivot to the vendor or household segment.
- If Amritsar mandi data turns out to have large gaps (under 60% of weeks reported over 3 years), switch to a nearby mandi with better data (Jalandhar, Ludhiana) or the Consumer Affairs Amritsar series.

## Phase 0 exit gate
Problem statement confirmed or revised · 10+ interviews logged · competitor scan done · data availability checked (tasks 0.8, 0.9) · go / pivot decision written in `00_project_decisions_v1.md`.
