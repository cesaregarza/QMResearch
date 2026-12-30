#!/usr/bin/env python3
"""Exact checks for the research note 'Keeping every frequency real'.

Run with Python 3.9 or later. No third-party packages or network needed.
The script reads no files and prints a report. Pass --csv to write link values
with 65 decimal places to stdout instead. Decimal values are approximations.
The exact designs are specified by the unique solutions in the certified boxes.

The finite checks support the examples. The induction in the note is analytic.
All accept/reject decisions use integers or rational numbers.
"""
import csv
import sys
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from itertools import permutations
from math import prod
from typing import NamedTuple


class Design(NamedTuple):
    name: str
    order: int
    digits: int
    seed: tuple
    adjustable: tuple       # one-based indices
    positive_cuts: tuple
    span_limit: int


CASES = (
    Design(
        'draft-page-17', 12, 8,
        (-76142641, -185011525, -6974311, 376012455, 129082318,
         585377575, -199985835, -105076606, 533636281, 173780606,
         210664433, 21846678, -148250334, -136113296, -199986602,
         -199989981, -77892109, -145630056, 362973540, -124051026),
        (20, 17, 12, 11, 2, 7, 3, 5, 10, 19),
        tuple(Q(z, 100) for z in
              (15, 35, 50, 64, 70, 90, 130, 180, 260, 320, 400, 480, 600))
        + (100, 21500, 25000, 32000), 78389),
    Design(
        'revised-12', 12, 14,
        (-147659687458841, -150901462405481, -135604597886, 420478508247936,
         134644619131238, 585193876848521, -148388281965347, -150901462405481,
         585193876848521, 124787497814644, 277807008412182, 40441512956884,
         -114140502233660, -150901462405481, -150901462405481, -150901462405481,
         -131314680110984, -150901462405481, 338292830190235, -150901462405481),
        (19, 3, 12, 13, 11, 10, 2, 7, 5, 20),
        tuple(Q(z, 100000) for z in
              (10000, 34000, 53000, 58415, 63400, 156000, 268000, 364000,
               435000, 437400, 476800, 515300, 523200, 539100, 549100,
               566800, 610000)), 16),
    Design(
        'extension-13', 13, 14,
        (-154085784556276, -154085784556276, 10743788747776, 397922093781887,
         121867909023087, 727240049790223, -105243506813851, -154085784556276,
         727240049790223, 98402864825916, 318947993019574, 84103591248536,
         -106427871110422, -154085784556276, -133008029909639, -152585327570416,
         -154085784556276, -107339396013887, 351630552181881, -154085784556276),
        (2, 20, 13, 12, 3, 10, 14, 19, 4, 7, 8),
        tuple(Q(z, 100000) for z in
              (10000, 48000, 62770, 65000, 140000, 213700, 216400, 270000,
               400000, 497600, 525000, 557500, 563500, 580000, 602000,
               650000)), 21)
)

GRID = 10**110
RADIUS = Q(1, 10**55)
K = Q(52, 3)
G = Q(676, 81)
Y = Q(27)
V = Q(2080, 81)
RHO = Q(27, 40)


def check(condition, message):
    if not condition:
        raise ArithmeticError(message)


def small_seed():
    """Recompute the order-four seed, including the rank needed for induction."""
    rho = Q(25, 36)
    a = [Q(u, 3)-2 for u in (1, 21, 6, 1, 1)]

    def poly(xs):
        last, cur = [0]*11, [1]+[0]*10
        for x in xs:
            last, cur = cur, [-u-w+x*v+rho*(2+x)*z for u, w, v, z in
                              zip(cur, last, [0]+cur, [0, 0]+cur)]
        return cur

    p = poly(a)
    check(p[:3] == [0]*3 and p[3] == Q(2125, 81), 'seed order')
    cuts = (Q(-36, 25), Q(-13, 10), -1, 0, 1, Q(15, 2), 8, 9)
    for i, x in enumerate(cuts):
        value = sum(c*x**j for j, c in enumerate(p[3:]))
        check((-1)**(i+1)*value > 0, 'seed sign')
    cols = []
    for i in range(3):
        b = a.copy()
        b[i] += 1
        q = poly(b)
        cols.append([q[j]-p[j] for j in (1, 2, 3)])
    # Expand the 3-by-3 determinant. Differencing is exact by multi-affinity.
    det = sum((-1)**sum(u > v for j, u in enumerate(perm) for v in perm[j+1:])
              * prod(cols[j][perm[j]] for j in range(3))
              for perm in permutations(range(3)))
    check(det == Q(-1000, 27), 'seed rank')


def coefficients(a, degree=40):
    """Input in units of 1/GRID. Return R20 coefficients, low degree first."""
    q = 40*GRID
    last, cur = [0]*(degree+1), [1]+[0]*degree
    for u in a:
        # At step i the denominator for the coefficients is q**i.
        lin, quad = 40*u, 27*(2*GRID+u)
        nxt = [-q*c - q*q*b + lin*d + quad*e
               for b, c, d, e in zip(last, cur, [0]+cur, [0, 0]+cur)]
        last, cur = cur, nxt
    return [Q(c, q**len(a)) for c in cur]


def inverse(matrix):
    n = len(matrix)
    rows = [list(row)+[Q(i == j) for j in range(n)] for i, row in enumerate(matrix)]
    for i in range(n):
        j = next(j for j in range(i, n) if rows[j][i])
        rows[i], rows[j] = rows[j], rows[i]
        pivot = rows[i][i]
        rows[i] = [v/pivot for v in rows[i]]
        for j in range(n):
            if i != j:
                f = rows[j][i]
                rows[j] = [v-f*u for v, u in zip(rows[j], rows[i])]
    return [r[n:] for r in rows]


def step(a, active):
    m = len(active)
    f = coefficients(a, m)[1:]
    cols = []
    for i in active:
        b = a.copy()
        b[i] += GRID
        # Every alpha enters affinely when other coordinates are fixed.
        cols.append([v-u for v, u in zip(coefficients(b, m)[1:], f)])
    B = inverse(list(zip(*cols)))
    return [sum(x*y for x, y in zip(row, f)) for row in B], B


def find_center(case, active):
    a = [u*(GRID//10**case.digits) for u in case.seed]
    for _ in range(5):
        delta, _ = step(a, active)
        for j, d in zip(active, delta):
            a[j] -= round(d*GRID)
    return a


def certify(case, a, active, p):
    """Verify an exact zero of f=([t^j]R20, j=1..m) with [t^(m+1)]R20 != 0.

    Throughout the box -2 < alpha < 8. Each diagonal polynomial has
    coefficient l1 norm <= 1+8+10*rho < 16. The recurrence bounds every
    coefficient of R20 by 17^20. For distinct indices the same bound holds
    for a mixed partial: expand the continuant in matchings, replace each
    differentiated diagonal by t+rho*t^2 and omit terms missing one of them.
    Repeated partials vanish by multi-affinity.

    B is the exact inverse Jacobian at the center. The map x -> x-B f(x)
    has derivative norm <= ||B||_inf * m^2 * 17^20 * RADIUS on the box.
    Together with the center displacement this gives a contraction from
    the closed box to itself. Its fixed point solves f=0 since B is invertible.
    """
    m = len(active)
    check(len(a) == 20 and len(set(active)) == m == case.order-2, 'dimensions')
    check(all(0 <= j < 20 for j in active), 'bad control index')
    for u in a:
        check(-2+RADIUS < Q(u, GRID) < 8-RADIUS, 'link box out of range')
    check(max(a)+2*GRID+GRID*RADIUS < case.span_limit*(min(a)+2*GRID-GRID*RADIUS),
          'link ratio exceeds limit')
    check(p[0] == 0 and p[40] > 0, 'degree or constant term')
    # R20(0) = 0 identically by the recurrence 1, -1, 0, 1, -1, 0, ...
    delta, B = step(a, active)
    normB = max(sum(map(abs, row)) for row in B)
    disp = max(map(abs, delta))
    contraction = normB*m**2*17**20*RADIUS
    check(disp < RADIUS/2 and contraction < Q(1, 2), 'box not certified')
    err = m*17**20*RADIUS
    check(abs(p[m+1]) > err, 'leading coefficient might vanish')
    return disp, contraction, p[m+1], err


def brackets(case, a, active):
    """Use exact interval arithmetic over the whole box at each rational cut."""
    dimer = -1/RHO
    # Include the second dimer root as a cut to prove it is not a link root.
    below = [Q(z, 1000) for z in
             (-1500, -1460, -1420, -1390, -1340, -1250, -1190, -1100,
              -960, -850, -740, -580, -300)]
    below.insert(1, dimer)
    above = case.positive_cuts

    def sign(t):
        prev, cur = (Q(0), Q(0)), (Q(1), Q(1))
        for i, u in enumerate(a):
            r = RADIUS if i in active else 0
            ends = [-1+x*t+RHO*(2+x)*t*t for x in (Q(u, GRID)-r, Q(u, GRID)+r)]
            products = [x*y for x in cur for y in ends]
            prev, cur = cur, (min(products)-prev[1], max(products)-prev[0])
        check(cur[0]*cur[1] > 0, f'uncertain sign at {t}')
        return 1 if cur[0] > 0 else -1

    check(-Y/K < below[0] < below[-1] < 0 < above[0], 'cut ranges')
    for cuts in (below, above):
        signs = [sign(t) for t in cuts]
        check(all(x < y and u*v == -1 for x, y, u, v in
                  zip(cuts, cuts[1:], signs, signs[1:])), 'sign test failed')
    nneg, npos = len(below)-1, len(above)-1
    check(nneg+npos+case.order-1 == 40, 'incomplete root count')
    check(Y+K*dimer == Q(107, 81), 'second dimer root')
    return nneg, npos


def nodes(a, p):
    """Cross-check at the rational center directly on the 42 physical sites.

    Set X=i*gamma*w. Then y=-X^2/g. Both forms have degree <=84 in X,
    so equality at 85 distinct values proves polynomial equality there.
    This implementation check supplements the all-link identity: deleting
    the joining capacitors gives 21 blocks of determinant F. Reinstating
    their rank-one terms gives det(T)=F*(prod h_i)*k^20*R20 via the
    determinant lemma (pages 2 and 6). Polynomial continuity covers F=0.
    Nonzero off-diagonals force a one-dimensional kernel at any root.
    """
    h = [V/(2+Q(u, GRID)) for u in a]
    edges = [0,K]
    scale = K**20
    for val in h:
        edges.extend([val, K])
        scale *= val
    edges.append(0)
    for X in range(85):
        y = -X**2/G
        t = (y-Y)/K
        prev, cur = Q(0), Q(1)
        for j in range(42):
            left, right = edges[j:j+2]
            diag = y-1-left-right+(-X if j%2==0 else X)
            prev, cur = cur, diag*cur-left**2*prev
        R = 0
        for c in reversed(p):
            R = R*t+c
        F = (y-1-K)**2 + G*y - K*K
        check(F == (y-Y)*(y-Q(107, 81)), 'wrong dimer factor')
        check(cur == F*scale*R, f'physical determinant mismatch at {X}')
    return h


def decimal_approx(x):
    with localcontext() as ctx:
        ctx.prec = 78
        return format(Decimal(x.numerator)/Decimal(x.denominator), '.65f')


def main():
    check(sys.argv[1:] in ([], ['--csv']), 'usage: python3 verify.py [--csv]')
    writer = csv.writer(sys.stdout, lineterminator="\n") if '--csv' in sys.argv else None
    small_seed()
    if writer:
        writer.writerow(['case', 'link', 'adjustable', 'alpha_center_approx', 'h_center_approx'])
    else:
        print('Order 4 seed: 7 nonzero simple link roots, leading coefficient 2125/81,')
        print('Jacobian determinant -1000/27. PASS')
    check(V == Y-(1+2*K)/Y and RHO == K/V and Y == 1+3*K/2, 'parameters')
    for case in CASES:
        active = [i-1 for i in case.adjustable]
        a = find_center(case, active)
        p = coefficients(a)
        disp, lipschitz, lead, err = certify(case, a, active, p)
        nneg, npos = brackets(case, a, active)
        h = nodes(a, p)
        if writer:
            for i, (u, val) in enumerate(zip(a, h)):
                writer.writerow([case.name, i+1, i in active,
                                 decimal_approx(Q(u, GRID)), decimal_approx(val)])
            continue
        print(f'\n{case.name} | {case.order} modes at y=27')
        print(f'  Alpha radius 1e-55. Center displacement {float(disp):.6g}.')
        print(f'  Lipschitz bound {float(lipschitz):.6g}.')
        print(f'  [t^{case.order-1}] R20 at center {float(lead):.12g}.')
        print(f'  Coefficient variation bound {float(err):.6g}.')
        print(f'  R20 has {nneg} roots below t=0 and {npos} above, all simple.')
        print('  F has simple roots at y=27 and y=107/81. Only 27 is shared.')
        print('  Direct 42-node determinant agrees identically at the center.')
        print(f'  h at center ranges from {float(min(h)):.10g} to {float(max(h)):.10g}.')
        print(f'  Ratio {float(max(h)/min(h)):.9g}. Certified < {case.span_limit}.')
        print(f'  PASS. The exact design has {42-case.order} other simple positive roots.')
    if not writer:
        print('\nAll decisions use exact arithmetic. Displayed decimals are rounded.')
        print('The proof boxes give existence. They do not specify manufacturing tolerances.')


if __name__ == '__main__':
    main()
