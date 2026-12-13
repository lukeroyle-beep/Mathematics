"""Closed research choices and independently checkable descriptions of finite projections."""
from common import require, encoded
from codex_return import obj, STRING
import mixed_probe as probe

NUM=dict(type="integer")
BOOL=dict(type="boolean")
PLACES=dict(type="array",items=NUM)
PROGRAM=obj(head=NUM,outer=NUM,seven=BOOL,threes=NUM,positions=PLACES)
READING=obj(removed_factor=NUM,units_places=PLACES)

def choices(*values):
    return dict(type="string",enum=list(values))

EMPTY={
    "carry":"Try a carry argument at the tested physical positions.",
    "inventory":"Determine whether the extreme inventory bounds force a forbidden digit.",
    "transfer":"Test the exclusion at a weaker divisor with the split and physical positions fixed."
}
POSITIVE={
    "carry":"Inspect which carry changes would eliminate the remaining partial matches.",
    "inventory":"Compare the number of partial matches with the complete legal words and check the remaining weight.",
    "extra_place":"Find a further physical place predicted to exclude the surviving residues."
}
STOP={
    "no_test":"No untried discriminating program is justified in the admitted family.",
    "proof":"An all-length implication needs proof before further finite work.",
    "answered":"The finite question has been answered. Select a different implication at review."
}
DESIGN=obj(action=choices("develop","stop"),program=PROGRAM,reference=STRING,reading=READING,
           contrast=choices("seven","threes","partition","joint"),prediction=choices("exclude","survive"),
           if_excluded=choices(*EMPTY),if_survives=choices(*POSITIVE),reason=choices("ready",*STOP))
TEXT=("hypothesis","alternative","rationale","on_empty","on_survival")


def reading(program):
    h,_,_,removed=probe.shape(program)
    return dict(removed_factor=removed,units_places=[156-h-x for x in program["positions"]])


def check_reading(program,claimed):
    """Reconstruct from the actual divisor and decimal places counted from the suffix."""
    h,t,width,_=probe.shape(program)
    prime_power=3**program["threes"]
    tested=probe.DIVISOR//prime_power
    if program["seven"]:
        tested//=7
    mask_from_right=list(range(4+t,4+t+width))
    require(h+width+t+4==157 and tested*(probe.DIVISOR//tested)==probe.DIVISOR,"bad divisor or mask width")
    exact=dict(removed_factor=probe.DIVISOR//tested,
               units_places=[mask_from_right[-1-i] for i in program['positions']])
    require(encoded(claimed)==encoded(exact)==encoded(reading(program)),
            "claimed divisor or physical positions differ from tested program")
    return exact


def describe(program):
    h,t,_,factor=probe.shape(program)
    units=check_reading(program,reading(program))['units_places']
    seven="removes" if program['seven'] else "retains"
    divisor=f"D divided by {factor}" if factor!=1 else "the full D"
    places=", ".join(str(u) for u in units)
    test="mask places "+places+" counted from units at zero" if places else "all complete words"
    return (f"With {h} leading and {t} trailing mask digits, the test uses {divisor}, "
            f"{seven} seven and checks {test}.")


def contrast(base,program):
    x=reading(base)
    y=reading(program)
    split=(base['head'],base['outer'])!=(program['head'],program['outer'])
    if x['units_places']!=y['units_places']:
        return 'joint'
    if split:
        return 'partition' if x['removed_factor']==y['removed_factor'] else 'joint'
    if base['seven']!=program['seven']:
        return 'seven' if base['threes']==program['threes'] else 'joint'
    return 'threes'


def verify(answer,history):
    require(type(answer) is dict and set(answer)==set(DESIGN["properties"]),"unknown design payload")
    for k,field in DESIGN["properties"].items():
        if 'enum' in field:
            require(answer[k] in field["enum"],"unregistered research choice")
    if answer['action']=='stop':
        require(answer['reason'] in STOP,"stop requires a proof or method blocker")
        return None
    require(answer['reason']=='ready',"missing development intent")
    program=answer['program']
    check_reading(program,answer['reading'])
    require(program["positions"]!=[0],"the interval already forces the leading mask digit")
    matches=[r for r in history if probe.job_id(r['program'])==answer['reference']]
    require(len(matches)==1,"reference is not a verified prior projection")
    base=matches[0]
    require(contrast(base['program'],program)==answer['contrast'],"uncontrolled comparison")
    # A stronger divisor has fewer multiples. With a fixed split, adding
    # positions can only discard partial matches. Neither implication extends
    # across different partitions.
    for row in history:
        other=row['program']
        if (other['head'],other['outer'])!=(program['head'],program['outer']):
            continue
        old=reading(other)['removed_factor']
        new=answer['reading']['removed_factor']
        previous=set(other['positions'])
        proposed=set(program['positions'])
        require(not (row['partial']==0 and old%new==0 and previous<=proposed),
                "exclusion already follows from a weaker test")
        require(not (row['partial']>0 and new%old==0 and proposed<=previous),
                "survival already follows from a stronger test")
    return base


def narrative(answer,history):
    """Generate every factual clause from validated data. Model prose never describes a specification."""
    base=verify(answer,history)
    if base is None:
        return dict(blocker=STOP[answer['reason']])
    a=answer['program']
    hypotheses=["the selected places and inventory exclude every interval.",
                "at least one interval passes the selected places and inventory tests."]
    if answer['prediction']=='survive':
        hypotheses.reverse()
    aim={"seven":"Only the factor seven changes.",
         "threes":"Only the power of three in the divisor changes.",
         "partition":"Only the partition changes. Physical test places and divisor are fixed.",
         "joint":"This tests a joint change. Do not attribute differences to a single factor."}[answer['contrast']]
    observation=(f"interval count {base['intervals']}, complete word count {base['words']}"
        + (f", partial match count {base['partial']}" if base['program']['positions'] else ""))
    route=EMPTY[answer["if_excluded"]]
    return dict(hypothesis="The prediction is that "+hypotheses[0],
                alternative="The alternative is that "+hypotheses[1],
                rationale=f"Control {answer['reference']} had {observation}. {describe(base['program'])} "
                          f"For the new program, {describe(a).replace('With ', 'with ')} {aim}",
                on_empty="An empty interval set leaves the digit test inconclusive. If there are intervals, "
                         +route[0].lower()+route[1:],
                on_survival=POSITIVE[answer['if_survives']]+" Only the full original divisor can establish a witness.")


def report_data(answer):
    """Preserve the exact historical records while excluding legacy free text from new evidence."""
    if set(answer)==set(DESIGN["properties"]):
        if answer['action']=='stop':
            return dict(blocker=STOP[answer['reason']])
        check_reading(answer['program'],answer['reading'])
        require(answer['action']=='develop' and answer['prediction'] in ('exclude','survive'),'invalid experiment')
        return dict(program=describe(answer['program']),predicted_partial=answer['prediction'],
                    on_nonempty_exclusion=EMPTY[answer['if_excluded']],on_survival=POSITIVE[answer['if_survives']])
    require(set(answer)=={"action","program",*TEXT},"unknown historical design")
    if answer["action"]=="stop":
        return dict(blocker="Historical stop. Recheck the retained evidence before selecting another route.")
    require(answer["action"]=="develop","unknown historical disposition")
    return dict(program=describe(answer["program"]),scope="Historical numerical program. Ignore the unverified design prose.")
