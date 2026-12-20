# 07 Deploy guide: Streamlit Community Cloud + weekly automation (v1)

Result: a public link (`https://<name>.streamlit.app`) that refreshes every Monday on its own. Cost Rs 0.

## Before you deploy
- [ ] Pipeline has run on **real** data at least once and `outputs/` is committed (the app reads only `outputs/`). Deploying the synthetic version for usability tests is fine: it shows the DEMO banner.
- [ ] `python -m pytest -q` passes and the GitHub CI check is green.
- [ ] No secrets in the repo (TC26).

## Step 1: deploy the app
1. Go to share.streamlit.io and sign in with GitHub.
2. **Create app** → choose repo `pj01-mandi-price-forecaster`, branch `main`, main file `app/streamlit_app.py`.
3. **Advanced settings** → Python version **3.12**.
4. **Secrets** (only for the beta): add
   ```toml
   MIXPANEL_TOKEN = "your-project-token"
   ```
   Top-level secrets are also visible to the app as environment variables, which `analytics.py` reads.
5. Deploy. The first build installs `requirements.txt` (a few minutes).
6. Check the app's sharing settings so anyone with the link can open it, then open the link on your phone.
7. Paste the link into `config/settings.toml` → `app_url`, commit and push. The WhatsApp message will include it.

## Step 2: switch on the weekly refresh
1. GitHub repo → Settings → Secrets and variables → Actions → **New repository secret**: `DATA_GOV_IN_API_KEY`.
2. Settings → Actions → General → Workflow permissions → **Read and write**.
3. Actions tab → **Weekly forecast** → **Run workflow** (manual test).
4. Confirm: a new commit "chore: weekly forecast …" appears, then the app's "Last updated" date changes after it redeploys (TC22).
5. From then on it runs every Monday 09:00 IST. GitHub emails you if it fails.

## Step 3: WhatsApp Business (Rs 0)
1. Install **WhatsApp Business** on your phone with a separate number (a second SIM or a dual-SIM eSIM). Don't use your personal number.
2. Business profile: name "Amritsar Veg Price Outlook", description, the app link.
3. Create a **broadcast list** "PJ01 beta". Broadcasts only reach people who have saved your number, so ask every tester to save it when they join.
4. Each Monday after the refresh: open `outputs/whatsapp_message.txt` on GitHub (or pull it locally), copy and send it to the broadcast list. About 5 minutes.

## Rollback
If a bad forecast goes live: GitHub → the last "chore: weekly forecast" commit → **Revert**. Streamlit redeploys the previous outputs automatically.
