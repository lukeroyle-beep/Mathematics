"""Check the primitive affine formula, local factors, and the 727-digit certificate."""
import json
from fractions import Fraction
from math import gcd, lcm, prod
from pathlib import Path
import sys

# The reviewed source dependency is pinned in REDUCED_SUM.md.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "2026-12-08-evening"))
from check_joint_integrals import joint_integrals, v3


def require(condition, message):
    if not condition:
        raise ValueError(message)


def primitive(alpha, beta):
    common = lcm(alpha.denominator, beta.denominator)
    return int(common * alpha), int(common * beta), common


def affine(a, alpha, beta):
    x, z, h = primitive(alpha, beta)
    period = 3**(2*a-2)
    c = 50*period*x*x + 99*3**(a-2)*x*h - 1089*z*h
    step = 1089*x*h
    scale = gcd(h*h, gcd(c, step))
    modulus, c, step = h*h//scale, c//scale, step//scale
    fixed = gcd(modulus, pow(step, modulus.bit_length(), modulus))
    moving = modulus//fixed
    root = (-c*pow(step, -1, moving)) % moving if moving > 1 else 0
    return c, step, modulus, fixed, moving, root


def rational_sum(a, s, alpha, beta):
    return 99*(11*s+3**(a-2))*alpha - 1089*beta + 50*3**(2*a-2)*alpha**2


def check_affine(a, s, alpha, beta):
    c, step, modulus, fixed, moving, root = affine(a, alpha, beta)
    value = rational_sum(a, s, alpha, beta)
    require(Fraction(c+step*s, modulus)==value, "primitive affine value")
    require(value.denominator == fixed*(moving//gcd(moving,s-root)), "exact denominator")
    require(rational_sum(a, root, alpha, beta).denominator==fixed,"unrestricted minimum")
    return value, fixed


def vprime(n,p):
    if n == 0:
        raise ValueError("zero")
    order=0
    while n%p==0:
        n//=p
        order+=1
    return order


def main():
    a,s=6,516
    length=3**a-2
    word="3"*(length-s-1)+"9"+"3"*s
    number=int(word)
    divisor=prod(int(d) for d in word)*sum(int(d) for d in word)
    K=length+1+a
    require(divisor==3**(K+1) and v3(number//3)==8 and number%divisor!=0,"original word")
    require(135%(prod((1,3,5))*sum((1,3,5)))==0,"passing arithmetic control")

    cap=3**(3*a+1)//(50*3**(2*a-2))
    require(cap==393,"denominator cap")
    locks=[]
    for k in range(3,33):
        A,alpha,beta,S=joint_integrals(k)
        W,fixed=check_affine(a,s,alpha,beta)
        require(vprime(A,2)==k and gcd(A,55)==1,"central coefficient")
        r=(2*k).bit_length()-1
        require(vprime(alpha.denominator,2)<=r,"first reduced denominator at 2")
        for prime in (5,11):
            for denominator in (alpha.denominator,beta.denominator):
                require(prime**vprime(denominator,prime)<=2*k,"special denominator bound")
        binary_gap=2**r-k
        if binary_gap>0 and binary_gap&(binary_gap-1)==0:
            require(vprime(W.denominator,2)==k+r,"binary-degree exact factor")
        if k<32:
            require(fixed>cap,"fixed part protects every physical position at this degree")
            locks.append(fixed)
    parent=int("3"*(241-57-1)+"9"+"3"*57)
    Y=10**27
    parent_R=900*(parent//3)
    correction=Y**27+(100-Y**9)*Y**17-100
    require(200*pow(10,57,3**7)%3**7==(11-3**5)%3**7,"canonical parent")
    require(200*pow(10,s,3**8)%3**8==(11-3**6)%3**8,"canonical child")
    require(s-57==17*27 and Y**17*parent_R+correction==900*(number//3),"literal word transition")
    summands=(Y**17*parent_R,correction)
    require([v3(n) for n in summands]==[10,10] and [n//3**10%9 for n in summands]==[1,7],
            "equal orders and signed residues")
    q=Fraction(15,47)
    lower,upper=Fraction(1408434461,83),Fraction(6261594170,369)
    error=3500*3**(2*a-2)*q**32
    require(lower<W<W+error<upper,"rational tail bracket")
    require(upper.numerator*lower.denominator-lower.numerator*upper.denominator==1
            and upper.denominator+lower.denominator>cap,"Farey exclusion")
    alpha,beta=Fraction(9,7),Fraction(-108,49)
    test=affine(3,alpha,beta)
    require(test[3:]==(1,7,0),"synthetic residue class")
    require(check_affine(3,0,alpha,beta)[0]==9477 and check_affine(3,1,alpha,beta)[0].denominator==7,
            "same-exponent cancellation control")
    print(json.dumps({"word":{"length":length,"position":s,"valuation":8,"threshold":K},
                      "degree_certificate":{"all_integer_degrees_from":3,"head_degrees":[3,31],
                      "head_fixed_denominators":locks,"denominator_cap":cap,"tail_degree":32,
                      "tail_lower":str(lower),"tail_upper":str(upper),"neighbor_determinant":1},
                      "parent_transition":{"a":5,"position":57,"branch":17,"orders":[10,10],"units_mod_9":[1,7]},
                      "synthetic_cancelled":9477,"synthetic_next_denominator":7,"positive_control":135},
                     indent=2,sort_keys=True))


if __name__=="__main__":
    main()
