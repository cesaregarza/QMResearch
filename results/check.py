"""Reproduce the mechanics and circuit examples without running the 2019 scripts."""

import argparse
import csv
import io
from math import cos, pi, sqrt
from pathlib import Path

import numpy as np
import sympy as sp

HERE = Path(__file__).resolve().parent
CSV = HERE / "cart-modes.csv"

# Numbers from plotter3.py. SI units are an assumption for the frequency example.
A, B, MASS = 3.59, 8.75, 0.507


def stiffness(count, a, b, ends=(0.0, 0.0)):
    """D maps displacements to signed extensions of nearest-neighbor springs."""
    differences = np.diff(np.eye(count), axis=0)
    springs = np.resize(np.array([a, b], dtype=float), count - 1)
    matrix = differences.T @ (springs[:, None] * differences)
    matrix[0, 0] += ends[0]
    matrix[-1, -1] += ends[1]
    return matrix


def free_spectrum(count, a, b):
    """Stiffness eigenvalues, with angle convention +2ab cos(q)."""
    j = np.arange(1, (count + 1) // 2)
    q = 2 * pi * j / count
    offset = np.sqrt((a - b)**2 + 4 * a * b * np.cos(q / 2)**2)
    special = [0.0] if count % 2 else [0.0, 2 * a]
    return np.sort(np.concatenate((special, a + b - offset, a + b + offset)))


def cart_modes():
    """Ascending free modes. Choose the sign by the first joining spring, if active."""
    lam, vectors = np.linalg.eigh(stiffness(10, A, B))
    lam[0] = 0.0  # rigid translation, exact for free ends
    for i, v in enumerate(vectors.T):
        join = np.diff(v)[1::2]
        if i in (0, 5):
            np.testing.assert_allclose(join, 0, atol=1e-12)
            sign = np.sign(v[0])
            ratio = None
        else:
            sign = np.sign(join[0])
            ratio = join / join[0]
        yield i, lam[i], sqrt(lam[i] / MASS) / (2*pi), sign * v / max(abs(v)), ratio


def cart_csv():
    buf = io.StringIO()
    rows = csv.writer(buf, lineterminator="\n")
    rows.writerow(["mode", "lambda_N_per_m", "frequency_Hz"]
                  + [f"x{i}" for i in range(1, 11)]
                  + ["e23_over_e23", "e45_over_e23", "e67_over_e23", "e89_over_e23"])
    for i, value, hz, vec, ratios in cart_modes():
        numbers = [value, hz, *vec, *([] if ratios is None else ratios)]
        row = [f"{0.0 if abs(x) < 5e-10 else x:.9f}" for x in numbers]
        rows.writerow([i] + row + ([""] * 4 if ratios is None else []))
    return buf.getvalue()


def check_table(data):
    """Ignore last-digit differences between LAPACK builds, but check every cell."""
    actual = list(csv.reader(io.StringIO(CSV.read_text(encoding="utf-8"))))
    expected = list(csv.reader(io.StringIO(data)))
    if len(expected) != len(actual) or actual[0] != expected[0]:
        raise ArithmeticError("Wrong row count or header in cart-modes.csv")
    for row, target in zip(actual[1:], expected[1:]):
        if len(row) != len(target) or row[0] != target[0]:
            raise ArithmeticError("Missing columns or modes in cart-modes.csv")
        for header, val, ref in zip(expected[0][1:], row[1:], target[1:]):
            if ref == val:
                continue
            if not ref or not val or not abs(float(val) - float(ref)) <= 1.1e-9:
                raise ArithmeticError(f"Stale cart-modes.csv at mode {target[0]}, {header}")


def check_mechanics():
    # Include odd and even lengths, swapped ends, uniform and unequal constants.
    pairs = [(A, B), (B, A), (1., 1.), (.5, 7.), (7., .5)]
    worst = 0
    for count in range(2, 65):
        for a, b in pairs:
            direct = np.linalg.eigvalsh(stiffness(count, a, b))
            formula = free_spectrum(count, a, b)
            np.testing.assert_allclose(direct, formula, rtol=0, atol=1e-12)
            worst = max(worst, max(abs(direct - formula)))
    print(f"PASS  {63 * len(pairs)} free spectra, largest absolute error {worst:.2e}")

    phi = (1 + sqrt(5)) / 2
    for i, value, hz, vec, ratios in cart_modes():
        np.testing.assert_allclose(stiffness(10, A, B) @ vec, value * vec, atol=1e-12)
        if ratios is None:
            continue
        q = min(i, 10-i) * pi / 5
        pattern = np.sin(np.arange(1, 5) * q)
        np.testing.assert_allclose(ratios, pattern / pattern[0], atol=1e-12)
        if i in (1, 3):
            r = phi if i == 1 else 1 - phi
            np.testing.assert_allclose(ratios, [1, r, r, 1], atol=1e-12)
            print(f"PASS  mode {i} at {hz:.7f} Hz, middle / outer = {r:+.9f}")

    # Reflection of a one-wall setup leaves the spectrum unchanged.
    left, modes_l = np.linalg.eigh(stiffness(10, A, B, (B, 0)))
    right, modes_r = np.linalg.eigh(stiffness(10, A, B, (0, B)))
    np.testing.assert_allclose(left, right, atol=1e-12)
    np.testing.assert_allclose(modes_l**2, modes_r[::-1]**2, atol=1e-12)
    middle = np.argmin(abs(left - A - B))
    weights = modes_l[:, middle]**2
    hz = sqrt(left[middle] / MASS) / (2*pi)
    np.testing.assert_allclose(hz, .7852194, rtol=0, atol=5e-8)
    np.testing.assert_allclose(weights[0], .8317, rtol=0, atol=5e-5)
    np.testing.assert_allclose(weights[-1], .000112, rtol=0, atol=5e-7)
    print(f"PASS  one-wall mode {hz:.7f} Hz, end weights "
          f"{100*weights[0]:.4f}% and {100*weights[-1]:.4f}%")

    # With both end springs equal to B, the off-diagonal block has singular
    # values sigma. Its smallest value determines the first active threshold.
    for count in (8, 20):
        mat = stiffness(count, A, B, (B, B))
        n = count // 2
        vals = np.linalg.eigvalsh(mat)[n-1:n+1]
        sigma = np.linalg.svd(mat[::2, 1::2], compute_uv=False)[-1]
        np.testing.assert_allclose(vals, A+B+np.array([-sigma, sigma]), atol=1e-12)
        threshold = sqrt(1+vals[1]) - sqrt(1+vals[0])
        # The first double root has y = sqrt(D^2 - sigma^2). Check the full
        # circuit there without diagonalizing the spring matrix again.
        y = sqrt((1+A+B)**2 - sigma**2)
        signs = np.diag([-1, 1]*n)
        pencil = (y-1)*np.eye(count) - mat + 1j*threshold*sqrt(y)*signs
        last = np.linalg.svd(pencil, compute_uv=False)[-2:]
        if last[1] > 1e-11 or last[0] < 1e-6:
            raise ArithmeticError("Expected a single null vector at the matched threshold")
        freqs = np.sqrt(vals/MASS)/(2*pi)
        print(f"PASS  {count:2d} carts, matched ends, {freqs[0]:.7f} and {freqs[1]:.7f} Hz,"
              f" reciprocal spacing {1/np.diff(freqs)[0]:.1f} s, gamma {threshold:.8f}")


def node_determinant(k, links, y, z):
    """Direct node recurrence with z = i*gamma*w. No link reduction."""
    edges = [0, k]
    for h in links:
        edges.extend((h, k))
    edges.append(0)
    prev, cur = 0, 1
    for i, (left, right) in enumerate(zip(edges, edges[1:])):
        diag = y - 1 - left - right + (-z if i % 2 == 0 else z)
        prev, cur = cur, sp.expand(diag * cur - left**2 * prev)
    return cur


def link_determinant(k, links, y, gy):
    """Reduced determinant. The last argument represents gamma^2 * y."""
    F = (y - 1 - k)**2 + gy - k**2
    prev, cur = 0, 1
    for h in links:
        prev, cur = cur, (F/h - 2*(y-1-k))*cur - k**2*prev
    return F * sp.prod(links) * cur


def check_circuits():
    y, z, h, k, g = sp.symbols("y z h k g")
    q = sp.Rational
    for pair_k, links in ((k, []), (k, [h]), (q(3, 2), [2, 5]),
                          (1, [q(1, 5), 4, q(7, 2)])):
        direct = node_determinant(pair_k, links, y, z)
        reduced = link_determinant(pair_k, links, y, -z**2)
        if sp.cancel(direct - reduced) != 0:
            raise ArithmeticError("Node and link determinants disagree")
    four = node_determinant(1, [h], y, z).subs(z**2, -g*y)
    F = y**2 + (g - 4)*y + 3
    if sp.expand(four - F*(F-2*h*(y-2))) != 0:
        raise ArithmeticError("Four-site reduction failed")
    fixed = four.subs(g, q(1, 2))
    if sp.expand(fixed - (y-2)**2*(y-q(3, 2))*(y-q(3, 2)-2*h)) != 0:
        raise ArithmeticError("Wrong pinned root")
    if sp.factor(fixed.subs(h, q(1, 4)) / (y-2)**3).subs(y, 2) != q(1, 2):
        raise ArithmeticError("Wrong order at h=1/4")
    onsets = [4 - 2*sqrt(3), 8 - 2*sqrt(11)]
    if not .5 < onsets[0] < onsets[1]:
        raise ArithmeticError("Wrong order of crossings")
    print(f"PASS  exact circuit identities, gamma at crossing {sqrt(.5):.7f}, "
          f"first complex pair above {sqrt(min(onsets)):.7f}")

    # The undetermined coefficients in the 2019 circuit table are the
    # eigenvalues of the path on the n-1 joining capacitors.
    for n in range(2, 33):
        side = np.diag(np.ones(n-2), 1)
        coeffs = 2*np.cos(np.arange(1, n)*pi/n)
        np.testing.assert_allclose(np.linalg.eigvalsh(side+side.T), coeffs[::-1],
                                   rtol=0, atol=1e-12)
    print("PASS  cosine coefficients on 31 uniform circuits")

    # Directly test the complex null vector, including non-palindromic chains.
    for n in range(2, 13):
        k0 = 1.25
        edges = np.resize([k0, 1.], 2*n-1)
        edges[1::2] = np.linspace(.3, 3.7, n-1)
        diff = np.diff(np.eye(2*n), axis=0)
        cap = np.eye(2*n) + diff.T @ (edges[:, None] * diff)
        signs = np.diag([-1, 1]*n)
        for j in range(1, n):
            angle = j*pi/n
            Y = 1 + k0 - k0*cos(angle)
            gamma = k0*np.sin(angle)/sqrt(Y)
            powers = np.arange(1, 2*n+1)//2
            v = np.exp(1j*angle*powers)
            T = Y*np.eye(2*n) - cap + 1j*gamma*sqrt(Y)*signs
            np.testing.assert_allclose(T @ v, 0, atol=1e-12)
            derivative = 2*sqrt(Y)*np.eye(2*n) + 1j*gamma*signs
            # T is complex symmetric, so use the ordinary transpose.
            np.testing.assert_allclose(v.T @ derivative @ v, 0, atol=1e-12)
    print("PASS  66 pinned voltage patterns on chains of 2 to 12 pairs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="refresh cart-modes.csv")
    args = parser.parse_args()
    check_mechanics()
    check_circuits()
    data = cart_csv()
    if args.write:
        CSV.write_text(data, encoding="utf-8")
    check_table(data)
    print("PASS  ten-cart table matches the model")


if __name__ == "__main__":
    main()
