"""Command line: ``atlas data fetch|list``, ``atlas gallery``, ``atlas validate``."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from . import __version__, data


def _data(args: argparse.Namespace) -> int:
    if args.action == "fetch":  # pragma: no cover - network
        print(f"wrote {data.fetch()}")
        return 0
    root = data.data_root()
    print(f"data root: {root}")
    entries = data.manifest(root)
    for name in [data.JST_FILE]:
        state = "present" if (root / name).exists() else "missing"
        sha = entries.get(name, {}).get("sha256", "")[:12]
        print(f"  {name:<24} {state:<8} {sha}")
    return 0


def _gallery(args: argparse.Namespace) -> int:
    from . import gallery

    if args.markdown:
        print(gallery.markdown())
        return 0
    for path in gallery.build(args.out, only=args.only, animations=not args.no_animations):
        print(f"wrote {path}")
    return 0


def _validate(args: argparse.Namespace) -> int:
    from . import validation

    checks = validation.run(fast=args.fast)
    for c in checks:
        print(f"[{c.status}] {c.name}: {c.detail}")
    failed = sum(c.status == "FAIL" for c in checks)
    print(f"{len(checks)} checks, {failed} failed")
    return 1 if failed else 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="atlas", description="Atlas of Returns: 150 years of markets, drawn.")
    parser.add_argument("--version", action="version", version=f"atlas {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    d = sub.add_parser("data", help="fetch or list the source files")
    d.add_argument("action", choices=["fetch", "list"])
    d.set_defaults(func=_data)

    g = sub.add_parser("gallery", help="draw the charts")
    g.add_argument("--out", default="docs/images")
    g.add_argument("--only", help="one file name (d01-hero.png) or a chapter number")
    g.add_argument("--no-animations", action="store_true")
    g.add_argument("--markdown", action="store_true", help="print the gallery index instead")
    g.set_defaults(func=_gallery)

    v = sub.add_parser("validate", help="run the model and data checks")
    v.add_argument("--fast", action="store_true")
    v.set_defaults(func=_validate)

    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")  # Windows consoles cannot print every path
    result: int = args.func(args)
    return result


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
