"""Plain-language Markdown report of a grid analysis."""

from __future__ import annotations

import numpy as np

from .analysis import (construct_correlations, construct_variation,
                       element_distances, summarize)
from .grid import Grid


def _table(header: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(header) + " |",
           "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out)


def markdown_report(grid: Grid, self_name: str | None = None,
                    ideal_name: str | None = None,
                    biplot_path: str | None = None,
                    group_threshold: float = 0.6) -> str:
    s = summarize(grid, self_name, ideal_name, group_threshold)
    ve = np.array(s["variance_explained"]) * 100
    lines: list[str] = []
    title = grid.topic or "Repertory grid"
    lines += [f"# {title}: analysis", "",
              f"{grid.n_elements} elements, {grid.n_constructs} constructs, "
              f"rated {grid.scale_min} (left pole) to {grid.scale_max} (right pole).", ""]

    # the grid itself
    lines += ["## The grid", ""]
    header = ["#", "Left pole", *grid.elements, "Right pole"]
    rows = []
    for i, (l, r) in enumerate(grid.constructs):
        rows.append([f"C{i + 1}", l, *[f"{v:g}" for v in grid.ratings[i]], r])
    lines += [_table(header, rows), ""]

    # main dimensions
    lines += ["## Main dimensions", ""]
    pos, neg = s["component_1"]
    lines.append(f"**Component 1** carries {ve[0]:.0f}% of the variation. "
                 f"One end: {', '.join(pos)}. Other end: {', '.join(neg)}.")
    if "component_2" in s:
        pos2, neg2 = s["component_2"]
        lines.append("")
        lines.append(f"**Component 2** carries {ve[1]:.0f}% more. "
                     f"One end: {', '.join(pos2)}. Other end: {', '.join(neg2)}.")
    lines.append("")
    if biplot_path:
        lines += [f"![Biplot]({biplot_path})", ""]

    # dimensionality
    dim = s["dimensionality"]
    lines += ["## How many dimensions", "",
              f"The first component carries **{dim.first_component * 100:.0f}%** "
              f"of the variation. **{dim.significant}** component"
              f"{'' if dim.significant == 1 else 's'} carry more than random "
              "data would (broken-stick baseline, Frontier 1976).", "",
              "When one dimension carries most of the variation, the person sees "
              "people mainly through one lens (tight or simple construing). Variation "
              "spread over many dimensions means looser, more complex construing.", ""]
    rows = [[str(k + 1), f"{v * 100:.1f}%", f"{b * 100:.1f}%", "yes" if k < dim.significant else ""]
            for k, (v, b) in enumerate(zip(dim.variance, dim.baseline)) if v > 0.0005]
    lines += [_table(["Component", "Variance", "Random baseline", "Meaningful"], rows), ""]
    if biplot_path:
        lines += ["![Scree plot](scree.png)", ""]

    # extremity
    ex = s["extremity"]
    lines += ["## Extreme ratings", "",
              f"**{ex.overall * 100:.0f}%** of all ratings are at either end of the "
              f"scale ({grid.scale_min} or {grid.scale_max}). A high share is often read "
              "as polarised, all-or-nothing construing; it also matters *who* is seen "
              "in extremes.", ""]
    order = np.argsort(-ex.by_element)
    lines += [_table(["Element", "Extreme ratings"],
                     [[grid.elements[j], f"{ex.by_element[j] * 100:.0f}%"] for j in order]), ""]
    order = np.argsort(-ex.by_construct)
    lines += ["<details><summary>Extreme ratings by construct</summary>", "",
              _table(["#", "Construct", "Extreme ratings"],
                     [[f"C{i + 1}", grid.construct_label(i), f"{ex.by_construct[i] * 100:.0f}%"]
                      for i in order]), "", "</details>", ""]

    # constructs
    lines += ["## Constructs", "",
              "Share of variation shows how much each construct is used to tell "
              "the elements apart.", ""]
    cv = s["construct_variation"]
    rows = [[f"C{i + 1}", grid.construct_label(i), f"{cv[i]:.1f}%"]
            for i in np.argsort(cv)[::-1]]
    lines += [_table(["#", "Construct", "Share of variation"], rows), ""]

    groups = s["construct_groups"]
    if groups:
        lines += ["### Construct groups", "",
                  "Constructs that move together, so for this person they partly "
                  "mean the same thing. Each table lists the poles that go together "
                  "on each side (average-linkage clustering, average "
                  f"|r| ≥ {group_threshold:.2f}).", ""]
        grouped = set()
        for n, g in enumerate(groups, start=1):
            one, other = g.sides(grid)
            ids = ", ".join(f"C{i + 1}" for i in g.indices)
            grouped.update(g.indices)
            lines += [f"**Group {n}** ({ids}; average |r| = {g.mean_abs_r:.2f})", ""]
            lines += [_table(["#", "One side", "Other side"],
                             [[f"C{i + 1}" + (" (reversed)" if f else ""), a, b]
                              for (i, f), a, b in zip(g.members, one, other)]), ""]
        alone = [f"C{i + 1}" for i in range(grid.n_constructs) if i not in grouped]
        if alone:
            lines += [f"Standing on their own: {', '.join(alone)}.", ""]

    if s["related_constructs"]:
        lines += ["**Constructs that move together** (|r| ≥ 0.70). Very high "
                  "values suggest two constructs work as one:", ""]
        for a, b, r in s["related_constructs"]:
            how = "same direction" if r > 0 else "opposite direction"
            lines.append(f"- C{a + 1} and C{b + 1}: r = {r:+.2f} ({how})")
        lines.append("")

    corr = construct_correlations(grid)
    rows = [[f"C{i + 1}", *["—" if np.isnan(v) else f"{v:+.2f}" for v in corr[i]]]
            for i in range(grid.n_constructs)]
    lines += ["<details><summary>Full correlation matrix</summary>", "",
              _table(["", *[f"C{i + 1}" for i in range(grid.n_constructs)]], rows),
              "", "</details>", ""]

    # elements
    lines += ["## Elements", "",
              "Distances run from 0 (rated identically) to 1 (opposite on every construct).", "",
              "**Most alike:**", ""]
    lines += [f"- {a} and {b}: {d:.2f}" for a, b, d in s["closest_pairs"]]
    lines += ["", "**Most different:**", ""]
    lines += [f"- {a} and {b}: {d:.2f}" for a, b, d in s["most_distant_pairs"]]
    lines.append("")
    d = element_distances(grid)
    rows = [[e, *[f"{v:.2f}" for v in d[j]]] for j, e in enumerate(grid.elements)]
    lines += ["<details><summary>Full distance matrix</summary>", "",
              _table(["", *grid.elements], rows), "", "</details>", ""]

    # self and ideal
    if self_name or ideal_name:
        lines += ["## Self and ideal self", ""]
    if "self_nearest" in s:
        near = ", ".join(f"{e} ({v:.2f})" for e, v in s["self_nearest"])
        lines += [f"**{self_name}** is closest to: {near}.", ""]
    if "ideal_nearest" in s:
        near = ", ".join(f"{e} ({v:.2f})" for e, v in s["ideal_nearest"])
        lines += [f"**{ideal_name}** is closest to: {near}.", ""]
    if "self_ideal_gaps" in s:
        lines += [f"Distance between {self_name} and {ideal_name}: "
                  f"**{s['self_ideal_distance']:.2f}**.", ""]
        rows = [[f"C{g.construct + 1}", g.label, f"{g.a:g}", f"{g.b:g}", f"{g.size:g}"]
                for g in s["self_ideal_gaps"] if g.size > 0]
        if rows:
            lines += ["Where they differ, largest gap first:", "",
                      _table(["#", "Construct", self_name, ideal_name, "Gap"], rows), ""]
        same = [f"C{g.construct + 1}" for g in s["self_ideal_gaps"] if g.size == 0]
        if same:
            lines += [f"Rated the same on: {', '.join(same)}.", ""]

    lines += ["---", "",
              "A repertory grid maps how one person construes their world at one "
              "moment. Treat the numbers as prompts for conversation, not as a "
              "test score or diagnosis.", ""]
    return "\n".join(lines)
