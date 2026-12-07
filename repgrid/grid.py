"""The Grid data structure and its file formats."""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np


@dataclass
class Grid:
    """A repertory grid: constructs (rows) x elements (columns).

    ``ratings[i, j]`` is element ``j`` rated on construct ``i``, where
    ``scale_min`` means "close to the left pole" and ``scale_max`` means
    "close to the right pole".
    """

    elements: list[str]
    constructs: list[tuple[str, str]]
    ratings: np.ndarray
    scale_min: int = 1
    scale_max: int = 5
    topic: str = ""
    notes: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.ratings = np.asarray(self.ratings, dtype=float)
        n_c, n_e = len(self.constructs), len(self.elements)
        if self.ratings.shape != (n_c, n_e):
            raise ValueError(
                f"ratings has shape {self.ratings.shape}, expected "
                f"({n_c} constructs, {n_e} elements)"
            )
        if self.scale_max <= self.scale_min:
            raise ValueError("scale_max must be greater than scale_min")
        if np.isnan(self.ratings).any():
            raise ValueError("ratings contain missing values")
        lo, hi = self.ratings.min(), self.ratings.max()
        if lo < self.scale_min or hi > self.scale_max:
            raise ValueError(
                f"ratings range {lo:g}-{hi:g} falls outside the scale "
                f"{self.scale_min}-{self.scale_max}"
            )
        if len(set(self.elements)) != len(self.elements):
            raise ValueError("element names must be unique")

    # ------------------------------------------------------------------ basics
    @property
    def n_constructs(self) -> int:
        return len(self.constructs)

    @property
    def n_elements(self) -> int:
        return len(self.elements)

    @property
    def scale_range(self) -> int:
        return self.scale_max - self.scale_min

    def construct_label(self, i: int) -> str:
        left, right = self.constructs[i]
        return f"{left} / {right}"

    def element_index(self, name: str) -> int:
        """Find an element by name, ignoring case and surrounding spaces."""
        key = name.strip().lower()
        for j, e in enumerate(self.elements):
            if e.strip().lower() == key:
                return j
        raise KeyError(f"no element called {name!r}; elements are {self.elements}")

    def reversed_construct(self, i: int) -> "Grid":
        """Return a copy with construct ``i`` flipped (poles and ratings)."""
        ratings = self.ratings.copy()
        ratings[i] = self.scale_min + self.scale_max - ratings[i]
        constructs = list(self.constructs)
        constructs[i] = (constructs[i][1], constructs[i][0])
        return Grid(self.elements[:], constructs, ratings, self.scale_min,
                    self.scale_max, self.topic, dict(self.notes))

    # --------------------------------------------------------------------- CSV
    @classmethod
    def from_csv(cls, path: str | Path, scale_min: int | None = None,
                 scale_max: int | None = None) -> "Grid":
        """Read a grid CSV.

        Layout: a header ``left_pole,right_pole,<element 1>,<element 2>,...``
        then one row per construct. Lines starting with ``#`` are comments;
        ``# scale: 1-7`` and ``# topic: ...`` are read as settings.
        """
        text = Path(path).read_text(encoding="utf-8-sig")
        return cls.from_csv_text(text, scale_min, scale_max)

    @classmethod
    def from_csv_text(cls, text: str, scale_min: int | None = None,
                      scale_max: int | None = None) -> "Grid":
        settings: dict[str, str] = {}
        data_lines: list[str] = []
        for line in text.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.startswith("#"):
                body = stripped.lstrip("#").strip()
                if ":" in body:
                    k, v = body.split(":", 1)
                    settings[k.strip().lower()] = v.strip()
                continue
            data_lines.append(line)
        rows = list(csv.reader(data_lines))
        if len(rows) < 2:
            raise ValueError("a grid CSV needs a header row and at least one construct")
        header = [h.strip() for h in rows[0]]
        if len(header) < 4:
            raise ValueError("header must be left_pole,right_pole and at least two elements")
        elements = header[2:]
        constructs, ratings = [], []
        for n, row in enumerate(rows[1:], start=2):
            row = [c.strip() for c in row]
            if len(row) != len(header):
                raise ValueError(f"construct row {n} has {len(row)} cells, expected {len(header)}")
            constructs.append((row[0], row[1]))
            try:
                ratings.append([float(x) for x in row[2:]])
            except ValueError as exc:
                raise ValueError(f"construct row {n}: {exc}") from None
        if "scale" in settings and (scale_min is None or scale_max is None):
            a, b = settings["scale"].replace(" ", "").split("-")
            scale_min = int(a) if scale_min is None else scale_min
            scale_max = int(b) if scale_max is None else scale_max
        return cls(elements, constructs, np.array(ratings),
                   scale_min if scale_min is not None else 1,
                   scale_max if scale_max is not None else 5,
                   settings.get("topic", ""))

    def to_csv(self, path: str | Path) -> None:
        Path(path).write_text(self.to_csv_text(), encoding="utf-8")

    def to_csv_text(self) -> str:
        import io
        buf = io.StringIO()
        if self.topic:
            buf.write(f"# topic: {self.topic}\n")
        buf.write(f"# scale: {self.scale_min}-{self.scale_max}\n")
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(["left_pole", "right_pole", *self.elements])
        for (left, right), row in zip(self.constructs, self.ratings):
            w.writerow([left, right, *[_fmt(x) for x in row]])
        return buf.getvalue()

    # -------------------------------------------------------------------- JSON
    def to_dict(self) -> dict:
        return {
            "topic": self.topic,
            "scale": [self.scale_min, self.scale_max],
            "elements": self.elements,
            "constructs": [{"left": l, "right": r} for l, r in self.constructs],
            "ratings": self.ratings.tolist(),
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Grid":
        lo, hi = d.get("scale", [1, 5])
        return cls(list(d["elements"]),
                   [(c["left"], c["right"]) for c in d["constructs"]],
                   np.array(d["ratings"], dtype=float), int(lo), int(hi),
                   d.get("topic", ""))

    @classmethod
    def from_json(cls, path: str | Path) -> "Grid":
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))

    def to_json(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "Grid":
        """Load a grid from .csv or .json, chosen by extension."""
        p = Path(path)
        if p.suffix.lower() == ".json":
            return cls.from_json(p)
        return cls.from_csv(p)


def _fmt(x: float) -> str:
    return str(int(x)) if float(x).is_integer() else f"{x:g}"


def make_grid(elements: Sequence[str], constructs: Iterable[tuple[str, str]],
              ratings, scale: tuple[int, int] = (1, 5), topic: str = "") -> Grid:
    """Convenience constructor."""
    return Grid(list(elements), list(constructs), np.asarray(ratings, float),
                scale[0], scale[1], topic)
