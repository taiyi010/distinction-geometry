"""Exact finite-capacity check for C_2 * C_3. Python 3, standard library.
No a priori estimate of the optimum, no restriction to a group ball. Encode
all pairs of nested level sets by their two coloured occupied forests.
"""
if not __debug__:
    raise SystemExit("This check requires Python assertions. Run without -O or -OO.")

from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations_with_replacement, product
import sys

# A vertex is a triangle. A socket has colour 0 (absent), 1 (B only)
# or 2 (both A and B). g joins two sockets in distinct triangles.
# A state holds (size A, g loss A, r loss A, size B, g loss B, r loss B).
empty=(0,)*6
def plus(left,right,inner=0,outer=0):
    a,g,r,b,h,s=left
    c,i,j,d,k,l=right
    return a+c,g+i-2*inner,r+j,b+d,h+k-2*outer,s+l

@lru_cache(None)
def options(colour,points):
    if points==0:
        return {empty}
    if colour==0:
        return set()
    ans=set()
    for back in (1,2):
        for z in tree(back,points):
            # Gluing a matched edge discharges two outer incidences.
            # A green-green edge discharges both inner incidences too.
            ans.add(plus(z,empty,colour==back==2,1))
    return ans

@lru_cache(None)
def attach(colours,points):
    if not colours:
        return {empty} if not points else set()
    ans=set()
    for k in range(points+1):
        for b in options(colours[0],k):
            for c in attach(colours[1:],points-k):
                ans.add(plus(b,c))
    return ans

@lru_cache(None)
def tree(back,points):
    # -1 = root. The other vertices have one occupied parent socket.
    ans=set()
    for cs in combinations_with_replacement((0,1,2),3 if back==-1 else 2):
        sockets=cs if back==-1 else cs+(back,)
        a=sockets.count(2)
        b=3-sockets.count(0)
        if not (0<b<=points):
            continue
        raw=(a,a,int(0<a<3),b,b,int(0<b<3))
        for extra in attach(cs,points-b):
            ans.add(plus(raw,extra))
    return ans

@lru_cache(None)
def forest(n):
    if n==0:return {empty}
    ans=set()
    for k in range(1,n+1):
        for a in tree(-1,k):
            for b in forest(n-k):
                ans.add(plus(a,b))
    return ans

def check(n):
    unif=n
    best=F(1)
    for a,x,y,b,z,w in forest(n):
        assert b==n and a<=b and 0<=x<=a and 0<=z<=b
        unif=min(unif,max(z,w))
        if not a:continue
        best=min(best,F(max(x,y),a),F(max(z,w),b))
        if (x-y)*(z-w)<0:
            best=min(best,F(x*w-y*z,b*(x-y)-a*(z-w)))
    return best,F(unif,n)

def theory(n):
    if n<=2:return F(1)
    if n==3:return F(3,5)
    z,j=divmod(n-1,7)
    top=6*z+(0,0,0,2,3,3,4)[j]
    return F(top+6,7*top+6)
def theory_uniform(n):
    return min(F(max(n-2*i+2,(3*i-n+1)//2),n)
               for i in range((n+2)//3,(n+2)//2+1))

if __name__=='__main__':
    print('N  forest_signatures  arbitrary_weights_up_to_N  uniform_exact_N')
    for n in range(1,1+(int(sys.argv[1]) if len(sys.argv)>1 else 14)):
        a,b=check(n)
        assert a==theory(n) and b==theory_uniform(n),(n,a,b)
        print(n,len(forest(n)),a,b,flush=True)
    print('OK')

