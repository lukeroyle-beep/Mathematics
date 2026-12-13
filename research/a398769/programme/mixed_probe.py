"""Finite 157-digit projection programs. All model output is treated as data."""
from math import comb
import re

from common import digest, encoded, require
from mixed_intervals import interval_controls, matches, repunit, stop_on_full_hit

KIND = "mixed-projection"
TEMPLATE = "mixed-mask-projection-v1"
PARENT = "mixed-1125-without-seven-157"
SEED = dict(head=12, outer=38, seven=True, threes=0, positions=[])
# Kept as a control from the reviewed, non-exhaustive D/7 computation.
EXAMPLE = ("110000110110",
    "0553404764365203886342664474879639787056215954706617215682792916753204429747861334094273052001467517022837480080387",
    "01110010011101111101001111")
DIVISOR = 4375 * 3**265
MAX_MATCHES = 8192


def shape(case):
    require(type(case) is dict and set(case)==set(SEED), "unknown projection instruction")
    head, outer, seven, powers, digits = (case[k] for k in ("head","outer","seven","threes","positions"))
    require(type(head) is int and 1<=head<=16 and type(outer) is int and 36<=outer<=38
            and type(seven) is bool and type(powers) is int and 0<=powers<=6, "out of projection bounds")
    width = 153-outer
    require(type(digits) is list and len(digits)<=8 and all(type(i) is int and 0<=i<width for i in digits)
            and digits==sorted(set(digits)) and (digits or case==SEED), "bad middle positions")
    factor=(7 if seven else 1)*3**powers
    require(not (head==12 and outer==38 and factor==1), "full 12-place result already proved")
    return head, outer-head, width, factor


def key(case):
    head,tail,_,factor=shape(case)
    # Every interval is recorded. Changing a question, mask test or source cannot earn a repeat.
    return dict(method=TEMPLATE, length=157, head=head, tail=tail, removed=factor)


def job_id(case):
    item=key(case)
    return 'cut-157-h{head}-t{tail}-d{removed}'.format(**item)


def make_spec(case, config):
    head, tail, width, factor=shape(case)
    census=case==SEED
    return dict(id=job_id(case),type=KIND,template=TEMPLATE,obligation="O5",
        parameters={"values":[case]},
        question=("Is any complete 157-digit word with the required inventory divisible by D/7?"
                  if census else f"At 157 digits, fix {head} leading and {tail} trailing mask places. "
                  f"Which intervals remain modulo the original divisor divided by {factor}?"),
        scope="One five, one seven, sum 1125, fixed suffix 9375. A relaxed interval is not a word.",
        predictions=(["No complete word survives the D/7 test.",
                      "At least one complete word survives D/7 and fails the full divisor."]
                     if census else ["The selected mask places exclude every interval.",
                                     "An interval survives these partial digit restrictions."]),
        decision=(("With no words, seek a sparse digit obstruction under weaker divisors. "
                   "With a word, isolate the role of seven on actual words. " if census else "")+
                  "Retain the complete residue census. Stop on disagreement or a full-divisor witness."),
        controls=["known_relaxed_interval","exact_cardinality","inclusive_endpoints","empty_interval",
                  "literal_product_times_sum","planted_partial_match","planted_forbidden_digit"],
        verifier="Independent decimal blocks and original product times sum, with both modular lifts.",
        limits=dict(seconds=1800,checkpoint_seconds=60,workers=1),reservation_seconds=1800,
        scientific_key=digest(key(case)),
        provenance=dict(revision=config["revision"],source_manifest=digest(config["source_hashes"]),
                        environment=digest(config["environment"]),template=TEMPLATE))


def validate_spec(spec):
    require(type(spec) is dict and type(spec.get("parameters")) is dict and
            type(spec["parameters"].get("values")) is list and len(spec["parameters"]["values"])==1,
            "one projection program required")
    case=spec["parameters"]["values"][0]
    prov=spec.get("provenance")
    require(type(prov) is dict and set(prov)=={"revision","source_manifest","environment","template"}
            and prov.get("template")==TEMPLATE, "wrong projection provenance")
    for name,n in (("revision",40),("source_manifest",64),("environment",64)):
        require(type(prov[name]) is str and re.fullmatch("[0-9a-f]{"+str(n)+"}",prov[name]),"invalid projection digest")
    expected=make_spec(case,dict(revision=prov["revision"],environment={},source_hashes={}))
    expected["provenance"]=prov
    require(encoded(expected)==encoded(spec), "altered projection")
    return spec


def partial(mask, weight, positions):
    chosen=[mask[i] for i in positions]
    return all(x in "01" for x in chosen) and chosen.count("1")<=weight<=len(mask)-chosen.count("0")


def classify(prefix, middle, suffix, positions):
    r=107-prefix.count("1")-suffix.count("1")
    base=30000*repunit(153)+9375
    number=base+60000*int(prefix+middle+suffix)
    binary=partial(middle,r,range(len(middle)))
    if binary:
        word=(prefix+middle+suffix).translate(str.maketrans("01","39"))+"9375"
        require(number==int(word),"decimal reconstruction mismatch")
        stop_on_full_hit(word)
    return [prefix,middle,suffix,number%7,partial(middle,r,positions),binary]


def compute(case,tick):
    head,tail,width,factor=shape(case)
    interval_controls(tick)
    m=DIVISOR//(1875*factor)
    c=30000*repunit(153)+9375
    require(c%1875==0 and repunit(width)<m,"ambiguous projection")
    y=(-c//1875*pow(32,-1,m))%m
    inv=pow(10,-tail,m)
    steps=[pow(10,i,m)*inv%m for i in range(tail)]
    steps.extend(pow(10,width+i,m) for i in range(head))
    records=[]
    for rank,v in matches(steps,y*inv,m,width,107,tick):
        if len(records)%256==0:
            tick()
        prefix=format(rank>>tail,f"0{head}b")
        suffix=format(rank%(1<<tail),f"0{tail}b")
        middle=str(v).zfill(width)
        rec=classify(prefix,middle,suffix,case["positions"])
        require((c+60000*int(prefix+middle+suffix))%(DIVISOR//factor)==0,"projection residue mismatch")
        records.append(rec)
        require(len(records)<=MAX_MATCHES,"projection evidence budget exceeded")
    records.sort()
    require(case!=SEED or any(tuple(r[:3])==EXAMPLE for r in records),"lost the verified relaxed interval")
    return dict(length=157,program=case,outer_pairs=1<<(head+tail),inventory=str(comb(153,107)),
                exhaustive=True,intervals=len(records),residues=[sum(r[3]==i for r in records) for i in range(7)],
                partial=sum(r[4] for r in records),words=sum(r[5] for r in records),
                records_sha256=digest(records),examples=records[:3])
