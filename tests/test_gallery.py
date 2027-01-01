from __future__ import annotations

from pathlib import Path

import pytest

from atlas import gallery, style


def test_every_item_is_unique_and_registered() -> None:
    names = [i.filename for i in gallery.items()]
    assert len(names) == len(set(names)) >= 20
    assert all(n.startswith("d01-") for n in names)


def test_norm_centres_zero() -> None:
    assert style.returns_norm()(0.0) == pytest.approx(0.5)


def test_gallery_draws_on_synthetic_data(jst_root: Path, tmp_path: Path) -> None:
    from atlas.gallery import day01

    day01._d.cache_clear()
    day01._p.cache_clear()
    out = tmp_path / "img"
    written = gallery.build(out, only="1", animations=False)
    assert len(written) == len(gallery.items())
    assert all(p.stat().st_size > 10_000 for p in written)
    tables = day01.tables()
    assert len(tables) >= 12
