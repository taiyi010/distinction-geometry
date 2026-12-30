"""Replay the syntax certificate. Only the standard library.
Usage: python3 -I -B -O algebra_syntax.py formulas.json
This module never imports the generator. It validates the lexical source,
checks the output DAG, and matches the two without expanding an enormous tree.
The source digest is a version pin, not a proof of the source's semantics.
"""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
import sys


SOURCE_PIN='ddedda40b390e110dc7eb692fa0b5f5bc4aab99639c695e899baff685ca0d627'
ROOTS=('TermD','End','High','Full','Sub','Joint00','Joint01','Joint10','Joint11',
       'Order','Strict','Disjoint','Meet','Complement','S','D','Diamond','Box',
       'ReadOpposite','ReadUndirected','MappedDirected','MappedImage','MappedBox',
       'CutOrder','CutDisjoint','CutOpposite','CutS','CutD','CutImage','CutBox')
UNARY={'End','High','Full'}
def digest(ob):
    return sha256(json.dumps(ob,separators=(',',':')).encode('ascii')).hexdigest()


class Rejected(ValueError):
    pass

def need(ok,reason):
    if not ok:raise Rejected(reason)

def seq(x,k=None):
    need(type(x) in (tuple,list) and (k is None or len(x)==k),'malformed array')
    return x
def nat(n):
    return type(n) is int and n>=0
def slot(n):
    need(nat(n) and n<3,'variable outside x,y,z')
    return n
def header(body):
    need(seq(body) and type(body[0]) is str,'missing opcode')
    return body[0]


# Metrics of the ordinary unshared syntax tree, stored in this order:
# rank, incidences of #, incidences of =, quantifiers, connectives.
def combine(op,*children):
    if op=='#':return (0,1,0,0,0)
    if op=='=':return (0,0,1,0,0)
    if op in ('A','E'):
        r,h,e,q,b=children[0]
        return (r+1,h,e,q+1,b)
    if op=='!':
        r,h,e,q,b=children[0]
        return (r,h,e,q,b+1)
    if op in ('&','|'):
        (r,h,e,q,b),(s,j,f,t,c)=children
        return (max(r,s),h+j,e+f,q+t,b+c+1)
    raise Rejected('unrecognized operator')

def parse_source(program):
    schemas={}
    costs={}
    def visit(f,scope):
        h=header(f)
        if h in ('F','T'):
            seq(f,1)
            # The only two symbols allowed for constant truth values in the
            # source stand for Ax(x=x) and its negation in the graph language.
            return (1,0,1,1,int(h=='F'))
        if h in ('#','='):
            seq(f,3)
            need(all(nat(v) and v in scope for v in f[1:]),'lexical atom out of scope')
            return combine(h)
        if h=='@':
            need(len(f)>=2 and type(f[1]) is str and f[1] in schemas,'forward or unknown call')
            seq(f,2+schemas[f[1]][0])
            need(all(nat(v) and v in scope for v in f[2:]),'bad actual argument')
            return costs[f[1]]
        if h in ('A','E'):
            _,v,g=seq(f,3)
            need(nat(v) and v not in scope,'lexical binder shadows an ancestor')
            return combine(h,visit(g,scope|{v}))
        if h in ('!','&','|'):
            seq(f,2 if h=='!' else 3)
            return combine(h,*(visit(g,scope) for g in f[1:]))
        raise Rejected('not a source instruction')
    for entry in seq(program):
        label,n,index,body=seq(entry,4)
        need(type(label) is str and label and label not in schemas,'bad definition')
        need(type(index) is str and nat(n) and n<=2,'bad index or arity')
        costs[label]=visit(body,set(range(n)))
        schemas[label]=(n,body)
    for name in ROOTS:
        need(name in schemas and schemas[name][0]==(1 if name in UNARY else 2),'missing or mistyped output')
    need(digest(program)==SOURCE_PIN,'unrecognized source revision')
    return schemas,costs


def parse_dag(raw):
    nodes=[]
    children=[]
    free=[]
    costs=[]
    for i,entry in enumerate(seq(raw)):
        op=header(entry)
        if op in ('#','='):
            _,x,y=seq(entry,3)
            ch=()
            scope=frozenset((slot(x),slot(y)))
        else:
            need(op in ('!','&','|','A','E'),'extra predicate or operator in pure graph DAG')
            seq(entry,2 if op=='!' else 3)
            ch=tuple(entry[1:]) if op in ('!','&','|') else (entry[2],)
            need(all(nat(j) and j<i for j in ch),'forward index or cycle in DAG')
            scope=frozenset().union(*(free[j] for j in ch))
            if op in ('A','E'):scope=scope-{slot(entry[1])}
        costs.append(combine(op,*(costs[j] for j in ch)))
        free.append(scope)
        children.append(ch)
        nodes.append(tuple(entry))
    return nodes,children,free,costs

def reachable(roots,children):
    queue=list(roots)
    seen=set()
    while queue:
        idx=queue.pop()
        if idx in seen:continue
        seen.add(idx)
        queue.extend(children[idx])
    return seen


# Check alpha-equivalence by invalidating *all* lexical names that a proposed
# graph quantifier would overwrite. Any later use of a dead name at an atom
# fails. There is no liveness analysis or choice of a spare slot here.
def match(schemas,nodes,outputs):
    visits=0
    @lru_cache(None)
    def invoke(name,bindings,i):
        n,f=schemas[name]
        need(n==len(bindings),'wrong invocation width')
        walk(f,dict(enumerate(bindings)),i)
    def walk(f,env,i):
        nonlocal visits
        visits+=1
        op=f[0]
        out=nodes[i]
        if op=='@':
            invoke(f[1],tuple(env[t] for t in f[2:]),i)
            return
        if op in ('T','F'):
            if op=='F':
                need(out[0]=='!','wrong constant false')
                out=nodes[out[1]]
            need(out[0]=='A' and nodes[out[2]]==('=',out[1],out[1]),'wrong constant true')
            return
        need(op==out[0],'source and output opcodes disagree')
        if op in ('#','='):
            a=env[f[1]]
            b=env[f[2]]
            need(a is not None and b is not None,'captured lexical variable')
            need(out[1:]==(a,b),'atom arguments changed')
        elif op in ('A','E'):
            c=out[1]
            new={key:(None if value==c else value) for key,value in env.items()}
            new[f[1]]=c
            walk(f[2],new,out[2])
        else:
            for source,child in zip(f[1:],out[1:]):walk(source,env,child)
    for name,i in outputs:
        invoke(name,tuple(range(schemas[name][0])),i)
    return invoke.cache_info().currsize,visits

def row_expansion(nodes,children,out,graph,targets):
    # Independent check of the equality-free variant by matching the
    # replacement schema at each old equality atom. No spare-slot heuristic.
    bare,kids,free,costs=parse_dag(graph)
    need(all(r[0]!='=' for r in bare),'equality in the edge-only output')
    @lru_cache(None)
    def pair(i,j):
        old=nodes[i]
        new=bare[j]
        op=old[0]
        if op=='=':
            _,x,y=old
            need(new[0]=='A' and new[1] not in (x,y),'captured argument in row equality')
            z=new[1]
            gate=bare[new[2]]
            need(gate[0]=='&','expected two implications')
            for a,b,arm in ((x,y,gate[1]),(y,x,gate[2])):
                imp=bare[arm]
                need(imp[0]=='|' and bare[imp[1]][0]=='!','bad row implication')
                need(bare[bare[imp[1]][1]]==('#',a,z) and bare[imp[2]]==('#',b,z),
                     'bad row comparison')
            return
        need(op==new[0],'changed opcode in equality-free version')
        if op=='#':need(old==new,'changed edge in equality-free version')
        if op in ('A','E'):need(old[1]==new[1],'changed binder in equality-free version')
        for k,l in zip(children[i],kids[j]):pair(k,l)
    rows=[]
    roots=[]
    for other,(name,i) in zip(seq(targets,len(out)),out):
        label,j=seq(other,2)
        need(label==name and nat(j) and j<len(bare),'bad row-expanded root')
        pair(i,j)
        n=1 if name in UNARY else 2
        need(free[j]==frozenset(range(n)),'row expansion has wrong free names')
        rank,h,e,q,b=costs[j]
        rows.append((name,j,len(reachable([j],kids)),rank,h,q,b))
        roots.append((name,j))
    need(len(reachable([j for _,j in roots],kids))==len(bare),'unreachable edge-only node')
    return rows,bare,roots

def verify(data):
    title,program,dag,outputs,bare,targets=seq(data,6)
    need(title=='pure-cross-2','bad certificate header')
    schemas,reference=parse_source(program)
    nodes,children,free,costs=parse_dag(dag)
    out=[]
    for item in seq(outputs):
        name,i=seq(item,2)
        need(type(name) is str and nat(i) and i<len(nodes),'bad output')
        out.append((name,i))
    need(tuple(s for s,i in out)==ROOTS,'different target list')
    checks=match(schemas,nodes,out)
    rows=[]
    for name,i in out:
        n=schemas[name][0]
        need(free[i]==frozenset(range(n)),'wrong free names')
        need(costs[i]==reference[name],'unfolded source cost differs')
        rank,h,e,q,c=costs[i]
        rows.append((name,i,len(reachable([i],children)),rank,h,e,h+e,q,c))
    need(len(reachable([i for _,i in out],children))==len(nodes),'unreachable nodes')
    alt,plain,tgt=row_expansion(nodes,children,out,bare,targets)
    for a,b in zip(rows,alt):
        need(b[4]==a[4]+4*a[5] and b[5]==a[7]+a[5] and b[6]==a[8]+5*a[5],
             'wrong cost of expanded equality')
        need(a[3]<=b[3]<=a[3]+1,'wrong rank of expanded equality')
    return rows,checks,schemas,nodes,out,alt,plain,tgt


# A finite regression test, in addition to the exact structural proof.
# Each bit represents an arbitrary *directed*, possibly looped binary table.
# The lexical interpreter and the three-slot interpreter share no caches.
def compare_small(n,schemas,nodes,out,row=False):
    width=1<<(n*n)
    all_bits=(1<<width)-1
    columns=[]
    for k in range(n*n):
        stride=1<<k
        columns.append((all_bits//((1<<stride)+1))<<stride)
    @lru_cache(None)
    def atom(op,x,y):
        if op=='#':return columns[x*n+y]
        if not row:return all_bits if x==y else 0
        same=all_bits
        for z in range(n):
            same&=all_bits^(columns[x*n+z]^columns[y*n+z])
        return same
    @lru_cache(None)
    def run(name,args):
        return interp(schemas[name][1],dict(enumerate(args)))
    def interp(f,env):
        h=f[0]
        if h=='T':return all_bits
        if h=='F':return 0
        if h in ('#','='):return atom(h,env[f[1]],env[f[2]])
        if h=='@':return run(f[1],tuple(env[j] for j in f[2:]))
        if h=='!':return all_bits^interp(f[1],env)
        if h=='&':return interp(f[1],env)&interp(f[2],env)
        if h=='|':return interp(f[1],env)|interp(f[2],env)
        acc=all_bits if h=='A' else 0
        for v in range(n):
            g=interp(f[2],{**env,f[1]:v})
            acc=acc & g if h=='A' else acc | g
        return acc
    world=list(product(range(n),repeat=3))
    coords={abc:j for j,abc in enumerate(world)}
    shift={(k,j):[coords[abc[:k]+(i,)+abc[k+1:]] for i in range(n)]
           for k in range(3) for j,abc in enumerate(world)}
    tables=[]
    for item in nodes:
        h=item[0]
        if h in ('#','='):
            tab=[atom(h,v[item[1]],v[item[2]]) for v in world]
        elif h=='!':
            tab=[all_bits^u for u in tables[item[1]]]
        elif h in ('&','|'):
            us,vs=tables[item[1]],tables[item[2]]
            tab=[(u&v if h=='&' else u|v) for u,v in zip(us,vs)]
        else:
            values=tables[item[2]]
            tab=[]
            for j in range(len(world)):
                acc=0 if h=='E' else all_bits
                for i in shift[item[1],j]:
                    acc=(acc|values[i]) if h=='E' else (acc & values[i])
                tab.append(acc)
        tables.append(tab)
    for name,i in out:
        for j,v in enumerate(world):
            need(run(name,v[:schemas[name][0]])==tables[i][j],'finite evaluation disagrees')
    return width*len(world)*len(out)


def negative_tests(data):
    # Only copies of a few arrays are changed, never the verified data.
    title,program,dag,roots,bare,targets=data
    def replace(i,entry):
        rows=list(dag)
        rows[i]=entry
        return [title,program,rows,roots,bare,targets]
    leaf=next(i for i,t in enumerate(dag) if t[0]=='#')
    _,a,b=dag[leaf]
    binder=next(i for i,t in enumerate(dag) if t[0]=='A')
    _,slot0,child=dag[binder]
    alt=list(roots)
    ix=next(i for i,r in enumerate(alt) if r[0]=='Joint01')
    alt[ix]=('Joint01',dict(roots)['Joint10'])
    source=list(program)
    name,n,ix0,formula=source[0]
    source[0]=(name,n,ix0,('@',name,0,1))
    source2=list(program)
    source2[0]=(name,n,ix0,('!',formula))
    cap=list(bare)
    rowgate=next(i for i,t in enumerate(bare) if t[0]=='A')
    _,k,child2=cap[rowgate]
    cap[rowgate]=('A',(k+1)%3,child2)
    cases=[
        ('fourth name',replace(leaf,('#',3,b))),
        ('alien relation',replace(leaf,('d',a,b))),
        ('forward node',replace(leaf,('!',leaf))),
        ('reversed edge',replace(leaf,('#',b,a))),
        ('binder capture',replace(binder,('A',(slot0+1)%3,child))),
        ('swapped target',[title,program,dag,alt,bare,targets]),
        ('recursive call',[title,source,dag,roots,bare,targets]),
        ('source revision',[title,source2,dag,roots,bare,targets]),
        ('captured row equality',[title,program,dag,roots,cap,targets])]
    for label,bad in cases:
        try:verify(bad)
        except Rejected as ex:print('rejected',label,'-',str(ex))
        else:raise Rejected('accepted corrupted example '+label)

def report(data):
    rows,checks,schemas,nodes,out,alt,plain,tgt=verify(data)
    print('source pin',SOURCE_PIN)
    print('certificate digest',digest(data))
    print('source families',len({s.split(':')[0] for s in schemas}),
          'specializations',len(schemas),'DAG nodes',len(nodes))
    print('opcodes',dict(sorted(Counter(t[0] for t in nodes).items())))
    print('alpha checks: instantiated calls',checks[0],'lexical visits',checks[1])
    print('root node reachable rank graph equality atoms quantifiers connectives')
    for row in rows:print(*row)
    print('edge-only DAG nodes',len(plain),'opcodes',dict(sorted(Counter(t[0] for t in plain).items())))
    print('root node reachable rank graph quantifiers connectives')
    for row in alt:print(*row)
    for n in (1,2,3):
        total=compare_small(n,schemas,nodes,out)
        total2=compare_small(n,schemas,plain,tgt,row=True)
        print('n',n,'arbitrary binary tables',1<<(n*n),
              'slot tests: ordinary equality',total,'row equality',total2)
    negative_tests(data)
    print('PASS. Syntax and unfolding only. No algebraic correctness claim.')

if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('usage: algebra_syntax.py certificate.json')
    with open(sys.argv[1],encoding='utf-8') as file:report(json.load(file))
