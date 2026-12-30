# Reproducing the finite-chain results

Start with [the mechanics note](golden-ratio.pdf) for the conjecture or [the circuit note](circuit-crossing.pdf) for the gain sweep. The [cart demonstration](carts.html) is a single offline file with no network dependencies. Save it locally and open it in a browser. Play follows the calculated frequency. Dragging the phase slider pauses the motion.

## Run the checks

The following commands use a POSIX shell from the repository root. A virtual environment keeps these packages separate from the software used for the original notebook.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r results/requirements.txt
python3 results/check.py
```

NumPy and SymPy suffice for the numerical and symbolic checks. ReportLab is used only for figures. The checked-in results were tested with Python 3.12, NumPy 2.3.5, SymPy 1.14.0 and ReportLab 4.4.9.

[check.py](check.py) runs independently of the historical scripts and does the following.

- Builds the free stiffness matrix directly from spring extensions. For every chain length from 2 through 64 it compares all eigenvalues with the closed form at five choices of stiffness, including equal and exchanged springs. The absolute tolerance is 10⁻¹².
- Recomputes the ten-cart table, tests its eigenvectors and signed ratios, and checks the reflection of a one-wall chain. In the two-wall case it checks the central frequencies against the smallest singular value and tests the full circuit matrix at the predicted threshold.
- Compares node and link determinants symbolically in small circuits. It checks the double root and special triple root in the four-site case, the path coefficients for 2 through 32 pairs, and the 66 voltage patterns for 2 through 12 pairs. It also checks the determinant derivative condition using the ordinary transpose.

A successful run prints `PASS` lines and exits with status zero. Run `python3 results/check.py --write` only when deliberately refreshing the table. The default command reads and checks the tracked table.

## Read the ten-cart data

The values 3.59, 8.75 and 0.507 come from [plotter3.py](../plotter3.py). The examples assume N/m, N/m and kg respectively. No measurements or calibration records are implied. The signed ratios for a free chain of equal masses hold for any two positive stiffnesses in this alternating pattern.

| [cart-modes.csv](cart-modes.csv) field | Meaning |
| --- | --- |
| `mode` | Sorted by frequency, starting with rigid translation at 0. |
| `lambda_N_per_m` | Stiffness eigenvalue $\lambda=m(2\pi f)^2$. |
| `frequency_Hz` | Ordinary frequency $f$ under the assumed SI units. |
| `x1` through `x10` | Relative displacement amplitudes with maximum absolute value one. The sign makes $x_3-x_2$ positive when possible. |
| `e23_over_e23` through `e89_over_e23` | Signed changes of the 2–3, 4–5, 6–7 and 8–9 gaps divided by the change of the 2–3 gap. Blank in modes 0 and 5 because the reference amplitude vanishes. |

The demonstration uses an independent recurrence from the left end to reconstruct the mode shapes. It scales each active pattern to 1 mm peak change in the 2–3 gap. Modes 0 and 5 instead use 1 mm peak cart displacement. The drawing magnifies motion separately in each mode.

## Compare the two models

- The mechanics note uses $N$ carts and $\lambda=m\Omega^2$. Its angle $q$ is related to the August note by $\theta=\pi-q$. The original negative cosine sign and the current positive sign give the same eigenvalue list.
- The circuit note uses $n$ pairs, hence $2n$ sites. Its $\omega$ is the dimensionless frequency called `w` in [circuitMatrix.py](../circuitMatrix.py). The new variable $w=1/\omega$ simplifies the determinant. The gain parameter on the plot is $\gamma$, while the quadratic factors use $g=\gamma^2$.
- The free circuit, the one-wall cart example and the matched two-wall example have different boundary conditions. The matched threshold formula uses the two-wall spectrum and a chosen stiffness scale $K_0$. The examples use 1 N/m.
- The July note and [plotter.py](../plotter.py) disagree on the printed frequencies. The new derivation starts with the circuit matrix and obtains the two functions in the plot for $k=1$ and $h=2$. The historical files are unchanged.

## Rebuild the PDFs

Install pdfLaTeX with the standard LaTeX packages, Palatino, Helvetica and Courier support, and Poppler's `pdftocairo`. On Debian these are available through `texlive-latex-extra`, `texlive-fonts-recommended` and `poppler-utils` with their dependencies. The supplied PDFs can be read without those tools.

```sh
python3 results/build.py
```

[build.py](build.py) draws the [vector figures](notes/figures.py), runs two LaTeX passes in a temporary directory, checks pagination and typesetting, and refreshes the PDFs and [README figure](cart-modes.png). The LaTeX sources are [golden-ratio.tex](notes/golden-ratio.tex), [circuit-crossing.tex](notes/circuit-crossing.tex) and [all-real.tex](notes/all-real.tex). They share [style.tex](notes/style.tex).

The build fixes the timestamp for repeatability. Font, TeX and renderer versions can change the binary files. Compare the computed results when working across platforms.

## Optional higher-order checks

See the [review folder](review/README.md) for the proposal, exact-arithmetic scripts and 42-site input data. The two explanatory notes do not depend on the general proof.

## Provenance

Cesar Eduardo Garza's [July](../researchSummary.pdf) and [August](../ResearchSummary2.pdf) notes document the original work. The 2026 analysis was prepared with AI assistance. The unpublished AI draft *The crossing that stays put* informed the circuit analysis, including the voltage pattern and the reduction to a smaller matrix. The derivations and checks needed for the results here are included. No claim of publication priority is made.
