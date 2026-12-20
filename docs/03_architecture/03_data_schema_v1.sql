-- PJ01 data schema v1. Documents the CSV tables as SQL (SQLite / Postgres compatible),
-- so the move to a database later (ADR-002) is mechanical.

-- Standardised raw mandi records (after data_fetch.standardise_columns)
CREATE TABLE mandi_raw (
    date         TEXT NOT NULL,        -- as in source; parsed in cleaning
    state        TEXT,
    district     TEXT,
    market       TEXT NOT NULL,        -- e.g. 'Amritsar(Amritsar Mewa Mandi)'
    commodity    TEXT NOT NULL,        -- Onion | Potato | Tomato
    variety      TEXT,
    min_price    REAL,                 -- Rs per quintal
    max_price    REAL,                 -- Rs per quintal
    modal_price  REAL NOT NULL,        -- Rs per quintal: most common trading price that day
    arrivals     REAL,                 -- tonnes
    source       TEXT NOT NULL         -- file name or 'data.gov.in YYYY-MM-DD'
);

-- Retail prices (Department of Consumer Affairs)
CREATE TABLE retail_raw (
    date          TEXT NOT NULL,
    centre        TEXT,                -- e.g. 'Amritsar'
    commodity     TEXT NOT NULL,
    retail_price  REAL NOT NULL,       -- Rs per kg
    source        TEXT NOT NULL
);

-- outputs/history.csv: regular series used for modelling
CREATE TABLE history (
    commodity     TEXT NOT NULL,
    view          TEXT NOT NULL CHECK (view IN ('daily', 'weekly')),
    date          DATE NOT NULL,       -- day, or week ending Sunday
    price         REAL NOT NULL,       -- Rs per quintal (filled where observed = 0)
    observed      BOOLEAN NOT NULL,    -- 1 = real reported price, 0 = carried forward / interpolated
    retail_rs_kg  REAL,
    PRIMARY KEY (commodity, view, date)
);

-- outputs/forecasts.csv: what the app and WhatsApp message show
CREATE TABLE forecasts (
    commodity           TEXT NOT NULL,
    view                TEXT NOT NULL,
    origin_date         DATE NOT NULL,     -- last data point used
    target_date         DATE NOT NULL,
    horizon             INTEGER NOT NULL,  -- days (daily) or weeks (weekly) ahead
    mandi_usually_open  BOOLEAN NOT NULL,
    model               TEXT NOT NULL,
    mandi_rs_qtl        REAL NOT NULL,
    mandi_low_rs_qtl    REAL NOT NULL,
    mandi_high_rs_qtl   REAL NOT NULL,
    retail_rs_kg        REAL NOT NULL,
    retail_low_rs_kg    REAL NOT NULL,
    retail_high_rs_kg   REAL NOT NULL,
    retail_basis        TEXT NOT NULL CHECK (retail_basis IN ('measured', 'estimated')),
    PRIMARY KEY (commodity, view, target_date)
);

-- outputs/backtest_metrics.csv: accuracy per method and horizon
CREATE TABLE backtest_metrics (
    commodity                    TEXT NOT NULL,
    view                         TEXT NOT NULL,
    model                        TEXT NOT NULL,
    h                            INTEGER NOT NULL,
    n                            INTEGER NOT NULL,
    mape_pct                     REAL,
    mae_rs_qtl                   REAL,
    rmse_rs_qtl                  REAL,
    direction_hit_pct            REAL,
    skill_vs_seasonal_naive_pct  REAL,
    PRIMARY KEY (commodity, view, model, h)
);
