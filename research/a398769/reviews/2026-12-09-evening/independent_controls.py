"""Independent decimal, finite-residue and exact rational controls for the signed lift."""
import json
from fractions import Fraction
from math import prod


def require(test, message):
    if not test:
        raise ArithmeticError(message)


def v3(value):
    if not value:
        raise ValueError("zero")
    if isinstance(value, Fraction):
        return v3(value.numerator) - v3(value.denominator)
    power = 0
    while value % 3 == 0:
        power += 1
        value //= 3
    return power


def unit_mod(value, modulus):
    q = Fraction(value)
    return q.numerator * pow(q.denominator, -1, modulus) % modulus


def word(a, position):
    length = 3**a-2
    digits = [3]*length
    digits[-position-1] = 9
    number = 0
    for digit in digits:
        number = 10*number+digit
    measure = prod(digits)*sum(digits)
    K=length+1+a
    require(measure==3**(K+1),"original full divisor")
    require(200*pow(10,position,3**(a+2))%3**(a+2)==(11-3**a)%3**(a+2),"canonical position")
    numerator = 100*(number//3)
    u,rem = divmod(numerator,3**(a+2))
    require(not rem,"canonical integer residual")
    return {"a":a,"position":position,"length":length,"K":K,"m_val":v3(number//3),
            "u":u,"pass":number%measure==0}


def branch(u, a, position):
    trit=unit_mod(u,3)
    if trit==0:
        return 17
    if trit==2:
        return 8
    return -1 if position>=3**(a-2) else 26


def coefficients(a,j):
    Y=Fraction(10)**(3**(a-2))
    multiplier=Y**j
    correction=(Y**27-100+(100-Y**9)*multiplier)/(81*3**a)
    return multiplier,correction


def original_and_formal():
    rows=[word(4,66),word(5,57),word(6,516)]
    results=[]
    for left,right,j in zip(rows,rows[1:],[-1,17]):
        a=left["a"]
        q,g=coefficients(a,j)
        require(right["position"]==left["position"]+j*3**(a-2),"same selected position")
        require(branch(left["u"],a,left["position"])==j,"physical selector")
        require(q*left["u"]+g==3*right["u"],"exact original-word affine update")
        results.append({"parent":a,"branch":j,"physical_selector_trit":left["u"]%3,
                        "child_valuation":right["m_val"],"orders_before_dividing_by_three":[v3(q*left["u"]),v3(g)],
                        "correction_unit_mod_9":unit_mod(g / Fraction(3)**v3(g),9)})
    # Perturb the integer seed by a multiple of 9*100*10^16 to preserve the two
    # branches, keep intermediate m integral and keep a positive decimal suffix.
    q4,g4=coefficients(4,-1)
    q5,g5=coefficients(5,17)
    unit=100*10**16
    terminal_weight=int(q5*q4*unit)
    desired_order=rows[-1]["K"]-8
    choices=[]
    for target in [desired_order-1,desired_order,desired_order+1]:
        mod=3**(target+1)
        lift=((3**target-rows[2]["u"])*pow(terminal_weight,-1,mod))%mod
        if not lift:
            lift+=mod
        seed=rows[0]["u"]+9*unit*lift
        mid=(q4*seed+g4)/3
        terminal=(q5*mid+g5)/3
        require(mid.denominator==terminal.denominator==1,"positive integer formal states")
        require(branch(seed,4,66)==-1 and branch(mid,5,57)==17,"original selectors preserved")
        require(v3(terminal)==target and terminal>0,"formal terminal exact order")
        for n,a,u in zip(rows,(4,5,6),(seed,mid,terminal)):
            different_m=Fraction(3**(a+2),100)*(u-n["u"])
            require(different_m.denominator==1 and different_m%10**7==0 and different_m>0,"suffix and differing origin")
        choices.append({"formal_terminal_m_valuation":target+8,"passes_valuation":target+8>=rows[2]["K"]})
    require(all([not row["pass"] for row in rows]),"literal words rejected")
    return {"actual":[{k:v for k,v in row.items() if k!="u"} for row in rows],
            "actual_transitions":results,"formal_controls":choices,
            "formal_scope":"Positive integral residuals preserve selected branches and seven suffix digits; the altered seed is not the original word."}


def three_log_unit(precision):
    # (10^(3^t)-1)/3^(t+2) tends to log(10)/9, with error of order >=t+2.
    t=precision
    mod=3**precision
    return (pow(10,3**t,mod*3**(t+2))-1)//3**(t+2)%mod


def forced_itinerary():
    lam=three_log_unit(4)
    c=50*lam*pow(11,-1,81)%81
    require(lam==64 and c==70,"fixed logarithm residues")
    # The whole interval of possible real starting fractions suffices.
    lo,hi=Fraction(0),Fraction(1)
    t=0
    rows=[]
    for depth,j in enumerate((17,-1,8,-1,26,8,-1,8,-1,26),1):
        r=(11*j+2)//9
        require((t+r)%3==0,"integral limiting state")
        if t%3==1:
            require(j==(-1 if lo>=Fraction(1,9) else 26) and
                    (lo>=Fraction(1,9) or hi<=Fraction(1,9)),"unambiguous boundary branch")
        else:
            require(j=={0:17,2:8}[t%3],"unambiguous residue branch")
        t=(t+r)//3
        lo=lo/3+Fraction(j,27)
        hi=hi/3+Fraction(j,27)
        require(0<=lo<hi<=1,"surrogate physical interval")
        rows.append({"depth":depth,"branch":j,"state":t,"after_shift_mod3":(t-c)%3,"after_shift_order":v3(t-c)})
    require([row["after_shift_order"] for row in rows[:5]]==[2,0,1,1,0],"next-digit orders")
    return {"lambda_mod81":lam,"C_mod81":c,"two_symbolic_cycles":rows,"control_type":"symbolic forced path, not an observed rare word"}


def quotient_bands(length):
    divisor=3**(length+3)*(length+2)
    # A factor 2 or 5 cannot divide the last digit of a one-nine word.
    if (length+2)%2==0 or (length+2)%5==0:
        return {"length":length,"last_digit_excludes":True}
    width=(length+2)//3
    outcomes=[]
    for lo in range(0,length,width):
        hi=min(length-1,lo+width-1)
        decimal=10**lo
        lower=(10**length+18*decimal-1+divisor-1)//divisor
        upper=(10**length+18*10**hi-1)//divisor
        residue=-pow(divisor,-1,decimal)%decimal
        first=lower+(residue-lower)%decimal
        require(18*10**(hi-lo)<divisor,"strict quotient width")
        require((divisor*first+1)%decimal==0,"suffix congruence")
        require(first>=lower and first-decimal<lower,"first representative")
        require(first>upper,"named whole band excluded")
        outcomes.append({"positions":[lo,hi],"empty":True,"first_q_mod101":first%101})
    return {"length":length,"bands":outcomes}


def check_high_branch():
    rows=[]
    for n in (9,27):
        base=10**(26*n)
        M=81*n*3**(27*n)
        next_M=81*(3*n)*3**(81*n)
        inverse=pow(base,-1,M)
        dual=(base*inverse-1)//M
        require(base*inverse-M*dual==1 and 0<inverse<M and 0<=dual<base,"dual residues")
        require((-pow(M,-1,base))%base==dual,"10-adic dual quotient")
        require(M**3%next_M==0,"Hensel precision transfer")
        error=base*inverse-1
        exact=pow(base**3,-1,next_M)
        require((inverse**3*(1-3*error+6*error**2))%next_M==exact,"inverse cube lift")
        require((inverse**3*(1-3*error))%next_M!=exact,"quadratic term discriminates")
        cap=10**(n-2)+18*10**(n-3)
        require(cap<inverse and cap<M,"named high branch integer bound")
        rows.append({"n":n,"inverse_decimal_digits":len(str(inverse)),
                     "admissible_max_decimal_digits":len(str(cap)),
                     "ordinary_interval_excluded":True,"quadratic_needed":True,
                     "selection_scope":"conditional high branch, not the actual canonical transition at this parent"})
    return rows


if __name__=="__main__":
    require(135%(1*3*5*(1+3+5))==0,"positive original divisor control with digit one")
    print(json.dumps({"original_and_formal":original_and_formal(),"positive_control":135,
                      "forced_itinerary":forced_itinerary(),"quotient_cases":[quotient_bands(L) for L in (4,13,61,727)],
                      "high_branch":check_high_branch()},indent=2,sort_keys=True))
