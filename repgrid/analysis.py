"""Standard repertory grid analyses.

All functions take a :class:`~repgrid.grid.Grid` and return plain NumPy
arrays or small dataclasses, so they are easy to test and to reuse.
The methods follow Fransella, Bell & Bannister (2004), *A Manual for
Repertory Grid Technique* (2nd ed.).
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

import numpy as np

from .grid import Grid


# --------------------------------------------------------------- distances
def element_distances(grid: Grid, metric: str = "euclidean",
                      normalize: bool = True) -> np.ndarray:
    """Distances between every pair of elements across all constructs.

    ``metric`` is ``"euclidean"`` or ``"manhattan"``. With ``normalize``
    the result is divided by the largest distance the scale allows, so
    0 means rated identically everywhere and 1 means opposite extremes
    on every construct.
    """
    r = grid.ratings
    diff = r[:, :, None] - r[:, None, :]          # C x E x E
    if metric == "euclidean":
        d = np.sqrt((diff ** 2).sum(axis=0))
        max_d = np.sqrt(grid.n_constructs) * grid.scale_range
    elif metric == "manhattan":
        d = np.abs(diff).sum(axis=0)
        max_d = grid.n_constructs * grid.scale_range
    else:
        raise ValueError("metric must be 'euclidean' or 'manhattan'")
    return d / max_d if normalize else d


def closest_pairs(grid: Grid, n: int = 5) -> list[tuple[str, str, float]]:
    """The ``n`` most similar pairs of elements (normalised Euclidean)."""
    d = element_distances(grid)
    pairs = [(grid.elements[a], grid.elements[b], float(d[a, b]))
             for a, b in combinations(range(grid.n_elements), 2)]
    return sorted(pairs, key=lambda p: p[2])[:n]


def most_distant_pairs(grid: Grid, n: int = 5) -> list[tuple[str, str, float]]:
    d = element_distances(grid)
    pairs = [(grid.elements[a], grid.elements[b], float(d[a, b]))
             for a, b in combinations(range(grid.n_elements), 2)]
    return sorted(pairs, key=lambda p: -p[2])[:n]


# ------------------------------------------------------------ correlations
def construct_correlations(grid: Grid) -> np.ndarray:
    """Pearson correlations between constructs (C x C).

    A construct on which every element got the same rating has no
    variance; its correlations are returned as NaN.
    """
    r = grid.ratings
    centered = r - r.mean(axis=1, keepdims=True)
    norms = np.sqrt((centered ** 2).sum(axis=1))
    with np.errstate(invalid="ignore", divide="ignore"):
        c = (centered @ centered.T) / np.outer(norms, norms)
    zero = norms == 0
    c[zero, :] = np.nan
    c[:, zero] = np.nan
    np.fill_diagonal(c, np.where(zero, np.nan, 1.0))
    return c


def related_constructs(grid: Grid, threshold: float = 0.7
                       ) -> list[tuple[int, int, float]]:
    """Pairs of constructs whose |r| is at least ``threshold``.

    Very high correlations often mean two constructs are, for this
    person, one and the same way of seeing things.
    """
    c = construct_correlations(grid)
    out = []
    for a, b in combinations(range(grid.n_constructs), 2):
        if not np.isnan(c[a, b]) and abs(c[a, b]) >= threshold:
            out.append((a, b, float(c[a, b])))
    return sorted(out, key=lambda t: -abs(t[2]))


@dataclass
class ConstructGroup:
    """Constructs that move together.

    ``members`` holds ``(construct index, flipped)`` pairs. When ``flipped``
    is true the construct runs the opposite way to the group's anchor, so
    its right pole belongs with the anchor's left pole.
    """

    members: list[tuple[int, bool]]
    mean_abs_r: float

    @property
    def indices(self) -> list[int]:
        return [i for i, _ in self.members]

    def sides(self, grid: Grid) -> tuple[list[str], list[str]]:
        """The poles on each side of the group, oriented to the anchor."""
        one, other = [], []
        for i, flipped in self.members:
            left, right = grid.constructs[i]
            if flipped:
                left, right = right, left
            one.append(left)
            other.append(right)
        return one, other


def construct_groups(grid: Grid, threshold: float = 0.6
                     ) -> list[ConstructGroup]:
    """Group constructs by how closely their ratings move together.

    Average-linkage clustering on the distance ``1 - |r|``: two clusters
    merge while the average absolute correlation between their members is
    at least ``threshold``. Constructs that join no group are left out.
    Groups are sorted by size, then by how tightly they hang together.
    """
    corr = construct_correlations(grid)
    absr = np.abs(np.nan_to_num(corr, nan=0.0))
    valid = [i for i in range(grid.n_constructs) if not np.isnan(corr[i, i])]
    clusters: list[list[int]] = [[i] for i in valid]

    def link(a: list[int], b: list[int]) -> float:
        return float(np.mean([absr[i, j] for i in a for j in b]))

    while len(clusters) > 1:
        best, pair = -1.0, None
        for x, y in combinations(range(len(clusters)), 2):
            s = link(clusters[x], clusters[y])
            if s > best:
                best, pair = s, (x, y)
        if best < threshold or pair is None:
            break
        x, y = pair
        clusters[x] = clusters[x] + clusters[y]
        del clusters[y]

    groups = []
    for members in clusters:
        if len(members) < 2:
            continue
        # anchor: the construct most strongly tied to the rest of its group
        anchor = max(members, key=lambda i: sum(absr[i, j] for j in members if j != i))
        ordered = [anchor] + sorted((i for i in members if i != anchor),
                                    key=lambda i: -absr[anchor, i])
        oriented = [(i, bool(corr[anchor, i] < 0)) for i in ordered]
        pairs = [absr[i, j] for i, j in combinations(members, 2)]
        groups.append(ConstructGroup(oriented, float(np.mean(pairs))))
    return sorted(groups, key=lambda g: (-len(g.members), -g.mean_abs_r))


def construct_variation(grid: Grid) -> np.ndarray:
    """Share of the grid's total variation carried by each construct (%).

    Constructs with a big share are the ones the person uses most to
    tell elements apart.
    """
    r = grid.ratings
    ss = ((r - r.mean(axis=1, keepdims=True)) ** 2).sum(axis=1)
    total = ss.sum()
    return np.zeros_like(ss) if total == 0 else 100 * ss / total


# -------------------------------------------------------------------- PCA
@dataclass
class PCAResult:
    """Principal components of the construct-centred grid.

    ``element_scores[j, k]`` places element ``j`` on component ``k``.
    ``construct_loadings[i, k]`` says how construct ``i`` lines up with
    component ``k`` (unit-length direction vectors).
    """

    variance_explained: np.ndarray      # fraction per component
    singular_values: np.ndarray
    element_scores: np.ndarray          # E x K
    construct_loadings: np.ndarray      # C x K

    @property
    def n_components(self) -> int:
        return len(self.singular_values)


def pca(grid: Grid) -> PCAResult:
    """Singular value decomposition of the grid after centring each
    construct on its mean (Slater's INGRID approach).

    Signs are made deterministic: on each component, the construct with
    the largest absolute loading gets a positive loading.
    """
    x = grid.ratings - grid.ratings.mean(axis=1, keepdims=True)
    u, s, vt = np.linalg.svd(x, full_matrices=False)
    for k in range(len(s)):
        if u[np.argmax(np.abs(u[:, k])), k] < 0:
            u[:, k] *= -1
            vt[k] *= -1
    total = (s ** 2).sum()
    var = (s ** 2) / total if total > 0 else np.zeros_like(s)
    return PCAResult(var, s, (s[:, None] * vt).T, u)


def component_poles(grid: Grid, result: PCAResult, k: int = 0, n: int = 3
                    ) -> tuple[list[str], list[str]]:
    """Describe component ``k`` by its strongest constructs.

    Returns the poles that make up the positive end and the negative end.
    A positive loading means elements with *high* ratings (the right
    pole) score positive, so the right pole goes on the positive side.
    """
    load = result.construct_loadings[:, k]
    order = np.argsort(-np.abs(load))[:n]
    pos, neg = [], []
    for i in order:
        left, right = grid.constructs[i]
        if load[i] >= 0:
            pos.append(right)
            neg.append(left)
        else:
            pos.append(left)
            neg.append(right)
    return pos, neg


# ------------------------------------------------------- clinical indices
def broken_stick(n: int) -> np.ndarray:
    """Expected share of variance for each of ``n`` components if the
    variance were split at random (the broken-stick model used by
    Frontier, 1976, as a baseline for scree plots)."""
    return np.array([sum(1.0 / i for i in range(k, n + 1)) / n
                     for k in range(1, n + 1)])


@dataclass
class Dimensionality:
    """How many dimensions a person's construing uses.

    A large ``first_component`` share means construing is dominated by
    one dimension ("tight" or simple construing). ``significant`` counts
    components whose variance beats the broken-stick baseline.
    """

    variance: np.ndarray        # share per component (0-1)
    baseline: np.ndarray        # broken-stick share per component
    significant: int

    @property
    def first_component(self) -> float:
        return float(self.variance[0])


def dimensionality(grid: Grid) -> Dimensionality:
    var = pca(grid).variance_explained
    base = broken_stick(len(var))
    sig = 0
    for v, b in zip(var, base):
        if v > b:
            sig += 1
        else:
            break
    return Dimensionality(var, base, sig)


@dataclass
class Extremity:
    """Share of ratings at either end of the scale.

    A high share is often read as polarised, all-or-nothing construing.
    """

    overall: float
    by_element: np.ndarray
    by_construct: np.ndarray


def extremity(grid: Grid) -> Extremity:
    r = grid.ratings
    ext = (r == grid.scale_min) | (r == grid.scale_max)
    return Extremity(float(ext.mean()), ext.mean(axis=0), ext.mean(axis=1))


# -------------------------------------------------------- self vs. others
@dataclass
class Gap:
    construct: int
    label: str
    a: float
    b: float

    @property
    def size(self) -> float:
        return abs(self.a - self.b)


def element_gaps(grid: Grid, a: str, b: str) -> list[Gap]:
    """Construct-by-construct differences between two elements,
    largest first. Typical use: ``element_gaps(g, "Self", "Ideal self")``.
    """
    ia, ib = grid.element_index(a), grid.element_index(b)
    gaps = [Gap(i, grid.construct_label(i), float(grid.ratings[i, ia]),
                float(grid.ratings[i, ib])) for i in range(grid.n_constructs)]
    return sorted(gaps, key=lambda g: -g.size)


def nearest_elements(grid: Grid, name: str, n: int = 3
                     ) -> list[tuple[str, float]]:
    """The ``n`` elements closest to ``name``."""
    j = grid.element_index(name)
    d = element_distances(grid)[j]
    order = [k for k in np.argsort(d) if k != j][:n]
    return [(grid.elements[k], float(d[k])) for k in order]


# ---------------------------------------------------------------- summary
def summarize(grid: Grid, self_name: str | None = None,
              ideal_name: str | None = None,
              group_threshold: float = 0.6) -> dict:
    """Run every analysis and return the results as one dictionary."""
    res = pca(grid)
    out: dict = {
        "n_elements": grid.n_elements,
        "n_constructs": grid.n_constructs,
        "scale": (grid.scale_min, grid.scale_max),
        "variance_explained": res.variance_explained.tolist(),
        "construct_variation": construct_variation(grid).tolist(),
        "closest_pairs": closest_pairs(grid),
        "most_distant_pairs": most_distant_pairs(grid),
        "related_constructs": related_constructs(grid),
        "construct_groups": construct_groups(grid, group_threshold),
        "group_threshold": group_threshold,
        "dimensionality": dimensionality(grid),
        "extremity": extremity(grid),
        "component_1": component_poles(grid, res, 0),
    }
    if res.n_components > 1:
        out["component_2"] = component_poles(grid, res, 1)
    if self_name:
        out["self_nearest"] = nearest_elements(grid, self_name)
    if ideal_name:
        out["ideal_nearest"] = nearest_elements(grid, ideal_name)
    if self_name and ideal_name:
        d = element_distances(grid)
        out["self_ideal_distance"] = float(
            d[grid.element_index(self_name), grid.element_index(ideal_name)])
        out["self_ideal_gaps"] = element_gaps(grid, self_name, ideal_name)
    return out
