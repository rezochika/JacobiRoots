# JacobiRoots compared with Arb, MPSolve and Gil–Segura–Temme

JacobiRoots computes zeros of the Jacobi polynomial $P_n^{(\alpha,\beta)}$ for rational $\alpha,\beta>-1$. A run that exits with status 0 proves three things for each printed value ([method](certified-jacobi-roots.md)):

- an enclosure contains a zero;
- which zero it is;
- the printed decimal is correctly rounded to the requested number $d$ of places after the decimal point. This includes zeros that lie exactly on a rounding midpoint.

A run that cannot finish these proofs still prints values, but exits with status 1. If only the rounding is unproven (DIGITS_NOT_CERTIFIED), or with `-w` only a weight (WEIGHTS_NOT_CERTIFIED, whose zeros are certified), the indices still hold. Otherwise the indices are unproven: each printed interval contains some zero of $P_n^{(\alpha,\beta)}$, not necessarily the labelled one, and the program says so on stderr. The option `-k` selects a single zero, numbered from 0 for the largest. The option `-B` fixes the number of bits in the certificate's fixed-point scale.

This note compares JacobiRoots with three alternatives a reader might use for the same job:

- the Arb ball-arithmetic library, now part of FLINT;
- the MPSolve polynomial root finder;
- the Gauss–Jacobi algorithms of A. Gil, J. Segura and N. M. Temme (GST below).

A later section, [Other related work](#other-related-work), places JacobiRoots among other fast and rigorous methods for Gauss nodes.

The information is current as of 2026-10-06. It covers FLINT 3.6.0 (released 2026-06-29) and its development branch, MPSolve 3.2.3, and GST's GaussQuadrature v1.0.0 with their 2026 paper. Statements about the other systems were checked against their documentation, source code and papers. Arb was run on the same machine as JacobiRoots ([Measurements](#measurements)). MPSolve and the GST codes were not run. Their figures come from their authors and were measured on other hardware.

## Summary

| | JacobiRoots | Arb (FLINT 3.6.0) | MPSolve 3.2 | Gil–Segura–Temme |
|---|---|---|---|---|
| Problem | Zeros of $P_n^{(\alpha,\beta)}$, rational $\alpha,\beta>-1$ | Dedicated: Legendre zeros only. Generic: roots of any integer polynomial, eigenvalues of any complex ball matrix | All complex roots of any univariate polynomial | Gauss–Jacobi nodes and weights, real $\alpha,\beta$ in $(-1,1000]$ |
| Output | Correctly rounded decimal and a radius | Ball: midpoint and radius | Inclusion disc: center and radius (the command line prints the radius only with `-Of`) | Floating-point nodes and weights |
| Accuracy | Absolute: $d$ places after the decimal point | Relative (bits) | Relative (digits) | Relative, about double precision |
| How the result is justified | A posteriori proof for each result, in exact integer and outward-rounded arithmetic | Generic routes: rigorous ball arithmetic. Legendre: ball arithmetic plus Petras's a-priori bounds | A-posteriori Gerschgorin or Newton discs; rounding errors covered by floating-point bounds derived in advance, without interval arithmetic | Iterative path: convergence proved in exact arithmetic. Asymptotic path: expansions without error bounds. Accuracy shown by tests |
| Which zero is it? | Proved: ordered disjoint enclosures, or rigorous Sturm counts, or the Bruns bounds | Legendre: Petras's a-priori theorem. Generic: all $n$ isolated, the caller sorts them | Root counts per cluster of discs; no way to ask for the $k$-th root | Sweep order or expansion index; not checked |
| Decimal rounding | Proved correct, exact ties decided | Last digit may be off by one. Correct rounding needs user code, which cannot settle an exact tie from balls | Significant digits derived from the radius | None: MATLAB doubles, Maple decimal floats |
| Weights | With `-w`: certified, correctly rounded to $d$ significant digits | Legendre only, certified | No | Yes |
| Cost of all $n$ zeros | $O(n^2)$ recurrence steps at the working precision | Legendre: $\tilde O(n^2p)$, or $\tilde O(n)$ at fixed precision [JM18]. Generic: real-root isolation, measured here to grow about as $n^3$; eigenvalues $O(n^3)$ or $O(n^4)$ | $O(n^2)$ per Ehrlich–Aberth sweep; the number of sweeps and precision levels depends on the input | $O(n)$, in double precision |
| Failure signal | Status line and exit code 1 | Legendre: no flag; the ball is still valid but may be wider than asked. Eigenvalues: success flag. Polynomial isolation: no flag; retries at higher precision until isolated (3.6.0 `real_roots` can miss a root at a power-of-two root bound) | Command line exits 0 even when the solver fails; library callers get an error flag | Status flag `ie` in `GJ` |

The comparison leads to these conclusions:

- **Legendre ($\alpha=\beta=0$).** Arb's dedicated routine is the stronger tool. It was 8.7 to 37 times faster for all zeros ($n\le1000$), and about 5,000 times faster for one interior zero at $n=10^6$ (4,900× comparing medians, 5,300× comparing minimum times). Both programs return certified weights; JacobiRoots (with `-w`) rounds them correctly. With the weights, Arb was 17 to 86 times faster for all zeros at $n=1000$ and $3000$, and 146 to 6,600 times faster for one zero at $n=10^5$ and $10^6$. Even perfect use of this machine's 8 cores would not close that gap ([Measurements](#measurements)). Arb prints only faithful digits. Correct rounding needs a short user loop, which always terminates for Legendre, because Legendre zeros are never decimal ties. JacobiRoots adds a ready-made correctly rounded output, an a-posteriori index proof and a failure exit status. On every case measured, the two agreed digit for digit.
- **General $\alpha,\beta$.** None of the other systems has a dedicated certified routine. Arb's generic routes give certified enclosures of all zeros, and sorting them proves each index. Correct rounding from these enclosures needs user code and cannot settle exact ties.
  - **The fastest generic route** is FLINT 3.6.0's real-root isolation of the exact polynomial. It was 1.4 to 8.5 times faster than JacobiRoots up to $n=50$, and 1.4 to 11 times slower from $n=100$ to $n=400$. Its time grew faster with $n$ than JacobiRoots'.
  - **FLINT's development branch** has a faster real-root isolation, which was not measured.
  - **MPSolve** would need one of three inputs:
    - the monomial expansion, which costs about $0.38n$ extra decimal digits of working precision;
    - the Chebyshev basis, which loses no digits but whose error estimate is not rigorous;
    - a custom evaluator whose error bound the user must supply.
- **Double-precision speed.** GST work in a different class: a few microseconds per node and weight in $O(n)$ total, with no certificate.
- **What only JacobiRoots packages.** No released version of the other three produces correctly rounded decimals with exact ties decided. Exact-arithmetic routes can, with user code: rounding exact algebraic numbers in Sage, or FLINT's exact rational roots plus a tie check. Their cost grows quickly with the degree. JacobiRoots packages this for arbitrary rational parameters ([Other related work](#other-related-work)). With `-w` it extends to the Gauss–Jacobi weights, correctly rounded to $d$ significant digits; exact weight ties, possible only with an integer parameter and none known, are left undecided. Beyond Legendre (Arb, Fousse), two earlier works also enclose Gauss weights rigorously, for more general weight functions: Storck (1993), whose treatment of Jacobi weights could not be checked, and Cadiot, Jaquette, Lessard and Takayasu, whose framework is defined for Jacobi parameters $k,m>-1$ and whose released Julia code validates all eigenpairs of the Jacobi matrix together, as intervals, for the integer parameters of their application.
- **JacobiRoots' own limits.**
  - All zeros cost $O(n^2)$. `-j` spreads the independent work over the cores; scaling is limited by available cores, sequential setup and worker overhead ([Measurements](#measurements)).
  - Weights (`-w`) cost $O(n^2)$ like the zeros in all-roots mode. In `-k` mode, tiny endpoint weights need about $\log_2(\Vert v\Vert/\delta)$ extra bits, and that raise keeps all $n$ Newton coefficients at the raised precision: `-n 200000 -a 1000 -b 0 -k 0 -d 20 -w` used 474 MB (26 MB without `-w`), and $n=10^6$ would need about 2.7 GB. Unless $\alpha$ and $\beta$ are integers or half-integers up to $2^{16}$, the integral $\mu_0$ comes from MPFR's lnGamma. For small arguments such as $\alpha=1/3$ its setup costs about 3–4 s at $d=5000$ and 40 s at $d=10^4$, paid on every run and not shown in the summary's timers. Each weight is decided on an exact rational about $|\log_2 w|$ bits long, so huge parameters cost time per weight: about 0.13 s at $\alpha=10^7$, $\beta=0$ ($|\log_2 w|\approx10^7$), against 0.01 s at $\alpha=10^6$.
  - Parameters must be rational.
  - Accuracy is absolute, so zeros very close to 0 get few significant digits. Tiny zeros may not certify at all: for example, $n=5$, $\alpha=10^{400}$, $\beta=\alpha+1$ ends uncertified.

## Three kinds of guarantee

The word "certified" means different things in these systems. Three levels are useful to keep apart:

1. **A-posteriori proof for each result.** The computed output is checked by a mathematical argument whose arithmetic is itself rigorous: exact integers, or outward-rounded intervals and balls. JacobiRoots works at this level for its enclosures, indices and decimal rounding. In Legendre single-root mode it uses Bruns' inequality, but it checks after the fact that its rigorous enclosure lies inside Bruns' bracket. Arb's generic routes also work at this level, for their enclosures and completeness (subject to the 3.6.0 `real_roots` bug noted below).
2. **A-priori bounds.** Correctness follows from a theorem about the algorithm together with a correct implementation of its error bounds; the output itself is not checked. Arb's Legendre routine identifies the root index this way, from Petras's theorem. At low precision its enclosure radius is also Petras's a-priori bound.
3. **Convergence theory and testing.** The iteration is proved to converge in exact arithmetic, and floating-point accuracy is shown by comparison with higher-precision computations. This is the level of GST's iterative path and of the other fast double-precision methods. GST's asymptotic path rests on expansions without error bounds, plus tests.

MPSolve sits between levels 1 and 2. Its inclusion discs come from an a-posteriori argument (Gerschgorin or Newton) about the computed approximations. The rounding errors made in computing those discs are covered by floating-point bounds derived in advance, evaluated without interval arithmetic or directed rounding [KRS16].

Each level suits different uses. Level 3 is standard practice for quadrature in double precision. Levels 1 and 2 matter when values are tabulated, used as reference data, or fed into computer-assisted proofs. The decimal-rounding guarantee matters only when the decimal itself is the deliverable.

## Arb (FLINT)

Arb is F. Johansson's library for midpoint-radius ("ball") arithmetic [Joh17]. Since FLINT 3 it ships inside [FLINT](https://flintlib.org/), under LGPL-3.0-or-later. A ball result contains the exact result for every choice of points in the input balls.

### Legendre zeros

The function [`arb_hypgeom_legendre_p_ui_root(res, weight, n, k, prec)`](https://flintlib.org/doc/arb_hypgeom.html) encloses the $k$-th zero of $P_n$. Zeros are numbered in decreasing order, which is also JacobiRoots' `-k` convention. On request it also encloses the Gauss–Legendre weight. The function appeared in Arb 2.12 (2017). Johansson and Mezzarobba describe the method [JM18]:

- **Initial enclosure.** An asymptotic starting value and Newton steps, with Petras's a-priori error bounds [Pet99].
- **Refinement.** At high precision, interval Newton steps at doubling precision. At low precision the a-priori enclosure is returned as it is; that covers every 16-digit run below.
- **Evaluating $P_n$.** One of three methods, chosen automatically:
  - a fixed-point three-term recurrence with a proved error bound;
  - hypergeometric series at 0 or at 1;
  - an asymptotic series for large $n$.

  Each series comes with rigorous truncation bounds.

Three points matter for the comparison.

- **Root index.** The routine knows which zero it found from Petras's theorem. It does no Sturm or sign count afterwards. JacobiRoots, in Legendre single-root mode, checks its own enclosure against Bruns' bracket after the fact. It falls back to rigorous Sturm counts when that check fails. In all-roots mode it proves completeness from $n$ ordered disjoint enclosures.
- **Failure signal.** The C function returns no status. If interval Newton stops contracting, it returns the wider ball it has. That ball is still a valid enclosure, but the caller must check its radius. JacobiRoots reports a status and exits with code 1.
- **Cost.** JM18 give $\tilde O(np)$ per node and $\tilde O(n^2p)$ for all nodes in general, and $\tilde O(n)$ at fixed precision. The [measurements](#measurements) show how this plays out:
  - **Interior zeros at 197 bits** cost about the same at $n=10^4$, $10^5$ and $10^6$: 0.45 to 0.6 ms for the first call in a fresh process.
  - **The few dozen zeros nearest each end** (more than 30 and fewer than 100) cost $O(n)$.
  - **JacobiRoots** spends $O(n)$ on every evaluation, for every zero.

  So Arb's single-root advantage grows with $n$ for interior zeros, from 67 times at $n=10^4$ to about 5,000 times at $10^6$. Near the endpoints both programs cost $O(n)$, yet Arb was still 61 to 168 times faster. Its work per zero is also much cheaper, for reasons that were not profiled.

### General $\alpha,\beta$

FLINT has no routine for Jacobi zeros or Gauss–Jacobi nodes, in 3.6.0 or on its development branch. JM18 list other families as future work. They suggest the main obstacle might be large-degree expansions with suitable error bounds. Such bounds have since appeared for Jacobi polynomials, with conditions on the parameters and the region [Nem, HLWW]. For general parameters Arb offers several generic certified routes.

1. **Real roots of the exact polynomial.** `arb_fmpz_poly_real_roots` is new in 3.6.0. It returns disjoint enclosures of all real roots of an integer polynomial. That proves completeness, apart from a 3.6.0 bug described below.
   - python-flint does not wrap it, so it was measured through ctypes on python-flint's bundled FLINT library.
   - This was the fastest Arb route for general parameters. Against JacobiRoots it was:
     - 1.4 to 8.5 times faster up to $n=50$. At $n=20$ most of JacobiRoots' time is its 6 ms process start-up, which the Arb times exclude.
     - 1.4 to 1.7 times slower at $n=100$;
     - 3.6 to 4.1 times slower at $n=200$;
     - 8.4 to 11 times slower at $n=400$.

     These ranges cover $d=16$ and $d=100$. Between $n=200$ and $400$ its time grew roughly as $n^{3.1}$ to $n^{3.3}$, and JacobiRoots' as $n^{1.9}$ ($n^{2.0}$ without its process start-up).
   - FLINT's development branch has changes not yet released (PR [#2855](https://github.com/flintlib/flint/pull/2855), merged 2026-09-27):
     - real-root isolation chooses among Sturm bisection (degree 63 and up), certified sign changes, and the Vincent–Collins–Akritas method. The PR reports Legendre isolation 5.1 times faster at degree 256, and `arb_fmpz_poly_real_roots` 2 to 3 times faster at degree 512;
     - it fixes 3.6.0 bugs that could miss a root at a power-of-two root bound or loop for a very long time near an endpoint.

     Neither 3.6.0 failure occurred in these measurements: every root count matched JacobiRoots'.
2. **Complex roots of the exact polynomial.** `arb_fmpz_poly_complex_roots` (python-flint `fmpq_poly.complex_roots`) isolates all complex roots. In 3.6.0 this was slower than the real-root route; the development branch isolates real roots first.
3. **Eigenvalues of the Jacobi matrix.**
   - `acb_mat_eig_simple` (van der Hoeven–Mourrain) costs $O(n^3)$.
   - `acb_mat_eig_simple_rump` costs $O(n^4)$.

   Both prove that the eigenvalues are simple and return isolating complex balls in no particular order. FLINT has no real symmetric or tridiagonal ball eigensolver.
4. **A user-written interval Newton.** `arb_hypgeom_jacobi_p` evaluates the polynomial in ball arithmetic, and interval Newton can be built on it. This proves that exactly one zero lies in an interval, but not *which* zero it is.
   - **Near $x=1$** it was very fast. There the hypergeometric series in $(1-x)/2$ converges in a few terms. Points near $x=-1$ were not measured; one would use the reflection $P_n^{(\alpha,\beta)}(x)=(-1)^nP_n^{(\beta,\alpha)}(-x)$.
   - **At interior zeros** for large $n$, the ball enclosure of $P_n'$ over the starting interval was so wide that it contained 0, so the plain interval-Newton step failed. Extra precision did not help (tried up to 3,152 bits at $n=1000$).
   - **An adaptive variant** first takes point Newton steps, then one interval step on a tight interval. It worked, but needed precision growing with $n$, because the point evaluation itself loses about $2.9n\thinspace\mathrm{asinh}\sqrt{(1-x)/2}$ bits to cancellation. For $\alpha=7/3$, $\beta=-9/10$, $k=n/4$ and $d=50$ it took:

     | $n$ | Precision | Time | JacobiRoots |
     |---|---|---|---|
     | $10^3$ | 3,152 bits | 50 ms | 11 ms |
     | $10^4$ | 25,216 bits | 10 s | 54 ms |
     | $10^5$ | unresolved at 201,728 bits after 15 minutes | | 0.5 s |

`acb_poly_find_roots` and `arb_calc_isolate_roots` are further generic routes that were not measured. The exact polynomial's integer coefficients grow with $n$ at a rate that depends on the parameters. At $n=400$ the largest coefficient of the primitive integer polynomial has about 900 bits for Legendre, 510 for $\alpha=\beta=3/2$, 2,100 for $\alpha=1/2$, $\beta=-1/3$, and 3,500 for $\alpha=7/3$, $\beta=-9/10$.

### Decimal output and rounding ties

In 3.6.0, `arb_get_str` prints a midpoint that is correct to within one unit in the last printed place, followed by the radius. It does not round the exact value correctly. Two kinds of tests show what that means in practice:

- **At matching precision.** Arb balls computed at the decimal precision and printed with `arb.str` had a wrong last digit for 2 or 3 of the 50 positive Legendre zeros at $n=100$.
- **With 30 or more guard bits.** All printed digits were right. Nothing guarantees that, though.

Correct rounding from balls means refining until both ends of the ball round the same way. That always terminates for an irrational zero, and never for an exact tie. A ball that contains a decimal midpoint cannot prove which side the zero is on, unless the ball shrinks to the midpoint exactly.

- **A non-dyadic tie.** $P_2^{(0,4/7)}=\frac{1}{49}(20x-13)(5x+2)$ has the zero $13/20=0.65$. No Arb route decided its one-place rounding at any precision up to 16,384 bits. JacobiRoots prints `0.7`, and for the reflected parameters `-0.7`.
- **A dyadic tie.** For the zero $1/4$ of $P_2^{(7/10,-1/2)}$, the complex-root route sometimes returned the exact ball `0.25 +/- 0`. Whether it did depended on where Newton's midpoint happened to land. The real-root route returned an inexact ball containing $1/4$.

Ties can occur only at rational zeros. So exact rational root finding (`fmpz_poly_factor`, or python-flint `fmpq_poly.roots()`) or FLINT's exact algebraic numbers (`qqbar`) can settle them with user code. FLINT's development branch adds a [decimal module](https://flintlib.org/doc/decimal.html), committed 2026-09-29 and not yet released:

- **`decfloat_set_round_qqbar`** converts an exact algebraic number to a correctly rounded decimal, checking exact ties. It counts significant digits.
- **`arb_get_str`** now rounds the ball's midpoint with ties away from zero. That still does not correctly round the enclosed value.

FLINT recommends `qqbar` for moderate degrees, up to about 100. JacobiRoots rounds to a fixed number of decimal places. It decides ties with an exact integer Sturm sequence at the midpoint, which is limited to $2^{24}$ bits.

For Legendre polynomials exact ties cannot occur. By parity, a rational zero $\pm r\ne0$ would give $P_n$ a factor $x^2-r^2$. CH, citing Wahab, rule out such quadratic factors for the large degrees they treat [CH]. Small degrees can be checked directly: an exact rational-root search finds no nonzero rational zero of $P_n$ for $n\le60$.

### What JacobiRoots could take from Arb

- **Asymptotic evaluation with rigorous bounds.** Arb evaluates $P_n$ by asymptotic series with rigorous error bounds. That is why its single-root advantage grows with $n$.
- **Certified weights.** Arb certifies Gauss–Legendre weights. JacobiRoots now certifies Gauss–Jacobi weights with `-w` ([method](certified-jacobi-roots.md#quadrature-weights)). Its single-root bound pays about $\log_2(\Vert v\Vert/\delta)$ extra bits for tiny endpoint weights. Those occur only for large $\alpha$ or $\beta$, which Arb's Legendre routine does not cover. For Legendre, `-k -w` needed no such raise in the cases measured: `-n 1000000 -k 0 -d 50 -w` kept $B=263$, as without `-w`.

## MPSolve

MPSolve approximates all complex roots of a univariate polynomial. Bini and Fiorentino introduced it [BF00], and Bini and Robol rebuilt it around secular equations for version 3 [BR14]. It is a C library and command-line tool, licensed GPL-3.0-or-later, and the [current version](https://numpi.dm.unipi.it/software/mpsolve) is 3.2.3. It accepts four kinds of input:

- monomial coefficients, dense or sparse;
- the Chebyshev basis (since 3.1.0);
- secular equations;
- user-defined polynomials, supplied as C callbacks.

Coefficients can be integer, rational or floating point, real or complex.

**Method.** MPSolve runs Ehrlich–Aberth simultaneous iteration, starting from circles given by the Newton polygon. Precision rises in stages: double, then double with an extended exponent, then GMP floats. Only roots and clusters that are not yet resolved get more precision. The command line's default algorithm for dense input is "secsolve"; the library's default is "unisolve". Secsolve keeps rebuilding a secular equation whose nodes $b_i$ are the current approximations. Gerschgorin's theorem then gives discs $B(b_i,n|a_i|)$, where $a_i$ are the secular equation's coefficients.

**Guarantee.** The output is a set of inclusion discs. Their union contains all roots, and every connected component of $k$ discs contains exactly $k$ roots. The discs come from an a-posteriori argument about the computed approximations: Gerschgorin's theorem for the secular equation, or Newton radii. The rounding errors made in computing them are covered by floating-point bounds derived in advance, with no interval arithmetic or directed rounding. Kobel, Rouillier and Sagraloff describe it this way and note that it depends on a carefully matched round-off analysis [KRS16]. Two cases are weaker still:

- for user-defined polynomials, the guarantee rests on error bounds that the user supplies;
- the Chebyshev evaluator's error estimate ignores the size of the coefficients.

The radii are therefore less robust than Arb's or JacobiRoots', whose arithmetic is itself rigorous. MPSolve is nonetheless widely regarded as reliable in practice.

**Which root.** MPSolve always solves for all roots at once and sorts them by real part. There is no mode that certifies just the $k$-th root. It can detect real roots (`-Dr`) only for isolated discs of polynomials with integer monomial coefficients. Rational, floating-point, Chebyshev and user-defined inputs are rejected.

**Output.**

- **Default format.** Each real and imaginary part is printed with about $-\log_{10}(r/|c|)+1.5$ significant digits, truncated and capped by the output precision. Here $r$ is the radius and $c$ the component. The conversion goes through GMP floats.
- **`-Of` format.** Every stored digit is printed, together with the radius.
- **Rounding.** There is no correctly rounded output and no handling of rounding midpoints.
- **Accuracy.** Under the "approximate" goal (`-Ga -o d`) the relative radius is brought below about half of $10^{-d}$. Under the default "isolate" goal, `-o` only limits how far refinement goes. MPSolve's accuracy is relative and JacobiRoots' is absolute; neither subsumes the other.

**Failures.** The command line exits with status 0 even when the solver reports an error. It then prints the error and no roots. Library callers can check `mps_context_has_errors`. Secsolve has no cap on precision, so hard inputs can run for a very long time or exhaust memory (issue [#50](https://github.com/robol/MPSolve/issues/50)).

**Jacobi polynomials.** MPSolve has no Legendre or Jacobi basis. Its own Legendre, Chebyshev, Hermite and Laguerre test polynomials (degrees 20 to 320) are monomial expansions. There are three ways to supply a Jacobi polynomial.

- **The monomial form.** It loses about $\log_{10}\bigl(\sum_k|c_k|/\max_{[-1,1]}|P_n|\bigr)$ decimal digits to cancellation, which must be carried as extra working precision:

  | | $n=20$ | $n=80$ | $n=320$ |
  |---|---|---|---|
  | Legendre | 6.7 | 29.4 | 121.0 |
  | $\alpha=7/10$, $\beta=-1/2$ | 5.9 | 28.2 | 119.3 |

  That is about $0.38n$ digits.
- **The Chebyshev basis.** For rational parameters the Chebyshev coefficients are rational. In every case checked (four parameter pairs, $n$ up to 160) they all had one sign, so there is no cancellation at all. However, MPSolve's Chebyshev error estimate ignores the coefficient sizes, the type is single-threaded, and real-root detection is rejected.
- **A C callback** that evaluates the three-term recurrence, as MPSolve's Mandelbrot example does for its own recurrence. The user must derive and code a rigorous error bound, and real-root detection is not available.

**Speed.** Bini and Robol solved their degree-320 Legendre test polynomial to 10 significant digits in 1.57 s with single-threaded secsolve [BR14, Table 5]. Multithreaded secsolve took 0.28 s, on the paper's machine with two 6-core processors. JacobiRoots needs 78 ms for the 160 positive zeros to 10 decimal places, on the machine described below. The two figures are not comparable, for four reasons:

- the hardware differs;
- MPSolve finds all complex roots from the coefficients;
- it does not use parity;
- relative and absolute digits differ.

The project page reports a Mandelbrot polynomial of degree 2,097,151 solved in about ten days.

**Relation to JacobiRoots.** MPSolve is far more general: complex and multiple roots, clusters, degrees in the millions, threads, and several language bindings. JacobiRoots exploits structure that MPSolve cannot see:

- the zeros are real, simple and interlaced;
- the symmetric tridiagonal matrix is known exactly;
- Sturm counts are available.

This lets it identify single roots, round decimals correctly, and avoid any polynomial basis. There is little in MPSolve's algorithm that JacobiRoots needs; MPSolve shows the price of generality for this problem.

## Gil–Segura–Temme

Gil, Segura and Temme have developed two families of methods for Gauss–Jacobi nodes and weights. A 2026 paper combines them, with public code.

- **Iteration-free asymptotics** [GST19]. Write $x=\cos\theta$ and $\kappa=n+(\alpha+\beta+1)/2$.
  - **Interior nodes:** an expansion in elementary functions, whose leading term is the Gatteschi–Pittaluga approximation $\theta_0$.
  - **Near the endpoints:** a Bessel-type expansion, $\theta\approx j_{\alpha,m}/\kappa$.

  Each node costs $O(1)$. GST19 report nearly double-precision relative accuracy for $n\ge100$ and $-1<\alpha,\beta\le5$. A separate paper [GST21b] gives elementary expansions for large degree *and* large parameters. They are meant as starting values for iteration (absolute errors of about $10^{-8}$ to $10^{-12}$ in its examples), and `GJ` does not use them.
- **Iteration** [GST21a]. Segura's fourth-order fixed-point method [Seg10] is applied to the Jacobi differential equation written as $Y''+\Omega(z)Y=0$ (Liouville normal form), in the variable $x=\tanh z$. Each step is $T_j(z)=z-\arctan_j\bigl(\sqrt{\Omega}\thinspace Y/Y'\bigr)/\sqrt{\Omega}$. The branch $\arctan_j$ shifts by $j\pi$ for nonpositive arguments, where $j$ is the sweep direction.
  - $Y/Y'$ comes from local Taylor series generated by the differential equation.
  - Sweeps start at the maximum of $\Omega$.
  - When $\alpha$ or $\beta$ is negative, the nodes nearest that endpoint are refined in $\theta$, using a continued fraction.
  - A theorem guarantees that, starting from one zero, the iteration converges monotonically to the next one, so no zero is skipped. The authors call this "certified convergence". It holds in exact arithmetic.
- **Combined algorithm and software** [GST26]. The GPL-3.0 repository [NumericalQuadrature/GaussQuadrature](https://github.com/NumericalQuadrature/GaussQuadrature) (v1.0.0, 2025) provides three things.
  - **MATLAB `[x,w,ie]=GJ(n,a,b,me)`** in double precision, for $\alpha,\beta$ in $(-1,1000]$ and $n\le10^6$. Some weights underflow to zero when the parameters exceed about 30 at large $n$. By default `GJ` chooses its method as follows:
    - a table and Bogaert's formulas for Legendre;
    - closed forms when $|\alpha|=|\beta|=1/2$;
    - Golub–Welsch for $n<10$;
    - the asymptotic expansions when $n>250$ and $\alpha^2+\beta^2<\min(4(n-195)/55,2400)$;
    - the iteration otherwise.
  - **Maple `gegenbauer.mpl`** in arbitrary precision, for $\alpha=\beta$ only.
  - **Gauss–Hermite and Gauss–Laguerre codes.**

**Guarantee.** The evidence for accuracy is empirical: comparisons with quadruple precision, Chebfun's `jacpts`, and Golub–Welsch in Maple at 40 to 140+ digits. The code stops iterations and joins sweeps by relative and absolute tolerances. On the iterative path, nothing checks that exactly $n$ distinct nodes were produced. There is no enclosure.

**Accuracy.**

- **Nodes** reach nearly double-precision relative accuracy, except possibly one node at or near 0.
- **Weights.** The iterative method's weight accuracy degrades slowly with $n$, which is why `GJ` switches to asymptotics for large $n$. For the combined `GJ`, the worst relative weight error is about $10^{-10}$ to $10^{-9}$ ($n<10^4$, $\alpha,\beta\le100$). It occurs mostly in the smallest extreme weights.
- **Arbitrary precision.** For the Gegenbauer case $\alpha=\beta=-0.8$, up to 1,024 digits and $n=10^5$, the iteration averaged 2 to 6.4 steps per node.

**Speed.** `GJ` takes about 1 to 2.5 µs per node and weight for $100\le n\le2000$ and $\alpha,\beta\le10$, in MATLAB on an Intel i7-1355U. That is about 4 to 40 times faster than Chebfun's `jacpts` [GST26, Fig. 6]. For orientation only, since the hardware and language differ, JacobiRoots needs about 2.0 ms per zero at $n=1000$, $d=16$, $\alpha=1/2$, $\beta=-1/3$. That is about three orders of magnitude slower per zero at this $n$, and the gap grows with $n$, because JacobiRoots' cost per zero is $O(n)$. In exchange, JacobiRoots proves its values correctly rounded to 16 decimal places, and with `-w` also certifies the weights.

**Relation to JacobiRoots.** The two are complementary.

- **Shared starting value.** JacobiRoots' double-precision start $\cos\bigl(\pi(4l+2\alpha+3)/(4n+2\alpha+2\beta+2)\bigr)$, where $l$ is its 0-based index from the largest zero, equals $\cos\theta_0$, GST's leading term. Here $l=n-k$, where $k$ is GST's 1-based index counted from the smallest zero. The exceptions are $\alpha=\beta=\pm1/2$, where JacobiRoots uses exact Chebyshev starts.
- **Better starts.** For moderate $\alpha$ and $\beta$, GST's next term $\theta_1$ and their Bessel-type endpoint values could supply better double-precision starts. JacobiRoots' Sturm-safeguarded search costs $O(n)$ per iteration and would stay as the fallback for large parameters.
- **Fast candidates, rigorous checks.** JacobiRoots' certificate accepts any candidate, so GST nodes could serve as candidates. They could be certified as they stand to about double precision, or refined by multiprecision Newton for larger $d$. The certificate itself costs $O(n)$ per zero, so certifying all zeros remains $O(n^2)$.
- **Reference values.** JacobiRoots can produce certified reference values for testing codes like GST's at chosen $n$, $\alpha$ and $\beta$.

## Other related work

**Fast double-precision methods.** These run in $O(n)$ or $O(n^2)$, and their accuracy is established empirically:

- Golub–Welsch eigenvalues of the Jacobi matrix [GW69];
- Glaser–Liu–Rokhlin ODE stepping [GLR07];
- Hale–Townsend asymptotics with Newton [HT13], the default for $n\ge100$ in Chebfun's `jacpts`;
- Bogaert's iteration-free Gauss–Legendre formulas [Bog14].

**Rigorous Gauss–Legendre.**

- **Petras** proved error bounds for Newton iterates [Pet99].
- **Fousse** isolates the zeros with the Uspensky method and refines them by multiple-precision interval Newton [Fou07]. His error analysis requires nodes and weights rounded to nearest in binary. That makes his work the closest precedent for correctly rounded rigorous Gauss nodes, for Legendre and in binary.
- **Johansson and Mezzarobba** wrote the routine in Arb [JM18].

**Rigorous Gauss–Jacobi.**

- **Storck** (1993) encloses Gauss nodes and weights for general weight functions, via enclosures of the orthonormal polynomials [Sto93]. Only a summary of the paper could be checked, so it is unknown how it treats Jacobi weights.
- **Cadiot, Jaquette, Lessard and Takayasu** enclose the eigenpairs of the Jacobi matrix with a Newton–Kantorovich argument [CJLT]. Their framework is defined for Jacobi parameters $k,m>-1$ (their Definition 2.1); Remark 2.3 specializes the normalization integral to non-negative integers and notes the Gamma-function extension for other parameters, and their numerical examples use $k=m=1$. Their released Julia code ([ZernikePolynomials.jl](https://github.com/matthieucadiot/ZernikePolynomials.jl), MIT; function `passage_matrix`) validates all eigenpairs of the Jacobi matrix together in BigFloat interval arithmetic and computes the normalization with factorials, that is, for integer parameters; its output is intervals, not rounded decimals. They report that evaluating the recurrence in interval arithmetic overestimates badly. JacobiRoots avoids this for its enclosures by bounding the residual with exact integer arithmetic. Its Sturm counts do run the pivot recurrence with outward rounding, with extra precision and an "undecided" outcome if the intervals grow too wide.
- **Brzeziński** computes Gauss–Jacobi rules in MPFR without a certificate [Brz18].

**Verified eigenvalues.** Two results underlie JacobiRoots' certificates:

- **The residual bound** $\min_j|\lambda_j-c|\le\Vert Av-cv\Vert/\Vert v\Vert$ for symmetric $A$. JacobiRoots bounds this rigorously with exact integer arithmetic, using integer enclosures of the irrational off-diagonal entries.
- **Sylvester's law of inertia** for Sturm (pivot) counts. JacobiRoots makes these counts with outward rounding. Demmel, Dhillon and Ren analyse when such counts are monotonic in plain floating point [DDR95]; outward rounding sidesteps that question.

For general matrices, Rump's verification methods enclose eigenpairs by fixed-point (Krawczyk-type) arguments rather than residual bounds. INTLAB's `verifyeig` encloses one eigenpair or cluster in $O(n^3)$ [Rum10]; `verifyeigall` encloses all of them in $O(n^3)$ [Rum22]. No published work was found that certifies Jacobi-matrix eigenvalues with an exact-integer residual of JacobiRoots' kind.

**Exact real-root isolation.** Several methods isolate all real roots of an exact polynomial rigorously:

- Descartes/Uspensky [RZ04];
- ANewDsc [SM16, KRS16];
- PARI's `polrootsreal`, Sage's `real_roots`, Mathematica's `RootIntervals`, and Maple's `RootFinding:-Isolate`.

None of them documents correctly rounded decimal output:

- Maple documents at most 0.6 units in the last place.
- Sage's `?` notation means the last digit may be off by one.
- PARI documents relative accuracy.

Exact algebraic numbers can be rounded exactly with user code:

- **Sage:** `round` on `AA` values is exact and rounds ties away from zero. Scaling by $10^d$ gives JacobiRoots' rule.
- **FLINT:** `qqbar_floor`.
- **Mathematica:** `Round` on a `Root` object breaks ties toward even, and for exact input relies on numerical approximation bounded by `$MaxExtraPrecision`.

All of these need exact arithmetic on $P_n$, whose coefficients grow with $n$.

**Conclusion of the search.** No ready-made tool or paper was found that produces rigorously certified, correctly rounded decimal zeros of $P_n^{(\alpha,\beta)}$ for general rational $\alpha,\beta$, with exact ties decided, beyond moderate degree. The closest are:

- **Exact-arithmetic routes.** Sage's exact algebraic numbers, or FLINT's exact polynomial isolation plus a rational-root check for ties, give the same output with a little user code. Their cost grows quickly with the degree.
- **Arb for Legendre.** It certifies enclosures, but has no built-in correct decimal rounding in either the released or the development version. A short refinement loop in user code suffices, because Legendre zeros cannot be decimal ties.
- **Fousse for Legendre.** It gives rigorous correct rounding in binary.
- **GST.** They are fast, but their guarantee is convergence in exact arithmetic on the iterative path.

For the weights, Storck (1993) and Cadiot, Jaquette, Lessard and Takayasu (a framework for real parameters; released code for integer parameters, all nodes at once, interval output) also produce rigorous enclosures; no tool was found that rounds Gauss–Jacobi weights correctly for general rational parameters.

## Directions suggested by the comparison

1. **Index brackets beyond Legendre.** [DLMF 18.16.2](https://dlmf.nist.gov/18.16#ii) gives $(m-\tfrac12)\pi/(n+\tfrac12)\le\theta_{n,m}\le m\pi/(n+\tfrac12)$, where $x_{n,m}=\cos\theta_{n,m}$ and $m=k+1$. This holds for $\alpha,\beta$ in $[-\tfrac12,\tfrac12]$ only; outside that square DLMF gives only one-sided bounds.
   - **What it gives.** The brackets are pairwise disjoint, so an enclosure inside bracket $m$ proves its index without Sturm counts, as the Bruns shortcut now does for Legendre.
   - **A limit at the corners.** At $(\alpha,\beta)=(\mp\tfrac12,\pm\tfrac12)$ the bounds hold with equality, so near those corners the test can fail and Sturm counts remain the fallback.
   - **Expected gain.** Inside the square, Sturm certification took about 1.3 times the Bruns time ($\alpha=1/2$, $\beta=-1/3$ against Legendre, $n=1000$, $d=10^4$, single zero).
2. **Asymptotic evaluation with rigorous bounds.** This is Arb's approach for Legendre, and error bounds for Jacobi expansions now exist [Nem, HLWW], within parameter and region limits. To make a single interior zero at large $n$ cost nearly the same for every $n$, two more pieces are needed: a certificate that avoids the $O(n)$ recurrence, such as interval Newton on the asymptotic evaluation, and an a-priori index bracket such as item 1. This is the largest change on this list.
3. **Certified weights.** Implemented after this comparison as `-w`: the classical product formula over the certified enclosures in all-roots mode, and an eigenvector (sin θ) bound with a Sturm-proved gap in `-k` mode ([method](certified-jacobi-roots.md#quadrature-weights)).
4. **Better starting values.** GST's $\theta_1$ correction and Bessel-type endpoint values could supply starts in $O(1)$ per zero for moderate parameters, with the present search as fallback. The certificate dominates all-roots runs (67 to 86% of the time), so the overall gain is moderate.
5. **Parallel roots.** Implemented as `-j`: in all-roots mode candidates, certificates, refinement rounds and `-w` weight passes run on several workers (threads with a thread-safe MPFR, otherwise processes). Workers return exact results; all decisions and output remain in the main process, preserving the output contract for every `-j` ([verification](verification.md#parallel-backends--j)). Calibration is recorded in [Measurements](#measurements). For the historical Legendre measurements below, even a perfect 8-fold speed-up would leave JacobiRoots 2 to 11 times slower than Arb on one core; the gain matters more for general $\alpha,\beta$. In `-k` mode only work inside one zero could be split, such as the residual's $n$ terms or the recurrence as products of 2×2 matrices; this remains unimplemented.
6. **Relative accuracy.** All the other systems work to relative accuracy. An option to certify a given number of significant digits would serve zeros near 0, which now get few significant digits or fail to certify.

## Measurements

**Setup.**

- **Hardware and system:** Intel i9-11900K, 32 GB, Windows 11.
- **JacobiRoots:** commit `c4fb7c0`, built with GCC 15.2 `-O3`, GMP 6.3.0 and MPFR 4.2.2.
- **Arb:** python-flint 0.9.0 (FLINT 3.6.0) on Python 3.14. FLINT's `arb_fmpz_poly_real_roots` was called through ctypes on the FLINT library that python-flint bundles.
- **Threads:** both programs run single-threaded in these historical comparisons (the JacobiRoots serial path, equivalent to current `-j 1`; current parallel calibration is below).
- **JacobiRoots times:** a fresh process for every run, including about 6 ms of process start-up.
- **Arb times:** the first call in a fresh Python process after `import flint`. They exclude the roughly 80 ms of Python start-up and import, and the exact construction of the input polynomial.
- **Statistics:** times are the minimum over several runs.
  - Cases under about 1 s have five to seven samples, except JacobiRoots at $n=200$ and $400$, which has four.
  - Arb routes taking longer have one to three.

  This biases the slowest ratios slightly in JacobiRoots' favour.
- **The `real_roots` pass:** three samples per case, including cases under 1 s. FLINT's library was loaded through ctypes, without `import flint`. The precision stayed at its starting value, and every rounding was decided there.
- **Load:** the machine was not idle. During the logged re-timing pass, load was 11–36% CPU and single runs varied by up to a factor of 2. Load during the first grid run was not logged; its times differ from the re-runs by up to a factor of 2.6.
- **Arb precision:** it started at $\lceil d\log_2 10\rceil+30$ bits and was doubled when some zero's $d$-place rounding was undecided or the route failed.

Every Arb enclosure was converted exactly to rationals and compared with JacobiRoots' printed value and radius. All 7,454 comparisons in the grid, 17,265 more in a second timing pass, and 1,540 for `real_roots` overlapped. Wherever an Arb ball decided the correctly rounded value, it matched JacobiRoots' digits exactly. The harness scripts are not part of this repository.

**Legendre, positive zeros, all-roots mode** (Arb: `legendre_p_root`):

| $n$ | $d$ | JacobiRoots | Arb | Ratio |
|---|---|---|---|---|
| 100 | 100 | 19.6 ms | 2.25 ms | 8.7× |
| 1000 | 16 | 0.69 s | 18.6 ms | 37× |
| 1000 | 100 | 1.21 s | 59.5 ms | 20× |
| 1000 | 1000 | 11.33 s | 0.493 s | 23× |

Weights are timed in a later pass below.

**Legendre, one zero, $d=50$** (JacobiRoots `-k`):

| $n$ | $k$ | JacobiRoots | Arb | Ratio |
|---|---|---|---|---|
| $10^4$ | 0 | 31.1 ms | 0.51 ms | 61× |
| $10^6$ | 0 | 2.41 s | 14.3 ms | 168× |
| $10^6$ | 250000 | 2.38 s | 0.45 ms | 5,300× (4,900× by medians) |

**Legendre with weights** (a later pass, 2026-10-07). JacobiRoots `-w` was timed against python-flint's `arb.legendre_p_root(n, k, weight=True)`, and both again without weights. The setup differs from the one above:

- **JacobiRoots:** commit `5fb6e43`, with `-q`, which still computes every rounded value but prints only the summary. Times include about 12 ms of process start-up.
- **Arb:** the first call in a fresh process, at $\lceil d\log_2 10\rceil+30$ bits. Every ball decided its rounding at that precision.
- **Statistics:** medians of 5 fresh processes (3 for JacobiRoots at $n=3000$, $d=1000$). Before each run the script waited until total CPU load over 1 s was below 12%. Both programs used one core.

| $n$ | $d$ | Zeros | JacobiRoots `-w` | without `-w` | Arb, weights | without | Ratio |
|---|---|---|---|---|---|---|---|
| 100 | 100 | all | 27.2 ms | 25.6 ms | 2.90 ms | 2.23 ms | 9.4× |
| 1000 | 16 | all | 0.816 s | 0.702 s | 27.4 ms | 19.6 ms | 30× |
| 1000 | 100 | all | 1.52 s | 1.24 s | 84.7 ms | 61.2 ms | 18× |
| 1000 | 1000 | all | 12.36 s | 11.39 s | 0.708 s | 0.498 s | 17× |
| 3000 | 16 | all | 7.31 s | 6.17 s | 85.1 ms | 57.8 ms | 86× |
| 3000 | 100 | all | 13.37 s | 10.97 s | 0.257 s | 0.183 s | 52× |
| 3000 | 1000 | all | 111 s | 102 s | 5.46 s | 3.38 s | 20× |
| $10^4$ | 100 | $k=0$ | 48.2 ms | 43.5 ms | 0.60 ms | 0.57 ms | 80× |
| $10^4$ | 100 | $k=2500$ | 48.6 ms | 43.5 ms | 0.69 ms | 0.58 ms | 71× |
| $10^6$ | 16 | $k=0$ | 2.24 s | 1.92 s | 13.5 ms | 11.4 ms | 167× |
| $10^6$ | 16 | $k=250000$ | 2.21 s | 1.89 s | 0.49 ms | 0.49 ms | 4,500× |
| $10^6$ | 100 | $k=0$ | 3.54 s | 3.64 s | 19.6 ms | 17.9 ms | 180× |
| $10^6$ | 100 | $k=250000$ | 3.45 s | 2.92 s | 0.53 ms | 0.53 ms | 6,600× |

The ratio divides JacobiRoots' `-w` time by Arb's time with weights. It sets a whole JacobiRoots process against Arb's compute time alone, without Python start-up and `import flint`. Counted as whole processes (about 95 ms for Python with Arb), JacobiRoots was 2 to 7 times faster wherever it finished in under about 50 ms, as in `-k` mode at $n=10^4$. The interior ratios rest on Arb times of about 0.5 ms, mostly first-call overhead; a repeat measurement gave 5,800× instead of 6,600×. Arb balls were converted exactly to rationals, and both ends had to round alike: to $d$ places for zeros, to $d$ significant digits for weights. All printed digits agreed: 7,246 zeros with their weights from `-w` runs, including the zero 0 and its weight in five runs with odd $n$, and 7,241 zeros without `-w`. Every JacobiRoots run exited with code 0.

**What the weights cost**, over the full grid:

- **All zeros, $n\ge1000$:** they added 9 to 23% to JacobiRoots' time and 38 to 61% to Arb's.
- **One zero, $n\ge10^5$:** they added 16 to 18% to JacobiRoots' time. Arb's rose 8 to 18% at $k=0$ and stayed within the noise (−1 to +7%) at $k=n/4$. One case ran 3% faster with `-w`: $n=10^6$, $d=100$, $k=0$. That zero lies $3.3\cdot10^{-104}$ from a rounding midpoint. Without `-w` its enclosure contained the midpoint, which then needed a Sturm count.
- **JacobiRoots' extra precision:** `-w` raises the working precision. All-roots runs work 8 to 24 bits higher. In `-k` mode Newton runs at the certificate's precision $B$: 150 instead of 86 bits at $d=16$, 429 instead of 365 at $d=100$. $B$ itself is unchanged.

**Interpretation.** For Legendre, Arb's dedicated routine is much faster with weights as without. At $n=1000$ and $3000$ it computed all zeros and weights 17 to 86 times faster. For one zero at $n=10^5$ and $10^6$ it was 146 to 180 times faster at $k=0$ and 495 to 6,600 times faster at $k=n/4$. Its interior zeros cost about the same at every $n$, while JacobiRoots' cost grows linearly. In these historical serial measurements, even ideal parallelism on the 8-core CPU would not change the ranking. JacobiRoots' Newton and certificate steps are independent across zeros; current `-j` parallelizes them and the subsequent all-roots weight passes. A hypothetical perfect 8-fold speed-up of these historical timings would leave about 14 s against Arb's single-core 5.46 s at $n=3000$, $d=1000$, and about 190 ms against 85 ms at $n=1000$, $d=100$. Arb's per-zero calls can be split the same way. What JacobiRoots offers is scope and packaging. It gives certified, correctly rounded zeros and weights for any rational $\alpha,\beta>-1$, where FLINT has no dedicated routine. It decides the rounding of each weight in the program, and reports a status when it cannot. Arb's routine returns balls, and rounding them correctly needs user code.

**Reproduction.** One row, here $n=1000$, $d=100$:

```
JacobiRoots -n 1000 -d 100 -w -q -j 1
python -c "import flint, time; flint.ctx.prec = 363; t = time.perf_counter(); [flint.arb.legendre_p_root(1000, k, weight=True) for k in range(500)]; print(time.perf_counter() - t)"
```

For one zero, add `-k K` and use `range(K, K + 1)`. For the times without weights, drop `-w` and `weight=True`. The harness, with its load checks and exact digit comparison, is not part of this repository.

**$\alpha=1/2$, $\beta=-1/3$, all $n$ zeros** (Arb's generic routes):

| $n$ | $d$ | JacobiRoots | `real_roots` | `complex_roots` | `eig` (vdH–M) | `eig` (Rump) |
|---|---|---|---|---|---|---|
| 20 | 16 | 6.8 ms | 0.90 ms | 3.9 ms | 4.6 ms | 9.2 ms |
| 50 | 100 | 14.5 ms | 8.9 ms | 18.4 ms | 149 ms | 345 ms |
| 100 | 100 | 38.8 ms | 54.9 ms | 181 ms | 1.14 s | 4.58 s |
| 200 | 100 | 133 ms | 0.49 s | 2.46 s | 8.79 s | 60.0 s |
| 400 | 16 | 318 ms | 3.62 s | 33.7 s | 21.9 s | 316 s |
| 400 | 100 | 515 ms | 4.35 s | 34.0 s | 78.7 s | 685 s |

The `real_roots` column was timed in a later pass that covered both $d=16$ and $d=100$ at every $n$ above, with three fresh-process samples each, interleaved with JacobiRoots. The JacobiRoots times in that pass were within about 15% of those shown. The ratios quoted in the Arb section use that pass's own JacobiRoots times and span both values of $d$.

Three further results complete the general-parameter picture:

- **Gegenbauer.** For $\alpha=\beta=3/2$, $n=100$, $d=100$, the 50 positive zeros took JacobiRoots 18.8 ms. The `complex_roots` route took 48.6 ms and the default `eig` route 1.13 s.
- **Small $n$.** At $n=20$, JacobiRoots' process start-up dominates its time.
- **Interval Newton** with `arb.jacobi_p` near $x=1$ ($\alpha=7/3$, $\beta=-9/10$, $k=0$, $d=50$) took about 0.6 to 0.9 ms at $n$ from $10^3$ to $10^5$, against 10 to 517 ms for JacobiRoots. That time covers certification only: the starting values came from JacobiRoots, and the route proves that the interval contains exactly one zero, not that it is zero 0.

**Parallel all-roots calibration (`-j`, 2026-10-08).** These measurements use a different host from the historical i9 tables above: AMD Ryzen 9 7950X, 16 cores and 32 logical processors, Windows, CLion 2026.1 MinGW GCC 13.1.0, static MPFR 4.2.2 and matching static GMP 6.1.0. The normal build uses non-thread-safe MPFR and processes; `cmake-build-ts` uses thread-safe MPFR and threads. Each calibration cell is the minimum wall time of five fresh `-q` processes, measured sequentially without other heavy verification jobs; the host was not guaranteed otherwise idle. Speed-ups use the normal build's `-j 1` time. MinGW's thread-safe MPFR uses emulated TLS. In the grid below its serial time is about 1.03–1.73 times the normal build's, including 1.37–1.73 at $d=16$ and 1.03–1.07 at $d=1000$. These are observed build ratios, not a constant TLS penalty. Native TLS on Linux has different costs.

After correcting Windows creation-time job association, `tests/benchmark_parallel.py --calibrate --thread-exe cmake-build-ts/JacobiRoots.exe --runs 5` freshly measured all 20 calibration rows in 43.696 s. Sustained gains of at least 10% began at work $3.3\times10^5$ (15 ms of normal serial work) for threads and $2.92\times10^7$ (160 ms) for processes at `-j 16`. Work is estimated as task count × degree × working bits. Doubling and rounding up suggests thresholds $7\times10^5$ and $6\times10^7$. The plan changes a threshold only when the suggestion differs by **more than** a factor of two: the existing $5\times10^5$ thread threshold stays at ratio 1.4, and the $3\times10^7$ process threshold stays at the exact ratio 2 boundary. Neither retained constant is an exact fresh doubling. As one current calibration example, general $\alpha=1/2,\beta=-1/3$, $n=600,d=300$ took 1.9756 s serial, 0.2714 s with 16 processes (7.28×), and 0.2246 s with 16 threads (8.80×). The [execution report](verification/2026-10-08-parallel-roots-execution.md) retains the complete fresh calibration. Earlier pre-correction calibration and partial grid rows are historical evidence; the completed fresh grid follows.

`--grid` measures the larger all-roots cases, with and without `-w`, and prints the speed-up tables. Timing runs establish successful execution and timing samples; they do not compare every grid output byte for byte. Output identity is checked separately by the golden and determinism cases in [verification](verification.md#parallel-backends--j).

**Parallel all-roots performance (`-j`, 2026-10-08; 36 cases).** The table contains 32 measured rows and four cases marked "not measured" because a normal-serial screening sample exceeded 300 s: all $n=10000,d=1000$ cases (general/Legendre, roots/weights). All rows use the final Windows startup implementation. The job exited 0; all measured cases completed successfully. Each time is the minimum of two fresh `-q` processes. Every speed-up divides the normal nonTLS build's `-j 1` time by the measured time. The thread build's own `-j 1` column gives its serial time, with normal-serial/TLS-serial in parentheses. The 300 s cap applies to normal-serial screening, not thread serial or parallel samples. No other heavy verification/build jobs overlapped; the machine was not guaranteed otherwise idle. Previous partial rows are excluded. The largest displayed `-j 16` speed-ups are 12.0× processes and 11.7× threads; these maxima use rounded table values.

At `-j 16`, the thread build is slower than the process build in 22 of the 32 measured rows. The programs link different MPFR builds; a comparison using the same TLS executable with each forced backend would be needed to isolate the process/thread cost. The general-parameter weight case at $n=10000,d=16$ has an unusual process `-j 4` time of 60.73 s (2.7×), below the roughly 3.7–4.0× gains in most larger rows. Its cause is unexplained. With only two samples per cell and no dispersion retained, that row supports a limited timing observation rather than a diagnosis or a general performance guarantee.

| n | d | parameters | -w | serial | process -j 2 | process -j 4 | process -j 8 | process -j 16 | thread build -j 1 | thread -j 2 | thread -j 4 | thread -j 8 | thread -j 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1000 | 16 | a=1/2 b=-1/3 | no | 1.44 s | 0.75 s (1.9x) | 0.40 s (3.6x) | 0.24 s (5.9x) | 0.21 s (7.0x) | 1.99 s (0.7x) | 1.03 s (1.4x) | 0.53 s (2.7x) | 0.30 s (4.8x) | 0.22 s (6.7x) |
| 1000 | 16 | a=1/2 b=-1/3 | yes | 1.63 s | 0.91 s (1.8x) | 0.48 s (3.4x) | 0.28 s (5.8x) | 0.24 s (6.8x) | 2.37 s (0.7x) | 1.24 s (1.3x) | 0.67 s (2.4x) | 0.36 s (4.6x) | 0.26 s (6.3x) |
| 1000 | 16 | Legendre | no | 0.53 s | 0.30 s (1.8x) | 0.16 s (3.2x) | 0.12 s (4.5x) | 0.13 s (4.1x) | 0.73 s (0.7x) | 0.39 s (1.4x) | 0.20 s (2.6x) | 0.13 s (4.2x) | 0.09 s (5.8x) |
| 1000 | 16 | Legendre | yes | 0.59 s | 0.35 s (1.7x) | 0.19 s (3.1x) | 0.17 s (3.6x) | 0.15 s (4.0x) | 0.96 s (0.6x) | 0.49 s (1.2x) | 0.27 s (2.2x) | 0.15 s (3.9x) | 0.11 s (5.4x) |
| 1000 | 100 | a=1/2 b=-1/3 | no | 2.37 s | 1.24 s (1.9x) | 0.66 s (3.6x) | 0.38 s (6.3x) | 0.29 s (8.1x) | 3.17 s (0.7x) | 1.63 s (1.5x) | 0.85 s (2.8x) | 0.46 s (5.1x) | 0.28 s (8.6x) |
| 1000 | 100 | a=1/2 b=-1/3 | yes | 2.80 s | 1.44 s (1.9x) | 0.77 s (3.7x) | 0.45 s (6.2x) | 0.39 s (7.1x) | 3.73 s (0.8x) | 1.92 s (1.5x) | 1.01 s (2.8x) | 0.55 s (5.1x) | 0.34 s (8.2x) |
| 1000 | 100 | Legendre | no | 0.92 s | 0.49 s (1.9x) | 0.27 s (3.5x) | 0.17 s (5.4x) | 0.17 s (5.4x) | 1.24 s (0.7x) | 0.65 s (1.4x) | 0.34 s (2.7x) | 0.20 s (4.7x) | 0.12 s (7.6x) |
| 1000 | 100 | Legendre | yes | 1.12 s | 0.61 s (1.8x) | 0.34 s (3.3x) | 0.22 s (5.2x) | 0.21 s (5.3x) | 1.53 s (0.7x) | 0.80 s (1.4x) | 0.43 s (2.6x) | 0.24 s (4.7x) | 0.15 s (7.3x) |
| 1000 | 1000 | a=1/2 b=-1/3 | no | 21.47 s | 10.99 s (2.0x) | 5.62 s (3.8x) | 2.98 s (7.2x) | 2.10 s (10.2x) | 22.58 s (1.0x) | 11.53 s (1.9x) | 5.86 s (3.7x) | 3.06 s (7.0x) | 1.97 s (10.9x) |
| 1000 | 1000 | a=1/2 b=-1/3 | yes | 22.93 s | 11.73 s (2.0x) | 6.07 s (3.8x) | 3.31 s (6.9x) | 2.19 s (10.5x) | 24.45 s (0.9x) | 12.57 s (1.8x) | 6.62 s (3.5x) | 3.53 s (6.5x) | 2.25 s (10.2x) |
| 1000 | 1000 | Legendre | no | 9.13 s | 4.70 s (1.9x) | 2.42 s (3.8x) | 1.40 s (6.5x) | 0.90 s (10.2x) | 9.64 s (0.9x) | 4.91 s (1.9x) | 2.50 s (3.7x) | 1.37 s (6.7x) | 0.89 s (10.3x) |
| 1000 | 1000 | Legendre | yes | 9.95 s | 5.04 s (2.0x) | 2.63 s (3.8x) | 1.51 s (6.6x) | 1.07 s (9.3x) | 10.55 s (0.9x) | 5.39 s (1.8x) | 2.82 s (3.5x) | 1.49 s (6.7x) | 0.96 s (10.3x) |
| 3000 | 16 | a=1/2 b=-1/3 | no | 13.09 s | 6.56 s (2.0x) | 3.37 s (3.9x) | 1.82 s (7.2x) | 1.21 s (10.8x) | 17.96 s (0.7x) | 9.38 s (1.4x) | 4.75 s (2.8x) | 2.54 s (5.1x) | 1.81 s (7.2x) |
| 3000 | 16 | a=1/2 b=-1/3 | yes | 14.82 s | 7.40 s (2.0x) | 3.97 s (3.7x) | 2.14 s (6.9x) | 1.51 s (9.8x) | 22.12 s (0.7x) | 11.38 s (1.3x) | 5.94 s (2.5x) | 3.19 s (4.6x) | 2.33 s (6.4x) |
| 3000 | 16 | Legendre | no | 4.75 s | 2.36 s (2.0x) | 1.26 s (3.8x) | 0.76 s (6.2x) | 0.50 s (9.6x) | 6.56 s (0.7x) | 3.39 s (1.4x) | 1.78 s (2.7x) | 0.96 s (5.0x) | 0.65 s (7.3x) |
| 3000 | 16 | Legendre | yes | 5.41 s | 2.77 s (2.0x) | 1.44 s (3.8x) | 0.79 s (6.8x) | 0.65 s (8.3x) | 8.55 s (0.6x) | 4.43 s (1.2x) | 2.38 s (2.3x) | 1.24 s (4.4x) | 0.86 s (6.3x) |
| 3000 | 100 | a=1/2 b=-1/3 | no | 21.37 s | 11.05 s (1.9x) | 5.70 s (3.7x) | 2.92 s (7.3x) | 2.10 s (10.2x) | 28.76 s (0.7x) | 15.03 s (1.4x) | 7.97 s (2.7x) | 4.13 s (5.2x) | 2.59 s (8.3x) |
| 3000 | 100 | a=1/2 b=-1/3 | yes | 24.92 s | 12.57 s (2.0x) | 6.58 s (3.8x) | 3.48 s (7.2x) | 2.30 s (10.8x) | 33.69 s (0.7x) | 17.24 s (1.4x) | 8.94 s (2.8x) | 4.85 s (5.1x) | 2.91 s (8.6x) |
| 3000 | 100 | Legendre | no | 8.23 s | 4.19 s (2.0x) | 2.13 s (3.9x) | 1.23 s (6.7x) | 0.77 s (10.6x) | 11.21 s (0.7x) | 5.78 s (1.4x) | 3.06 s (2.7x) | 1.59 s (5.2x) | 1.05 s (7.8x) |
| 3000 | 100 | Legendre | yes | 9.86 s | 5.02 s (2.0x) | 2.67 s (3.7x) | 1.40 s (7.0x) | 0.94 s (10.4x) | 13.48 s (0.7x) | 6.98 s (1.4x) | 3.61 s (2.7x) | 2.17 s (4.5x) | 1.24 s (7.9x) |
| 3000 | 1000 | a=1/2 b=-1/3 | no | 193.46 s | 98.70 s (2.0x) | 50.86 s (3.8x) | 26.84 s (7.2x) | 17.11 s (11.3x) | 205.62 s (0.9x) | 103.39 s (1.9x) | 52.98 s (3.7x) | 28.21 s (6.9x) | 16.58 s (11.7x) |
| 3000 | 1000 | a=1/2 b=-1/3 | yes | 209.33 s | 106.06 s (2.0x) | 54.44 s (3.8x) | 28.93 s (7.2x) | 17.88 s (11.7x) | 223.30 s (0.9x) | 115.50 s (1.8x) | 58.83 s (3.6x) | 31.42 s (6.7x) | 20.54 s (10.2x) |
| 3000 | 1000 | Legendre | no | 85.68 s | 42.72 s (2.0x) | 21.55 s (4.0x) | 11.47 s (7.5x) | 7.42 s (11.5x) | 88.26 s (1.0x) | 44.43 s (1.9x) | 22.76 s (3.8x) | 12.03 s (7.1x) | 7.57 s (11.3x) |
| 3000 | 1000 | Legendre | yes | 90.92 s | 46.10 s (2.0x) | 23.78 s (3.8x) | 12.64 s (7.2x) | 8.21 s (11.1x) | 95.71 s (1.0x) | 48.81 s (1.9x) | 24.76 s (3.7x) | 13.06 s (7.0x) | 8.30 s (11.0x) |
| 10000 | 16 | a=1/2 b=-1/3 | no | 146.62 s | 74.00 s (2.0x) | 37.90 s (3.9x) | 20.26 s (7.2x) | 12.56 s (11.7x) | 200.51 s (0.7x) | 103.62 s (1.4x) | 52.27 s (2.8x) | 28.26 s (5.2x) | 18.16 s (8.1x) |
| 10000 | 16 | a=1/2 b=-1/3 | yes | 164.70 s | 83.12 s (2.0x) | 60.73 s (2.7x) | 32.69 s (5.0x) | 17.04 s (9.7x) | 284.96 s (0.6x) | 127.94 s (1.3x) | 66.55 s (2.5x) | 35.51 s (4.6x) | 22.90 s (7.2x) |
| 10000 | 16 | Legendre | no | 51.37 s | 25.91 s (2.0x) | 13.41 s (3.8x) | 7.09 s (7.2x) | 4.27 s (12.0x) | 72.55 s (0.7x) | 37.62 s (1.4x) | 19.18 s (2.7x) | 10.56 s (4.9x) | 6.43 s (8.0x) |
| 10000 | 16 | Legendre | yes | 60.15 s | 30.19 s (2.0x) | 15.83 s (3.8x) | 8.30 s (7.3x) | 5.45 s (11.0x) | 95.28 s (0.6x) | 48.95 s (1.2x) | 25.64 s (2.3x) | 13.83 s (4.4x) | 8.71 s (6.9x) |
| 10000 | 100 | a=1/2 b=-1/3 | no | 237.07 s | 119.94 s (2.0x) | 61.46 s (3.9x) | 32.45 s (7.3x) | 20.27 s (11.7x) | 317.62 s (0.7x) | 162.91 s (1.5x) | 83.88 s (2.8x) | 45.12 s (5.3x) | 27.19 s (8.7x) |
| 10000 | 100 | a=1/2 b=-1/3 | yes | 274.39 s | 138.52 s (2.0x) | 71.00 s (3.9x) | 38.41 s (7.1x) | 23.09 s (11.9x) | 371.57 s (0.7x) | 190.12 s (1.4x) | 100.02 s (2.7x) | 52.41 s (5.2x) | 34.26 s (8.0x) |
| 10000 | 100 | Legendre | no | 91.20 s | 45.94 s (2.0x) | 23.58 s (3.9x) | 12.29 s (7.4x) | 7.62 s (12.0x) | 123.55 s (0.7x) | 63.29 s (1.4x) | 32.63 s (2.8x) | 17.25 s (5.3x) | 10.74 s (8.5x) |
| 10000 | 100 | Legendre | yes | 108.85 s | 55.23 s (2.0x) | 28.56 s (3.8x) | 15.03 s (7.2x) | 9.46 s (11.5x) | 150.17 s (0.7x) | 77.04 s (1.4x) | 39.91 s (2.7x) | 20.93 s (5.2x) | 13.41 s (8.1x) |
| 10000 | 1000 | a=1/2 b=-1/3 | no | not measured (over 300 s) |
| 10000 | 1000 | a=1/2 b=-1/3 | yes | not measured (over 300 s) |
| 10000 | 1000 | Legendre | no | not measured (over 300 s) |
| 10000 | 1000 | Legendre | yes | not measured (over 300 s) |

**Randomised cross-validation.** JacobiRoots was checked against an independent oracle:

- **The oracle:** Arb's eigenvalue enclosures, each re-checked by an exact sign change of the independently constructed exact polynomial. These were supplemented by `complex_roots` (for $n\le40$) and `legendre_p_root`. Rounding midpoints were decided exactly.
- **Size:** 29,878 cases: 233 rejected inputs with $n=1$, and 29,645 executed runs covering 28,441 distinct problems. They printed 432,896 zeros.
- **Coverage:**
  - about 69 constructed exact ties;
  - 24 zeros exactly at $\pm0.5\cdot10^{-d}$;
  - near-ties within $10^{-(d+22)}$ to $10^{-(d+34)}$;
  - parameters from $-1+10^{-12}$ to about $2\cdot10^{10}$;
  - $d$ up to 1000;
  - fixed `-B` values down to 1 bit.

No certified output was wrong. Every run with exit code 0 printed the right number of zeros, in the right order, correctly rounded, with radii containing the zeros. The 399 uncertified outcomes occurred only with a forced small `-B`, and all exited with code 1. In two of them (NOT_CERTIFIED), six printed intervals missed the zero their label names, although each held some other zero. Since then the program states on stderr when root indices are unproven. The test has these limits:

- $n\le81$;
- exact ties only for $n\le3$;
- the Legendre Sturm fallback was never exercised, because Bruns always succeeded.

## References

- [BF00] D. A. Bini, G. Fiorentino. Design, analysis, and implementation of a multiprecision polynomial rootfinder. *Numer. Algorithms* 23 (2000) 127–173. [doi:10.1023/A:1019199917103](https://doi.org/10.1023/A:1019199917103)
- [BR14] D. A. Bini, L. Robol. Solving secular and polynomial equations: a multiprecision algorithm. *J. Comput. Appl. Math.* 272 (2014) 276–292. [doi:10.1016/j.cam.2013.04.037](https://doi.org/10.1016/j.cam.2013.04.037)
- [Bog14] I. Bogaert. Iteration-free computation of Gauss–Legendre quadrature nodes and weights. *SIAM J. Sci. Comput.* 36(3) (2014) A1008–A1026. [doi:10.1137/140954969](https://doi.org/10.1137/140954969)
- [Brz18] D. W. Brzeziński. Computation of Gauss–Jacobi quadrature nodes and weights with arbitrary precision. *FedCSIS 2018*, ACSIS 15, 297–306. [doi:10.15439/2018F107](https://doi.org/10.15439/2018F107)
- [CH] J. Cullinan, F. Hajir. On the Galois groups of Legendre polynomials. *Indag. Math.* 25(3) (2014) 534–552. [doi:10.1016/j.indag.2014.01.004](https://doi.org/10.1016/j.indag.2014.01.004). Cites Wahab, *Duke Math. J.* 19 (1952) 165–176, Cor. 3.5, for the absence of quadratic factors.
- [CJLT] M. Cadiot, J. Jaquette, J.-P. Lessard, A. Takayasu. Validated matrix multiplication transform for orthogonal polynomials with applications to computer-assisted proofs for PDEs. *Commun. Nonlinear Sci. Numer. Simul.* 151 (2025) 109063. [doi:10.1016/j.cnsns.2025.109063](https://doi.org/10.1016/j.cnsns.2025.109063), [arXiv:2411.18361](https://arxiv.org/abs/2411.18361)
- [DDR95] J. Demmel, I. Dhillon, H. Ren. On the correctness of some bisection-like parallel eigenvalue algorithms in floating point arithmetic. *Electron. Trans. Numer. Anal.* 3 (1995) 116–149.
- [Fou07] L. Fousse. Accurate multiple-precision Gauss–Legendre quadrature. *ARITH-18* (2007) 150–160. [doi:10.1109/ARITH.2007.8](https://doi.org/10.1109/ARITH.2007.8)
- [GLR07] A. Glaser, X. Liu, V. Rokhlin. A fast algorithm for the calculation of the roots of special functions. *SIAM J. Sci. Comput.* 29(4) (2007) 1420–1438. [doi:10.1137/06067016X](https://doi.org/10.1137/06067016X)
- [GST19] A. Gil, J. Segura, N. M. Temme. Noniterative computation of Gauss–Jacobi quadrature. *SIAM J. Sci. Comput.* 41(1) (2019) A668–A693. [doi:10.1137/18M1179006](https://doi.org/10.1137/18M1179006)
- [GST21a] A. Gil, J. Segura, N. M. Temme. Fast and reliable high-accuracy computation of Gauss–Jacobi quadrature. *Numer. Algorithms* 87 (2021) 1391–1419. [doi:10.1007/s11075-020-01012-6](https://doi.org/10.1007/s11075-020-01012-6)
- [GST21b] A. Gil, J. Segura, N. M. Temme. Asymptotic expansions of Jacobi polynomials and of the nodes and weights of Gauss–Jacobi quadrature for large degree and parameters in terms of elementary functions. *J. Math. Anal. Appl.* 494(2) (2021) 124642. [doi:10.1016/j.jmaa.2020.124642](https://doi.org/10.1016/j.jmaa.2020.124642)
- [GST26] A. Gil, J. Segura, N. M. Temme. Fast and accurate computation of classical Gaussian quadratures. *SIAM J. Sci. Comput.* 48(3) (2026) B289–B316. [doi:10.1137/25M1755448](https://doi.org/10.1137/25M1755448), [arXiv:2509.16716](https://arxiv.org/abs/2509.16716)
- [GW69] G. H. Golub, J. H. Welsch. Calculation of Gauss quadrature rules. *Math. Comp.* 23 (1969) 221–230. [doi:10.1090/S0025-5718-69-99647-1](https://doi.org/10.1090/S0025-5718-69-99647-1)
- [HLWW] X.-M. Huang, Y. Lin, X.-S. Wang, R. Wong. Error bounds for the asymptotic expansions of the Jacobi polynomials. [arXiv:2508.04520](https://arxiv.org/abs/2508.04520) (2025)
- [HT13] N. Hale, A. Townsend. Fast and accurate computation of Gauss–Legendre and Gauss–Jacobi quadrature nodes and weights. *SIAM J. Sci. Comput.* 35(2) (2013) A652–A674. [doi:10.1137/120889873](https://doi.org/10.1137/120889873)
- [JM18] F. Johansson, M. Mezzarobba. Fast and rigorous arbitrary-precision computation of Gauss–Legendre quadrature nodes and weights. *SIAM J. Sci. Comput.* 40(6) (2018) C726–C747. [doi:10.1137/18M1170133](https://doi.org/10.1137/18M1170133), [arXiv:1802.03948](https://arxiv.org/abs/1802.03948)
- [Joh17] F. Johansson. Arb: efficient arbitrary-precision midpoint-radius interval arithmetic. *IEEE Trans. Comput.* 66(8) (2017) 1281–1292. [doi:10.1109/TC.2017.2690633](https://doi.org/10.1109/TC.2017.2690633)
- [KRS16] A. Kobel, F. Rouillier, M. Sagraloff. Computing real roots of real polynomials ... and now for real! *ISSAC 2016*, 303–310. [doi:10.1145/2930889.2930937](https://doi.org/10.1145/2930889.2930937)
- [Nem] G. Nemes. Large-degree asymptotic expansions for the Jacobi and related functions. *Math. Comp.* (published online 2025). [doi:10.1090/mcom/4145](https://doi.org/10.1090/mcom/4145), [arXiv:2411.10942](https://arxiv.org/abs/2411.10942)
- [Pet99] K. Petras. On the computation of the Gauss–Legendre quadrature formula with a given precision. *J. Comput. Appl. Math.* 112 (1999) 253–267. [doi:10.1016/S0377-0427(99)00225-3](https://doi.org/10.1016/S0377-0427(99)00225-3)
- [Rum10] S. M. Rump. Verification methods: rigorous results using floating-point arithmetic. *Acta Numerica* 19 (2010) 287–449. [doi:10.1017/S096249291000005X](https://doi.org/10.1017/S096249291000005X)
- [Rum22] S. M. Rump. Verified error bounds for all eigenvalues and eigenvectors of a matrix. *SIAM J. Matrix Anal. Appl.* 43(4) (2022) 1736–1754. [doi:10.1137/21M1451440](https://doi.org/10.1137/21M1451440)
- [RZ04] F. Rouillier, P. Zimmermann. Efficient isolation of polynomial's real roots. *J. Comput. Appl. Math.* 162(1) (2004) 33–50. [doi:10.1016/j.cam.2003.08.015](https://doi.org/10.1016/j.cam.2003.08.015)
- [Seg10] J. Segura. Reliable computation of the zeros of solutions of second order linear ODEs using a fourth order method. *SIAM J. Numer. Anal.* 48(2) (2010) 452–469. [doi:10.1137/090747762](https://doi.org/10.1137/090747762)
- [SM16] M. Sagraloff, K. Mehlhorn. Computing real roots of real polynomials. *J. Symbolic Comput.* 73 (2016) 46–86. [doi:10.1016/j.jsc.2015.03.004](https://doi.org/10.1016/j.jsc.2015.03.004), [arXiv:1308.4088](https://arxiv.org/abs/1308.4088)
- [Sto93] U. Storck. Verified calculation of the nodes and weights for Gaussian quadrature formulas. *Interval Computations* 1993(4) 114–124.
