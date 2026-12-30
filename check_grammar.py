"""Exact finite checks for the three shortest-sentence papers.

These test estimates, identities and finite examples, not asymptotic claims.
Run with Python 3 without -O. No external libraries or files are needed.
"""
from fractions import Fraction as Q
from itertools import product
from math import comb


def trees():
    for d in (3, 4, 5, 8):
        counts = [0]
        for n in range(1, 65):
            c = d * ((n == 1) + counts[-1] + sum(
                counts[i] * counts[n - 1 - i] for i in range(1, n - 1)))
            # Motzkin paths, splitting off the horizontal steps.
            assert c == d**n * sum(
                comb(n-1, 2*k)*comb(2*k, k)//(k+1) for k in range((n+1)//2))
            counts.append(c)


def bounds():
    f = Q('0.0058')
    for d in range(3, 51):
        r = Q(1, 3*d)
        for labels in (1, 2):
            assert labels*r**4 + 2*r**3/(1-r)**2 + 3*r*f + 3*r*f*f < f
        c = 1/(1-3*r-6*r*f)
        assert 1 < c < Q('1.509')
        v = (1+r)/(1-r)*(1+6*r*f*c)
        assert v < Q('1.258')
        assert 3*v/4 < Q(19, 20)
        assert (4*r**5 + 12*(1+r)*r*f*c)/(1-r) < Q('0.015')
    r = Q(1, 9)
    tail = Q('0.015')
    s = r**2+r**3+r**4
    v, a, b = 1+3*r+4*s, 1+2*r+2*s, r+2*s
    assert a/(v+tail) > Q('0.890')
    assert (b+tail)/v < Q('0.111')
    assert (a-r)/(v+tail) > Q('0.811')
    assert (b+r+tail)/v < Q('0.191')
    for i in range(41):
        for j in range(i+1):
            c, h = Q(i, 40), Q(j, 40)
            t = 1/(2+c-2*h)
            assert t*c == 1-2*t+2*t*h
            assert 2*min(1-t, t*(1-h)) >= 1-t*c


def inversion():
    # 16-element algebra of subsets and the 4-element subalgebra
    # with the partition {0,1},{2,3}. Test every exceptional set.
    b = (0, 3, 12, 15)
    for weights in product(range(1, 4), repeat=4):
        w = [weights[x % 4]*(x+1) for x in range(16)]
        low = [max(y for y in b if y & x == y) for x in range(16)]
        high = [min(y for y in b if y & x == x) for x in range(16)]
        l, u = {}, {}
        for y in reversed(b):
            l[y] = sum(w[x] for x in range(16) if y & x == y) - sum(
                l[z] for z in l if y & z == y)
        for y in b:
            u[y] = sum(w[x] for x in range(16) if y & x == x) - sum(
                u[z] for z in u if y & z == z)
            assert l[y] == sum(w[x] for x in range(16) if low[x] == y)
            assert u[y] == sum(w[x] for x in range(16) if high[x] == y)
        for mask in range(16):
            e = [y for j, y in enumerate(b) if mask >> j & 1]
            bound = sum(l[y] for y in b if y not in e) + sum(
                l[z]-u[z] for y in e for z in b if z & y == z)
            assert sum(w[x] for x in range(16) if low[x] != x) <= bound


def collisions():
    # Exhaust all maps from five list positions to three semantic classes.
    w = [1, 2, 4, 8, 16]
    for labels in product(range(3), repeat=5):
        merged = [sum(q for q, y in zip(w, labels) if y == x) for x in range(3)]
        delta = sum(q*q for q in merged) - sum(q*q for q in w)
        assert delta == 2*sum(w[i]*w[j] for i in range(5)
                              for j in range(i) if labels[i] == labels[j])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    for test in (trees, bounds, inversion, collisions):
        test()
        print(test.__name__, "OK")
