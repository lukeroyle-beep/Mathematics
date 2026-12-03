"""Independent decimal-block enumeration; no producer arithmetic imported."""
from common import digest,require


def check_phase(v,row,tick):
    from verifiers import decimal_word
    modulus=16807;order=2401;a=37+6*v;length=(3**a+4)//7
    d=3**(a-9)%order
    baseline=decimal_word(length,3,modulus)
    power=1000;step=pow(10,6*d,modulus);roots=[]
    for j in range(order):
        if (baseline-2*(power-1000))%modulus==0:roots.append(j)
        power=power*step%modulus
        if j%128==0:tick()
    require(len(roots)==1 and power==1000,'independent phase root uniqueness')
    j=roots[0];e=d*j%order
    # Translation by h permutes the 2401 roots since d is a unit.
    pairs=[[h,(j-h*pow(d,-1,order))%order] for h in range(order)]
    roots_by_h={root for h,root in pairs}
    for h,root in pairs:
        exponent=3+6*h+6*d*root
        require((baseline-2*(pow(10,exponent,modulus)-1000))%modulus==0,
                'independent translated root')
        require((baseline-2*(pow(10,exponent+6*d,modulus)-1000))%modulus!=0,
                'translated wrong-root negative control')
    require(len(roots_by_h)==order and sum(x<=467 for x in roots_by_h)==468,'phase affine coverage')
    require(d==3**(a+2058-9)%order and length%2058==((3**(a+2058)+4)//7)%2058,'independent period check')
    require(row=={'phase':v,'a':a,'length_mod2058':length%2058,'d':d,'e':e,'root_h0':j,
                 'root_count':order,'safe_increment_count':468,'boundary_increment_count':469,'pairs_sha256':digest(pairs),'outcome':'affine_bijection_no_phase_only_exclusion'},'phase certificate mismatch')


def check_prefix(v,row,tick):
    from verifiers import decimal_word,recover_from_blocks
    modulus=16807;order=2401;a=49+6*v;length=(3**a+4)//7
    prefix=45794167518741;q=3**29;D=3**(a-8)
    require(prefix%18==15 and 0<prefix<2*q,'prefix class')
    if v==0:require(recover_from_blocks(31,tick)==prefix,'actual base prefix mismatch')
    baseline=decimal_word(length,prefix,modulus);p0=pow(10,prefix,modulus)
    target=(baseline+2*p0)*pow(2,-1,modulus)%modulus
    table={};power=p0;step=pow(10,2*q,modulus)
    for t in range(order):
        require(power not in table,'prefix powers not bijective')
        table[power]=t;power=power*step%modulus
    shift=pow(10,2*D,modulus);inverse=pow(shift,-1,modulus);factor=1;ts=[]
    for k in range(468):
        require(target in table,'no compatible prefix completion')
        t=table[target];previous=prefix+2*q*t;position=previous+2*D*k
        require(3<=previous<2*D and 3<=position<length and position%6==3 and (position-prefix)%q==0,'independent prefix/range check')
        require((baseline-2*(pow(10,previous,modulus)*factor-p0))%modulus==0,'same-position block congruence')
        ts.append(t);target=target*inverse%modulus;factor=factor*shift%modulus
        if k%32==0:tick()
    # Check the entire claimed partial divisor in original decimal arithmetic.
    # Positive-exponent recurrence avoids an invalid inverse of ten modulo 25.
    Q=25*3**31*modulus
    from verifiers import repeated
    sevens=repeated(7,length,Q)[0]
    q_step=next(x for x in range(order) if (3**28*x-D//3)%order==0)
    require(2*D-2*q*q_step>0,'nonpositive CRT position recurrence')
    advance=pow(10,2*D-2*q*q_step,Q);wrap=pow(10,2*q*order,Q)
    X=pow(10,prefix+2*q*ts[0],Q)
    for k,t in enumerate(ts):
        require((sevens-2-2*X)%Q==0,'partial full-divisor block check')
        if k+1<len(ts):
            require(ts[k+1]==(t-q_step)%order,'independent CRT recurrence')
            X=X*advance%Q
            if t<q_step:X=X*wrap%Q
    controls=[]
    if v==0:
        for k in (0,467):
            position=prefix+2*q*ts[k]+2*D*k
            full_sum=9*decimal_word(length,position,3**a)
            require(full_sum!=0,'independent full-sum negative control')
            controls.append({'k':k,'t':ts[k],'F_mod9S':full_sum})
        require(controls==[{'k':0,'t':240,'F_mod9S':1253085659096396249881215},
                           {'k':467,'t':1460,'F_mod9S':1972453762591316712930906}],'fixed negative controls changed')
    require(row=={'phase':v,'a':a,'prefix':prefix,'precision':29,'completions':468,'t_sha256':digest(ts),
                 'full_sum_negative_controls':controls,'outcome':'partial_prefix_compatible_full_precision_unproved'},'prefix certificate mismatch')
