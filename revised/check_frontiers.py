"""Finite checks for the ordered lists in R06b and the joint profiles in R04.

The graph search tests every competing list in each constructed graph.
The translation search works directly with cylinders of infinite reduced
words for cyclic finite factors. These checks do not prove the theorems.
"""

from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from math import inf


def extend(rows, v, label_count):
    """Add one group of ordinary vertices for every nonempty prefix."""
    for size in range(1, v + 1):
        for incoming in range(v + label_count + 1):
            vertex = len(rows)
            rows.append(set(range(size)))
            for i in range(v):
                if (incoming >> i) & 1:
                    rows[i].add(vertex)


def recognize(rows, order, codes):
    """Return the labels and their vertices, or None if the test fails."""
    members = set(order)
    if len(members) != len(order):
        return None
    width = len(codes[0])
    labels = {}
    ordinary = set()
    for u, edges in enumerate(rows):
        if u in members:
            continue
        # For an ordinary vertex the entire neighborhood must be a prefix.
        if edges == set(order[:len(edges)]):
            incoming = tuple(u in rows[i] for i in order)
            signature = (len(edges), incoming)
            if signature in ordinary:
                return None
            ordinary.add(signature)
        else:
            code = "".join("1" if i in edges else "0" for i in order[:width])
            if code not in codes or code in labels:
                return None
            labels[code] = u
    return labels


def check_lists():
    graphs = candidates = 0
    for v, codes in [(2, ("01",)), (3, ("01",)), (3, ("001", "010", "011"))]:
        width = len(codes[0])
        order = tuple(range(v))
        for flags in product((False, True), repeat=len(codes)):
            used = [c for c, keep in zip(codes, flags) if keep]
            labels = {c: v + i for i, c in enumerate(used)}
            size = v + len(used)
            free = [(i, j) for i, j in product(range(size), repeat=2)
                    if i < v or j >= width]
            # Exhaust the free edges for pairs. For triples take both extremes.
            full = (1 << len(free)) - 1
            masks = range(full + 1) if v == 2 else (0, full)
            for mask in masks:
                rows = [set() for _ in range(size)]
                for code, u in labels.items():
                    rows[u] = {i for i, bit in enumerate(code) if bit == "1"}
                for bit, (i, j) in enumerate(free):
                    if (mask >> bit) & 1:
                        rows[i].add(j)
                original = [row.copy() for row in rows]
                extend(rows, v, len(codes))
                case = (v, codes, used, mask)
                if [row.intersection(range(size)) for row in rows[:size]] != original:
                    raise ValueError(f"Prescribed edges changed in graph {case}")
                if len(rows) > v + len(codes) + (v + 1) * 2**v:
                    raise ValueError(f"Size bound exceeded in graph {case}")
                for trial in permutations(range(len(rows)), v):
                    result = recognize(rows, trial, codes)
                    expected = labels if trial == order else None
                    if result != expected:
                        raise ValueError(f"Graph {case}, list {trial} gave {result}, "
                                         f"expected {expected}")
                    candidates += 1
                graphs += 1
    print(f"R06b ordered lists OK, {graphs} graphs, {candidates} candidate lists")


# Represent g by 0 and the other syllables by nonzero residues modulo K+1.
def words(k, length):
    if not length:
        yield ()
        return
    for start in (0, 1):
        yield from product(*[range(1, k + 1) if (start + i) % 2 else (0,)
                             for i in range(length)])


def translate(k, word, prefix):
    """Reduce the product at the join. The prefix is longer than the word."""
    i, j = len(word), 0
    while i:
        left, right = word[i - 1], prefix[j]
        if bool(left) != bool(right):
            break
        i -= 1
        j += 1
        merged = (left + right) % (k + 1)
        if merged:
            return word[:i] + (merged,) + prefix[j:]
    return word[:i] + prefix[j:]


def cylinder_type(prefix):
    # A cylinder has mass p or 1-p divided by K for every finite-factor choice.
    return prefix[0] == 0, len(prefix) - prefix.count(0)


def transitions(k, word, prefixes):
    """Count cylinder types before and after left multiplication."""
    images = [translate(k, word, z) for z in prefixes]
    ordered = sorted(images)
    if any(b[:len(a)] == a for a, b in zip(ordered, ordered[1:])):
        raise ValueError(f"Overlapping image cylinders for K={k}, word={word}")
    return Counter((cylinder_type(z), cylinder_type(image))
                   for z, image in zip(prefixes, images))


def losses(k, p, counts, depth):
    # The last syllable survives, so the two conditional tail laws coincide.
    # Integer masses use a common denominator even on the longest image.
    scale = p.denominator * k**depth

    def mass(kind):
        starts_g, choices = kind
        weight = p.numerator if starts_g else p.denominator - p.numerator
        return weight * k**(depth - choices)

    source = target = difference = 0
    ratio = 1
    for (before, after), count in counts.items():
        a, b = mass(before), mass(after)
        source += count * a
        target += count * b
        difference += count * abs(a - b)
        if a:
            ratio = max(ratio, Fraction(a, b) if b else inf)
    if source != scale or target != scale:
        raise ValueError(f"Cylinder masses do not sum to one for K={k}, p={p}, "
                         f"depth={depth}, totals={(source, target)}, scale={scale}")
    return Fraction(difference, 2 * scale), ratio


def predicted(k, p, radius):
    y = (1 - p) / k
    overlap = (1, min(2 * p, (k + 1) * y), min(p + y, (k + 1) * y),
               min((k + 1) * p / k, 2 * y))
    n, j = divmod(radius, 4)
    variation = 1 - Fraction(overlap[j], k**n)
    distortion = k**(radius // 2)
    if radius % 2:
        distortion *= max((1 - p) / p, k * p / (1 - p))
    return variation, distortion


def check_caps(k, worst, caps):
    """Compare one-step minima on a grid containing each predicted optimizer."""
    for cap in caps:
        feasible = [e for e, d in worst.values() if d <= cap]
        predicted_minimum = (max(Fraction(k - 1, 3 * k + 1), (k - cap) / (k + cap))
                             if cap**2 >= k else inf)
        actual = min(feasible, default=inf)
        if actual != predicted_minimum:
            raise ValueError(f"K={k}, cap={cap} gave minimum {actual}, "
                             f"expected {predicted_minimum}")


def check_profiles():
    word_count = cylinder_count = comparisons = cap_count = 0
    for k, limit in [(2, 10), (3, 8), (4, 8)]:
        low, high = Fraction(2, k + 3), Fraction(1, 2)
        parameters = {Fraction(i, 24) for i in range(25)}
        parameters.update((low, Fraction(k + 1, 3 * k + 1)))
        caps = [Fraction(i, 6) for i in range(6, 19)]
        parameters.update(cap / (k + cap) for cap in caps if cap**2 >= k)
        worst = {p: (0, 1) for p in sorted(parameters)}
        for radius in range(limit + 1):
            # Enumerate a sphere and retain the previous maxima for the ball.
            depth = radius + 1
            prefixes = list(words(k, depth))
            for word in words(k, radius):
                counts = transitions(k, word, prefixes)
                for p, (e, d) in worst.items():
                    variation, distortion = losses(k, p, counts, depth)
                    worst[p] = max(e, variation), max(d, distortion)
                word_count += 1
                cylinder_count += len(prefixes)
            if radius == 1:
                check_caps(k, worst, caps)
                cap_count += len(caps)
            for p, actual in worst.items():
                projected = max(low, min(high, p))
                expected = predicted(k, projected, radius)
                if p == projected:
                    ok = actual == expected
                else:
                    ok = all(a >= b for a, b in zip(actual, expected))
                if not ok:
                    raise ValueError(f"K={k}, p={p}, radius={radius} gave {actual}, "
                                     f"frontier at {projected} is {expected}")
                comparisons += 1
    print(f"R04 joint profiles OK, {word_count} words, {cylinder_count} cylinder "
          f"images, {comparisons} profile comparisons, {cap_count} one-step caps")


if __name__ == "__main__":
    check_lists()
    check_profiles()
