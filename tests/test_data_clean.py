import pandas as pd

from mandi_forecaster.data_clean import build_series, clean_records, daily_observations, parse_dates
from mandi_forecaster.data_fetch import standardise_columns

MARKET = "Amritsar(Amritsar Mewa Mandi)"


def raw_rows(rows):
    df = pd.DataFrame(
        rows,
        columns=["Market Name", "Commodity", "Variety", "Min Price (Rs./Quintal)",
                 "Max Price (Rs./Quintal)", "Modal Price (Rs./Quintal)", "Reported Date"],
    )
    return standardise_columns(df.astype(str), source="test")


def test_parse_dates_does_not_swap_day_and_month():
    out = parse_dates(pd.Series(["2024-01-05", "05/01/2024", "05-01-2024", "05 Jan 2024"]))
    assert (out == pd.Timestamp("2024-01-05")).all()


def test_standardise_columns_handles_api_names():
    api = pd.DataFrame({"arrival_date": ["01/01/2024"], "market": [MARKET], "modal_price": ["2000"],
                        "commodity": ["Onion"], "min_price": ["1900"], "max_price": ["2100"]})
    out = standardise_columns(api, source="api")
    assert out.loc[0, "modal_price"] == "2000" and out.loc[0, "market"] == MARKET


def test_clean_drops_bad_rows_and_keeps_good_ones():
    df = raw_rows([
        [MARKET, "Onion", "Red", 1900, 2100, 2000, "01/01/2024"],   # good
        [MARKET, "Onion", "Red", 1900, 2100, 0, "02/01/2024"],      # zero price
        [MARKET, "Onion", "Red", 1900, 2100, 5000, "03/01/2024"],   # modal outside min-max
        [MARKET, "Onion", "Red", 1900, 2100, 2000, "01/01/2024"],   # duplicate
        ["Jalandhar", "Onion", "Red", 1900, 2100, 2000, "01/01/2024"],  # other market
        [MARKET, "Garlic", "Local", 1900, 2100, 2000, "01/01/2024"],    # other commodity
        [MARKET, "Onion", "Red", 1900, 2100, 2000, "not a date"],       # bad date
    ])
    clean, report = clean_records(df, [MARKET], [], ["Onion"])
    assert len(clean) == 1
    assert set(report.dropped) == {
        "missing or zero modal price", "modal outside min-max", "duplicate row",
        "other market", "other commodity", "unreadable date",
    }


def test_outlier_uses_only_past_days():
    rows = [[MARKET, "Onion", "Red", "", "", 2000, f"{d:02d}/01/2024"] for d in range(1, 11)]
    rows.append([MARKET, "Onion", "Red", "", "", 20000, "11/01/2024"])  # 10x typo
    clean, report = clean_records(raw_rows(rows), [MARKET], [], ["Onion"])
    assert report.dropped.get("outlier vs past 15 days") == 1
    assert clean["modal_price"].max() == 2000


def test_weekly_series_flags_filled_weeks():
    dates = pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-22", "2024-01-23", "2024-01-24"])
    obs = pd.Series([100.0, 110.0, 120.0, 200.0, 210.0, 220.0], index=dates)
    weekly = build_series(obs, "weekly", max_ffill=1)
    assert list(weekly["observed"]) == [True, False, False, True]
    assert weekly["price"].iloc[1] == 110.0  # carried forward one week
    assert 110.0 < weekly["price"].iloc[2] < 210.0  # second gap week interpolated


def test_thin_final_week_is_dropped():
    dates = pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-08"])
    weekly = build_series(pd.Series([1.0, 1.0, 1.0, 9.0], index=dates), "weekly", max_ffill=2)
    assert len(weekly) == 1


def test_daily_observations_weights_by_arrivals():
    df = raw_rows([
        [MARKET, "Onion", "Red", "", "", 1000, "01/01/2024"],
        [MARKET, "Onion", "Local", "", "", 2000, "01/01/2024"],
    ])
    df["arrivals"] = ["30", "10"]
    clean, _ = clean_records(df, [MARKET], [], ["Onion"])
    assert daily_observations(clean, "Onion").iloc[0] == 1250.0
