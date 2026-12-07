"""repgrid: elicit and analyse George Kelly's repertory grids."""

__version__ = "0.1.0"

from .analysis import (ConstructGroup, PCAResult, closest_pairs,  # noqa: E402
                       component_poles, construct_correlations,
                       construct_groups, construct_variation,
                       element_distances, element_gaps, most_distant_pairs,
                       nearest_elements, pca, related_constructs, summarize)
from .grid import Grid, make_grid  # noqa: E402
from .report import markdown_report  # noqa: E402

__all__ = [
    "Grid", "make_grid", "PCAResult", "pca", "element_distances",
    "closest_pairs", "most_distant_pairs", "construct_correlations",
    "related_constructs", "construct_groups", "ConstructGroup", "construct_variation", "component_poles",
    "element_gaps", "nearest_elements", "summarize", "markdown_report",
]
