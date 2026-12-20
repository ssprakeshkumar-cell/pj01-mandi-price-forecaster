"""End-to-end smoke test on the SYNTHETIC sample (short backtests to stay fast)."""

import json

import pandas as pd

from mandi_forecaster import analytics, whatsapp
from mandi_forecaster.pipeline import run


def test_pipeline_runs_on_sample(fast_settings, tmp_path):
    meta = run(fast_settings, sample=True, out_dir=tmp_path)
    assert meta["data_mode"] == "SYNTHETIC"
    fc = pd.read_csv(tmp_path / "forecasts.csv")
    assert set(fc["commodity"]) == {"Onion", "Potato", "Tomato"}
    assert set(fc["view"]) == {"daily", "weekly"}
    assert (fc["mandi_low_rs_qtl"] <= fc["mandi_rs_qtl"]).all()
    assert (fc["mandi_rs_qtl"] <= fc["mandi_high_rs_qtl"]).all()
    assert (fc["retail_rs_kg"] > 0).all()
    message = (tmp_path / "whatsapp_message.txt").read_text(encoding="utf-8")
    assert "SAMPLE data" in message and "Onion" in message
    saved = json.loads((tmp_path / "run_meta.json").read_text())
    assert saved["commodities"]["Onion"]["retail_basis"] == "measured"


def test_whatsapp_marks_estimated_retail():
    fc = pd.DataFrame([{
        "commodity": "Onion", "view": "weekly", "target_date": "2027-01-03", "horizon": 1,
        "mandi_rs_qtl": 2000, "mandi_low_rs_qtl": 1800, "mandi_high_rs_qtl": 2200,
        "retail_rs_kg": 28.0, "retail_low_rs_kg": 25.2, "retail_high_rs_kg": 30.8, "retail_basis": "estimated",
    }])
    text = whatsapp.compose(fc, {"Onion": 1900.0})
    assert "(estimate)" in text and "rising" in text


def test_whatsapp_order_and_notes():
    row = {
        "view": "weekly", "target_date": "2027-01-03", "horizon": 1,
        "mandi_rs_qtl": 2000, "mandi_low_rs_qtl": 1800, "mandi_high_rs_qtl": 2200,
        "retail_rs_kg": 28.0, "retail_low_rs_kg": 25.2, "retail_high_rs_kg": 30.8, "retail_basis": "measured",
    }
    fc = pd.DataFrame([{"commodity": c, **row} for c in ("Tomato", "Potato", "Onion")])
    text = whatsapp.compose(fc, {})
    tomato_note = "Tomato spoils fast: use this for menu planning."
    assert text.index("*Onion*") < text.index("*Potato*") < text.index("*Tomato*") < text.index(tomato_note)
    assert text.count(tomato_note) == 1
    assert text.count("Your vendor's rate is likely to move the same way.") == 1


def test_analytics_is_silent_without_token(monkeypatch):
    monkeypatch.delenv("MIXPANEL_TOKEN", raising=False)
    assert analytics.track("app_opened", "abc") is False
