"""Load project settings from config/settings.toml and resolve paths from the project root."""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SETTINGS = PROJECT_ROOT / "config" / "settings.toml"
OUTPUT_DIR = PROJECT_ROOT / "outputs"

VIEWS = ("daily", "weekly")


@dataclass(frozen=True)
class Settings:
    raw: dict

    @property
    def project(self) -> dict:
        return self.raw["project"]

    @property
    def market(self) -> dict:
        return self.raw["market"]

    @property
    def retail(self) -> dict:
        return self.raw["retail"]

    @property
    def data(self) -> dict:
        return self.raw["data"]

    @property
    def api(self) -> dict:
        return self.raw["api"]

    @property
    def commodities(self) -> list[str]:
        return list(self.market["commodities"])

    def view(self, name: str) -> dict:
        """Model settings for the 'daily' or 'weekly' view, plus the shared [model.common] values."""
        if name not in VIEWS:
            raise ValueError(f"view must be one of {VIEWS}, got {name!r}")
        return {**self.raw["model"]["common"], **self.raw["model"][name]}

    def reference_market(self, commodity: str) -> str:
        return self.market.get("reference_markets", {}).get(commodity, "") or ""

    def path(self, key: str) -> Path:
        """Absolute path for a [data] setting such as 'raw_dir'."""
        return PROJECT_ROOT / self.data[key]


def load_settings(path: str | os.PathLike | None = None) -> Settings:
    settings_path = Path(path) if path else DEFAULT_SETTINGS
    with open(settings_path, "rb") as fh:
        return Settings(raw=tomllib.load(fh))


def load_dotenv(path: Path | None = None) -> None:
    """Minimal .env loader (KEY=VALUE lines) so the project needs no extra package."""
    env_path = path or PROJECT_ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
