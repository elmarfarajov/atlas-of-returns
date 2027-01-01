"""Synthetic data in the JST file's format, so tests never need the licensed database."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from atlas import data, validation
from atlas.validation import _synthetic


@pytest.fixture(scope="session")
def jst_frame() -> pd.DataFrame:
    return _synthetic(seed=11, years=80)


@pytest.fixture()
def jst_root(tmp_path: Path, jst_frame: pd.DataFrame, monkeypatch: pytest.MonkeyPatch) -> Path:
    jst_frame.to_excel(tmp_path / data.JST_FILE, index=False)
    monkeypatch.setenv("ATLAS_DATA", str(tmp_path))
    monkeypatch.setattr(validation, "MIN_COUNTRIES", 3)
    data._read.cache_clear()
    return tmp_path
