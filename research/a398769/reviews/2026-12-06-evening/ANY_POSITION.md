# A single nine at an arbitrary position

**6 December, 20:00 UK.** A nine in the leading position is excluded for every word length. The morning proof covers a nine in the units position. For a nine in any position, this review also excludes two infinite classes of lengths. The general interior case reaches a unique candidate position modulo a power of three. To finish, one must show that its least representative exceeds the last possible position, or that the remaining divisor fails at that same representative. [Morning proof and definitions](../2026-12-06/TERMINAL_NINE.md)

## The original divisibility test

Let $n$ have $L$ decimal digits, all threes except for one nine at position $s$ counted from the units digit. Set $m=n/3$, $w=L+2$, $v=v_3(w)$, $W=w/3^v$ and $K=L+1+v$. The digit product is $3^{L+1}$ and the sum is $3w$. Hence

$$
P(n)S(n)\mid n\quad\Longleftrightarrow\quad 3^K W\mid m,\qquad 9m=10^L+18\cdot10^s-1.
$$

A candidate must have odd $L$ because at even length its even digit sum $3(L+2)$ cannot divide the odd number $n$. Since $K\ge2$, the reduced digit sum requires $L\equiv7\bmod9$. The possible last digits of $m$ rule out $5\mid W$. We call lengths satisfying these three necessary conditions eligible. All subsequent position tests concern the same word.

## Leading nine, all lengths

Put $e=s=L-1$. Then $9m=28\cdot10^e-1$. Ten has order $3^t$ modulo $3^{t+2}$ because $v_3(10^j-1)=2+v_3(j)$ for $j>0$. Its powers exhaust the residues congruent to one modulo nine. Since $28\equiv1\bmod9$, the congruence $28\cdot10^e\equiv1\bmod3^{t+2}$ has a unique exponent class.

Choose $t=14$, since $3^{14}=4,782,969>10^6$. Fourteen lifts, testing the three children of each root, give a certificate that can also be verified by a single modular power.

$$
10^{1,558,464}\bmod43,046,721=29,210,275,\qquad28\cdot29,210,275\bmod43,046,721=1.
$$

The canonical exponent 1,558,464 exceeds 999,999 and the preceding representative is negative. Every $14\le L<10^6$ therefore fails the necessary condition $3^{14}\mid m$. For $1\le L<14$, the digit sum leaves only $L=7$, where $m=3,111,111=9\cdot345,679$ has valuation 2 and the required $K$ is 10.

For $L\ge10^6$, apply Bugeaud–Laurent, Corollary 2, to $10^e-1/28$. Both rational bases are principal 3-adic units. Valuations at 5 and 7 give multiplicative independence. The local parameters and degree are one, and both exponents $e,1$ are positive on this tail. Multiplication by 28 preserves the valuation. Choose $\log A_1=3,\log A_2=4$, bounding $\log10,\log28$ and $\log3$. The exact coefficient is $432/(\log3)^4$, with $b'=e/4+1/3<L$. Let $H(L)=\max(\log L+1,12)$. Using $1<\log3<6/5$ and $\log\log3<1/5$ gives $v_3(m)<972H(L)^2-2<L$. At one million $972H^2<248,832$, and the ratio of each branch of $H^2$ to $L$ decreases thereafter. The three intervals cover every positive length, including one million. [Primary theorem, printed page 5](https://irma.math.unistra.fr/~bugeaud/travaux/logpadicdef.pdf) · [Rational inequalities and monotonicity](../2026-12-05-evening/MOMENTS_AND_TERMINAL_BOUND.md)

## Lifting the actual interior position

For $t\ge2$, let $r_t(s)$ be the canonical length residue modulo $3^t$ for which $10^{r_t(s)}\equiv1-18\cdot10^s\bmod3^{t+2}$. The right side is one modulo nine, so the order argument gives existence and uniqueness. Put $F(r,s)=10^r+18\cdot10^s-1$, $r=r_t(s)$, and $E=F(r,s)/3^{t+2}\bmod3$. For each $h=0,1,2$,

$$
r_{t+1}(s+h3^{t-2})=r+3^t\big((h-E)\bmod3\big).
$$

Indeed $(10^{3^j}-1)/3^{j+2}\equiv1\bmod3$ for $j\ge0$ by cubing, starting at $j=0$. Shifting length by $k3^t$ and position by $h3^{t-2}$ changes the normalized error by $k+2h\bmod3$. Setting the new error to zero gives the formula, including $t=2$.

For distinct $s,s'$, the two right sides defining the roots differ with valuation $4+v_3(s-s')$. The powers of ten on the left differ with valuation $2+v_3(r_t(s)-r_t(s'))$ when the residues differ. Taking the minimum with the available precision on both sides and using $v_3(0)=\infty$ proves

$$
\min(t,v_3(r_t(s)-r_t(s')))=\min(t,2+v_3(s-s')).
$$

Consequently the image distinguishes every position class modulo $3^{t-2}$. It lies among lengths $7\bmod9$, since modulo 81 the right side is always $-17\equiv10^7$. Both sets have $3^{t-2}$ classes, so this is a bijection. For eligible $L$, write $\sigma_t(L)$ for the canonical inverse position. At $t=K$, the period $3^{K-2}$ exceeds $L$. A passing position exists at length $L$ exactly when $\sigma_K(L)<L$ and $W\mid m(L,\sigma_K(L))$. At a specified position $s$, equality $s=\sigma_K(L)$ is also required. Uniqueness alone supplies no lower bound on the representative.

## Where the two endpoint estimates stop

For $0<s<L$, set $d=L-s$. The morning estimate gives $v_3(m)<972(s+1)H(L)^2-2$. The identity $9m=(10^d+18)10^s-1$ yields a second estimate, with bases $10,1/(10^d+18)$ and positive exponents $s,1$. The denominator is one modulo nine, exceeds one, and is prime to 5. Taking the valuation at 5 first proves independence. The log heights $3,3(d+1)$ suffice because $10^d+18\le28\cdot10^{d-1}<\exp(3(d+1))$. Corollary 2 gives coefficient $324(d+1)/(\log3)^4$ and $b'=s/(3(d+1))+1/3<L$. Combining the estimates gives

$$
v_3(m)<972\min(s+1,d+1)H(L)^2-2.
$$

Whenever the right side is at most $K$, the word is excluded. Near the middle, that side grows on the order of $L(\log L)^2$, while $K=L+1+v_3(L+2)$.

For every fixed $t\ge2$ there are genuine interior positions passing $3^tW\mid m$. Take arbitrarily large $L=3^a-2$, with $a\ge2$. Then $W=1$, and $L$ is odd and congruent to 7 modulo nine. The central interval $[\lceil L/3\rceil,\lfloor2L/3\rfloor]$ eventually contains a representative of every position class modulo $3^{t-2}$, including $\sigma_t(L)$. The required $K$ grows with $a$. A constructed example at $L=241,s=84$ has $v_3(m)=5$, against $K=247$. Fixed precision thus leaves central positions even with the whole prime-to-three factor imposed.

## Two length classes excluded at every position

For eligible $W>1$, the denominator 18 is invertible modulo $W$. The same position must satisfy $10^s\equiv(1-10^L)/18\bmod W$. Projecting to two prime divisors already excludes whole lengths.

- If $11\mid L+2$, ten is minus one modulo 11 and $L$ is odd. The required residue $2/18\equiv5\bmod11$ lies outside the two powers $\{1,10\}$.
- If $37\mid L+2$, ten has order three modulo 37 and $L\equiv1\bmod3$. The required residue $-9/18\equiv18\bmod37$ lies outside $\{1,10,26\}$.

For example $L=97$ and $L=331$ respectively are eligible. Adding any multiple of $990$ to 97 or $3330$ to 331 preserves the respective hypotheses. The conclusions apply to every possible position of the single nine at each such length.

## Next assignment towards milestone two

Use the inverse position and the remaining divisor together. For $W>1$, seek a justified class of the remaining lengths where the target lies outside the subgroup of powers of ten modulo a divisor of $W$, or where its exponent class fails at the actual $\sigma_K(L)<L$. In particular, a prime dividing $10^j-1$ reduces this to powers modulo its actual order, and the length hypotheses must force the proposed mismatch. The explicit exceptions $11,37$ give controls for this route. Testing a few further primes alone would leave the unbounded complement.

For $W=1$, prioritize $L=3^a-2$ with $a\ge2$, because the fixed-depth construction survives both digit counts and the full $W$ test. Here

$$
100m=(200\cdot10^s-11)+(10^{3^a}-1)/9 .
$$

The last summand has valuation exactly $a$. Since $K>a$, a full pass forces $v_3(200\cdot10^s-11)=a$, with both terms then cancelling to depth $K$. The necessary congruence $10^s\equiv11/200\bmod3^a$ has a canonical root $\rho_a$ modulo $T=3^{a-2}$ because $11/200\equiv1\bmod9$. As $L=9T-2$, every actual candidate has $s=\rho_a+jT$ with $0\le j\le8$ and $s<L$. Two more trits reduce these alternatives to at most one. Write $U_a=(10^{3^a}-1)/3^{a+2}$. Cubing gives $U_{a+1}=U_a+3^{a+2}U_a^2+3^{2a+3}U_a^3$, with $U_0=1$, hence $U_a\equiv1\bmod9$. Since $K\ge a+2$, the necessary congruence is $200\cdot10^s\equiv11-3^a\bmod3^{a+2}$. Its exponent period is $3^a=L+2$. In $[0,L)$ it has at most one candidate. Derive how this explicit candidate lifts as $a$ increases and seek a uniform failure of the subsequent cancellation by depth $K$, preserving the strict positional endpoints. If the recurrence gives only another unique representative, identify the missing bound on its size before recommending further computation.

This provides a specific proof question on actual central positions with a bounded number of alternatives per exponent. The unrestricted many-nine problem adds a variable set of positions, and the separate {5,7} route still needs an actual fourteen-digit block selector and its complementary sum family. The reviewed PR #36 partial result retains its separate scope. Under the five-milestone rubric, one milestone is earned (20%). General {3,9} coverage through 75 digits and the earlier whole-length endpoint 1,000,002,000,000 inclusive retain their prior scope.
