"""Independent integer and rational controls for the primitive-denominator review."""
from fractions import Fraction as Q
from math import comb, gcd, lcm, prod
import json


def require(condition, label):
    if not condition:
        raise ArithmeticError(label)


def vp(value, prime):
    value = Q(value)
    if not value:
        raise ValueError("an exact finite order requires a nonzero argument")

    def exponent(n):
        value = 0
        while n % prime == 0:
            n //= prime
            value += 1
        return value

    return exponent(value.numerator) - exponent(value.denominator)


def coefficients(k):
    # Repeated convolution of the cubic, using integer coefficients in ascending order.
    polynomial = [1]
    for _ in range(k):
        updated = [0] * (len(polynomial) + 3)
        for i, c in enumerate(polynomial):
            for j, scale in enumerate((-440, 282, -33, 1)):
                updated[i + j] += scale * c
        polynomial = updated
    return polynomial


def approximations(k):
    coef = coefficients(k)
    A = coef[k]
    def primitive(r):
        return -sum(c*(Q(r)**(i-k) - Q(2)**(i-k))/(i-k)
                    for i, c in enumerate(coef) if i != k)
    H = lcm(*range(1,2*k+1))
    raw20 = primitive(20)
    raw11 = primitive(11)
    raw_beta = raw11-2*raw20
    require((H*raw20).denominator == (H*raw_beta).denominator == 1,
            "integral common multiple")
    Q0, X0, Z0 = A*H, int(H*raw20), int(H*raw_beta)
    content = gcd(Q0, gcd(X0,Z0))
    V, X, Z = Q0//content, X0//content, Z0//content
    alpha, beta = Q(X,V), Q(Z,V)
    require(lcm(alpha.denominator,beta.denominator) == V and gcd(V,gcd(X,Z)) == 1,
            "primitive triple")
    return coef, raw11, raw20, V, X, Z, alpha, beta


def W(a, J, alpha, beta):
    return 99*J*alpha - 1089*beta + 50*3**(2*a-2)*alpha**2


def degree_control(k):
    coef, raw11, raw20, V, X, Z, alpha, beta = approximations(k)
    A = coef[k]
    r = (2*k).bit_length()-1
    binary = k+(k & -k) == 2**r
    require(vp(A,2)==k and vp(A,5)==vp(A,11)==0, "valuation of central coefficient")
    require(vp(raw20,2)>=k-r and vp(alpha.denominator,2)<=r, "doubling substitution")
    require((coef[k+2**r] % 2 == 1) == binary, "binary endpoint coefficient")
    exceptional = {}
    for p in (2,5,11):
        d = vp(alpha.denominator,p)
        e = vp(beta.denominator,p)
        if p != 2:
            require(p**max(d,e)<=2*k, "primitive denominator at 5 or 11")
        exceptional[str(p)]=[d,e]
    J = 11*516+3**4
    a = 6
    num = 50*3**(2*a-2)*X**2 + 99*J*X*V -1089*Z*V
    rat = W(a,J,alpha,beta)
    require(rat==Q(num,V**2) and rat.denominator==V**2//gcd(num,V**2),
            "full denominator at actual J")
    if binary:
        require(vp(raw11,2)==-r and vp(rat.denominator,2)==k+r, "exact binary obstruction")
    residues = []
    for p in (13,17,19,23,29,31):
        if not k<p<=2*k:
            continue
        c = coef[k+p] % p
        def mod(q):
            return q.numerator*pow(q.denominator,-1,p)%p
        require(mod(p*raw20)==(-18*c)%p and mod(p*(raw11-2*raw20))==(27*c)%p,
                "Fermat residues of unique possible pole")
        if c:
            d=1+vp(A,p)
            require(vp(alpha.denominator,p)==vp(beta.denominator,p)==d
                    and vp(rat.denominator,p)==2*d, "protected prime square")
        residues.append(dict(p=p,coefficient_mod_prime=c))
    return dict(k=k, binary_subfamily=binary, central_coefficient=A,
                primitive_denominator=V, primitive_first_numerator=X,
                primitive_second_numerator=Z, special_prime_orders=exceptional,
                guaranteed_binary_denominator_order=(k+r if binary else None),
                reduced_numerator=rat.numerator, reduced_denominator=rat.denominator,
                protected_prime_controls=residues)


def original_word():
    a,s = 6,516
    L=3**a-2
    word='3'*(L-1-s)+'9'+'3'*s
    digits=list(map(int,word))
    N=int(word)
    K=L+1+a
    full=prod(digits)*sum(digits)
    require((full, vp(N//3,3), K)==(3**(K+1),8,734),"named literal word")
    require(N%full!=0,"original divisibility failure")
    require((200*pow(10,s,3**(a+2)) - 11 + 3**a)%3**(a+2)==0,"original preliminary pass")
    require(135%(1*3*5*(1+3+5))==0,"positive original arithmetic control")
    return dict(length=L,position_from_units=s,full_threshold=K,valuation=8,
                positive_arithmetic_control=135)


def synthetic_ties():
    a=3
    alpha,beta=Q(9,7),Q(-108,49)
    rows=[]
    for s in (0,1):
        J=3+11*s
        value=W(a,J,alpha,beta)
        rows.append(dict(s=s,J=J,first=str(alpha),second=str(beta),
                         combined=str(value),denominator=value.denominator))
    require(rows[0]['combined']=='9477' and rows[1]['denominator']==7,
            "low balanced powers cancel; high power changes with physical index")
    # At 11 use d=1, e=4 because the second term has two factors of 11.
    alpha,beta=Q(2,11),Q(-1,11**4)
    value=W(3,3,alpha,beta)
    require(vp(alpha.denominator,11)==1 and vp(beta.denominator,11)==4
            and vp(value,11)==-2,"scaled balance can fail the unit test at 11")
    shifted = []
    for p, first, e in [(2,Q(27,16),7),(5,Q(243,125),4),(11,Q(18,11),4)]:
        target = 3**11
        second = (297*first + 4050*first**2 - target)/1089
        require(second < 0 and first > 1 and vp(second,3)>0, 'signed synthetic coefficients')
        require(vp(second.denominator,p)==e and W(3,3,first,second)==target,
                'genuine complete cancellation at exceptional prime')
        shifted.append(dict(p=p,first=str(first),second=str(second),a=3,J=3,
                            original_position=0,d=vp(first.denominator,p),e=e,
                            rational_sum=target))
    return dict(balanced_7=rows, shifted_11_negative=dict(first=str(alpha),second=str(beta),
                rational_sum=str(value)),exceptional_shifted_positive=shifted)


def real_constants():
    require(Q(9,5)*Q(3,5)**5 < Q(1,6), "relative endpoint error")
    require(Q(2*90,282)<1, "strict decrease of real gap")
    require(Q(15,47)<Q(1,3) and 2210*27*45<242**2*47, "tail width base")
    require(200>3**4 and 3*Q(15,47)**5<Q(1,20), 'small numerator range constants')
    return dict(minimum_degree_for_monotonicity=5, lower_interval_base=35, upper_interval_base=21)


def all_degrees_one_word():
    a, J = 6, 11*516 + 3**4
    P = 3**(2*a-2)
    cap = (3**(a+3)-1)//50
    finite = []
    fixed = []
    for degree in range(3,32):
        *_, alpha, beta = approximations(degree)
        numerator = W(a,J,alpha,beta).numerator
        intercept = W(a,3**(a-2),alpha,beta).denominator
        slope = (1089*alpha).denominator
        # The immutable denominator factors are exactly the full intercept powers
        # at primes whose order exceeds the denominator order of the slope.
        support = intercept//gcd(intercept,slope)
        remaining = intercept
        common = gcd(remaining,support)
        while common>1:
            remaining //= common
            common = gcd(remaining,support)
        fixed.append(intercept//remaining)
        require(fixed[-1]>cap,'uniform fixed part over every position of this length')
        require(numerator > 3**(3*a+1), 'low degree full numerator exceeds maximal certified divisor')
        finite.append(numerator)
    *_, alpha32, beta32 = approximations(32)
    lower = W(a,J,alpha32,beta32)
    upper = lower + 3500*P*Q(15,47)**32
    def floor(x):
        return x.numerator//x.denominator
    left = max(Q(floor(q*lower),q) for q in range(1,cap+1))
    right = min(Q(-floor(-q*upper),q) for q in range(1,cap+1))
    require(left<lower<upper<right, 'strict tail enclosure')
    require(right.numerator*left.denominator-left.numerator*right.denominator==1
            and left.denominator + right.denominator > cap, 'Farey separation')
    require((str(left),str(right),cap)==('1408434461/83','6261594170/369',393), 'exact neighbors')
    return dict(a=a,J=J,finite_degrees=[3,31],finite_count=len(finite),
                least_full_numerator=min(finite),least_fixed_part=min(fixed),
                maximum_certified_divisor=3**(3*a+1),
                first_tail_degree=32,denominator_cap=cap,left_neighbor=str(left),
                right_neighbor=str(right),denominator_sum=left.denominator+right.denominator)


def original_transition():
    a, s, next_s = 5,57,516
    def residual_at(a,s):
        L=3**a-2
        digits='3'*(L-1-s)+'9'+'3'*s
        require(0<=s<L and len(digits)==L and digits[-s-1]=='9','physical transition')
        require((200*pow(10,s,3**(a+2))-11+3**a)%3**(a+2)==0,'canonical congruence')
        return 900*(int(digits)//3)
    R, new_R = residual_at(a,s), residual_at(a+1,next_s)
    step=3**(a-2)
    j=(next_s-s)//step
    require(9*step==3**a and j==17 and next_s==s+j*step,'selected transition')
    Y=Q(10**step)
    corrections={}
    for branch in (-1,8,17,26):
        G=Y**27+(100-Y**9)*Y**branch-100
        order=a+4+(branch==17)
        require(vp(G,3)==order,'branch increment order')
        mod=3**(2*a+2)
        delta=G*Y**(-branch)-9*(2+11*branch)*(Y-1)
        require(delta.numerator%mod==0 and gcd(delta.denominator,3)==1,'second signed precision')
        corrections[str(branch)]=vp(G,3)
        if branch==j:
            require(new_R==Y**branch*R+G,'exact identity at original consecutive positions')
            two_units = [int(t/3**order)%9 for t in (Y**branch*R,G)]
            require(two_units==[1,7], 'signed units of the two tying summands')
    return dict(a=a,s=s,next_s=next_s,j=j,increment_orders=corrections,selected_units_mod_9=two_units,
                parent_reduced_word_order=vp(Q(R,900),3),
                child_reduced_word_order=vp(Q(new_R,900),3))


if __name__=="__main__":
    print(json.dumps(dict(degree_controls=[degree_control(k) for k in (3,5,7,8)],
                          actual_original_word=original_word(),
                          synthetic=synthetic_ties(),real_bounds=real_constants(),
                          all_degrees_at_actual_position=all_degrees_one_word(),
                          consecutive_original_words=original_transition()),
                     indent=2,sort_keys=True))
