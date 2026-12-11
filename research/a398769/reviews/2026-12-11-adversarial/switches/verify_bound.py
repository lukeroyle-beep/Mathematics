"""Exact inequalities for the 354,295 digit Fourier example and direct short controls."""
from math import gcd, factorial
from fractions import Fraction
from itertools import product
assert __debug__
a=12
A=3**(a-1);L=2*A+1
H=800;Q=7*3**(H-3);k=382;r=224
assert 10**(k-1)<Q<10**k and gcd(Q,10)==1
# exp(r/25) > 20k, verified by a partial Taylor sum.
assert sum(Fraction(r,25)**j/factorial(j) for j in range(41))>20*k
# 2 - exp(1/2) > 1/3 via exp(1)<25/9.
assert sum(Fraction(1,factorial(j)) for j in range(8))+Fraction(9,8*factorial(8))<Fraction(25,9)
assert Fraction(314,100)**2*25>242
for mixed in [True,False]:
    b=(A-1-2*int(mixed))//2
    B=b-2
    d=(A+3)//2
    assert H< L-2*int(mixed)+b+a+1
    assert 3*L+6*b+6*int(mixed)==3**(a+1)
    assert d>B and 6+B-1+d<L and d%9==6 and d%6==3
    c=(10**d-1)*6
    assert c%81==0 and gcd(c//81,Q)==1
    assert B>=r*(k+1) and 2**B>3*Q*10**26280
    assert B-1>=r*(k+1) and 2**(B-1)>3*Q*10**26280
    print('Mixed',mixed,'L',L,'B',B,'k',k,'r',r,'H',H,'required',L-2*int(mixed)+b+a+1)
# Exact integer version of the centered-residue injection and its norm bound.
for q in [7,21,63,189,567,1701,5103,15309]:
    k=len(str(q))
    seen=set()
    for t in range(q):
        y=[t*pow(10,i,q)%q for i in range(k+1)]
        y=[z-q if 2*z>q else z for z in y]
        w=tuple((10*x-z)//q for x,z in zip(y,y[1:]))
        assert max(map(abs,w))<=5 and w not in seen
        assert q*q*sum(x*x for x in w)<=121*sum(x*x for x in y)
        seen.add(w)
    print('Centered residue test',q,'distinct codes',len(seen))
