"""Create the Phase 5 analysis notebooks in notebooks/ (run once; re-run to reset them).

    python scripts/build_notebooks.py

Then open them in VS Code (select the pj01 kernel) and run all cells.
Set USE_SAMPLE = False in the first cell once real data is in data/raw/.
"""

from __future__ import annotations

from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]

SETUP = """# Setup: run this cell first
import sys
from pathlib import Path
ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(ROOT / "src"))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from mandi_forecaster import data_clean, data_fetch
from mandi_forecaster.config import load_settings

USE_SAMPLE = True   # set to False once real Agmarknet data is in data/raw/
settings = load_settings()
raw = data_fetch.load_sample(settings.path("sample_file")) if USE_SAMPLE else data_fetch.load_raw_csvs(settings.path("raw_dir"))
refs = [settings.reference_market(c) for c in settings.commodities]
clean, report = data_clean.clean_records(raw, settings.market["markets"], refs, settings.commodities)
print("DATA:", "SYNTHETIC SAMPLE (not real prices)" if USE_SAMPLE else "REAL")
print(report.as_dict())"""

EDA = [
    ("md", "# 01 Exploratory data analysis: Amritsar onion, potato, tomato\n"
           "Goal: understand coverage, seasonality and volatility **before** trusting any model. "
           "Write your observations in the markdown cells. They become interview material."),
    ("code", SETUP),
    ("md", "## 1. Coverage: how many days does each mandi actually report?\n"
           "Below ~150 reporting days a year, the daily view becomes unreliable (risk R1)."),
    ("code", """obs = {c: data_clean.daily_observations(clean, c) for c in settings.commodities}
coverage = pd.DataFrame({c: s.groupby(s.index.year).size() for c, s in obs.items()})
coverage.index.name = "year"
coverage"""),
    ("md", "## 2. Weekly price history (Rs per kg)"),
    ("code", """fig, ax = plt.subplots(figsize=(11, 4))
for c, s in obs.items():
    weekly = data_clean.build_series(s, "weekly", 2)["price"] / 100
    ax.plot(weekly.index, weekly.values, label=c)
ax.set_ylabel("Rs/kg (mandi modal)"); ax.legend(); ax.set_title("Weekly mandi price, Amritsar")
plt.show()"""),
    ("md", "## 3. Seasonality: which weeks of the year are expensive?\n"
           "Each line is the median price by week of year, divided by that vegetable's yearly median (1.0 = normal)."),
    ("code", """fig, ax = plt.subplots(figsize=(11, 4))
for c, s in obs.items():
    w = data_clean.build_series(s, "weekly", 2)["price"]
    rel = w / w.groupby(w.index.year).transform("median")
    profile = rel.groupby(rel.index.isocalendar().week.to_numpy()).median()
    ax.plot(profile.index, profile.values, label=c)
ax.axhline(1, color="grey", lw=0.8); ax.set_xlabel("week of year"); ax.legend()
plt.show()"""),
    ("md", "## 4. Volatility: how big are week-to-week moves, by month?"),
    ("code", """vol = {}
for c, s in obs.items():
    w = data_clean.build_series(s, "weekly", 2)["price"]
    chg = np.log(w).diff().abs() * 100
    vol[c] = chg.groupby(chg.index.month).median()
vol = pd.DataFrame(vol).round(1); vol.index.name = "month"
vol  # median absolute weekly % change"""),
    ("md", "## 5. Does Lasalgaon lead Amritsar for onion? (hypothesis A3)\n"
           "Correlation between Lasalgaon's weekly price change *k* weeks ago and Amritsar's change this week. "
           "A clear peak at k = 1–3 supports using Lasalgaon as a lead signal."),
    ("code", """ref = data_clean.daily_observations(clean, "Onion", "reference")
if ref.empty:
    print("No Lasalgaon rows in the data: download Lasalgaon onion prices to test this.")
else:
    a = np.log(data_clean.build_series(obs["Onion"], "weekly", 2)["price"]).diff()
    b = np.log(data_clean.build_series(ref, "weekly", 2)["price"]).diff()
    xc = pd.Series({k: a.corr(b.shift(k)) for k in range(0, 7)}, name="corr")
    print(xc.round(2))
    xc.plot.bar(title="Corr(Amritsar change now, Lasalgaon change k weeks earlier)"); plt.show()"""),
    ("md", "## Observations (write yours)\n- Coverage: \n- Seasonality: \n- Volatility: \n- Lasalgaon lead: "),
]

MODELS = [
    ("md", "# 02 Model comparison and checks\n"
           "Reads the pipeline outputs (`outputs/`). Run `python -m mandi_forecaster.pipeline` "
           "(or `--sample`) first."),
    ("code", SETUP),
    ("md", "## 1. Accuracy by method and horizon (MAPE %, lower is better)"),
    ("code", """out = ROOT / "outputs"
metrics = pd.read_csv(out / "backtest_metrics.csv")
for (c, v), g in metrics.groupby(["commodity", "view"]):
    print(f"\\n{c} - {v}")
    display(g.pivot(index="model", columns="h", values="mape_pct").round(1))"""),
    ("md", "## 2. Skill against the seasonal-naive baseline (%, higher is better)\n"
           "The PRD target: at least +10% on the weekly view for every vegetable."),
    ("code", """skill = metrics.groupby(["commodity", "view", "model"])["skill_vs_seasonal_naive_pct"].mean().unstack().round(1)
skill"""),
    ("md", "## 3. Are the 80% ranges honest?\n"
           "Ranges are estimated from the first half of backtest errors and tested on the second half. "
           "Coverage should be close to 80%: much lower means ranges are too narrow."),
    ("code", """from mandi_forecaster.backtest import error_quantiles
preds = pd.read_csv(out / "backtest_predictions.csv", parse_dates=["origin"])
rows = []
for (c, v, m), g in preds.groupby(["commodity", "view", "model"]):
    g = g.sort_values("origin")
    half = g["origin"].quantile(0.5)
    first, second = g[g["origin"] <= half], g[g["origin"] > half]
    bands = error_quantiles(first, m, 0.8, sorted(g["h"].unique()))
    lo = second["h"].map(lambda h: bands[h][0]); hi = second["h"].map(lambda h: bands[h][1])
    err = np.log(second["actual"] / second["forecast"])
    rows.append({"commodity": c, "view": v, "model": m, "coverage_pct": ((err >= lo) & (err <= hi)).mean() * 100})
pd.DataFrame(rows).pivot_table(index=["commodity", "view"], columns="model", values="coverage_pct").round(0)"""),
    ("md", "## 4. Does the Lasalgaon signal help? (ADR-007)\n"
           "Weekly onion backtest of the gradient-boosting method with and without the Lasalgaon features."),
    ("code", """from mandi_forecaster.backtest import run_backtest, score
spec = settings.view("weekly")
onion = data_clean.build_series(data_clean.daily_observations(clean, "Onion"), "weekly", spec["max_ffill"])
ref_obs = data_clean.daily_observations(clean, "Onion", "reference")
if ref_obs.empty:
    print("No Lasalgaon data to compare.")
else:
    ref = data_clean.build_series(ref_obs, "weekly", spec["max_ffill"])["price"]
    with_ref = score(run_backtest(onion, spec, "weekly", ref, models=["gbm"]))
    without = score(run_backtest(onion, spec, "weekly", None, models=["gbm"]))
    display(pd.DataFrame({"with Lasalgaon": with_ref.set_index("h")["mape_pct"],
                          "without": without.set_index("h")["mape_pct"]}).round(2))"""),
    ("md", "## 5. Biggest misses: what happened?\n"
           "Look up news for these dates (policy changes, weather). Note them in the model card."),
    ("code", """best = pd.read_csv(out / "forecasts.csv").groupby(["commodity", "view"])["model"].first()
p = preds.merge(best.rename("best").reset_index(), on=["commodity", "view"])
p = p[p["model"] == p["best"]]
p["pct_error"] = (p["forecast"] / p["actual"] - 1) * 100
p.loc[p["pct_error"].abs().sort_values(ascending=False).index].head(10)[
    ["commodity", "view", "origin", "target_date", "h", "forecast", "actual", "pct_error"]].round(
    {"forecast": 0, "actual": 0, "pct_error": 1})"""),
    ("md", "## Conclusions (write yours)\n- Best method per vegetable: \n- Beats baseline by ≥10%? \n"
           "- Ranges honest? \n- Keep Lasalgaon feature? \n- Biggest misses explained by: "),
]


def build(cells, path: Path) -> None:
    nb = nbf.v4.new_notebook()
    nb.cells = [nbf.v4.new_markdown_cell(src) if kind == "md" else nbf.v4.new_code_cell(src) for kind, src in cells]
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3 (pj01)", "language": "python"}
    path.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, path)
    print("wrote", path)


if __name__ == "__main__":
    build(EDA, ROOT / "notebooks" / "01_eda.ipynb")
    build(MODELS, ROOT / "notebooks" / "02_model_comparison.ipynb")
