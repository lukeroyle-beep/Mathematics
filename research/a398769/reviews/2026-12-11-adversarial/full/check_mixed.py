"""Audit the two full-alphabet A398769 result files. Python 3.9 or later."""
import csv
from functools import lru_cache
from itertools import combinations, product
from math import prod, comb, gcd
from pathlib import Path

HERE=Path(__file__).resolve().parent
def require(test, message):
    if not test:
        raise ValueError(message)

def load(name):
    with (HERE / name).open(encoding='utf-8', newline='') as stream:
        return [{key:int(value) for key,value in row.items()} for row in csv.DictReader(stream)]

def direct(word):
    n=0
    for d in word:
        n=10*n+d
    return n%(prod(word)*sum(word))==0

def check_controls():
    expected=[]
    for length in range(1,10,2):
        total=sum(direct(w) for w in product((1,3,5,7,9),repeat=length))
        expected.append((length,comb(length+4,4),total))
    expected.append((23,1,sum(direct(tuple(3 if i in pair else 1 for i in range(23))) for pair in combinations(range(23),2))))
    for side in ('front','back'):
        controls=load(side+'_control.csv')
        require([(r['digits'],r['bags'],r['hits']) for r in controls]==expected,side+' controls')
    print('Direct controls (length, multiset count, hits)',expected)

@lru_cache(None)
def subsets(capacity,count):
    # Interleave copies of one digit with all words in the other digits.
    if count==0:
        return 1
    if not capacity:
        return 0
    return sum(comb(count,m)*subsets(capacity[1:],count-m) for m in range(min(capacity[0],count)+1))

def frontiers(length):
    eligible_f=eligible_b=probes_f=probes_b=0
    for i,j,k in combinations(range(length+3),3):
        mult=(i,j-i-1,k-j-1,length+2-k)
        word=''.join(ch*m for ch,m in zip('3579',mult))
        D=prod(map(int,word))*sum(map(int,word))
        if sum(map(int,word))%gcd(9,D):
            continue
        f=0
        M=D
        while M%5==0:
            f+=1
            M//=5
        if f>=length and length<9:
            if any(len(str(r))==length and "".join(sorted(str(r)))==word for r in range(0,10**length,5**length)):
                eligible_f+=1
                probes_f+=1
                require((int(word)+D-1)//D>int(word[::-1])//D,"full suffix corner")
            continue
        if f>8:
            continue
        tail=("", "5", "75", "375", "9375", "59375", "359375", "3359375", "93359375")[f]
        capacity=tuple(m-tail.count(ch) for ch,m in zip('3579',mult))
        if min(capacity)<0:
            continue
        eligible_f+=1
        n=length-f
        t=min(n,len(str(3*M))-1)
        probes_f+=subsets(capacity,n-t)
        A=(int(word)+D-1)//D
        B=int(word[::-1])//D
        if A>B:
            continue
        eligible_b+=1
        s=0
        while (2**(f+1))*10**s<=B-A:
            s+=1
        probes_b+=subsets(capacity,s)
    return eligible_f,probes_f,eligible_b,probes_b

def check_search():
    a,b=load('front.csv'),load('back.csv')
    for side in (a,b):
        require([row['digits'] for row in side]==list(range(1,48,2)),'coverage')
        for row in side:
            require(row['bags']==comb(row['digits']+3,3) and row['hits']==0,'result')
    for x,y in zip(a,b):
        n=x['digits']
        require((x['eligible'],x['probes'],y['eligible'],y['suffixes'])==frontiers(n),f'probe count at {n}')
    print('Multisets, front probes, reverse suffixes, reverse full checks, hits')
    print(sum(r['bags'] for r in a),sum(r['probes'] for r in a),sum(r['suffixes'] for r in b),sum(r['full_checks'] for r in b),0)

if __name__=='__main__':
    check_controls()
    check_search()
