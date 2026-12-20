"""Run the whole pipeline: load data -> clean -> build series -> backtest -> forecast -> save outputs.

Usage (from the project folder, with the conda environment active):
    python -m mandi_forecaster.pipeline --sample      # demo on the SYNTHETIC sample data
    python -m mandi_forecaster.pipeline               # real data from data/raw/
    python -m mandi_forecaster.pipeline --fetch-api   # top up data/raw/ from data.gov.in first
"""

from __future__ import annotations

import argparse
import json
import os
import time
from datetime import datetime

import pandas as pd

from . import data_clean, data_fetch, whatsapp
from .config import OUTPUT_DIR, VIEWS, Settings, load_dotenv, load_settings
from .forecast import forecast_view, retail_ratio


def load_inputs(settings: Settings, sample: bool) -> tuple[pd.DataFrame, pd.DataFrame | None, str]:
    if sample:
        mandi = data_fetch.load_sample(settings.path("sample_file"))
        retail = data_fetch.load_sample_retail(settings.path("sample_retail_file"))
        return mandi, retail, "SYNTHETIC"
    mandi = data_fetch.load_raw_csvs(settings.path("raw_dir"))
    retail = data_fetch.load_retail_csvs(settings.path("retail_dir"))
    return mandi, retail, "REAL"


def run(settings: Settings, sample: bool = False, fetch_api: bool = False, out_dir=OUTPUT_DIR) -> dict:
    started = time.time()
    if fetch_api and not sample:
        load_dotenv()
        pulled = data_fetch.fetch_api(settings, os.environ.get("DATA_GOV_IN_API_KEY", ""))
        data_fetch.save_api_pull(pulled, settings.path("raw_dir"))

    mandi_raw, retail_raw, mode = load_inputs(settings, sample)
    refs = [settings.reference_market(c) for c in settings.commodities]
    clean, report = data_clean.clean_records(
        mandi_raw,
        target_markets=settings.market["markets"],
        reference_markets=refs,
        commodities=settings.commodities,
        outlier_ratio=settings.data["outlier_ratio"],
    )

    forecasts, metrics, predictions, history = [], [], [], []
    meta = {
        "run_at": datetime.now().isoformat(timespec="seconds"),
        "data_mode": mode,
        "cleaning": report.as_dict(),
        "commodities": {},
    }
    latest_weekly: dict[str, float] = {}

    for commodity in settings.commodities:
        obs = data_clean.daily_observations(clean, commodity, "target")
        if obs.empty:
            meta["commodities"][commodity] = {"status": "no data for the configured markets"}
            continue
        ref_obs = data_clean.daily_observations(clean, commodity, "reference")
        retail = data_clean.retail_series(retail_raw, settings.retail["centre"], commodity)
        weekly_for_ratio = data_clean.build_series(obs, "weekly", settings.view("weekly")["max_ffill"])["price"]
        ratio, basis = retail_ratio(weekly_for_ratio, retail, settings.retail["fallback_markup"])
        info = {
            "first_date": str(obs.index.min().date()),
            "last_date": str(obs.index.max().date()),
            "reporting_days": int(len(obs)),
            "reference_market": settings.reference_market(commodity) if not ref_obs.empty else "",
            "retail_ratio": round(ratio, 3),
            "retail_basis": basis,
            "views": {},
        }
        for view in VIEWS:
            spec = settings.view(view)
            series = data_clean.build_series(obs, view, spec["max_ffill"])
            ref_series = data_clean.build_series(ref_obs, view, spec["max_ffill"])["price"] if not ref_obs.empty else None
            if len(series) < spec["min_train"] + max(spec["horizons"]) + spec["backtest_step"]:
                info["views"][view] = {"status": f"not enough history ({len(series)} points)"}
                continue
            result = forecast_view(commodity, view, series, spec, ref_series, ratio, basis)
            forecasts.append(result["forecast"])
            metrics.append(result["metrics"])
            predictions.append(result["predictions"])
            hist = series.reset_index()
            hist.insert(0, "view", view)
            hist.insert(0, "commodity", commodity)
            hist["retail_rs_kg"] = (hist["price"] / 100 * ratio).round(1)
            history.append(hist)
            best_row = result["metrics"][result["metrics"]["model"] == result["model"]]
            info["views"][view] = {
                "model": result["model"],
                "points": int(len(series)),
                "observed_share": round(float(series["observed"].mean()), 3),
                "avg_mape_pct": round(float(best_row["mape_pct"].mean()), 2),
            }
            if view == "weekly":
                latest_weekly[commodity] = float(series["price"].iloc[-1])
        meta["commodities"][commodity] = info

    out_dir.mkdir(parents=True, exist_ok=True)
    tables = {
        "forecasts.csv": forecasts,
        "backtest_metrics.csv": metrics,
        "backtest_predictions.csv": predictions,
        "history.csv": history,
    }
    for name, parts in tables.items():
        if parts:
            pd.concat(parts, ignore_index=True).to_csv(out_dir / name, index=False)
    all_fc = pd.concat(forecasts, ignore_index=True) if forecasts else pd.DataFrame()
    message = whatsapp.compose(all_fc, latest_weekly, settings.project.get("app_url", ""), synthetic=mode == "SYNTHETIC")
    (out_dir / "whatsapp_message.txt").write_text(message, encoding="utf-8")
    meta["runtime_sec"] = round(time.time() - started, 1)
    (out_dir / "run_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


def main() -> None:
    parser = argparse.ArgumentParser(description="PJ01 Mandi Price Forecaster pipeline")
    parser.add_argument("--sample", action="store_true", help="use the SYNTHETIC sample data")
    parser.add_argument("--fetch-api", action="store_true", help="pull recent data from data.gov.in first")
    parser.add_argument("--settings", default=None, help="path to an alternative settings.toml")
    args = parser.parse_args()
    meta = run(load_settings(args.settings), sample=args.sample, fetch_api=args.fetch_api)
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
