"""Exact certificates and original-digit controls for the evening review."""
from fractions import Fraction
from math import prod
import json


def require(condition, message):
    if not condition:
        raise ValueError(message)


def v3(x):
    u = Fraction(x)
    if not u:
        raise ValueError("zero has infinite valuation")
    def exponent(k):
        e = 0
        while k % 3 == 0:
            k //= 3
            e += 1
        return e
    return exponent(u.numerator) - exponent(u.denominator)


def ternary_root(depth, residual):
    s = 0
    for j in range(1, depth - 1):
        modulus = 3**(j+2)
        lifts = [s + k*3**(j-1) for k in range(3)]
        hits = [u for u in lifts if residual(pow(10, u, modulus)) % modulus == 0]
        require(len(hits) == 1, "unique exponent lift")
        s = hits[0]
    return s


def original(length, position):
    require(0 <= position < length, "physical position")
    word = "3"*(length-position-1) + "9" + "3"*position
    n = int(word)
    digits = list(map(int, word))
    D = prod(digits)*sum(digits)
    m = n//3
    K = length + 1 + v3(length+2)
    W = (length+2)//3**v3(length+2)
    require(n == 3*m and D == 3**(K+1)*W, "same word and full divisor")
    require(9*m == 10**length + 18*10**position-1, "word numerator")
    return dict(length=length, units_position=position, valuation=v3(m), K=K, W=W,
                full_pass=(n % D == 0))


def signed_probe(a, s):
    A = 3**a
    x = (10**A-1)//9
    error = 200*10**s-11+x
    J = 11*s + A//9
    M = 3**(2*a+1)
    W = pow(200 * pow(11,-1,M),11,M)*pow(10,J,M)%M
    digit = ((W-1)//3**(2*a))%3 if (W-1)%3**(2*a)==0 else None
    require((digit==2) == (v3(error)>2*a), "unit digit and strict threshold")
    return dict(a=a, exponent=s, physical=(0<=s<A-2), valuation=v3(error), fixed_digit=digit)


def band_control(L, s, p, q):
    V = 10**s
    U = 10**L
    d = q*s-p*L
    G = V**q - Fraction(10)**d*(1-18*V)**p
    F = U+18*V-1
    require(v3(G) == v3(F)+v3(p), "exact slope valuation")
    return dict(L=L,s=s,p=p,q=q,d=d,polynomial_valuation=v3(G),word_numerator_valuation=v3(F))


def main():
    center = ternary_root(24,lambda t:10*t*t+18*t-1)
    M = 3**24
    value = pow(10,center,M)
    require(center==22844784090 and value==158803250869, "central certificate")
    require(center > 10**9 and center-3**22 < 0 and (10*value**2+18*value-1)%M==0, "central interval")
    fixed = ternary_root(32,lambda t:200**11*t-11**11)
    require(fixed == 62240613612396 and (200**11*pow(10,fixed,3**32)-11**11)%3**32==0, "fixed certificate")
    require(fixed < 3**30 and (100*3**26)//9-33 < fixed and 2*16==32, "fixed interval")
    small = original(7,3)
    require(small["valuation"]==2 and small["K"]==10, "small centered word")
    a4 = original(79,39)
    require(a4["valuation"]==5 and a4["K"]==84, "centered power-sum control")
    # Two unrestricted lifts of a=2 exercise both nonzero unit digits at the same depth.
    good = signed_probe(2,7)
    alternate = signed_probe(2,7+3**2)
    require(good["fixed_digit"]==2 and alternate["fixed_digit"]==1, "signed branches")
    require(135 % (prod(map(int,"135"))*sum(map(int,"135"))) == 0,"positive arithmetic control")
    neg="357937935933375"
    require(int(neg)%prod(map(int,neg))==int(neg)%sum(map(int,neg))==0 and
            int(neg)%(prod(map(int,neg))*sum(map(int,neg)))!=0,"separate divisors")
    print(json.dumps(dict(center=dict(exponent=center,modulus=M,residue=value,period=3**22),
                          fixed=dict(exponent=fixed,modulus=3**32,period=3**30,min_a=16,max_a=26),
                          original=[small,a4],signed=[good,alternate],
                          rational_slopes=[band_control(7,3,1,2),band_control(7,3,3,8),
                                           band_control(7,4,3,7)],
                          arithmetic_positive=135,separate_divisors_only=int(neg)),indent=2,sort_keys=True))


if __name__ == "__main__":
    main()
