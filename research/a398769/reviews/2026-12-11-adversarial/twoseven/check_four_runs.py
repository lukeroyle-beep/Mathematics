"""Exact arithmetic checks and small illustrations for four-runs.md.
Does not verify the cited theorems, their applicability or the proof itself."""
from fractions import Fraction as Q
from itertools import product
from math import comb, factorial, prod


def require(ok, message):
    if not ok:
        raise ArithmeticError(message)


def exp_partial(t, stop):
    return sum(Q(t**k, factorial(k)) for k in range(stop + 1))


def main():
    alphabet = (3, 5, 7, 9)
    suffixes = [0]
    for depth, expected in enumerate((5, 75, 375, 9375, 59375, 359375,
                                       3359375, 93359375, None), 1):
        suffixes = [u + c*10**(depth-1) for u in suffixes for c in alphabet
                    if (u + c*10**(depth-1)) % 5**depth == 0]
        require(suffixes == ([] if expected is None else [expected]), "suffix")
    require(3**9 > 10**4, "large prime power")
    require(4*(80-8) == Q(2, 5)*80*9, "prime power comparison")
    patterns = count = 0
    for r in range(1, 5):
        q = r + 1
        require(q*Q(986, 1000) + Q(19, 100) >= Q(51, 50)*q, "weights")
        for digits in product(alphabet, repeat=r):
            if any(a == b for a, b in zip(digits, digits[1:])):
                continue
            patterns += 1
            coefficients = ([-digits[0]] + [a-b for a, b in zip(digits, digits[1:])]
                            + [digits[-1]])
            for runs in product((1, 2, 3), repeat=r):
                n = int("".join(str(d)*k for d,k in reversed(list(zip(digits,runs)))))
                terms = [c*10**sum(runs[:j]) for j,c in enumerate(coefficients)]
                require(sum(terms) == 9*n, "run expansion")
                require(all(abs(sum(terms[:i])) < abs(t)
                            for i, t in enumerate(terms)), "strict dominance")
                count += 1
    require(patterns == 160, "pattern count")
    require(exp_partial(4, 8) > 30 and exp_partial(8, 12) > 1530, "logarithms")
    require(exp_partial(2, 5)>7 and exp_partial(3, 5)>10, "log limits")
    require(10**5*2**10*5**10*51**2*8 < 3*10**19, "number of intervals")
    require(24*7*3**2 == 1512 and 2+1512*32**2 < 10**8, "valuation bound")
    require(prod(comb(s,2) for s in range(2,6)) == 180, "box bound")
    bound = 160*10**40 + 2*160*100**3*3*10**19*20500**4*180
    require(bound < 10**48, "full count")
    print("All arithmetic checks passed.", count, "short run expansions tested.")
    print("Upper bound:", bound)


if __name__ == '__main__':
    main()
