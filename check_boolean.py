"""Finite identities only. Finite algebras do not test atomlessness."""
if not __debug__:
    raise SystemExit("This check requires Python assertions. Run without -O or -OO.")

from fractions import Fraction as F
from itertools import product,combinations
def holds(a,x): return (a&x) in (0,a)
def bits(a): return bin(a).count('1')
checks=0
for d in range(2,6):
    u=2**d-1
    for w in (list(range(1,u+2)),[1]*(u+1),[1+i%3 for i in range(u+1)]):
        X=range(u+1)
        r=[sum(w[x] for x in X if holds(a,x)) for a in X]
        D=[[sum(w[x] for x in X if holds(a,x)!=holds(b,x)) for b in X] for a in X]
        for a,b in product(X,repeat=2):
            assert abs(r[a]-r[b])<=D[a][b]
            if a&b==a: assert r[a]-r[b]==D[a][b]
            checks+=1
        for a in range(1,u):
            assert D[a][u]+D[a^u][u]-D[a][a^u]==2*(w[a]+w[a^u])
        U={a:F(sum(w[x] for x in X if x&a==a),w[u]) for a in X if a}
        z={a:sum((-1)**bits(a^b)*U[b] for b in U if a&b==a) for a in U}
        top=F(sum(w)-r[u],1)/(sum(z.values())-1)
        assert [top*z[a] for a in z]==w[1:]
print("Row differences, polarization and inversion:",checks,"row pairs")
k=0
def lift(x): return sum(3<<(2*j) for j in range(3) if x>>j&1)
for count in range(1,8):
    for candidates in combinations(range(1,8),count):
        y=21
        P=list(map(lift,candidates))
        assert all(not holds(p,y) for p in P)
        for i,j in product(range(count),repeat=2):
            assert holds(P[j],y&~P[i])==(P[i]&P[j]==P[j])
            if j>=i: assert holds(P[j],y&~P[i])==(i==j)
        k+=1
print("Triangular questionnaires:",k)
