"""Shrink big national downloads to only the rows PJ01 needs, so they fit in GitHub.

Put full downloads (Agmarknet / CEDA, any size) in data/raw/full_downloads/ (ignored by Git), then run:
    python scripts/trim_raw.py
It keeps rows for the configured commodities in the configured Amritsar markets and the reference
markets, and writes data/raw/trimmed_<original name>.csv.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mandi_forecaster.config import load_settings  # noqa: E402
from mandi_forecaster.data_fetch import _norm  # noqa: E402


def main() -> None:
    settings = load_settings()
    src_dir = settings.path("raw_dir") / "full_downloads"
    files = sorted(src_dir.glob("*.csv"))
    if not files:
        print(f"No CSV files in {src_dir}")
        return
    commodities = {c.casefold() for c in settings.commodities}
    markets = [m.casefold() for m in settings.market["markets"]]
    refs = [r.casefold() for r in settings.market.get("reference_markets", {}).values() if r]
    for path in files:
        kept = []
        for chunk in pd.read_csv(path, dtype=str, chunksize=200_000):
            cols = {_norm(c): c for c in chunk.columns}
            market_col = cols.get("marketname") or cols.get("market")
            commodity_col = cols.get("commodity") or cols.get("commodityname")
            if not market_col or not commodity_col:
                raise ValueError(f"{path.name}: no market/commodity column in {list(chunk.columns)}")
            m = chunk[market_col].str.strip().str.casefold()
            c = chunk[commodity_col].str.strip().str.casefold()
            is_market = m.isin(markets) | m.str.startswith(tuple(refs)) if refs else m.isin(markets)
            kept.append(chunk[is_market & c.isin(commodities)])
        out = pd.concat(kept)
        target = settings.path("raw_dir") / f"trimmed_{path.name}"
        out.to_csv(target, index=False)
        print(f"{path.name}: kept {len(out):,} rows -> {target.name}")


if __name__ == "__main__":
    main()
