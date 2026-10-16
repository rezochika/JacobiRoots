# Supplement S1 - independent small-order formulation audit

Supplement S1 checks the certificate formulas in Section 5 of the companion
report (T. Vashakmadze and R. Chikashua, Orthogonal-polynomial methods for
boundary-value problems and secular equations) on a small grid of Gauss-Jacobi
problems. Equation, section and table numbers below are those of that report.
The formulas are (30)-(32), (37)-(42), (46), (51)-(55) and (56)-(59); (33) is
used only to polish the untrusted candidates. Each formula is implemented a
second time from its printed form. Every certificate is then tested against
references built in other ways.

## Files

| File | Purpose |
| --- | --- |
| `audit_formulation.py` | The audit, using SymPy and mpmath. It writes the witnesses and exits non-zero on any failure. |
| `replay_formulation_witnesses.py` | The replay checker, using only the Python standard library (`fractions`, `gzip`, `json`, `math.isqrt`, `math.comb`, `hashlib`, plus `os`, `sys` and `time`). It has no SymPy and no mpmath. |
| `formulation_witnesses.json.gz` | Every exact datum needed to replay the checks. Rationals are stored as `"p/q"` strings in lowest terms and integers as decimal strings. |
| `SHA256SUMS` | The checksum manifest for the three files above. |

## Grid

- Orders: n in {2, 3, 5, 8}.
- Parameter pairs (alpha, beta): (0,0), (-1/2,-1/2), (1/2,1/2), (3,1), (0,6),
  (7/3,-1/4), (-99/100,1/2), (7/10,-1/2), (-1/2,7/10), (-3/4,-1/4),
  (1/3,-1/3) and (20,0).
- Total: 48 parameter-order cases and 216 nodes. Index 0 is the largest zero.

## What is checked

1. **Monic identities (48).** P_n^(alpha,beta) is built from its finite
   generalized-binomial expansion (DLMF 18.5.8):
   sum_s C(n+alpha, n-s) C(n+beta, s) ((x-1)/2)^s ((x+1)/2)^(n-s).
   It is computed in exact rationals and normalized to monic. It is then
   compared coefficient by coefficient with the monic recurrence (32), using
   the coefficients (30), or (31) when alpha = beta. As a side check, (30)
   evaluated at alpha = beta matches (31) exactly (12 cases).
2. **Reference brackets.** SymPy `Poly.intervals` isolates the real roots of
   the exact rational q_n. This gives n disjoint, decreasingly ordered
   rational brackets.
   - The specification only requires eps <= 10^-90.
   - The audit uses eps = 10^-200, so the widest bracket is 9.999e-201.
   - The reason for the smaller eps is explained under "Why eps = 10^-200".
3. **Reference endpoint counts (432).** The audit uses exact Sturm sign-variation
   counts, skipping zeros. Before counting, it checks that q_n is square-free
   (gcd(q_n, q_n') = 1) and that the Sturm sequence starts from a positive
   multiple of q_n. Let N(t) be the number of zeros strictly above t,
   and N(t) + [q_n(t) = 0] the number of zeros at or above t. For the bracket
   [lo, hi] of node k, the audit checks N(hi) = k and N(lo) + [q_n(lo) = 0] = k + 1.
   Together these prove that the bracket contains exactly the k-th zero. This
   also covers the degenerate brackets that SymPy returns for rational zeros.
4. **Residual certificates (216 containments, 48 disjointness/order checks).**
   - Untrusted candidates come from `mpmath.eigsy` at 100 digits, polished by
     two Newton steps on (33).
   - The vector comes from the eigenvector recurrence (38) at 100 digits.
   - Both are converted to dyadics with B = 256 (S = 2^256):
     M = trunc(S x), c = M/S and V_i = trunc(S p_i), with V_0 = S checked.
   - The integer bounds (40) are floor/ceil for S a_i. For S b_i they use isqrt
     and the exactness rule: U_i = L_i only if S^2 num/den is an integer and
     L_i^2 = z_i.
   - The residual row (41) uses sign-aware interval products.
   - rho = (isqrt(S_r) + 1) / (S isqrt(S_v)), as in (42).
   - Every reference bracket lies inside [c - rho, c + rho].
   - The 48 sets of residual intervals are pairwise disjoint and correctly
     ordered.
5. **Node rounding at d = 30 (216).** The rounding rule is (46): round half
   away from zero. The decision taken from the endpoints of the residual
   interval agrees with the decision taken from the reference bracket.
   - If an interval crosses exactly one midpoint, an exact Sturm count at that
     midpoint decides. An exact zero at the midpoint rounds away from zero.
   - At d = 30 every node was decided by its endpoints (0 midpoint resolutions).
6. **Normalized weights w_j/mu0 (216 + 216).**
   - The reference interval integrates the cardinal polynomial of node j
     against the exact normalized moments
     m_r = sum_i C(r,i) 2^i (-1)^(r-i) (beta+1)_i / (alpha+beta+2)_i.
     This uses exact rational interval arithmetic over the reference brackets.
   - Each reference interval lies inside (a) the product enclosure (51)-(55)
     and (b) the selected-eigenvector enclosure (56)-(59).
   - (a) is evaluated in exact rational interval arithmetic from the residual
     intervals, with K_n/mu0 = (2n+s+1) prod_{i=1..n} b_i^2 including b_n^2,
     the gaps (53), and the endpoint bounds (54). The (54) bounds were never
     the active lower bound.
   - (b) uses eta^- = S/(isqrt(S_v)+1), eta^+ = S/isqrt(S_v) and
     sigma = rho/delta. Here delta is the distance from c_k to the nearest other
     residual interval. delta > rho and sigma < eta^- are required.
7. **Moments (432).** For r = 0..2n-1, the interval rule sum_j W_j X_j^r
   encloses the exact normalized moment m_r. Here W_j is the reference weight
   interval and X_j the reference bracket.
8. **Exact examples.**
   - P_2^(7/10,-1/2) = (3/200)(4x-1)(28x+23), as in (47).
   - Its zero 1/4 is the index-0 zero. The residual interval at B = 256 is
     centered exactly at 1/4, so its endpoints round to 0.2 and 0.3 at d = 1.
     The crossed midpoint 1/4 is resolved by the exact zero test and count,
     giving 0.3.
   - The reflected pair (-1/2, 7/10) gives -1/4, index 1, which rounds to -0.3.
   - For (0,6), n = 2, the zeros are 13/15 and 1/3 with indices 0 and 1. Direct
     polynomial integration against (1+x)^6 gives the unnormalized weights
     100/7 and 4, with mu0 = 128/7. These values lie inside the audited
     reference brackets and the reference weight intervals scaled by mu0.

## How the replay works

The replay builds its own polynomials (binomial expansion and recurrence in
`Fraction` lists) and its own Euclidean Sturm sequence. From the stored M and V
it recomputes (40)-(42), the rounding decisions, the moments, and the product
and selected enclosures. It compares every canonical recomputed value with the
stored value.

The replay computes the reference weights by a different route from the
audit:

- It does a synthetic division of q_n by (x - xi_j).
- It evaluates q_n'(xi_j) with interval Horner.
- It requires these reference weights to intersect the audit's reference
  weights.

The replay re-runs every containment check with its own reference intervals.
This includes the exact examples: it checks that 13/15 and 1/3 lie in the
Sturm-verified brackets and that 100/7 and 4 lie in its own reference weight
intervals scaled by mu0 = 128/7. It also compares every field of the stored
exact examples (index, exact-zero flag, direct rounding, residual center and
radius, endpoint roundings, decision, method and the ok flags) with its own
values. It recomputes the largest-rho case and the number of active (54)
bounds and compares them, and the stored failure list, with the stored values.
It also verifies `SHA256SUMS` when the manifest is present. It exits non-zero
on any failure, stored-data mismatch, or count mismatch. Tampered copies of
the witnesses were tested during development: changing one vector entry, or
shifting one bracket by 10^-80, makes the replay fail.

## How to run

```
python -X utf8 -P replay_formulation_witnesses.py     # stdlib only; checks SHA256SUMS if present
sha256sum -c SHA256SUMS
python -X utf8 -P audit_formulation.py OUTDIR         # needs SymPy and mpmath; writes OUTDIR/formulation_witnesses.json.gz
```

Without OUTDIR the audit writes into its own folder and replaces the shipped
witness file.

The witness file is byte-for-byte reproducible: the gzip mtime is 0 and the
JSON has no timestamps. It records the Python, platform, SymPy and mpmath
versions, so a regenerated file equals the shipped one byte for byte only in
the recorded environment. Two consecutive audit runs gave the same SHA-256, and
on 2026-10-17 a fresh run into a separate folder, in that environment, gave a
file identical to the shipped one.

## Results (this run)

| Check | Count | Outcome |
| --- | --- | --- |
| Parameter-order cases / monic identities | 48 | Exact agreement |
| (31) equals (30) at alpha = beta | 12 | Exact agreement |
| Residual enclosures of reference brackets | 216 | All contained |
| Residual intervals disjoint and ordered | 48 cases | All |
| Reference endpoint Sturm counts | 432 | All as required |
| Node rounding at d = 30 | 216 | Residual and reference decisions agree (all by endpoints) |
| Normalized product-weight enclosures | 216 | Reference intervals contained |
| Normalized selected-weight enclosures | 216 | Reference intervals contained |
| Normalized moments through 2n - 1 | 432 | Exact moments enclosed |
| Exact examples | 3 | All verified |
| Failures | 0 | |

- Largest residual radius: rho = 3.0698e-76, at (alpha,beta) = (-99/100,1/2),
  n = 8, k = 0.
- Smallest residual radius: 3.0e-155.
- Largest reference bracket width: 9.9991e-201.

The audit and the replay report identical counts. The replay found 0
stored-data mismatches.

## Why eps = 10^-200

A first run used reference brackets of width at most 10^-90. It passed every
check except 2 selected-weight containments, both for (1/2,1/2) with n = 5,
nodes 1 and 3. Those nodes are the rational zeros +1/2 and -1/2.

- Here b_i = 1/2 is rational and the dyadic center is exactly +-1/2.
- The vector is exact, (S, S, 0, -S, -S), so the residual row is exactly zero.
- Then rho = 1/(S isqrt(S_v)), about 3.7e-155.
- The selected enclosure contains the true value w/mu0 = 1/4. It is about
  2.2e-78 wide, because eta^- = S/(2S+1) lies about 2^-258 below eta^+ = 1/2,
  but its upper end lies only about 1.0e-154 above 1/4.
- The reference interval, which depends on the irrational zeros +-sqrt(3)/2,
  was about 1e-90 wide and reached about 1e-90 above 1/4, beyond the upper end
  of the enclosure, so it could not be contained in it.

This was a limit of the reference's resolution, not an error in the formula.
The fix narrows the reference rather than weakening the test. The brackets
still satisfy the specified width bound of at most 10^-90. With B = 256, rho
is never below 1/(S isqrt(S_v)), which is about 2^-512 / ||v||. In this run the
smallest containment margins are about 3.0e-155 (residual intervals), 1.8e-154
(product enclosures) and 1.0e-154 (selected enclosures), so brackets of width
at most 10^-200 are far narrower than any margin tested here.

## Versions and timing

- Python 3.14.0 (tags/v3.14.0:ebf955d, MSC v.1944 64 bit, AMD64).
- SymPy 1.14.0.
- mpmath 1.3.0 (pure-Python backend).
- Windows 11 (10.0.26200), AMD64 Family 25 processor.
- Wall time: audit about 6.5 s, replay about 2.0 s.

## Independence statement

These scripts were written from the formulas printed in the companion report
(Sections 5.2-5.9, Section 9.3 and Table 4) and from standard identities: DLMF 18.5.8,
the beta-integral moments, and Sturm's theorem. They do not read, import or
call any part of the JacobiRoots repository, including its `main.cpp`, its
`tests/` and its `reproducibility/` code. They do not run the native
executable.

The candidates and vectors are untrusted: an inaccurate candidate can only
enlarge rho or make a check fail. The checks do not depend on them for
correctness.

Several references are independent of the certificate formulas:

- the binomial expansion of P_n;
- exact root isolation;
- Sturm counts;
- cardinal-polynomial integration against exact moments.

This supplement audits the mathematical formulation on small orders. It does
not test the native implementation, its MPFR arithmetic, or its refinement
logic.
