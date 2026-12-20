"""The app's design matches the tokens, and each audience sees the right information."""

import json
import shutil
import tomllib
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from mandi_forecaster import config
from mandi_forecaster.fair_price import fair_price_this_week
from mandi_forecaster.whatsapp import VENDOR_NOTE

ROOT = Path(__file__).resolve().parents[1]


def test_theme_matches_design_tokens():
    tokens = json.loads((ROOT / "docs/02_design/02_design_tokens_v1.json").read_text(encoding="utf-8"))
    theme = tomllib.loads((ROOT / ".streamlit/config.toml").read_text(encoding="utf-8"))["theme"]
    color, type_ = tokens["color"], tokens["type"]
    expected = {
        "base": "light",
        "primaryColor": color["brand_green"],
        "backgroundColor": color["surface"],
        "secondaryBackgroundColor": color["surface_alt"],
        "textColor": color["ink"],
        "linkColor": color["brand_green"],
        "font": type_["font_family"],
        "baseFontSize": type_["body"]["size_px"],
        "headingFontSizes": [f"{type_['title']['size_px']}px"],
        "headingFontWeights": [type_["title"]["weight"]],
        "metricValueFontSize": f"{type_['metric_value']['size_px']}px",
        "metricValueFontWeight": type_["metric_value"]["weight"],
        "baseRadius": f"{tokens['radius']['control']}px",
        "dataframeHeaderBackgroundColor": color["brand_green_tint"],
        "chartCategoricalColors": [color["actual_price_line"], color["forecast_line"]],
        "redColor": color["rise"],
        "redTextColor": color["rise"],
        "greenColor": color["fall"],
        "greenTextColor": color["fall"],
        "greenBackgroundColor": color["brand_green_tint"],
        "blueBackgroundColor": color["info_bg"],
        "blueTextColor": color["info_ink"],
        "yellowBackgroundColor": color["warning_bg"],
        "yellowTextColor": color["warning_ink"],
    }
    assert theme == expected


def test_fair_price_uses_the_week_containing_today():
    fc = pd.DataFrame({
        "commodity": "Onion", "view": "weekly", "target_date": ["2026-12-20", "2026-12-27"],
        "mandi_low_rs_qtl": [3200, 3100], "mandi_high_rs_qtl": [3400, 3300],
    })
    assert fair_price_this_week(fc, "Onion", pd.Timestamp("2026-12-20 18:00"))["low"] == 32
    assert fair_price_this_week(fc, "Onion", pd.Timestamp("2026-12-21"))["high"] == 33
    assert fair_price_this_week(fc, "Onion", pd.Timestamp("2026-12-28")) is None  # forecasts expired
    assert fair_price_this_week(fc, "Onion", pd.Timestamp("2026-12-01")) is None  # not this week
    assert fair_price_this_week(fc, "Tomato", pd.Timestamp("2026-12-20")) is None


@pytest.mark.parametrize("expired", [False, True])
def test_fair_price_is_shown_to_businesses_only(tmp_path, monkeypatch, expired):
    for name in ("forecasts.csv", "history.csv", "backtest_metrics.csv", "run_meta.json"):
        shutil.copy(config.OUTPUT_DIR / name, tmp_path / name)
    # Move the saved forecasts so that their first week is the current one (or is long past).
    fc = pd.read_csv(tmp_path / "forecasts.csv", parse_dates=["target_date"])
    first_week = fc.loc[fc["view"] == "weekly", "target_date"].min()
    today = pd.Timestamp.now("Asia/Kolkata").tz_localize(None).normalize()
    fc["target_date"] += today + pd.Timedelta(days=-365 if expired else 3) - first_week
    fc.to_csv(tmp_path / "forecasts.csv", index=False)
    monkeypatch.setattr(config, "OUTPUT_DIR", tmp_path)
    monkeypatch.delenv("MIXPANEL_TOKEN", raising=False)

    import streamlit as st

    st.cache_data.clear()
    app = AppTest.from_file(str(ROOT / "app/streamlit_app.py"), default_timeout=60).run()

    def text():
        assert not app.exception
        return "\n".join(e.value for e in [*app.markdown, *app.caption])

    app.radio[0].set_value("Household / student").run()
    assert "Fair price this week" not in text() and VENDOR_NOTE not in text()
    for view in ("Next 7 days", "Next 4 weeks"):
        app.radio[0].set_value("Restaurant / trader").run()
        app.radio[1].set_value(view).run()
        assert text().count(VENDOR_NOTE) == 1
        assert ("Fair price this week" in text()) is not expired
        assert ("not a delivered price" in text()) is not expired
    st.cache_data.clear()
