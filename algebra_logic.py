"""Independent verifier of the raw-1 proof object.
No generator, legacy kernel, solver, or downloaded code is imported.
Run: python3 -I -O algebra_logic.py certificates/raw.json

Bound variables use the HEIGHT of their binder, not the distance to it.
Consequence is checked using Boolean cells and unions of their truth profiles.
"""
import json
import sys
from functools import lru_cache
from collections import Counter


class Rejected(ValueError):
    pass


def require(valid, reason):
    if not valid:
        raise Rejected(reason)


def identifier(name):
    return type(name) is str and name.isascii() and name.isidentifier()


def tree(raw):
    if type(raw) is list:
        return tuple(tree(x) for x in raw)
    require(type(raw) in (str, int), 'illegal token')
    return raw


def exact(seq, size=None):
    require(type(seq) is tuple and (size is None or len(seq) == size), 'bad container or arity')
    return seq


def fields(node):
    exact(node)
    require(len(node)>0 and type(node[0]) is str, 'expression missing operator')
    return node[0],node[1:]


@lru_cache(None)
def height(node):
    # Works for the original arrays (as tuples) and canonical ASTs.
    h, children=fields(node)
    return int(h in ('A','E'))+max((height(c) for c in children if type(c) is tuple),default=0)


def scan(node, is_term, scoped, symbols, binders=()):
    """Convert all references to nodes with absolute lexical names by height."""
    h,args=fields(node)
    if is_term:
        if h=='b':
            i,=exact(args,1)
            require(type(i) is int and 0<=i<len(binders),'bound variable outside scope')
            return ('slot',binders[~i])
        if h=='v':
            s,=exact(args,1)
            require(identifier(s) and s in scoped,'free parameter outside scope')
            return ('par',s)
        arities={'0':0,'1':0,'*':2,'+':2,'~':1,'d':1,'e':1}
        require(arities.get(h)==len(args),'bad term')
        child_term=True
    elif h in ('A','E'):
        inner,=exact(args,1)
        k=height(node)
        return (h,k,scan(inner,False,scoped,symbols,binders+(k,)))
    elif h in ('&','|','!','->','='):
        exact(args,1 if h=='!' else 2)
        child_term=False
    else:
        # No free relation letter R is needed anywhere in the delivered object.
        require(len(args)==(1 if h=='n' else symbols.get(h)),'unrecognized predicate/arity')
        child_term=True
    return (h,)+tuple(scan(c,child_term,scoped,symbols,binders) for c in args)


def replace(node, old, new):
    if node==old:
        return new
    return tuple(replace(t,old,new) if type(t) is tuple else t for t in node)


def free_names(node):
    if node[0]=='par':
        yield node[1]
    else:
        for child in node[1:]:
            if type(child) is tuple:
                yield from free_names(child)


def bind(kind,s,body):
    k=1+height(body)
    return (kind,k,replace(body,('par',s),('slot',k)))


def open_as(formula, kind, arg):
    require(formula[0]==kind,'wrong binder')
    require(not any(n[0]=='slot' for n in walk(arg)), 'illegal open term')
    return replace(formula[2],('slot',formula[1]),arg)


def walk(n):
    yield n
    for y in n[1:]:
        if type(y) is tuple:
            yield from walk(y)


# Independent theorem and input specifications in named variables.
def V(s):return ('par',s)
def neg(t):return ('~',t)
def inter(x,y):return ('*',x,y)
def join(x,y):return ('+',x,y)
def D(x):return ('d',x)
def member(x):return ('n',('e',x))
def nz(x):return ('n',x)
def notf(p):return ('!',p)
def both(x,y):return ('&',x,y)
def one(x,y):return ('|',x,y)
def equiv(x,y):return ('=',x,y)
def implies(x,y):return ('->',x,y)
def call(sym,*xs):return ('@'+sym,)+xs
def different(a,b):return nz(join(inter(a,neg(b)),inter(b,neg(a))))
def equal(a,b):return notf(different(a,b))
def incl(a,b):return notf(nz(inter(a,neg(b))))
def nonend(a):return both(nz(a),nz(neg(a)))
def access(a,b):return one(nz(inter(a,D(b))),nz(inter(b,D(a))))
def all_of(names,body):
    for s in reversed(names):
        body=bind('A',s,body)
    return body


def specification():
    a,b,c,x=map(V,'abcx')
    split=implies(nz(a), bind('E','b',both(nz(b),both(incl(b,a), nz(inter(a,neg(b)))))))
    hypotheses={
        'split':all_of('a',split),
        'bottom':notf(nz(D(('0',)))),
        'mono':all_of('ab',implies(incl(a,b),incl(D(a),D(b)))),
        'add':all_of('ab',equal(D(join(a,b)),join(D(a),D(b)))),
        'down':all_of('ab',implies(both(incl(a,b),member(b)),member(a))),
        'join':all_of('ab',implies(both(member(a),member(b)),member(join(a,b)))),
        'dual':all_of('a',equiv(member(a),notf(member(neg(a))))),
        'proper':notf(member(('1',))),
        'universal':all_of('a',implies(nz(a),notf(member(D(a))))),
    }
    ax, bx, cx = [call('Answer',t,x) for t in (a,b,c)]
    mid=lambda a,b,c:call('Middle',a,b,c)
    okrow=both(both(nz(neg(a)),nz(neg(b))),nz(neg(c)))
    diff=both(both(different(a,b),different(a,c)),different(b,c))
    obs={
        'Answer':('ab',both(incl(b,a),access(b,neg(a)))),
        'Middle':('abc',bind('A','x',both(implies(both(ax,cx),bx),implies(bx,one(ax,cx))))),
        'Col':('abc',both(both(okrow,diff),one(one(mid(a,b,c),mid(a,c,b)),mid(b,a,c)))),
        'Raw':('abc',both(both(both(nz(a),nz(b)),nz(c)),call('Col',a,b,c))),
    }
    defs={s:all_of(names,equiv(call(s,*map(V,names)),body)) for s,(names,body) in obs.items()}
    order=equiv(call('CapOrder',neg(b),neg(a)),incl(a,b))
    complement=equiv(call('Compl',neg(a),neg(b)),equal(a,neg(b)))
    contact=equiv(call('Recovered',neg(a),neg(b)),both(notf(nz(inter(a,b))),access(a,b)))
    goal=all_of('ab',implies(both(nonend(a),nonend(b)),both(both(order,complement),contact)))
    return hypotheses,defs,goal


def new_definition(sym,k,body,previous):
    require(identifier(sym) and type(k) is int and 0<=k<100,'invalid symbol')
    key='@'+sym
    require(key not in previous,'duplicate predicate')
    # Interpret the defining body with placeholders as bound by future universal closure.
    head=(key,)+tuple(('b',k-1-j) for j in range(k))
    scan(body,False,(),previous,tuple(height(body)+j for j in range(k,0,-1)))
    full=('=',head,body)
    for _ in range(k):
        full=('A',full)
    previous[key]=k
    return scan(full,False,(),previous)


def propositional(node):
    if node[0] in ('!','&','|','->','='):
        for child in node[1:]:
            yield from propositional(child)
    else:
        yield node


def cells(term):
    if term[0] in ('par','d','e'):
        yield term
    elif term[0] in ('*','+','~'):
        for child in term[1:]:
            yield from cells(child)
    else:
        require(term[0] in ('0','1'),'unclosed local term')


class Verifier:
    def __init__(self, oracle, strict=True):
        self.oracle=oracle
        self.strict=strict
        self.closed={}
        self.predicates={}
        self.counts=Counter()
        self.by_proof={}
        self.max_atoms=self.max_nz=self.max_local=0
        self.using=set()
        self.dependencies={}

    def record(self,tag,statement):
        require(identifier(tag) and tag not in self.closed,'invalid theorem name')
        require(not set(free_names(statement)),'open theorem')
        self.closed[tag]=statement

    def branch(self,proof,context=(),names=frozenset()):
        require(exact(proof),'empty subproof')
        def cite(ref):
            if type(ref) is int:
                require(0<=ref<len(context),'out of scope reference')
                return context[ref]
            require(identifier(ref) and ref in self.closed,'missing closed reference')
            self.using.add(ref)
            return self.closed[ref]
        def formula(q):return scan(q,False,names,self.predicates)
        def term(t):return scan(t,True,names,self.predicates)
        for line in proof:
            tag,data=fields(line)
            self.counts[tag]+=1
            if tag=='bool':
                raw,refs=exact(data,2)
                claim=formula(raw)
                hypotheses=tuple(cite(x) for x in exact(refs))
                node=notf(claim)
                for premise in reversed(hypotheses):
                    node=both(premise,node)
                atoms=tuple(dict.fromkeys(propositional(node)))
                tests=[a[1] for a in atoms if a[0]=='n']
                gens=tuple(dict.fromkeys(g for t in tests for g in cells(t)))
                self.max_atoms=max(self.max_atoms,len(atoms))
                self.max_nz=max(self.max_nz,len(tests))
                self.max_local=max(self.max_local,len(gens))
                require(self.oracle(node,atoms,tests,gens),'refutable local consequence')
                out=claim
            elif tag=='assume':
                prem,sub=exact(data,2)
                a=formula(prem)
                out=implies(a,self.branch(sub,context+(a,),names))
            elif tag in ('allI','someE'):
                ref,z,sub=exact(data,3)
                require(identifier(z) and z not in names,'stale eigenparameter')
                if tag=='allI':
                    outer=formula(ref)
                    actual=self.branch(sub,context,names|{z})
                    out=bind('A',z,actual)
                    require(out==outer,'universal abstraction differs')
                else:
                    witness=open_as(cite(ref),'E',V(z))
                    out=self.branch(sub,context+(witness,),names|{z})
                    require(z not in set(free_names(out)),'witness escaped')
            elif tag=='allE':
                ref,t=exact(data,2)
                out=open_as(cite(ref),'A',term(t))
            elif tag=='someI':
                goal,wit,ref=exact(data,3)
                out=formula(goal)
                require(open_as(out,'E',term(wit))==cite(ref),'existential witness mismatch')
            elif tag=='substitute':
                eq,source,frame,x,y=exact(data,5)
                left,right=term(x),term(y)
                require(cite(eq)==equal(left,right),'wrong equality proof')
                frame=formula(('A',frame))
                require(open_as(frame,'A',left)==cite(source),'substitution premise not matched')
                out=open_as(frame,'A',right)
            else:
                raise Rejected('unknown inference')
            require(set(free_names(out))<=names,'parameter leaked')
            context=context+(out,)
        return context[-1]

    def verify(self,data):
        tag,hyps,defs,proofs=exact(data,4)
        require(tag=='raw-1','unrecognized document')
        req_h,req_def,goal=specification()
        for entry in exact(hyps):
            s,raw=exact(entry,2)
            self.record(s,scan(raw,False,(),{}))
        if self.strict:
            require(req_h==self.closed,'assumptions changed')
        for entry in exact(defs):
            sym,k,raw=exact(entry,3)
            self.record('def_'+sym,new_definition(sym,k,raw,self.predicates))
        if self.strict:
            require(all(self.closed.get('def_'+s)==f for s,f in req_def.items()),'observation changed')
        require(exact(proofs),'no theorems')
        for entry in proofs:
            label,claim,lines=exact(entry,3)
            target=scan(claim,False,(),self.predicates)
            self.using=set()
            old=sum(self.counts.values())
            try:
                proved=self.branch(lines)
            except Rejected as exc:
                raise Rejected(f'{label}: {exc}') from exc
            require(proved==target,'statement does not match proof')
            self.record(label,proved)
            self.by_proof[label]=sum(self.counts.values())-old
            self.dependencies[label]=self.using
        if self.strict:
            require(label=='final_on_originals' and goal==target,'wrong final statement')
        required={label}
        for theorem in reversed(self.dependencies):
            if theorem in required:
                required.update(self.dependencies[theorem])
        return required


@lru_cache(None)
def table(n):
    """n generators admit 2**n cells. Columns are packed into Python integers."""
    all_bits=(1 << (1<<n))-1
    return all_bits, tuple((all_bits//((1<<(1<<k))+1)) << (1<<k) for k in range(n))


def column(x,letters,universe):
    h=x[0]
    if x in letters:return letters[x]
    if h=='1':return universe
    if h=='0':return 0
    if h=='~':return universe ^ column(x[1],letters,universe)
    u,v=[column(c,letters,universe) for c in x[1:]]
    if h=='*':return u & v
    if h=='+':return u | v
    raise Rejected('unrecognized Boolean operation')


class BDD:
    """An ordered binary decision diagram for the global propositional circuit."""
    def __init__(self,atoms):
        self.index={x:i for i,x in enumerate(atoms)}
        stop=len(atoms)
        self.gates=[(stop,0,0),(stop,1,1)]
        self.unique={}
        self.memo={}

    def node(self,i,left,right):
        if left==right:return left
        key=i,left,right
        if key not in self.unique:
            self.unique[key]=len(self.gates)
            self.gates.append(key)
        return self.unique[key]

    def apply(self,op,a,b):
        if a<=1 and b<=1:
            return int({'&':a & b,'|':a | b,'->':a<=b,'=':a==b}[op])
        key=op,a,b
        if key not in self.memo:
            i,l,r=self.gates[a]
            j,s,t=self.gates[b]
            k=min(i,j)
            if i>k:l=r=a
            if j>k:s=t=b
            low=self.apply(op,l,s)
            high=self.apply(op,r,t)
            self.memo[key]=self.node(k,low,high)
        return self.memo[key]

    def circuit(self,f):
        if f in self.index:
            return self.node(self.index[f],0,1)
        if f[0]=='!':
            return self.apply('=',self.circuit(f[1]),0)
        return self.apply(f[0],self.circuit(f[1]),self.circuit(f[2]))


class Oracle:
    def __init__(self):
        self.calls=self.pure=self.max_gates=0
        self.max_cells=0

    def __call__(self,node,atoms,tests,gens):
        self.calls+=1
        graph=BDD(atoms)
        root=graph.circuit(node)
        self.max_gates=max(self.max_gates,len(graph.gates))
        if not root:
            self.pure+=1
            return True
        # A Boolean algebra assignment picks a NONEMPTY family of cells.
        # For each path of the BDD, take the greatest family not forbidden
        # by any negative nonemptiness test. If it does not realize all
        # positive tests then no smaller family can. An opaque atom does not
        # add a cell restriction. Positive tests may use different cells.
        universe,cols=table(len(gens))
        self.max_cells=max(self.max_cells,universe.bit_count())
        letters=dict(zip(gens,cols))
        profiles=[column(a[1],letters,universe) if a[0]=='n' else None for a in atoms]

        def realizable(root,candidates,demands):
            if not root or not candidates:return False
            if any(not (candidates & d) for d in demands):return False
            if root==1:return True
            i,lo,hi=graph.gates[root]
            event=profiles[i]
            if event is None:
                return realizable(lo,candidates,demands) or realizable(hi,candidates,demands)
            return (realizable(lo,candidates & ~event,demands)
                    or realizable(hi,candidates,demands+(event,)))

        return not realizable(root,universe,())


def run(path):
    with open(path,encoding='utf-8') as f:
        data=tree(json.load(f))
    oracle=Oracle()
    verifier=Verifier(oracle)
    required=verifier.verify(data)
    print('raw-1 strict hypotheses, Answer / Middle / Col / Raw and original goals: exact match')
    print(f'{len(data[1])} hypotheses, {len(data[2])} definitions, {len(data[3])} theorems')
    print('independent closed replay:',sum(verifier.counts.values()),'steps',dict(sorted(verifier.counts.items())))
    print('false_probe_shape:',verifier.by_proof['false_probe_shape'])
    print('not cited in final dependency closure:',sorted(set(verifier.closed)-required))
    print('local consequences',oracle.calls,'propositional alone',oracle.pure,'with cell analysis',oracle.calls-oracle.pure)
    print('max atoms, nonempty tests, local letters:',verifier.max_atoms,verifier.max_nz,verifier.max_local)
    print('max decision nodes incl. intermediates:',oracle.max_gates,'max cells actually used:',oracle.max_cells)


if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit('python3 -I -O algebra_logic.py certificates/raw.json')
    run(sys.argv[1])
