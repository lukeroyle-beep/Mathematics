"""Verify exact bounds for the fixed-ending Fourier argument. Run from this folder."""
from fractions import Fraction
from math import gcd, factorial
from pathlib import Path
import json
assert __debug__
h=4
A=125*7**h
U=29
# U <= A/(800 log A) < U+1. Bound exp(x) from below and above.
def bounds(x):
    low=sum(x**i/factorial(i) for i in range(65))
    return low,low+x**65/factorial(65)/(1-x/66)
assert bounds(Fraction(A,800*(U+1)))[1] < A < bounds(Fraction(A,800*U))[0]
t=U
L=2*A+1
b=(A-3)//2-2*t
S=3*L+2+4*(1+3*t)+6*b
H=1060
N=7**(h+1+3*t)*3**(H-3)
k=583
r=240
assert 7**4*3**12<10**10
assert 10**(k-1)<N<10**k and 2**149902>3*N*10**44500
assert r*(k+1)==140160<=149902 and bounds(Fraction(r,25))[0]>20*k
assert S==1125*7**4==2701125 and (S+9)%27==0 and L==600251
assert L-2-3*t+b+2==750167 and 1+3*t==88
d=A+(3-A)%18
assert d%18==3 and A<=d<A+18
c=6*(10**d-1)
assert c%81==0 and gcd(c//81,N)==1
sevens=[i for i in range((7*A+3)//4,2*A) if i%3==0][:3*t]
assert len(sevens)==3*t
short=[(100,101),(102,103)]
for record in json.loads(Path('endings.json').read_text()):
    s=record['suffix']
    assert len(s)<=98 and s.endswith('9375') and set(s[:-4])<={'3','9'}
    w=s.count('9')
    B=b-w-3
    assert B>=149902 and 103+B+d<sevens[0] and B<d
    # Form the entire word first. Re-evaluate directly modulo each small modulus.
    digits=[3]*L
    digits[:len(s)]=map(int,s[::-1])
    digits[-1]=9
    for i in sevens: digits[i]=7
    for i in range(104,104+B):digits[i]=9
    for i,j in short:digits[i]=9
    assert sum(digits)==S and digits.count(9)==b and digits.count(7)==88
    assert digits.count(3)+2*b+2==750167
    def residue(M):
        x=0
        for q in reversed(digits):x=(10*x+q)%M
        return x
    res=residue(81)
    assert res%27==0
    changes=next(a for a in range(3) if (res+54*a)%81==0)
    for i,j in short[:changes]:digits[i],digits[j]=digits[j],digits[i]
    assert residue(81*625)==0
    print('suffix length',len(s),'fixed nines',w,'switches',B,'short swaps',changes)
print('Verified numerical constants. No orientation search.')
