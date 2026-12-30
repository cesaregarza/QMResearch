# QMResearch

**Why does the golden ratio appear in a straight line of springs?**

> The appearance of the golden ratio $\phi$ for the case $n=5$ is especially intriguing, as it may point towards a geometric explanation.

[Cesar Eduardo Garza, July 2019](https://github.com/cesaregarza/QMResearch/blob/6bdf420888008056a6e11136ab345a42b7b32bb0/researchSummary.tex#L244)

The original project studied resonators with alternating gain and loss. A proposed lab experiment translated the lattice into equal carts connected by alternating springs. Five pairs of resonators became ten carts. The same four numbers appeared in both calculations.

## See both roots in the motion

Watch the four colored springs that connect neighboring pairs. If the first stretches by 1 mm, the next stretches by about **1.618 mm** in mode 1. In mode 3 it **shortens by about 0.618 mm**. These signed ratios are the two roots of $r^2-r-1=0$.

![Ten free carts in two normal modes. The four signed ratios are 1, 1.618, 1.618, 1 in mode 1 and 1, −0.618, −0.618, 1 in mode 3.](results/cart-modes.png)

**[Read the illustrated proof](results/golden-ratio.pdf)** · [Explore the ten modes offline](results/carts.html) · [Inspect the values](results/cart-modes.csv)

Download the HTML file and open it in a browser. Select **1**, **3**, then **5**. In mode 5 the carts oscillate while all four colored springs keep their lengths.

## Two results from the 2019 questions

| Note | What it explains |
| --- | --- |
| [The golden ratio on a lab track](results/golden-ratio.pdf) · 4 pages | The cosine formula for odd and even chains, the geometry of five pairs, and a proposed camera test. |
| [The crossing before the transition](results/circuit-crossing.pdf) · 4 pages | Why the circuit has one voltage pattern at a crossing near 0.7071, before the first complex pair appears above 0.7321. Page 2 resolves a discrepancy between the printed formula and the plotting code. |

The figures and frequencies are predictions of ideal models. The cart experiment would test passive motion. Observing the active transition requires gain and loss.

## Reproduce the results

From the repository root in a Python environment, run

```sh
python3 -m pip install -r results/requirements.txt
python3 results/check.py
```

The checks compare 315 spring spectra with the formula and test the circuit identities and voltage patterns. The [reproduction guide](results/README.md) explains the assumptions, data columns and PDF build.

## Separate research draft

[Keeping every frequency real](results/review/all-real.pdf) proposes a construction for exceptional points of arbitrary order. The general proof needs independent review. [Exact checks and data](results/review/) cover specific examples, including two 42-site chains with orders 12 and 13.

## Original research archive

- **July 12, 2019** · [Research Summary](researchSummary.pdf) · [Circuit matrix](circuitMatrix.py) · [Frequency plot](plotter.py)
- **August 8, 2019** · [Eigenvalues of Alternating Spring Systems](ResearchSummary2.pdf) · [Spring matrix](springMatrix.py) · [Boundary calculations](plotter3.py)
- [Exploratory notebook](EigenTests.ipynb) · [Complete 2019 snapshot](https://github.com/cesaregarza/QMResearch/tree/6bdf420888008056a6e11136ab345a42b7b32bb0)

The 2019 notes, code and notebook are preserved as written. The 2026 follow-up in [results](results/) was prepared with AI assistance. The original conjecture and calculations are credited to Cesar Eduardo Garza.
