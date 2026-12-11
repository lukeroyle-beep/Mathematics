"""Generate exact high-divisibility false positives, with a second decimal check.
Python 3.10 or later. Run normally with assertions enabled. No external libraries.
The calculation at large scales stores runs and exceptional positions, not the word.
"""
import hashlib
from math import prod
from itertools import product

def val(n,p=3):
    assert n
    e=0
    while n%p==0:e+=1;n//=p
    return e

def rep(n,M):
    return ((pow(10,n,9*M)-1)//9)%M

def make(m,mixed,fill):
    assert m>=3 and fill in (0,1)
    a=4*m; L=2*3**(a-1)+1; H=(m+1)**2
    b=(3**(a-1)-(3 if mixed else 1))//2
    S=3**(a+1); P3=L+b-2*int(mixed)
    factor=35 if mixed else 1
    M=factor*3**(H+1)
    # Each change removes nines on the first set and puts them on the second.
    nine=set()
    def addpair(x,y):
        nine.add(x)
        return ({x},{y})
    start=[addpair(1,2),addpair(4,5)]
    seven=[addpair(6*i,6*i+3) for i in range(1,7)] if mixed else []
    high={}
    cur=64
    for h in range(4,H+1):
        z=(h-1+m+1)//(m+2)
        w=h-1-3*z
        assert 1<=z<=m and 0<=w<=z*(m-1)
        rs=[3+w//z+(i<w%z) for i in range(z)]
        assert sum(rs)==h-1 and max(rs)<=m+2
        steps=[2**j*3**(u-2) for j,u in enumerate(rs,1)]
        high[h]=[]
        for _ in range(2):
            plus=set();minus=set()
            for mask in product((0,1),repeat=z):
                pos=cur+sum(v*d for v,d in zip(mask,steps))
                (plus if (z-sum(mask))%2==0 else minus).add(pos)
            assert len(plus)==len(minus)==2**(z-1) and not plus&minus
            nine.update(minus)
            high[h].append((minus,plus))
            cur+=1+sum(steps)
    assert cur<64+4*m*(m+2)*6**m<b and L>=2*b
    extra=b-len(nine)
    offset=cur if fill==0 else L-extra
    assert cur<=offset and offset+extra<=L
    def residue():
        return (3*rep(L,M)+(4002 if mixed else 0)+
                6*(sum(pow(10,j,M) for j in nine)+pow(10,offset,M)*rep(extra,M)))%M
    n=residue()
    assert n%27==0
    def apply(group,modulus,desired):
        nonlocal n
        original=n
        if n%modulus==desired:return
        for left,right in group:
            assert left<=nine and not right&nine
            nine.difference_update(left);nine.update(right)
            n=(n+6*(sum(pow(10,j,M) for j in right)-sum(pow(10,j,M) for j in left)))%M
            if n%modulus==desired:return
        raise AssertionError((original,modulus,desired))
    apply(start,81,0)
    if mixed: apply(seven,7,0)
    for h in range(4,H+1):
        assert n%3**h==0 and n%factor==0
        apply(high[h],3**(h+1),0 if h<H else 3**h)
    assert n==residue() and n%factor==0 and val(n)==H and H<P3+a+1
    assert len(nine)+extra==b and 0 not in nine and 3 not in nine
    assert S==3*L+6*b+int(mixed)*6 and P3==L-2*int(mixed)+b
    digest='sparse only'
    if m<=4:
        # Direct decimal reconstruction and chunked long reduction.
        digits=bytearray(b'3')*L
        if mixed:digits[0]=53;digits[3]=55
        digits[offset:offset+extra]=b'9'*extra
        for p in nine:digits[p]=57
        digits.reverse()
        assert digits.count(b'9')==b and digits.count(b'5')==digits.count(b'7')==int(mixed)
        assert digits.count(b'3')+2*b==P3
        assert sum(digits)-48*L==S and digits[-1]%2
        chk=0
        for j in range(0,L,400):
            t=digits[j:j+400]
            chk=(chk*10**len(t)+int(t))%M
        assert n==chk
        digest=hashlib.sha256(digits).hexdigest()
    return ['mixed' if mixed else '39',m,fill,L,b,cur,H,a+1,H-a-1,P3+a+1,digest]

if __name__=='__main__':
    if not __debug__:raise ValueError('Use ordinary Python')
    print('family,m,fill,length,nines,reserved,observed_v3,sum_v3,extra_v3,required_v3,decimal_sha256')
    for m in [3,4,5,6,8,10]:
        for mixed in [False,True]:
            for fill in [0,1]:print(*make(m,mixed,fill),sep=',',flush=True)
