"""Arithmetic certificates for the 6 December evening proof. Run under Python 3."""
import json
from math import prod


def require(condition, message):
    if not condition:
        raise ValueError(message)


def roots(multiplier, offset, depth):
    """Solve multiplier * 10**r + offset == 0 modulo 3**(t+2)."""
    exponent = 0
    rows = []
    for t in range(1, depth + 1):
        modulus = 3**(t+2)
        candidates = [exponent + digit * 3**(t-1) for digit in range(3)]
        hits = [x for x in candidates if (multiplier * pow(10, x, modulus) + offset) % modulus == 0]
        require(len(hits) == 1, 'expected a unique lift')
        exponent = hits[0]
        rows.append(exponent)
    return rows


def actual_word(length, position):
    n = int('3'*(length-position-1) + '9' + '3'*position)
    m = n // 3
    digits = [int(c) for c in str(n)]
    w = length+2
    v = 0
    while w % 3 == 0:
        w //= 3
        v += 1
    threshold = length+1+v
    require(9*m == 10**length + 18*10**position - 1, 'same-position numerator')
    require(prod(digits)*sum(digits) == 3**(threshold+1)*w, 'full divisor')
    require((n % (prod(digits)*sum(digits)) == 0) == (m % (3**threshold*w) == 0), 'equivalence')
    val = 0
    while m % 3 == 0:
        m //= 3
        val += 1
    return dict(length=length, position=position, K=threshold, W=w, valuation=val)


leading = roots(28,-1,14)
e = leading[-1]
require(e == 1558464 and e-3**14 < 0 and e > 999999, 'leading certificate interval')
require(pow(10,e,3**16) == 29210275 and 28*29210275 % 3**16 == 1, 'verification')
small = actual_word(7,6)
require(small['valuation']==2 and small['K']==10, 'small leading case')
# Three children of one chosen interior class exercise all possible corrections.
t = 4
s = 1
r = roots(1,18*10**s-1,t)[-1]
E = ((pow(10,r,3**(t+3))+18*pow(10,s,3**(t+3))-1) % 3**(t+3)) // 3**(t+2)
children = []
for h in range(3):
    child_s = s+h*3**(t-2)
    child_r = roots(1,18*10**child_s-1,t+1)[-1]
    require(child_r == r+3**t*((h-E)%3),'coupled lift')
    children.append([child_s,child_r])
# Positive fixed-depth control with W=1, derived by a single inverse exponent.
L = 3**5-2
M = 3**(t+2)
mod_s = 3**(t-2)
target = ((1-pow(10,L,M)) % M)//9 * pow(2,-1,3**t) % 3**t
# target=(1-10**L)/18 modulo 3**t. Find its exponent with the short lift.
root_s = roots(1,-target,t-2)[-1]
low = (L+2)//3
s_mid = low + (root_s-low) % mod_s
control = actual_word(L,s_mid)
require(s_mid<=2*L//3 and control['W']==1 and t<=control['valuation']<control['K'],'central partial control')
require(135%(1*3*5*(1+3+5))==0,'positive arithmetic control')
negative=357937935933375
digits=[int(c) for c in str(negative)]
require(negative%prod(digits)==negative%sum(digits)==0 and negative%(prod(digits)*sum(digits))!=0,'overlap control')
print(json.dumps(dict(leading_roots=leading, leading_congruence=[e,3**16,29210275], small=small,
                      parent=[s,r],carry=E,children=children,central_control=control,
                      arithmetic_controls=[135,negative]),indent=2,sort_keys=True))
