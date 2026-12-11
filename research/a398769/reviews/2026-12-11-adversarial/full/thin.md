# A sparse mixed case at all powers of three

**Claim.** For every integer \(a\ge1\), a counterexample of length \(L=3^a\) cannot have exactly one occurrence from \(\{3,9\}\). The other digits may initially be any mix of fives and sevens.

Let \(e\) be the unique 3 or 9, and \(b\) the number of fives. At least four fives force the suffix 9375 by the successive odd-digit conditions modulo powers of five. That ending contains both a 3 and a 9, so \(b\le3\). The digit product is divisible by three, so \(3\mid n\) and \(3\mid S\) for the digit sum \(S\). Thus \(9\mid n\) by the product-times-sum condition, and \(9\mid S\). But
\[
 S=7L-2b+e-7,
\]
so reduction modulo three gives \(b\equiv1\pmod3\). There is exactly one five, necessarily the units digit. At \(a=1\) the sum is 15 or 21 and neither is divisible by nine. For \(a\ge2\) the condition \(9\mid S\) forces \(e=9\) and \(S=7L\).

Place the nine at position \(j\), counting from zero on the right. Put \(R_L=(10^L-1)/9\). Then
\[
 n=7R_L+2(10^j-1),\qquad 0<j<L.
\]
Divisibility by seven forces \(6\mid j\) because ten has order six modulo seven. For any integer \(x\ge1\),
\[
 10^x-1\equiv 9x\pmod{3^{4+v_3(x)}}.
\]
Indeed each binomial term of index \(u\ge2\) in \((1+9)^x\) has valuation at least \(2u+v_3(x)-v_3(u)\ge4+v_3(x)\), by writing \(\binom{x}{u}=x\binom{x-1}{u-1}/u\).

Now \(v_3(R_L)=a\) and \(3^{a+2}\mid n\). For cancellation the other summand must have the same valuation, so \(2+v_3(j)=a\). The sharper congruence just proved gives
\[
 7L+18j\equiv0\pmod{3^{a+2}}.
\]
Divide by nine. Since \(2(L/9)+7(L/9)=L\), the unique class is \(j\equiv L/9\pmod{3^a}\). The actual position must be \(L/9\), which is odd. This contradicts \(6\mid j\).

This result uses the complete physical position constraint. It leaves other lengths and words with more occurrences of 3 or 9 untouched.
