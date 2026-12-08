"""Independent named certificates for the 8 December 2026 proof review."""
import json
from fractions import Fraction
from math import comb, lcm, prod


def check(ok):
    if not ok:
        raise ArithmeticError("independent check failed")


def v3(n):
    if not n:
        raise ValueError("valuation of zero")
    if isinstance(n, Fraction):
        return v3(n.numerator) - v3(n.denominator)
    v = 0
    while n % 3 == 0:
        n //= 3
        v += 1
    return v


def residue(frac, modulus):
    x = Fraction(frac)
    return x.numerator * pow(x.denominator, -1, modulus) % modulus


def lambda_3(precision):
    # log(1+9)/9; every omitted term has valuation 2j-2-v3(j) >= j-1.
    return sum(Fraction((-9)**(j-1), j) for j in range(1, precision+1))


def log_exponent(value, depth):
    """Recover one group element by removing its lowest nonzero exponent trit."""
    q = 3**depth
    val = value % q
    result = 0
    while val != 1:
        weight = 3**(v3(val-1)-2)
        unit = ((val-1)//(9*weight)) % 3
        result += unit*weight
        val = val*pow(10, -unit*weight, q) % q
    check(pow(10, result, q) == value % q and 0 <= result < q//9)
    return result


def preliminary(a):
    q = 3**(a+2)
    return log_exponent((11-3**a)*pow(200,-1,q), a+2)


def convergents(s, length):
    n, d = s, length
    p2, p1, q2, q1 = 0, 1, 1, 0
    rows = []
    while d:
        h, rem = divmod(n,d)
        p, q = h*p1+p2, h*q1+q2
        if 0 < p < q:
            delta = q*s-p*length
            lower = 432*q**3*3**v3(q)*(abs(delta)+p+1)*12**2
            rows.append([p,q,delta,lower])
        n,d = d,rem
        p2,p1,q2,q1 = p1,p,q1,q
    return rows


def run_of_threes(n, q):
    # Concatenate decimal blocks (10^width modulo q, decimal residue modulo q).
    left = (1,0)
    right = (10,3)
    def join(u,v):
        return u[0]*v[0]%q, (u[1]*v[0]+v[1])%q
    while n:
        if n%2:
            left = join(left,right)
        right = join(right,right)
        n //= 2
    return left


def actual(a):
    length = 3**a-2
    s = preliminary(a)
    target = length+1+a
    rows = convergents(s,length)
    out = {"a":a, "length":length, "units_position":s, "threshold":target,
           "convergents_p_q_d_band_lower":rows, "minimum_band_lower":min(r[3] for r in rows)}
    q = 3**(a+6)
    F = (pow(10,length,q)+18*pow(10,s,q)-1) % q
    check(F and v3(F) < a+6)
    out["v3_m"] = v3(F)-2
    left = run_of_threes(length-1-s,q)
    right = run_of_threes(s,q)
    word = ((left[1]*10+9)*right[0]+right[1]) % q
    check(word and v3(word)-1 == out["v3_m"] and 3*word % q == F)
    out["v3_original_decimal_residue"] = v3(word)
    coefs = [r[3]//144 for r in rows]
    out["band_coefficient_minimum"] = min(coefs)
    out["band_minimizer_p_q"] = rows[coefs.index(min(coefs))][:2]
    if a == 27:
        r32 = log_exponent(pow(11*pow(200,-1,3**32),11,3**32),32)
        J = 11*s+3**(a-2)
        max_J = 11*(length-1)+3**(a-2)
        check(r32 == 62240613612396 and max_J < 3**30)
        check(r32%11 == 10 and J%11 == 1 and 0 < J <= max_J)
        check(s==4887975228906 and J==54615016127409 and len(rows)==28)
        check(min(coefs)==7431619874097024 and out["v3_m"]==29)
        out["fixed_precision_32"] = {"root":r32,"root_mod11":r32%11,
                                    "J":J,"J_mod11":J%11,"maximum_J":max_J}
    if length == 727:
        digits = [3]*length
        digits[-s-1] = 9
        n = 0
        for digit in digits:
            n = 10*n + digit
        check(v3(n//3) == out["v3_m"] == 8 and target == 734)
        check(prod(digits)*sum(digits) == 3**(target+1))
        out["left_index"] = length-1-s
        out["full_original_divisor_passes"] = n % (prod(digits)*sum(digits)) == 0
    return out


def fixed_control(a):
    # Compute log10(T) by stripping trits from T, independently of its series.
    A = 3**a
    precision = 4*a-2
    q = 3**(precision+2)
    x = (pow(10,A,9*q)-1)//9
    y = (1-x*pow(11,-1,q)) % q
    T = pow(10,A//9,q)*pow(y,11,q) % q
    J_minus_alpha = log_exponent(T, precision+2)
    lam = lambda_3(precision)
    quadratic = -Fraction(50,11)*lam*3**(2*a-2)
    cubic = -Fraction(5050,121)*lam**2*3**(3*a-3)
    check(J_minus_alpha == residue(quadratic+cubic, q//9))
    err = (J_minus_alpha-residue(quadratic,q//9))%(q//9)
    check(v3(err)==3*a-3 and err//3**(3*a-3)%3==2)
    return {"a":a, "precision":precision, "exact_target_index":J_minus_alpha,
            "quadratic_error_valuation":v3(err), "quadratic_error_unit_mod_3":2}


def threshold_controls():
    # Named unrestricted exponents from the reviewed candidate, recovered using group stripping.
    a = 3
    q = 3**(3*a+1)
    x = (10**(3**a)-1)//9
    base = log_exponent((11-x)*pow(200,-1,q),3*a+1)
    P = 3**(2*a-2)
    eta = log_exponent(pow(11*pow(200,-1,q),11,q),3*a+1)
    C = residue(Fraction(50,11)*lambda_3(a),3**a)
    rows = []
    for s in (base,base+3**(3*a-3)):
        depth = v3(200*10**s-11+x)
        J = 11*s+3**(a-2)
        check((eta-J)%P==0)
        tail = (eta-J)//P%3**a
        check(depth>=3*a-1 and (tail-C)%3**(a-1)==0)
        check((depth>=3*a) == ((tail-C-3**(a-1))%3**a==0))
        rows.append({"s":s,"physical":0<=s<3**a-2,"tail":tail,"error_valuation":depth})
    check([x["error_valuation"] for x in rows]==[10,8])
    return rows


def pade(k):
    # Expand (t-1)^k(10-t)^k by multiplying by the same quadratic k times.
    coeff = [1]
    for _ in range(k):
        nxt = [0]*(len(coeff)+2)
        for i,c in enumerate(coeff):
            nxt[i] -= 10*c
            nxt[i+1] += 11*c
            nxt[i+2] -= c
        coeff = nxt
    A = coeff[k]
    B = -sum((Fraction(c,i-k)*(Fraction(10)**(i-k)-1)
              for i,c in enumerate(coeff) if i!=k), Fraction())
    check(A == sum(comb(k,j)**2*10**j for j in range(k+1)))
    d = lcm(*range(1,k+1))
    check((d*B).denominator==1 and d<=4**k and 0<=B<3*A)
    precision = 4*k+8
    padic_I = 9*A*lambda_3(precision)-B
    valuation = v3(padic_I)
    check(valuation < precision and 3**max(0,4*k+2-valuation)<=2*k+1)
    return A,B,{"k":k,"A":A,"B":str(B),"denominator_lcm":d,
                "v3_integral":valuation}


def main():
    check(135%(prod((1,3,5))*sum((1,3,5)))==0)
    check(preliminary(2)==7 and preliminary(6)==516)
    check(9**10>3*8**10 and 1587600*(2*2500+3)<3**25)
    controls = [pade(k) for k in (0,1,2,3,6,7)]
    for (A,B,_),(AA,BB,__) in zip(controls, controls[1:]):
        check(BB*A>B*AA)
    digits = [residue(Fraction(50,11)*lambda_3(5),3**k) for k in (2,3,4,5)]
    print(json.dumps({"positive_original_predicate_word":135,
                      "named_actual_positions":[actual(3),actual(6),actual(27)],
                      "a3_threshold_branches":threshold_controls(),
                      "fixed_target_series":[fixed_control(a) for a in (2,6)],
                      "pair_gap_constant_mod_9_27_81_243":digits,
                      "pade_simple_slope_certificate":{
                          "n_min":2500,"base_numerator":9**10,
                          "base_lower_comparison":3*8**10,
                          "denominator_at_n_min":1587600*5003,
                          "denominator_upper_comparison":3**25},
                      "pade":[x[2] for x in controls]},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
