"""Small exact controls for the {3,9} centroid and discriminant obstructions."""
from itertools import combinations
from collections import Counter
from math import comb

def v3(n):
    assert n != 0
    a = 0
    while n % 3 == 0:
        a += 1
        n //= 3
    return a

def log3(n):
    assert n > 0
    a = 0
    while n >= 3:
        a += 1
        n //= 3
    return a

def literal(L, inds):
    return int(''.join('9' if t in inds else '3' for t in reversed(range(L))))

def controls():
    ctr=Counter()
    for L in range(1,18,2):
        h=L//2
        for b in range(L+1):
            s=L+2*b
            for js in combinations(range(L),b):
                m=literal(L,js)//3
                B=sum(i-h for i in js)
                C=sum((i-h)**2 for i in js)
                assert (m-pow(10,h,243)*(s+18*B+81*(L*(L*L-1)//24+C-B)))%243==0
                ctr['moment_words']+=1
    for L in range(5,302,2):
        h=L//2
        s=L+4
        R=(10**L-1)//9
        maximum=log3(L-1)
        K=5+2*maximum
        assert K<=L+2
        modulus=3**K
        powers=[pow(10,i,modulus) for i in range(2*L)]
        seen=set()
        d_to_t={}
        for i,j in combinations(range(L),2):
            m=(R+2*(powers[i]+powers[j]))%modulus
            ctr['pairs']+=1
            if m%243==0:
                B=i+j-L+1
                if B%27==0:
                    assert v3(s)==4
                if s%243==0:
                    assert v3(B)==2
            if m:continue
            ctr['shallow_survivors']+=1
            print('survivor',L,i,j,K,v3(literal(L,(i,j))//3))
            t=i+j
            d=v3(j-i)
            assert (R*R-16*powers[t]-3**(4+2*d)) % 3**(5+2*d)==0
            q=t%3**(3+2*d)
            assert d_to_t.setdefault(d,q)==q
            assert t not in seen
            seen.add(t)
        assert 24*len(seen)<=2*L-3+24*(1+maximum)
    counts=Counter()
    palin=Counter()
    L=77
    for i,j in combinations(range(L),2):
        if (i+j-L+1)%27:continue
        n=literal(L,(i,j))
        m=n//3
        assert m==(10**L-1)//9+2*(10**i+10**j)
        assert n%(3**(L+2)*3*(L+4))!=0
        counts[v3(m)]+=1
        if i+j==L-1:palin[v3(m)]+=1
    assert counts=={4:76,5:23,6:6,7:4,8:1}
    assert palin=={4:26,5:12}
    print(ctr)
    print('L = 77, all pair valuations',counts,'palindromic',palin)

def determinant_checks():
    from collections import defaultdict
    stats=Counter()
    for L in (9,27,81,243,729):
        H=log3(L-1)
        K=2*H+5
        modulus=3**K
        D=0
        while 3**(3*D+2)<=(L-1)**2:D+=1
        ws=[pow(10,i,modulus) for i in range(L)]
        pairs=defaultdict(list)
        for i,j in combinations(range(L),2):
            pairs[(ws[i]+ws[j])%modulus].append((i,j))
            stats['pairs_by_target']+=1
        for target,group in pairs.items():
            assert len(group)<=3**D
            if len(group)==1:continue
            pts=sorted(group+[(j,i) for i,j in group])
            assert len(pts)==len({i for i,j in pts})
            classes=Counter(i%3**D for i,j in pts)
            assert max(classes.values())<=2
            for ((i0,j0),(i1,j1),(i2,j2)) in combinations(pts,3):
                h1=i1-i0; h2=i2-i0
                k1=j1-j0; k2=j2-j0
                delta=h1*k2-h2*k1
                t=v3(h1)+v3(h2)+v3(h2-h1)
                assert delta and abs(delta)<=(L-1)**2 and v3(delta)==2+t
                mod=3**(5+t)
                u=pow(10,i0-j0,mod)
                g1=1-u*(pow(10,h1,mod)-1)
                g2=1-u*(pow(10,h2,mod)-1)
                G=(pow(g1,h2,mod)-pow(g2,h1,mod))%mod
                lead=81*u*(1+u)*h1*h2*(h2-h1)//2
                assert G==lead%mod
                assert G==(pow(10,k1*h2,mod)-pow(10,k2*h1,mod))%mod
                stats['ordered_triples']+=1
        if L==81:
            assert pairs[84458]==[(0,15),(10,50),(13,74)]
        print('L, K, largest unordered group',L,K,max(map(len,pairs.values())))
    print(stats)

if __name__=='__main__':
    if not __debug__: raise SystemExit('Assertions are required')
    controls()
    determinant_checks()
