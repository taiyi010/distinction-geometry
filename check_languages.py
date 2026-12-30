"""Finite consistency checks for the language and cycle constructions."""
from itertools import product


def boolean_tables():
    counts = [0, 0, 0]
    rows = range(8)
    for mask in range(256):
        relation = {i for i in rows if mask >> i & 1}
        horn = all(x & y in relation for x, y in product(relation, repeat=2))
        if not horn:
            counts[0] += 1
            continue
        bounded = all(x | y in relation for x, y, z in product(relation, repeat=3)
                      if (x | y) & ~z == 0)
        assert bounded == all(x & (y | z) in relation
                              for x, y, z in product(relation, repeat=3))
        counts[1 if not bounded else 2] += 1
    for optional in product((0, 1), repeat=3):
        q = {0, 2, 4, 7} | {i for i, flag in zip((1, 3, 5), optional) if flag}
        for x, y in product((0, 1), repeat=2):
            row = 4*x+2+y if 3 in q else (4+2*x+y if 5 in q else 4*x+2*y+x)
            assert (row in q) == (x <= y)
    print("Ternary tables, non-Horn / other Horn / IHSB-minus:", counts)


def slots():
    tests = [2**(2*e) for e in range(20)]
    places = [2**(2*p+1) for p in range(150)]
    assert len({x+y for x in tests for y in places}) == len(tests)*len(places)
    print("Odd and even slot selection OK")


def codes():
    words = ["BBAA" + "".join("AA" if x == "0" else "AB" for x in bin(m)[2:])
             + "AB" for m in range(100)]
    for w in words:
        assert w[0] == w[-1] == "B"
        for u in words:
            for k in (1, 2, 3):
                assert (w*k).endswith(u) == (u == w)
        for i in range(len(w)+1):
            v = w[i:]
            if i > 0:
                assert not v.endswith(("A", w))
    print("Word powers and proper suffixes OK")


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    boolean_tables()
    slots()
    codes()
