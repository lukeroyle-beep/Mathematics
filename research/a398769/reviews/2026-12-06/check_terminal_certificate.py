#!/usr/bin/env python3
"""Short exponent-lifting certificate and named original-digit controls."""
import json
from fractions import Fraction
from math import factorial, prod

def require(ok):
    if not ok:
        raise ValueError('certificate failed')

def valuation(n):
    require(n>0)
    v=0
    while n%3==0:
        n//=3
        v+=1
    return v

root=0
rows=[]
for t in range(1,15):
    step=3**(t-1)
    modulus=3**(t+2)
    candidates=[root+k*step for k in range(3)]
    residues=[(pow(10,c,modulus)+17)%modulus for c in candidates]
    passing=[c for c,r in zip(candidates,residues) if r==0]
    require(len(passing)==1)
    root=passing[0]
    require(0<=root<3**t)
    rows.append({'t':t,'period':3**t,'modulus':modulus,'candidates':candidates,'residues':residues,'root':root})
require(root==2360554 and root>999999 and root-3**14<0)
require(pow(10,root,3**16)==43046704)
require((pow(10,766231,3**15)+17)%3**15==0)
require((pow(10,766231,3**16)+17)%3**16!=0)

controls=[]
for L in (1,7,13,14,295):
    m=(10**L+17)//9
    n=3*m
    digits=[int(c) for c in str(n)]
    require(digits==[3]*(L-1)+[9])
    P=prod(digits);S=sum(digits);w=L+2;v=valuation(w);K=L+1+v;W=w//3**v
    require(P==3**(L+1) and S==3*w)
    require((n%(P*S)==0)==(m%(3**K*W)==0))
    require(valuation(m)<K)
    controls.append({'L':L,'v3_m':valuation(m),'K':K,'W':W,'full_divisor_pass':n%(P*S)==0})
require((10**7+17)//9==1111113 and 1111113//9==123457 and 123457%3==1)
require(sum(Fraction(3)**k/factorial(k) for k in range(7))==Fraction(1553,80))
require(Fraction(1553,80)>18)
require(972*16**2==248832<1000000 and 972*12**2==139968<1000000)

positive=135;ds=[int(c) for c in str(positive)]
require(positive%(prod(ds)*sum(ds))==0)
negative=357937935933375;ds=[int(c) for c in str(negative)]
require(negative%prod(ds)==0 and negative%sum(ds)==0 and negative%(prod(ds)*sum(ds))!=0)
print(json.dumps({'passed':True,'scope':'Fourteen exponent lifts and named controls; no length enumeration or worker job.','root_certificate':rows,'final_congruence':{'exponent':root,'modulus':3**16,'residue':43046704,'period':3**14},'covered_by_congruence':[14,999999],'analytic_tail_starts_inclusive':1000000,'only_low_candidate':7,'low_candidate_v3':2,'low_candidate_K':10,'original_digit_controls':controls,'positive_arithmetic_control':positive,'positive_control_limit':'Contains digit1; not an A398769 witness.','separate_divisibility_negative_control':negative,'exp3_rational_lower':'1553/80','milestone_percent':20},indent=2,sort_keys=True))
