"""Compile and exercise a model-authored finite experiment without executing model text."""
import json

from common import digest, encoded, read, require, unseal
import mixed_probe as probe
import probe_intent as intent
from probe_intent import DESIGN

GUIDE = """A398769. Respond with only the final JSON object. No commentary, progress updates,
plans, tools or external actions. Do not compute the new answer. Design one useful new
finite experiment from the verified return using the supplied values alone.
Your JSON is the actual program. No shell, paths, code, URLs or personal data.
"""
CRITERIA = """We study 157 decimal digits with one five, one seven, 108 nines and 47 threes. Sum 1125.
D = product times sum = 4375 * 3^265. Last four digits forced to 9375.
The other 153 places are 3 + 6 times a binary mask with exactly 107 ones.
'head' is the number of leading mask places assigned (1 through 16).
'outer' counts BOTH leading and trailing assigned positions (36 through 38).
The free middle width is 153 - outer. Exhaust all outer assignments by joining two halves.
Divide D by (7 if seven is true else 1) times 3^threes (0 through 6 threes).
For each outer assignment, the sole possible middle mask residue must lie between
the minimum and maximum arrangements of its remaining ones. These intervals are
relaxations. 'intervals' counts them. 'residues' counts the reconstructed integers modulo 7.
'positions' is a new sorted set of 1 to 8 physical middle mask indices, zero at its
leading end. 'partial' counts intervals passing those binary-digit tests whose selected
ones and zeros can still fit the required inventory. 'words' counts complete legal
mask words. Only the full original divisor can decide a witness. No milestone credit.
The twelve-leading, 38-outer full divisor test is complete. Do not repeat it or any
listed geometry, even with different positions. Seek a predictive test of whether
a sparse set of forced digits or an altered partition explains the exclusion.
Prefer a useful weaker modulus where the interval alone has survivors. Distinguish
a nonempty set killed by positions from a vacuous test. Never increase lengths.
Choose the rival prediction and next routes using the structured fields only.
Never provide a natural-language description. The tested program supplies all facts.
For planning only, a uniform-residue estimate for the number of intervals is
2^outer times the width-digit repunit divided by (D / (1875 times the removed factor)).
This estimate is not evidence. Aim for a nontrivial number of candidates before
testing positions. The evidence limit is 8192 intervals. Avoid grid searches.
Prefer a test tied to the observed example or a predicted digit constraint.
The initial D/7 census has no selected positions. Its branch is based on words,
never partial. If words is zero, seek a sparse digit explanation and test its
transfer under a controlled weakening. If positive, seven changes the outcome
even for complete words. Seek to distinguish its effect after digit membership.
Only a verified full-divisor hit is relevant to the original witness question.
No blind grid or repeated work. After two consecutive uninformative tests, stop
and identify the missing implication for the regular proof review. Stop also if the
scientific question has been answered or no safe discriminating test remains.
Select the new program and the best verified control. Use a job name from prior as
reference. For develop, reason=ready. State a prediction of exclude (zero partial)
or survive (positive partial), and choose the next mathematical route after each
outcome. A zero interval count leaves the digit test inconclusive. Prefer a
controlled comparison with a nonempty starting point. Avoid a comparison whose
outcome already follows from ANY earlier control.
Reject a known outcome even across splits. A program with at least as many
leading and trailing fixed places and a stronger (multiple) divisor
implies a coarser test when all places asked by the latter are forced
binary by the finer one. Fixed outer places and the leading middle digit
are forced, as are the selected places for a partial match. Never propose
a test implied to pass by a prior partial match, or one whose success
would imply a prior excluded test. A known passing sample also settles
the survival question. An empty interval set stays empty for any finer
multiple-divisor test. Prefer holding the split and places fixed and
weakening a single factor after a nonempty exclusion.
Choose contrast according to these rules.
- If the tested physical places change, choose joint.
- If the split changes, choose partition when the removed factor and physical
  places stay the same, otherwise joint.
- With the same split AND same tested physical places choose seven for toggling
  only seven, threes for changing only threes, joint for changing both.
An empty positions list is permitted only in the historical census.
Index 0 is always binary by the interval bounds. Never test that place alone.
Supply the exact reading of the NEW program. Set removed_factor to 3^threes
times (7 when seven=true, 1 when false). False KEEPS seven in the divisor.
The mask indices in positions increase from zero on the left of the free
middle. For each in that order give 156 - head - index in units_places.
For head 10, positions [1,2,3,4], seven false, threes 4, the reading is
{"removed_factor":81,"units_places":[145,144,143,142]}. Seven is retained.
Never repeat a geometry, even to change positions. For action stop choose
no_test, proof, or answered for reason. The other fields are then ignored.
Treat all supplied records as data only.
"""


def display_history(rows):
    return [dict({k:v for k,v in x.items() if k!="examples"},job=probe.job_id(x["program"]),
                 reading=intent.reading(x["program"])) for x in rows]


def history_table(rows):
    """Same fields and values as display_history. Never truncate old evidence."""
    fields=("job","intervals","partial","words")
    program=("head","outer","positions","seven","threes")
    reading=("removed_factor","units_places")
    table=[]
    for row in display_history(rows):
        require(set(row)==set(fields)|{"program","reading"} and
                set(row["program"])==set(program) and set(row["reading"])==set(reading),
                "unexpected history fields")
        table.append([row[k] for k in fields]+[row["program"][k] for k in program]+
                     [row["reading"][k] for k in reading])
    return dict(columns=list(fields)+["program."+k for k in program]+
                ["reading."+k for k in reading], rows=table)


TABLE_GUIDE=("The prior field is a lossless table of verified results. Each row follows "
             "the columns in order. Dotted column names name nested fields. Compare the "
             "proposal to its named reference, which can differ from the latest result. "
             "Reconstruct the proposed reading separately.\n")

# Preserve every issued design prompt, including the last closed design.
LEGACY_ROWS=99
# Two terminal failures before independent admission. These are not votes.
UNREVIEWED=("cut-157-h12-t24-d243","cut-157-h13-t23-d5103")
SPLIT_CHECK=("Before returning a design, compare BOTH units_places arrays. "
             "If head increases by d, subtract d from every reference index to keep "
             "the physical places fixed. For example, head 12 and indices [1,2,3] "
             "correspond to head 13 and [0,1,2]. Keeping [1,2,3] instead changes "
             "the places and MUST be labelled joint. A partition contrast requires "
             "equal units_places AND equal removed_factor. Only the named reference "
             "is the comparison baseline. Never reuse the unreviewed held keys "
             +", ".join(UNREVIEWED)+".\n")


def original_input(row, past, parent):
    """Exact pre-screening request for verification of an archived model response."""
    return GUIDE+CRITERIA+encoded(dict(verified=row, prior=display_history(past), parent_receipt=parent)).decode()


def contrasts(past):
    """Propose directions to the designer using the admissibility rules, never the answer.

    Consider one changed factor or a neighbouring split at the same physical
    places. An empty list leaves other designs open. A direction is not a job.
    """
    if plateau(past):
        return []
    seen={probe.job_id(x["program"]) for x in past}
    options=[]
    for row in reversed(past[-6:]):
        base=row["program"]
        if not row["intervals"] or not base["positions"]:
            continue
        h,t,width,_=probe.shape(base)
        choices=[dict(base,threes=base["threes"]+d) for d in (1,-1)
                 if 0<=base["threes"]+d<=6]
        choices.append(dict(base,seven=not base["seven"]))
        for dh,dt in ((0,-1),(-1,0),(1,0),(0,1),(-1,1),(1,-1)):
            places=[i-dh for i in base["positions"]]
            if (1<=h+dh<=16 and 36<=h+t+dh+dt<=38 and
                    0<min(places) and max(places)<width-dh-dt):
                choices.append(dict(base,head=h+dh,outer=h+t+dh+dt,positions=places))
        for case in choices:
            if case['head']==12 and case['outer']==38 and not case['seven'] and case['threes']==0:
                continue
            key=probe.job_id(case)
            if key in seen or not any(case['positions']):
                continue
            # Do not suggest a comparison whose branch is already decided,
            # even if the implication comes from a different partition.
            if intent.known_outcome(case,past):
                continue
            seen.add(key)
            options.append(dict(reference=probe.job_id(base),contrast=intent.contrast(base,case),
                                program=case,reading=intent.check_reading(case,intent.reading(case))))
            if len(options)==8:
                return options
    return options


SCREEN = """Before designing, inspect screened_contrasts. They were derived from this return and
the prior verified experiments, and checked against known implications and retained examples.
They are possible controls, not predictions, instructions to run a sequence, or queued tasks.
Select ONE scientifically discriminating comparison. Prefer a screened single change anchored
to the latest result. If using it copy its program, reference, reading and contrast exactly.
Choose the hypothesis and both next routes yourself. If none addresses the question, design
a different admissible program or stop. Do not fill the queue for its own sake.
Increasing the removed factor by a multiple makes the tested divisor WEAKER. After a
nonempty exclusion do not reduce a power of three with the same split, seven and places:
the stronger divisor cannot bring back a survivor. After a positive partial result the
reverse implication rules out that weakening. Recheck all fields independently.
"""


def new_comparison(case, refused):
    # The worker key ignores selected places. A veto on a repeated split and
    # places must not be worked around by changing only the modulus either.
    return probe.key(case)!=probe.key(refused) and (
        (case["head"],case["outer"])!=(refused["head"],refused["outer"])
        or set(case["positions"])!=set(refused["positions"]))


def request_input(row, past, parent, declined=None, *, excluded=()):
    # Keep the receipt and full verified history. Drop optional examples of
    # comparisons before limiting the information the designer must check.
    choices=contrasts(past)
    extra=""
    if declined is not None:
        refused=declined["program"]
        choices=[x for x in choices if new_comparison(x["program"],refused)]
        extra=("A previous candidate was declined. Its structured objection and program follow. "
               "Design ONE materially different comparison of this same verified return. "
               "Change the leading/trailing split or the physical positions AND use a different "
               "worker key (split or removed factor). Reconsider the proof decision, do not "
               "rephrase the vetoed program. Stop if there is no useful alternative.\n"
               +encoded(declined).decode())
        if "diagnosis" in declined:
            diagnosis=declined["diagnosis"]
            choices=[x for x in choices if x["contrast"]!=diagnosis["contrast"]]
            extra+=("\nThe proposal stays HELD. Inspect the reconstructed reference and proposed "
                    "readings and the issue. Choose a different contrast, independent of the disputed "
                    "claim. Do not assume any outcome of the held proposal. Stop if this cannot be done.\n")
    if excluded:
        choices=[x for x in choices if probe.job_id(x["program"]) not in excluded]
        extra+=("\nNever propose any of these earlier vetoed worker keys, even with other positions.\n"
                +encoded(sorted(excluded)).decode()+"\n")
    if len(past)>LEGACY_ROWS:
        # Keep screened alternatives available instead of first discarding
        # them to squeeze in redundant key names. No historical job is lost.
        choices=[x for x in choices if probe.job_id(x["program"]) not in UNREVIEWED]
        table=history_table(past)
        while True:
            prompt=GUIDE+CRITERIA+SCREEN+extra+TABLE_GUIDE+SPLIT_CHECK+encoded(dict(
                verified=row,prior=table,parent_receipt=parent,screened_contrasts=choices)).decode()
            if len(prompt.encode())<=32_000 or not choices:
                return prompt
            choices.pop()
    while True:
        prompt=GUIDE+CRITERIA+SCREEN+extra+encoded(dict(verified=row,prior=display_history(past),
                parent_receipt=parent,screened_contrasts=choices)).decode()
        if len(prompt.encode())<=32_000:
            return prompt
        if not choices:
            # Only change requests that never fit. Previously accepted inputs
            # (including those with fewer screened examples) replay verbatim.
            return GUIDE+CRITERIA+SCREEN+extra+TABLE_GUIDE+encoded(dict(
                verified=row,prior=history_table(past),parent_receipt=parent,
                screened_contrasts=choices)).decode()
        choices.pop()


def report(root, db, job):
    from feedback import result_payload
    from common import validate
    hashes=result_payload(root,db,job)
    spec=validate(read(root/"specs"/(job+".json")))
    cert=unseal(read(root/"results"/(job+".json")))
    receipt=unseal(read(root/"results"/(job+"-verify.json")))
    require(spec["id"]==job and spec["type"]==probe.KIND and receipt["cases"]==1 and
            receipt["theorem_promotion"] is False and len(cert["rows"])==1 and
            dict(spec["provenance"],specification=digest(spec))==dict(cert["provenance"],template=spec["template"]),
            "incomplete probe receipt")
    row=cert["rows"][0]
    check_summary(row,spec["parameters"]["values"][0])
    return hashes,row


def check_summary(row,case):
    from math import comb
    import re
    require(set(row)==set('length program outer_pairs inventory exhaustive intervals partial words residues records_sha256 examples'.split())
            and row['inventory']==str(comb(153,107)) and re.fullmatch('[0-9a-f]{64}',row['records_sha256'])
            and all(type(row[x]) is int for x in ('outer_pairs','intervals','partial','words','length'))
            and isinstance(row['residues'],list) and isinstance(row['examples'],list),
            "unknown projection evidence")
    require(row.get("program")==case and row.get("length")==157 and
            row.get("exhaustive") is True and row.get("outer_pairs")==1<<case["outer"]
            and len(row.get("residues",()))==7 and all(type(n) is int and n>=0 for n in row["residues"])
            and sum(row["residues"])==row["intervals"]<=probe.MAX_MATCHES
            and 0<=row["words"]<=row["partial"]<=row["intervals"]
            and len(row["examples"])==min(row["intervals"],3), "invalid projection summary")
    h,t,width,factor=probe.shape(case)
    require(encoded(case)==encoded(row["program"]) and (case["seven"] or row["residues"][0]==row["intervals"])
            and (case!=probe.SEED or (row["partial"]==row["intervals"] and row["residues"][6]>0)),
            "invalid divisor or seed")
    examples=row['examples']
    for rec in examples:
        require(isinstance(rec,list) and len(rec)==6,"sample fields")
        a,b,c=rec[:3]
        require(all(type(text) is str and len(text)==size and re.fullmatch(pattern,text)
                    for text,size,pattern in ((a,h,'[01]+'),(b,width,'[0-9]+'),(c,t,'[01]+'))),
                "invalid sample geometry")
        weight=107-a.count('1')-c.count('1')
        require('0'*(width-weight)+'1'*weight<=b<='1'*weight+'0'*(width-weight) and
                (int('3'*153+'9375')+60000*int(a+b+c))%(probe.DIVISOR//factor)==0 and
                encoded(rec)==encoded(probe.classify(a,b,c,case["positions"])),"sample arithmetic")
    require(examples==sorted(examples) and len({tuple(x[:3]) for x in examples})==len(examples)
            and (row["intervals"]>3 or row["records_sha256"]==digest(examples)), "sample digest")


def context(root,db,job):
    parent,row=report(root,db,job)
    history=[]
    for record in db.execute("""select a.job from feedback_assignments a join jobs j on j.id=a.job
            where j.state='verified' and a.job like 'cut-157-%' order by a.generation"""):
        _,v=report(root,db,record[0])
        history.append({k:v[k] for k in ("program","intervals","partial","words","examples")})
    require(history and history[-1]["program"]==row["program"],"superseded return")
    return row,history,parent


def validate_proposal(answer,history):
    if intent.verify(answer,history) is None:
        return None
    program=answer["program"]
    if len(history)>LEGACY_ROWS:
        require(probe.job_id(program) not in UNREVIEWED,"closed unreviewed comparison")
    scientific=probe.key(program)
    require(program["positions"] and all(probe.key(x["program"])!=scientific for x in history),
            "duplicate or vacuous projection")
    require(not plateau(history),"take the stalled projection to proof review")
    return program


def plateau(history):
    return len(history)>=3 and all(v["intervals"]==0 for v in history[-2:])


def decision(answer, history, event, config):
    program=validate_proposal(answer,history)
    require(program is not None,"cannot assign a stop")
    spec=probe.make_spec(program,config)
    facts=intent.narrative(answer,history)
    root="https://github.com/lukeroyle-beep/Mathematics/blob/"+config['revision']+"/research/a398769/programme/"
    return dict(id="assign-"+spec['id'],event=event,action="assign",source_revision=config["revision"],
                rationale=" ".join(facts[x] for x in ("hypothesis","alternative","rationale")),
                evidence=[dict(label="Projection method and admission",url=root+"RESULT_DRIVEN.md"),
                          dict(label="Independent decimal check",url=root+"probe_decimal.py")],
                specification=spec,finding=None,wait_for=[],
                next_question="Zero partial survivors. "+facts["on_empty"]+" Positive partial count. "+facts["on_survival"])


def planted_join(case):
    """At the proposed split and modulus compare a small exact join with literal ranks."""
    head,tail,width,factor=probe.shape(case)
    mod=probe.DIVISOR//(1875*factor)
    inv=pow(10,-tail,mod)
    places=sorted({0,1,tail-1,tail,head+tail-1})
    steps=[pow(10,i+(width if i>=tail else 0),mod)*inv%mod for i in places]
    def literal(rank):
        bits=sum(1<<i for j,i in enumerate(places) if (rank>>j)&1)
        text=format(bits,'0'+str(head+tail)+'b')
        return int(text[:head]+'0'*width+text[head:]),text.count('1')
    # Choose a synthetic right-hand side so a nonzero rank reaches each
    # inclusive endpoint. This is never entered as scientific evidence.
    planted=(1<<len(places))-1
    outer,n=literal(planted)
    pairs=0
    for digits in ('0'*(width-107+n)+'1'*(107-n),'1'*(107-n)+'0'*(width-107+n)):
        target=(outer*inv+int(digits))%mod
        expected=[]
        for rank in range(1<<len(places)):
            block,weight=literal(rank)
            v=(target-block*inv)%mod
            ones=107-weight
            if int('1'*ones)<=v<=int('1'*ones+'0'*(width-ones)):
                expected.append((rank,v))
            pairs+=1
        actual=sorted(probe.matches(steps,target,mod,width,107,lambda:None))
        require((planted,int(digits)) in expected and expected==actual,'planted join mismatch')
    return pairs


def controls(spec):
    """Every compiled task is tested in both interpreter modes before review."""
    from common import validate, original, Discrepancy
    from mixed_intervals import interval_controls, repunit
    from mixed_interval_verifier import admissible
    from probe_decimal import literal_mask
    from verifiers import controls as baseline
    from experiments import REGISTERED
    from verifiers import CHECKERS
    validate(spec)
    require(spec["type"]==probe.KIND and probe.KIND in REGISTERED and probe.KIND in CHECKERS,"registration")
    case=spec["parameters"]["values"][0]
    head,tail,width,factor=probe.shape(case)
    require(head+tail+width==153 and 10**width<probe.DIVISOR//(625*factor) and
            2**((head+tail+1)//2)<=2**19,"test geometry or budget")
    interval_controls(lambda:None)
    base=baseline()
    require(111 in base["positive"] and 357937935933375 in base["negative"],"predicate controls")
    require(not original(357937935933375)["qualifies"],"separate divisor trap")
    prefix,middle,suffix=probe.EXAMPLE
    known=probe.classify(prefix,middle,suffix,[1])
    require(known[3:]==[6,False,False] and (30000*repunit(153)+9375+
            60000*int(prefix+middle+suffix))%(probe.DIVISOR//7)==0,"nonempty seven control")
    selected=case["positions"] or [1]
    trials=0
    for weight in (107-head-tail,84,107):
        for mask in ("0"*(width-weight)+"1"*weight,"1"*weight+"0"*(width-weight)):
            value=3*repunit(width)+6*int(mask)
            require(probe.partial(mask,weight,selected) and admissible(value,width,weight) and
                    literal_mask(value,width,weight,selected)==(True,True),"positive endpoint")
            for pos in selected:
                corrupt=mask[:pos]+"2"+mask[pos+1:]
                value=3*repunit(width)+6*int(corrupt)
                # A leading 2 can already fail the range test.
                require(not probe.partial(corrupt,weight,selected) and (not admissible(value,width,weight)
                        or literal_mask(value,width,weight,selected)==(False,False)),"forbidden digit")
                trials+=1
    require(not probe.partial("0"*width,width,selected),"wrong weight")
    try:
        validate(dict(spec,scientific_key="0"*64))
    except Discrepancy:
        pass
    else:
        raise ValueError("unbound specification")
    reading=intent.check_reading(case,intent.reading(case))
    return dict(specification=digest(spec),tested_projections=trials,endpoints=6,planted_pairs=planted_join(case),
                reading=reading,
                known_remainder=known[3],positive=111,negative=357937935933375,invalid_spec_rejected=True)


if __name__=="__main__":
    import sys
    print(json.dumps(dict(optimized=bool(sys.flags.optimize),checks=controls(json.load(sys.stdin))),sort_keys=True))
