"""Finite cyclic-factor and profile tests, in integral log-base-rho coordinates."""
from itertools import product
from math import lcm

if not __debug__:
    raise RuntimeError("Enable assertions.")


def ratios(a):
    n = len(a)
    return tuple(max(a[(j+i) % n] - a[j] for j in range(n)) for i in range(n))


def verify(t):
    ds = [d for d in range(1, t+1) if t % d == 0]
    families = [set(e for d in ds if mask >> d & 1 for e in ds if d % e == 0)
                for mask in range(1 << (t+1))]
    families = sorted({tuple(sorted(s)) for s in families if s})
    profiles = []
    for entries in product(*(range(t-i+1) for i in range(1, t))):
        a = (0,) + entries
        if ratios(a) != a:
            continue
        period = next(i for i in range(1, t+1) if a[i % t] == 0)
        assert t % period == 0
        assert all((a[i] == 0) == (i % period == 0) for i in range(t))
        quotients = {d: tuple(min(a[i::d]) for i in range(d)) for d in ds}
        assert all(ratios(b) == b and b[-1] <= 1 for b in quotients.values())
        profiles.append((a, period, quotients))
    for family in families:
        reached = []
        for a, period, qs in profiles:
            actual = [ratios(qs[d]) for d in family]
            b = tuple(max(c[i % len(c)] for c in actual) for i in range(t))
            assert all(x <= y for x, y in zip(b, a))
            if a == b:
                reached.append((a, period))
        assert max(1+a[1 % t] for a, _ in reached) == max(family)
        assert max(period for _, period in reached) == lcm(*family)
        assert (len(reached) == len(profiles)) == (t in family)
    return len(profiles)


if __name__ == "__main__":
    print("Distortion: admissible integral profiles by period bound", [verify(t) for t in range(1, 8)])
