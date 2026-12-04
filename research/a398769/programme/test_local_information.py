import copy
import pytest
from common import Discrepancy,require,validate
from local_information import make_spec,phase_map,prefix_compat
from local_information_verifier import check_phase,check_prefix


def test_complete_phase_period_and_prefix_generation():
    maps=[]
    for v in range(343):
        row=phase_map(v);check_phase(v,row,lambda:None);maps.append(row)
    require(len({r['e'] for r in maps})==343 and all(r['e']%7==6 for r in maps),'phase structure')
    for v in range(343):check_prefix(v,prefix_compat(v),lambda:None)


def test_certificates_reject_wrong_position_or_scope():
    row=phase_map(0);row['e']+=1
    with pytest.raises(Discrepancy):check_phase(0,row,lambda:None)
    row=prefix_compat(0);row['full_sum_negative_controls'][0]['F_mod9S']=0
    with pytest.raises(Discrepancy):check_prefix(0,row,lambda:None)
    row=prefix_compat(0);row['outcome']='counterexample'
    with pytest.raises(Discrepancy):check_prefix(0,row,lambda:None)


def test_closed_template_domains():
    config={'revision':'a'*40,'source_hashes':{},'environment':{}}
    for kind in ('phase-map','prefix-compat'):
        spec=make_spec(kind,config);validate(spec)
        for key,value in [('parameters',{'values':[0]}),('limits',{'seconds':3600}),('scope','universal proof')]:
            bad=copy.deepcopy(spec);bad[key]=value
            with pytest.raises(Discrepancy):validate(bad)
