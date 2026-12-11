"""Exact auxiliary checks for gap-count.md, Python 3.8+. These verify arithmetic,
not the cited theorem, its applicability, or the analytic proof as a whole."""
from fractions import Fraction as Q
from math import factorial


def require(ok, claim):
    if not ok:
        raise ArithmeticError(claim)


def exp_partial(x, stop):
    return sum(x**k / factorial(k) for k in range(stop + 1))


def main():
    c = Q(84, 100)
    h = c + Q(1, 2)
    require(7**32 > 10**27, "lower bound for log10(7)")
    require((Q(27, 32) - c) * 1000 == Q(15, 4), "slope difference")
    require(10**15 > (61 * 49)**4, "factor in gap estimate")
    require(pow(10, 6, 49) == 8 and all(pow(10, j, 7) != 1 for j in (1, 2, 3)), "order seed")
    require(h**3 > 2, "three intervals of one colour")
    require(2/h < Q(3, 2) and 2/h**2 < Q(112, 100), "local extrema")
    require(Q(112, 100) < h and 2*c > Q(3, 2), "first case")
    require(2*h - Q(3, 2) >= Q(118, 100) and h * Q(118, 100) > Q(3, 2), "middle case")
    require(2*c*h > 2 and 2*h*h > Q(7, 2), "last contradictions")
    for k in range(4):
        a, b = Q(k, 4), Q(k+1, 4)
        # Evaluate the affine lower bound at both endpoints for c2 in [0,1]
        for c2 in (0, 1):
            total = (1 + max(0, 1-b-Q(1, 100)) + c2*(1+a)
                     + (1-c2)*(Q(99, 100)+max(0, a-Q(1, 100))) + c)
            require(total >= Q(356, 100), "sum of normalized exponents")
    require(exp_partial(Q(121, 25), 12) > 126, "ln 126")
    require(exp_partial(Q(3), 5) > 18, "ln 18")
    limit = 10**5 * 2**6 * 3**10 * 49 * Q(121, 25)
    require(limit == 89_625_989_376_000 and h**11 > Q(21_001,1000), "interval constants")
    bound = 4 * 11 * limit + 10**6
    require(bound == 3_943_543_533_544_000 and bound < 4*10**15, "global bound")
    print("All arithmetic checks passed. Strict upper bound:", bound)


if __name__ == "__main__":
    main()
