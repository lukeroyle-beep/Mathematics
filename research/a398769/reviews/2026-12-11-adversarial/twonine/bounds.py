"""Explicit integer thresholds from the Wronskian estimate.
X is the coordinate bound, p is either 3 or 7. No actual search is run.
"""
from math import factorial,comb
def val(a,p):
    assert a
    k=0
    while a%p==0:
        a//=p
        k+=1
    return k
def vfact(a,p):
    total=0
    while a:
        a//=p
        total+=a
    return total
def bound(X,p,m):
    H=0
    while p**(H+1)<=X:H+=1
    beta,e=(2,0) if p==3 else (1,1)
    N=comb(m+2,2); E=comb(N,2); A=m*(m+1)*(m+2)//3
    mult=[m-b+1 for b in range(m+1)]
    J=A//2
    V=e*J+sum(vfact(a,p) for n in mult for a in range(n))
    V+=sum(mult[b]*mult[c]*val(c-b,p) for b in range(m+1) for c in range(b+1,m+1))
    C=V+vfact(E,p)+2*beta*E
    M=max(2,N+E,2*(C+beta*m+1))
    D=0
    limit=factorial(N)*X**A
    while p**(D*E)<=limit:D+=1
    K=beta+max(D*E,C+1+(M-1)*H)
    return dict(H=H,m=m,N=N,E=E,D=D,V=V,C=C,M=M,K=K,per_group=(M-1)*p**D)
def total(X,p,m):
    r=bound(X,p,m)
    if p==7:
        # Split L mod6 into 3 odd classes and include L < K+2,
        # using at most one position per L from the lifting formula.
        short=sum(1 for L in range(5,min(r['K']+2,X+1),2))
        return 3*r['per_group']+short,r
    return r['per_group']//2,r
if __name__=='__main__':
    for X in [10**12,1_000_002_000_000,10**20]:
        for p in [3,7]:
            print(X,p,min((total(X,p,m) for m in range(1,21)),key=lambda a:a[0]))
