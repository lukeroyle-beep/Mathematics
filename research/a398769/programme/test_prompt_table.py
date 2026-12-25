"""Lossless table fallback for growing verified comparison history."""
import json
import pytest
from common import Discrepancy, encoded, require
import probe_design as design
import result_wake as wake

def restore(prompt):
    data=json.loads(prompt.splitlines()[-1])
    table=data["prior"]
    rows=[]
    for values in table["rows"]:
        row={"program":{},"reading":{}}
        for name,value in zip(table["columns"],values,strict=True):
            if "." in name:
                field,key=name.split(".")
                row[field][key]=value
            else:
                row[name]=value
        rows.append(row)
    data["prior"]=rows
    return data

@pytest.mark.parametrize("alternative",[False,True])
def test_history_fallback(alternative):
    rows=[dict(program=dict(head=head,outer=37,seven=seven,threes=k,positions=[1,2,3]),
               intervals=42,partial=1,words=0,examples=[])
          for head in range(1,13) for seven in (False,True) for k in range(7)]
    row=rows[-1]
    parent={"job":"test"}
    previous=None
    if alternative:
        previous=dict(design=dict(reply=dict(program=rows[1]["program"])),
                      reviewer=dict(reply=dict(objection="proposal_hold")),diagnosis={"contrast":"partition"})
    declined=wake.objection(previous)
    request=design.request_input(row,rows,parent,declined,excluded=["earlier"])
    args=({"test":1},row,[1,2],{"submitted":True},parent,rows)
    prompt=wake.review_prompt(*args,previous)
    for msg in (request,prompt):
        require(len(msg.encode())<=32000 and design.TABLE_GUIDE in msg,"fallback size")
        require(restore(msg)["prior"]==design.display_history(rows),"changed history")
        require(restore(msg)["verified"]==row,"changed result")
        if previous:
            require(encoded(declined).decode() in msg,"missing veto")
    require("earlier" in request and restore(request)["parent_receipt"]==parent,"request")
    require(restore(prompt)==json.loads(wake.review_input(*args).splitlines()[-1]),"review")
    require(wake.review_prompt(*args[:-1],rows[:1],previous).endswith(
        wake.review_input(*args[:-1],rows[:1])),"legacy review")
    require(len(wake.review_prompt(*args[:-1],rows*4,previous).encode())>32000,
            "unbounded history silently trimmed")
    with pytest.raises(Discrepancy):
        design.history_table([dict(row,extra=True)])

def test_split_at_history_transition():
    base=dict(head=12,outer=38,positions=[1,2,3],threes=6,seven=True)
    moved=dict(base,head=13,outer=36)
    fixed=dict(moved,positions=[0,1,2])
    require(design.intent.contrast(base,moved)=="joint" and
            design.intent.contrast(base,fixed)=="partition","contrast drift")
    require(design.intent.reading(fixed)==design.intent.reading(base)
            and design.intent.reading(moved)!=design.intent.reading(base),"physical change")
    row=dict(program=base,words=0,intervals=241,partial=2,examples=[])
    prev=design.request_input(row,[row]*99,{})
    require(isinstance(json.loads(prev.splitlines()[-1])["prior"],list) and
            design.SPLIT_CHECK not in prev,"changed closed input")
    past=[row]*100
    msg=design.request_input(row,past,{})
    data=restore(msg)
    require(design.SPLIT_CHECK in msg and len(msg.encode())<=32000 and
            data["prior"]==design.display_history(past),"lost design context")
    require(data["screened_contrasts"] and all(
        design.probe.job_id(c["program"]) not in design.UNREVIEWED
        for c in data["screened_contrasts"]),"missing or invalid choices")
    proposal=dict(program=moved,reading=design.intent.reading(moved),action="develop",
                  contrast="joint",reference=design.probe.job_id(base),prediction="survive",
                  if_excluded="inventory",if_survives="carry",reason="ready")
    with pytest.raises(Discrepancy,match="uncontrolled comparison"):
        design.validate_proposal(dict(proposal,contrast="partition"),[row])
    with pytest.raises(Discrepancy,match="closed unreviewed comparison"):
        design.validate_proposal(proposal,[row]+[dict(row,program=dict(base,head=11))]*99)
