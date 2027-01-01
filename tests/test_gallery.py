from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from atlas import gallery, style


def test_every_item_is_unique_and_registered() -> None:
    names = [i.filename for i in gallery.items()]
    assert len(names) == len(set(names)) >= 20
    assert all(n[:4] in ("d01-", "d02-") for n in names)


def test_norm_centres_zero() -> None:
    assert style.returns_norm()(0.0) == pytest.approx(0.5)


def test_gallery_draws_on_synthetic_data(jst_root: Path, tmp_path: Path) -> None:
    from atlas.gallery import day01

    day01._d.cache_clear()
    day01._p.cache_clear()
    out = tmp_path / "img"
    written = gallery.build(out, only="1", animations=False)
    assert len(written) == sum(i.day == 1 for i in gallery.items())
    assert all(p.stat().st_size > 10_000 for p in written)
    tables = day01.tables()
    assert len(tables) >= 12


def test_chapter_two_draws_on_synthetic_data(jst_frame: pd.DataFrame, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from atlas.gallery import day02

    # three synthetic markets ending in 2020, one of them the USA (the dollar base)
    frame = jst_frame.assign(year=jst_frame["year"] + 2020 - int(jst_frame["year"].max()))
    frame["country"] = frame["country"].replace({"Alpha": "USA"})
    monkeypatch.setattr(day02.data, "jst", lambda root=None: frame.copy())
    caches = (day02._d, day02._p, day02._wealth, day02._erp)
    for f in caches:
        f.cache_clear()
    try:
        for item in gallery.items():
            if item.day == 2 and item.filename != "d02-globalisation.png":  # needs five markets
                assert item.build() is not None
        assert day02.animate_race(tmp_path / "race.gif", step=20).stat().st_size > 1000
        assert len(day02.tables()) >= 15
    finally:
        for f in caches:
            f.cache_clear()
