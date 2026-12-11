"""Direct precision doubling. Each exponent is reconstructed independently."""
from math import gcd
import json

def root(a):
    S=3**a
    L=(S+4)//7
    assert 7*L-4==S and L%2
    target=((7*pow(10,L,9*S)-25)%(9*S))
    assert target%9==0
    y=(target//9)*pow(2,-1,S)%S
    p=2
    s=0
    assert y%9==1
    while p<a:
        k=min(a,2*p)
        M=3**k
        B=3**p
        w=pow(10,B//9,M)-1
        residual=y*pow(10,-s,M)%M-1
        assert w%B==residual%B==0
        increment=(residual//B)*pow(w//B,-1,M//B)%(M//B)
        s+=increment*(B//9)
        p=k
    m=S//9
    if s%2==0:s+=m
    assert 0<=s<2*m and s%6==3 and s>=L
    assert (7*pow(10,L,9*S)-18*pow(10,s,9*S)-25)%(9*S)==0
    return {'a':a,'L':str(L),'least_odd_s':str(s),'period':str(2*m),'ratio_6dp':round(s/L,6),'position_in_range':s<L}
if __name__=='__main__':
    if not __debug__:raise ValueError('Use ordinary Python')
    print(json.dumps([root(a) for a in [1687,1693,1699]],indent=2))
