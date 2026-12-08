"""Exact controls for the shared-denominator integrals and reduced sum."""
from fractions import Fraction
from functools import reduce
from math import comb, gcd, lcm, prod
import json


def check(condition, message):
    if not condition:
        raise ValueError(message)


def v3(value):
    rational = Fraction(value)
    def order(n):
        if not n:
            raise ValueError("zero has infinite valuation")
        exponent = 0
        while n % 3 == 0:
            n //= 3
            exponent += 1
        return exponent
    return order(rational.numerator) - order(rational.denominator)


def polynomial_product(left, right):
    output = [0]*(len(left)+len(right)-1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            output[i+j] += a*b
    return output


def joint_integrals(k):
    factors = [[comb(k,i)*(-root)**(k-i) for i in range(k+1)] for root in (2,11,20)]
    coefficients = reduce(polynomial_product,factors,[1])
    A = coefficients[k]
    def rational_part(r):
        return -sum(coefficients[i]*(Fraction(r)**(i-k)-Fraction(2)**(i-k))/(i-k)
                    for i in range(3*k+1) if i!=k)
    B11, B20 = rational_part(11), rational_part(20)
    d = lcm(*range(1,2*k+1))
    check((d*B11).denominator==(d*B20).denominator==1,"primitive denominator clearing")
    floor_log = 0
    while 3**(floor_log+1)<=3*k+1:
        floor_log += 1
    s = 6*k+2-floor_log-v3(A)
    return A, B20/A, (B11-2*B20)/A, s


def modular_log(unit, precision):
    # For 3-adic principal units, 3^(-j)*(u^(3^j)-1) tends to log(u).
    modulus = 3**(2*precision)
    residue = unit.numerator*pow(unit.denominator,-1,modulus)%modulus
    return (pow(residue,3**precision,modulus)-1)%modulus//3**precision


def reduced_residue(q, modulus):
    return q.numerator*pow(q.denominator,-1,modulus)%modulus


def word_case(a, position, physical, alpha, beta, s):
    power = 3**a
    length = power-2
    J = 11*position+power//9
    period = 3**(2*a-2)
    threshold = length+1+a
    terms = [99*J*alpha,-1089*beta,50*period*alpha**2]
    termwise = lcm(*(z.denominator for z in terms))
    total = sum(terms)
    E = termwise*total
    check(E.denominator==1 and E>period*alpha.denominator**2,"positive height")
    N = min(3*a+1,s+2)
    if physical:
        check(0<=position<length,"physical word boundary")
        word = "3"*(length-position-1)+"9"+"3"*position
        n = int(word)
        m = n//3
        divisor = prod(map(int,word))*sum(map(int,word))
        check(divisor==3**(threshold+1) and (n%divisor==0)==(m%3**threshold==0),"full divisor")
        m_order = v3(m)
    else:
        check(position>=length,"formal exterior index")
        m_order = v3(200*10**position-11+(10**power-1)//9)
    if s+2>=3*a+1:
        check((v3(E)>=3*a+1)==(m_order>=3*a-1),"exact relaxed test at same position")
    return dict(a=a,length=length,position=position,physical=physical,K=threshold,
                m_or_formal_valuation=m_order,termwise_denominator=termwise,
                combined_denominator=total.denominator,E=int(E),v3_E=v3(E),guaranteed_if_passing=N)


def main():
    A, alpha, beta, s = joint_integrals(3)
    check((A,s)==(47574408,17),"named coefficient and precision")
    check(alpha==Fraction(45588411,19822670) and beta==Fraction(-919035909,317162720),"primitive fractions")
    M = 3**(s+1)
    for value,unit in [(alpha,Fraction(10)),(beta,Fraction(11,200))]:
        error = (modular_log(unit,s+1)-reduced_residue(value,M))%M
        check(error%3**s==0,"independent finite-log evaluation")
    rows = [word_case(3,15,True,alpha,beta,s),word_case(6,516,True,alpha,beta,s),
            word_case(3,6171,False,alpha,beta,s)]
    check([r["m_or_formal_valuation"] for r in rows]==[6,8,10],"original and formal controls")
    check(rows[-1]["v3_E"]==rows[-1]["guaranteed_if_passing"]==10,"attained guaranteed precision")
    check(540**4<3**23 and 3**13<12**6 and 3**2*10**3<21**3,"rate constants")
    check(15*47**2*25>28**3*36 and 2**102>4032*(3*4096+3),"large-degree bounds")
    check(135%(1*3*5*9)==0,"nonzero positive arithmetic control")
    print(json.dumps(dict(degree=3,A=A,alpha=str(alpha),beta=str(beta),s=s,
                          examples=rows,arithmetic_positive=135),indent=2,sort_keys=True))


if __name__=="__main__":
    main()
