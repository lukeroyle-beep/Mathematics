# Exact admissibility boundary for the actual increment

This is an elementary audit of the range calculation in
[ONE_STEP.md](../five-seven/power-three-carry/ONE_STEP.md), not an exclusion
theorem. The existing finite checks already test K in {467,468}; the point here
is to state the exact switch and its unattainable equality case.

Let a=31+6u with u>=1, b=a-6, D=3^(a-8), and let s_b be the least nonnegative
odd representative of the fixed three-adic kappa modulo D, as in ONE_STEP.md.
Since kappa=6 modulo9 and9 dividesD, oddness gives s_b=15 modulo18;
in particular s_b=3 modulo6 and3<=s_b<=2D-3. For the actual independently reconstructed
increment k, s_a=s_b+2Dk with 0<=k<=728. Set

```
L=(6561D+4)/7,
K=floor((L-1-s_b)/(2D)),
T=(9D-3)/7.
```

Then T is an integer with T=6 modulo18, and

```
K=468  iff s_b<T  iff s_b<=T-9,
K=467  iff s_b>T  iff s_b>=T+9.
```

In particular, s_b=T cannot occur. Every actual increment k<=467 is inside the
word; k>=469 is outside; k=468 is inside exactly in the first interval. These
claims classify the actual k after it is reconstructed. They do not license
choosing an arbitrary k as a representative of kappa.

## Proof

Because a-8=23+6u, D=5 modulo7. Therefore9D-3 is divisible by7. Since D is odd and divisible by9, D=9 modulo18 and9D-3=6 modulo18.
Multiplication by the inverse of7 modulo18 gives T=6 modulo18. Together
with s_b=15 modulo18 this gives s_b-T=9 modulo18. Equality is impossible
and the distance is at least9. This does not assert that either endpoint
T-9 or T+9 is attained by the fixed-kappa sequence.

Write the numerator of K as N=6561D-3-7s_b over denominator14D. The range of
s_b gives

```
N-467*(14D)=23D-3-7s_b >=9D+18>0,
N-469*(14D)=-5D-3-7s_b <0.
```

Consequently K is467 or468. Moreover,

```
N-468*(14D)=9D-3-7s_b=7*(T-s_b),
```

which proves the switch. The position condition is s_a<L iff k<=K; its lower
bound is automatic since s_b>=3 and k>=0. At the sole borderline increment,

```
L-(s_b+2D*468)=T-s_b+1.
```

Thus an inside k=468 position is at least ten places below L, while an outside
one is at least eight places above L. No endpoint is silently discarded.

## What this does not prove

The range calculation contains no seven-adic information about j5 or its later
carries. It therefore supplies no implication j5!=k. The first missing step
is still a relation between the actual fixed-kappa increment and that root at
the same position, or a proof that a later carry is nonzero by index L-3.
A first nonzero carry at L-2 remains too late: valuation equality qualifies.

No new numerical batch or new pruning rule is introduced. The original PS|n
predicate, full225*S*7^(L-2) divisor of F=9n, whole-length endpoint and universal
proof obligations remain unchanged. This audit narrows the form of any future
boundary case analysis; it does not justify extending the present scan.
