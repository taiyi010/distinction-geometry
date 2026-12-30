"""Finite graph and arithmetic bounds in the cut extension theorem, Python 3.10+."""
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations
from math import comb

if not __debug__:
    raise RuntimeError("Assertions must be enabled.")


def graphs(n):
    # D has at most five vertices. Mark the entire orbit under relabeling.
    pairs = list(combinations(range(n), 2))
    index = {pair: i for i, pair in enumerate(pairs)}
    seen = set()
    for code in range(1 << len(pairs)):
        if code in seen:
            continue
        edges = [pair for k, pair in enumerate(pairs) if (code >> k) & 1]
        for p in permutations(range(n)):
            seen.add(sum(1 << index[tuple(sorted((p[i], p[j])))] for i, j in edges))
        adj = [0] * n
        for i, j in edges:
            adj[i] |= 1 << j
            adj[j] |= 1 << i
        yield adj


def subsets(u):
    mask = u
    while u:
        yield u
        u = (u - 1) & mask


def weight(adj, H, r):
    w = 0
    for u in subsets(H):
        k = u.bit_count()
        if k > r:
            continue
        common = H
        for i, nb in enumerate(adj):
            if (u >> i) & 1:
                if (nb | (1 << i)) & u != u:
                    break
                common &= nb
        else:
            w += 1 if k == r else 1 << common.bit_count()
    return w


def cover_sets(adj):
    out = [0]
    for i, x in enumerate(adj):
        out += [v | x | (1 << i) for v in out]
    return out


def small(m, r):
    d = m-r
    N = (1 << m)-1
    D = (1 << d)-1
    A = N ^ D
    halves = [p for p in subsets(N) if p.bit_count() == (2 if m == 5 else 3)]
    if r == 2:
        options = [A | (1 << i) for i in range(d)]
        halves = options + (halves if m == 5 else [])
    target = 8 if m == 5 else (1 << (m-2)) - 3
    count = 0
    for adj0 in graphs(d):
        for links in combinations_with_replacement(range(D+1), r):
            count += 1
            adj = adj0 + [v | (A ^ (1 << (d+i))) for i, v in enumerate(links)]
            for i, v in enumerate(links):
                for j in range(d):
                    if (v >> j) & 1:
                        adj[j] |= 1 << (d+i)
            if all(x.bit_count() == m-1 for x in adj):
                assert 3**(m//2) + 3**(m-m//2) - 1 <= (1 << m) + target
                continue
            isolated = sum(1 << i for i in range(d) if not adj[i])
            valid = [u for u, v in enumerate(cover_sets(adj)) if (u & A) and (v & D) == D]
            for P in halves:
                Q = N ^ P
                O = sum(1 for u in valid if (u & P) and (u & Q))
                if r == 2 and P.bit_count() == 3:
                    alpha = (1 << (d-1)) + d
                    C = 0 if P & isolated else 2
                else:
                    alpha = 1 << d
                    x = (P & A).bit_count()
                    C = ((1 << x)-1)*(1 << (P & D).bit_count()) + (r-x)
                score = alpha - 1 + C + weight(adj, P, r) + weight(adj, Q, r)
                if score - O - isolated.bit_count() <= target:
                    break
            else:
                raise AssertionError((m, r, adj))
    return count


@lru_cache(None)
def bundles(n, a, r):
    # Within a half, vertices 0 through a-1 belong to the distinguished clique.
    N = (1 << n)-1
    A = (1 << a)-1
    D = N ^ A
    pairs = [(i, j) for i in range(a, n) for j in range(i)]
    found = set()
    for code in range(1 << len(pairs)):
        g = [A ^ (1 << i) if i < a else 0 for i in range(n)]
        for k, (i, j) in enumerate(pairs):
            if code & (1 << k):
                g[i] |= 1 << j
                g[j] |= 1 << i
        b = sum(not g[i] for i in range(a, n))
        valid = [u for u, z in enumerate(cover_sets(g)) if u and z & D == D]
        found.add((weight(g, N, r)-b, len(valid), sum(not (u & A) for u in valid)))
    return found


def costs(m, r):
    l = 3 if m == 8 and r <= 4 else m//2
    h, d = m-l, m-r
    x = min(r, l)
    if r < l:
        alpha = (1 << (d-1)) + (1 << (l-r-1)) + h
    else:
        alpha = 1 << d
    C = 0 if not d else r if r <= l else (1 << x)-1 + r-x
    return l, h, x, alpha-1+C


def medium(m, r):
    l, h, x, cost = costs(m, r)
    return max(cost + w1+w2-R1*R2+Z1*Z2
               for w1, R1, Z1 in bundles(l, x, r)
               for w2, R2, Z2 in bundles(h, r-x, r))


def clique_bound(n, r, g):
    return sum(comb(n, k) * (1 if k == r else 1 << (g+1-k))
               for k in range(1, min(r, g+1) + 1))


def large(m, r):
    l, h, x, cost = costs(m, r)
    p = (1 << x) - 1
    if (m, r) == (11, 3):
        # The final degree can occur on a complete or incomplete graph.
        correction = max(452 - 7*63, 452 - 48 - 7*32)
    else:
        correction = clique_bound(h, r, h-1) - p * (1 << (h-1))
    return cost + clique_bound(l, r, l-1) + max(
        [correction] + [clique_bound(h, r, g) - p * (1 << g) for g in range(h-1)])


if __name__ == "__main__":
    assert set(subsets(7)) == set(range(1,8))
    assert weight([6, 5, 3], 7, 3) == 19
    for m in (5, 6, 7):
        counts = [small(m, r) for r in range(2, m+1)]
        print("Graph checks", m, counts, "total", sum(counts))
    for m in range(8, 20):
        fn = medium if m <= 10 else large
        worst = max(fn(m, r) for r in range(2, m+1))
        assert worst <= (1 << (m-2)) - 3
        print("Excess bound", m, worst)
    for m in (20, 21):
        l, h = m//2, m-m//2
        assert 2**(m-3) + 2**(l-3) + 2*h + 3**l + 3**h <= 2**(m-2)-3
    print("All finite checks passed.")
