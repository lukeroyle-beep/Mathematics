# What the fixed-prefix result leaves unresolved

This is a candidate ordinary argument for independent review, conditional on the
retained definition of kappa and its exact precision in INDIVIDUAL.md. It is not
a Lean theorem, a new actual candidate, an exclusion, or a carry-deadline proof.

The finite fixed-prefix experiment suggests a stronger way to state the
information loss: even a prefix whose precision grows with a can leave enough
free ternary digits to match the fixed seven-adic root. This observation must
not be confused with the actual full-precision representative.

Let a=31+6u with a>=37, D=3^(a-8), L=(3^a+4)/7, and choose an integer
2<=p<=a-16. Put P0=3^p and let r be the unique odd representative of kappa
modulo P0 in [0,2P0). Since kappa=6 modulo9, r=15 modulo18 and r>=3.
For each integer k from0 through467 there is a t in [0,2401) for which

    b=r+2P0*t,       s=b+2D*k

satisfies all of the following:

    3<=b<2D, 3<=s<L, s=3 modulo6,
    s=kappa modulo3^p,
    25*3^(p+2)*7^5 divides the original decimal n(L,s).

Proof. Write r=3+6h_r and d=D/3. The unique depth-five root class is

    h_r+3^(p-1)*t+d*k=e modulo2401,

where e is defined by the exact phase map. Because3 is a unit modulo2401,
there is exactly one t in the indicated range. It forces7^5|F(L,s), hence
7^5|n. Also r<2P0 gives b<2P0*2401. The precision condition gives
D/P0>=3^8=6561>2401, so b<2D. Consequently
s<2D*(k+1)<=936D<L, the last inequality following from6561>7*936.
The odd prefix is at least3, and adding multiples of6 preserves s=3 modulo6.
Since p<=a-16<a-8, both added terms are divisible by3^p, establishing the prefix.

For the ternary factor, use C=(7theta-25)/18 and C_L=(7*10^L-25)/18.
The retained logarithm isometry gives v3(10^s-C)>=p+2, while
v3(C_L-C)=a. Thus v3(C_L-10^s)>=p+2; multiplying by18 shows
v3(F)>=p+4 and therefore3^(p+2)|n. The word ends in75 because s>=3,
so25|n. These three factors are pairwise coprime, proving the stated divisor.

At the upper allowed precision p=a-16, the partial sum factor is3^(a-14).
There are still14 ternary digits missing from the full sum condition. Eight
of those lie between the hypothetical predecessor prefix and the actual
predecessor precision a-8; the increment then carries six further digits.
The proof gives no control over these missing digits.

Neither gcd(L,s)=1 nor the actual identity s=s_a is asserted. The borderline
increment468 is outside this statement; its actual range switch remains in
INCREMENT_BOUNDARY.md. The seven-adic exponent remains fixed at5, far below
the required L-2. The inclusive equality case is retained. No original full
witness or consecutive exclusion bound follows.

The next useful question is therefore whether an argument involving the full
remaining ternary digits, coprimality, or a global valuation estimate can force
an early seven-adic mismatch at the same actual position. Repeating a fixed
prefix or increasing it by a constant does not address that missing step.
