"""Audit of the proof and both unmarked W DAGs.
Usage: python3 -I -B -O algebra_triples.py certificates

No builder is imported. Use algebra_kernel and algebra_logic for independent proof
replays. The pre-existing graph and graph-syntax certificates are checked by
the separate auditor. All procedure-specific specifications,
source checks, variable checks and replacement checks for W are here.
"""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from importlib.util import spec_from_file_location, module_from_spec
from itertools import product
from pathlib import Path
import json
import sys

def import_check(name):
    spec=spec_from_file_location(name,Path(__file__).resolve().with_name(name+'.py'))
    item=module_from_spec(spec)
    spec.loader.exec_module(item)
    return item

G=import_check('algebra_graph')
K=import_check('algebra_kernel')
need,unpack=G.need,G.unpack
pin='510c4594543db15a6aaf7ee8f394084b07e6da8f2e03bc8b2908b3d394295af3'
roles=('Far','Hub','Image','Peak','Less','Upper','Cross')
prefix=12,117
slots=frozenset(range(3))
calls=frozenset(product(slots,repeat=2))

def eq_program():
    # This is the exact expression replaced at each equality occurrence.
    a=('@','Closed',0,2)
    b=('@','Closed',1,2)
    return (('Closed',2,('A',2,('!',('W',0,1,2)))),
            ('Twin',2,('A',2,('&',('|',('!',a),b),('|',('!',b),a)))))

def specified_w():
    # Distinctness is nonzero symmetric difference. The tester ranges over
    # nonzero nonunits. There is no inequality constraint on the tester.
    def mode(atom,p,x,y):
        return G.some(3,G.both(G.vertex(3),G.both(G.no(atom(3,p)),atom(3,x),atom(3,y))))
    diff=lambda x,y:G.nz(G.cup(G.minus(x,y),G.minus(y,x)))
    hidden=lambda a,b:('@Cross',a,b)
    W=G.both(diff(0,1),diff(0,2),diff(1,2),mode(G.edge,0,1,2),
             mode(G.edge,1,0,2),mode(G.edge,2,0,1))
    return {'IR_Mode':(3,mode(hidden,0,1,2)),'IR_W':(3,W)}

def arm(i,depth):
    terminal=G.both(G.nz(depth),G.le(depth,G.inv(G.d(G.one))))
    return G.some(depth,G.both(terminal,G.eq(i,G.d(depth))))

def specified_goals():
    def match(name,n,formula):
        p=G.iff(('@IR_'+name,*range(n)),formula)
        q=G.then(G.both(*(G.vertex(i) for i in range(n))),p)
        for i in reversed(range(n)):
            q=G.allv(i,q)
        return q
    maximal=('@Maximal',0)
    incl=lambda i,j:('@NeighborInclusion',i,j)
    less=G.both(arm(0,2),arm(1,2),G.both(G.le(0,1),G.nz(G.minus(1,0))))
    return {
        'ir_far': match('Far',2,G.either(incl(0,1),incl(1,0))),
        'ir_hub': match('Hub',1,G.either(maximal,arm(0,1))),
        'ir_image': match('Image',1,arm(0,1)),
        'ir_peak': match('Peak',1,maximal),
        'ir_less': match('Less',2,less),
        'ir_upper': match('Upper',1,('@Thin',G.inv(0))),
        'ir_final': match('Cross',2,G.edge(0,1)),
        'ir_equal': match('Twin',2,G.eq(0,1))
    }

def check_goals(proofs):
    for tag,val in specified_goals().items():
        need(tag in proofs and G.levels(proofs[tag][0])==val,'target '+tag)

def term_slot(i,env):
    need(type(i) is int and i in env,'unbound source argument')
    return env.index(i)

def semantics(body,env,known):
    # Translate from lexical declarations to absolute argument levels,
    # independently of the raw-1 generator's treatment of de Bruijn offsets.
    need(unpack(body),'empty expression')
    op=body[0]
    if op in ('=','W','@'):
        if op=='@':
            need(len(body)>=2 and type(body[1]) is str and body[1] in known,'forward reference')
            label=body[1]
            args=body[2:]
            need(len(args)==known[label][0],'source arity')
        else:
            args=body[1:]
            need(len(args)==(3 if op=='W' else 2),'atomic arity')
        values=tuple(term_slot(i,env) for i in args)
        if op=='=':return G.eq(*values)
        return ('@IR_'+('W' if op=='W' else label),*values)
    if op in ('A','E'):
        _,index,expr=unpack(body,3)
        need(type(index) is int and index>=0 and index not in env,'ambiguous lexical binder')
        i=len(env)
        p=semantics(expr,(*env,index),known)
        return (op,i,(G.then if op=='A' else G.both)(G.vertex(i),p))
    need(op in ('!','&','|') and len(body)==(2 if op=='!' else 3),'bad connective')
    return (op,*(semantics(x,env,known) for x in body[1:]))

def symbols(program,defs):
    serial=json.dumps(program,separators=(',',':')).encode()
    need(sha256(serial).hexdigest()==pin,'source version')
    required=specified_w()
    table={}
    for row in (*program,*eq_program()):
        label,k,body=unpack(row,3)
        name='IR_'+label
        need(name not in required and k in (1,2,3),'symbol collision or arity')
        required[name]=(k,semantics(body,tuple(range(k)),table))
        table[label]=(k,body)
    need(set(required)=={name for name in defs if name.startswith('IR_')},'definition inventory')
    for name,(k,body) in required.items():
        width,raw=defs[name]
        need(k==width and G.levels(raw,k)==body,'wrong semantic expansion '+name)
    return table

def link(graph,proof,syntax):
    tag,hyps,decl,doc=unpack(proof,4)
    need(tag=='raw-1','proof version')
    G.compare_hypotheses(hyps)
    n,m=prefix
    need(graph[1]==hyps and graph[2][:n]==decl[:n] and graph[3][:m]==doc[:m],
         'algebraic prefix differs from the separately checked graph certificate')
    deps=G.keyed(decl,3)
    G.compare_observation(deps)
    need(all(row[0].startswith('IR_') for row in decl[n:]),'unexpected extra predicate')
    need(all(row[0].startswith('ir_') for row in doc[m:]),'unexpected extra proof')
    check_goals(G.keyed(doc,3))
    return symbols(syntax[1],deps)

def idx(n,bound):
    need(type(n) is int and 0<=n<bound,'index out of bounds')
    return n

def children(node):
    if node[0] in ('W','='):return ()
    if node[0] in ('A','E'):return node[2:]
    return node[1:]

class Dag:
    def __init__(self,nodes,bare):
        self.nodes=unpack(nodes)
        self.fv=[]
        self.cost=[]
        self.where={}
        for j,entry in enumerate(nodes):
            need(unpack(entry) and entry not in self.where,'empty or duplicate node')
            self.where[entry]=j
            h=entry[0]
            need(h in ('!','&','|','A','E','W','=') and not (bare and h=='='),'primitive')
            unpack(entry,{'W':4,'!':2}.get(h,3))
            sub=children(entry)
            for i in sub:idx(i,j)
            if h in ('=','W'):
                names=frozenset(idx(i,3) for i in entry[1:])
                cost=(0,int(h=='W'),int(h=='='),0,0)
            else:
                names=frozenset().union(*(self.fv[k] for k in sub))
                binder=h in ('A','E')
                if binder:names=names-{idx(entry[1],3)}
                # rank, W leaves, equality leaves, quantifiers, connectives.
                rs,ws,es,qs,bs=zip(*(self.cost[k] for k in sub))
                cost=(max(rs)+binder,sum(ws),sum(es),sum(qs)+binder,sum(bs)+(not binder))
            self.fv.append(names)
            self.cost.append(cost)
    def complete(self,roots):
        live=set(roots)
        for i in range(len(self.nodes)-1,-1,-1):
            if i in live:live.update(children(self.nodes[i]))
        need(live==set(range(len(self.nodes))),'unverified DAG entry')

@lru_cache(None)
def read_set(body):
    op=body[0]
    if op=='@':return frozenset(body[2:])
    if op in ('=','W'):return frozenset(body[1:])
    if op in ('A','E'):return read_set(body[2])-{body[1]}
    return frozenset().union(*(read_set(t) for t in body[1:]))

class Match:
    def __init__(self,table,dag):
        self.table,self.dag=table,dag
        self.seen=set()
    def apply(self,name,args,i):
        k,t=self.table[name]
        need(len(args)==k,'call arity')
        idx(i,len(self.dag.nodes))
        key=(name,args,i)
        if key in self.seen:return
        self.visit(t,dict(enumerate(args)),i)
        self.seen.add(key)
    def visit(self,t,env,i):
        h=t[0]
        want={env[a] for a in read_set(t)}
        need(want==self.dag.fv[i],'changed free slots')
        node=self.dag.nodes[i]
        if h=='@':
            return self.apply(t[1],tuple(env[k] for k in t[2:]),i)
        need(h==node[0],'operator mismatch')
        if h in ('=','W'):
            need(tuple(env[k] for k in t[1:])==node[1:],'argument mismatch')
        elif h in ('A','E'):
            _,slot,child=node
            need(slot not in want,'capture')
            self.visit(t[2],{**env,t[1]:slot},child)
        else:
            for part,child in zip(t[1:],node[1:]):self.visit(part,env,child)

def check_tiles(name,rows,matcher):
    table={}
    for row in rows:
        a,b,i=unpack(row,3)
        need((idx(a,3),idx(b,3)) not in table,'repeated ordered pair')
        matcher.apply(name,(a,b),i)
        table[a,b]=i
    need(set(table)==calls,'missing ordered pair')
    return table

def substitute(nodes,target,op,tiles):
    out=[]
    for h,*data in nodes:
        if h==op:
            pos=tiles[tuple(data)]
        else:
            if h in ('=','W'):node=(h,*data)
            elif h in ('A','E'):node=(h,data[0],out[data[1]])
            else:node=(h,*(out[k] for k in data))
            need(node in target.where,'non-atomic substitution changed its parent')
            pos=target.where[node]
        out.append(pos)
    return tuple(out)

def syntax_check(table,syntax,base):
    name,_,nodes,roots,tiles,results,nodes2,eqtiles,post=unpack(syntax,9)
    need(name=='ir-lex-2','syntax version')
    ordinary=Dag(nodes,False)
    bare=Dag(nodes2,True)
    m1=Match(table,ordinary)
    m2=Match(table,bare)
    need(tuple(k for k,i in roots)==roles,'input-root order')
    for k,i in roots:m1.apply(k,tuple(range(table[k][0])),i)
    crossed=check_tiles('Cross',tiles,m1)
    equals=check_tiles('Twin',eqtiles,m2)
    certified=substitute(base[2],ordinary,'#',crossed)
    need(tuple((k,certified[i]) for k,i in base[3])==results,'wrong endpoint')
    need(substitute(nodes,bare,'=',equals)==post,'wrong pure-image map')
    ordinary.complete(set(crossed.values())|{i for k,i in (*roots,*results)})
    bare.complete(set(equals.values())|set(post))
    for i,j in enumerate(post):
        need(ordinary.fv[i]==bare.fv[j],'pure free positions')
        r,w,q,ns,cs=ordinary.cost[i]
        b,w0,q0,n0,c0=bare.cost[j]
        need(r<=b<=r+2 and w+4*q==w0 and q0==0 and n0==ns+5*q and c0==cs+9*q,
              'unexpected equality-removal cost')
    return ordinary,bare,len(m1.seen),len(m2.seen)

def replay(proof):
    print('Starting both independent proof replays for W',flush=True)
    _,rules=K.replay(proof)
    checker=G.logic.Verifier(G.logic.Oracle(),strict=False)
    checker.verify(proof)
    need(rules==checker.counts,'replay count discrepancy')
    n,m=prefix
    hyp,decl=G.keyed(proof[1],2),G.keyed(proof[2],3)
    print('5 hypotheses, %d definitions, %d theorems, %d proof steps'%
          (len(decl),len(proof[3]),sum(rules.values())))
    print('New definitions, theorems, steps',len(decl)-n,len(proof[3])-m,
           sum(checker.by_proof[row[0]] for row in proof[3][m:]))
    print('Proof rules',dict(sorted(rules.items())))
    print('Oracle, propositional, max cells',checker.oracle.calls,checker.oracle.pure,
          checker.oracle.max_cells)
    for keys in (('ir_final',),('ir_equal',),tuple(specified_goals())):
        print('Closed dependencies',keys[0] if len(keys)==1 else 'all eight roots',
              'axioms / definitions / proofs',*G.dependency_check(checker,keys,hyp,decl))
    return checker

def print_metrics(result,syntax):
    a,b,x,y=result
    print('Matched instances',x,'ordinary,',y,'for equality')
    print('DAG nodes',len(a.nodes),len(b.nodes),'w/ equality and pure W')
    print('Metrics: root, ordinary id, rank W = quantifiers connectives,',
          'pure id, rank W = quantifiers connectives')
    for k,i in (*syntax[3],*syntax[5]):
        j=syntax[8][i]
        print(k,i,*a.cost[i],j,*b.cost[j])
    j=syntax[7][1][2]
    print('Pure equality at slots 0,1',j,*b.cost[j])

def faults(graph,proof,syntax,table,base):
    tally=Counter()
    swap=G.swap
    def reject(label,fn,kind=G.Rejected):
        try:fn()
        except kind:tally[label]+=1
        else:raise RuntimeError('accepted mutation '+label)
    for i,(k,q) in enumerate(proof[1]):
        reject('premise',lambda:link(graph,swap(proof,1,swap(proof[1],i,(k,G.no(q)))),syntax))
    reject('premise',lambda:link(graph,swap(proof,1,proof[1]+(('extra',('n',G.one)),)),syntax))
    defs=G.keyed(proof[2],3)
    for name,(k,q) in defs.items():
        if name.startswith('IR_'):
            reject('semantic link',lambda:symbols(syntax[1],{**defs,name:(k,G.no(q))}))
    reject('wrong raw graph',lambda:link(graph,swap(proof,2,swap(proof[2],4,
            ('CrossingGraph',2,('n',G.one)))),syntax))
    proofs=G.keyed(proof[3],3)
    for tag in specified_goals():
        q,d=proofs[tag]
        reject('target',lambda:check_goals({**proofs,tag:(G.no(q),d)}))
    reject('source',lambda:symbols(syntax[1][:-1],defs))
    # Preserve all statements. On a tiny isolated proof document, replace
    # its first derivation by a circular reference or a vacuous inference.
    for tag in ('ir_equal','ir_final'):
        q=proofs[tag][0]
        for line in (('allE',tag,G.one),('bool',q,())):
            bad=swap(proof,3,((tag,q,(line,)),))
            reject('kernel',lambda:K.replay(bad),K.Invalid)
            reject('cells',lambda:G.logic.Verifier(G.logic.Oracle(),strict=False).verify(bad),
                      G.logic.Rejected)
    _,_,dag,roots,tiles,ends,only,equals,post=syntax
    def mutate(label,part,seq):
        reject(label,lambda:syntax_check(table,swap(syntax,part,seq),base))
    for part,seq in ((2,dag),(6,only)):
        j=next(i for i,v in enumerate(seq) if v[0]=='W' and len(set(v[1:]))==3)
        mutate('fourth slot',part,swap(seq,j,swap(seq[j],3,3)))
        mutate('alphabet',part,swap(seq,j,('#',0,1)))
        mutate('alphabet',part,swap(seq,j,('=',0,1)))
        mutate('cycle',part,swap(seq,j,('!',j)))
        mutate('wrong W',part,swap(seq,j,('W',1,1,1)))
    for part,seq in ((4,tiles),(7,equals)):
        mutate('missing pair',part,seq[1:])
        mutate('wrong actuals',part,swap(seq,0,swap(seq[0],2,seq[1][2])))
    mutate('syntax root',3,swap(roots,0,swap(roots[0],1,roots[1][1])))
    mutate('endpoint',5,swap(ends,0,swap(ends[0],1,ends[1][1])))
    mutate('substitution',8,swap(post,0,post[1]))
    # Freshness test distinct from a forbidden slot. Rebind a slot whose
    # original value is still used by the scope.
    for part,seq in ((2,dag),(6,only)):
        j=next(i for i,v in enumerate(seq) if v[0]=='A')
        mutate('capture',part,swap(seq,j,swap(seq[j],1,(seq[j][1]+1)%3)))
    print('Rejected mutations',sum(tally.values()),dict(sorted(tally.items())))

def main(base):
    proof=G.read(base/'ir_proof.json')
    syntax=G.read(base/'ir_formulas.json')
    old=G.read(base/'formulas.json')
    graph=G.read(base/'graph.json')
    print('Checking graph and 415 source declarations')
    G.replay(graph,old)
    table=link(graph,proof,syntax)
    print('source SHA-256',pin)
    print('Matched five premises, W, auxiliary definitions, six structural',
          'roots, ir_final and ir_equal')
    print_metrics(syntax_check(table,syntax,old),syntax)
    replay(proof)
    faults(graph,proof,syntax,table,old)
    print('PASS under the five algebraic assumptions. No arithmetic realization',
          'or optimality claim was checked.')

if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('Usage: algebra_triples.py certificates')
    main(Path(sys.argv[1]))
