"""Get raw mandi price data.

Two routes, both producing the same standard columns:

1. CSV import (main route for history): download Agmarknet reports or CEDA Ashoka raw files
   by hand into data/raw/, then `load_raw_csvs` reads every CSV there.
2. data.gov.in API (for weekly updates): `fetch_api` pulls recent daily records with your
   free API key from .env (DATA_GOV_IN_API_KEY).

Standard columns: date, state, district, market, commodity, variety,
min_price, max_price, modal_price (Rs per quintal), arrivals (tonnes, optional), source.
"""

from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

from .config import Settings

STANDARD_COLUMNS = [
    "date", "state", "district", "market", "commodity", "variety",
    "min_price", "max_price", "modal_price", "arrivals", "source",
]

# Different download sources name the same column differently.
# Keys are normalised (lower case, letters and digits only).
_ALIASES = {
    "date": ["date", "arrivaldate", "pricedate", "reporteddate", "tradedate"],
    "state": ["state", "statename"],
    "district": ["district", "districtname"],
    "market": ["market", "marketname", "marketcenter"],
    "commodity": ["commodity", "commodityname"],
    "variety": ["variety", "varietyname"],
    "min_price": ["minprice", "minpricersquintal", "minx0020price", "minimumprice"],
    "max_price": ["maxprice", "maxpricersquintal", "maxx0020price", "maximumprice"],
    "modal_price": ["modalprice", "modalpricersquintal", "modalx0020price"],
    "arrivals": ["arrivals", "arrivalstonnes", "quantity", "arrivalquantity"],
}


def _norm(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def standardise_columns(df: pd.DataFrame, source: str) -> pd.DataFrame:
    """Rename source-specific columns to the standard names and add any missing ones."""
    lookup = {_norm(col): col for col in df.columns}
    renamed = {}
    for standard, aliases in _ALIASES.items():
        for alias in aliases:
            if alias in lookup:
                renamed[lookup[alias]] = standard
                break
    out = df.rename(columns=renamed)
    missing_required = [c for c in ("date", "market", "modal_price") if c not in out.columns]
    if missing_required:
        raise ValueError(
            f"{source}: could not find columns {missing_required}. "
            f"Columns found: {list(df.columns)}"
        )
    for col in STANDARD_COLUMNS:
        if col not in out.columns:
            out[col] = pd.NA
    out["source"] = source
    return out[STANDARD_COLUMNS]


def load_raw_csvs(raw_dir: Path) -> pd.DataFrame:
    """Read and stack every CSV in raw_dir. Raises if the folder has none."""
    files = sorted(Path(raw_dir).glob("*.csv"))
    if not files:
        raise FileNotFoundError(
            f"No CSV files in {raw_dir}. Download Agmarknet / CEDA files there first "
            "(see docs/04_setup/04_setup_guide_v1.md, section 'Get real data')."
        )
    frames = [standardise_columns(pd.read_csv(f, dtype=str), source=f.name) for f in files]
    return pd.concat(frames, ignore_index=True)


def load_sample(sample_file: Path) -> pd.DataFrame:
    """Read the clearly labelled synthetic sample used for tests and demos."""
    return standardise_columns(pd.read_csv(sample_file, dtype=str), source="SYNTHETIC_SAMPLE")


def fetch_api(settings: Settings, api_key: str, max_pages: int = 50) -> pd.DataFrame:
    """Pull records for the configured state, district and commodity from data.gov.in.

    The API mostly serves recent days, so use it to top up history, not to build it.
    """
    api = settings.api
    if not api.get("resource_id"):
        raise ValueError("Set [api] resource_id in config/settings.toml first.")
    if not api_key:
        raise ValueError("DATA_GOV_IN_API_KEY is empty. Add it to your .env file.")

    rows: list[dict] = []
    for commodity in settings.commodities:
        for page in range(max_pages):
            params = {
                "api-key": api_key,
                "format": "json",
                "limit": api["page_size"],
                "offset": page * api["page_size"],
                "filters[state]": settings.market["state"],
                "filters[district]": settings.market["district"],
                "filters[commodity]": commodity,
            }
            url = f"{api['base_url']}/{api['resource_id']}?{urllib.parse.urlencode(params)}"
            with urllib.request.urlopen(url, timeout=30) as resp:  # noqa: S310 (fixed https host)
                payload = json.loads(resp.read().decode("utf-8"))
            records = payload.get("records", [])
            rows.extend(records)
            if len(records) < api["page_size"]:
                break
    if not rows:
        raise ValueError("The API returned no records for these filters.")
    return standardise_columns(pd.DataFrame(rows), source=f"data.gov.in {date.today().isoformat()}")


RETAIL_COLUMNS = ["date", "centre", "commodity", "retail_price", "source"]

_RETAIL_ALIASES = {
    "date": ["date", "pricedate", "reporteddate"],
    "centre": ["centre", "center", "centrename", "centername", "city"],
    "commodity": ["commodity", "commodityname", "item"],
    "retail_price": ["retailprice", "retailpricerskg", "retailpricersperkg", "price", "pricerskg"],
}


def standardise_retail(df: pd.DataFrame, source: str) -> pd.DataFrame:
    """Rename Department of Consumer Affairs retail price columns to the standard names.

    If your download uses other column names, add them to _RETAIL_ALIASES above.
    """
    lookup = {_norm(col): col for col in df.columns}
    renamed = {}
    for standard, aliases in _RETAIL_ALIASES.items():
        for alias in aliases:
            if alias in lookup:
                renamed[lookup[alias]] = standard
                break
    out = df.rename(columns=renamed)
    missing = [c for c in ("date", "commodity", "retail_price") if c not in out.columns]
    if missing:
        raise ValueError(f"{source}: could not find retail columns {missing}. Found: {list(df.columns)}")
    if "centre" not in out.columns:
        out["centre"] = pd.NA
    out["source"] = source
    return out[RETAIL_COLUMNS]


def load_retail_csvs(retail_dir: Path) -> pd.DataFrame | None:
    """Read every retail price CSV in retail_dir; return None if there are none."""
    files = sorted(Path(retail_dir).glob("*.csv"))
    if not files:
        return None
    frames = [standardise_retail(pd.read_csv(f, dtype=str), source=f.name) for f in files]
    return pd.concat(frames, ignore_index=True)


def load_sample_retail(sample_file: Path) -> pd.DataFrame:
    return standardise_retail(pd.read_csv(sample_file, dtype=str), source="SYNTHETIC_SAMPLE")


def save_api_pull(df: pd.DataFrame, raw_dir: Path) -> Path:
    """Save an API pull into data/raw so the next CSV import includes it."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    path = raw_dir / f"api_pull_{date.today():%Y%m%d}.csv"
    df.to_csv(path, index=False)
    return path
