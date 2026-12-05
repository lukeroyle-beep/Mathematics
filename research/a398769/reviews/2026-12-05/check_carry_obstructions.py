"""Named original-digit controls for symbolic carry obstructions, not a search."""
import hashlib, json, math
from pathlib import Path

def require(value, message):
    if not value:
        raise ValueError(message)

def v3(n):
    require(n > 0, 'valuation requires a positive integer')
    count=0
    while n%3 == 0:
        count+=1
        n//=3
    return count

def positions_with_sum(L,b,T):
    offset=T-b*(b-1)//2
    require(0<b<L and 0<=offset<=b*(L-b),'invalid constructive target')
    q,r=divmod(offset,b)
    result=[i+q+(i>=b-r) for i in range(b)]
    require(len(set(result))==b and min(result)>=0 and max(result)<L and sum(result)==T,'subset construction failed')
    return result

def original(L,A):
    m=int(''.join('3' if i in A else '1' for i in reversed(range(L))))
    n=int(''.join('9' if i in A else '3' for i in reversed(range(L))))
    ds=list(map(int,str(n)));P=math.prod(ds);S=sum(ds)
    b=len(A);w=L+2*b;K=L+b+v3(w)
    require(n==3*m and P==3**(L+b) and S==3*w,'original digit identities failed')
    require((n%(P*S)==0)==(m%(3**(L+b)*w)==0),'full divisor reduction failed')
    return m,n,P,S,w,K

constructive=[]
for L,b in ((11,8),(13,7),(25,1)):
    w=L+2*b;require(w%9==0 and b*(L-b)>=8,'control domain')
    base=b*(b-1)//2
    residue=(-w//9-math.comb(L,2))*pow(2,-1,9)%9
    T=base+(residue-base)%9
    A=positions_with_sum(L,b,T)
    m,n,P,S,w,K=original(L,A)
    require(m%81==0 and n%(P*S)!=0,'partial positive or full negative failed')
    constructive.append(dict(L=L,b=b,T=T,positions=A,m=m,v3_m=v3(m),K=K))

twins=[]
for missing,want_m,want_v in (((2,9,10),11333333133,5),((4,7,10),13313313333,4),((4,8,9),31133313333,6)):
    A=[i for i in range(11) if i not in missing]
    m,n,P,S,w,K=original(11,A)
    B=[math.comb(11,j+1)+2*sum(math.comb(i,j) for i in A if i>=j) for j in range(11)]
    require(sum(9**j*c for j,c in enumerate(B))==m,'binomial identity failed')
    C0=B[0];require(C0%9==0,'first carry failed');C1=C0//9+B[1]
    require(C1%9==0,'second carry failed');C2=C1//9+B[2]
    require((m,v3(m),sum(A),C0,C1,K)==(want_m,want_v,34,27,126,22),'moment twin differs')
    require(n%(P*S)!=0,'twin unexpectedly passes full divisor')
    twins.append(dict(missing=list(missing),m=m,n=n,b=8,w=w,K=K,first_moment=sum(A),C0=C0,C1=C1,C2=C2,v3_m=v3(m)))

# Only the five fixed ternary lifts needed for the named analytic control.
root=0;lifts=[]
for t in range(1,6):
    step=3**(t-1)
    children=[root+d*step for d in range(3)]
    accepted=[x for x in children if (pow(10,x,3**(t+2))+17)%3**(t+2)==0]
    require(len(accepted)==1,'unique exponent lift failed')
    root=accepted[0];lifts.append(dict(t=t,root=root,modulus=3**t))
require(pow(10,52,729)==712 and root==52,'fixed exponent identity differs')
L=root if root%2 else root+3**5
m,n,P,S,w,K=original(L,[0])
require((L,w,v3(w),v3(m),K,m%11)==(295,297,3,5,299,3),'terminal-three control differs')
require(v3(m)>v3(w)+1 and n%(P*S)!=0,'counterexample/control scope failure')
terminal=dict(L=L,b=1,word_recipe='m has294 ones and a terminal3; n has294 threes and a terminal9',w=w,v3_w=v3(w),v3_m=v3(m),K=K,m_mod_11=m%11,m_mod_729=m%729,full_divisor_pass=False,word_sha256=hashlib.sha256(str(n).encode()).hexdigest())

# Nonzero original full-divisor positive, and separate-divisor overlap negative.
predicate=[]
for n,want in ((135,True),(357937935933375,False)):
    ds=list(map(int,str(n)));P=math.prod(ds);S=sum(ds)
    require((n%(P*S)==0)==want and n%P==0 and n%S==0,'predicate control failed')
    predicate.append(dict(n=n,P=P,S=S,full_divisor_pass=want,contains_one=1 in ds))

print(json.dumps(dict(scope='Fixed constructive and named original-digit controls, not range enumeration or new coverage.',script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),constructive=constructive,moment_twins=twins,exponent_lifts=lifts,terminal_three=terminal,predicate_controls=predicate),indent=2))
