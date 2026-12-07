"""Plots: a principal component biplot and a distance heatmap.

Matplotlib is imported only when a plot is drawn, so the rest of the
package works without it.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from .analysis import construct_correlations, element_distances, pca
from .grid import Grid


def biplot(grid: Grid, path: str | Path | None = None, highlight=(),
           components=(0, 1), figsize=(9, 8)):
    """Draw elements as points and constructs as pole labels on the first
    two principal components. Returns the matplotlib Figure.
    """
    import matplotlib
    if path is not None:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    res = pca(grid)
    if res.n_components < 2:
        raise ValueError("a biplot needs at least two components")
    a, b = components
    pts = res.element_scores[:, [a, b]]
    load = res.construct_loadings[:, [a, b]]
    reach = np.abs(pts).max() or 1.0
    scale = reach * 1.15

    fig, ax = plt.subplots(figsize=figsize)
    ax.axhline(0, color="#cccccc", lw=0.8, zorder=0)
    ax.axvline(0, color="#cccccc", lw=0.8, zorder=0)

    for i, (left, right) in enumerate(grid.constructs):
        vx, vy = load[i] / (np.linalg.norm(load[i]) or 1) * scale
        strength = np.linalg.norm(load[i])
        alpha = 0.35 + 0.65 * min(1.0, strength / (np.abs(load).max() or 1))
        ax.plot([-vx, vx], [-vy, vy], color="#9aa5b1", lw=0.6, alpha=alpha, zorder=1)
        ax.text(vx, vy, right, fontsize=8, color="#52606d", alpha=alpha,
                ha="left" if vx >= 0 else "right", va="center")
        ax.text(-vx, -vy, left, fontsize=8, color="#52606d", alpha=alpha,
                ha="left" if -vx >= 0 else "right", va="center")

    hl = {h.strip().lower() for h in highlight}
    for j, name in enumerate(grid.elements):
        special = name.strip().lower() in hl
        ax.scatter(*pts[j], s=70 if special else 45, zorder=3,
                   color="#c2410c" if special else "#1d4ed8")
        ax.annotate(name, pts[j], xytext=(6, 6), textcoords="offset points",
                    fontsize=10, weight="bold" if special else "normal", zorder=4)

    ve = res.variance_explained * 100
    ax.set_xlabel(f"Component {a + 1} ({ve[a]:.0f}% of variation)")
    ax.set_ylabel(f"Component {b + 1} ({ve[b]:.0f}% of variation)")
    lim = scale * 1.45
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")
    ax.set_title(grid.topic or "Repertory grid biplot", fontsize=12)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.tight_layout()
    if path is not None:
        fig.savefig(path, dpi=150)
        plt.close(fig)
    return fig


def scree(grid: Grid, path: str | Path | None = None):
    """Scree plot of component variances against the broken-stick
    baseline (variance expected if it were split at random)."""
    import matplotlib
    if path is not None:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from .analysis import dimensionality
    dim = dimensionality(grid)
    keep = dim.variance > 0.0005
    x = np.arange(1, keep.sum() + 1)
    fig, ax = plt.subplots(figsize=(6, 3.6))
    ax.plot(x, dim.variance[keep] * 100, "o-", color="#1d4ed8", label="Your grid")
    ax.plot(x, dim.baseline[keep] * 100, "--", color="#9aa5b1", label="Random baseline")
    ax.set_xlabel("Component")
    ax.set_ylabel("% of variation")
    ax.set_xticks(x)
    ax.set_title(f"{dim.significant} meaningful component"
                 f"{'' if dim.significant == 1 else 's'}", fontsize=11)
    ax.legend(frameon=False)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    if path is not None:
        fig.savefig(path, dpi=150)
        plt.close(fig)
    return fig


def heatmap(grid: Grid, path: str | Path | None = None, kind: str = "elements"):
    """Heatmap of element distances (``kind="elements"``) or construct
    correlations (``kind="constructs"``)."""
    import matplotlib
    if path is not None:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if kind == "elements":
        m, labels, cmap, vmin, vmax = (element_distances(grid), grid.elements,
                                       "Blues_r", 0, 1)
        title = "Element distances (0 = identical)"
    elif kind == "constructs":
        m = construct_correlations(grid)
        labels = [f"C{i + 1}" for i in range(grid.n_constructs)]
        cmap, vmin, vmax = "RdBu", -1, 1
        title = "Construct correlations"
    else:
        raise ValueError("kind must be 'elements' or 'constructs'")

    n = len(labels)
    fig, ax = plt.subplots(figsize=(1.0 + 0.6 * n, 0.8 + 0.6 * n))
    im = ax.imshow(m, cmap=cmap, vmin=vmin, vmax=vmax)
    ax.set_xticks(range(n), labels, rotation=45, ha="right", fontsize=9)
    ax.set_yticks(range(n), labels, fontsize=9)
    for y in range(n):
        for x in range(n):
            v = m[y, x]
            if np.isnan(v):
                continue
            dark = v < 0.35 if kind == "elements" else abs(v) > 0.6
            ax.text(x, y, f"{v:.2f}", ha="center", va="center", fontsize=7,
                    color="white" if dark else "black")
    fig.colorbar(im, ax=ax, shrink=0.8)
    ax.set_title(title, fontsize=11)
    fig.tight_layout()
    if path is not None:
        fig.savefig(path, dpi=150)
        plt.close(fig)
    return fig
