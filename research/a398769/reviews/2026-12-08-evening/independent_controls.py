"""Named arithmetic controls for the 8 December 2026 evening review."""
import json
from fractions import Fraction
from math import comb, gcd, lcm, prod


def require(test, message):
    if not test:
        raise ArithmeticError(message)


def v3(n):
    if n == 0:
        raise ValueError('finite valuation required')
    k = 0
    while n % 3 == 0:
        n //= 3
        k += 1
    return k


def mod(value, modulus):
    r = Fraction(value)
    return r.numerator * pow(r.denominator, -1, modulus) % modulus


def log_over_nine(value, precision):
    # For j > precision + 2, valuations of x^j/(9j) are >= j-2.
    x = Fraction(value) - 1
    require(v3(x.numerator) - v3(x.denominator) >= 2, 'principal unit')
    return mod(sum((-1)**(j-1)*x**j/(9*j)
                   for j in range(1, precision+3)), 3**precision)


def coefficients(a):
    e = 3*a-3
    M = 3**e
    P = 3**(2*a-2)
    N = M//P
    lam = log_over_nine(10, e)
    mu = log_over_nine(Fraction(11, 200), e)
    rho = log_over_nine(Fraction(11, 2), e)
    require((mu - rho + 2*lam) % M == 0, 'logarithm decomposition')
    require(lam % 3 == 1 and v3(mu) == 1, 'constant valuations')
    eta = 11*mu*pow(lam, -1, M) % M
    C = 50*lam*pow(11, -1, N) % N
    # The order of 10 mod 3^(e+2) is M. Check the ratio of logs by powering.
    group_mod = 9*M
    unit = 11*pow(200, -1, group_mod) % group_mod
    require(pow(10, eta, group_mod) == pow(unit, 11, group_mod), 'discrete exponent')
    return M, P, N, lam, mu, eta, C


def centered(residue, modulus):
    return (residue + modulus//2) % modulus - modulus//2


def original_word_and_test():
    a, s = 6, 516
    A = 3**a
    L = A-2
    digits = [3]*L
    digits[L-1-s] = 9
    n = int(''.join(str(d) for d in digits))
    m = n//3
    divisor = prod(digits)*sum(digits)
    K = L+1+a
    require(divisor == 3**(K+1) and v3(m) == 8 and K == 734, 'original word')
    require((n % divisor == 0) == (v3(m) >= K), 'inclusive threshold')
    require((200*pow(10,s,9*A) - 11 + A) % (9*A) == 0, 'preliminary position')
    require((int('135') % (1*3*5*(1+3+5))) == 0, 'positive product-times-sum control')
    M, P, N, lam, mu, eta, C = coefficients(a)
    J = 11*s + A//9
    require((11*lam*(J-eta+P*C) - (11*J*lam-121*mu+50*P*lam*lam)) % M == 0,
            'normalization and sign')
    delta = centered(J-eta+P*C,M)
    require(delta != 0 and v3(delta)+2 == v3(m), 'physical relaxed test')
    rows = []
    for q in (1, 2):
        u, v = centered(q*eta,M), centered(q*C,N)
        w = q*J - u + P*v
        require((w-q*delta) % M == 0, 'lattice congruence')
        rows.append({'q':q, 'u':u, 'v':v, 'W':w, 'abs_W_lt_M':abs(w)<M})
    return {'a':a, 'length':L, 'units_position':s, 'left_index':L-1-s,
            'J':J, 'v3_n_over_three':v3(m), 'inclusive_threshold':K,
            'full_divisor_passes':n%divisor==0, 'M':M, 'P':P, 'N':N,
            'eta_mod_M':eta, 'C_mod_N':C, 'centered_weaker_condition_residue':delta,
            'short_rows_for_actual_J':rows, 'positive_original_word':135}


def surrogate_branches():
    # Fix the genuine C. Vary only eta. Verify the two explicitly chosen lifts.
    a, s0, b = 6, 516, 18
    M, P, N, _, _, _, C = coefficients(a)
    J = 11*s0 + 3**(a-2)
    R = (J+P*C) % M
    Mb, Pb, Nb, _, _, _, Cb = coefficients(b)
    require(Pb % M == 0 and Cb%N == C, 'nested moduli')
    s = (R-3**(b-2))*pow(11,-1,M) % M
    choices = []
    for t in (s,s+M):
        Jb = 11*t+3**(b-2)
        new_residue = (Jb + Pb*Cb) % Mb
        require(0<=t<3**b-2 and (new_residue-R)%M == 0, 'physical surrogate lift')
        require(v3(new_residue) == 1, 'surrogate eta valuation')
        u = centered(new_residue, Mb)
        v = centered(Cb,Nb)
        w = Jb-u+Pb*v
        require(w%Mb == 0, 'exact synthetic congruence')
        choices.append({'a':b, 's':t, 'J':Jb, 'eta_star_mod_Mb':new_residue,
                        'W_at_q_one':w})
    require(choices[0]['eta_star_mod_Mb'] != choices[1]['eta_star_mod_Mb'],
            'disjoint child balls')
    return {'first_a':a, 'first_J':J, 'first_eta_star_residue':R,
            'actual_C_first_residue':C, 'next_lifts':choices, 'next_M':Mb,
            'interpretation':'Variable surrogate eta; no original-word passing claim.'}


def target_shift(a, e):
    # δ_a = -log(T_a)/log(10), recovered as a finite group exponent.
    A = 3**a
    modulus = 3**(e+2)
    x = (pow(10,A,9*modulus)-1)//9
    t = pow(10,A//9,modulus)*pow(1-x*pow(11,-1,modulus),11,modulus)%modulus
    wanted = pow(t,-1,modulus)
    value = 0
    for i in range(e):
        q = 3**(i+3)
        remainder = wanted*pow(10,-value,q)%q
        value += ((remainder-1)//(9*3**i)%3)*3**i
    require(pow(10,value,modulus)==wanted,'full target discrete exponent')
    return value


def full_surrogate_branches():
    a, base_s, H = 3, 6, 2
    K = 3**a-1+a
    e = K-2
    M = 3**e
    J = 11*base_s+3**(a-2)
    delta = target_shift(a,e)
    base = (J+delta)%M
    require(v3(delta)==2*a-2 and base%3**H == coefficients(a)[5]%3**H,
            'genuine initial trits')
    b = K
    shift_prefix = target_shift(b,e+1)
    require(shift_prefix==0 and 3**b-2==9*M-2,'full-precision child')
    sb = (base-3**(b-2))*pow(11,-1,M)%M
    children = []
    for s in (sb, sb+M):
        Jb = 11*s+3**(b-2)
        prefix = (Jb+shift_prefix)%(3*M)
        require(0<=s<3**b-2 and prefix%M == base,'full target lifts inherited')
        children.append({'s':s,'J':Jb,'prefix_mod_3M':prefix})
    require(children[0]['prefix_mod_3M'] != children[1]['prefix_mod_3M'], 'two full target balls')
    return {'genuine_prefix_depth':H,'genuine_prefix_mod_3H':base%3**H,
            'first_a':a,'first_s':base_s,'first_J':J,'K':K,'M':M,
            'exact_delta_mod_M':delta,'first_full_surrogate_residue':base,
            'next_a':b,'next_delta_mod_3M':shift_prefix,'children':children}


def exact_approximant(k):
    # Multiplying by the single monic cubic preserves exact integer coefficients.
    f = [1]
    for _ in range(k):
        g = [0]*(len(f)+3)
        for j, w in enumerate(f):
            for i, c in enumerate((-440, 282, -33, 1)):
                g[i+j] += c*w
        f = g
    A = f[k]
    d = lcm(*range(1, 2*k+1))
    def B(endpoint):
        return -sum(c*(Fraction(endpoint)**(i-k)-Fraction(2)**(i-k))/(i-k)
                    for i, c in enumerate(f) if i != k)
    B11, B20 = B(11), B(20)
    require((d*B11).denominator == 1 and (d*B20).denominator == 1, 'common denominator')
    require(A >= 282**k and A % 9 == (-2)**(2*k)*comb(3*k,k) % 9 and v3(A) == 1,
            'central coefficient at 3')
    x, h = B20/A, (B11-2*B20)/A
    require(x > 1 and h < 0 and x.denominator % 3 and h.denominator % 3, 'reduced ratios')
    t = v3(k)
    require(k == 3**t, 'degree comes from named construction')
    s = 6*k-t
    y, w = x.denominator, h.denominator
    c = y//gcd(y,w//gcd(y,w))
    for prime in (2,3,5,11):
        while c % prime == 0:
            c //= prime
    require(c**6 > 3**(s+10), 'finite full-sum denominator base case')
    out = {'k':k, 't':t, 'certified_precision':s,
           'reduced_denominator_for_log_ratio':w,
           'protected_denominator_factor':c,
           'protected_factor_sixth_power_exceeds_3_to_s_plus_ten':True,
           'reduced_denominator_for_log_10':x.denominator,
           'denominator_sixth_power_exceeds_3_to_s_plus_ten':x.denominator**6>3**(s+10)}
    require(out['denominator_sixth_power_exceeds_3_to_s_plus_ten'], 'finite base case')
    if k == 3:
        q = 3**s
        require((9*log_over_nine(10,s) - mod(x,q)) % q == 0, 'first rational approximation')
        require((9*log_over_nine(Fraction(11,200),s) - mod(h,q)) % q == 0, 'second rational approximation')
        L0, X, Y = d*A, int(d*B20), int(d*(B11-2*B20))
        out.update({'A':A, 'd':d, 'L0':L0, 'X':X, 'Y':Y,
                    'common_gcd':gcd(L0,gcd(X,Y)), 'first_fraction':str(x), 'second_fraction':str(h)})
        examples = []
        for a, pos in ((6,516),(3,6171)):
            J = 11*pos+3**(a-2)
            L = 3**a-2
            original_m = (10**L+18*10**pos-1)//9
            M, P, _, _, _, eta, C = coefficients(a)
            relaxed = (J-eta+P*C)%M == 0
            require(relaxed == (v3(original_m)>=3*a-1), 'formal relaxed equivalence')
            terms = [99*J*x,-1089*h,50*P*x*x]
            least_den = lcm(*(term.denominator for term in terms))
            E = sum(terms)*least_den
            require(E.denominator==1 and E>P*x.denominator**2, 'termwise integer lower bound')
            reduced = sum(terms)
            require(reduced.denominator % c**2 == 0 and reduced.numerator > 50*P*c**2,
                    'full-sum denominator protected factor')
            if relaxed:
                require(v3(E.numerator)>=min(3*a+1,s+2), 'positive divisibility control')
            examples.append({'a':a,'s':pos,'physical':0<=pos<L,'J':J,
                             'formal_v3_m':v3(original_m),'full_threshold':L+1+a,
                             'relaxed_passes':relaxed,'termwise_denominator':least_den,
                             'termwise_numerator':int(E),'v3_numerator':v3(E.numerator),
                             'full_reduced_denominator':reduced.denominator,
                             'full_reduced_numerator':reduced.numerator,
                             'guaranteed_precision_if_relaxed':min(3*a+1,s+2)})
        out['termwise_examples'] = examples
    return out


def cross_term_positive_control():
    a, s = 3, 0
    J, P = 11*s+3**(a-2), 3**(2*a-2)
    x, z = Fraction(9,7), Fraction(-108,49)
    terms = (99*J*x, -1089*z, 50*P*x*x)
    value = sum(terms)
    require(x>1 and z<0 and v3(x.numerator)==2 and v3(z.numerator)==3,
            'synthetic logarithm signs and valuations')
    require(terms[2].denominator == 49 and value == 9477,'cross-term cancellation at 7')
    return {'a':a,'s':s,'J':J,'x':str(x),'z':str(z),'quadratic_denominator':49,
            'fully_reduced_sum':int(value),'kind':'synthetic rational pair, not Padé coefficients'}


def constants_for_large_degrees():
    require(20**3 < 196**2 and 72**3*15**2 < 196**2*47**2,'integer upper bases')
    require(243**4 > 2*196**4 and 2**60 > 52164*243*732, 'induction base')
    require(243*243 > 196*245 and 3**5 < 7**3, 'induction factor')
    require(540**4 < 3**23 and 3**204 > 60*205+1 and 3**13 < 12**6,
            'general central coefficient and decimal constants')
    require(81**3*10**3 > 19**3*20**3*3**2 and 21**3 > 10**3*3**2,
            'general real bases')
    require(15*47**2*25 > 36*28**3 and 19**2>2*10**2 and 6**4>2*5**4,
            'geometric error bounds')
    require(2**102 > 4032*(120*102+123), 'general degree threshold')
    return {'first_degree_in_asymptotic_bound':243,'common_growth_upper_bound':196,'all_integer_degrees_from':4096,
            'initial_logarithmic_denominator_comparisons':[3,9,27,81]}


if __name__ == '__main__':
    print(json.dumps({'actual_word':original_word_and_test(),
                      'surrogate_controls':surrogate_branches(),
                      'full_threshold_surrogate_control':full_surrogate_branches(),
                      'common_denominator_base_cases':[exact_approximant(k) for k in (3,9,27,81)],
                      'large_degree_arithmetic':constants_for_large_degrees(),
                      'exceptional_prime_cancellation_control':cross_term_positive_control()}, indent=2, sort_keys=True))
