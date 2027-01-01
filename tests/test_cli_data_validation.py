from __future__ import annotations

from pathlib import Path

import pytest

from atlas import cli, data, validation


def test_jst_reads_the_atlas_columns(jst_root: Path) -> None:
    d = data.jst()
    assert list(d.columns) == data.JST_COLUMNS
    assert d["country"].nunique() == 3


def test_jst_missing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        data.jst(tmp_path)


def test_manifest_records_hash(jst_root: Path) -> None:
    data.record(data.JST_FILE, data.JST_URL)
    entry = data.manifest()[data.JST_FILE]
    assert entry["sha256"] == data.sha256(jst_root / data.JST_FILE)


def test_validation_passes_on_synthetic_data(jst_root: Path) -> None:
    checks = validation.run()
    # the synthetic panel has no USA, so that one check skips
    assert all(c.status in ("PASS", "SKIP") for c in checks), [c for c in checks if c.status == "FAIL"]
    assert sum(c.status == "PASS" for c in checks) >= 12


def test_validation_skips_without_data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ATLAS_DATA", str(tmp_path))
    statuses = {c.status for c in validation.run()}
    assert statuses == {"PASS", "SKIP"}


def test_cli(jst_root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["data", "list"]) == 0
    assert "present" in capsys.readouterr().out
    assert cli.main(["validate", "--fast"]) == 0
    assert cli.main(["gallery", "--markdown"]) == 0
    assert "d01-hero.png" in capsys.readouterr().out
