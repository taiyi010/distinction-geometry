"""Finite examples for R02, R07, R12, R13 and R14. No external packages."""
from collections import deque
from fractions import Fraction as F
from itertools import combinations, product


def require(condition):
    if not condition:
        raise ValueError("A finite observation check failed.")


def projection(rows, t):
    return sorted(t * a + (1-t) * b for a, b in rows)


def mixtures():
    cases = 0
    for k in range(2, 11):
        weights = [F(i, k-1) for i in range(k)]
        samples = [[], []]
        for mask in range(1 << k):
            shift = sum(t for j, t in enumerate(weights) if mask >> j & 1)
            size = mask.bit_count()
            samples[size % 2].append((k+1+size-shift, k+F(3, 2)-shift))
        for side in samples:
            a, b = map(sum, zip(*side))
            side.append((1+max(b-a, 0), 1+max(a-b, 0)))
            side[:] = [(x/(1+max(a,b)), y/(1+max(a,b))) for x,y in side]
            require(tuple(map(sum, zip(*side))) == (1, 1))
        left, right = samples
        require(all(projection(left,t) == projection(right,t) for t in weights))
        require(sum(abs(a-b) for a,b in left) != sum(abs(a-b) for a,b in right))
        grid = set(product(set(projection(left, 1)) | {0}, set(projection(left, 0)) | {0}))
        # With a common denominator, a sufficiently small t separates the grid.
        coords = sorted({b for a,b in grid})
        t = min(b-a for a,b in zip(coords, coords[1:])) / 3
        lookup = {t*a+(1-t)*b:(a,b) for a,b in grid}
        require(len(lookup) == len(grid))
        for rows in samples:
            require(sorted(lookup[z] for z in projection(rows,t)) == sorted(rows))
        cases += 1
    print("R02 mixture obstructions and adaptive decoding OK,", cases, "pairs")


def connectivity():
    # Finite marked-point quotients of clopens. Unmarked clopens carry no bits.
    for k in range(1, 7):
        size = 1 << (2*k)
        labels = {}
        for u in range(size):
            v = u
            for i in range(k):
                pair = 3 << (2*i)
                if not (pair & v):
                    break
                v |= pair
            labels.setdefault(v, []).append(u)
        edges = set()
        for group in labels.values():
            for u,v in combinations(group, 2):
                if not u & v:
                    edges.update((u,v,u^v))
        # The first two marked points share a local value. Forget both.
        span = {0}
        for u in sorted(edges):
            span |= {v ^ (u >> 2) for v in span}
        distances = {0:0}
        queue = deque([0])
        while queue:
            v = queue.popleft()
            for u in edges:
                if v^u not in distances:
                    distances[v^u] = distances[v]+1
                    queue.append(v^u)
        require(set(distances) == {x for x in range(size) if x >> 2 in span})
        require(max(distances.values()) == k)
    print("R07 marked quotients OK, 1 to 6 pairs")


def cuts():
    # On three points the cut weights are unique by polarization.
    def distances(w):
        x,y,z = w
        return x+y, y+z, x+z
    cases = 0
    for w,v in product(product(range(4), repeat=3), repeat=2):
        change = sum(abs(x-y) for x,y in zip(v,w))
        residual = max(abs(x-y) for x,y in zip(distances(v),distances(w)))
        require(change**2 <= 3**5 * residual**2)
        cases += 1
    print("R12 three-point perturbations OK,", cases, "pairs")


def prefix():
    # Unlabelled simple graphs represented here on fixed mass indices.
    # This small list has distinct subset sums of edge probabilities.
    w = [F(i,43) for i in (31, 9, 2, 1)]
    edges = list(combinations(range(len(w)),2))
    m = len(edges)
    def prob(bits, n):
        return sum((2*w[i]*w[j] for r,(i,j) in enumerate(edges) if bits>>r & 1 and j<n),F())
    for bits in range(1<<m):
        z = prob(bits,4)
        for n in range(1,5):
            t = 1-sum(w[:n])**2
            a = prob(bits,n)
            require(a <= z <= a+t)
        for r,(i,j) in enumerate(edges):
            require(abs(prob(bits^(1<<r),4)-z) == 2*w[i]*w[j])
    require(len({prob(b,4) for b in range(1<<m)}) == 1<<m)
    print("R13 interval bounds and edge toggles OK, 64 graphs")


def letters():
    for r in range(2,17):
        bad = (1,)*r + (0,)
        valid = [(1,)*(r+1)] + [bad[:j]+(0,)+bad[j+1:] for j in range(r)]
        for flip in (0,1):
            test = max if flip else min
            pattern = tuple(i^flip for i in bad)
            alphabet = [tuple(i^flip for i in s) for s in valid]
            require(test(pattern[:-1]) != pattern[-1])
            require(all(test(s[:-1]) == s[-1] for s in alphabet))
            for j in range(r+1):
                require(any(s[:j]+s[j+1:] == pattern[:j]+pattern[j+1:] for s in alphabet))
    print("R14 local meet and join alphabets OK, arities 2 to 16")


if __name__ == "__main__":
    mixtures()
    connectivity()
    cuts()
    prefix()
    letters()
