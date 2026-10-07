# Certified Gauss–Jacobi quadrature weights (`-w`) — design

Date: 2026-10-06. Branch: `general-jacobi`.

## Goal

With a new option `-w`, JacobiRoots also computes the Gauss–Jacobi quadrature weight of every zero
it prints. Each weight is printed **correctly rounded to d significant digits**, with a rigorous
radius, by the same a-posteriori standard as the zeros. Without `-w` nothing changes.

## Decisions

- **Opt-in `-w`.** Without it, stdout and stderr (timings excepted), the `-o` file, statuses, exit
  codes, MPFR settings and the computation itself (no extra Newton step, no added precision) are as
  before; the existing golden records enforce this. The one exception: the usage line printed for a
  malformed command line gains `[-w]`.
- **Digits.** `-w` reuses `-d`: weights get d *significant* digits (zeros keep d decimal places),
  rounded half away from zero, printed in scientific notation, each with an absolute radius about
  the printed value.
- **Two certificates.** All-roots mode uses the classical product formula over the certified
  enclosures of all zeros (no gap proof, no penalty for tiny weights). Single-root mode (`-k`),
  where the other zeros are unknown, uses an eigenvector (sin θ) bound with a gap proved by Sturm
  counts.
- **Middle node.** In the symmetric case (α = β) with odd n, all-roots mode with `-w` also prints the
  exact zero x = 0 and its weight, because a quadrature rule needs it. It cannot be selected with
  `-k` (the range stays [0, n/2)).
- **Half rule.** The symmetric output stays "positive zeros only" (plus x = 0 under `-w`). The
  negative zeros are the mirror images and have equal weights; the documentation says so.
- **Ties.** A weight exactly on a rounding midpoint is reported undecided (WEIGHTS_NOT_CERTIFIED,
  exit 1). Such ties are possible only if at least one of α, β is an integer (see Rounding).

## Mathematics

Notation as in the program: J_n is the symmetric tridiagonal Jacobi matrix with diagonal
a_0 … a_{n−1} and off-diagonal b_1 … b_{n−1} (b_i² exact rationals from `Coeffs::offdiag2`);
q_i is the monic characteristic polynomial of its leading i×i block; s = α + β; the zeros are
x_0 > x_1 > … (index 0 largest); zero j has the certified enclosure I_j = [c_j − ρ_j, c_j + ρ_j]
with the dyadic center c_j = M_j / 2^{B_j}.

### Weights

- Golub–Welsch: w_k = μ₀ (u_k)₀², with u_k the unit eigenvector of J_n for x_k and
  μ₀ = ∫₋₁¹ (1−x)^α (1+x)^β dx = 2^{s+1} Γ(α+1) Γ(β+1) / Γ(s+2).
- Product formula (all-roots mode):

      w_k = K / ((1 − x_k²) · ∏_{j≠k} (x_k − x_j)²),   K = (2n + s + 1) · μ₀ · ∏_{i=1}^{n} b_i².

  Derivation: μ₀ ∏_{i=1}^{n} b_i² is the norm h_n of q_n, and (2n+s+1) h_n is Szegő's constant
  C_n divided by k_n² (k_n the leading coefficient of P_n^(α,β)). So the formula is the classical
  w_k = C_n / ((1 − x_k²) P_n′(x_k)²) with q_n′(x_k) = ∏_{j≠k}(x_k − x_j). Equivalently, the
  Christoffel–Darboux form w_k = μ₀ ∏_{i<n} b_i² / (q_n′(x_k) q_{n−1}(x_k)) together with
  (1 − x²) q_n′(x) = (2n+s+1) b_n² q_{n−1}(x) at the zeros. b_n² lies outside J_n but comes from
  the same closed form, `offdiag2(n)`.
- Endpoint bounds: Σ_j 1/(1 − x_j) = P_n′(1)/P_n(1) = n(n+s+1)/(2(α+1)), and every term is
  positive, so

      1 − x_0 ≥ L₊ = 2(α+1) / (n(n+s+1)),   1 + x_{n−1} ≥ L₋ = 2(β+1) / (n(n+s+1))   (exact rationals).

  (Equivalently: one Newton step from ±1 never passes the extreme zero.) L₊ is within a factor n of
  1 − x_0, and much closer for α near −1: 1/(1 − x_0) = 1/L₊ − Σ_{j>0} 1/(1 − x_j), so the relative
  gap (1 − x_0 − L₊)/(1 − x_0) = L₊ Σ_{j>0} 1/(1 − x_j) is, to first order as α → −1 (the other zeros
  tend to those of P_{n−1}^{(1,β)}), (1+α)(n−1)(n+β+1)/(2n(n+β)) < (1+α)/2. For 1 + α = 10⁻⁷⁰⁰ (n = 3,
  β = 0) it is 4.4·10⁻⁷⁰¹: L₊ matches 1 − x_0 to about 700 digits.

### μ₀ enclosure

- **Closed forms first.** When 2α and 2β are integers and α, β ≤ 2¹⁶ (Legendre, Chebyshev,
  Gegenbauer with integer or half-integer λ, integer pairs), Γ(j) = (j−1)! and Γ(j+½) = (2j)!/(4^j j!)·√π
  give μ₀ exactly: a rational R for two integers, R·π for two half-integers, R·√2 for one of each
  (2^{s+1} then has a half-integer exponent; the √π factors cancel). R is exact, and R and the constant
  are rounded outward at p_μ. This path exists for speed. MPFR's `lngamma` builds a Bernoulli-number
  table on its first call, and the cost grows steeply with the precision: a one-time 0.35 s at
  d = 2500, 3.3 s at d = 5000, 38 s at d = 10⁴ and minutes beyond, spent before the timer. The closed
  forms take milliseconds. Other parameters (e.g. α = 1/3) keep that cost (a decision of the user,
  2026-10-06; a faster general Γ by binary splitting was considered and not adopted).

Otherwise ln μ₀ = (s+1) ln 2 + lnΓ(α+1) + lnΓ(β+1) − lnΓ(s+2), evaluated with MPFR:

- **Arguments.** Each rational argument x is enclosed as [x_l, x_h] by `mpfr_set_q` with RNDD and
  RNDU (equal if exact).
- **lnΓ over an interval.** `mpfr_lngamma` is correctly rounded in every direction. lnΓ decreases
  on (0, x₀] and increases on [x₀, ∞), with x₀ ∈ (1.461632144968362, 1.461632144968363):
  - x_h ≤ 1.461632144968362: [lnΓ_D(x_h), lnΓ_U(x_l)];
  - x_l ≥ 1.461632144968363: [lnΓ_D(x_l), lnΓ_U(x_h)];
  - otherwise (straddling x₀, so inside [1, 2], where |ψ| ≤ γ < 0.58):
    [min(lnΓ_D(x_l), lnΓ_D(x_h)) − 0.58 (x_h − x_l), max(lnΓ_U(x_l), lnΓ_U(x_h))]
    (the upper bound is valid because lnΓ is convex).
- **(s+1) ln 2.** Sign-aware interval product of [s+1] and [ln 2_D, ln 2_U] (s+1 can be negative).
- **Precision.** For large α, β the lnΓ terms are huge and nearly cancel. μ₀ and K are computed at
  p_μ = ⌈3.33·d⌉ + 8 + 448 + bitlen(n) + L_Γ + 64 bits, where 448 = 64 + 128 + 256 covers the
  weight ladder (so μ₀ never limits a ladder round) and L_Γ bounds log₂ of the largest |term|. L_Γ
  is taken from the bit lengths of the exact rational arguments, never from doubles (α = 10⁴⁰⁰ is
  `inf` as a double, yet α = 10⁴⁰⁰, β = α + 1 has μ₀ ≈ 10⁻²⁰⁰ in range).
- **Per-term precision** (Task 13). Each lnΓ term is evaluated at its own precision
  q_i = max(64, p_μ − (L_Γ − L_i)), where L_i bounds log₂ of that term as L_Γ bounds the largest
  (L_Γ also covers |s+1| for the (s+1) ln 2 term). Every term then has the same absolute error, about
  2^(L_Γ − p_μ), and a small argument next to a huge one does not pay MPFR's lnΓ setup at the huge
  one's precision: α = 10¹⁰⁰⁰⁰, β = 1/3 is refused in 0.03 s instead of about 38 s. The terms are
  summed at p_μ with outward rounding.
- **Range and refusal.** All existing argument and `-o` checks run first, unchanged. Then, with
  `-w` only, the program raises MPFR's exponent range to its maximum
  (`mpfr_set_emax(mpfr_get_emax_max())`, `mpfr_set_emin(mpfr_get_emin_min())`) and evaluates μ₀,
  and in all-roots mode also K. If either is out of range it exits 2 with only the message
  `-w: the weights are out of range for these parameters` (no summary line), before the start
  values and the timer. A huge lnΓ term alone is not a reason to refuse. α = β = 10²⁰ works
  (μ₀ ≈ 1.77·10⁻¹⁰); α = 10⁴⁰⁰ with β = 0 (log₂ μ₀ ≈ 10⁴⁰⁰) is refused on every platform.
- **Exponent cap.** Weights are decided on exact rationals, so μ₀, K and every weight enclosure are
  kept within 2^(±2²⁴) on every platform (below MPFR's own limit of about 2³⁰ in log₂ with a 32-bit
  `mpfr_exp_t`, 2⁶² with a 64-bit one). μ₀ or K beyond the cap is refused as above (α = 10⁸, β = 0
  exits 2 at once; α = 10⁶ certifies, with weights near 10³⁰¹⁰²⁴); a weight beyond it is undecided.
  Without the cap, rationals of 2³⁰ bits made the decision slow, and on 64-bit platforms could
  exhaust memory inside GMP.
- **Flags.** The overflow, underflow and NaN flags are cleared before and checked after every step;
  a hit refuses (μ₀, K) or makes the affected weight undecided (products below).

### All-roots weights

Computed only after completeness is proven (status not NOT_CERTIFIED).

- **The zeros.** The enclosures I_j. In the symmetric case: the positive enclosures, their mirror
  images, and for odd n the exact point {0}.
- **Factors, without cancellation.** Each difference c_k − c_j and each 1 − c_k, 1 + c_k is formed
  exactly from the dyadic centers (as rationals or at precision ≥ max B_j + 2), then rounded once,
  outward, to the product precision p_w. The radii are combined outward:
  ℓ_kj = |c_k − c_j| − ρ_k − ρ_j and h_kj = |c_k − c_j| + ρ_k + ρ_j (disjointness gives ℓ_kj > 0);
  (1 − x_k²) is enclosed as (1 − x_k)(1 + x_k), and its lower bound may also use 1 − x_0 ≥ L₊ and
  1 + x_{n−1} ≥ L₋. If the lower bound of (1 − x_k²) is ≤ 0, the weight is undecided. Rounding the
  interval ends first and subtracting afterwards is not allowed: for 1 + α = 10⁻⁷⁰⁰ the upper end of
  I_0 rounds to 1 below about 2,330 bits.
- **Products.** P_k = ∏_{j≠k} (x_k − x_j)² is enclosed with RNDD (lower) and RNDU (upper) at
  p_w = ⌈3.33·d⌉ + 8 + 2·bitlen(n) + 32 bits, plus the bits of the current ladder round: the n − 1
  unsquared factors |x_k − x_j| are multiplied, the result is scaled exactly by 2^(n−1), and squared
  once (one rounding fewer per factor than squaring each). K's product
  of the n positive rationals b_i² uses directed rounding at p_μ. Factors may be scaled by powers of
  two (as the program's R_i = 2^i q_i are) to stay inside the exponent range; the scaling is exact.
- **Enclosure.** w_k ∈ [K_lo / ((1 − x_k²)_hi · P_k,hi), K_hi / ((1 − x_k²)_lo · P_k,lo)].
- **Middle node.** x = 0 exactly: (1 − x²) = 1, P = ∏ over all other zeros of x_j².
- **Underflow.** An underflow or overflow flag in a weight's products makes that weight undecided; a
  weight is never printed as 0.

### All-roots precision (per-zero deficit)

To first order, a weight's relative error is at most

    2ρ_k Σ_{j≠k} 1/|x_k − x_j| + 2ρ_k |x_k| / (1 − x_k²) + 2 Σ_{j≠k} ρ_j / |x_k − x_j|

(absolute values of the partial derivatives of ln w_k times the radii). With
S_j = Σ_{i≠j} 1/|x_j − x_i| + 2|x_j|/(1 − x_j²), accumulated from the centers in the same pass as
the products, the condition ρ_j ≤ ε/(4n S_j) for every zero bounds each weight's relative error by
ε/2: the first two terms are at most 2ρ_k S_k ≤ ε/(2n), and each of the n − 1 neighbour terms is at
most ε/(2n). Here ε = 2^−(⌈3.33·d⌉ + 8) is the relative half-width at which d significant digits are
normally decided.

This model is **first order and only chooses the precision.** Correctness always comes from the
outward-rounded products; if the linearization is poor, the interval is wider and another round
runs.

Order in `run()`:

1. **Unchanged:** candidates, certificates, `assess()` and the existing 3-round ladder for
   completeness and digits. With `-w`, all-roots mode adds 2·bitlen(n) bits to T up front.
2. **First weight pass**, if completeness holds.
3. **Tiers** — only if some weight is undecided. With r_j = 4n S_j ρ_j / ε, each zero with r_j > 1
   is raised by D_j = ⌈log₂ r_j⌉ + 4 bits. In S_j, 1 − c_j² is formed as (1 − c_j)(1 + c_j) from the
   exact factors. This only sharpens S_j: 1 − c_j² itself cancels to 0 for 1 + α between about
   10⁻⁶⁰ and 10⁻¹⁹, and the resulting S_j = +∞ takes the endpoint branch below, which still raises
   the zero. If I_j
   reaches |x| ≥ 1 (S_j undefined; only I_0, I_{n−1} or a mirror can, once completeness holds), or S_j
   is not finite, D_j = ⌈log₂(ρ_j / L)⌉ + ⌈3.33·d⌉ + 8 with L = L₊ or L₋ — the center is not used,
   since it can be exactly ±1. Only a finite positive D_j raises zero j; the finiteness test is a
   guard, since ρ_j > 0 always keeps D_j finite. Deficits are rounded up to
   multiples of 64 and measured from each zero's **own current precision** p_j. Zeros are grouped by
   target precision (one Newton object per group), refined, and re-certified with B_j = p_j′ + 64; for
   them `raised` is set and `tie_done`/`tie_tried` are reset. Then, if any zero was raised, one
   `assess()` and one full weight pass. In the 1 + α = 10⁻⁷⁰⁰ case the endpoint step reaches 2,310
   bits, and ladder round 0 completes it at 3,590 bits. ρ near ±1 does not yet follow the first-order
   model at the first, low precision.
4. **Weight ladder** — up to three rounds r = 0, 1, 2 with ε_r = ε·2^−(64·2^r), for weights still
   undecided (typically near a rounding boundary). For each undecided weight k, every zero j whose
   first-order term exceeds ε_r/(2n) (2ρ_j/|x_k − x_j| for j ≠ k, 2ρ_k S_k for j = k; for j = k whose
   enclosure reaches ±1, or whose S_k is not finite, ρ_k/L± against ε_r instead) is raised from its
   own current precision by the bits its term needs, rounded up to 64; in general this selects most
   zeros. p_w carries the round's extra bits; μ₀ and K already carry 448. Precision is never
   lowered.
5. **Fixed `-B`** disables steps 3 and 4 (as it disables the existing ladder); undecided weights end
   in WEIGHTS_NOT_CERTIFIED.

The summary's `bits=` and `B=` report the largest precision and B used by any zero; the stderr note
`root(s) recomputed with up to … bits` counts the zeros raised in steps 1, 3 and 4.

### Single-root weights (`-k`)

- **Candidate.** With `-w`, after every refinement of the `-k` root (first pass, deficit raise,
  ladder) the program takes one Newton step at precision max(T_used, B_used). The Newton object used
  for the refinement has its coefficients (4b_i² and 2a_i) rounded to that higher precision, so the
  same object takes the step (a step with T-bit coefficients gains nothing). This costs O(n) and
  gains about 64 bits. The up-front 2·bitlen(n) bits do not apply.
- **Certificate data.** `certify()` also returns S_v = 2^{2B} ‖v‖² (v₀ = 1 exactly), so
  1/‖v‖ ∈ [q_lo, q_hi] = [2^B / (isqrt(S_v) + 1), 2^B / isqrt(S_v)].
- **Gap.** δ ≤ min_{j≠k} |x_j − c|. Sturm counts N(c+g₊) = k and N(c−g₋) = k+1 (N(t) = number of
  eigenvalues > t) prove exactly one eigenvalue in (c−g₋, c+g₊], hence δ ≥ min(g₊, g₋) (also when
  c ± g is itself an eigenvalue). For k = 0 only the lower side is needed (N(c−g₋) = 1), for the
  smallest zero only the upper side.
  - **The counts also prove the index.** Both sides are at least 4ρ, so the certified enclosure
    [c − ρ, c + ρ] lies in (c−g₋, c+g₊] and its eigenvalue is λ_k. With `-w` these two counts
    replace `sturm_isolates` (which stays the fallback when they fail, so the index can still be
    proven with the weight undecided). Bruns' brackets are tried first for Legendre.
  - **Reuse.** The proven interval (c−g₋, c+g₊] is kept. After a precision raise the new enclosure
    normally lies inside it; then the index and δ (the distance from the new center to the
    interval's finite ends) follow without new counts.
  - **Seeds.** g₀ = max(half the estimated neighbour distance, 64ρ). The estimates come from the
    double-precision start values for k ± 1 (computed before the start-value object is freed), from
    the closed forms for the Chebyshev starts, and for the smallest positive zero in the symmetric
    case from its distance to 0 (odd n: g₋ = x_k/2) or to −x_k (even n: g₋ = 63/64·x_k, not x_k —
    for the zero-diagonal matrix, t = 0 gives a structurally zero pivot).
  - **Legendre.** Bruns' brackets give δ directly, with directed rounding:
    δ ≥ c − cos(3π/(2n+1)) for k = 0, and δ ≥ min(cos(2kπ/(2n+1)) − c, c − cos((2k+3)π/(2n+1)))
    for k ≥ 1.
  - **Failures.** A decided count with the wrong value halves g (at most 4 times). An undecided count
    (−1) doubles the Sturm precision (at most twice, as `sturm_isolates` does). If g ends below 4ρ,
    the weight is undecided.
- **Bound.** With v̂ = v/‖v‖ and γ_j = u_jᵀv̂: Σ_j γ_j² (x_j − c)² = ‖(J − c)v̂‖² ≤ ρ², so
  Σ_{j≠k} γ_j² ≤ s², s = ρ/δ. From 1/‖v‖ = v̂₀ = γ_k (u_k)₀ + Σ_{j≠k} γ_j (u_j)₀ and Cauchy–Schwarz,
  |(u_k)₀| ∈ [1/‖v‖ − s, (1/‖v‖ + s)/√(1 − s²)]. Valid only if s < 1/‖v‖: the program requires
  s_hi < q_lo (s_hi = ρ/δ rounded up), otherwise the weight is undecided (a non-positive lower bound
  is never squared). Then
  w_k ∈ [μ₀,lo (q_lo − s_hi)², μ₀,hi (q_hi + s_hi)² / (1 − s_hi²)_lo], all with outward rounding.
- **Precision.** The bound is evaluated at p_w + 448 bits (as μ₀ carries the ladder's bits). Its
  relative half-width is about 2ρ‖v‖/δ, so it pays log₂(‖v‖/δ) bits (large for tiny endpoint
  weights, e.g. about 152 for `-n 100 -a 100 -b 0 -k 0`). After the first certificate the deficit is
  measured from the certificate itself:
  miss = 1 + log₂ρ + log₂‖v‖ − log₂δ + ⌈3.33·d⌉ + 8 (the bits by which 2ρ‖v‖/δ exceeds ε). If miss
  is finite and positive, B′ = B + ⌈miss⌉ + 16: the root is refined at B′ − 64, takes one Newton step
  at B′ and is certified with B = B′. Otherwise (the weight is near a rounding boundary) this raise
  is skipped. Then the ladder (+64, +128, +256 bits, each as above). A fixed `-B` disables the raise
  and the ladder.

### Rounding to d significant digits

- **round_sig(x)** for x > 0: e = ⌊log₁₀ x⌋, m = round_half_away(x / 10^(e−d+1)); if m = 10^d, then
  (m, e) = (10^(d−1), e+1). e is fixed exactly by integer comparison of the exact rational x against
  10^e (an estimate from the binary exponent, then corrected).
- **Decision.** The map is monotone, so a weight is decided when both ends of its enclosure give the
  same normalized (m, e). Example (d = 3): 9.995·10⁻³ (itself a midpoint, rounded away) and
  1.0001·10⁻² both give (100, −2). Legendre n = 2, w = 1 exactly, is decided as `1.000000000e+00`
  (d = 10).
- **Ties.** If neither α nor β is an integer, μ₀ is transcendental (Schneider's theorem for
  B(α+1, β+1) at rational non-integer arguments with α+β ∉ ℤ; the reflection formula, giving
  rational·π/sin(πα), for α+β ∈ ℤ), while w_k/μ₀ = (u_k)₀² is algebraic. So the weights are
  transcendental and never ties. A weight can be a tie only if at least one of α, β is an integer
  (Gauss–Legendre n = 3 has the rational weights 5/9 and 8/9, which are not ties; no actual tie is
  known). Ties are left undecided.

## Interface

- **Usage.** `JacobiRoots -n N [-a P/Q] [-b P/Q] [-d DIGITS] [-B BITS] [-k INDEX] [-q] [-w] [-o FILE]`;
  the header comment and usage text describe `-w`.
- **Weight lines.** After each `root[k]` line:

      root[0] = 0.9061798459  radius <= 3.87e-11
      weight[0] = 2.369268851e-01  radius <= 4.39e-11

  d significant digits: one before the point and d − 1 after (for d = 1 no point: `4e+00`, as
  `%.0e`), `e`, sign, exponent of at least two digits (three or more when needed, e.g. `e-115`). The
  radius bounds |printed − w| (absolute), rounded up like the zero radius.
- **Undecided weights.** With a finite positive enclosure [lo, hi]: the value round_sig((lo+hi)/2)
  and the radius about it. Without a positive finite lower bound (a flag, (1 − x_k²)_lo ≤ 0,
  s_hi ≥ q_lo, or g < 4ρ): the line `weight[k] = undecided`, with the reason on stderr.
- **Middle node** (odd n, α = β, all-roots, `-w`): one more pair with m = ⌊n/2⌋,
  `root[m] = 0.000…0  radius <= 0.00e+00` and `weight[m] = …`.
- **Summary line.** With `-w` only: `roots=` counts root lines (m + 1 with the middle node); after
  `certificate=…s` and immediately before the status come `weights=<count>` (weight lines, including
  the middle node and undecided weights) and `max_weight_relradius<=<x>`: the maximum over printed
  weights of r / w_lo, rounded up (r the weight's exact radius about the printed value, before it is
  rounded up for printing; w_lo > 0 the enclosure's lower end), which bounds |printed − w| / w; `inf`
  if any weight is printed as `undecided`. After an index failure:
  `weights=0 max_weight_relradius<=inf`. Weight time counts in `certificate=`.
- **`-o` with `-w`.** `k center radius weight wradius`: the center with d + 5 decimals (as now), the
  weight as the enclosure midpoint rounded to d + 5 significant digits (not correctly rounded, like
  the zeros' extra digits) and its radius about that value. The middle node is included. Written
  only when zeros and weights are all certified.
- **`-q`.** stdout carries only the summary (with the two fields). The undecided-weight list and
  `weights not computed: the root indices are not proven` still go to stderr, like the
  undecided-root list.
- **Node radii.** `-w` raises precision, so it may change node radii, never certified node digits.

### Statuses and exit codes (with `-w`)

| Situation | Status | Exit | Weight lines |
|---|---|---|---|
| Completeness or index unproven | NOT_CERTIFIED / STURM_FAILED / BRUNS_AND_STURM_FAILED | 1 | none; stderr: `weights not computed: the root indices are not proven` |
| Some zero's rounding undecided | DIGITS_NOT_CERTIFIED (precedence) | 1 | printed; stderr lists undecided zeros and undecided weights |
| Zeros certified, some weight undecided | WEIGHTS_NOT_CERTIFIED (new) | 1 | printed; stderr lists up to 5, then `... and N more` |
| Everything certified | COMPLETE_ENCLOSURE / ISOLATED_BY_BRUNS / ISOLATED_BY_STURM | 0 | printed |
| μ₀ (or K in all-roots mode) out of range | — (refused before computing; no summary) | 2 | — |

Weight diagnostic: `weight[k]: the certified enclosure (relative radius R) does not fix significant
digit d`, or the reason a bound is missing. Exit code 2 keeps its other meanings (bad arguments,
output error, out of memory).

## Cost

- All-roots: one O(n) product per weight per pass, so O(n²) like the certificate (measured 1.10–1.19×
  the time without `-w` at n = 500–2000), plus deficit tiers when needed — mainly α or β near −1. Tiny
  endpoint weights for large α, β cost no extra bits here.
- μ₀: milliseconds in closed form (integer and half-integer α, β ≤ 2¹⁶); otherwise the one-time
  lnΓ setup above (0.35 s at d = 2500, 3.3 s at d = 5000, 38 s at d = 10⁴), not counted in
  `newton=`/`certificate=`. It is paid on every run, and these figures hold whenever an argument is
  small (α = 1/3, or α = 65537 with β = 1/3); with only large arguments (and the trivial
  lnΓ(1) = lnΓ(2) = 0) it is cheaper (α = 65537, β = 0: 3.7–5.7 s at d = 10⁴).
- `-k`: one Newton step at B per refinement; the two gap counts replace the index check's counts
  (more only after a wrong seed); for tiny weights (large α, β) a deficit raise of about
  log₂(‖v‖/δ) bits. Measured: 1.06–1.16× the time without `-w`, 1.9× for the tiny weight of
  `-n 2000 -a 100 -b 0 -k 0 -d 50`.
- `-k` memory: the deficit raise keeps all n Newton coefficients (2n unless α = β) at the raised
  precision B′ ≈ B + log₂(‖v‖/δ), O(n·B′) memory. Measured: `-n 200000 -a 1000 -b 0 -k 0 -d 20 -w -q`
  reached B′ = 8753 and took 474 MB and 45–54 s, against 26 MB and 2–3 s without `-w`; n = 10⁶ would
  need about 2.7 GB. An explicit large `-B` with `-w -k` has the same O(n·B) effect. Accepted and
  documented (a decision of the user): a Newton refactor would also touch the path without `-w`.

## Testing

Test-first. New tests in `tests/test_weights.py`; oracles in `tests/jacobi_check.py`, standard library
only, sharing nothing with `main.cpp`.

### Oracles

1. **Exact μ₀ and moments for integer α, β.** μ₀ = 2^{s+1} α! β! / (s+1)!, and
   m_j = ∫ x^j (1−x)^α (1+x)^β dx as exact rationals (expand and integrate).
2. **Moment inclusion.** For the full rule (positive zeros, mirrors, middle node),
   m_j ∈ Σ_k [w_k ± r_k]·[x_k ± ρ_k]^j for every j = 0 … 2n − 1, in exact interval arithmetic over
   the printed values and radii. Each inclusion is checked on its own, so an error is caught when it
   exceeds the combined width of all n terms; the per-weight check (4) is the sharp one.
3. **Normalized moments for any rational α, β.** With t = (1+x)/2 (t ~ Beta(β+1, α+1)),
   E[t^i] = ∏_{l<i} (β+1+l)/(s+2+l) is exact, so m_j/m₀ = Σ w_k x_k^j / Σ w_k is an exact rational
   (expand x = 2t − 1), for j = 0 … 2n − 1. Only the printed weights are needed (no μ₀), so it covers
   half-integers, (7/3, −1/4) and other non-integer pairs.
4. **Per-weight correct rounding.** Szegő's form w = C_n / ((1 − x²) P_n′(x)²), with
   C_n / μ₀ = (α+1)_n (β+1)_n / (n! (s+2)_{n−1}) rational for every rational α, β (a different
   derivation from the program's product formula). μ₀ is exact for integer α, β; for half-integer
   pairs with α + β ∈ ℤ it is a rational multiple of π (α = ½, β = 3/2 gives π/2), and π is replaced
   by both ends of a 120-digit literal's enclosure [π₁₂₀ − 10⁻¹²⁰, π₁₂₀ + 10⁻¹²⁰]; these cases run
   only for d ≤ 110. x_k is refined by exact Sturm counts to width below 2^−4d, and w is evaluated
   exactly at both ends (four values in the π cases); all must round to the printed weight.
   Agreement at the ends is rigorous only if w is monotone on the interval, which is checked below.
   - **Middle node** (α = β, odd n): w = C_n / P_n′(0)² exactly; w is even there, so a bracket would
     prove nothing.
   - **Stationary points.** g = (1 − x²) P_n′² has g′ = 2 P_n′ F with
     F = ((s+1)x + α − β) P_n′ − n(n+s+1) P_n (by the differential equation). F has exactly one zero
     between consecutive zeros of g (±1 and the zeros of P_n′); it lies near x_k, not at
     (β − α)/(s + 1). The ends decide only if they lie in (−1, 1), P_n′ has no zero between them (Sturm
     count) and F has the same sign at both; otherwise the bracket is refined further or reported
     inconclusive. For α = β = −½, F vanishes at every zero, so those weights are inconclusive.
   - If the ends round differently, or are neither all inside the radius interval nor all beyond the
     same end of it, refine further; after a cap the case is reported inconclusive, never failed.
5. **Sum rule** (implemented in Task 13, in `check_moments`). Σ w = μ₀ within the summed radii: the
   full rule's interval for Σ w must meet μ₀'s enclosure, wherever the oracle knows μ₀ (integer pairs,
   two half-integers: R·π, one of each: R·√2). It catches a common scale error, which the normalized
   moments cannot see.
6. **Known values.** Legendre n = 5 to 10 digits (0.2369268851, 0.4786286705, 0.5688888889 = 128/225);
   n = 3 (5/9, 8/9); Chebyshev T: π/n.
7. **Arb (optional).** Digit-for-digit agreement with `arb.legendre_p_root(n, k, weight=True)`;
   skipped unless python-flint imports, documented in `docs/verification.md`.

### Harness

- `tests/harness.py` gains a `WEIGHT_LINE` regex; `parse()` also returns the weights.
- `jacobi_check.check_output`'s expected indices include ⌊n/2⌋ for `-w` with odd n and α = β.
- `WEIGHT_CASES` live in `tests/make_golden.py`, are written by its `__main__` and checked by
  `tests/test_weights.py`; the baseline comparison keeps its 18 `CASES`. `record()` takes an explicit
  flag for the `-o` file instead of testing the case name.
- `tests/verify_adversarial.py` implements the moment and Szegő checks from its own explicit-sum P_n
  and P_n′, without importing `jacobi_check` (it promises independence from the recurrence).

### Behaviour tests

- Format: `-n 200 -a 200` (weight[0] ≈ 8.391e-115 … weight[3] ≈ 1.035e-99: both exponent widths) and
  `-n 10 -a 400 -b 0` (all exponents e+106 … e+117); the middle-node pair; d = 1 format.
- Exact-value regressions (not ties): Legendre n = 2 (w = 1 at a decade boundary, printed
  `1.000000000e+00`) and (0, 6) n = 2 (nodes 13/15 and 1/3, weights 100/7 and 4, μ₀ = 128/7). The tie
  path is covered only as undecided → WEIGHTS_NOT_CERTIFIED.
- Same parameters with and without `-w` (all-roots and `-k`): equal node values and node statuses
  where the nodes certify; radii not compared. `-k` and all-roots with `-w` give the same weight
  digits.
- `-q` summary fields; `-o` five-field lines, written only when everything is certified. The usage
  line for a malformed command line contains ` [-q] [-w] [-o FILE]` (`test_cli`, Task 13).
- WEIGHTS_NOT_CERTIFIED: a named command, chosen during planning, whose zeros certify and whose
  weights do not. The combined DIGITS_NOT_CERTIFIED case lists undecided weights on stderr; an index
  failure prints no weight lines, the stderr note and `weights=0 max_weight_relradius<=inf`. Task 13
  adds:
  - `-k` precedence: DIGITS_NOT_CERTIFIED also takes precedence over WEIGHTS_NOT_CERTIFIED in `-k`
    mode (`-n 30 -a 0 -b 1 -d 15 -B 40 -k 7 -w`), with both diagnostics on stderr;
  - `-q` diagnostics: after an index failure with `-q`, stdout is the summary alone and stderr still
    says `weights not computed: the root indices are not proven`;
  - the diagnostics cap (`test_weight_diagnostics_are_capped`): 25 undecided weights
    (`-n 50 -d 30 -B 110 -w -q`) give five `weight[k]: …` lines, then `... and 20 more`.
- Out of range: α = 10⁴⁰⁰, β = 0 and α = 10⁸, β = 0 (the 2²⁴ cap) exit 2 with exactly the message on
  stderr and nothing on stdout (every platform); α = 10⁶, β = 0 certifies. K′ alone: α = β = 10⁴⁰⁰⁰,
  n = 1300 is refused in all-roots mode, not with `-k 0` (K′ is not needed there). Task 13 adds:
  - refusal after the `-o` checks: with an unwritable `-o` file, α = 10⁸ reports the file, not the
    range;
  - the two-sided cap: μ₀ = 2^(α+1)/(α+1) for β = 0, so α = 16777000 (μ₀ near 2^(2²⁴ − 239)) certifies
    and α = 16777246 (near 2^(2²⁴ + 7)) is refused;
  - the slow-refusal regression (`test_huge_parameter_with_a_small_general_one_is_refused_fast`):
    α = 10¹⁰⁰⁰⁰, β = 1/3 is refused within 10 s (per-term lnΓ precision; it took about 38 s).
- Closed-form μ₀: `-n 2 -d 10000 -w` with (α, β) = (−½, −½), (3, 1), (0, −½) each finish within 5 s
  (milliseconds; lnΓ would take about 38 s). The oracle's μ₀ also covers one integer and one
  half-integer parameter (rational × √2), and the oracle test includes (0, −½) and (5/2, 1).
- Endpoint cancellation (all written out in digits): 1 + α = 10⁻²⁰ (n = 2, d = 5) and 1 + β = 10⁻³⁶
  (n = 4, d = 10) certify in all-roots mode; 1 + α = 10⁻³⁰, β = 0 (n = 5, d = 10) gives the weight
  1.000000000e+30 both in all-roots mode and with `-k 0`.
- α = β = 10²⁰ certifies zeros and weights.
- Deficits, each asserting that a refinement actually ran (the stderr note or `bits=`), not only the
  final status:
  - all-roots tier: α = −999999/1000000, β = 0, n = 100, d = 40;
  - ladder near a rounding boundary (`test_ladder_near_a_rounding_boundary`): α =
    82994019698360706364440853431438851521215197/(25·10⁴³), β = 0, n = 3, d = 3 puts w_0 at
    0.4015 − 3·10⁻⁴⁷, next to a rounding tie; the tier raises nothing, and the ladder raises all three
    zeros (the neighbours' terms too) and decides w_0 = 4.01e-01 in round 1 (174 bits);
  - endpoint step: 1 + α = 10⁻⁷⁰⁰ (written out in digits), β = 0, small n, d = 10;
  - `-k` raise: `-n 100 -a 100 -b 0 -k 0 -d 10` (log₂(‖v‖/δ) ≈ 152).
- `-k` weights at a small fixed `-B`, which allows no refinement:
  - undecided `-k` weight (`test_undecided_single_root_weight`, Task 7): `-n 8 -a 1/2 -b 1/3 -d 1 -w`
    with `-k 0 -B 5` and `-k 7 -B 7`; the weight has no enclosure (no gap proven; the eigenvector
    bound void): the line `weight[k] = undecided`, the reason on stderr and
    `weights=1 max_weight_relradius<=inf`;
  - the enclosed `-k` weight (`test_enclosed_single_root_weight`, Task 13): (α, β) = (0, 1), n = 8,
    k = 0, 3, 6, 7 at `-B 8`, and Legendre n = 9, k = 0, 1 at `-B 12`, all with d = 30, end in
    DIGITS_NOT_CERTIFIED with a weight enclosure wider than the printed digits. The printed weight and
    radius must contain the true weight (Szegő's formula with exact μ₀ at both ends of a zero
    bracket), the relative radius on stderr is pinned, and so is k = 3's printed midpoint line.
    `-n 8 -a 0 -b 1 -k 3 -d 2 -B 9 -w` decides the zero's digits but not the weight:
    WEIGHTS_NOT_CERTIFIED, `4.2e-01  radius <= 3.42e-02`, which holds the weight 0.4241894377….
- Without `-w`: the existing suite and golden records unchanged.

## Documentation

- `docs/certified-jacobi-roots.md`: a section "Quadrature weights" — Golub–Welsch and the product
  formula with the derivation of K; the endpoint bounds L±; the μ₀ enclosure; the `-k` eigenvector
  bound with its short proof and the gap rules; precision tiers and the ladder (first order, only
  choosing the precision); the significant-digit rounding and (m, e) normalization; the tie
  statement; the half rule (negative zeros mirror the positive ones with equal weights); radius units
  (absolute on lines, relative in the summary). Also update the existing passages: the `-o`
  paragraph (five fields), the refinement-rounds sentence (tiers and the weight ladder), and the
  uncertified-status list (WEIGHTS_NOT_CERTIFIED; DIGITS_NOT_CERTIFIED still prints weights).
- `main.cpp` header: usage and semantics of `-w`, the refinement limits, and exit code 2 for
  out-of-range weights.
- `docs/related-work.md`: every "no weights" statement — the Summary table's Weights row, the
  conclusions and "JacobiRoots' own limits", the Arb section's "computes no weights at all", the GST
  speed paragraph's "It also gives no weights", the Legendre comparison with Arb, the "What only
  JacobiRoots packages" conclusion and the "Conclusion of the search", and Directions item 3 (now
  done). A claim such as "certified Gauss–Jacobi weights for general rational α, β" is hedged
  against the two precedents that also enclose weights: Storck 1993 (its treatment of Jacobi weights
  is unknown) and Cadiot–Jaquette–Lessard–Takayasu (integer exponents only).
- `docs/verification.md`: the new tests and the optional Arb check.

## Non-goals

- No weights without `-w`; no change to any output without it (apart from the usage line).
- No full symmetric rule (negative zeros) in the output; no middle node in `-k`.
- No exact tie resolution for weights (undecided, exit 1).
- No weights when the root indices are not proven.
- No Gauss–Radau or Gauss–Lobatto rules; no relative-accuracy mode for the zeros.
