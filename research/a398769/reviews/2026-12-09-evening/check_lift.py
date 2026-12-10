"""Exact controls for signed lifts and the whole-word quotient intervals."""
from fractions import Fraction
from math import gcd, prod
import json


def require(test, reason):
    if not test:
        raise ValueError(reason)


def order(n):
    if n==0:
        raise ValueError("zero")
    if isinstance(n,Fraction):
        return order(n.numerator)-order(n.denominator)
    result=0
    while n%3==0:
        n//=3
        result+=1
    return result


def word(a, s):
    A=3**a
    length=A-2
    digits="3"*(length-1-s)+"9"+"3"*s
    number=int(digits)
    divisor=prod(map(int,digits))*sum(map(int,digits))
    m=number//3
    require(len(digits)==length and divisor==3**(length+2+a),"literal divisor")
    require((200*pow(10,s,9*A)-11+A)%(9*A)==0,"canonical")
    R=900*m
    require(R%(81*A)==0,"integer normalized state")
    return R//(81*A),order(m)


def branch_terms(a,j):
    A=3**a
    Y=Fraction(10**(A//9))
    scale=Y**j
    G=Y**27+(100-Y**9)*scale-100
    return scale,G/(81*A)


def choose(a,s,u):
    return {0:17,2:8,1:-1 if s>=3**(a-2) else 26}[u%3]


def band(length,lo,hi):
    D=3**(length+3)*(length+2)
    T=10**lo
    require(gcd(D,10)==1,"decimal unit")
    residue=(-pow(D,-1,T))%T if T>1 else 0
    low=10**length-1+18*T
    multiplier=-((-(low-D*residue))//(D*T))
    candidate=residue+T*multiplier
    gap,rem=divmod(D*candidate-low,T)
    limit=18*(10**(hi-lo)-1)
    require(rem==0 and 0<=gap<D and limit<D,"exact interval")
    return {"lo":lo,"hi":hi,"quotient_in_interval":gap<=limit,
            "gap":str(gap),"largest_allowed_gap":str(limit)}


def high(n):
    M=81*n*3**(27*n)
    return M,pow(10**(26*n),-1,M)


def main():
    named=[(4,66,-1,57),(5,57,17,516)]
    rows=[]
    for a,s,j,sp in named:
        u,parent_order=word(a,s)
        up,child_order=word(a+1,sp)
        scale,g=branch_terms(a,j)
        require(choose(a,s,u)==j and s+j*3**(a-2)==sp,"physical selector")
        require(scale*u+g==3*up,"exact recurrence")
        rows.append(dict(a=a,s=s,j=j,child=sp,parent_order=parent_order,child_order=child_order))
    # Hold both branches and literal positions fixed. Only the initial normalized
    # residual is varied. Multiplying its increment by 100 preserves integral m.
    u4,_=word(4,66)
    u6,_=word(6,516)
    v=734-6-2
    scale,g4=branch_terms(4,-1)
    scale5,g5=branch_terms(5,17)
    unit=int(scale*scale5)
    prefix=100*10**16
    formal=[]
    for exponent in (v-1,v,v+1):
        modulus=3**(exponent+1)
        t=((3**exponent-u6)*pow(prefix*unit,-1,modulus))%modulus
        changed=u4+9*prefix*t
        middle=(scale*changed+g4)/3
        tip=(scale5*middle+g5)/3
        require(choose(4,66,changed)==-1 and middle.denominator%3!=0 and order(middle)>0,"same two branch selectors")
        require(order(middle)>0 and order(tip)==exponent,"formal terminal valuation")
        u5,_=word(5,57)
        for b0,new,old in [(4,changed,u4),(5,middle,u5),(6,tip,u6)]:
            delta=Fraction(9*3**b0,100)*(new-old)
            require(delta.denominator==1 and delta.numerator%10**7==0,"integral suffix-preserving change")
        formal.append(8+order(tip))
    require(formal==[733,734,735],"inclusive boundary")
    require(324*144<50000 and 432*169<100000,"uniform position-band constants")
    b=[]
    # The three bands are a single named length certificate, without iterating positions.
    L=727
    block=(L+2)//3
    for lo in range(0,L,block):
        b.append(band(L,lo,min(L-1,lo+block-1)))
    require(all(not i['quotient_in_interval'] for i in b),"all named band intervals empty")
    n=9
    M,I=high(n)
    M3,I3=high(3*n)
    z=10**(26*n)*I-1
    require(z%M==0 and M**3%M3==0 and I**3*(1-3*z+6*z*z)%M3==I3,"inverse lift")
    inverses=[]
    for n0,mod,inv in ((n,M,I),(3*n,M3,I3)):
        upper=10**(n0-2)+18*10**(n0-3)
        require(upper<inv<mod,"named high branch escapes")
        inverses.append(dict(n=n0,inverse_digits=len(str(inv)),upper_digits=len(str(upper))))
    require(135%(prod((1,3,5))*sum((1,3,5)))==0,"positive original arithmetic")
    print(json.dumps(dict(literal_transitions=rows,formal_terminal_orders=formal,
                          actual_727_required=734,all_position_bands=b,high_branch=inverses,
                          arithmetic_positive=135),indent=2,sort_keys=True))


if __name__=="__main__":
    main()
