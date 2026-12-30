"""Finite tests for two papers on quantifier budgets. Python 3.10+, no imports outside the standard library."""

from collections import Counter
from functools import lru_cache
from itertools import product

if not __debug__:
    raise RuntimeError("Assertions must be enabled.")


def merge(word, controls):
    values = list(word)
    for b in controls:
        new = [int(x == (y & b)) for x, y in zip(values[::2], values[1::2])]
        if len(values) % 2:
            new.append(values[-1])
        values = new
    assert len(values) == 1
    return values[0]


def words():
    tested = 0
    for length in range(1, 12):
        controls = list(product(range(2), repeat=(length - 1).bit_length()))
        results = {tuple(merge(w, b) for b in controls)
                   for w in product(range(2), repeat=length)}
        assert len(results) == 2 ** length
        tested += len(results)
    return tested


@lru_cache(None)
def trees(size):
    # Leaves, either quantifier, and a binary Boolean connective.
    if size == 1:
        return ((".",),)
    unary = [(q, t) for q in "AE" for t in trees(size - 1)]
    binary = [("&", a, b) for i in range(1, size - 1)
              for a in trees(i) for b in trees(size - i - 1)]
    return tuple(unary + binary)


def path_family(tree):
    paths = []
    labels = []

    def visit(t, path):
        i = len(labels)
        labels.append(t[0])
        p = path + [i]
        if t[0] in "AE":
            vertices = 0
            blocks = 0
            prev = None
            for j in reversed(p):
                vertices |= 1 << j
                if labels[j] in "AE":
                    blocks += int(prev != labels[j])
                    paths.append((blocks, vertices))
                prev = labels[j]
        for child in t[1:]:
            visit(child, p)

    visit(tree, [])
    return paths, sum(1 << i for i, c in enumerate(labels) if c in "AE")


def hitting(family, mask):
    # Exhaust every possible set of quantifiers to delete.
    best = mask.bit_count()
    s = mask
    while True:
        if s.bit_count() < best and all(s & edge for edge in family):
            best = s.bit_count()
        if not s:
            return best
        s = (s - 1) & mask


def packing(family):
    # Dynamic program over all unions of disjoint paths.
    best = {0: 0}
    for edge in family:
        for union, cost in list(best.items()):
            if not union & edge:
                key = union | edge
                best[key] = max(best.get(key, 0), cost + 1)
    return max(best.values())


def path_tests():
    tested = 0
    for n in range(1, 9):
        for t in trees(n):
            data, mask = path_family(t)
            for d in range(1 + max((b for b, *_ in data), default=0)):
                family = {v for b, v, *_ in data if b > d}
                assert hitting(family, mask) == packing(family)
                tested += 1
    return tested


def partitions(k, p=(0,)):
    if len(p) == k:
        yield p
    else:
        for i in range(2 + max(p)):
            yield from partitions(k, p + (i,))


def twin_test(labels, diagram, controls):
    # Clone a quotient graph, then recover twin classes without consulting
    # the quotient map. Each main vertex has one private sink.
    a = max(labels) + 1
    k = len(labels)
    r = len(controls) - 1
    blocks = [sum(1 << i for i, b in enumerate(labels) if b == j)
              for j in range(a)]
    size = [r + 2 + u for u in blocks] + [1] * (a + 1)
    size += [j + 2 for j, b in enumerate(controls) if b]
    edges = {(i, j) for i in range(a) for j in range(a)
             if (diagram >> (a * i + j)) & 1}
    edges |= {(i, i + a) for i in range(a)}
    edges |= {(i, i) for i in range(2 * a, len(size))}
    copies = [i for i, count in enumerate(size) for _ in range(count)]
    assert len(copies) <= k * (r + 2 + 2 ** k) + k + 1 + sum(range(2, r + 3))
    rows, cols = [0] * len(copies), [0] * len(copies)
    for i, x in enumerate(copies):
        for j, y in enumerate(copies):
            if (x, y) in edges:
                rows[i] |= 1 << j
                cols[j] |= 1 << i
    classes = Counter(zip(rows, cols))
    assert sorted(classes.values()) == sorted(size)
    for j, b in enumerate(controls):
        assert (j + 2 in classes.values()) == bool(b)
    ids = {s: list(zip(rows, cols)).index((row, col))
           for (row, col), s in classes.items() if s > r + 2}
    assert set(ids) == set(size[:a])
    for x, s in enumerate(size[:a]):
        for y, t in enumerate(size[:a]):
            assert ((rows[ids[s]] >> ids[t]) & 1) == ((diagram >> (a*x+y)) & 1)


def diagrams():
    counts = []
    for k in range(1, 4):
        total = 0
        for p in partitions(k):
            for d in range(1 << (max(p) + 1) ** 2):
                for bits in product(range(2), repeat=3):
                    twin_test(p, d, bits)
                total += 1
        counts.append(total)
    assert counts == [2, 18, 562]
    return sum(counts) * 8


if __name__ == "__main__":
    print("Injective control tables, words tested:", words())
    print("Tree and depth pairs with matching hitting and packing numbers:", path_tests())
    print("Cloned graphs with the expected diagrams and control bits:", diagrams())
