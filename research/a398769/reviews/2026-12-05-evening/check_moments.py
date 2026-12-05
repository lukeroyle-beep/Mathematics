#!/usr/bin/env python3
"""Named algebra controls, not a numerical coverage search."""
from fractions import Fraction
from math import comb, factorial, gcd, prod
import json

def require(ok):
    if not ok:
        raise ValueError('control failed')

def val(n, p=3):
    require(n != 0)
    n = abs(n)
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v

def moments(ds, r):
    return [sum(d*comb(i,j) for i,d in enumerate(ds) if i>=j) for j in range(r+1)]

def original(ds):
    m=sum(d*10**i for i,d in enumerate(ds))
    n=3*m
    digits=[int(c) for c in str(n)]
    L=len(ds); b=ds.count(3); w=L+2*b; v=val(w); K=L+b+v; W=w//3**v
    require(set(digits)<= {3,9})
    require(prod(digits)*sum(digits)==3**(L+b+1)*w)
    require((n%(prod(digits)*sum(digits))==0)==(m%(3**K*W)==0))
    return {'L':L,'b':b,'w':w,'K':K,'valuation':val(m),'full_divisor_pass':n%(prod(digits)*sum(digits))==0}

pairs=[]
for r in (0,1,2,3,4,7):
    D=2**(r+1)
    signs=[(-1)**(r+1-i.bit_count()) for i in range(D)]
    ds=[[3 if c==sign else 1 for c in signs]+[1] for sign in (1,-1)]
    bs=[moments(d,r+1) for d in ds]
    require(bs[0][:-1]==bs[1][:-1])
    require(bs[0][-1]-bs[1][-1]==2**(1+r*(r+1)//2))
    ms=[sum(d*10**i for i,d in enumerate(word)) for word in ds]
    require(val(ms[0]-ms[1])==2*(r+1))
    require(gcd(D+1,2**r)==1)
    for word in ds:
        before=moments(word,r+1)
        for d in (1,3):
            after=moments([d]+word,r+1)
            require(after==[before[0]+d]+[before[j]+before[j-1] for j in range(1,r+2)])
            recovered=[after[0]-d]
            for j in range(1,r+2):
                recovered.append(after[j]-recovered[j-1])
            require(recovered==before)
    if r%6==1:
        require((D+1+2**(r+1))%9==0 and (D+1+2**(r+1))%5!=0)
    pairs.append({'r':r,'moment_gap':bs[0][-1]-bs[1][-1], 'difference_valuation':val(ms[0]-ms[1]),'words':[original(d) for d in ds]})

cert=[]
for x,bound in [(Fraction(6,5),3),(Fraction(3),17),(Fraction(5,2),10)]:
    partial=sum(x**k/Fraction(factorial(k)) for k in range(12))
    require(partial>bound)
    cert.append({'x':str(x),'partial_sum':str(partial),'strict_lower':bound})
require(972*16**2<10**6 and 972*12**2<10**6)
require(Fraction(24*3*3*3,3-1)==324)

digits=[int(c) for c in '135']
require(135%(prod(digits)*sum(digits))==0)
negative=357937935933375
digits=[int(c) for c in str(negative)]
require(negative%prod(digits)==0 and negative%sum(digits)==0 and negative%(prod(digits)*sum(digits))!=0)
result={'passed':True,'scope':'Named algebra and original-divisor controls; no length coverage extension.', 'pairs':pairs,'rational_exponential_certificates':cert,'terminal_cutoff':1000000,'endpoint_upper':248832,'constant_upper':139968,'exact_source_coefficient_numerator':324,'positive_arithmetic_control':135,'positive_control_limit':'135 contains digit1 and is not an A398769 witness','separate_divisibility_negative_control':negative,'milestone_percent':20}
print(json.dumps(result,indent=2,sort_keys=True))
