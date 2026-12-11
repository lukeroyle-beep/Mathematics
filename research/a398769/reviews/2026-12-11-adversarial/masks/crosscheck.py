"""Independently test distances and verify the low band with a literal decimal prefix."""
from itertools import combinations, product
import json, csv
from pathlib import Path
from math import comb, prod
root=Path(__file__).resolve().parent
if not __debug__:raise ValueError('Use ordinary Python')
def direct():
  for row in csv.DictReader((root/'low.csv').open()):
    L,b,d,t,masks,words,zero=map(int,row.values())
    digits='9'*(b-1)+'3'*(L-b-3)+'9375'
    assert len(digits)==L and sum(map(int,digits))==1125
    J=prod(map(int,digits))*1125//625
    lo=int('3'*d);hi=int('9'*d)
    # Work from literal digits 3/9. Jump through low strings by Gray code.
    inv=pow(10**(L-d)//625,-1,J)
    fixed=int('3'*t+'9375')
    y=(-fixed//625*inv)%J
    steps=[(-6*10**(4+j)//625*inv)%J for j in range(t)]
    assert masks==1<<t and words==comb(L-4,b-1) and zero==0
    assert lo<J and hi-lo<2*J
    nine=0
    for i in range(masks):
        if i:
            j=(i&-i).bit_length()-1
            if i>>(j+1)&1: y-=steps[j];nine-=1
            else: y+=steps[j];nine+=1
            if y<0:y+=J
            if y>=J:y-=J
        if y<lo: z=y+J
        else:z=y
        while z<=hi:
            a=str(z)
            assert not(len(a)==d and set(a)<={'3','9'} and a.count('9')+nine==b-1)
            z+=J
    print('Checked literal prefixes',L,masks,flush=True)
def dist():
  # Compute LOW decimal digits of any permitted high difference using
  # congruences modulo 1000000 as a quick necessary filter. Test every
  # sign vector up to global negation, with largest coefficient positive.
  valid={sum(10**j*w for j,w in enumerate(v))%1000000 for v in product((-1,0,1),repeat=6)}
  def test(x,d):
    if x%1000000 not in valid:return False
    for _ in range(d):
        x,r=divmod(x+1,10)
        if r>2:return False
    return x==0
  for L,d in [(245,148),(247,149)]:
    b=(373-L)//2; t=L-d-4
    D=35*(3**(L-2+b))*1125
    M=D//1875
    # Iterate powers backwards from the top variable low digit.
    vals=[pow(10,-j,M) for j in range(1,t+1)]
    R=int('1'*d)
    assert R<M
    for h in range(1,5):
        total=0
        for signs in product((1,-1),repeat=h-1):
            for tup in combinations(vals,h):
                x=tup[0]
                for j,sign in enumerate(signs):x+=sign*tup[j+1]
                x%=M
                if x<=R:assert not test(x,d)
                if M-x<=R:assert not test(x-M,d)
                total+=1
        assert total==comb(t,h)*2**(h-1)
        print('Checked signed patterns',L,h,total,flush=True)
if __name__=='__main__':direct();dist()
