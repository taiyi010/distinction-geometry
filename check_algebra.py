"""Two replays per algebraic certificate plus checks of the output language."""
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
from zipfile import ZipFile
import json

if not __debug__:
    raise RuntimeError("Enable assertions.")

root = Path(__file__).resolve().parent
spec = spec_from_file_location("triples", root / "algebra_triples.py")
T = module_from_spec(spec)
spec.loader.exec_module(T)
G, K = T.G, T.K


def check_raw_definitions(rows):
    # Interpreted quantifiers can range over the proper part and two added
    # endpoints. No test in this closure needs the hidden Boolean operations.
    known = {"@Raw": 3}

    def ref(t):
        return t == ("0",) or (len(t) == 2 and t[0] == "b")

    def visit(t):
        op, *args = t
        if op in known:
            assert len(args) == known[op] and all(map(ref, args))
        elif op in ("A", "E", "!", "&", "|", "->", "="):
            for arg in args:
                visit(arg)
        elif op == "n":
            u, = args
            if ref(u) or (u[0] == "~" and ref(u[1])):
                return
            assert u[0] == "+" and u[1][0] == "*"
            x, y = u[1][1], u[1][2][1]
            assert ref(x) and ref(y)
            assert u == G.cup(G.minus(x, y), G.minus(y, x))
        else:
            raise ValueError("Extraneous operator in the observer.")

    opened = False
    for label, arity, body in rows:
        if label == "Below":
            opened = True
        if opened:
            assert arity + G.logic.height(body) <= 4
            visit(body)
            known["@"+label] = arity
    assert {"@CapOrder", "@Recovered", "@Compl"} <= known.keys()


def second(doc, n):
    _, counts = K.replay(doc)
    assert sum(counts.values()) == n
    print("Second kernel:", n, "steps verified")


def main():
    with ZipFile(root/"algebra_certificates.zip") as z:
        names = ["raw", "graph", "formulas", "ir_proof", "ir_formulas"]
        assert sorted(z.namelist()) == sorted(n+".json" for n in names)
        raw, graph, source, proof, syntax = [
            G.logic.tree(json.loads(z.read(n+".json"))) for n in names]
    v = G.logic.Verifier(G.logic.Oracle())
    v.verify(raw)
    check_raw_definitions(raw[2])
    print("Raw: nine assumptions, collinearity, original goals and four-slot syntax")
    second(raw, sum(v.counts.values()))
    defs, statements = G.replay(graph, source)
    second(graph, 79848)
    G.failures(graph, source, defs, statements)
    table = T.link(graph, proof, syntax)
    a, b, _, _ = T.syntax_check(table, syntax, source)
    print("Triple output sizes:", len(a.nodes), len(b.nodes))
    T.replay(proof)
    T.faults(graph, proof, syntax, table, source)
    print("Algebraic and syntactic certificates accepted under the stated premises.")


if __name__ == "__main__":
    main()
