"""Recompute independent combinatorial workload and rounding checks for nine101.cpp."""
from math import comb
from pathlib import Path
def check(cond):
    if not cond: raise ValueError('coverage mismatch')
R=[(10**k-1)//9 for k in range(102)]
scale=2**64
for inv,file,power in [(False,'nine101-output.txt',27),(True,'comp101-output.txt',29)]:
    lines=Path(file).read_text().splitlines()
    check(lines[1]=='controls 1374 hits 7559' and len(lines)==53)
    searched=states=largest=0; excluded=[0,0,0,0]
    for L in range(1,102):
        for b in range(L+1):
            t=L+2*b
            D=pow(3,L+b)*t
            maximum=int('3'*b+'1'*(L-b))
            if t%2==0:excluded[0]+=1;continue
            if t%9:excluded[1]+=1;continue
            if D%5==0:excluded[2]+=1;continue
            if D>maximum:excluded[3]+=1;continue
            searched+=1
            q=(3 if inv else -1)*R[L]*pow(2,-1,D)%D
            k=max(j for j in range(L+1) if (R[j]<<power)<D)
            h=(L-k)//2; p=L-k
            groups=[list(range(k,k+h)),list(range(k+h,L))]
            if inv:groups=[list(range(k+1,L,2)),list(range(k,L,2))]
            check(len(groups[0])==h and sorted(groups[0]+groups[1])==list(range(k,L)))
            for group in groups:
                size=len(group)
                check(size<63)
                count=sum(comb(size,i) for i in range(size+1) if i<=b and size-i<=L-b)
                states+=count
                if group is groups[0]:largest=max(largest,count)
            # Exact individual rounding errors bound the cumulative circular error
            # for every possible subset, including wrap at one full turn.
            numerators=[scale*(v%D) for v in [q]+[-10**j for j in range(k,L)]]
            residues=[v%D for v in numerators]
            err=sum((D-v)%D if inv else v for v in residues)
            high=R[k]*scale//D
            check(err<128*D and high+128<2**41)
        if L%2:
            x=lines[2+L//2].split()
            check((int(x[1]),int(x[4]),int(x[6]),int(x[8]),int(x[-1]))==(L,L*(L+3)//2,searched,states,0))
    check(sum(excluded)+searched==5252)
    print(file,'excluded parity/sum/5/size',excluded,'searched',searched,'states',states,'max stored',largest,'all cumulative counts and error bounds agree')
