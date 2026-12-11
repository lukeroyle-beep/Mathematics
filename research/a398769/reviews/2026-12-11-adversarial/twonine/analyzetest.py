"""Exact controls for the analytic determinant. Uses only the standard library."""
from math import comb, factorial

def det(A):
    # Fraction-free Gaussian elimination with row pivoting
    A=[list(r) for r in A]
    sign=last=1
    for col in range(len(A)-1):
        if not A[col][col]:
            i=next((r for r in range(col+1,len(A)) if A[r][col]), None)
            if i is None:
                return 0
            A[col],A[i]=A[i],A[col]
            sign=-sign
        pivot=A[col][col]
        for i in range(col+1,len(A)):
            for j in range(col+1,len(A)):
                x=A[i][j]*pivot-A[i][col]*A[col][j]
                assert x%last==0
                A[i][j]=x//last
        last=pivot
    return sign*A[-1][-1]

def wronskian(m,n,u):
    # Coefficient vectors store derivatives at zero.
    # g'(1+u-u exp(z)) = -u exp(z), where g(0)=0.
    g=[0]
    for r in range(n-1):
        g.append(-u+u*sum(comb(r,t)*g[t+1] for t in range(r)))
    cols=[]
    power=[1]+[0]*(n-1)
    for b in range(m+1):
        for a in range(m-b+1):
            cols.append([comb(r,a)*factorial(a)*power[r-a] if r>=a else 0 for r in range(n)])
        power=[sum(comb(r,t)*g[r-t]*power[t] for t in range(r+1)) for r in range(n)]
    return det(list(zip(*cols)))

def check(m):
    N=(m+1)*(m+2)//2
    E=N*(N-1)//2
    B=m*(m+1)*(m+2)//6
    # Ascending b, then ascending a. The predicted leading term in u is
    # (-u)^B times the confluent Vandermonde determinant at b=0,...,m.
    leading=(-1)**B
    for b in range(m+1):
        for a in range(m-b+1):
            leading*=factorial(a)
        for c in range(b+1,m+1):
            leading*=(c-b)**((m+1-b)*(m+1-c))
    # W is an integer polynomial of degree at most E by differentiation.
    # Check W(u)/u^B has degree at most E-B, and evaluate at zero by
    # polynomial interpolation on the E positive integer sample points.
    assert wronskian(m,N,0)==0
    values=[]
    for u in range(1,E+1):
        w=wronskian(m,N,u)
        assert w%u**B==0
        values.append(w//u**B)
    constant=0
    for r in range(E):
        constant+=(-1)**r*values[0]
        if r>E-B: assert values[0]==0
        values=[b-a for a,b in zip(values,values[1:])]
    assert constant==leading
    print(m,N,E,B,'verified')

if __name__=='__main__':
    if not __debug__: raise SystemExit('Assertions are required')
    for m in range(1,6):
        check(m)
