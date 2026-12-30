"""Replay for the collinearity certificate for algebraic reconstruction.
All conclusions are conditional on the displayed
common hypotheses. Fresh definitions are acyclic and interpreted by their
unique explicit expansion. No automatic use of a geometric or modal theorem.
python3 -I algebra_kernel.py certificates/raw.json
"""
import json
import sys
from collections import Counter
from functools import lru_cache
from itertools import product


class Invalid(Exception):
    pass


def need(p, *why):
    if not p:
        raise Invalid(*why)


def freeze(x):
    if type(x) is list:
        return tuple(map(freeze, x))
    need(type(x) is int or type(x) is str, "bad token", x)
    return x


def name(x):
    return type(x) is str and x.isascii() and x.isidentifier()


# Binding uses de Bruijn indices. Only a term with NO free indices can be
# substituted. Constants ("v", s) are free parameters declared in the scope.
defined = {}


def check(q, kind, vs, depth=0):
    need(type(q) is tuple and q and type(q[0]) is str, "bad expression", q)
    h, a = q[0], q[1:]
    if kind == 'T':
        if h == 'v':
            need(len(a) == 1 and a[0] in vs, "unknown variable", a)
            return
        if h == 'b':
            need(len(a) == 1 and type(a[0]) is int and 0 <= a[0] < depth,
                 "index out of scope", a)
            return
        arity = {'0':0, '1':0, '~':1, '*':2, '+':2, 'd':1, 'e':1}
        need(len(a) == arity.get(h), "ill-typed term", q)
        for t in a:
            check(t, 'T', vs, depth)
    else:
        if h in ('n','R') or h in defined:
            need(len(a) == (1 if h=='n' else 2 if h=='R' else defined[h]), "bad arity", h)
            for t in a:
                check(t, 'T', vs, depth)
            return
        arity = {'!':1, '&':2, '|':2, '->':2, '=':2, 'A':1, 'E':1}
        need(len(a) == arity.get(h), "ill-typed formula", q)
        for p in a:
            check(p, 'F', vs, depth + (h in ('A', 'E')))


def instantiate(q, term, depth=0):
    """Delete the outside binder of q, where q means its body."""
    if q[0] == 'b':
        need(q[1] <= depth, "ill-scoped outer index")
        return term if q[1] == depth else q
    if q[0] == 'v':
        return q
    k = depth + (q[0] in ('A', 'E'))
    return (q[0],) + tuple(instantiate(child, term, k) for child in q[1:])


# A local Boolean term means a subset of a nonempty set. Ignore all structure
# inside d(-), e(-) for this rule. This OVER-approximates the possible models.
def letters(t):
    if t[0] in ('v', 'd', 'e'):
        yield t
    else:
        for s in t[1:]:
            yield from letters(s)


def at(t, env):
    h = t[0]
    if h == '0': return False
    if h == '1': return True
    if h == '~': return not at(t[1], env)
    if h == '*': return at(t[1], env) and at(t[2], env)
    if h == '+': return at(t[1], env) or at(t[2], env)
    return env[t]


@lru_cache(maxsize=16384)
def empty_under(t, zeros):
    """For every bit assignment making all z zero, is t zero too?"""
    keys = tuple(sorted({k for z in (*zeros, t) for k in letters(z)}))
    for bits in product((False, True), repeat=len(keys)):
        env = dict(zip(keys, bits))
        if at(t, env) and not any(at(z, env) for z in zeros):
            return False
    return True


def impossible(todo, assigned):
    """Every way of satisfying this list of signed formulas is impossible.
    Quantified subformulas are opaque proposition letters here.
    """
    while todo:
        q, sign = todo.pop()
        h = q[0]
        if q in assigned:
            if sign != assigned[q]:
                return True
            continue
        assigned[q] = sign
        if h == '!':
            todo.append((q[1], not sign))
        elif h in ('n', 'A', 'E','R') or h in defined:
            pass
        elif h in ('&', '|', '->'):
            # True conjunction, false disjunction, false implication.
            if sign == (h == '&'):
                todo.append((q[1], not sign if h == '->' else sign))
                todo.append((q[2], sign))
            else:
                return (impossible(todo+[(q[1], not sign if h == '->' else sign)],
                                   assigned.copy()) and
                        impossible(todo+[(q[2], sign)], assigned))
        elif h == '=':   # biconditional
            return (impossible(todo+[(q[1], True), (q[2], sign)], assigned.copy())
                    and impossible(todo+[(q[1], False), (q[2], not sign)], assigned))
        else:
            raise Invalid("bad connective", h)
    zeros = tuple(sorted(p[1] for p,v in assigned.items() if p[0] == 'n' and not v))
    positives = [p[1] for p,v in assigned.items() if p[0] == 'n' and v]
    return any(empty_under(t, zeros) for t in (positives or [('1',)]))


def entails(premises, conclusion):
    return impossible([(p,True) for p in premises]+[(conclusion,False)], {})


def block(steps, env, vs, theorems, stats):
    """Every reference is to an earlier fact on this branch or a closed theorem.
    A subproof copies the context. Its assumptions are always discharged.
    """
    need(type(steps) is tuple and steps, "empty block")
    env = list(env)
    def fact(i):
        if name(i) and i in theorems:
            return theorems[i]
        need(type(i) is int and 0 <= i < len(env), "bad reference", i)
        return env[i]
    def child(content, param=None, assume=None):
        v = vs
        if param is not None:
            need(name(param) and param not in vs, "parameter not fresh", param)
            v = vs | {param}
        return block(content, env if assume is None else env+[assume],
                     v, theorems, stats)
    for line in steps:
        need(type(line) is tuple and line and type(line[0]) is str, "bad line")
        op, data = line[0], line[1:]
        stats[op] += 1
        if op == 'bool':
            target, refs = data
            check(target, 'F', vs)
            need(type(refs) is tuple, "references must form a list")
            need(entails([fact(i) for i in refs], target), "Boolean entailment failed",
                 len(env), refs, target)
            result = target
        elif op == 'assume':
            assumption, body = data
            check(assumption, 'F', vs)
            result = ('->', assumption, child(body, assume=assumption))
        elif op == 'allI':
            target, param, body = data
            check(target, 'F', vs)
            need(target[0] == 'A', "expected universal")
            got = child(body, param=param)
            need(got == instantiate(target[1], ('v', param)),
                 "universal introduction mismatch", got, target)
            result = target
        elif op == 'allE':
            ref, term = data
            check(term, 'T', vs)
            q = fact(ref)
            need(q[0] == 'A', "not universal", ref)
            result = instantiate(q[1], term)
        elif op == 'substitute':
            # From u = v and P(u), derive P(v), where P has one placeholder.
            eq, ref, ctx, u, v = data
            for term in [u, v]:
                check(term, 'T', vs)
            check(ctx, 'F', vs, 1)
            delta = ('+', ('*', u, ('~', v)), ('*', v, ('~', u)))
            need(fact(eq) == ('!', ('n', delta)), 'expected equality')
            need(fact(ref) == instantiate(ctx, u), 'wrong source')
            result = instantiate(ctx, v)
        elif op == 'someI':
            target, term, ref = data
            check(target, 'F', vs)
            check(term, 'T', vs)
            need(target[0] == 'E', "expected existential")
            need(instantiate(target[1], term) == fact(ref),
                 "existential introduction mismatch", ref, target)
            result = target
        elif op == 'someE':
            ref, param, body = data
            q = fact(ref)
            need(q[0] == 'E', "not existential", ref)
            witness = instantiate(q[1], ('v', param))
            result = child(body, param=param, assume=witness)
        else:
            raise Invalid("unknown rule", op)
        # In particular an eigenparameter can never escape someE.
        check(result, 'F', vs)
        env.append(result)
    return env[-1]


def head_assumptions(bundle):
    """Return raw named premises and defining equations. Only previous
    abbreviations may be used on the right. Definitions cannot be assumptions."""
    global defined
    defined = {}
    title, hypotheses, declarations, proofs = bundle
    need(title == 'raw-1', 'bad format')
    proved = {}
    for tag, f in hypotheses:
        need(name(tag) and tag not in proved, 'bad assumption name')
        check(f,'F',set())
        proved[tag] = f
    for symbol, arity, body in declarations:
        need(name(symbol) and type(arity) is int and 0 <= arity < 100,
             'bad declaration')
        head, tag = '@' + symbol, 'def_' + symbol
        need(head not in defined and tag not in proved, 'symbol already used')
        check(body, 'F', set(), arity)
        atom = (head,) + tuple(('b', i) for i in reversed(range(arity)))
        defined[head] = arity
        f = ('=', atom, body)
        for _ in range(arity):
            f = ('A',f)
        check(f,'F',set())
        proved[tag] = f
    return proved


def replay(bundle, verbose=False):
    theorems = head_assumptions(bundle)
    document = bundle[3]
    stats = Counter()
    need(type(document) is tuple and document, "empty file")
    for tag, target, body in document:
        need(name(tag) and tag not in theorems, "invalid or repeated theorem", tag)
        check(target, 'F', set())
        n = sum(stats.values())
        try:
            result = block(body, [], set(), theorems, stats)
        except Exception as exc:
            raise Invalid("while checking "+tag) from exc
        need(result == target, "theorem statement mismatch", tag, result, target)
        theorems[tag] = target
        if verbose:
            print(tag, 'verified in', sum(stats.values())-n, 'steps', flush=True)
    return theorems, stats


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python algebra_kernel.py certificate.json")
    with open(sys.argv[1], encoding='utf-8') as f:
        data = freeze(json.load(f))
    print('common hypotheses:',len(data[1]))
    for tag,q in data[1]:
        print(tag,q)
    print('definitions:',len(data[2]))
    all_proved, stats = replay(data,True)
    print('theorems',len(data[3]),'steps',sum(stats.values()),
          'rules',dict(sorted(stats.items())))
