"""Compare two grids from the same person, e.g. before and after therapy.

Kelly meant the grid to track change: rate the same elements on the same
constructs at two times and look at what has moved. Elements are matched
by name and constructs by their poles (ignoring case). A construct whose
poles were entered the other way round is flipped to match.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .analysis import dimensionality, element_distances, extremity
from .grid import Grid


def _key(s: str) -> str:
    return " ".join(s.lower().split())


@dataclass
class GridComparison:
    before: Grid                 # common part of the first grid
    after: Grid                  # common part of the second, aligned to it
    dropped_elements: list[str]
    dropped_constructs: list[str]

    # ------------------------------------------------------------ changes
    def element_shift(self) -> np.ndarray:
        """How far each element has moved, 0 (no change) to 1 (from one
        extreme to the other on every construct)."""
        d = self.after.ratings - self.before.ratings
        return (np.sqrt((d ** 2).sum(axis=0))
                / (np.sqrt(self.before.n_constructs) * self.before.scale_range))

    def construct_change(self) -> np.ndarray:
        """Mean absolute change in ratings on each construct."""
        return np.abs(self.after.ratings - self.before.ratings).mean(axis=1)

    def construct_stability(self) -> np.ndarray:
        """Correlation of each construct's ratings between the two grids.
        High: the construct sorts people the same way. Low or negative:
        its use or meaning has changed. NaN if either has no variation."""
        out = []
        for a, b in zip(self.before.ratings, self.after.ratings):
            if a.std() == 0 or b.std() == 0:
                out.append(np.nan)
            else:
                out.append(float(np.corrcoef(a, b)[0, 1]))
        return np.array(out)

    def overall_shift(self) -> float:
        d = self.after.ratings - self.before.ratings
        return float(np.sqrt((d ** 2).mean()) / self.before.scale_range)

    def distance(self, a: str, b: str) -> tuple[float, float]:
        """Distance between two elements before and after."""
        out = []
        for g in (self.before, self.after):
            d = element_distances(g)
            out.append(float(d[g.element_index(a), g.element_index(b)]))
        return out[0], out[1]


def compare_grids(before: Grid, after: Grid) -> GridComparison:
    if before.scale_min != after.scale_min or before.scale_max != after.scale_max:
        raise ValueError("the two grids use different rating scales")

    a_el = {_key(e): j for j, e in enumerate(after.elements)}
    common_e = [(j, a_el[_key(e)]) for j, e in enumerate(before.elements) if _key(e) in a_el]
    dropped_e = [e for e in before.elements if _key(e) not in a_el]
    dropped_e += [e for e in after.elements
                  if _key(e) not in {_key(x) for x in before.elements}]

    a_con = {}
    for i, (l, r) in enumerate(after.constructs):
        a_con[(_key(l), _key(r))] = (i, False)
        a_con.setdefault((_key(r), _key(l)), (i, True))
    common_c, dropped_c = [], []
    for i, (l, r) in enumerate(before.constructs):
        hit = a_con.get((_key(l), _key(r)))
        if hit:
            common_c.append((i, *hit))
        else:
            dropped_c.append(f"{l} / {r}")
    matched_after = {k for _, k, _ in common_c}
    dropped_c += [f"{l} / {r}" for k, (l, r) in enumerate(after.constructs)
                  if k not in matched_after]

    if len(common_e) < 3 or len(common_c) < 2:
        raise ValueError(
            f"the grids share {len(common_e)} elements and {len(common_c)} constructs; "
            "a comparison needs at least 3 elements and 2 constructs in common "
            "(matched by name, ignoring case)")

    bj = [j for j, _ in common_e]
    aj = [k for _, k in common_e]
    b_rat = before.ratings[np.ix_([i for i, _, _ in common_c], bj)]
    a_rows = []
    for _, k, flip in common_c:
        row = after.ratings[k, aj]
        a_rows.append(after.scale_min + after.scale_max - row if flip else row)
    elements = [before.elements[j] for j in bj]
    constructs = [before.constructs[i] for i, _, _ in common_c]
    g_before = Grid(elements, constructs, b_rat, before.scale_min, before.scale_max,
                    before.topic)
    g_after = Grid(elements, constructs, np.array(a_rows), before.scale_min,
                   before.scale_max, after.topic)
    return GridComparison(g_before, g_after, dropped_e, dropped_c)


def _table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    return "\n".join(out + ["| " + " | ".join(r) + " |" for r in rows])


def comparison_report(cmp: GridComparison, self_name: str | None = None,
                      ideal_name: str | None = None,
                      labels: tuple[str, str] = ("Before", "After")) -> str:
    b, a = cmp.before, cmp.after
    lb, la = labels
    lines = ["# Grid comparison", "",
             f"Comparing {b.n_elements} elements and {b.n_constructs} constructs "
             f"that appear in both grids. Overall change: "
             f"**{cmp.overall_shift():.2f}** (0 = identical ratings, 1 = every "
             "rating moved from one end of the scale to the other).", ""]
    if cmp.dropped_elements or cmp.dropped_constructs:
        lines.append("Left out because they appear in only one grid: "
                     + "; ".join(cmp.dropped_elements + cmp.dropped_constructs) + ".")
        lines.append("")

    # headline indices (changes are worked out from the rounded values shown)
    def delta(x0: float, x1: float, places: int, unit: str = "") -> str:
        d = round(round(x1, places) - round(x0, places), places)
        return ("0" if d == 0 else f"{d:+.{places}f}") + unit

    rows = []
    if self_name and ideal_name:
        d0, d1 = cmp.distance(self_name, ideal_name)
        rows.append([f"{self_name} to {ideal_name} distance", f"{d0:.2f}", f"{d1:.2f}",
                     delta(d0, d1, 2)])
    db, da = dimensionality(b), dimensionality(a)
    rows.append(["First component share", f"{db.first_component * 100:.0f}%",
                 f"{da.first_component * 100:.0f}%",
                 delta(db.first_component * 100, da.first_component * 100, 0, " pts")])
    rows.append(["Meaningful components", str(db.significant), str(da.significant),
                 delta(db.significant, da.significant, 0)])
    eb, ea = extremity(b), extremity(a)
    rows.append(["Extreme ratings", f"{eb.overall * 100:.0f}%", f"{ea.overall * 100:.0f}%",
                 delta(eb.overall * 100, ea.overall * 100, 0, " pts")])
    lines += ["## Key indices", "", _table(["", lb, la, "Change"], rows), "",
              "A shrinking self to ideal-self distance is the classic sign of change "
              "in therapy. A falling first-component share or fewer extreme ratings "
              "suggest construing has become less one-dimensional or less polarised.", ""]

    if self_name and ideal_name:
        si, ii = b.element_index(self_name), b.element_index(ideal_name)
        rows = []
        for c in range(b.n_constructs):
            g0 = abs(b.ratings[c, si] - b.ratings[c, ii])
            g1 = abs(a.ratings[c, si] - a.ratings[c, ii])
            if g0 or g1:
                rows.append((g1 - g0, [f"C{c + 1}", b.construct_label(c), f"{g0:g}", f"{g1:g}",
                                       "0" if g1 == g0 else f"{g1 - g0:+g}"]))
        if rows:
            rows.sort(key=lambda t: t[0])
            lines += [f"## Gap between {self_name} and {ideal_name}, by construct", "",
                      "Negative change means the gap has closed.", "",
                      _table(["#", "Construct", lb, la, "Change"], [r for _, r in rows]), ""]

    shift = cmp.element_shift()
    lines += ["## Which people moved", "",
              "How far each element moved across all constructs (0 = no change).", ""]
    lines += [_table(["Element", "Shift"],
                     [[b.elements[j], f"{shift[j]:.2f}"] for j in np.argsort(-shift)]), ""]

    change, stab = cmp.construct_change(), cmp.construct_stability()
    lines += ["## Which constructs changed", "",
              "Mean change is how much ratings moved on average. Stability is the "
              "correlation between the two times: low or negative means the construct "
              "now sorts people differently, so its meaning or use may have shifted.", ""]
    lines += [_table(["#", "Construct", "Mean change", "Stability"],
                     [[f"C{i + 1}", b.construct_label(i), f"{change[i]:.2f}",
                       "—" if np.isnan(stab[i]) else f"{stab[i]:+.2f}"]
                      for i in np.argsort(-change)]), ""]
    lines += ["---", "", "Change in a grid is a prompt for conversation about what has "
              "shifted and why, not a measure of outcome on its own.", ""]
    return "\n".join(lines)
