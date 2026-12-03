"""Finite local-information experiments; these never reconstruct an actual lift.

Phase maps describe a congruence. Prefix completions are deliberately NOT full
ternary representatives, exclusions, or counterexamples to the original problem.
"""
from common import digest, require

M=7**5
R=7**4
PREFIX=45794167518741
PRECISION=29
TEMPLATES={'phase-map':'seven-adic-phase-map-v1','prefix-compat':'fixed-prefix-compatibility-v1'}


def make_spec(kind,config):
    require(kind in TEMPLATES,'unregistered local-information method')
    template=TEMPLATES[kind]
    return {'id':kind+'-343','type':kind,'template':template,'obligation':'O1/O2',
            'parameters':{'values':list(range(343))},
            'question':('Does the exact phase root map alone constrain the unknown predecessor residue?' if kind=='phase-map' else
                        'Can every safe increment match a fixed ternary prefix and the depth-five root while failing the full sum condition?'),
            'scope':'Finite local-information classification only; no actual full-precision representative, exclusion, or universal deadline.',
            'decision':('If all phases give affine bijections, test fixed-prefix compatibility by a distinct CRT construction; otherwise investigate the exception.' if kind=='phase-map' else
                        'Compatible partial completions refute this limited-information proof route only; require moving precision or a global estimate, never extend this scan.'),
            'limits':{'seconds':1800,'checkpoint_seconds':60,'workers':1},'reservation_seconds':1800,
            'provenance':{'revision':config['revision'],'source_manifest':digest(config['source_hashes']),
                          'environment':digest(config['environment']),'template':template},
            'scientific_key':digest({'method':template,'phases':343,'depth':5,'prefix_precision':29 if kind=='prefix-compat' else None})}


def validate_spec(spec):
    p=spec.get('provenance')
    require(isinstance(p,dict) and set(p)=={'revision','source_manifest','environment','template'},'local provenance fields')
    require(all(isinstance(p[k],str) and len(p[k])==n and all(c in '0123456789abcdef' for c in p[k])
                for k,n in (('revision',40),('source_manifest',64),('environment',64))),'local provenance digest')
    expected=make_spec(spec['type'],{'revision':p['revision'],'source_hashes':{},'environment':{}})
    expected['provenance']=p
    require(p['template']==TEMPLATES[spec['type']] and spec==expected,'unreviewed local-information specification')
    return spec


def phase_values(a):
    length=(3**a+4)//7
    target=(7*pow(10,length,M)-25)*pow(18*1000,-1,M)%M
    logs={};value=1;base=pow(10,6,M)
    for e in range(R):
        require(value not in logs,'phase logarithm collision')
        logs[value]=e;value=value*base%M
    require(value==1 and target in logs,'phase target outside subgroup')
    return length,pow(3,a-9,R),logs[target]


def phase_map(v,tick=lambda:None):
    tick();a=37+6*v
    length,d,e=phase_values(a)
    require(pow(3,6*343,R)==1 and ((3**(a+6*343)+4)//7)%2058==length%2058,'phase period')
    return {'phase':v,'a':a,'length_mod2058':length%2058,'d':d,'e':e,
            'root_h0':e*pow(d,-1,R)%R,'root_count':R,'safe_increment_count':468,'boundary_increment_count':469,
            'pairs_sha256':digest([[h,(e-h)*pow(d,-1,R)%R] for h in range(R)]),
            'outcome':'affine_bijection_no_phase_only_exclusion'}


def prefix_compat(v,tick=lambda:None):
    tick();a=49+6*v;length,d,e=phase_values(a)
    D=3**(a-8);q=3**PRECISION;h=(PREFIX-3)//6
    if v==0:
        from experiments import representative
        require(representative(31,tick)==PREFIX,"producer base prefix mismatch")
    ts=[]
    for k in range(468):
        t=(e-h-d*k)*pow(q//3,-1,R)%R
        previous=PREFIX+2*q*t;s=previous+2*D*k
        require(3<=previous<2*D and 3<=s<length and s%6==3,'partial prefix range')
        require((7*pow(10,length,M)-18*pow(10,s,M)-25)%M==0,'partial prefix root')
        ts.append(t)
        if k%32==0:tick()
    control=[]
    if v==0:
        for k in (0,467):
            s=PREFIX+2*q*ts[k]+2*D*k
            residue=(7*pow(10,length,9*3**a)-18*pow(10,s,9*3**a)-25)%(9*3**a)
            require(residue!=0,'negative full-sum control unexpectedly qualifies')
            control.append({'k':k,'t':ts[k],'F_mod9S':residue})
    return {'phase':v,'a':a,'prefix':PREFIX,'precision':PRECISION,'completions':468,
            't_sha256':digest(ts),'full_sum_negative_controls':control,
            'outcome':'partial_prefix_compatible_full_precision_unproved'}
