"""Rational-arithmetic tests of explicit cases in Theorems 1 and 2.
No use of these finite tests as proofs of either theorem.
"""
if not __debug__:
    raise SystemExit("This check requires Python assertions. Run without -O or -OO.")

from fractions import Fraction as F
from math import ceil, floor
from itertools import product
cases=0
for k in range(2,26):
  for t in range(1,49):
    n,j=divmod(t,4)
    p=[F(1,k+1),F(k+1,3*k+1),F(1,2),F(2,k+3)][j]
    q=(1-p)/k
    target=F(1,k**n)*[1,F(2*(k+1),3*k+1),F(k+1,2*k),F(2*(k+1),k*(k+3))][j]
    best=(k+1)*q
    for ell in range(1,(t+1)//2+1):
      for a,b in product(range(2),repeat=2):
        if 2*ell-1+a+b>t: continue
        alpha,beta=(p,q)[a],(p,q)[b]
        overlap=(alpha+beta)/k**(ell-1)
        overlap+=sum((k-1)*min(alpha/k**i,beta/k**(ell-i)) for i in range(1,ell))
        best=min(best,overlap)
        cases+=1
    assert best==target,(k,t,best,target)
print("word endpoint cases",cases,"OK")
cases=0
for m in range(3,76):
  for N in range((3*m+1)//2,501):
    x=max(min(f,F(2*(N-(m-1)*f)-2,m)) for f in range((N-1)//(m-1)+1))
    h=floor(x)
    a=1+m*x/2
    if x==h:
      u=1+(m-2)*x/2
      assert ceil(u)<=2+(m-2)*x
      used=m*h+ceil(u)
    else:
      assert a.denominator==1 and a-h<=(m-2)*h+2
      used=a+(m-1)*(h+1)
    assert used<=N
    T=a+(m-1)*x
    assert (T-2*a+2)/T==(a-x)/T==((m-2)*x+2)/((3*m-2)*x+2)
    cases+=1
print("support cases",cases,"OK")
