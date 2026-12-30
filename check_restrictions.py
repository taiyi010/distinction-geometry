"""Checks the witness coefficients, not compactness or the infinite limits."""
if not __debug__:
    raise SystemExit("This check requires Python assertions. Run without -O or -OO.")

from fractions import Fraction as F
from itertools import product
def grid(n): return [F(i,n) for i in range(n+1)]
cases = 0
for c,h,r in product(grid(8), repeat=3):
    if h>c: continue
    a=1/(2+c-2*h)
    def loss(t): return max(t*c,1-2*t+2*t*h)
    low=max(c*a,1-2*r+2*r*h)
    assert low==loss(min(a,r))
    for t in [t for t in grid(8) if t<=r]+[min(a,r)]:
        assert loss(t)>=low
        s=min(1,(1-t*h)/(2*t*(1-h))) if t*(1-h) else F(1)
        assert 0<=s<=1
        for w in [h*v for v in grid(4)]:
            A,B=1-t+t*(1-s)*(1-w), t*s*(1-w)
            assert A+B==1-t*w and 1-2*min(A,B)<=loss(t)
            for c2 in grid(4):
                joint=max(loss(t),r*c2)
                M=(1-r*c2)/2
                for v,u in product([(A,B),(B,A),(M,M)],repeat=2):
                    assert sum(min(x,y) for x,y in zip(v,u))>=1-joint
                assert min(1-t*c,1-r*c2)>=1-joint
                cases+=1
print("Triple sequence overlap tests:",cases)
results=[]
for p in grid(80):
    h=1-3*p/4
    c=max((1+p)/2,h)
    results.append((c,max(F(7,20),c/(2+c-2*h),h),max(c/2,h)))
assert [min(q) for q in zip(*results)]==[F(7,10),F(2,5),F(7,16)]
print("Three regions: 7/10, 2/5, 7/16")
tests=0
for d in range(1,9):
    for a in range(1<<d):
        balance=[0]*(1<<d)
        for u in range(1<<d): balance[u&a]+=(-1)**bin(u).count('1')
        assert sum(map(abs,balance))==((1<<d) if a==(1<<d)-1 else 0)
        tests+=1
print("Parity projection masks:",tests)
