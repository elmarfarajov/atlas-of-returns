"""The raw data: where it lives, how it was downloaded, and how it is read.

The Jorda-Schularick-Taylor Macrohistory Database (Release 6) is licensed CC BY-NC-SA 4.0. It
is downloaded into ``data/raw`` (``$ATLAS_DATA`` overrides) and never committed. Each download
is recorded in ``data/raw/manifest.json`` with its URL, time and SHA-256, so every number in the
atlas can be tied to the exact bytes it came from.
"""

from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

import pandas as pd

JST_URL = "https://www.macrohistory.net/app/download/9834512569/JSTdatasetR6.xlsx"
JST_FILE = "JSTdatasetR6.xlsx"
USER_AGENT = "Mozilla/5.0 (atlas-of-returns research; +https://github.com/elmarfarajov/atlas-of-returns)"

# the columns the atlas uses; every other column is kept in the raw file only
JST_COLUMNS = [
    "year",
    "country",
    "iso",
    "pop",
    "rgdpmad",
    "gdp",
    "cpi",
    "stir",
    "ltrate",
    "hpnom",
    "debtgdp",
    "xrusd",
    "tloans",
    "crisisJST",
    "eq_tr",
    "housing_tr",
    "bond_tr",
    "bill_rate",
    "eq_capgain",
    "eq_dp",
    "eq_div_rtn",
    "housing_capgain",
    "housing_rent_rtn",
    "housing_rent_yd",
    "capital_tr",
    "risky_tr",
    "safe_tr",
]


def data_root() -> Path:
    configured = os.environ.get("ATLAS_DATA")
    return Path(configured) if configured else Path(__file__).resolve().parents[2] / "data" / "raw"


def available(names: list[str], root: Path | None = None) -> bool:
    base = root or data_root()
    return all((base / n).exists() for n in names)


def sha256(file: Path) -> str:
    return hashlib.sha256(file.read_bytes()).hexdigest()


def manifest(root: Path | None = None) -> dict[str, dict[str, str]]:
    file = (root or data_root()) / "manifest.json"
    if not file.exists():
        return {}
    out: dict[str, dict[str, str]] = json.loads(file.read_text(encoding="utf-8"))
    return out


def record(name: str, url: str, root: Path | None = None) -> None:
    """Add a file to the manifest with its URL, time and SHA-256."""
    base = root or data_root()
    entries = manifest(base)
    entries[name] = {
        "url": url,
        "fetched": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sha256": sha256(base / name),
    }
    (base / "manifest.json").write_text(json.dumps(entries, indent=2, sort_keys=True), encoding="utf-8")


def fetch(root: Path | None = None) -> Path:  # pragma: no cover - network
    """Download the JST database and record it."""
    import requests

    base = root or data_root()
    base.mkdir(parents=True, exist_ok=True)
    response = requests.get(JST_URL, headers={"User-Agent": USER_AGENT}, timeout=120)
    response.raise_for_status()
    (base / JST_FILE).write_bytes(response.content)
    record(JST_FILE, JST_URL, base)
    return base / JST_FILE


@lru_cache(maxsize=4)
def _read(file: str) -> pd.DataFrame:
    d = pd.read_excel(file)
    missing = [c for c in JST_COLUMNS if c not in d.columns]
    if missing:
        raise ValueError(f"JST file lacks columns: {missing}")
    return d[JST_COLUMNS].sort_values(["country", "year"]).reset_index(drop=True)


def jst(root: Path | None = None) -> pd.DataFrame:
    """The JST panel, one row per country-year, the atlas's columns only."""
    file = (root or data_root()) / JST_FILE
    if not file.exists():
        raise FileNotFoundError(f"{file} is missing: run `atlas data fetch`")
    return _read(str(file)).copy()
