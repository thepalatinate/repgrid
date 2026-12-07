# repgrid

Elicit and analyse **George Kelly's repertory grids** in two ways:

- **In the browser.** A web app runs the whole interview: choose elements, compare them three at a time, rate everyone, and see the results. It needs no install, and nothing leaves your browser.
- **In Python.** A small library and command line tool for analysing grid files: element distances, construct correlations, principal components, self versus ideal-self gaps, biplots and a plain-language Markdown report.

The two share a CSV format, so you can collect a grid in the browser and analyse it in Python.

**Try the web app:** https://thepalatinate.github.io/repgrid/

---

## What is a repertory grid?

Kelly's personal construct theory (1955) holds that each of us makes sense of the world through our own bipolar **constructs**, such as *warm vs. distant* or *takes risks vs. plays it safe*. The repertory grid brings these to the surface:

1. **Choose a topic.** For example, people in your life, jobs, or options in a decision.
2. **Choose elements.** These are 6 to 12 examples within the topic. Kelly's classic version uses role titles such as *self, ideal self, mother, father, someone you dislike, someone you admire*.
3. **Elicit constructs.** Present three elements at a time and ask: *"In what important way are two of these alike and different from the third?"* Each answer gives a construct with two poles.
4. **Rate.** Score every element on every construct, for example from 1 (left pole) to 5 (right pole).
5. **Analyse.** Look at which constructs move together, which elements are seen as alike, the main underlying dimensions, and where *self* sits relative to *ideal self*.

## Web app

Open `docs/index.html` in any browser, or use the GitHub Pages link above.

- Elements can use Kelly's classic roles or your own.
- Triads are chosen so that every element gets compared.
- Ratings are entered one construct at a time, with large tap targets that work on phones.
- Results include a biplot, a self vs. ideal-self comparison, a scree plot with a random baseline, extreme ratings, construct groups and salience, correlations and a distance matrix.
- **Change over time:** open a second grid from another time point to see what has shifted.
- You can save and load your grid as **CSV** or **JSON**. Your work also autosaves in the browser's local storage.

## Python

```bash
pip install "git+https://github.com/thepalatinate/repgrid.git#egg=repgrid[plot]"
```

### Command line

```bash
repgrid analyze examples/people.csv --self "Self" --ideal "Ideal self" --out results/
```

This writes `results/report.md`, `biplot.png`, `scree.png`, `element_distances.png` and `construct_correlations.png`.

To compare two grids from the same person, for example before and after therapy:

```bash
repgrid compare examples/people.csv examples/people_after.csv --self "Self" --ideal "Ideal self"
```

Elements are matched by name and constructs by their poles. If a construct's poles were entered the other way round, it is flipped to match.

You can also:

- leave out `--out` to print the report
- add `--json` to get machine-readable output
- use `repgrid convert grid.csv grid.json` to switch formats

### Library

```python
from repgrid import Grid, pca, element_distances, construct_correlations, element_gaps
from repgrid.plot import biplot

g = Grid.from_csv("examples/people.csv")

element_distances(g)            # E x E, 0 = identical, 1 = opposite everywhere
construct_correlations(g)       # C x C Pearson r
res = pca(g)                    # variance_explained, element_scores, construct_loadings
element_gaps(g, "Self", "Ideal self")   # largest differences first
biplot(g, "biplot.png", highlight=["Self", "Ideal self"])
```

### Grid file format

```csv
# topic: People in my life
# scale: 1-5
left_pole,right_pole,Self,Ideal self,Mother,Father
Calm under pressure,Easily rattled,4,1,2,4
Warm,Cold,2,1,1,4
```

- The header row is `left_pole,right_pole`, followed by one column per element.
- Each row after that is one construct. A rating at the bottom of the scale means close to the left pole; a rating at the top means close to the right pole.
- Lines starting with `#` are comments. `# scale:` and `# topic:` are read as settings.

## The analyses

| Analysis | What it tells you |
|---|---|
| **Element distances** | Euclidean distance across all constructs, scaled from 0 to 1. This shows who is seen as alike. |
| **Construct correlations** | Pearson *r* between constructs. Very high values (\|r\| ≥ 0.9) suggest two constructs work as one for this person. |
| **Construct groups** | Average-linkage clustering on 1 − \|r\|. Constructs that move together are grouped, with the poles that go together lined up on each side. Mirror-image constructs are reversed to fit. The threshold can be adjusted: use `--group-threshold` in Python or the selector in the web app (default: average \|r\| ≥ 0.6). |
| **Construct variation** | Each construct's share of total variation. This shows which constructs the person uses most. |
| **Principal components** | SVD of the construct-centred grid, following Slater's INGRID. The first component is usually the person's main way of seeing things. |
| **Self vs. ideal self** | The distance between the two, and construct-by-construct gaps. This shows where the person wants to change. A large gap is usually read as dissatisfaction with oneself. |
| **How many dimensions** | The first component's share of the variation, and how many components carry more than random data would (broken-stick baseline, Frontier 1976). A dominant first component suggests tight or one-dimensional construing; variation spread across many components suggests looser, more complex construing. |
| **Extreme ratings** | The share of ratings at either end of the scale, overall and for each element and construct. A high share is often read as polarised, all-or-nothing construing. Who is seen in extremes matters too. |
| **Change over time** | Compares two grids with the same people and constructs, for example before and after therapy. It reports the change in self to ideal-self distance, dimensionality and extremity; how far each person moved; and how much each construct changed and how stable it stayed. |

Python and the web app use the same calculations and give the same results on the example grid.

## Reading

- Kelly, G. A. (1955). *The Psychology of Personal Constructs* (Vols. 1–2). Norton. Reprinted by Routledge in 1991.
- Kelly, G. A. (1969). The autobiography of a theory. In B. Maher (Ed.), *Clinical Psychology and Personality: The Selected Papers of George Kelly*. Wiley.
- Fransella, F., Bell, R., & Bannister, D. (2004). *A Manual for Repertory Grid Technique* (2nd ed.). Wiley.
- Jankowicz, D. (2004). *The Easy Guide to Repertory Grids*. Wiley.
- For heavier research use, see [OpenRepGrid](https://openrepgrid.org/), an R package (Heckmann, 2024, *JOSS*).

## A note on use

A grid maps how one person construes their world at one moment. It is a tool for reflection and conversation, not a psychological test or a diagnosis.

## Development

```bash
pip install -e ".[dev]"
pytest
```

The example data in `examples/` is fictional.

## License

MIT
