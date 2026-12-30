"""Independent end-to-end specification for the graph proof and syntax tables.

    python3 -I -B -O algebra_graph.py certificates/graph.json certificates/formulas.json

No generator or certificate-specific proof builder is imported. Use only the
two prior auditors and the Python standard library. Python 3.10 or later.
"""
from collections import Counter
from functools import reduce
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import json
import sys


def auditor(name):
    path = Path(__file__).resolve().with_name(name + '.py')
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


logic = auditor('algebra_logic')
syntax = auditor('algebra_syntax')


class Rejected(ValueError):
    pass


def need(ok, reason):
    if not ok:
        raise Rejected(reason)


def read(filename):
    raw = Path(filename).read_bytes()
    # logic.tree also prevents bool / int and float / int aliasing in Python.
    obj = logic.tree(json.loads(raw))
    print('input', Path(filename).name, len(raw), 'bytes sha256', sha256(raw).hexdigest())
    return obj


def unpack(t, size=None):
    need(type(t) is tuple and (size is None or len(t) == size), 'array of wrong length')
    return t


def keyed(rows, width):
    result = {}
    for row in unpack(rows):
        name = unpack(row, width)[0]
        need(type(name) is str and name not in result, 'duplicate or invalid name')
        result[name] = row[1:]
    return result


# The specification uses ambient lexical levels, including argument levels.
# Formula equality in raw-1 is IFF. Boolean equality is a test on two differences.
zero, one = ('0',), ('1',)
def inv(x): return ('~', x)
def cap(x, y): return ('*', x, y)
def cup(x, y): return ('+', x, y)
def minus(x, y): return cap(x, inv(y))
def d(x): return ('d', x)
def nz(x): return ('n', x)
def no(p): return ('!', p)
def then(p, q): return ('->', p, q)
def iff(p, q): return ('=', p, q)
def both(*ps): return reduce(lambda x,y: ('&', x, y), ps)
def either(p, q): return ('|', p, q)
def allv(i, p): return ('A', i, p)
def some(i, p): return ('E', i, p)
def eq(x, y): return no(nz(cup(minus(x, y), minus(y, x))))
def le(x, y): return no(nz(minus(x, y)))
def apart(x, y): return no(nz(cap(x, y)))
def directed(x, y): return nz(cap(x, d(y)))
def touch(x, y): return either(directed(x, y), directed(y, x))
def contact(x, y): return both(apart(x, y), touch(x, y))
def vertex(x): return both(nz(x), nz(inv(x)))
def edge(x, y): return ('@CrossingGraph', x, y)


def levels(raw, depth=0):
    """Decode raw-1 offsets as absolute levels. No binder-height convention."""
    need(unpack(raw) and type(raw[0]) is str, 'bad expression head')
    op = raw[0]
    if op == 'b':
        _, k = unpack(raw, 2)
        need(type(k) is int and 0 <= k < depth, 'reference outside lexical scope')
        return depth - k - 1
    if op in ('A', 'E'):
        _, body = unpack(raw, 2)
        return op, depth, levels(body, depth+1)
    return (op,) + tuple(levels(arg, depth) for arg in raw[1:])


def assumptions():
    a,b,l,r = range(4)
    common = cup(inv(d(a)), inv(d(b)))
    race = both(apart(l,r), apart(l,d(inv(l))), apart(r,d(inv(r))),
                apart(l,d(a)), apart(r,d(b)), eq(cup(l,r), common),
                nz(cap(a,l)), nz(cap(b,r)))
    return {
        'nontrivial': nz(one),
        'bottom': no(nz(d(zero))),
        'positive': allv(a, then(nz(a), nz(d(a)))),
        'add': allv(a, allv(b, eq(d(cup(a,b)), cup(d(a),d(b))))),
        'race': allv(a, allv(b, then(both(nz(a), nz(b)), some(l, some(r, race))))),
    }


# Explicit names in the order of both submitted DAG root tables.
ROOTS = tuple(('TermD End High Full Sub Joint00 Joint01 Joint10 Joint11 '
               'Order Strict Disjoint Meet Complement S D Diamond Box '
               'ReadOpposite ReadUndirected MappedDirected MappedImage MappedBox '
               'CutOrder CutDisjoint CutOpposite CutS CutD CutImage CutBox').split())
SINGLE = frozenset(('End','High','Full'))


def joint(i,j):
    a,b,w = range(3)
    bit = lambda p,flag: p if flag else no(p)
    return some(w, both(vertex(w), bit(contact(a,w), i), bit(contact(b,w), j)))


def raw_graph():
    return both(joint(0,0), joint(0,1), joint(1,0), joint(1,1))


def desired():
    a,b,w = range(3)
    high = d(one)
    end = inv(high)
    sub = allv(w, then(both(vertex(w), contact(a,w)), contact(b,w)))
    full = allv(b, then(both(nz(b), le(b,inv(a))), touch(a, minus(b,a))))
    targets = {
        'TermD': both(both(nz(a), le(a,end)), eq(b,d(a))),
        'End': eq(a,end),
        'High': eq(a,high),
        'Full': full,
        'Sub': sub,
        'Order': le(a,b),
        'Strict': both(le(a,b), nz(minus(b,a))),
        'Disjoint': apart(a,b),
        'Meet': nz(cap(a,b)),
        'Complement': eq(a,inv(b)),
        'S': contact(a,b),
        'D': directed(a,b),
        'Diamond': eq(d(a),b),
        'Box': eq(inv(d(inv(a))),b),
    }
    for i in (0,1):
        for j in (0,1):
            targets[f'Joint{i}{j}'] = joint(i,j)
    for alias,original in {
            'ReadOpposite':'Complement', 'ReadUndirected':'S',
            'MappedDirected':'D', 'MappedImage':'Diamond', 'MappedBox':'Box',
            'CutOrder':'Order', 'CutDisjoint':'Disjoint', 'CutOpposite':'Complement',
            'CutS':'S', 'CutD':'D', 'CutImage':'Diamond', 'CutBox':'Box'
    }.items():
        targets[alias] = targets[original]
    need(len(ROOTS)==len(set(ROOTS))==30 and set(ROOTS)==set(targets), 'internal target list')
    binary = lambda phi: allv(a, allv(b, then(both(vertex(a),vertex(b)), phi)))
    same = allv(w, then(vertex(w), iff(edge(a,w),edge(b,w))))
    goals = {
        'row_equality': binary(iff(same, eq(a,b))),
        'answer_inclusion': binary(iff(('@Sub',a,b), sub)),
    }
    for name, rhs in targets.items():
        op = '@GP_' + name
        if name in SINGLE:
            formula = allv(a, then(vertex(a), iff((op,a), rhs)))
        else:
            formula = binary(iff((op,a,b), rhs))
        goals['graph_'+name] = formula
    return goals


def compare_hypotheses(rows):
    actual = keyed(rows,2)
    expected = assumptions()
    need(set(actual)==set(expected), 'wrong premise list')
    for name,claim in expected.items():
        need(levels(actual[name][0])==claim, 'changed premise '+name)


def compare_observation(defs):
    need('CrossingGraph' in defs, 'absent raw observation')
    k,body = defs['CrossingGraph']
    need(k==2 and levels(body,2)==raw_graph(), 'changed raw crossing graph')
    # Not needed by the 30 checks below. Pin the two local names used by
    # the additional statement answer_inclusion independently as well.
    a,b,w = range(3)
    expected = {
        'KSub': allv(w,then(touch(a,minus(w,a)),touch(b,minus(w,b)))),
        'Sub': both(le(b,a),('@KSub',a,b)),
    }
    for name,formula in expected.items():
        need(name in defs, 'missing definition '+name)
        k,body=defs[name]
        need(k==2 and levels(body,2)==formula,'wrong definition '+name)


def compare_goals(proofs):
    required = desired()
    need({s for s in proofs if s.startswith('graph_')} ==
         {s for s in required if s.startswith('graph_')}, 'wrong graph theorem list')
    for label,formula in required.items():
        need(label in proofs, 'missing statement '+label)
        need(levels(proofs[label][0])==formula, 'changed statement '+label)
    return tuple(required)


# Reconstruct a plain lexical graph program in two directions. On the proof
# side remove the universe restrictions and *recognize* Boolean equality.
# On the formulas side only alpha-rename the local variables. Both use F and
# !F for their constants. There is no truth-table or model sampling here.
def program_name(label):
    return 'GP_' + label.translate(str.maketrans(':+-', '_LR'))


def decode_gp(t, depth, known):
    def arg(k):
        need(type(k) is int and 0 <= k < depth, 'derived term in graph argument')
        return k
    match t:
        case ('n', ('0',)):
            return ('F',)
        case ('!', ('n', ('+', ('*', int(i), ('~',int(j))), _))):
            need(t == eq(arg(i),arg(j)), 'noncanonical equality in graph code')
            return ('=',i,j)
        case ('@CrossingGraph', i, j):
            return ('#',arg(i),arg(j))
        case ('A', i, ('->', guard, body)) | ('E', i, ('&', guard, body)):
            need(i==depth and guard==vertex(i), 'bad graph domain restriction')
            return (t[0],i,decode_gp(body,depth+1,known))
        case ('!', p):
            return ('!',decode_gp(p,depth,known))
        case ('&'|'|', p,q):
            return (t[0],decode_gp(p,depth,known),decode_gp(q,depth,known))
        case (str(op), *args) if op in known:
            symbol,k = known[op]
            need(len(args)==k, 'wrong specialisation arity')
            return ('@',symbol,*map(arg,args))
    raise Rejected('unexpected auxiliary, term or quantifier in graph definition')


def lexical(t, stack):
    def arg(name):
        need(type(name) is int and name in stack, 'unbound source name')
        return stack.index(name)
    match t:
        case ('F',):
            return ('F',)
        case ('T',):
            return ('!', ('F',))
        case ('#'|'=', x,y):
            return (t[0],arg(x),arg(y))
        case ('A'|'E', int(i), body):
            need(i>=0 and i not in stack, 'source shadows ancestor')
            return (t[0],len(stack),lexical(body,stack+(i,)))
        case ('!', p):
            return ('!',lexical(p,stack))
        case ('&'|'|', p,q):
            return (t[0],lexical(p,stack),lexical(q,stack))
        case ('@', str(op), *args):
            return ('@', op, *map(arg,args))
    raise Rejected('unrecognized source code')


def compare_one(label, arity, source_body, actual, known):
    k,body=actual
    need(type(k) is int and k==arity and k in (0,1,2), 'arity mismatch at '+label)
    algebra = decode_gp(levels(body,k),k,known)
    source = lexical(source_body,tuple(range(k)))
    need(algebra==source,'proof/source mismatch at '+label)
    return algebra


def op_counts(t):
    yield t[0]
    for sub in t[1:]:
        if type(sub) is tuple:
            yield from op_counts(sub)


def compare_program(defs, program):
    need(len(program)==415, 'unexpected number of specializations')
    known = {}
    widths = Counter()
    operations = Counter()
    for row in program:
        label,arity,_,src = unpack(row,4)
        key = program_name(label)
        op = '@'+key
        need(op not in known and key in defs,'missing or colliding GP name '+key)
        text = compare_one(label, arity, src, defs[key], known)
        operations.update(op_counts(text))
        widths[arity] += 1
        known[op] = label, arity
    need(set(known)=={'@'+key for key in defs if key.startswith('GP_')}, 'unexpected GP names')
    return widths,operations


def dependency_check(verifier, keys, hypotheses, declarations):
    # A proof can cite only a closed name or a local line. Direct symbol
    # references are not the same as uses of the corresponding defining axiom.
    required = set(keys)
    for name,uses in reversed(tuple(verifier.dependencies.items())):
        if name in required:
            required.update(uses)
    axioms = required & set(hypotheses)
    defs = required & {'def_'+name for name in declarations}
    claims = required & set(verifier.dependencies)
    need(required==(axioms|defs|claims), 'unaccounted closed dependency')
    return len(axioms),len(defs),len(claims)


def replay(graph, formulas):
    gtag,hypotheses,definitions,statements = unpack(graph,4)
    ftag,program,dag,ordinary,edges,bare = unpack(formulas,6)
    need(gtag=='raw-1' and ftag=='pure-cross-2','document versions')
    defs = keyed(definitions,3)
    proofs = keyed(statements,3)
    compare_hypotheses(hypotheses)
    compare_observation(defs)
    keys=compare_goals(proofs)
    print('exact specification: 5 premises, raw CrossingGraph, KSub, Sub,',
          'row_equality, answer_inclusion, 30 final statements')
    rows,checks,schemas,nodes,out,alt,plain,tgt=syntax.verify(formulas)
    need(tuple(r[0] for r in ordinary)==tuple(r[0] for r in bare)==ROOTS,
         'mismatch in root tables')
    need(all(schemas[k][0]==(1 if k in SINGLE else 2) for k in ROOTS),'wrong root arity')
    print('syntax verified: source pin',syntax.SOURCE_PIN)
    print('both DAGs:',len(dag),len(edges),'nodes,',len(rows),len(alt),'roots,',
          checks[0],'calls,',checks[1],'visits')
    widths,operations=compare_program(defs,program)
    print('linked definitions:',len(program),'arity counts',dict(sorted(widths.items())))
    print('linked lexical operations (T written as !F)',dict(sorted(operations.items())))
    print('start independent replay of',len(statements),'theorems',flush=True)
    oracle = logic.Oracle()
    verifier = logic.Verifier(oracle,strict=False)
    verifier.verify(graph)
    print('verified',len(hypotheses),'hypotheses,',len(definitions),'definitions,',
          len(statements),'theorems,',sum(verifier.counts.values()),'steps')
    print('proof rules', dict(sorted(verifier.counts.items())))
    print('local consequences',oracle.calls,'propositional',oracle.pure,
          'cell checks',oracle.calls-oracle.pure,'largest cell count',oracle.max_cells)
    print('union of proof reference closures, premises / definitions / theorems',
          *dependency_check(verifier,keys,keyed(hypotheses,2),defs))
    return defs,proofs


def swap(t, key, value):
    return t[:key]+(value,)+t[key+1:]


def failures(graph, formulas, defs, proofs):
    _,hyp,_,statements=graph
    _,program,dag,roots,edges,bare=formulas
    rejected=Counter()

    def block(group, test, exception=Rejected):
        try:
            test()
        except exception:
            rejected[group]+=1
        else:
            raise Rejected('undetected corruption in '+group)

    # These extra or stronger hypotheses are not ruled out by a proof replay
    # alone. They are prohibited by the independent input specification.
    for i,(name,body) in enumerate(hyp):
        block('input',lambda:compare_hypotheses(swap(hyp,i,(name,no(body)))))
    block('input',lambda:compare_hypotheses(hyp+(('free_lunch',nz(zero)),)))
    block('input',lambda:compare_hypotheses(hyp[1:]))
    block('input',lambda:compare_hypotheses(hyp+(hyp[-1],)))

    # Remove the required joint-11 conjunct, replacing it by joint-10.
    key='CrossingGraph'
    k,r=defs[key]
    duplicate=swap(r,2,r[1][2])
    block('observation',lambda:compare_observation({**defs,key:(k,duplicate)}))
    block('observation',lambda:compare_observation({**defs,key:defs['Cross']}))
    block('observation',lambda:compare_observation({**defs,'Sub':defs['KSub']}))

    # Every specialization is checked whether or not a particular output uses it.
    known={}
    for label,k,_,src in program:
        key=program_name(label)
        _,body=defs[key]
        block('each GP',lambda:compare_one(label,k,src,(k,no(body)),known))
        known['@'+key]=label,k
    # The following tests exercise the full interface, including name coverage.
    def bad_gp(key, pair):
        block('program',lambda:compare_program({**defs,key:pair},program))
    bad_gp('GP_Unclaimed',defs['GP_M'])
    bad_gp('GP_BLE_LL',defs['GP_BLE_RR'])
    bad_gp('GP_BLE_00',defs['GP_BLE_10'])
    bad_gp('GP_M',(1,defs['GP_M'][1]))
    key='GP_L0'
    _,q=defs[key]
    _,(_,guard,body)=q
    bad_gp(key,(1,('E',both(guard[1],body))))  # guard 0 < v without v < 1
    bad_gp(key,(1,('E',both(guard,(body[0],body[2],body[1])))))
    bad_gp(key,(1,('E',both(guard,(body[0],body[1],('d',body[2]))))))
    bad_gp(key,(1,('E',both(guard,('@GP_L0',('b',0))))))
    _,m=defs['GP_M']
    def reverse_atom(t):
        if t[0]=='@CrossingGraph':
            return (t[0],t[2],t[1])
        return (t[0],)+tuple(reverse_atom(x) if type(x) is tuple else x for x in t[1:])
    bad_gp('GP_M',(2,reverse_atom(m)))
    _,s=defs['GP_Joint00']
    # An unannounced model-specific primitive at this boundary is forbidden.
    bad_gp('GP_Joint00',(2,both(s,nz(d(one)))))

    for key in desired():
        claim,proof=proofs[key]
        block('each goal',lambda:compare_goals({**proofs,key:(no(claim),proof)}))
    block('goals',lambda:compare_goals({k:v for k,v in proofs.items() if k!='row_equality'}))
    block('goals',lambda:compare_goals({k:v for k,v in proofs.items() if k!='graph_CutBox'}))
    block('goals',lambda:compare_goals({**proofs,'graph_Joint10':proofs['graph_Joint01']}))
    block('goals',lambda:compare_goals({**proofs,'graph_CutImage':proofs['graph_CutBox']}))

    # Leave all interface statements untouched and attack the derivation itself.
    name,claim,_=statements[0]
    def bad_proof(lines):
        p=swap(statements,0,(name,claim,lines))
        block('derivation',lambda:logic.Verifier(logic.Oracle(),strict=False).verify(
            swap(graph,3,p)),logic.Rejected)
    bad_proof((('allE',name,one),))                 # self-reference
    bad_proof((('bool',claim,()),))                 # theorem without premises

    bad=swap(roots,0,(roots[0][0],roots[1][1]))
    block('formula file',lambda:syntax.verify(swap(formulas,3,bad)),syntax.Rejected)
    i=next(i for i,t in enumerate(dag) if t[0]=='#')
    bad=swap(dag,i,('#',3,dag[i][2]))
    block('formula file',lambda:syntax.verify(swap(formulas,2,bad)),syntax.Rejected)
    bad=swap(program,0,swap(program[0],3,no(program[0][3])))
    block('formula file',lambda:syntax.verify(swap(formulas,1,bad)),syntax.Rejected)
    i=next(i for i,t in enumerate(edges) if t[0]=='#')
    bad=swap(edges,i,('=',*edges[i][1:]))
    block('formula file',lambda:syntax.verify(swap(formulas,4,bad)),syntax.Rejected)
    bad=swap(bare,3,(bare[3][0],bare[2][1]))
    block('formula file',lambda:syntax.verify(swap(formulas,5,bad)),syntax.Rejected)
    print('malformed copies or local mutations rejected',sum(rejected.values()),
          dict(sorted(rejected.items())))


def main(paths):
    if len(paths)!=2:
        raise SystemExit('usage: algebra_graph.py graph.json formulas.json')
    graph,formulas=map(read,paths)
    defs,proofs=replay(graph,formulas)
    failures(graph,formulas,defs,proofs)
    print('PASS. Conditional on the five assumptions and the semantics of raw-1.')
    print('No arithmetic realization or minimality claim.')


if __name__=='__main__':
    main(sys.argv[1:])
