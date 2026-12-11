"""Mixed suffix audit. Python 3.10+, no external packages. Run without -O."""
import json, math, itertools, collections, pathlib
from math import comb
assert __debug__
here=pathlib.Path(__file__).resolve().parent
def rep(d): return (10**d-1)//9
def setup(L):
    b=(373-L)//2
    E=L+b
    C=3*rep(L-4)*10000+9375
    D=4375*3**E
    g=math.gcd(D,60000)
    assert g==1875 and C%g==0
    M=D//g
    assert M==7*3**(E-1)
    d=len(str(9*M))-1
    t=L-4-d
    assert rep(d)<M and t>=0
    base=(-C//g * pow(32,-1,M))%M
    inv=pow(10,-t,M)
    return b,E,D,M,d,t,base,inv
def checkprefix(x,d,ones):
    if x<0 or x>rep(d): return False
    digits=str(x)
    return digits.count('1')==ones and digits.count('0')+ones==len(digits)
def small(L):
    b,E,D,M,d,t,base,inv=setup(L)
    shifts=[-(pow(10,j,M)*inv)%M for j in range(t)]
    R=rep(d)
    def walk(j,x,w):
        if j==t:
            if x<=R and checkprefix(x,d,b-1-w): raise ValueError((L,x,w))
            return 1
        z=x+shifts[j]
        return walk(j+1,x,w)+walk(j+1,z-M if z>=M else z,w+1)
    qty=walk(0,base*inv%M,0)
    assert qty==2**t
    return [L,b,d,t,qty,comb(L-4,b-1),0]
def neighbours(c):
    L=c['length']; b,E,D,M,d,t,base,inv=setup(L)
    suffix=c['suffix']
    assert len(suffix)==t+4 and suffix[-4:]=='9375' and set(suffix[:-4])<={'3','9'}
    assert c['free_prefix_length']==d and c['nines']==b
    low=sum(10**j for j,z in enumerate(suffix[-5::-1]) if z=='9')
    mask=list(map(int,str(low).zfill(t)[::-1]))
    assert b-1-sum(mask)==c['free_nines']
    need=c['free_nines']
    assert ((base-low)*inv-need)%9==0
    # Independent high-position congruence, without mask normalisation.
    g=math.gcd(D,10**(t+4))
    assert g==625
    J=D//g
    direct_inv=pow(10**(t+4)//g,-1,J)
    def single(indices):
        u=low; w=need
        for j in indices:
            sign=1-2*mask[j]
            u+=sign*10**j
            w-=sign
        x=(base-u)*inv%M
        ok=checkprefix(x,d,w)
        B=3*rep(t)*10000+9375+60000*u
        y=(-(B//g)*direct_inv)%J
        lo=3*rep(d)+6*rep(w); hi=3*rep(d)+6*rep(w)*10**(d-w)
        y+=(lo-y+J-1)//J*J
        alt=False
        while y<=hi:
            st=str(y)
            if len(st)==d and set(st)<={'3','9'} and st.count('9')==w:
                alt=True
            y+=J
        assert not ok and not alt
        return comb(d,w)
    data=[]
    for r in range(4):
        total=sum(single(index) for index in itertools.combinations(range(t),r))
        count=sum(comb(sum(mask),i)*comb(t-sum(mask),r-i)*comb(d,need+2*i-r) for i in range(r+1))
        assert count==total
        data.append([r,comb(t,r),total])
    return dict(L=L,centre=suffix,by_distance=data)
def main():
    print('length,nines,d,t,low_masks,words,hits',flush=True)
    for L in range(127,156,2):print(*small(L),sep=',',flush=True)
    controls=json.loads((here/'controls.json').read_text())['controls']
    rows=[neighbours(c) for c in controls]
    sep=sum(a!=b for a,b in zip(rows[0]['centre'],rows[1]['centre']))
    assert sep>6
    out=dict(rows=rows,separation=sep,disjoint_suffixes=sum(k[1] for r in rows for k in r['by_distance']),disjoint_words=sum(k[2] for r in rows for k in r['by_distance']))
    (here/'neighbours.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
