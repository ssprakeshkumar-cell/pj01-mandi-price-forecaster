# 04 Setup guide: from zip file to running app (v1)

For Rakesh's Windows 11 laptop (Anaconda, Git, VS Code + Claude Code already installed). Each step says where to run it. Total time: about 45 minutes, plus data downloads.

## Part A: put the project on your laptop and GitHub (about 15 min)

**A1. Unzip.** Extract `pj01-mandi-price-forecaster.zip` into `C:\Users\ASUS\dev\` so you get `C:\Users\ASUS\dev\pj01-mandi-price-forecaster\`.

**A2. Open it in VS Code.** File → Open Folder → choose that folder.

**A3. Create the GitHub repo** (browser): github.com → New repository → name `pj01-mandi-price-forecaster` → **Private** → do **not** add a README (the project has one) → Create.

**A4. First commit and push.** VS Code → Terminal → New Terminal (PowerShell), then run:
```powershell
git init
git add .
git commit -m "feat: PJ01 v0.1 project scaffold, pipeline, app and phase docs"
git branch -M main
git remote add origin https://github.com/ssprakeshkumar-cell/pj01-mandi-price-forecaster.git
git push -u origin main
```
A browser window asks you to sign in to GitHub the first time. Approve it.

## Part B: Python environment (about 10 min)
Open **Anaconda Prompt**, then:
```
cd C:\Users\ASUS\dev\pj01-mandi-price-forecaster
conda env create -f environment.yml
conda activate pj01
pip install -e .
```
In VS Code: Ctrl+Shift+P → **Python: Select Interpreter** → choose **pj01**.

## Part C: check that everything runs on the sample data (about 10 min)
In Anaconda Prompt (with `pj01` active):
```
python -m pytest -q
python -m mandi_forecaster.pipeline --sample
streamlit run app/streamlit_app.py
```
- Tests: you should see `25 passed`.
- Pipeline: takes 3–5 minutes and prints a summary.
- App: opens in your browser at `http://localhost:8501` with a yellow **DEMO MODE** banner. Press Ctrl+C in the prompt to stop it.

## Part D: get real data (Phase 0 tasks 0.8–0.9; about 1 hour spread over a week)

**D1. Historical mandi prices.** Choose one route:
- **Agmarknet portal** (agmarknet.gov.in): open the price and arrivals reports → choose Commodity (Onion, then Potato, then Tomato), State Punjab, District Amritsar, Market (all Amritsar markets) and the widest date range it allows → export to Excel/CSV. Repeat for Lasalgaon onion (State Maharashtra, District Nashik). Portal menus change; if a step doesn't match, ask Claude Code with a screenshot.
- **CEDA Ashoka tool** (agmarknet.ceda.ashoka.edu.in): download raw daily price files for the three commodities. Check the latest date in the files; if they stop years ago, use Agmarknet for recent years too.

Save large national files in `data\raw\full_downloads\` (ignored by Git), then run `python scripts/trim_raw.py`. It writes small `trimmed_*.csv` files into `data\raw\`. Smaller exports can go straight into `data\raw\`.

**D2. Check market names.** Open one file and look at the market name column. If Amritsar's market appears differently from `Amritsar(Amritsar Mewa Mandi)`, edit `markets` in `config\settings.toml` to match exactly (add `"Rayya"` if you want it included).

**D3. Retail prices (task 0.9).** On the Consumer Affairs price portal (fcainfoweb.nic.in), check **Centres** for Amritsar. If it's listed, download daily retail prices for onion, potato and tomato into `data\raw\retail\`. If not, measure the markup yourself (task 0.10): note mandi and shop prices on the same day for 2–3 weeks and set `fallback_markup` in settings to the average shop ÷ mandi ratio.

**D4. Run on real data.**
```
python -m mandi_forecaster.pipeline
streamlit run app/streamlit_app.py
```
The DEMO MODE banner disappears. Check `outputs\run_meta.json`: `reporting_days` per vegetable and `observed_share` tell you how complete the data is.

**D5. data.gov.in API, for weekly top-ups (optional now, needed in Phase 7).** Sign up at data.gov.in → generate an API key → copy `.env.example` to `.env` and paste the key. Open the dataset "Variety-wise Daily Market Prices Data of Commodity", copy its resource id into `[api] resource_id` in settings, then test:
```
python -m mandi_forecaster.pipeline --fetch-api
```

## Part E: commit your progress
```powershell
git add .
git commit -m "data: add Amritsar mandi history"
git push
```
Never commit `.env`. `.gitignore` already blocks it.

## If something fails
Copy the **full** error text into Claude Code (VS Code panel) and ask it to fix it. Your `CLAUDE.md` already tells it how this project works.
