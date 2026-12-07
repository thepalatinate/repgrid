from pathlib import Path

import numpy as np
import pytest

from repgrid import (Grid, construct_correlations, construct_groups,
                     construct_variation,
                     element_distances, element_gaps, make_grid,
                     markdown_report, nearest_elements, pca,
                     related_constructs, summarize)
from repgrid.cli import main

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "people.csv"


@pytest.fixture
def small():
    return make_grid(
        ["A", "B", "C", "D"],
        [("warm", "cold"), ("calm", "tense"), ("kind", "cruel")],
        [[1, 2, 4, 5],
         [1, 1, 5, 5],
         [5, 4, 2, 1]],
    )


def test_load_example():
    g = Grid.from_csv(EXAMPLE)
    assert g.n_elements == 10
    assert g.n_constructs == 8
    assert (g.scale_min, g.scale_max) == (1, 5)
    assert g.topic.startswith("People")


def test_csv_roundtrip(tmp_path, small):
    p = tmp_path / "g.csv"
    small.to_csv(p)
    g2 = Grid.from_csv(p)
    assert g2.elements == small.elements
    assert g2.constructs == small.constructs
    np.testing.assert_array_equal(g2.ratings, small.ratings)


def test_json_roundtrip(tmp_path, small):
    p = tmp_path / "g.json"
    small.to_json(p)
    g2 = Grid.load(p)
    np.testing.assert_array_equal(g2.ratings, small.ratings)


def test_validation():
    with pytest.raises(ValueError):
        make_grid(["A", "B"], [("x", "y")], [[1, 9]])          # off scale
    with pytest.raises(ValueError):
        make_grid(["A", "B"], [("x", "y")], [[1, 2, 3]])       # wrong shape
    with pytest.raises(ValueError):
        make_grid(["A", "A"], [("x", "y")], [[1, 2]])          # duplicate


def test_distances(small):
    d = element_distances(small)
    assert d.shape == (4, 4)
    np.testing.assert_allclose(np.diag(d), 0)
    np.testing.assert_allclose(d, d.T)
    # A and D are opposite extremes on every construct
    assert d[0, 3] == pytest.approx(1.0)
    assert d[0, 1] < d[0, 2]


def test_manhattan(small):
    d = element_distances(small, metric="manhattan", normalize=False)
    assert d[0, 3] == 12


def test_correlations(small):
    c = construct_correlations(small)
    assert c[0, 1] > 0.9
    assert c[0, 2] < -0.9
    assert related_constructs(small, 0.9)


def test_construct_groups():
    # C1 and C2 move together, C3 is their mirror image, C4 is unrelated
    g = make_grid(
        ["A", "B", "C", "D", "E"],
        [("warm", "cold"), ("kind", "cruel"), ("harsh", "gentle"), ("tall", "short")],
        [[1, 2, 3, 4, 5],
         [1, 2, 3, 5, 5],
         [5, 4, 3, 2, 1],
         [3, 1, 5, 1, 3]],
    )
    groups = construct_groups(g)
    assert len(groups) == 1
    grp = groups[0]
    assert sorted(grp.indices) == [0, 1, 2]
    flipped = dict(grp.members)
    assert flipped[2] != flipped[0]          # the mirror construct is reversed
    one, other = grp.sides(g)
    side = dict(zip(grp.indices, one))
    # "harsh" belongs with "cold" and "cruel", so it is on their side
    assert ({side[0], side[2]} == {"warm", "gentle"}
            or {side[0], side[2]} == {"cold", "harsh"})
    assert grp.mean_abs_r > 0.9


def test_groups_in_report():
    g = Grid.from_csv(EXAMPLE)
    assert construct_groups(g)
    assert "### Construct groups" in markdown_report(g)


def test_constant_construct_gives_nan():
    g = make_grid(["A", "B", "C"], [("x", "y"), ("p", "q")], [[3, 3, 3], [1, 2, 5]])
    c = construct_correlations(g)
    assert np.isnan(c[0, 1])
    assert construct_variation(g)[0] == 0


def test_pca_reconstructs(small):
    res = pca(small)
    assert res.variance_explained.sum() == pytest.approx(1.0)
    x = small.ratings - small.ratings.mean(axis=1, keepdims=True)
    rebuilt = res.construct_loadings @ res.element_scores.T
    np.testing.assert_allclose(rebuilt, x, atol=1e-9)
    # sign rule: largest loading on each component is positive
    for k in range(res.n_components):
        col = res.construct_loadings[:, k]
        assert col[np.argmax(np.abs(col))] > 0


def test_gaps_and_nearest():
    g = Grid.from_csv(EXAMPLE)
    gaps = element_gaps(g, "self", "Ideal Self")
    assert gaps[0].size >= gaps[-1].size
    near = nearest_elements(g, "Ideal self", 2)
    assert len(near) == 2 and near[0][0] != "Ideal self"


def test_reverse_construct(small):
    flipped = small.reversed_construct(0)
    assert flipped.constructs[0] == ("cold", "warm")
    np.testing.assert_allclose(element_distances(flipped), element_distances(small))


def test_summary_and_report():
    g = Grid.from_csv(EXAMPLE)
    s = summarize(g, "Self", "Ideal self")
    assert 0 < s["self_ideal_distance"] < 1
    md = markdown_report(g, "Self", "Ideal self")
    assert "Self and ideal self" in md
    assert "Component 1" in md


def test_cli(tmp_path, capsys):
    assert main(["analyze", str(EXAMPLE), "--self", "Self", "--ideal",
                 "Ideal self", "--out", str(tmp_path / "out")]) == 0
    assert (tmp_path / "out" / "report.md").exists()
    assert main(["analyze", str(EXAMPLE), "--json"]) == 0
    assert '"variance_explained"' in capsys.readouterr().out
    assert main(["analyze", str(EXAMPLE), "--self", "Nobody"]) == 1
