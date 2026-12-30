"""Finite certificates for the Boolean parity reconstruction paper.

Run with Python 3.10+ without optimization. A cell is the bit pattern
of the old points after translating point zero to the Boolean zero.
All vector sums use exclusive or. No network or third-party modules.
"""
from itertools import combinations, permutations, product

if not __debug__:
    raise SystemExit("Enable assertions by starting Python without -O.")


def diagrams(m):
    """Column supports and admissible centres for m anchors and one probe."""
    cells = 1 << (m-1)
    size = 1 << cells
    pairs = list(combinations(range(m), 2))
    columns = [sum(1 << c for c in range(cells) if (2*c >> j) & 1)
               for j in range(m)]
    # Three bits per pair. Exclude a centre exactly where it differs
    # from both other points. Store the exclusions for each probe bit.
    masks = []
    for probe in (0, 1):
        excluded = [0]*size
        for c in range(cells):
            val = [2*c >> j & 1 for j in range(m)]
            for k, (i, j) in enumerate(pairs):
                triple = val[i], val[j], probe
                for pos, bit in enumerate(triple):
                    if triple.count(bit) == 1:
                        excluded[1 << c] |= 1 << (3*k+pos)
        for c in range(1, size):
            excluded[c] = excluded[c & -c] | excluded[c & (c-1)]
        masks.append(excluded)
    for support in range(1, size):
        x = [c & support for c in columns]
        if len(set(x)) == m:
            yield support, x, masks


def code_tables(m):
    """Reduce the edge vectors modulo switches and complementation."""
    pairs = list(combinations(range(m), 2))
    values = []
    for v in range(1 << len(pairs)):
        g = {pair: v >> j & 1 for j, pair in enumerate(pairs)}
        z = 0
        for i, j in combinations(range(1, m), 2):
            z = (z << 1) | (g[i, j] ^ g[0, i] ^ g[0, j])
        high = 1 << (len(pairs)-m)
        values.append(z ^ (2*high-1) if z & high else z)
    assert len(set(values)) == high
    for mask in range(1 << m):
        for s in (0, 1):
            v = sum((s ^ (mask >> i & 1) ^ (mask >> j & 1)) << k
                    for k, (i, j) in enumerate(pairs))
            assert values[v] == 0
    tables = []
    for base in range(0, len(pairs), 5):
        span = min(5, len(pairs)-base)
        tables.append([values[sum((int((z >> (3*j) & 7) != 7)) << (base+j)
                                   for j in range(span))]
                       for z in range(1 << (3*span))])
    return tables


def submasks(k):
    x = k
    while True:
        yield x
        if not x:
            return
        x = (x-1) & k


def four():
    low, high = code_tables(4)
    counts = [0, 0, 0]
    for k, x, (zero, one) in diagrams(4):
        ncomp = sum(a ^ b == k for a, b in combinations(x, 2))
        counts[ncomp] += 1
        forced, possible = set(), set()
        for d in submasks(k):
            for w in submasks(k ^ d):
                if not d and w in x:
                    continue
                z = zero[k ^ w] | one[w | d]
                code = low[z & 32767] ^ high[z >> 15]
                possible.add(code)
                if d:
                    forced.add(code)
        assert forced == possible and len(forced) == 4-(ncomp == 2)
    assert counts == [159, 30, 3]
    print("Four anchors by number of complementary pairs", counts)


def five():
    low, high = code_tables(5)
    targets = [0x171EBCFB, 0x3FFDFDFD]
    translations = [sum(1 << (i ^ t) for i in range(32) if mask >> i & 1)
                    for mask in targets for t in range(32)]
    allow = [sum(1 << j for j, mask in enumerate(translations) if mask >> i & 1)
             for i in range(32)]
    winners, tested = [], 0
    for k, x, (zero, one) in diagrams(5):
        tested += 1
        # First try split witnesses. Each forces its code to occur.
        live = (1 << 64)-1
        probes = list(dict.fromkeys(x+[k ^ p for p in x]+
                                    [a & b for a, b in combinations(x, 2)]+
                                    [a | b for a, b in combinations(x, 2)]))
        rem = k
        while rem and live:
            d = rem & -rem
            rem ^= d
            for w in probes:
                z = zero[(k ^ w) | d] | one[w | d]
                live &= allow[low[z & 32767] ^ high[z >> 15]]
                if not live:
                    break
        if not live:
            continue
        # Full enumeration for all survivors. d means split and w constant one.
        forced = possible = 0
        for d in submasks(k):
            for w in submasks(k ^ d):
                if not d and w in x:
                    continue
                z = zero[k ^ w] | one[w | d]
                h = low[z & 32767] ^ high[z >> 15]
                possible |= 1 << h
                if d:
                    forced |= 1 << h
                    live &= allow[h]
                    if not live:
                        break
            if not live:
                break
        for j, mask in enumerate(translations):
            if live >> j & 1 and mask & possible == mask:
                assert forced == possible == mask
                winners.append((k, j//32+1, j % 32))
    assert tested == 63384
    assert winners == [(8548, 2, 7), (8800, 1, 13), (9748, 2, 7)]
    print("Five anchors, supports tested", tested)
    print("Support, target and translation", winners)


def cube_check():
    def aligned(x, y, z):
        return ((x ^ y) & (x ^ z) == 0 or (y ^ x) & (y ^ z) == 0 or
                (z ^ x) & (z ^ y) == 0)
    triples = list(combinations(range(8), 3))
    assert all(aligned(*t) == (len({v.bit_count() % 2 for v in t}) > 1)
               for t in triples)
    n = sum(all(aligned(*t) == aligned(*(perm[i] for i in t)) for t in triples)
            for perm in permutations(range(8)))
    assert n == 1152
    stars = []
    for size in range(1, 11):
        for edges in combinations(list(combinations(range(5), 2)), size):
            image = [sum((((x >> i) ^ (x >> j)) & 1) << k
                         for k, (i, j) in enumerate(edges)) for x in range(0, 32, 2)]
            if len(set(image)) != 16:
                continue
            if all(aligned(*t) == aligned(*(image[i] for i in t))
                   for t in combinations(range(16), 3)):
                stars.append(set.intersection(*map(set, edges)).pop())
    assert sorted(stars) == list(range(5))
    print("Cube automorphisms in dimension 3 and star centres in dimension 4", n, len(stars))


if __name__ == "__main__":
    four()
    five()
    cube_check()
