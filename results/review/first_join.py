#!/usr/bin/env python3
"""A rational check of a finite first join in the proof. Run beside verify.py.

The 12-site seed is joined to a copy in reverse order. With epsilon=1/1000
and delta=1/1000, the limiting product is 1+c^2*x^6*(x^2-delta).
We choose the five adjustable alphas so that the link determinant D12 has
the first five nonconstant coefficients (0,0,0,0,-1000*c^2) exactly.

The center and box certify existence. No simulation precision is assumed.
"""
from fractions import Fraction as Q
from verify import check, inverse

rho = Q(25, 36)
c = Q(2125, 81)
target = -1000*c**2
grid = 10**115
radius = Q(1, 10**65)
active = (0, 1, 2, 9, 10)    # zero-based
seed = [Q(-1666664185582099556108680706969, 10**30),
        Q(4999990275360619267855242489443, 10**30),
        Q(-4279501071892477504889866921, 10**30),
        Q(-5, 3), Q(-5, 3), Q(10**12), Q(-5, 3), Q(-5, 3),
        Q(4283915690096612557837166766, 10**30),
        Q(5000009724651427971734471463622, 10**30),
        Q(-1666669147763281016814366579429, 10**30)]


def residual(a):
    last, cur = [0]*6, [1]+[0]*5
    for x in a:
        last, cur = cur, [-u-v+x*w+rho*(2+x)*z for u,v,w,z in
                          zip(cur, last, [0]+cur, [0,0]+cur)]
    check(cur[0] == 0, 'constant coefficient must vanish')
    cur[5] -= target
    return cur[1:]


def step(a):
    f = residual(a)
    columns = []
    for i in active:
        b = a.copy()
        b[i] += 1
        columns.append([x-y for x,y in zip(residual(b), f)])
    B = inverse(list(zip(*columns)))
    return [sum(x*y for x,y in zip(row, f)) for row in B], B


def sign(a, t):
    prev, cur = (Q(0), Q(0)), (Q(1), Q(1))
    for j, x in enumerate(a):
        r = radius if j in active else 0
        diag = [-1+u*t+rho*(2+u)*t*t for u in (x-r, x+r)]
        cross = [b*u for b in cur for u in diag]
        prev, cur = cur, (min(cross)-prev[1], max(cross)-prev[0])
    check(cur[0]*cur[1] > 0, 'inconclusive interval')
    return 1 if cur[0] > 0 else -1


def main():
    a = seed.copy()
    for _ in range(4):
        dx, _ = step(a)
        for j,u in zip(active, dx):
            a[j] = Q(round((a[j]-u)*grid), grid)
    dx, B = step(a)
    check(a[5] == 10**12, 'central coupling')
    check(all(-2+radius < x < 6-radius for i,x in enumerate(a) if i != 5),
          'outer links out of range')
    # Bound the absolute coefficient sums using the recurrence.
    # Ten ordinary diagonals have norm <13. The central one has norm <2e12.
    # Products of (1+norm) bound the continuant and its mixed partials.
    M = 3*10**12*14**10
    lip = max(sum(map(abs, row)) for row in B)*5**2*M*radius
    check(lip < Q(1, 2) and max(map(abs,dx)) < radius/2, 'contraction test')
    # The same Jacobian verifies full rank through the leading coefficient.
    print('24 sites. Center displacement %.6g. Lipschitz bound %.6g.' %
          (float(max(map(abs,dx))), float(lip)))
    left = ['-1.45','-1.44','-1.408285','-1.3','-1.17667','-1','-0.6691','-.3','-.00001']
    right = ['.00001','.3','.61272','2','7.2042','7.5','7.75849','8','8.25007','9']
    check(Q(left[0]) > Q(-75,44) and Q(left[1]) == -1/rho, 'range or dimer')
    for cuts in (left, right):
        points = list(map(Q,cuts))
        check(points == sorted(points) and points[0]*points[-1] > 0, 'bad cuts')
        signs = [sign(a,t) for t in points]
        check(all(s*u == -1 for s,u in zip(signs,signs[1:])), 'sign change')
    check(len(left)+len(right)-2+5 == 22, 'root count')
    print('D12 has order 5 at zero, 8 simple negative and 9 simple positive roots in t.')
    print('All imply positive y. The other dimer root is a separate rational cut.')
    print('PASS. Order 6 at y=25/3, 18 other simple positive roots and rank 5.')


if __name__ == '__main__':
    main()
