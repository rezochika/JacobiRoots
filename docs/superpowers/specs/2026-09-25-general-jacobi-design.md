# General Jacobi polynomials P_n^(α,β) — design

Date: 2026-09-25. Branch: `general-jacobi` (off `fix-certification-and-io`).

## Goal

Extend JacobiRoots so that it computes certified zeros of the general Jacobi polynomial
P_n^(α,β) with α ≠ β, α, β > −1 rational. The symmetric case α = β keeps its current
behaviour and output exactly.

## Decisions

- **Command line:** new option `-b P/Q` for β, same syntax as `-a` (integer, fraction P/Q
  or decimal), β > −1. `-a` still defaults to 0; `-b` defaults to the value of α.
- **Mode:** α = β (as reduced fractions) selects the existing symmetric path (positive
  zeros only, n/2 roots). α ≠ β selects the general path (all n zeros).
- **Rounding of printed values:** half away from zero. For positive zeros this is the
  current rule, so symmetric output does not change.
- **Structure:** one code path through a coefficient interface (approach A). `main.cpp`
  stays a single file so the one-line `g++` build keeps working.

## Mathematics

Write α = A/Q, β = B/Q over a common denominator Q > 0 (A, B integers). The zeros of
P_n^(α,β) are the eigenvalues of the symmetric tridiagonal Jacobi matrix J_n with diagonal
a_0 … a_{n−1} and off-diagonal b_1 … b_{n−1}, where (monic recurrence
p_{k+1} = (x − a_k) p_k − b_k² p_{k−1}):

- a_0 = (β − α) / (α + β + 2) = (B − A) / (A + B + 2Q)
- a_k = (β² − α²) / ((2k+α+β)(2k+α+β+2))
      = (B² − A²) / ((2kQ+A+B)(2kQ+A+B+2Q))                          for k ≥ 1
- b_1² = 4(1+α)(1+β) / ((α+β+2)²(α+β+3))
       = 4Q(Q+A)(Q+B) / ((A+B+2Q)²(A+B+3Q))
- b_k² = 4k(k+α)(k+β)(k+α+β) / ((2k+α+β)²(2k+α+β+1)(2k+α+β−1))
       = 4kQ(kQ+A)(kQ+B)(kQ+A+B) / ((2kQ+A+B)²(2kQ+A+B+Q)(2kQ+A+B−Q))   for k ≥ 2

The separate closed forms for a_0 and b_1² avoid the 0/0 cases α+β = 0 and α+β = −1 of
the general formulas. All other denominators are positive because α, β > −1. For α = β
these reduce exactly to the current ν_i (ν_i = b_{i−1}²), and a_k = 0.

Reflection identity used for testing: P_n^(α,β)(−x) = (−1)^n P_n^(β,α)(x), so the zeros
for (β, α) are the negatives of those for (α, β).

## Components

### Coefficients

A `Coefficients` object built from (A, B, Q, n) provides, in exact integers/rationals:
- `diag(k)`: a_k as a canonical rational (num, den), k = 0 … n−1;
- `offdiag2(k)`: b_k² as a canonical rational, k = 1 … n−1;
- helpers used by the other components: values at working precision T (2a_k, 4b_k²),
  double mantissa/exponent forms for the start values, and outward fixed-point enclosures
  ⌊x·2^B⌋, ⌈x·2^B⌉ for the certificate.

The symmetric case is the special case A = B; nothing else in the program tests for it
except the mode choice below.

*As implemented:* `diag` and `offdiag2` return non-canonical (num, den) pairs with den > 0;
callers canonicalize where needed. For A = B, `diag` returns 0/1 and `offdiag2` returns the
2009 form Q/(2A+3Q), k(kQ+2A)Q/(((2k−1)Q+2A)((2k+1)Q+2A)) — the same rationals with fewer
and smaller integers. The certificate recomputes every b_k² per root, and with the general
closed form the symmetric certificate phase was 12–18 % slower.

### Root finding (Algorithm 2)

- Newton on Q_n(s) = det(sI − J_n) with the rescaled recurrence
  R_k = (2s − 2a_{k−1}) R_{k−1} − 4b_{k−1}² R_{k−2}, R_0 = 1, R_1 = 2s − 2a_0, and its
  derivative; precision doubling and the current stopping rule are unchanged.
- Start values: the Sturm-safeguarded double-precision Newton iteration, with pivots
  d_1 = s − a_0, d_i = s − a_{i−1} − b_{i−1}²/d_{i−1} and count = number of eigenvalues
  above s.
  - General case: bracket (−H, H) for the shifted and scaled matrix (J_n − a_0 I)/2^E, where
    H is a Gershgorin bound of it (|a_i − a_0| + b_{i−1} + b_i), doubled until the counts at
    −H and H are n and 0; roots l = 0 … n−1, l = 0 the largest. The entries a_i − a_0 are
    computed exactly before they are rounded to double, and 2^E bounds every entry of
    J_n − a_0 I. The start value is a_0 + 2^E y, at 64 + extra bits, with
    extra = max(0, log2|a_0| − E) (rounded up). The target precision T gets the same extra bits.
    When α and β are both near −1, b_2² ∝ 2 + α + β is tiny. For the zeros of the nearly
    decoupled top 2×2 block, the certificate's eigenvector recurrence then divides a
    cancellation by b_2, so extra also covers log2(2^E / b_k) for k ≥ 2, less a slack of
    8 + bitlen(n) bits so that ordinary parameters get none. b_1 is excluded: it is tiny when
    only one parameter is near −1, and those cases certify without extra bits.
    *Deviation from the first design:* scaling by 1/√b_1² alone overflowed for 1 + α or 1 + β
    below about 1e−300 (b_k/b_1 huge) and for α above about 1e308. The bracket search then
    looped forever on NaN pivots. For |α| or |β| above about 1e15 it could not resolve the
    zeros, which lie within about 1/α of ±1, so those runs ended NOT_CERTIFIED. With the shift
    all of these certify (tested: 1 + α, 1 + β down to 1e−700, also both together; α, β up to
    1e400).
  - Symmetric case: as now (bracket (0, H), counts n/2 and 0; roots l = 0 … n/2 − 1).
  - Initial guess x_l = cos((l + ¾ + α/2)π / (n + (α+β+1)/2)); for α = β this is the
    current formula (computed as cos(π(4l + 2α + 3)/(4n + 2(α+β) + 2)), which equals the old
    double expression bit for bit when α = β).
  - The exact Chebyshev starts stay for α = β = ±½ only.
- Known limitation (as for the symmetric program): when the zeros are tiny in magnitude
  (α and β both huge and nearly equal, e.g. α = 10^400, β = α + 1, zeros about 10^−200), the
  fixed-point certificate at the default B cannot separate them; the run then ends
  NOT_CERTIFIED (exit 1), never with a false certificate. All loops terminate for every
  input (the bracket doubling stops at an infinite bound).

### Certificate (Algorithm 3)

Row i of J_n v − μ v is b_{i−1} v_{i−1} + (a_i − μ) v_i + b_i v_{i+1}. As now, v and μ are
fixed-point integers (scale 2^B) and b_i·2^B is enclosed outward by integer square roots.
The diagonal is enclosed outward too, a_i·2^B ∈ [⌊a_i 2^B⌋, ⌈a_i 2^B⌉], and the term
(a_i − μ) v_i is bounded with the same sign-aware interval rule as the off-diagonal terms.
The row bound, Sr, Sv and ρ = (√Sr + 1)/(2^B √Sv) are unchanged, and so is the theorem:
every enclosure [c − ρ, c + ρ] contains an eigenvalue. The floating-point eigenvector
recurrence becomes p_{i+1} = ((μ − a_i) p_i − b_{i−1} p_{i−1}) / b_i. Negative centres need
no change (truncation toward zero, signed integer arithmetic).

### Checks

- Completeness (all-roots mode), general case: the n enclosures, in decreasing order of
  their centres, are pairwise disjoint: c_j − ρ_j > c_{j+1} + ρ_{j+1}. Then the n disjoint
  intervals hold n distinct eigenvalues of the n × n matrix, which proves both completeness
  and every label. Symmetric case: positivity plus disjointness, as now.
- Index (single-root mode): Bruns only for α = β = 0 (with the existing Sturm fallback);
  otherwise the interval-arithmetic Sturm proof at c ± 2ρ, with the diagonal in the pivots.
- Retries: roots failing any check are recomputed with more precision, as now.
- Digits: a root is certified when its whole enclosure rounds to one d-digit decimal under
  round(x) = sign(x)·⌊|x|·10^d + ½⌋. An enclosure containing exactly one tie point
  t = (2X+1)/(2·10^d) (X = the rounded lower end) is decided by Sturm counts at t; if those
  stay undecided, by the exact integer Sturm sequence below. A zero exactly at t rounds away
  from zero. A value that rounds to 0 prints as 0.000… without a sign.
- Exact integer Sturm sequence at t = u/v with a_{i−1} = c/e and b_{i−1}² = f/g:
  N_0 = 1, N_1 = u e_0 − c_0 v,
  N_i = (u e_{i−1} − c_{i−1} v) g_{i−1} N_{i−1} − f_{i−1} v² e_{i−1} e_{i−2} g_{i−2} N_{i−2}
  (with g_0 := 1), i = 2 … n. Each N_i is Q_i(t) times a positive integer, so the sign
  changes of N_0 … N_n (zeros skipped) count the eigenvalues above t and N_n = 0 means t is
  a zero. For c = 0, e = 1 this is the current recurrence. The size cap stays (about 2^24
  bits). For α = β its estimate is unchanged. For α ≠ β every linear factor has fewer than
  L = max bits(A, B, Q) + bitlen(n) + 3 bits (e: 2L, g: 4L, f: 5L), and the estimate is
  bits(u) + 2·bits(v) + 7L per step; measured growth stays below it.

### Command line and output

- `-b` is parsed and validated like `-a` (β > −1; errors exit 2 with a message).
  Without `-b` the `-k` range n/2 is checked before `-a` is parsed, as before. With `-b`,
  `-a` and `-b` are parsed first, because the range depends on the mode.
- General case: prints all n zeros as `root[l] = value  radius <= r`, l = 0 (largest) …
  n−1 (smallest); `-k` accepts [0, n). Negative values carry a sign. The `-o` file keeps
  its format (index, value with d+5 digits, radius).
- Symmetric case: unchanged (positive zeros, `-k` in [0, n/2)).
- Summary line: a field `b=<reduced fraction>` follows `a=` only when α ≠ β, so symmetric
  summaries are byte-for-byte unchanged. Statuses and exit codes are unchanged.
- Header comment and usage text mention `-b`.

### Errors

Unchanged: exit 0 certified, 1 not certified, 2 invalid arguments, output error or out of
memory. A non-certified general run reports NOT_CERTIFIED / STURM_FAILED /
DIGITS_NOT_CERTIFIED exactly as the symmetric one.

### Cost

The general case computes n roots instead of n/2, so about twice the symmetric time at
the same n and digits; the per-root cost is unchanged (O(n) per Newton step and per
certificate).

## Testing

1. Symmetric regression: the 210-case digit comparison against the original program, and
   byte-for-byte stdout comparison with the current build on a sample of symmetric runs
   (including `-k`, `-o` and tie cases).
2. Independent exact checker for P_n^(α,β): the classical non-monic recurrence
   2n(n+α+β)(2n+α+β−2) P_n = (2n+α+β−1)[(2n+α+β)(2n+α+β−2) x + α² − β²] P_{n−1}
   − 2(n+α−1)(n+β−1)(2n+α+β) P_{n−2} in exact integers, with sign changes for Sturm
   counts; shares no code with the program. For every certified output it verifies the
   rounding (half away from zero), the radius and the index. Grid: α+β = 0, α+β = −1,
   parameters near −1, large and mixed-sign α, β; n = 2 … 2000; d = 1 … 100; all-roots
   and `-k`.
3. Reflection: the output for (β, α) is the exact string mirror of the output for (α, β),
   all roots and digits, including ties.
4. Closed forms: Chebyshev 3rd kind (α = −½, β = ½) zeros cos((k−½)π/(n+½)) and 4th kind
   (α = ½, β = −½) zeros cos(kπ/(n+½)), k = 1 … n.
5. Command line: `-b` parsing and range, `-k` range per mode, `b=` only when α ≠ β, exit
   codes, `-o` with negative values.
6. Adversarial verification workflow (independent checkers plus skeptics) before merging,
   as in the earlier rounds.

*As carried out:*
- The 2009 program was not available. Symmetric regression is instead 18 golden files and
  byte-for-byte comparisons with the build of the unchanged source: 915 runs of stdout,
  stderr and exit code, and 193 runs with the `-o` file.
- n = 1 cannot be run (`-n` ≥ 2). Exact ties were tested at n = 2 and 3: parameters with a
  zero exactly on a tie at d = 1 … 100, with positive ties rounding up and negative ties down,
  in both modes, mirrored.
- Two independent verifiers ran: a numerics checker using the explicit sum formula and its own
  Sturm counts (about 42,000 runs, no wrong certified output), and a rigor review of the
  diff. The review's three low-severity findings were fixed: the `-k` message order, the
  extra bits for α, β both near −1, and the size estimate above.
- Observation, unchanged from the symmetric program: the `-o` value is the certified centre
  rounded to d+5 digits, not a certified correctly rounded zero. Its radius bounds
  |value − zero|.

*Audit follow-up, 2026-10-06:*
- Golden comparisons replace only the correct native `long` order limit with `<N_MAX>`;
  this makes the Linux-generated invalid-order fixture portable to Windows without
  accepting an incorrect diagnostic limit. All other golden fields remain exact except timings.
- The exact recurrence checker validates the decimal format and the complete ordered
  root-index list. General tests verify counts and summary fields for every all-roots and
  single-root run, and retain signed exact ties and a general 100-digit case.
- CTest runs the suite against its own target executable. The harness also discovers
  Windows, POSIX and multi-config CMake build layouts.
- [Repeatable verification](../../verification.md) describes the retained independent
  explicit-polynomial/Sturm verifier, benchmark runner and saved audit reports. The original
  approximately 42,000-run verification remains a historical execution report; the new
  deterministic runner records its own coverage and results.

## Non-goals

- No exact-start special cases for the Chebyshev 3rd/4th kinds in the program (they are
  test references only).
- No Bruns-type index bounds for α ≠ β; the Sturm proof covers it.
- No file split; no changes to the symmetric algorithm, output or statuses.
- No guarantee when the zeros are too small for the fixed-point certificate (α, β both huge
  and nearly equal; see Known limitation): honest failure only.
