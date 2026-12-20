# 02 Usability test plan (v1)

Goal: 4 of 5 testers complete the core task without help (SOP Phase 2 exit gate).

**Who:** 5 people: 3 restaurant / dhaba / mess buyers, 2 households or students. **Where:** on their own phone, using the deployed demo link (synthetic data is fine for usability, but say so). **Time:** 10 minutes each.

## Tasks (read aloud; don't help)
| # | Task | Success = | Time limit |
|---|---|---|---|
| T1 | "Find what onion will likely cost at the mandi next week." | Reads the next-week value and range for Onion, business view | 60 s |
| T2 | "Is tomato likely to get cheaper or costlier this month?" | States the rise / fall / steady signal correctly | 45 s |
| T3 | "You run a household. What's the expected shop price of potato in 7 days?" | Switches to household + 7 days and reads the value | 60 s |
| T4 | "How much should you trust these numbers?" | Opens the accuracy panel and explains it in their own words | 90 s |
| T5 | "Read this WhatsApp message and tell me what you'd do." | Correctly states the direction and range for one vegetable | 45 s |

## Record for each tester
Task success (Y/N), time, where they hesitated, words they didn't understand, kg or quintal preference, one change they'd make.

## Questions after the tasks
1. What was confusing? 2. What's missing? 3. Would you use this weekly? Why or why not?

## Log
Save results as `02_usability_results_v1.csv` (columns: tester_id, segment, T1–T5 success, T1–T5 seconds, issues, suggestions). Fix the top 3 issues before Phase 3 sign-off.
