"""Command line interface: ``repgrid analyze grid.csv``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

from . import __version__
from .analysis import summarize
from .grid import Grid
from .report import markdown_report


def _parse_scale(text: str | None) -> tuple[int | None, int | None]:
    if not text:
        return None, None
    a, b = text.split("-")
    return int(a), int(b)


def _load(args) -> Grid:
    lo, hi = _parse_scale(args.scale)
    path = Path(args.grid)
    if path.suffix.lower() == ".json":
        return Grid.from_json(path)
    return Grid.from_csv(path, lo, hi)


def _default(o):
    if isinstance(o, np.ndarray):
        return o.tolist()
    if hasattr(o, "__dict__"):
        return {**o.__dict__, "size": getattr(o, "size", None)}
    raise TypeError(type(o))


def cmd_analyze(args) -> int:
    grid = _load(args)
    out_dir = Path(args.out) if args.out else None
    biplot_name = None
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        if not args.no_plots:
            try:
                from .plot import biplot, heatmap, scree
                hl = [x for x in (args.self_name, args.ideal) if x]
                biplot(grid, out_dir / "biplot.png", highlight=hl)
                scree(grid, out_dir / "scree.png")
                heatmap(grid, out_dir / "element_distances.png", "elements")
                heatmap(grid, out_dir / "construct_correlations.png", "constructs")
                biplot_name = "biplot.png"
            except ImportError:
                print("matplotlib is not installed; skipping plots "
                      "(pip install 'repgrid[plot]')", file=sys.stderr)

    if args.json:
        text = json.dumps(summarize(grid, args.self_name, args.ideal,
                                    args.group_threshold),
                          default=_default, indent=2)
    else:
        text = markdown_report(grid, args.self_name, args.ideal, biplot_name,
                               args.group_threshold)

    if out_dir:
        name = "summary.json" if args.json else "report.md"
        (out_dir / name).write_text(text, encoding="utf-8")
        print(f"Wrote {out_dir / name}")
    else:
        print(text)
    return 0


def cmd_compare(args) -> int:
    from .compare import compare_grids, comparison_report
    lo, hi = _parse_scale(args.scale)
    grids = []
    for p in (args.before, args.after):
        path = Path(p)
        grids.append(Grid.from_json(path) if path.suffix.lower() == ".json"
                     else Grid.from_csv(path, lo, hi))
    cmp = compare_grids(*grids)
    text = comparison_report(cmp, args.self_name, args.ideal,
                             (args.before_label, args.after_label))
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"Wrote {args.out}")
    else:
        print(text)
    return 0


def cmd_convert(args) -> int:
    grid = _load(args)
    dest = Path(args.dest)
    if dest.suffix.lower() == ".json":
        grid.to_json(dest)
    else:
        grid.to_csv(dest)
    print(f"Wrote {dest}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="repgrid",
                                description="Analyse Kelly repertory grids.")
    p.add_argument("--version", action="version", version=f"repgrid {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    a = sub.add_parser("analyze", aliases=["analyse"], help="analyse a grid file")
    a.add_argument("grid", help="grid file (.csv or .json)")
    a.add_argument("--self", dest="self_name", help="name of the 'self' element")
    a.add_argument("--ideal", help="name of the 'ideal self' element")
    a.add_argument("--scale", help="rating scale such as 1-5 or 1-7 "
                                    "(overrides '# scale:' in the file)")
    a.add_argument("--out", help="folder for report.md and plots "
                                 "(default: print the report)")
    a.add_argument("--group-threshold", type=float, default=0.6,
                   help="average |r| needed for constructs to form a group "
                        "(default 0.6; lower makes bigger, looser groups)")
    a.add_argument("--json", action="store_true", help="output JSON instead of Markdown")
    a.add_argument("--no-plots", action="store_true", help="skip PNG plots")
    a.set_defaults(func=cmd_analyze)

    m = sub.add_parser("compare", help="compare two grids, e.g. before and after")
    m.add_argument("before", help="earlier grid (.csv or .json)")
    m.add_argument("after", help="later grid (.csv or .json)")
    m.add_argument("--self", dest="self_name", help="name of the 'self' element")
    m.add_argument("--ideal", help="name of the 'ideal self' element")
    m.add_argument("--scale", help="rating scale such as 1-5")
    m.add_argument("--before-label", default="Before")
    m.add_argument("--after-label", default="After")
    m.add_argument("--out", help="write the Markdown report to this file")
    m.set_defaults(func=cmd_compare)

    c = sub.add_parser("convert", help="convert between .csv and .json")
    c.add_argument("grid")
    c.add_argument("dest")
    c.add_argument("--scale")
    c.set_defaults(func=cmd_convert)

    args = p.parse_args(argv)
    try:
        return args.func(args)
    except (ValueError, KeyError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
