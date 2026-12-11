"""Literal controls and least quotients in the 11 December single-nine review."""
from math import prod
def v(x,p):
    assert x>0
    k=0
    while x%p==0:x//=p;k+=1
    return k
def predicate(digits):
    n=int(digits)
    P=prod(map(int,digits));S=sum(map(int,digits))
    return n,P,S,n%(P*S)==0
assert predicate('135')[-1]
n,P,S,ok=predicate('357937935933375')
assert not ok and not n%P and not n%S and (n//P)%S==76
for L,s,D,pair in [(79,66,5**64,(0,65)),(727,516,10**386,(387,386))]:
    n,P,S,ok=predicate('3'*(L-s-1)+'9'+'3'*s)
    F=3*n;M=3*P*S
    assert M==3**(L+3)*(L+2) and F==10**L+18*10**s-1
    assert F%D==D-1 and F<M*D and not ok and n%S==0
    q=(-pow(M,-1,D))%D
    assert (v(M*q+1,2),v(M*q+1,5))==pair
    assert (v(F+1,2),v(F+1,5))==(s+1,s) and M*q!=F
    print('Selected',L,s,'orders',pair,'needed',s+1,s,'v3(n/3)',v(n//3,3),'needed',v(P*S//3,3))
for N,pair in [(9,(2,189)),(27,(0,567))]:
    L=27*N-2;M=3**(L+3)*(L+2);D=5**(21*N)
    q=(-pow(M,-1,D))%D
    assert (v(M*q+1,2),v(M*q+1,5))==pair
    for d in range(3,N-5):
        s=26*N+d
        n,P,S,ok=predicate('3'*(L-s-1)+'9'+'3'*s)
        F=3*n
        assert F%D==D-1 and F<M*D and M==3*P*S and not ok
        assert (v(F+1,2),v(F+1,5))==(s+1,s)
        assert M*q!=F
    print('Upper move',L,'orders',pair,'minimum needed',26*N+4,26*N+3)
