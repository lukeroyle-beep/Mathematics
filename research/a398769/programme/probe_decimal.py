"""An independent verifier for the 157-digit projection language."""
from bisect import bisect_left
from itertools import product
from math import comb, prod
from common import digest, encoded, require
from mixed_interval_verifier import admissible, decimals, stop_on_full_hit


def literal_mask(value, width, nines, positions):
    mask,rem=divmod(value-int("3"*width),6)
    require(rem==0 and 0<=mask<=int("1"*width),"middle conversion")
    required={width-1-i for i in positions}
    need=nines
    valid=True
    total=0
    only_digits=True
    for i in range(width):
        mask, digit=divmod(mask,10)
        only_digits &= digit in (0,1)
        total+=digit
        if i in required:
            valid &= digit in (0,1)
            need-=digit
    return valid and 0<=need<=width-len(required), only_digits and total==nines


def blocks(first, tail, width, period, tick):
    # The table contains the entire head and the units-side part of the low
    # block. The other part is enumerated as literal decimal strings.
    end_size=(tail-first)//2
    scale=10**(tail+4)//625
    inverse=pow(scale,-1,period)
    ends=[(s,-(int(s+"9375")//625)*inverse%period) for s in decimals(end_size)]
    table=[]
    for head in decimals(first):
        leading=int(head)*10**width
        for i,(suffix,residue) in enumerate(ends):
            if i%4096==0 and len(table)%4096==0:
                tick()
            table.append(((residue-leading)%period,head,suffix))
    tick()
    table.sort()
    tick()
    low,high=int("3"*width),int("9"*width)
    require(high<period and len(table)==2**(end_size+first),"decimal partition")
    count=0
    for front in decimals(tail-end_size):
        if count%1024==0:
            tick()
        offset=-(int(front)*(10**(end_size+4)//625))*inverse%period
        for shift in (offset,offset-period):
            a=bisect_left(table,(low-shift,))
            b=bisect_left(table,(high+1-shift,))
            for j in range(a,b):
                part,head,end=table[j]
                yield head,part+shift,front+end
        count+=1
    require(count*len(table)==2**(first+tail),"incomplete decimal partition")


def check(case,row,tick):
    require([s for s in map("".join,product("3579",repeat=4)) if int(s)%625==0]==["9375"],"unique suffix")
    digits=list(map(int,"9"*107+"3"*46+"9375"))
    d=prod(digits)*sum(digits)
    require(len(digits)==157 and sum(digits)==1125,"actual digit inventory")
    for _ in range(case["threes"]):
        require(d%3==0,"missing factor three")
        d//=3
    if case["seven"]:
        require(d%7==0,"missing factor seven")
        d//=7
    h=case["head"]
    tail=case["outer"]-h
    width=157-4-h-tail
    trans=str.maketrans("39","01")
    records=[]
    for prefix,middle,suffix in blocks(h,tail,width,d//625,tick):
        need=107-prefix.count("9")-suffix.count("9")
        if not admissible(middle,width,need):
            continue
        word=prefix+str(middle)+suffix+"9375"
        require(len(word)==157 and int(word)%d==0,"decimal residue mismatch")
        partial,literal=literal_mask(middle,width,need,case["positions"])
        require(literal==(set(word[:-4])<={"3","9"} and word.count("9")==108),"literal membership mismatch")
        if literal:
            stop_on_full_hit(word)
        digits=str((middle-int("3"*width))//6).zfill(width)
        records.append([prefix.translate(trans),digits,suffix.translate(trans),int(word)%7,partial,literal])
        require(len(records)<=8192,"decimal evidence budget exceeded")
    records.sort()
    counts=[0]*7
    for entry in records:
        counts[entry[3]]+=1
    universe=sum(comb(width,107-i)*comb(tail+h,i) for i in range(tail+h+1))
    expected=dict(length=157,program=case,outer_pairs=2**(h+tail),inventory=str(universe),exhaustive=True,
                  intervals=len(records),residues=counts,partial=len([1 for x in records if x[4]]),
                  words=len([1 for x in records if x[5]]),examples=records[:3],records_sha256=digest(records))
    require(encoded(row)==encoded(expected),"independent decimal census mismatch")
