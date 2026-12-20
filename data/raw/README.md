# data/raw

Put real Agmarknet / CEDA price CSVs here (see `docs/04_setup/04_setup_guide_v1.md`, part D).

- `data/raw/*.csv`: mandi price files (trimmed to Amritsar + Lasalgaon rows; commit these)
- `data/raw/retail/*.csv`: Department of Consumer Affairs retail prices
- `data/raw/full_downloads/`: large national files before trimming (ignored by Git; run `python scripts/trim_raw.py`)
