# 09 Maintenance runbook (v1)

Keeps PJ01 running in about 15 minutes a week.

## Weekly (Monday, 15 min)
1. GitHub → Actions → **Weekly forecast**: green tick?
2. Open the app: "Last updated" shows today?
3. Copy `outputs/whatsapp_message.txt` → WhatsApp broadcast.

## Monthly (30 min)
1. Open `02_model_comparison.ipynb` with the latest outputs: has accuracy dropped? Is range coverage still 70–90%?
2. Biggest misses: note any news-driven shock in the model card.
3. GitHub → Security → Dependabot alerts: apply safe updates; run tests.
4. Check that the data.gov.in key still works.

## When something breaks
| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Workflow red, "API returned no records" | data.gov.in down or filters changed | Retry later; or download CSVs by hand into `data/raw/` and run the pipeline locally, then push `outputs/` |
| Workflow red, a test failed | A dependency update broke something | Read the failing test; ask Claude Code to fix it; pin the version in `requirements.txt` |
| App shows an old date | The workflow didn't commit, or Streamlit didn't redeploy | Check the commit exists; Streamlit app menu → Reboot |
| Prices look absurd | Bad source rows | Check `run_meta.json` → cleaning drops; lower `outlier_ratio` or remove the bad file; revert the outputs commit |
| A user asks to be removed | — | Delete them from the broadcast list within 7 days; confirm |

## Yearly
Rebuild history from fresh Agmarknet downloads; review `settings.toml` (markets, horizons); re-run EDA.
