"""Shared test helpers: small, fast, deterministic price series."""

from __future__ import annotations

import copy

import numpy as np
import pandas as pd
import pytest

from mandi_forecaster.config import load_settings


def make_series(view: str = "weekly", n: int = 260, seed: int = 1) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    freq = "D" if view == "daily" else "W-SUN"
    idx = pd.date_range("2020-01-05", periods=n, freq=freq)
    period = 365.25 if view == "daily" else 52.18
    t = np.arange(n)
    log_p = np.log(2000) + 0.3 * np.sin(2 * np.pi * t / period) + np.cumsum(rng.normal(0, 0.01, n))
    frame = pd.DataFrame({"price": np.exp(log_p), "observed": True}, index=idx)
    frame.index.name = "date"
    return frame


@pytest.fixture
def weekly_series() -> pd.DataFrame:
    return make_series("weekly", 260)


@pytest.fixture
def daily_series() -> pd.DataFrame:
    return make_series("daily", 900)


@pytest.fixture
def settings():
    return load_settings()


@pytest.fixture
def fast_settings(settings):
    """Same settings with short backtests so tests finish in seconds."""
    raw = copy.deepcopy(settings.raw)
    raw["model"]["weekly"].update(backtest_len=12, backtest_step=6)
    raw["model"]["daily"].update(backtest_len=20, backtest_step=10)
    return type(settings)(raw=raw)
