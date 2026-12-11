"""Independent sanity checks for verify.cpp. Requires Python 3.8+ and g++."""
import itertools
import math
import pathlib
import subprocess
import tempfile

here = pathlib.Path(__file__).resolve().parent
suffixes = [''.join(d) for d in itertools.product('3579',repeat=4)
            if int(''.join(d)) % 625 == 0]
assert suffixes == ['9375']
print('Unique multiple of 625 among all 256 suffixes:', suffixes[0])
cases = [127,129,131,357,359,361,363,365,367,369,371]
total = 0
verified = []
for row in (here/'results.txt').read_text().splitlines()[2:]:
    L,a,b,k,n,p,h,s = map(int,row.split()[:8])
    assert a+b+2==L and 3*a+9*b+12==1125 and min(a,b)==k+1
    assert n==math.comb(L-4,k) and p==math.comb(L-4-k//2,k-k//2)
    assert h==s==0
    total+=n
    verified.append(L)
assert sorted(verified)==cases
print(len(cases),'lengths verified for counts and zero hits,',total,'arrangements')
# Regression test. A reduced exponent deliberately yields modular matches.
# Compare every reported number with a direct combination loop for both possible
# choices of the common digit, including splits 2+2 and 1+2.
exp=13
m=3**exp
src=(here/'verify.cpp').read_text()
src=src.replace('450283905890997363ULL',str(m)+'ULL').replace('i<37','i<13')
src=src[:src.index('    run<1>(127)')]+'    run<4>(129); run<3>(365);\n}\n'
with tempfile.TemporaryDirectory() as d:
    exe=pathlib.Path(d)/'test'
    subprocess.run(['g++','-std=c++17','-O3','-x','c++','-','-o',exe],input=src,text=True,check=True)
    lines=subprocess.check_output([exe],text=True).splitlines()
for L,common,rare,k in ((129,'9','3',4),(365,'3','9',3)):
    base=int(common*(L-4)+'9375')
    delta=[(int(rare)-int(common))*10**i for i in range(4,L)]
    residues=[x%m for x in delta]
    target=(-base)%m
    expected=[]
    for ix in itertools.combinations(range(L-4),k):
        if sum(map(residues.__getitem__,ix))%m == target:
            x=base+sum(map(delta.__getitem__,ix))
            digits=list(map(int,str(x)))
            hit=int(x%(sum(digits)*math.prod(digits))==0)
            expected.append(f'match {x} original_predicate={hit}')
    observed=[r for r in lines if r.startswith('match ') and len(r.split()[1])==L]
    assert sorted(observed)==sorted(expected) and len(expected)>0
    print(f'L={L}, modulus 3^{exp}: complete agreement on all {len(expected)} modular matches')
