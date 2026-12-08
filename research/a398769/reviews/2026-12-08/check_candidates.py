"""Named exact controls, with no iteration over research exponents."""
import json
from fractions import Fraction
from math import comb, lcm, prod


def require(condition, message):
    if not condition:
        raise ValueError(message)


def valuation(integer):
    if integer == 0:
        raise ValueError("zero valuation is infinite")
    count = 0
    while integer % 3 == 0:
        integer //= 3
        count += 1
    return count


def root(precision, multiplier, target):
    result = 0
    for j in range(3, precision + 1):
        modulus = 3**j
        siblings = [result + k*3**(j-3) for k in range(3)]
        hits = [s for s in siblings if (multiplier*pow(10,s,modulus)-target) % modulus == 0]
        require(len(hits)==1, "unique exponent lift")
        result = hits[0]
    return result


def continued_fraction_positions(s, length):
    u, v = s, length
    h0, h1, k0, k1 = 0, 1, 1, 0
    while v:
        coefficient, r = divmod(u, v)
        u, v = v, r
        h0, h1 = h1, coefficient*h1+h0
        k0, k1 = k1, coefficient*k1+k0
        if 0 < h1 < k1:
            yield h1, k1


def named_candidate():
    a = 27
    A = 3**a
    length = A-2
    s = root(a+2,200,11-A)
    K = length+1+a
    J = 11*s+A//9
    bound = A//9+11*(A-3)
    fixed = root(32,200**11,11**11)
    candidates = list(continued_fraction_positions(s,length))
    choices = [(432*q**3*3**valuation(q)*(abs(q*s-p*length)+p+1),p,q) for p,q in candidates]
    minimum, p, q = min(choices)
    M = 3**32
    residue = (pow(10,length,M)+18*pow(10,s,M)-1)%M
    require((s,J)==(4887975228906,54615016127409), "canonical physical position")
    require(len(choices)==28 and minimum==7431619874097024 and (p,q)==(1,2), "convergent certificate")
    require(minimum>K+2 and bound<3**30 and fixed<=bound and fixed%11!=J%11, "two independent filters")
    require(valuation(residue)==31 and K==7625597485013, "same-position full divisor failure")
    return dict(a=a,L=length,s=s,K=K,J=J,physical_index_max=bound,fixed_representative=fixed,
                residues_mod_11=[fixed%11,J%11],interior_convergents=len(choices),minimum=minimum,
                minimizing_fraction=[p,q],F_mod_3_to_32=residue,m_valuation=valuation(residue)-2)


def quadratic_tail():
    # Lift an unrestricted position to sufficient precision for a positive control.
    a = 3
    A = 3**a
    x = (10**A-1)//9
    model_s = root(3*a+1,200,11-x)
    P = 3**(2*a-2)
    modulus = 3**a
    eta = root(3*a,200**11,11**11)
    lam = ((10**A-1)//(9*A)) % modulus
    C = (50*lam*pow(11,-1,modulus)) % modulus
    cases = []
    for s in (model_s,model_s+3**(3*a-3)):
        J = 11*s+A//9
        require((eta-J)%P==0, "divisible tail")
        tail = ((eta-J)//P)%modulus
        error = valuation(200*10**s-11+x)
        require((tail-C)%3**(a-1)==0 and error>=3*a-1,"first tail block")
        require((tail==(C+3**(a-1))%modulus)==(error>=3*a),"next trit")
        cases.append(dict(s=s,physical=(s<A-2),error_valuation=error,tail=tail))
    require(cases[0]['error_valuation']>=3*a and cases[1]['error_valuation']==3*a-1, "strict change")
    return dict(a=a,C=C,cases=cases)


def rational_form(k):
    # Expand (t-1)^k (10-t)^k, then integrate each non-logarithmic power.
    coeff = [0]*(2*k+1)
    for i in range(k+1):
        for j in range(k+1):
            coeff[i+j] += comb(k,i)*(-1)**(k-i)*comb(k,j)*(-1)**j*10**(k-j)
    A = coeff[k]
    B = -sum(c*(Fraction(10)**(i-k)-1)/(i-k) for i,c in enumerate(coeff) if i!=k)
    den = lcm(*range(1,k+1))
    require((den*B).denominator==1 and A==sum(comb(k,j)**2*10**j for j in range(k+1)),"integral coefficients")
    return A,B,den


def main():
    forms = []
    for k in (0,1,2,6,7):
        A,B,d = rational_form(k)
        Ap,Bp,_ = rational_form(k+1)
        require(Bp*A>B*Ap and d<=4**k and d*A<=72**k, "height and consecutive independence")
        # The scaled repunit approximates log(10) to precision at least 4*k+4.
        t = 4*k+4
        M = 3**(2*t)
        scaled_log = ((pow(10,3**t,M)-1)%M)//3**t
        D = d*B
        residue = (d*A*scaled_log-int(D))%3**(4*k+2)
        loss = 0
        while 3**(loss+1)<=2*k+1:
            loss += 1
        require(residue%3**(4*k+2-loss)==0,"3-adic integral bound")
        forms.append(dict(k=k,A=A,B=str(B),lcm=d,lower_bound=4*k+2-loss))
    require(9**10>3*8**10 and 1587600*5003<3**25,"explicit gap constants")
    word = "3"*9 + "9" + "3"*15
    n = int(word)
    D = prod(map(int,word))*sum(map(int,word))
    require(len(word)==25 and valuation(n//3)==6 and n%D and valuation(D)==30,"literal 25-digit word")
    require(135%(1*3*5*9)==0,"positive arithmetic control with one")
    print(json.dumps(dict(canonical=named_candidate(),tail=quadratic_tail(),rational_forms=forms,
                          literal_word=word,arithmetic_positive=135),indent=2,sort_keys=True))


if __name__ == "__main__":
    main()
