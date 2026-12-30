"""Finite checks for the parity, type and swap arguments. No infinite model is simulated."""
from itertools import combinations, product

if not __debug__:
    raise RuntimeError("Enable assertions.")


def types():
    total = 0
    for mask in range(1, 256):
        cells = [x for x in range(8) if mask >> x & 1]
        if any(len({(x >> i ^ x >> j) & 1 for x in cells}) < 2
               for i, j in combinations(range(3), 2)):
            continue
        assert {min(x ^ y, 7 ^ x ^ y) for x in cells for y in cells} == set(range(4))
        total += 1
    return total


def links():
    total = 0
    for rows in product(range(8), repeat=3):
        if len({min(x, 7 ^ x) for x in rows}) < 3:
            continue
        edges = set()
        for i, j in combinations(range(3), 2):
            for k, l in combinations(range(3), 2):
                a = rows[i] ^ rows[j]
                if (a >> k ^ a >> l) & 1:
                    edges.add(frozenset((i, j, 3+k, 3+l)))
        for a, b in combinations(range(6), 2):
            adj = {v: set() for v in range(6)}
            for e in edges:
                if a in e and b in e:
                    i, j = e - {a, b}
                    adj[i].add(j)
                    adj[j].add(i)
            clean = all(not adj[i] & adj[j] or adj[i] == adj[j]
                        for i, j in combinations(range(6), 2))
            # A link is bipartite, with at most two distinct nonempty neighborhoods
            # exactly when it has at most one component with edges and it is complete.
            clean &= len({tuple(sorted(s)) for s in adj.values() if s}) <= 2
            assert clean == ((a < 3) == (b < 3))
        total += 1
    return total


def swaps():
    count = 0
    for n in range(2, 8):
        for v, z in product(range(1 << n), repeat=2):
            plus = (z & ~v).bit_count()
            minus = (v & ~z).bit_count()
            ones = [1 << i for i in range(n) if z >> i & 1]
            zeros = [1 << i for i in range(n) if not z >> i & 1]
            for h in range(1, min(len(ones), len(zeros), max(plus, minus))+1):
                assert any((y & ~v).bit_count() <= plus and (v & ~y).bit_count() <= minus
                           for a in combinations(ones, h) for b in combinations(zeros, h)
                           for y in [z ^ sum(a) ^ sum(b)])
                count += 1
    return count


if __name__ == "__main__":
    print("Rectangles:", types(), "cell patterns,", links(), "tables,", swaps(), "swap tests")
