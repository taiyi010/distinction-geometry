"""Integer checks for sampling with replacement. Python 3.10+, no dependencies."""
from itertools import combinations, product
from math import prod

if not __debug__:
    raise RuntimeError("Assertions must be enabled.")


def neighbors(n, edges):
    result = [set() for _ in range(n)]
    for i, j in edges:
        result[i].add(j)
        result[j].add(i)
    return result


def summed(w, edges):
    # P, H and Z numerators have denominators total^3, total^4, total^4.
    ns = neighbors(len(w), edges)
    d = [sum(w[j] for j in row) for row in ns]
    S = sum(w[i] * w[j] for i, j in edges)
    P = sum(w[i] * d[i] ** 2 for i in range(len(w)))
    H = 2 * sum(w[i] * w[j] * d[i] * d[j] for i, j in edges)
    Z = sum(w[i] * w[j] * sum(w[k] for k in row & col) ** 2
            for i, row in enumerate(ns) for j, col in enumerate(ns))
    return S, P, H, Z


def direct(w, edges):
    # Enumerate labelled tuples, retaining the diagonal. Record the coefficient
    # of the last mass in the three walk polynomials before normalization.
    n, total = len(w), sum(w)
    ns = neighbors(n, edges)
    path2 = path3 = cycle = compound = 0
    hlin = zlin = plin = 0
    for i, j, k, l in product(range(n), repeat=4):
        a, b, c, d = j in ns[i], k in ns[j], l in ns[k], i in ns[l]
        weight = w[i] * w[j] * w[k] * w[l]
        path2 += weight * (a and b)
        path3 += weight * (a and b and c)
        cycle += weight * (a and b and c and d)
        compound += weight * ((a or b) and not (a and b and c))
        if (i, j, k, l).count(n - 1) == 1:
            hlin += weight // w[-1] * (a and b and c)
            zlin += weight // w[-1] * (a and b and c and d)
    for i, j, k in product(range(n), repeat=3):
        if (i, j, k).count(n - 1) == 1 and j in ns[i] and k in ns[j]:
            plin += w[i] * w[j] * w[k] // w[-1]
    S, P, H, Z = summed(w, edges)
    assert (path2, path3, cycle, compound) == (
        P * total, H, Z, 4 * S * total ** 2 - P * total - H)
    old = sum(w[i] for i in ns[-1])
    d = [sum(w[j] for j in row if j != n - 1) for row in ns[:-1]]
    C = sum(w[i] * d[i] for i in ns[-1])
    L = sum(w[i] * w[j] * d[j] for i in ns[-1] for j in ns[i] if j != n - 1)
    R = sum(w[i] * sum(w[j] for j in ns[i] & ns[-1]) ** 2 for i in range(n - 1))
    assert (plin, hlin, zlin) == (old ** 2 + 2 * C, 2 * (old * C + L), 4 * R)
    before = summed(w, [(i, j) for i, j in edges if n - 1 not in (i, j)])
    assert Z - before[-1] == 4 * w[-1] * R + 2 * w[-1] ** 2 * old ** 2


def enhanced(w, edges):
    # Five polynomial evaluations determine all five coefficients.
    ns = neighbors(len(w), edges)
    d = [sum(w[j] for j in row) for row in ns]
    J2 = sum(x ** 3 * y ** 2 for x, y in zip(w, d))
    return (J2,) + tuple(sum(w[i] * w[j] * (w[i] - z) ** 2 * (w[j] - z) ** 2
                             for i, j in edges) for z in range(5))


def graphs(extra):
    for mask in range(1 << len(extra)):
        yield [edge for i, edge in enumerate(extra) if mask >> i & 1]


if __name__ == '__main__':
    for edges in graphs(list(combinations(range(4), 2))):
        direct([9, 5, 4, 2], edges)
    print('64 four-vertex graphs, event identities and first-order terms verified')
    w = [8, 2, 1, 1, 1, 1]
    old = [(0, 1)]
    target = old + [(0, 2)]
    alternative = old + [(1, i) for i in range(2, 6)]
    s, p, h, z = summed(w, target)
    s2, p2, h2, z2 = summed(w, alternative)
    assert (s, z) == (s2, z2) and p2 > p
    print('edge/cycle collision, P numerators', p, p2)
    desired = enhanced(w, target)
    counts = [0, 0, 0]
    for add in graphs(list(combinations(range(6), 2))[1:]):
        trial = old + add
        S, P, H, Z = summed(w, trial)
        for i, match in enumerate((
                enhanced(w, trial) == desired,
                (S, P, Z) == (s, p, z),
                (P, Z, 4 * S * sum(w) ** 2 - H) == (p, z, 4 * s * sum(w) ** 2 - h))):
            if match:
                counts[i] += 1
                assert len(add) == 1 and add[0][0] == 0
    assert counts == [4] * 3
    print('16384 extensions, matches by test family', counts)
