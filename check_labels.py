"""Finite checks for the examples on disjoint equality and overlap. Python 3.10+."""
from collections import deque
from itertools import product

if not __debug__:
    raise RuntimeError("Assertions must be enabled.")


def check_closures(s):
    # Six ordinary indices, D the last two, two groups of size two.
    b, D, single = 64, 48, (1 << s) - 1
    sets = range(128)

    def full(a):
        return (a & 3) == 3 or (a & 12) == 12

    free = [a for a in range(64) if a.bit_count() == 3 and a & single
            and not full(a) and (a & D) != D]
    # Two index sets can be realized by disjoint clopens exactly when
    # each includes b if necessary and they share no singleton.
    possible = [a for a in sets if a & b or not a & single]
    pairs = [(a, c) for a in possible for c in possible if not a & c & single]
    baseline = None
    signatures = set()
    for q in range(1 << len(free)):
        chosen = {a for j, a in enumerate(free) if (q >> j) & 1}

        def close(a):
            i = a & 63
            if full(i):
                return 127
            if i & single:
                a |= b
                if i.bit_count() > 3 or i in chosen:
                    a |= D
            return a

        table = [close(a) for a in sets]
        for a in sets:
            assert table[a] & a == a and table[table[a]] == table[a]
            for j in range(7):
                assert table[a] & ~table[a | 1 << j] == 0
        data = [table[a] == table[c] for a, c in pairs]
        if baseline is None:
            baseline = data
        assert data == baseline
        signature = tuple(table[a | b] == table[a | D | b] for a in free)
        assert signature not in signatures
        signatures.add(signature)
    print('singleton indices, free sets, distinct solutions', s, len(free), len(signatures))


def check_prefix(k):
    # Independent computation of the graph on bit patterns at the marks.
    def close(a):
        for i in range(k):
            pair = 3 << (2 * i)
            if not a & pair:
                break
            a |= pair
        return a

    limit = 4 ** k
    by_value = {}
    for a in range(limit):
        by_value.setdefault(close(a), []).append(a)
    steps = set()
    for patterns in by_value.values():
        for a, b in product(patterns, repeat=2):
            if not a & b:
                steps.update((a, b, a | b))
    dist = {0: 0}
    pending = deque([0])
    while pending:
        a = pending.popleft()
        for step in steps:
            b = a ^ step
            if b not in dist:
                dist[b] = dist[a] + 1
                pending.append(b)
    assert len(dist) == limit
    diameter = max(dist.values())
    K = len(by_value) + 1
    assert K == 2 + (limit - 1) // 3
    assert k == diameter <= 2 * (K.bit_length() - 1) + 2
    print('pairs, values, diameter on marks', k, K, diameter)


if __name__ == '__main__':
    for count in (1, 2, 3):
        check_closures(count)
    for count in range(1, 7):
        check_prefix(count)
