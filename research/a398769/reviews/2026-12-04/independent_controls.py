"""Independent arithmetic controls for two ordinary algebra reviews; no coverage extension."""
import hashlib, json, math
from pathlib import Path

def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def fmod(L,s,m): return (7*pow(10,L,m)-18*pow(10,s,m)-25)%m
def nmod(L,s,m):
    z=pow(10,L,9*m)
    assert z%9==1
    return (7*((z-1)//9)-2-2*pow(10,s,m))%m
def reconstruct(a):
    # Independent base-three digit lifting of the original F polynomial.
    L=(3**a+4)//7
    root=0
    for precision in range(1,a-1):
        step=3**(precision-1)
        roots=[root+d*step for d in range(3) if fmod(L,root+d*step,3**(precision+4))==0]
        assert len(roots)==1
        root=roots[0]
    modulus=3**(a-2)
    return root if root%2 else root+modulus

missing=[]
count_controls=[]
for H0 in [3074764,3074765]:
    for q0 in [0,H0%2401,H0%2401+1,2400]:
        count=len(range(q0,H0+1,2401))
        assert count==(1281 if q0<=H0%2401 else 1280)
        count_controls.append(dict(H=H0,q=q0,count=count))
for a in [37,43,49]:
    L=(3**a+4)//7; p=a-16; P0=3**p
    sa=reconstruct(a); r=sa%(2*P0); Ua=(sa-r)//(2*P0)
    H=(L-1-r)//(2*P0)
    target=(7*pow(10,L,7**5)-25)*pow(18000,-1,7**5)%(7**5)
    es=[e for e in range(2401) if pow(10,6*e,7**5)==target]
    assert len(es)==1
    q=(es[0]-(r-3)//6)*pow(3**(p-1),-1,2401)%2401
    assert 0<=Ua<3**14 and r%18==15
    assert H in [3074764,3074765]
    assert H//2401==1280 and H%2401 in [1484,1485]
    assert H//6561==468 and H%6561 in [4216,4217]
    assert r+2*P0*H<L<=r+2*P0*(H+1)
    assert (sa<L)==(Ua<=H)
    assert (fmod(L,sa,7**5)==0)==(Ua%2401==q)
    assert fmod(L,sa,9*3**a)==0
    Q=25*3**(p+2)*7**5
    accepted=range(q,H+1,2401)
    for U in accepted:
        s=r+2*P0*U
        assert 3<=s<L and nmod(L,s,Q)==0
    assert len(accepted)==1281 if q<=H%2401 else len(accepted)==1280
    missing.append(dict(a=a,s_a=sa,r=r,U_a=Ua,H=H,q=q,count=len(accepted),inside=sa<L,boundary_u=H%6561))

# Composition-only length63 control, not a word/survivor or search claim.
L=63; S=59*3+3*7+9; P=3**59*7**3*9; Q=10**L-1; D=P*S
M=D//math.gcd(D,Q); Mf=9*P//math.gcd(9*P,Q)
assert S==207 and P==3**61*7**3
assert math.gcd(D,Q)==math.gcd(9*P,Q)==81
assert M==111474615877726876508089594507563
assert Mf==4846722429466385935134330195981 and M==23*Mf
assert len(str(M))==33 and len(str(Mf))==31
assert P*P<L*L*10**L and L//len(str(M))==1 and L//len(str(Mf))==2
length63=dict(L=L,S=S,P=P,D=D,h=math.gcd(D,Q),M=M,M9=Mf,full_digits=len(str(M)),filter_digits=len(str(Mf)),full_bound=1,filter_bound=2,high_product_criterion=False)

# Exact identity and equivalence, including noncoprime-to-ten D and wrap/singleton.
rotations=[]
for word,D in [('135',135),('111',3),('142857',37),('12345',15),('125125',125)]:
    N=int(word);L=len(word);Q=10**L-1;h=math.gcd(D,Q);M=D//h
    assert N%D==0
    for g in range(1,L+1):
        B=int(word[:g]);Np=int(word[g:]+word[:g])
        assert 10**g*N-Np==B*Q
        assert (Np%D==0)==(B%M==0)
        if Np%D==0: assert len(str(M))<=g
    hits=[i for i in range(L) if int(word[i:]+word[:i])%D==0]
    gaps=[(hits[(j+1)%len(hits)]-hits[j])%L or L for j in range(len(hits))]
    assert sum(gaps)==L and min(gaps)>=len(str(M))
    assert len(hits)<=L//len(str(M))
    rotations.append(dict(word=word,D=D,gcd_D_10=math.gcd(D,10),M=M,hits=hits,gaps=gaps))

print(json.dumps(dict(independent=True,scope='Ordinary algebra controls only; no search extension, witness, Lean build, or universal exclusion.',missing_digits=missing,count_controls=count_controls,length63=length63,rotation_controls=rotations,script_sha256=digest(__file__)),indent=2))
