"""Check four decimal arrangements which attain the gap-inequality packing limit."""
from itertools import combinations


def require(ok, message):
    if not ok:
        raise ArithmeticError(message)


def decimal_block(length, index, modulus):
    def repunit(k):
        return (pow(10, k, 9*modulus) - 1) // 9

    high = (7*repunit(length-index-1)*10+5) % modulus
    return (high*pow(10, index, modulus)+70*repunit(index-1)+5) % modulus


def main():
    points = [
        (1_000_100_071_681, 117_405_095_007),
        (1_035_103_598_139, 921_441_935_319),
        (1_865_186_509_183, 176_215_181_559),
        (1_905_190_530_001, 1_751_922_891_597),
    ]
    count = 0
    for L,i in points:
        require(1_000_100_000_000 <= L < 2_000_200_000_000 and L%2==1 and 3<=i<L, "domain")
        S=7*L-4
        d=25*S*7**3
        require(decimal_block(L,i,d)==0, "direct decimal divisibility")
        require((7*pow(10,L,9*d)-18*pow(10,i,9*d)-25)%(9*d)==0,"sparse form")
        t=3
        while t<100 and decimal_block(L,i,7**(t+1))==0:
            t+=1
        require(t<100, "needs deeper verification")
        print(L, i, "digit sum",S, "exact seven-adic depth",t,
              "first nonzero decimal remainder",decimal_block(L,i,7**(t+1)))
    for (L,i),(M,j) in combinations(points,2):
        require(L<M and 1000*min(i,j)<1000*M-846*L and
                1000*min(L-i,M-j)<1000*M-846*L,"gap inequalities")
        count+=1
    require(count==6, "point count")


if __name__ == "__main__":
    main()
