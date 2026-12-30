# Review draft · Higher-order crossings

[Keeping every frequency real](all-real.pdf) is an AI-generated proof proposal. It needs independent mathematical review. The 2019 work supplied the circuit model. The general construction and the numerical designs here are later developments.

**Question.** Can a free chain of identical resonator pairs have an exceptional point of any chosen order while all the other frequencies are real and simple at the tuned gain?

The proposed argument joins two copies of a finite chain through a weak capacitor. It then adjusts the internal links to hold the desired multiplicity. The explicit seed and the three 42-site designs below use different parameter values.

## Check the examples

Run these commands from the repository root with Python 3.9 or later. Both scripts use only the standard library. All accept or reject decisions use exact arithmetic.

```sh
python3 results/review/first_join.py
python3 results/review/verify.py
```

- [first_join.py](first_join.py) checks one step of the construction. Two twelve-site chains produce an order-six point on 24 sites with 18 other simple positive roots in $y=1/\omega^2$. The step needs a very small link.
- [verify.py](verify.py) verifies the rational order-four seed, then certifies three designs on 42 sites. It uses rational enclosures around solutions, signs on intervals and a direct check of the node determinant. This supplies finite examples. The claim for every order depends on the argument on pages 2–6.

| 42-site design | Order at $y=27$ | Other simple positive roots | Approximate largest / smallest joining capacitance |
| --- | ---: | ---: | ---: |
| Reconstructed from the earlier draft | 12 | 30 | 78,388.82 |
| Revised link values | 12 | 30 | 15.9922 |
| Higher order | 13 | 29 | 20.1951 |

For the revised order-12 design the exact upper bound is **less than 16**. The ratio describes component sizes. It says nothing about how precisely each component needs to be made. The proof concerns a single tuned value of gain. It does not establish stability over a gain sweep, experimental feasibility or a minimal site count.

## Inspect the inputs

[links.csv](links.csv) holds approximate centers, with joining capacitors numbered from 1 through 20. An adjustable entry belongs to the set of variables solved for in the corresponding certified box. The exact values are specified by that system of equations and enclosure. Decimal entries alone generally lose the exact multiplicity.

Recompute and compare the table on a POSIX system with

```sh
python3 results/review/verify.py --csv > /tmp/qm-links.csv
cmp results/review/links.csv /tmp/qm-links.csv
```

The [source](../notes/all-real.tex) credits the unpublished AI draft *The crossing that stays put* for the reduction, starting example, initial 42-site design and question. The scripts include the data required to run the checks independently. See the [reproduction guide](../README.md) to rebuild the notes.
