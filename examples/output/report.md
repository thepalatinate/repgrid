# People in my life (fictional example): analysis

10 elements, 8 constructs, rated 1 (left pole) to 5 (right pole).

## The grid

| # | Left pole | Self | Ideal self | Mother | Father | Sibling | Best friend | Partner | Disliked person | Admired person | Teacher | Right pole |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | Calm under pressure | 4 | 1 | 2 | 4 | 3 | 2 | 2 | 5 | 1 | 2 | Easily rattled |
| C2 | Warm | 2 | 1 | 1 | 4 | 2 | 1 | 1 | 5 | 2 | 3 | Cold |
| C3 | Curious | 1 | 1 | 3 | 4 | 2 | 2 | 2 | 4 | 1 | 1 | Incurious |
| C4 | Spontaneous | 2 | 3 | 5 | 2 | 1 | 2 | 4 | 3 | 4 | 4 | Plans everything |
| C5 | Honest | 2 | 1 | 1 | 3 | 2 | 1 | 1 | 5 | 1 | 2 | Manipulative |
| C6 | Follows through | 4 | 1 | 1 | 3 | 4 | 2 | 2 | 4 | 1 | 1 | Leaves things unfinished |
| C7 | Traditional | 4 | 3 | 1 | 1 | 4 | 4 | 3 | 2 | 3 | 2 | Unconventional |
| C8 | Shows feelings | 4 | 2 | 2 | 5 | 3 | 2 | 1 | 4 | 2 | 3 | Keeps feelings hidden |

## Main dimensions

**Component 1** carries 62% of the variation. One end: Easily rattled, Cold, Manipulative. Other end: Calm under pressure, Warm, Honest.

**Component 2** carries 24% more. One end: Unconventional, Spontaneous, Leaves things unfinished. Other end: Traditional, Plans everything, Follows through.

![Biplot](biplot.png)

## How many dimensions

The first component carries **62%** of the variation. **2** components carry more than random data would (broken-stick baseline, Frontier 1976).

When one dimension carries most of the variation, the person sees people mainly through one lens (tight or simple construing). Variation spread over many dimensions means looser, more complex construing.

| Component | Variance | Random baseline | Meaningful |
|---|---|---|---|
| 1 | 62.2% | 34.0% | yes |
| 2 | 23.6% | 21.5% | yes |
| 3 | 6.4% | 15.2% |  |
| 4 | 4.4% | 11.1% |  |
| 5 | 2.6% | 7.9% |  |
| 6 | 0.3% | 5.4% |  |
| 7 | 0.3% | 3.3% |  |
| 8 | 0.1% | 1.6% |  |

![Scree plot](scree.png)

## Extreme ratings

**35%** of all ratings are at either end of the scale (1 or 5). A high share is often read as polarised, all-or-nothing construing; it also matters *who* is seen in extremes.

| Element | Extreme ratings |
|---|---|
| Ideal self | 62% |
| Mother | 62% |
| Admired person | 50% |
| Partner | 38% |
| Disliked person | 38% |
| Best friend | 25% |
| Teacher | 25% |
| Father | 25% |
| Sibling | 12% |
| Self | 12% |

<details><summary>Extreme ratings by construct</summary>

| # | Construct | Extreme ratings |
|---|---|---|
| C5 | Honest / Manipulative | 60% |
| C2 | Warm / Cold | 50% |
| C6 | Follows through / Leaves things unfinished | 40% |
| C3 | Curious / Incurious | 40% |
| C1 | Calm under pressure / Easily rattled | 30% |
| C4 | Spontaneous / Plans everything | 20% |
| C7 | Traditional / Unconventional | 20% |
| C8 | Shows feelings / Keeps feelings hidden | 20% |

</details>

## Constructs

Share of variation shows how much each construct is used to tell the elements apart.

| # | Construct | Share of variation |
|---|---|---|
| C2 | Warm / Cold | 15.0% |
| C1 | Calm under pressure / Easily rattled | 13.9% |
| C6 | Follows through / Leaves things unfinished | 13.7% |
| C5 | Honest / Manipulative | 12.7% |
| C4 | Spontaneous / Plans everything | 11.9% |
| C8 | Shows feelings / Keeps feelings hidden | 11.6% |
| C3 | Curious / Incurious | 11.0% |
| C7 | Traditional / Unconventional | 10.3% |

### Construct groups

Constructs that move together, so for this person they partly mean the same thing. Each table lists the poles that go together on each side (average-linkage clustering, average |r| ≥ 0.60).

**Group 1** (C1, C6, C5, C8, C2; average |r| = 0.76)

| # | One side | Other side |
|---|---|---|
| C1 | Calm under pressure | Easily rattled |
| C6 | Follows through | Leaves things unfinished |
| C5 | Honest | Manipulative |
| C8 | Shows feelings | Keeps feelings hidden |
| C2 | Warm | Cold |

**Group 2** (C3, C7; average |r| = 0.62)

| # | One side | Other side |
|---|---|---|
| C3 | Curious | Incurious |
| C7 (reversed) | Unconventional | Traditional |

Standing on their own: C4.

**Constructs that move together** (|r| ≥ 0.70). Very high values suggest two constructs work as one:

- C2 and C5: r = +0.94 (same direction)
- C1 and C6: r = +0.87 (same direction)
- C1 and C5: r = +0.87 (same direction)
- C1 and C8: r = +0.82 (same direction)
- C2 and C8: r = +0.80 (same direction)
- C5 and C8: r = +0.76 (same direction)
- C1 and C2: r = +0.75 (same direction)
- C4 and C6: r = -0.73 (opposite direction)

<details><summary>Full correlation matrix</summary>

|  | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 |
|---|---|---|---|---|---|---|---|---|
| C1 | +1.00 | +0.75 | +0.65 | -0.46 | +0.87 | +0.87 | -0.16 | +0.82 |
| C2 | +0.75 | +1.00 | +0.58 | -0.19 | +0.94 | +0.50 | -0.44 | +0.80 |
| C3 | +0.65 | +0.58 | +1.00 | -0.07 | +0.66 | +0.40 | -0.62 | +0.47 |
| C4 | -0.46 | -0.19 | -0.07 | +1.00 | -0.28 | -0.73 | -0.54 | -0.51 |
| C5 | +0.87 | +0.94 | +0.66 | -0.28 | +1.00 | +0.67 | -0.32 | +0.76 |
| C6 | +0.87 | +0.50 | +0.40 | -0.73 | +0.67 | +1.00 | +0.28 | +0.65 |
| C7 | -0.16 | -0.44 | -0.62 | -0.54 | -0.32 | +0.28 | +1.00 | -0.28 |
| C8 | +0.82 | +0.80 | +0.47 | -0.51 | +0.76 | +0.65 | -0.28 | +1.00 |

</details>

## Elements

Distances run from 0 (rated identically) to 1 (opposite on every construct).

**Most alike:**

- Ideal self and Admired person: 0.12
- Self and Sibling: 0.18
- Ideal self and Best friend: 0.20
- Ideal self and Partner: 0.20
- Partner and Admired person: 0.20

**Most different:**

- Ideal self and Disliked person: 0.74
- Disliked person and Admired person: 0.71
- Mother and Disliked person: 0.68
- Partner and Disliked person: 0.68
- Best friend and Disliked person: 0.67

<details><summary>Full distance matrix</summary>

|  | Self | Ideal self | Mother | Father | Sibling | Best friend | Partner | Disliked person | Admired person | Teacher |
|---|---|---|---|---|---|---|---|---|---|---|
| Self | 0.00 | 0.45 | 0.57 | 0.44 | 0.18 | 0.34 | 0.44 | 0.51 | 0.47 | 0.42 |
| Ideal self | 0.45 | 0.00 | 0.32 | 0.62 | 0.41 | 0.20 | 0.20 | 0.74 | 0.12 | 0.27 |
| Mother | 0.57 | 0.32 | 0.00 | 0.56 | 0.55 | 0.40 | 0.25 | 0.68 | 0.29 | 0.31 |
| Father | 0.44 | 0.62 | 0.56 | 0.00 | 0.44 | 0.56 | 0.60 | 0.28 | 0.61 | 0.47 |
| Sibling | 0.18 | 0.41 | 0.55 | 0.44 | 0.00 | 0.27 | 0.41 | 0.52 | 0.45 | 0.44 |
| Best friend | 0.34 | 0.20 | 0.40 | 0.56 | 0.27 | 0.00 | 0.22 | 0.67 | 0.27 | 0.35 |
| Partner | 0.44 | 0.20 | 0.25 | 0.60 | 0.41 | 0.22 | 0.00 | 0.68 | 0.20 | 0.31 |
| Disliked person | 0.51 | 0.74 | 0.68 | 0.28 | 0.52 | 0.67 | 0.68 | 0.00 | 0.71 | 0.57 |
| Admired person | 0.47 | 0.12 | 0.29 | 0.61 | 0.45 | 0.27 | 0.20 | 0.71 | 0.00 | 0.20 |
| Teacher | 0.42 | 0.27 | 0.31 | 0.47 | 0.44 | 0.35 | 0.31 | 0.57 | 0.20 | 0.00 |

</details>

## Self and ideal self

**Self** is closest to: Sibling (0.18), Best friend (0.34), Teacher (0.42).

**Ideal self** is closest to: Admired person (0.12), Partner (0.20), Best friend (0.20).

Distance between Self and Ideal self: **0.45**.

Where they differ, largest gap first:

| # | Construct | Self | Ideal self | Gap |
|---|---|---|---|---|
| C1 | Calm under pressure / Easily rattled | 4 | 1 | 3 |
| C6 | Follows through / Leaves things unfinished | 4 | 1 | 3 |
| C8 | Shows feelings / Keeps feelings hidden | 4 | 2 | 2 |
| C2 | Warm / Cold | 2 | 1 | 1 |
| C4 | Spontaneous / Plans everything | 2 | 3 | 1 |
| C5 | Honest / Manipulative | 2 | 1 | 1 |
| C7 | Traditional / Unconventional | 4 | 3 | 1 |

Rated the same on: C3.

---

A repertory grid maps how one person construes their world at one moment. Treat the numbers as prompts for conversation, not as a test score or diagnosis.
