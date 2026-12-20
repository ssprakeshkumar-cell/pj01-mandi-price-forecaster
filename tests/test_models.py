import numpy as np
import pytest

from mandi_forecaster.backtest import choose_model, error_quantiles, origins, run_backtest, score
from mandi_forecaster.models import MODEL_NAMES, predict


@pytest.mark.parametrize("model", MODEL_NAMES)
def test_every_model_returns_positive_finite_forecasts(model, weekly_series, settings):
    spec = settings.view("weekly")
    fc = predict(model, weekly_series["price"], spec["horizons"], spec, "weekly")
    assert set(fc) == set(spec["horizons"])
    assert all(np.isfinite(v) and v > 0 for v in fc.values())


def test_naive_repeats_last_price(weekly_series, settings):
    spec = settings.view("weekly")
    fc = predict("naive", weekly_series["price"], [1, 4], spec, "weekly")
    assert fc[1] == pytest.approx(weekly_series["price"].iloc[-1])


def test_seasonal_naive_uses_last_year_shape(weekly_series, settings):
    spec = settings.view("weekly")
    price = weekly_series["price"]
    fc = predict("seasonal_naive", price, [1], spec, "weekly")
    n, s = len(price), spec["season_length"]
    expected = price.iloc[n - s] * price.iloc[-1] / price.iloc[n - 1 - s]
    assert fc[1] == pytest.approx(expected)


@pytest.mark.parametrize("model", MODEL_NAMES)
def test_no_model_can_see_the_future(model, weekly_series, settings):
    """Changing prices AFTER the origin must not change the forecast made AT the origin."""
    spec = settings.view("weekly")
    cut = 220
    history = weekly_series["price"].iloc[:cut]
    tampered = weekly_series["price"].copy()
    tampered.iloc[cut:] = tampered.iloc[cut:] * 5
    a = predict(model, history, spec["horizons"], spec, "weekly")
    b = predict(model, tampered.iloc[:cut], spec["horizons"], spec, "weekly")
    # Refitting on identical data varies by about 1e-6 between runs; a real leak (prices x5) is far larger.
    assert a == pytest.approx(b, rel=1e-4)


def test_backtest_origins_leave_room_for_every_horizon(settings):
    spec = settings.view("weekly")
    pos = origins(400, spec)
    assert pos and max(pos) + max(spec["horizons"]) < 400
    assert min(pos) >= spec["min_train"]


def test_backtest_scores_and_ranges(weekly_series, fast_settings):
    spec = fast_settings.view("weekly")
    preds = run_backtest(weekly_series, spec, "weekly", models=["naive", "seasonal_naive", "ets"])
    table = score(preds)
    assert {"mape_pct", "direction_hit_pct", "skill_vs_seasonal_naive_pct"} <= set(table.columns)
    assert choose_model(table) in {"naive", "seasonal_naive", "ets"}
    bands = error_quantiles(preds, "ets", 0.8, spec["horizons"])
    assert all(lo <= hi for lo, hi in bands.values())
    assert set(bands) == set(spec["horizons"])


def test_backtest_skips_unobserved_targets(weekly_series, fast_settings):
    spec = fast_settings.view("weekly")
    series = weekly_series.copy()
    series["observed"] = False
    preds = run_backtest(series, spec, "weekly", models=["naive"])
    assert preds.empty
