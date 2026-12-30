"""Exhaust all disjoint uniform law pairs and split all candidate sets on three bits."""
from fractions import Fraction as F
from itertools import product
from collections import Counter

if not __debug__:
    raise RuntimeError("Enable assertions.")


def loss(p, q, mask):
    a = Counter(x & ~mask for x in p)
    b = Counter(y & ~mask for y in q)
    return sum(min(a[w]*len(q), b[w]*len(p)) for w in a)


def erasures():
    tested = 0
    for s in product((-1, 0, 1), repeat=8):
        p = [i for i in range(8) if s[i] == 1]
        q = [i for i in range(8) if s[i] == -1]
        if not p or not q:
            continue
        total = sum(loss(p, q, m) for m in (1, 2, 4))
        assert 2**total <= (2*len(p))**(len(p)*len(q))
        tested += 1
    p = [i for i in range(8) if i.bit_count() % 2 == 0]
    q = [i for i in range(8) if i not in p]
    assert all(loss(p, q, m) == 16 for m in (1, 2, 4))
    assert tested == 3**8 - 2*2**8 + 1
    return tested


def split():
    for mask in range(1, 256):
        s = [i for i in range(8) if mask & (1 << i)]
        n = len(s)
        if n == 1:
            continue
        assert any(n <= 3*sum(x & a == b for x in s) <= 2*n
                   for a in range(1, 8) for b in (0, a))


def tail():
    r, f = F(1, 9), F(58, 10000)
    assert r**4 + 2*r**3/(1-r)**2 + 3*r*f + 3*r*f*f < f
    c = 1/(1-3*r-6*r*f)
    v = F(5, 4)+(1+r)*6*r*f*c/(1-r)
    assert v < F(12573, 10000) and F(5, 4)/v > F(994, 1000)


if __name__ == "__main__":
    count = erasures()
    split()
    tail()
    print("Queries:", count, "uniform pairs, 247 nontrivial lists, parity and tail bounds OK")
