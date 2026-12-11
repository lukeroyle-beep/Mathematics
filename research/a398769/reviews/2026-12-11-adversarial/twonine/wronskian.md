# A Wronskian alternative for the pair count

This is a proposed independent derivation of the coefficient bound in the interpolation argument. It gives a fourth-power logarithmic count for the two pair problems. It does not provide a largest length. The discussion assumes the notation and the determinant and interpolation steps of the companion subpower note.

## 1. A rational Wronskian

Write $p=3$ or $7$, $\ell=\log_p B$ for the $p$-adic logarithm, $\beta=v_p(\ell)$, and $q=u/(1+u)$. Here $u$ and $1+u$ are $p$-integral, $1+u$ is a unit and $v_p(q)=v_p(u)\in\{0,1\}$. In particular $q\ne0$ and $1-q$ is a unit.

Use the monomials $X^aY^b$ for $a+b\le m$, with $N=(m+1)(m+2)/2$, $E=N(N-1)/2$, $n_b=m-b+1$ and $J=\sum_{b=0}^m b n_b$. Work with two formal indeterminates $X,Y$ over $\mathbf Q_p(T)$ and the derivation

$$
\delta T=T,\qquad \delta X=1,\qquad
\delta Y=\frac{-qT}{1-qT}.
$$

Let $W$ have rows indexed by $0\le r<N$ and columns indexed by the monomials, with entries $\delta^r(X^aY^b)$. Write $w=\det W$. A translation of either $X$ or $Y$ by a constant commutes with $\delta$ and acts on the columns by a triangular matrix with diagonal ones in degree order. Thus $w$ is independent of both indeterminates. Moreover

$$
A(T)=(1-qT)^E w(T)
$$

is a polynomial of degree at most $E$ with $p$-integral coefficients. Indeed, row $r$ has denominator $(1-qT)^r$ and numerators of degree at most $r$ in $T$ with coefficients integral polynomials in $X,Y$. The assertion follows inductively by applying the displayed derivation.

## 2. A nonzero coefficient of controlled valuation

Expand formally about $T=0$, setting $Y=\log(1-qT)$ and retaining the symbol $X$ with $\delta X=1$. This substitution respects the derivation. Every column with index $(a,b)$ starts in degree at least $b$ in $T$. Its coefficient there in row $r$ equals

$$
(-q)^b (b+\partial_X)^r X^a.
$$

Since $w$ is independent of $X$, set $X=0$ after differentiating. Up to sign,

$$
[T^J]A(T)=(-q)^J
\prod_{b=0}^m \prod_{a=0}^{n_b-1} a!
\prod_{0\le b<c\le m}(c-b)^{n_bn_c}.
$$

Indeed the determinant remaining after taking out $(-q)^J$ has entries $(d/dz)^a z^r$ at $z=b$. For a direct verification, change the basis of monic row polynomials from powers $z^r$ to
$\prod_{c<b}(z-c)^{n_c}(z-b)^a$ in increasing order of $b$, then $a$. These polynomials have consecutive degrees. The matrix becomes triangular, with diagonal $a!\prod_{c<b}(b-c)^{n_c}$. This also shows that the displayed coefficient is nonzero. Denote its valuation by $V$. Then

$$
V\ \le\ Jv_p(u)+\frac{Nm}{p-1}
+(m+1)^2\frac{m(m+1)}{2(p-1)}
=O(m^4).
$$

Here $\sum_{b<c}v_p(c-b)=\sum_{c=1}^m v_p(c!)$ and $v_p(c!)\le c/(p-1)$.

## 3. Transfer to the coefficient matrix

Changing the centre of an integral polynomial between 0 and 1 is an invertible integral triangular operation. Hence some $j\le E$ satisfies $v_p(A^{(j)}(1))\le V+v_p(E!)$. By the product rule, the integrality of derivatives of $(1-qT)^E$ at 1 and the identity $T^r(d/dT)^r=\delta(\delta-1)\cdots(\delta-r+1)$ on rational functions of $T$, some $s\le E$ satisfies

$$
v_p((\delta^s w)(1))\le V+v_p(E!).
$$

At $T=1$, use the formal parametrisation $T=\exp z$, $X=z$, $Y=g_u(z)=\log(1-u(\exp z-1))$. This respects $\delta=d/dz$, with $X=Y=0$ at $z=0$. Differentiating a determinant $s$ times gives an integer linear combination of determinants of derivative rows of orders $r+j_r$ with $\sum_r j_r=s$. At least one has valuation at most $V+v_p(E!)$. Its row orders have sum $E+s\le2E$ and are individually at most $r_0=N-1+E$. They are distinct since this determinant is nonzero.

For the actual coefficient matrix of the functions $x^a(g_u(\ell x)/\ell)^b$, scale each derivative row of order $d$ by $\ell^d/d!$ and each column by $\ell^{-a-b}$. The corresponding minor has valuation at most

$$
C=V+v_p(E!)+2\beta E.
$$

All entries are $p$-integral by the coefficient argument in the companion note. Its adjugate and interpolation steps therefore apply with

$$
M=\max\{2,r_0+1,2(C+\beta m+1)\}=O(m^4).
$$

No bound proportional to $N r_0$ is needed because the row orders of this particular minor sum to at most $2E$.

## 4. Counts and precision

Write $H=\lfloor\log_p X_{\max}\rfloor$ for the size parameter of the companion note and take $m=H+1$. With $A_0=m(m+1)(m+2)/3$, let $D$ be the smallest nonnegative integer with $p^{DE}>N!X_{\max}^{A_0}$. Since $A_0/E=8/(3(m+3))$ and $\log_p(N!)/E$ is bounded, $D=O(1)$. The precision threshold $\beta+\max\{DE,C+1+(M-1)H\}$ is $O((1+\log X_{\max})^5)$. At that precision there are $O((1+\log X_{\max})^4)$ pairs per group, uniformly in the target.

For the varying precision $K=L-2$ in the two-five case, all $L\ge\sqrt{X_{\max}}$ meet the threshold for sufficiently large $X_{\max}$ since an exponential dominates a fixed polynomial in $H$. Apply the fixed threshold to the entire upper range, then repeat below $\sqrt{X_{\max}}$. The fourth powers of the logarithms form a geometric sum, and the bounded initial range contributes a constant. The result is $O((1+\log X_{\max})^4)$ pairs in total. An effective starting point follows by bounding the displayed threshold by a polynomial in $H+1$ and comparing successive ratios with $\sqrt p$. This is a count, with no inference that the last pair lies in a known interval.
