// main.cpp -- Certified zeros of Jacobi polynomials P_n^{(alpha,beta)}, alpha, beta > -1 rational.
//
// Method (unchanged since the 2009 program): the zeros are the eigenvalues of the tridiagonal
// Jacobi matrix J_n (diagonal a_k, off-diagonal b_k; a_k = 0 for alpha = beta); Newton's iteration
// is applied to its characteristic polynomial Q_n(s) = det(s I - J_n), evaluated with its derivative
// by the three-term determinant recurrence (rescaled: R_i = 2^i Q_i).  Optimizations: precision
// doubling, exact Chebyshev starts.  Start values: a double-precision Newton iteration safeguarded by
// Sturm counts (the number of negative pivots of s I - J_n is the number of eigenvalues above s), so
// that for every alpha, beta the iteration for root l converges to root l and not to a neighbouring zero.
//
// Certificate (a posteriori, exact): for the symmetric tridiagonal J_n,
// any vector v != 0 and any mu satisfy  min_j |lambda_j(J_n) - mu| <= ||J_n v - mu v||_2 / ||v||_2.
// v is the floating-point eigenvector recurrence at mu, truncated to B bits (so it is an exactly
// known rational vector); the residual is evaluated in GMP integers with outward-rounded square
// roots.  Completeness: n disjoint sets each containing an eigenvalue of an n x n matrix (alpha = beta:
// the n/2 positive enclosures and their mirror images).
// Single-root mode (-k) certifies one zero and proves its index: for alpha = beta = 0 by Bruns' isolation
// inequality (2k+1)pi/(2n+1) < theta_k < (2k+2)pi/(2n+1) (inner bounds, directed rounding), otherwise
// (or if Bruns fails) by Sturm counts in outward-rounded interval arithmetic just outside the enclosure.
// Completeness for alpha != beta: n pairwise disjoint enclosures, in decreasing order, hold the n distinct
// eigenvalues.
// Digits: a root is certified only if its whole enclosure rounds to the same d-digit decimal, so the
// printed value is the correctly rounded (half away from zero) zero; an enclosure containing one rounding
// tie is decided by a Sturm count at the tie (exact integer arithmetic if need be).  Roots failing a check
// are recomputed with more precision (at most 3 times, not with a fixed -B).  The printed radius
// bounds |printed value - zero l| for root[l] whenever the index is proven (a certified status, DIGITS_NOT_CERTIFIED or
// WEIGHTS_NOT_CERTIFIED, even if an output error makes the exit code 2).  After NOT_CERTIFIED, STURM_FAILED or
// BRUNS_AND_STURM_FAILED each printed interval only contains some zero of P_n, maybe not zero l; stderr then says so.
// Weights (-w): the Gauss-Jacobi weight of every printed zero, correctly rounded to d significant digits (half away from
// zero) with a radius about the printed value.  All-roots mode: w_k = K / ((1 - x_k^2) prod_{j!=k} (x_k - x_j)^2),
// K = (2n+s+1) mu_0 prod b_i^2, over the certified enclosures of all zeros; -k: an eigenvector (sin theta) bound with a gap
// proven by Sturm counts (Bruns' brackets for Legendre).  mu_0 = 2^(s+1) Gamma(alpha+1) Gamma(beta+1) / Gamma(s+2) in
// closed form for integer and half-integer alpha, beta up to 2^16, otherwise from MPFR's correctly rounded lnGamma (its
// setup, paid on every run, costs about 3-4 s at d = 5000 and 40 s at d = 10^4 for small arguments such as 1/3).  An
// undecided weight raises the precision of the zeros (measured deficits, then +64, +128, +256 bits); WEIGHTS_NOT_CERTIFIED
// if it stays undecided.  No weights unless the indices are proven.  With alpha = beta and odd n, all-roots mode also
// prints the exact zero 0, as root[n/2], and its weight once completeness is proven.
//
// Build:  cmake (see CMakeLists.txt), or  g++ -O2 -std=c++20 -pthread -o JacobiRoots main.cpp -lmpfr -lgmp
//         (MinGW: add -municode for Unicode arguments; that exe needs the toolchain's bin directory on PATH
//         unless linked with -static-libgcc -static-libstdc++ next to a copy of libwinpthread-1.dll, as the
//         CMake build does)
// Usage:  JacobiRoots -n N [-a P/Q] [-b P/Q] [-d DIGITS] [-B BITS] [-k INDEX] [-j N] [-q] [-w] [-o FILE]
//   -n  polynomial order                -a  alpha > -1: integer, fraction P/Q or decimal (default 0)
//   -b  beta  > -1, same syntax (default: beta = alpha; then only the positive zeros are computed, by symmetry,
//       and in all-roots mode with -w and odd n also the zero 0)
//   -d  target decimal digits (100)     -B  fixed-point bits of the certificate (default: target bits + 64)
//   -k  certify only the root with index k (0 = largest)      -q  summary only     -o  write roots to file
//   -w  also the quadrature weights (d significant digits)
//   -j  workers in all-roots mode (default: the logical processors, 1 if unknown).  The zeros' work is independent,
//       so candidates, certificates and weights are computed K at a time: in threads when the linked MPFR is
//       thread-safe (mpfr_buildopt_tls_p), else in worker processes (this executable with the hidden argument
//       --worker, exact values over pipes).  -k, -j 1 and small runs stay serial.  Every printed value, radius,
//       status and file is the same for every -j and backend; only newton= and certificate= differ.
// Exit status: 0 certified, 1 not certified, 2 invalid arguments, -w weights out of range (mu_0 or, in all-roots mode,
// K' = 4^(n-1) K beyond 2^(+-2^24)), output error, out of memory or a -j worker that cannot be started or fails.

#if defined(_WIN32) && !defined(_WIN32_WINNT)
#define _WIN32_WINNT 0x0A00              // expose the SDK's creation-time job-list attribute (Windows 10+)
#endif
#include <cstdarg>                      // before gmp.h/mpfr.h: declares mpfr_vasprintf
#include <gmp.h>
#include <mpfr.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <cerrno>
#include <cfloat>
#include <climits>
#include <cwchar>
#include <vector>
#include <string>
#include <chrono>
#include <algorithm>
#include <memory>
#include <new>
#include <numbers>
#include <atomic>
#include <cstdint>
#include <exception>
#include <mutex>
#include <system_error>
#include <thread>
#ifdef _WIN32
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#include <io.h>
#include <fcntl.h>
#else
#include <sys/stat.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>
#include <fcntl.h>
#include <signal.h>
#include <spawn.h>
#ifdef __linux__
#include <sys/prctl.h>
#endif
#ifdef __APPLE__
#include <mach-o/dyld.h>
#endif
extern char** environ;
#endif

#ifdef __MINGW32__
extern "C" { int _dowildcard = 0; }   // MinGW: no wildcard expansion of the arguments
#endif

typedef std::chrono::steady_clock Clock;
static double secs(Clock::time_point t0) { return std::chrono::duration<double>(Clock::now() - t0).count(); }
static long bitlen(long x) { long b = 0; for (; x > 0; x >>= 1) b++; return b; }

// ---------------------------------------------------------------- recurrence coefficients (exact)
// alpha = A/Q, beta = B/Q over a common denominator Q > 0.  Jacobi matrix J_n: diagonal a_k (k = 0..n-1),
// off-diagonal b_k (k = 1..n-1); monic recurrence p_{k+1} = (x - a_k) p_k - b_k^2 p_{k-1}:
//   a_0 = (B - A) / (A + B + 2Q),        a_k = (B^2 - A^2) / ((2kQ+A+B)(2kQ+A+B+2Q)),                 k >= 1
//   b_1^2 = 4Q(Q+A)(Q+B) / ((A+B+2Q)^2 (A+B+3Q)),
//   b_k^2 = 4kQ(kQ+A)(kQ+B)(kQ+A+B) / ((2kQ+A+B)^2 (2kQ+A+B+Q)(2kQ+A+B-Q)),                            k >= 2
// The separate a_0 and b_1^2 avoid 0/0 at alpha+beta = 0, -1; all other denominators are positive for alpha, beta > -1.
// For alpha = beta every a_k is 0 (returned as 0/1) and b_k^2 is the nu_{k+1} of the 2009 program, returned in its
// shorter form Q / (2A + 3Q), k (kQ + 2A) Q / (((2k-1)Q + 2A) ((2k+1)Q + 2A)) (the certificate recomputes it per root).
struct Coeffs {
    long n; bool symmetric; mpz_t A, B, Q;
    Coeffs(long n_, const mpq_t alpha, const mpq_t beta) : n(n_), symmetric(mpq_equal(alpha, beta) != 0) {
        mpz_inits(A, B, Q, NULL);
        mpz_lcm(Q, mpq_denref(alpha), mpq_denref(beta));
        mpz_divexact(A, Q, mpq_denref(alpha)); mpz_mul(A, A, mpq_numref(alpha));
        mpz_divexact(B, Q, mpq_denref(beta));  mpz_mul(B, B, mpq_numref(beta));
    }
    ~Coeffs() { mpz_clears(A, B, Q, NULL); }
    Coeffs(const Coeffs&) = delete; Coeffs& operator=(const Coeffs&) = delete;

    void diag(long k, mpz_t num, mpz_t den) const {          // a_k = num/den, den > 0 (not canonical)
        if (symmetric) { mpz_set_ui(num, 0); mpz_set_ui(den, 1); return; }
        if (k == 0) {
            mpz_sub(num, B, A);
            mpz_add(den, A, B); mpz_addmul_ui(den, Q, 2);                          // A + B + 2Q
        } else {
            mpz_t t; mpz_init(t);
            mpz_mul_ui(t, Q, 2 * k); mpz_add(t, t, A); mpz_add(t, t, B);           // 2kQ + A + B
            mpz_mul_ui(den, Q, 2); mpz_add(den, den, t); mpz_mul(den, den, t);     // (2kQ+A+B)(2kQ+A+B+2Q)
            mpz_mul(num, B, B); mpz_submul(num, A, A);                             // B^2 - A^2
            mpz_clear(t);
        }
    }
    void offdiag2(long k, mpz_t num, mpz_t den) const {      // b_k^2 = num/den, num > 0, den > 0 (not canonical)
        mpz_t t1, t2; mpz_inits(t1, t2, NULL);
        if (symmetric) {                                                           // A = B: the 2009 form
            if (k == 1) {
                mpz_set(num, Q); mpz_mul_ui(den, Q, 3); mpz_addmul_ui(den, A, 2);       // Q / (2A + 3Q)
            } else {
                mpz_mul_ui(t1, Q, k); mpz_addmul_ui(t1, A, 2);                         // kQ + 2A
                mpz_mul_ui(num, t1, k); mpz_mul(num, num, Q);                           // k (kQ + 2A) Q
                mpz_mul_ui(t1, Q, 2 * k - 1); mpz_addmul_ui(t1, A, 2);                 // (2k-1)Q + 2A
                mpz_mul_ui(t2, Q, 2 * k + 1); mpz_addmul_ui(t2, A, 2);                 // (2k+1)Q + 2A
                mpz_mul(den, t1, t2);
            }
        } else if (k == 1) {
            mpz_add(t1, Q, A); mpz_add(t2, Q, B); mpz_mul(num, t1, t2);
            mpz_mul(num, num, Q); mpz_mul_ui(num, num, 4);                         // 4Q(Q+A)(Q+B)
            mpz_add(t1, A, B); mpz_addmul_ui(t1, Q, 2);                            // A + B + 2Q
            mpz_add(t2, t1, Q);                                                    // A + B + 3Q
            mpz_mul(den, t1, t1); mpz_mul(den, den, t2);
        } else {
            mpz_mul_ui(t1, Q, k);                                                  // kQ
            mpz_add(num, t1, A); mpz_add(t2, t1, B); mpz_mul(num, num, t2);        // (kQ+A)(kQ+B)
            mpz_add(t2, t1, A); mpz_add(t2, t2, B); mpz_mul(num, num, t2);         // ... (kQ+A+B)
            mpz_mul(num, num, Q); mpz_mul_ui(num, num, 4 * k);                     // 4kQ(...)
            mpz_mul_ui(t1, Q, 2 * k); mpz_add(t1, t1, A); mpz_add(t1, t1, B);     // 2kQ + A + B
            mpz_add(t2, t1, Q); mpz_mul(den, t1, t1); mpz_mul(den, den, t2);       // (2kQ+A+B)^2 (2kQ+A+B+Q)
            mpz_sub(t2, t1, Q); mpz_mul(den, den, t2);                             // ... (2kQ+A+B-Q)
        }
        mpz_clears(t1, t2, NULL);
    }
    // x = num/den as mantissa * 2^exp (no overflow or underflow for any alpha, beta)
    static double mant(const mpz_t num, const mpz_t den, long* e) {
        long en, ed; double mn = mpz_get_d_2exp(&en, num), md = mpz_get_d_2exp(&ed, den);
        *e = en - ed; return mn / md;
    }
};

// ---------------------------------------------------------------- start values (Sturm-safeguarded Newton, double)
// Pivots of s I - J_n:  d_1 = s - a_0,  d_i = s - a_{i-1} - b_{i-1}^2 / d_{i-1}.  The number of negative pivots is the
// number of eigenvalues above s (Sylvester), and Q_n'/Q_n = sum d_i'/d_i with d_i' = 1 + b_{i-1}^2 d_{i-1}' / d_{i-1}^2.
// The iteration runs on (J_n - c I) / sigma, its entries computed exactly and rounded once, so that no alpha, beta under-
// or overflows the double range.  alpha = beta: c = 0, sigma = b_1.  Otherwise c = a_0 and sigma = 2^E with every entry
// of J_n - c I below 2^E in magnitude: the zeros may cluster about 2^E apart near c = +-1 (large alpha or beta), which
// then needs about log2(|c| / 2^E) more bits (extra) in the start and in the target precision.
static double ldexp_long(double m, long e) { return std::ldexp(m, (int)std::clamp(e, -100000L, 100000L)); }   // |m| ~ 1

struct StartValues {
    long n; bool symmetric; double lo;  // bracket start: 0 (symmetric: the positive zeros) or -H (all zeros)
    std::vector<double> nu, dg;         // b_{i-1}^2 / sigma^2 (i = 2..n; nu[1] = nu[n+1] = 0), (a_{i-1} - c) / sigma (i = 1..n)
    double pivmin, H, inv_scale;        // smallest pivot; bound of the scaled spectrum; 1/sigma (symmetric)
    mpq_t sigma2, shift;                // b_1^2 (symmetric); the shift c = a_0 (otherwise)
    long E, extra;                      // sigma = 2^E (otherwise); extra bits to resolve the zeros (0 if symmetric)
    StartValues(const Coeffs& co) : n(co.n), symmetric(co.symmetric), nu(co.n + 2, 0.0), dg(co.n + 2, 0.0), E(0), extra(0) {
        mpz_t num, den, c0, e0; mpz_inits(num, den, c0, e0, NULL); mpq_inits(sigma2, shift, NULL);
        long e; double numax = 0;
        if (symmetric) {
            co.offdiag2(1, num, den);
            mpz_set(mpq_numref(sigma2), num); mpz_set(mpq_denref(sigma2), den); mpq_canonicalize(sigma2);
            long e2; double m2 = Coeffs::mant(num, den, &e2);
            if (e2 & 1) { m2 *= 2; e2--; }                      // sigma^2 = m2 2^e2 with e2 even, sigma = sqrt(m2) 2^(e2/2)
            double sq = std::sqrt(m2);
            for (long i = 2; i <= n; i++) {
                co.offdiag2(i - 1, num, den);
                double mi = Coeffs::mant(num, den, &e);
                nu[i] = std::ldexp(mi / m2, (int)(e - e2)); numax = std::max(numax, nu[i]);
            }
            inv_scale = std::ldexp(1 / sq, (int)(-e2 / 2));
        } else {                                                 // entries m 2^e (0.5 <= |m| < 2), then sigma = 2^E
            std::vector<double> mb(n + 1, 0.0), ma(n + 1, 0.0); std::vector<long> eb(n + 1, 0), ea(n + 1, 0);
            co.diag(0, c0, e0);
            mpz_set(mpq_numref(shift), c0); mpz_set(mpq_denref(shift), e0); mpq_canonicalize(shift);
            E = LONG_MIN;
            for (long i = 2; i <= n; i++) {
                co.offdiag2(i - 1, num, den);                    // b_{i-1}^2 < 2^(eb+1), b_{i-1} < 2^((eb+2)/2)
                mb[i] = Coeffs::mant(num, den, &eb[i]); E = std::max(E, (eb[i] + 2) / 2);
                co.diag(i - 1, num, den);                        // a_{i-1} - a_0 = (num e0 - c0 den) / (den e0)
                mpz_mul(num, num, e0); mpz_submul(num, c0, den); mpz_mul(den, den, e0);
                if (mpz_sgn(num) != 0) { ma[i] = Coeffs::mant(num, den, &ea[i]); E = std::max(E, ea[i] + 1); }
            }
            for (long i = 2; i <= n; i++) {
                nu[i] = ldexp_long(mb[i], eb[i] - 2 * E); numax = std::max(numax, nu[i]);
                dg[i] = ldexp_long(ma[i], ea[i] - E);
            }
            long ec; Coeffs::mant(c0, e0, &ec);                  // |c| < 2^(ec+1)
            extra = std::max(0L, ec + 1 - E);
            // alpha, beta both near -1 make b_2^2 ~ 2 + alpha + beta tiny: the certificate's eigenvector recurrence then
            // divides a cancellation by b_2, so b_k (k >= 2) far below 2^E cost log2(2^E / b_k) bits (b_1 does not)
            long ebmin = LONG_MAX; for (long i = 3; i <= n; i++) ebmin = std::min(ebmin, eb[i]);   // b_k^2 > 2^(eb-1)
            if (n >= 3) extra = std::max(extra, E - (ebmin - 1) / 2 + 1 - (8 + bitlen(n)));   // slack: spread of b_k
            inv_scale = 0;
        }
        mpz_clears(num, den, c0, e0, NULL);
        pivmin = DBL_MIN * std::max(1.0, numax);
        H = 0;                                                   // Gershgorin: |lambda| <= max_i (|a_i| + b_{i-1} + b_i)
        for (long i = 1; i <= n; i++) H = std::max(H, std::fabs(dg[i]) + std::sqrt(nu[i]) + std::sqrt(nu[i + 1]));
        H = H * (1 + 1e-12) + DBL_MIN;
        while (count(H, nullptr) > 0 && std::isfinite(H)) H *= 2;              // guard against rounding in the bound
        if (!symmetric) while (count(-H, nullptr) < n && std::isfinite(H)) H *= 2;
        lo = symmetric ? 0 : -H;
    }
    ~StartValues() { mpq_clears(sigma2, shift, NULL); }
    StartValues(const StartValues&) = delete; StartValues& operator=(const StartValues&) = delete;

    // start value for root l (l = 0 the largest) from the guess x0, at the precision of sw
    void start(long l, double x0, mpfr_t sw) const {
        if (symmetric) {
            double y = root(l, x0 * inv_scale);                  // root l of J_n / b_1
            mpfr_set_q(sw, sigma2, MPFR_RNDN); mpfr_sqrt(sw, sw, MPFR_RNDN); mpfr_mul_d(sw, sw, y, MPFR_RNDN);
        } else {
            double y = root(l, ldexp_long(x0 - mpq_get_d(shift), -E));   // root l of (J_n - c I) / 2^E
            mpfr_t t; mpfr_init2(t, 64); mpfr_set_d(t, y, MPFR_RNDN); mpfr_mul_2si(t, t, E, MPFR_RNDN);
            mpfr_set_q(sw, shift, MPFR_RNDN); mpfr_add(sw, sw, t, MPFR_RNDN);
            mpfr_clear(t);
        }
    }

    // zero l in the scaled units of root() (from the guess x0), and the distance between two such zeros as a rational
    // (-w -k: the seeds of the gap to the neighbouring zeros)
    double scaled(long l, double x0) const {
        return symmetric ? root(l, x0 * inv_scale) : root(l, ldexp_long(x0 - mpq_get_d(shift), -E));
    }
    void distance(double y1, double y2, mpq_t out) const {
        mpfr_t t; mpfr_init2(t, 64); mpfr_set_d(t, std::fabs(y1 - y2), MPFR_RNDN);
        if (symmetric) { mpfr_t sg; mpfr_init2(sg, 64); mpfr_set_q(sg, sigma2, MPFR_RNDN); mpfr_sqrt(sg, sg, MPFR_RNDN); mpfr_mul(t, t, sg, MPFR_RNDN); mpfr_clear(sg); }
        else mpfr_mul_2si(t, t, E, MPFR_RNDN);
        mpfr_get_q(out, t); mpfr_clear(t);
    }

    // number of eigenvalues above s; with corr: the Newton correction Q_n(s)/Q_n'(s) (NaN if not finite)
    long count(double s, double* corr) const {
        double d = s - dg[1], e = 1, sum = 0; long neg = 0;
        for (long i = 1; i <= n; i++) {
            if (i >= 2) { double t = nu[i] / d; if (corr) e = 1 + t * e / d; d = (s - dg[i]) - t; }
            if (std::fabs(d) < pivmin) d = -pivmin;
            neg += d < 0;
            if (corr) sum += e / d;
        }
        if (corr) *corr = (std::isfinite(sum) && sum != 0) ? 1 / sum : NAN;
        return neg;
    }

    // the l-th largest eigenvalue of the scaled matrix to about 1e-13 H, from the guess x0
    double root(long l, double x0) const {
        double lo_ = lo, hi = H;                                 // invariant: count(lo) > l >= count(hi)
        const double tol = 1e-13 * H;
        double s = (x0 > lo_ && x0 < hi) ? x0 : 0.5 * (lo_ + hi);
        for (int it = 0; it < 300 && hi - lo_ > 2 * tol; it++) {
            double c; long N = count(s, &c);
            if (N > l) lo_ = s; else hi = s;
            double t = s - c;                                    // (comparisons below are false for NaN)
            if (it < 100 && t >= lo_ && t <= hi && std::fabs(c) <= 0.25 * tol) {   // converged (t may equal s = lo or hi)
                if (count(t - tol, nullptr) > l) lo_ = std::max(lo_, t - tol); else hi = std::min(hi, t - tol);
                if (count(t + tol, nullptr) > l) lo_ = std::max(lo_, t + tol); else hi = std::min(hi, t + tol);
                if (lo_ >= t - tol && hi <= t + tol) return t;   // root l is the zero t
                s = 0.5 * (lo_ + hi);                            // a neighbouring zero, now outside the bracket
            } else if (it < 100 && t > lo_ && t < hi) s = t;     // Newton step inside the bracket
            else s = 0.5 * (lo_ + hi);
        }
        return 0.5 * (lo_ + hi);
    }
};

// ---------------------------------------------------------------- candidates (Algorithm 2)
struct Newton {
    long n; mpfr_prec_t T;
    std::unique_ptr<mpfr_t[]> fournu, twoa;   // 4 b_{i-1}^2 (i = 2..n) and, unless symmetric, 2 a_{i-1} (i = 1..n)
    // the coefficients are rounded to max(T, Tc): Tc is the precision of a later step (-w -k), T the iteration's
    Newton(const Coeffs& co, mpfr_prec_t T_, mpfr_prec_t Tc = 0) : n(co.n), T(T_), fournu(new mpfr_t[co.n + 1]) {
        mpz_t num, den; mpz_inits(num, den, NULL); mpq_t r; mpq_init(r);
        for (long i = 2; i <= n; i++) {
            mpfr_init2(fournu[i], std::max(T, Tc));
            co.offdiag2(i - 1, num, den);
            mpz_set(mpq_numref(r), num); mpz_set(mpq_denref(r), den); mpq_canonicalize(r);
            mpfr_set_q(fournu[i], r, MPFR_RNDN); mpfr_mul_2ui(fournu[i], fournu[i], 2, MPFR_RNDN);
        }
        if (!co.symmetric) {
            twoa.reset(new mpfr_t[n + 1]);
            for (long i = 1; i <= n; i++) {
                mpfr_init2(twoa[i], std::max(T, Tc));
                co.diag(i - 1, num, den);
                mpz_set(mpq_numref(r), num); mpz_set(mpq_denref(r), den); mpq_canonicalize(r);
                mpfr_set_q(twoa[i], r, MPFR_RNDN); mpfr_mul_2ui(twoa[i], twoa[i], 1, MPFR_RNDN);
            }
        }
        mpq_clear(r); mpz_clears(num, den, NULL);
    }
    ~Newton() {
        for (long i = 2; i <= n; i++) mpfr_clear(fournu[i]);
        if (twoa) for (long i = 1; i <= n; i++) mpfr_clear(twoa[i]);
    }
    Newton(const Newton&) = delete; Newton& operator=(const Newton&) = delete;

    // one Newton correction c = R_n(s)/R_n'(s), computed at the precision of s
    void step(mpfr_t s, mpfr_t c) {
        mpfr_prec_t W = mpfr_get_prec(s);
        mpfr_t twos, sh, R0, R1, R2, D0, D1, D2, t;
        mpfr_inits2(W, twos, sh, R0, R1, R2, D0, D1, D2, t, (mpfr_ptr)0);
        mpfr_mul_2ui(twos, s, 1, MPFR_RNDN);
        mpfr_set_ui(R0, 1, MPFR_RNDN);
        if (twoa) mpfr_sub(R1, twos, twoa[1], MPFR_RNDN); else mpfr_set(R1, twos, MPFR_RNDN);   // R_1 = 2s - 2a_0
        mpfr_set_ui(D0, 0, MPFR_RNDN); mpfr_set_ui(D1, 2, MPFR_RNDN);
        for (long i = 2; i <= n; i++) {
            mpfr_srcptr shift = twos;                                                    // 2s - 2a_{i-1}
            if (twoa) { mpfr_sub(sh, twos, twoa[i], MPFR_RNDN); shift = sh; }
            mpfr_mul(R2, shift, R1, MPFR_RNDN); mpfr_mul(t, fournu[i], R0, MPFR_RNDN); mpfr_sub(R2, R2, t, MPFR_RNDN);
            mpfr_mul(D2, shift, D1, MPFR_RNDN); mpfr_mul(t, fournu[i], D0, MPFR_RNDN); mpfr_sub(D2, D2, t, MPFR_RNDN);
            mpfr_mul_2ui(t, R1, 1, MPFR_RNDN); mpfr_add(D2, D2, t, MPFR_RNDN);
            mpfr_swap(R0, R1); mpfr_swap(R1, R2); mpfr_swap(D0, D1); mpfr_swap(D1, D2);
        }
        mpfr_div(c, R1, D1, MPFR_RNDN);
        mpfr_clears(twos, sh, R0, R1, R2, D0, D1, D2, t, (mpfr_ptr)0);
    }

    // full-precision iteration on s (precision T).  Stops once |c| < 2^-(T/2 + bitlen(n) + 4), or when the
    // corrections stop shrinking (rounding level). This is a convergence heuristic: clustered zeros can make
    // the local quadratic error constant much larger than n^2. The residual certificate verifies the result.
    int refine(mpfr_t s) {
        int steps = 0;
        mpfr_t c; mpfr_init2(c, T);
        const mpfr_exp_t e_stop = -(mpfr_exp_t)(T / 2 + bitlen(n) + 4);
        mpfr_exp_t e_prev = 0;
        for (int it = 0; it < 40; it++) {
            step(s, c); mpfr_sub(s, s, c, MPFR_RNDN); steps++;
            if (mpfr_zero_p(c)) break;
            mpfr_exp_t e = mpfr_get_exp(c);
            if (e <= e_stop || (it > 0 && e >= e_prev - 1)) break;
            e_prev = e;
        }
        mpfr_clear(c);
        return steps;
    }

    // candidate for the root with zero-based index l (l = 0 is the largest root)
    int candidate(long l, double alpha, double beta, int cheb, const StartValues* sv, mpfr_t out /* prec T */) {
        int steps = 0;
        mpfr_t s, c; mpfr_init2(s, T); mpfr_init2(c, T);
        if (cheb != 0) {                                    // exact start: zeros of T_n (a=-1/2) or U_n (a=1/2)
            mpfr_t ang; mpfr_init2(ang, T);
            mpfr_const_pi(ang, MPFR_RNDN);
            if (cheb < 0) { mpfr_mul_ui(ang, ang, 2 * l + 1, MPFR_RNDN); mpfr_div_ui(ang, ang, 2 * n, MPFR_RNDN); }
            else          { mpfr_mul_ui(ang, ang, l + 1, MPFR_RNDN);     mpfr_div_ui(ang, ang, n + 1, MPFR_RNDN); }
            mpfr_cos(s, ang, MPFR_RNDN); mpfr_clear(ang);
            step(s, c); mpfr_sub(s, s, c, MPFR_RNDN); steps = 1;   // one confirming step
        } else {                                            // Sturm-safeguarded double start, then precision doubling
            double x0 = std::cos(std::numbers::pi * (4.0 * (double)l + 2.0 * alpha + 3.0)    // alpha = beta: the
                                 / (4.0 * (double)n + 2.0 * (alpha + beta) + 2.0));        // 2009 guess exactly
            mpfr_prec_t W = 64 + (mpfr_prec_t)sv->extra;
            mpfr_t sw, cw; mpfr_init2(sw, W); mpfr_init2(cw, W);
            sv->start(l, x0, sw);
            while (W < T) {                                  // one step per intermediate precision
                step(sw, cw); mpfr_sub(sw, sw, cw, MPFR_RNDN); steps++;
                W = std::min<mpfr_prec_t>(2 * W, T);
                mpfr_prec_round(sw, W, MPFR_RNDN); mpfr_set_prec(cw, W);
            }
            mpfr_set(s, sw, MPFR_RNDN);
            steps += refine(s);
            mpfr_clears(sw, cw, (mpfr_ptr)0);
        }
        mpfr_set(out, s, MPFR_RNDN);
        mpfr_clears(s, c, (mpfr_ptr)0);
        return steps;
    }
};

// one Newton step on x at precision P (-w -k), with N's coefficients rounded to at least P; raises x to precision P
static int extra_step(Newton& N, mpfr_t x, mpfr_prec_t P) {
    if (mpfr_get_prec(x) < P) mpfr_prec_round(x, P, MPFR_RNDN);
    mpfr_t c; mpfr_init2(c, P);
    N.step(x, c); mpfr_sub(x, x, c, MPFR_RNDN); mpfr_clear(c);
    return 1;
}

// ---------------------------------------------------------------- certificate (Algorithm 3)
// Returns the certified center M/2^B and a rational upper bound rho of ||J v - mu v||/||v||, row i being
// b_{i-1} v_{i-1} + (a_i - mu) v_i + b_i v_{i+1} with every coefficient enclosed outward in fixed point.
// With Sv_out, also S_v = 2^(2B) ||v||^2 of the same fixed-point vector (v_0 = 1).
static void trunc_fixed(mpz_t out, const mpfr_t x, unsigned long B, mpfr_t tmp) {
    mpfr_mul_2ui(tmp, x, B, MPFR_RNDN);          // exact (power-of-two scaling)
    mpfr_get_z(out, tmp, MPFR_RNDZ);              // truncation toward zero
}

static void certify(const Coeffs& co, const mpfr_t mu, unsigned long B, mpz_t M, mpq_t rho, mpz_ptr Sv_out) {
    long n = co.n;
    mpfr_prec_t Tc = mpfr_get_prec(mu) + 64;
    mpfr_t muc, pp, pc, pn, bp, bi, ai, t, tmp; mpfr_inits2(Tc, muc, pp, pc, pn, bp, bi, ai, t, (mpfr_ptr)0);
    mpfr_init2(tmp, Tc + B + 16);
    mpz_t num, den, qq, Li, Ui, Lp, Up, Alo, Ahi, Vp, Vc, Vn, lo, hi, Sr, Sv, s1, s2;
    mpz_inits(num, den, qq, Li, Ui, Lp, Up, Alo, Ahi, Vp, Vc, Vn, lo, hi, Sr, Sv, s1, s2, NULL);
    mpq_t r; mpq_init(r);

    trunc_fixed(M, mu, B, tmp);
    mpq_set_z(r, M); mpq_set_ui(rho, 1, 1); mpz_mul_2exp(mpq_denref(rho), mpq_denref(rho), B); mpq_mul(r, r, rho);
    mpfr_set_q(muc, r, MPFR_RNDN);                // the certified center, used for the vector
    mpfr_set_ui(pp, 0, MPFR_RNDN); mpfr_set_ui(pc, 1, MPFR_RNDN); mpfr_set_ui(bp, 0, MPFR_RNDN);
    mpz_set_ui(Vp, 0); trunc_fixed(Vc, pc, B, tmp);
    mpz_set_ui(Sr, 0); mpz_set_ui(Sv, 0); mpz_set_ui(Lp, 0); mpz_set_ui(Up, 0);

    for (long i = 0; i < n; i++) {
        if (!co.symmetric) {                                                        // a_i (floating) and its outward
            co.diag(i, num, den);                                                   // enclosure [Alo, Ahi] of a_i 2^B
            mpz_set(mpq_numref(r), num); mpz_set(mpq_denref(r), den); mpq_canonicalize(r);
            mpfr_set_q(ai, r, MPFR_RNDN);
            mpz_mul_2exp(Alo, mpq_numref(r), B); mpz_fdiv_qr(Alo, s1, Alo, mpq_denref(r));
            if (mpz_sgn(s1) == 0) mpz_set(Ahi, Alo); else mpz_add_ui(Ahi, Alo, 1);
        }
        if (i <= n - 2) {
            co.offdiag2(i + 1, num, den);
            mpz_set(mpq_numref(r), num); mpz_set(mpq_denref(r), den); mpq_canonicalize(r);
            mpfr_set_q(bi, r, MPFR_RNDN); mpfr_sqrt(bi, bi, MPFR_RNDN);          // b_i (floating)
            if (co.symmetric) mpfr_mul(pn, muc, pc, MPFR_RNDN);
            else { mpfr_sub(t, muc, ai, MPFR_RNDN); mpfr_mul(pn, t, pc, MPFR_RNDN); }   // (mu - a_i) p_i
            mpfr_mul(t, bp, pp, MPFR_RNDN);
            mpfr_sub(pn, pn, t, MPFR_RNDN); mpfr_div(pn, pn, bi, MPFR_RNDN);       // p_{i+1}
            trunc_fixed(Vn, pn, B, tmp);
            mpz_mul_2exp(qq, mpq_numref(r), 2 * B);                                 // outward enclosure of b_i 2^B
            mpz_fdiv_qr(qq, s1, qq, mpq_denref(r));
            mpz_sqrt(Li, qq); mpz_mul(s2, Li, Li);
            if (mpz_cmp(s2, qq) == 0 && mpz_sgn(s1) == 0) mpz_set(Ui, Li); else mpz_add_ui(Ui, Li, 1);
        }
        mpz_mul(lo, M, Vc); mpz_neg(lo, lo); mpz_set(hi, lo);                      // -mu v_i
        if (!co.symmetric) {                                                        // + a_i v_i
            if (mpz_sgn(Vc) >= 0) { mpz_addmul(lo, Alo, Vc); mpz_addmul(hi, Ahi, Vc); }
            else                  { mpz_addmul(lo, Ahi, Vc); mpz_addmul(hi, Alo, Vc); }
        }
        if (i >= 1) {
            if (mpz_sgn(Vp) >= 0) { mpz_addmul(lo, Lp, Vp); mpz_addmul(hi, Up, Vp); }
            else                  { mpz_addmul(lo, Up, Vp); mpz_addmul(hi, Lp, Vp); }
        }
        if (i <= n - 2) {
            if (mpz_sgn(Vn) >= 0) { mpz_addmul(lo, Li, Vn); mpz_addmul(hi, Ui, Vn); }
            else                  { mpz_addmul(lo, Ui, Vn); mpz_addmul(hi, Li, Vn); }
        }
        mpz_abs(lo, lo); mpz_abs(hi, hi); if (mpz_cmp(hi, lo) > 0) mpz_swap(lo, hi);
        mpz_addmul(Sr, lo, lo);
        mpz_addmul(Sv, Vc, Vc);
        if (i <= n - 2) {
            mpfr_swap(pp, pc); mpfr_swap(pc, pn); mpfr_set(bp, bi, MPFR_RNDN);
            mpz_swap(Vp, Vc); mpz_swap(Vc, Vn); mpz_swap(Lp, Li); mpz_swap(Up, Ui);
        }
    }
    // rho = (isqrt(Sr) + 1) / (2^B isqrt(Sv))   (outward)
    mpz_sqrt(s1, Sr); mpz_add_ui(s1, s1, 1);
    mpz_sqrt(s2, Sv); mpz_mul_2exp(s2, s2, B);
    mpz_set(mpq_numref(rho), s1); mpz_set(mpq_denref(rho), s2); mpq_canonicalize(rho);
    if (Sv_out) mpz_set(Sv_out, Sv);                              // 2^(2B) ||v||^2, v_0 = 1 exactly (weights, -k)

    mpq_clear(r);
    mpz_clears(num, den, qq, Li, Ui, Lp, Up, Alo, Ahi, Vp, Vc, Vn, lo, hi, Sr, Sv, s1, s2, NULL);
    mpfr_clears(muc, pp, pc, pn, bp, bi, ai, t, tmp, (mpfr_ptr)0);
}

// Bruns' inequality for Legendre zeros (a = 0): x_k in ( cos((2k+2)pi/(2n+1)), cos((2k+1)pi/(2n+1)) ), k = 0 largest.
// These intervals are disjoint, so an enclosure inside the k-th one isolates x_k: inner bounds with directed rounding.
static void bruns_bounds(long n, long k, mpfr_prec_t T, mpq_t lo, mpq_t hi) {
    mpfr_t ang, c; mpfr_init2(ang, T); mpfr_init2(c, T);
    mpfr_const_pi(ang, MPFR_RNDD); mpfr_mul_ui(ang, ang, 2 * k + 2, MPFR_RNDD); mpfr_div_ui(ang, ang, 2 * n + 1, MPFR_RNDD);
    mpfr_cos(c, ang, MPFR_RNDU); mpfr_get_q(lo, c);           // lower angle bound -> lo >= true lower end
    mpfr_const_pi(ang, MPFR_RNDU); mpfr_mul_ui(ang, ang, 2 * k + 1, MPFR_RNDU); mpfr_div_ui(ang, ang, 2 * n + 1, MPFR_RNDU);
    mpfr_cos(c, ang, MPFR_RNDD); mpfr_get_q(hi, c);           // upper angle bound -> hi <= true upper end
    mpfr_clears(ang, c, (mpfr_ptr)0);
}

// Rigorous numbers of eigenvalues of J_n above the rationals s[j]: the pivots d_1 = s - a_0, d_{i+1} = s - a_i - b_i^2/d_i
// in outward-rounded interval arithmetic at precision P, all points in one pass.  out[j] = -1 if a pivot interval
// contains 0 (undecided).
static void sturm_counts(const Coeffs& co, const std::vector<mpq_srcptr>& s, mpfr_prec_t P, long* out) {
    long n = co.n; size_t m = s.size();
    mpfr_t nl, nh, al, ah, tl, th; mpfr_inits2(P, nl, nh, al, ah, tl, th, (mpfr_ptr)0);
    std::unique_ptr<mpfr_t[]> sl(new mpfr_t[m]), sh(new mpfr_t[m]), dl(new mpfr_t[m]), dh(new mpfr_t[m]);
    mpz_t num, den; mpz_inits(num, den, NULL);
    auto diag_bounds = [&](long k) {                                                // a_k in [al, ah]
        co.diag(k, num, den);
        mpfr_set_z(al, num, MPFR_RNDD); mpfr_div_z(al, al, den, MPFR_RNDD);
        mpfr_set_z(ah, num, MPFR_RNDU); mpfr_div_z(ah, ah, den, MPFR_RNDU);
    };
    if (!co.symmetric) diag_bounds(0);
    for (size_t j = 0; j < m; j++) {
        mpfr_inits2(P, sl[j], sh[j], dl[j], dh[j], (mpfr_ptr)0);
        mpfr_set_q(sl[j], s[j], MPFR_RNDD); mpfr_set_q(sh[j], s[j], MPFR_RNDU);
        mpfr_set(dl[j], sl[j], MPFR_RNDD); mpfr_set(dh[j], sh[j], MPFR_RNDU);         // d_1 = s - a_0
        if (!co.symmetric) { mpfr_sub(dl[j], dl[j], ah, MPFR_RNDD); mpfr_sub(dh[j], dh[j], al, MPFR_RNDU); }
        out[j] = 0;
    }
    for (long i = 1; ; i++) {
        for (size_t j = 0; j < m; j++) {
            if (out[j] < 0) continue;
            if (mpfr_sgn(dl[j]) <= 0 && mpfr_sgn(dh[j]) >= 0) out[j] = -1;
            else if (mpfr_sgn(dh[j]) < 0) out[j]++;
        }
        if (i == n) break;
        co.offdiag2(i, num, den);                                                   // b_i^2 in [nl, nh]
        mpfr_set_z(nl, num, MPFR_RNDD); mpfr_div_z(nl, nl, den, MPFR_RNDD);
        mpfr_set_z(nh, num, MPFR_RNDU); mpfr_div_z(nh, nh, den, MPFR_RNDU);
        if (!co.symmetric) diag_bounds(i);                                          // a_i in [al, ah]
        for (size_t j = 0; j < m; j++) {
            if (out[j] < 0) continue;
            if (mpfr_sgn(dl[j]) > 0) { mpfr_div(tl, nl, dh[j], MPFR_RNDD); mpfr_div(th, nh, dl[j], MPFR_RNDU); }   // d > 0
            else                     { mpfr_div(tl, nh, dh[j], MPFR_RNDD); mpfr_div(th, nl, dl[j], MPFR_RNDU); }   // d < 0
            mpfr_sub(dl[j], sl[j], th, MPFR_RNDD); mpfr_sub(dh[j], sh[j], tl, MPFR_RNDU);   // d_{i+1} = s - a_i - b_i^2/d_i
            if (!co.symmetric) { mpfr_sub(dl[j], dl[j], ah, MPFR_RNDD); mpfr_sub(dh[j], dh[j], al, MPFR_RNDU); }
        }
    }
    for (size_t j = 0; j < m; j++) mpfr_clears(sl[j], sh[j], dl[j], dh[j], (mpfr_ptr)0);
    mpz_clears(num, den, NULL); mpfr_clears(nl, nh, al, ah, tl, th, (mpfr_ptr)0);
}

// working precision for interval Sturm counts at points about rho away from a zero
static mpfr_prec_t sturm_prec(long n, const mpq_t rho) {
    long bits = (long)mpz_sizeinbase(mpq_denref(rho), 2) - (long)mpz_sizeinbase(mpq_numref(rho), 2);
    return (mpfr_prec_t)(std::max(bits, 0L) + 64 + 4 * bitlen(n));
}

// Index check: exactly one eigenvalue, the l-th largest, lies in (c - w, c + w], w = 2 rho (retry: 3 rho, 2P).
// With the residual certificate (an eigenvalue within rho of c) this proves |lambda_l - c| <= rho.
static bool sturm_isolates(const Coeffs& co, long l, const mpq_t c, const mpq_t rho) {
    long n = co.n;
    mpq_t w, s_hi, s_lo; mpq_inits(w, s_hi, s_lo, NULL);
    bool ok = false;
    for (int attempt = 0; attempt < 2; attempt++) {
        long long P = (long long)sturm_prec(n, rho) << attempt; if (P > MPFR_PREC_MAX) break;
        mpq_set_ui(w, 2 + attempt, 1); mpq_mul(w, w, rho); mpq_add(s_hi, c, w); mpq_sub(s_lo, c, w);
        long above[2]; sturm_counts(co, {s_hi, s_lo}, (mpfr_prec_t)P, above);
        if (above[0] >= 0 && above[1] >= 0) { ok = (above[0] == l && above[1] == l + 1); break; }
    }
    mpq_clears(w, s_hi, s_lo, NULL);
    return ok;
}

// Exact number of eigenvalues above the rational t = u/v, and whether t is one (*zero).  With a_{i-1} = c/e and
// b_{i-1}^2 = f/g:  N_0 = 1,  N_1 = u e_0 - c_0 v,
//   N_i = (u e_{i-1} - c_{i-1} v) g_{i-1} N_{i-1} - f_{i-1} v^2 e_{i-1} e_{i-2} g_{i-2} N_{i-2}   (g_0 = 1),
// each N_i being Q_i(t) times a positive integer; the count is the number of sign changes of N_0..N_n, zeros skipped.
// Returns -1 if the integers would get too large (about 2^24 bits).
static long exact_count(const Coeffs& co, const mpq_t t, bool* zero) {
    long n = co.n;
    double bu = (double)mpz_sizeinbase(mpq_numref(t), 2), bv = (double)mpz_sizeinbase(mpq_denref(t), 2), per;
    if (co.symmetric)                                          // growth per step (e = 1, short b_k^2 form)
        per = bu + 2 * bv + 2.0 * (double)(mpz_sizeinbase(co.A, 2) + mpz_sizeinbase(co.Q, 2)) + 4.0 * (double)bitlen(n) + 8;
    else {                                                     // every linear factor (2kQ + A + B + 2Q, ...) has < L bits:
        double L = (double)std::max({mpz_sizeinbase(co.A, 2), mpz_sizeinbase(co.B, 2), mpz_sizeinbase(co.Q, 2)})
                 + (double)bitlen(n) + 3;                      // e: 2L, g: 4L, f: 5L bits; s g per step, f v^2 e e' g' per
        per = bu + 2 * bv + 7 * L;                             // two steps
    }
    if ((double)n * per > 16777216.0) return -1;
    mpz_t N0, N1, N2, c, e, f, g, ep, gp, v2, w, s; mpz_inits(N0, N1, N2, c, e, f, g, ep, gp, v2, w, s, NULL);
    mpz_mul(v2, mpq_denref(t), mpq_denref(t));
    mpz_set_ui(N0, 1);
    co.diag(0, c, e); mpz_mul(N1, mpq_numref(t), e); mpz_submul(N1, c, mpq_denref(t));   // u e_0 - c_0 v
    mpz_set(ep, e); mpz_set_ui(gp, 1);
    long changes = 0; int prev = 1;
    auto see = [&](mpz_srcptr z) { int sg = mpz_sgn(z); if (sg != 0) { if (sg != prev) changes++; prev = sg; } };
    see(N1);
    for (long i = 2; i <= n; i++) {
        co.diag(i - 1, c, e); co.offdiag2(i - 1, f, g);
        mpz_mul(s, mpq_numref(t), e); mpz_submul(s, c, mpq_denref(t));                 // u e_{i-1} - c_{i-1} v
        mpz_mul(N2, s, g); mpz_mul(N2, N2, N1);                                        // (...) g_{i-1} N_{i-1}
        mpz_mul(w, f, v2); mpz_mul(w, w, e); mpz_mul(w, w, ep); mpz_mul(w, w, gp); mpz_mul(w, w, N0);
        mpz_sub(N2, N2, w);                                                            // - f v^2 e_{i-1} e_{i-2} g_{i-2} N_{i-2}
        see(N2); mpz_swap(N0, N1); mpz_swap(N1, N2); mpz_set(ep, e); mpz_set(gp, g);
    }
    *zero = mpz_sgn(N1) == 0;
    mpz_clears(N0, N1, N2, c, e, f, g, ep, gp, v2, w, s, NULL);
    return changes;
}

// ---------------------------------------------------------------- roots and their decimal output
struct Root {                           // one zero: candidate x, certified center c, radius rho, printed X
    mpfr_t x; mpq_t c, rho; mpz_t X;    // X / 10^d is the printed value
    mpz_t Sv; unsigned long B = 0;      // the certificate's 2^(2B) ||v||^2 (only if keep_sv: -w -k) and its fixed-point bits B
    bool keep_sv = false;
    Root() { mpfr_init2(x, MPFR_PREC_MIN); mpq_inits(c, rho, NULL); mpz_inits(X, Sv, NULL); }
    ~Root() { mpfr_clear(x); mpq_clears(c, rho, NULL); mpz_clears(X, Sv, NULL); }
    Root(const Root&) = delete; Root& operator=(const Root&) = delete;
};

static void certify_root(const Coeffs& co, Root& r, unsigned long B) {
    mpz_t M; mpz_init(M);
    certify(co, r.x, B, M, r.rho, r.keep_sv ? r.Sv : nullptr); r.B = B;
    mpq_set_z(r.c, M); mpq_div_2exp(r.c, r.c, B);
    mpz_clear(M);
}

// sign(x) floor(|x| 10^D + 1/2): rounding half away from zero; pw = 10^D
static void round_scaled(mpz_t out, const mpq_t x, const mpz_t pw) {
    mpz_t t, d2; mpz_inits(t, d2, NULL);
    mpz_mul(t, mpq_numref(x), pw); mpz_abs(t, t); mpz_mul_2exp(t, t, 1); mpz_add(t, t, mpq_denref(x));
    mpz_mul_2exp(d2, mpq_denref(x), 1); mpz_fdiv_q(out, t, d2);
    if (mpq_sgn(x) < 0) mpz_neg(out, out);
    mpz_clears(t, d2, NULL);
}

// Does the whole enclosure [c - rho, c + rho] round to one decimal with D digits after the point?  Sets r.X to that
// decimal, or else to c rounded.  With *tie: the enclosure contains exactly one rounding tie, (lo + 1/2) / 10^D.
static bool digits_certified(Root& r, const mpz_t pw, mpz_t lo, bool* tie) {
    mpq_t x; mpq_init(x);
    mpq_sub(x, r.c, r.rho); round_scaled(lo, x, pw);
    mpq_add(x, r.c, r.rho); round_scaled(r.X, x, pw);
    bool ok = mpz_cmp(lo, r.X) == 0;
    mpz_sub(r.X, r.X, lo); *tie = mpz_cmp_ui(r.X, 1) == 0;
    round_scaled(r.X, r.c, pw);
    mpq_clear(x);
    return ok;
}

// Decides a rounding tie t = (lo + 1/2) / 10^D inside the enclosure of root l (whose index is proven): Sturm counts at t
// in interval arithmetic, then exact integer counts.  Sets r.X to the correctly rounded (half away from zero) value
// if decided.
static bool resolve_tie(const Coeffs& co, long l, Root& r, const mpz_t pw, const mpz_t lo) {
    long n = co.n;
    mpq_t t; mpq_init(t);
    mpz_mul_2exp(mpq_numref(t), lo, 1); mpz_add_ui(mpq_numref(t), mpq_numref(t), 1);
    mpz_mul_2exp(mpq_denref(t), pw, 1); mpq_canonicalize(t);
    long above = -1; bool zero = false;
    for (int attempt = 0; attempt < 4 && above < 0; attempt++) {
        long long P = (long long)sturm_prec(n, r.rho) << attempt; if (P > MPFR_PREC_MAX) break;
        sturm_counts(co, {t}, (mpfr_prec_t)P, &above);
    }
    if (above < 0) above = exact_count(co, t, &zero);     // undecided: t may be the zero itself
    bool decided = above >= 0;
    if (decided) {                                             // lambda_l > t rounds up; lambda_l = t rounds away from zero
        mpz_set(r.X, lo);
        if (above > l || (zero && mpz_sgn(lo) >= 0)) mpz_add_ui(r.X, r.X, 1);
    }
    mpq_clear(t);
    return decided;
}

// X / 10^D in fixed-point notation
static std::string fixed_string(const mpz_t X, long D) {
    std::string s(mpz_sizeinbase(X, 10) + 2, '\0');
    mpz_get_str(&s[0], 10, X); s.resize(strlen(s.c_str()));
    std::string sign; if (s[0] == '-') { sign = "-"; s.erase(0, 1); }
    if ((long)s.size() < D + 1) s.insert(0, (size_t)(D + 1 - (long)s.size()), '0');
    s.insert(s.size() - (size_t)D, ".");
    return sign + s;
}

// the value X / 10^D (pw = 10^D) as text and a radius about it: rho + |X / 10^D - c|
static void printed(const Root& r, const mpz_t X, const mpz_t pw, long D, std::string& text, mpq_t radius) {
    text = fixed_string(X, D);
    mpq_set_z(radius, X); mpz_set(mpq_denref(radius), pw); mpq_canonicalize(radius);
    mpq_sub(radius, radius, r.c); mpq_abs(radius, radius); mpq_add(radius, radius, r.rho);
}

// ---------------------------------------------------------------- quadrature weights (-w)
// w_k = mu_0 (u_k)_0^2 (Golub-Welsch, u_k the unit eigenvector of J_n), mu_0 = int (1-x)^alpha (1+x)^beta dx
// = 2^(s+1) Gamma(alpha+1) Gamma(beta+1) / Gamma(s+2), s = alpha + beta.
// All-roots mode: the classical product form w_k = K / ((1 - x_k^2) prod_{j!=k} (x_k - x_j)^2), K = (2n+s+1) mu_0
// prod_{i=1..n} b_i^2, over the certified enclosures of all n zeros; computed as K' / ((1 - x_k^2) prod (2(x_k - x_j))^2)
// with K' = K 4^(n-1), which stays in range.  Single-root mode (-k): with the certificate's vector v (v_0 = 1) and a
// proven gap delta to the other eigenvalues, sigma = rho/delta: |(u_k)_0| in [1/||v|| - sigma, (1/||v|| + sigma) / sqrt(1 - sigma^2)].
enum { WT_OK = 0, WT_EDGE, WT_WIDE, WT_RANGE, WT_GAP, WT_VECTOR };
static const char* const weight_why[] = {
    "", "the enclosure of its zero reaches -1 or 1", "the enclosures of the zeros are too wide",
    "out of the exponent range 2^(+-2^24)", "no gap to the other zeros proven", "rho/delta >= 1/||v||: the eigenvector bound is void" };

// weights, mu_0 and K' are kept within 2^(+-2^24): they are decided on exact rationals of about that many bits
static const mpfr_exp_t W_EXP_MAX = (mpfr_exp_t)1 << 24;
static bool exp_capped(mpfr_t x) {                                   // NaN and infinity count as out of range
    return mpfr_zero_p(x) || (mpfr_regular_p(x) && mpfr_get_exp(x) <= W_EXP_MAX && mpfr_get_exp(x) >= -W_EXP_MAX);
}

struct MpfrVec {                        // MPFR numbers, cleared on destruction
    std::unique_ptr<mpfr_t[]> v; size_t n = 0;
    void init(size_t count, mpfr_prec_t p) { clear(); v.reset(new mpfr_t[count]); n = count; for (size_t i = 0; i < n; i++) mpfr_init2(v[i], p); }
    void clear() { for (size_t i = 0; i < n; i++) mpfr_clear(v[i]); n = 0; v.reset(); }
    ~MpfrVec() { clear(); }
    mpfr_ptr operator[](size_t i) { return v[i]; }
};

// an L >= 0 with |lnGamma(a)| < 2^L for the rational a > 0 (also |a| < 2^L); it only chooses a precision, so it comes
// from the bit lengths (alpha = 10^400 is inf as a double)
static long lngamma_log2(const mpq_t a) {
    long e = (long)mpz_sizeinbase(mpq_numref(a), 2) - (long)mpz_sizeinbase(mpq_denref(a), 2);   // 2^(e-1) < a < 2^(e+1)
    long big = std::max(e, 0L) + 1;
    return big + bitlen(big + 2) + 2 + (e < 0 ? bitlen(2 - e) : 0);
}

// lnGamma over the enclosure of the rational a > 0, rounded outward into [lo, hi] (at their precision).  lnGamma decreases
// on (0, x0] and increases on [x0, inf), x0 = 1.4616321449683623... in (1.461632144968362, 1.461632144968363); an
// enclosure across x0 lies in [1, 2], where |psi| <= gamma < 0.58 (mean value: lower bound) and lnGamma is convex.
static void lngamma_enclose(const mpq_t a, mpfr_t lo, mpfr_t hi) {
    mpfr_prec_t p = mpfr_get_prec(lo);
    mpfr_t al, ah, t, u; mpfr_inits2(p, al, ah, t, u, (mpfr_ptr)0);
    mpfr_set_q(al, a, MPFR_RNDD); mpfr_set_q(ah, a, MPFR_RNDU);
    if (mpfr_cmp_d(ah, 1.461632144968362) <= 0) { mpfr_lngamma(lo, ah, MPFR_RNDD); mpfr_lngamma(hi, al, MPFR_RNDU); }
    else if (mpfr_cmp_d(al, 1.461632144968363) >= 0) { mpfr_lngamma(lo, al, MPFR_RNDD); mpfr_lngamma(hi, ah, MPFR_RNDU); }
    else {
        mpfr_lngamma(t, al, MPFR_RNDD); mpfr_lngamma(u, ah, MPFR_RNDD); mpfr_min(lo, t, u, MPFR_RNDD);
        mpfr_sub(t, ah, al, MPFR_RNDU); mpfr_mul_d(t, t, 0.58, MPFR_RNDU); mpfr_sub(lo, lo, t, MPFR_RNDD);
        mpfr_lngamma(t, al, MPFR_RNDU); mpfr_lngamma(u, ah, MPFR_RNDU); mpfr_max(hi, t, u, MPFR_RNDU);
    }
    mpfr_clears(al, ah, t, u, (mpfr_ptr)0);
}

// precision of mu_0 and K: the weights' bits, the ladder's 448 = 64 + 128 + 256, and the size of the cancelling terms
static mpfr_prec_t mu0_prec(long n, long digits, const mpq_t alpha, const mpq_t beta) {
    mpq_t a, one; mpq_inits(a, one, NULL); mpq_set_ui(one, 1, 1);
    long L = 0;
    mpq_add(a, alpha, one); L = std::max(L, lngamma_log2(a));
    mpq_add(a, beta, one); L = std::max(L, lngamma_log2(a));
    mpq_add(a, alpha, beta); mpq_add(a, a, one); mpq_add(a, a, one); L = std::max(L, lngamma_log2(a));      // s + 2
    mpq_sub(a, a, one); if (mpq_sgn(a) != 0) { mpq_abs(a, a); L = std::max(L, lngamma_log2(a)); }          // |s + 1|
    mpq_clears(a, one, NULL);
    return (mpfr_prec_t)(std::ceil((double)digits * 3.3219280948873626) + 8 + 448 + bitlen(n) + L + 64);
}

// mu_0 in [lo, hi] (at their precision) through ln mu_0 = (s+1) ln 2 + lnGamma(alpha+1) + lnGamma(beta+1) - lnGamma(s+2);
// false if it is out of range (MPFR's, or beyond 2^(+-2^24)).  Each lnGamma term is evaluated at its own precision
// q_i = p - Lmax + L_i (at least 64; L_i its lngamma_log2, Lmax the largest of them and of the |s+1| term): the same
// absolute error for every term, and a small argument next to a huge one does not pay MPFR's lnGamma setup at the
// huge one's precision.  The sum is accumulated at p with outward rounding.
static bool mu0_enclose(const mpq_t alpha, const mpq_t beta, mpfr_t lo, mpfr_t hi) {
    mpfr_prec_t p = mpfr_get_prec(lo);
    mpq_t a, s1; mpq_inits(a, s1, NULL);
    mpfr_t l, h, gl, gh, ll, lh, tl, th; mpfr_inits2(p, l, h, gl, gh, ll, lh, tl, th, (mpfr_ptr)0);
    mpfr_clear_flags();
    mpq_add(s1, alpha, beta); mpq_set_ui(a, 1, 1); mpq_add(s1, s1, a);                         // s + 1
    mpfr_const_log2(ll, MPFR_RNDD); mpfr_const_log2(lh, MPFR_RNDU);                           // (s+1) ln 2, sign-aware
    mpfr_set_q(tl, s1, MPFR_RNDD); mpfr_set_q(th, s1, MPFR_RNDU);
    if (mpfr_sgn(tl) >= 0)      { mpfr_mul(l, tl, ll, MPFR_RNDD); mpfr_mul(h, th, lh, MPFR_RNDU); }
    else if (mpfr_sgn(th) <= 0) { mpfr_mul(l, tl, lh, MPFR_RNDD); mpfr_mul(h, th, ll, MPFR_RNDU); }
    else                        { mpfr_mul(l, tl, lh, MPFR_RNDD); mpfr_mul(h, th, lh, MPFR_RNDU); }
    long Li[3], Lmax = 0;                                            // the terms' sizes, as in mu0_prec
    for (int i = 0; i < 3; i++) { mpq_set_ui(a, 1, 1); mpq_add(a, a, i == 0 ? alpha : i == 1 ? beta : s1); Li[i] = lngamma_log2(a); Lmax = std::max(Lmax, Li[i]); }
    if (mpq_sgn(s1) != 0) { mpq_abs(a, s1); Lmax = std::max(Lmax, lngamma_log2(a)); }          // |s + 1|
    for (int i = 0; i < 3; i++) {                                    // + lnGamma(alpha+1) + lnGamma(beta+1) - lnGamma(s+2)
        mpq_set_ui(a, 1, 1); mpq_add(a, a, i == 0 ? alpha : i == 1 ? beta : s1);
        mpfr_prec_t q = std::max<mpfr_prec_t>(64, p - (mpfr_prec_t)(Lmax - Li[i]));
        mpfr_set_prec(gl, q); mpfr_set_prec(gh, q);
        lngamma_enclose(a, gl, gh);
        if (i < 2) { mpfr_add(l, l, gl, MPFR_RNDD); mpfr_add(h, h, gh, MPFR_RNDU); }
        else       { mpfr_sub(l, l, gh, MPFR_RNDD); mpfr_sub(h, h, gl, MPFR_RNDU); }
    }
    mpfr_exp(lo, l, MPFR_RNDD); mpfr_exp(hi, h, MPFR_RNDU);
    bool ok = !mpfr_overflow_p() && !mpfr_underflow_p() && !mpfr_nanflag_p() && mpfr_sgn(lo) > 0 && mpfr_number_p(hi)
              && exp_capped(lo) && exp_capped(hi);
    mpfr_clears(l, h, gl, gh, ll, lh, tl, th, (mpfr_ptr)0); mpq_clears(a, s1, NULL);
    return ok;
}

// mu_0 in closed form when alpha and beta are integers or half-integers, both at most 2^16 (Legendre, Chebyshev,
// Gegenbauer with integer or half-integer lambda, integer pairs): Gamma(j) = (j-1)!, Gamma(j + 1/2) = (2j)! / (4^j j!)
// sqrt(pi), so mu_0 is a rational R (two integers), R pi (two half-integers) or R sqrt(2) (one of each: 2^(s+1) has a
// half-integer exponent).  R is exact; R and the constant are rounded outward into [lo, hi] (at their precision).
// MPFR's lnGamma would cost a setup on every run that grows steeply with the precision (about 40 s at 34,000 bits for
// small arguments).  False if not applicable.  alpha, beta <= 2^16 keep |log2 mu_0| below 2^17, far inside the 2^24
// cap, and nothing can overflow, so no range check is needed.
static bool mu0_exact(const mpq_t alpha, const mpq_t beta, mpfr_t lo, mpfr_t hi) {
    const unsigned long LIM = 1UL << 16;
    unsigned long twice[2];                                          // 2 alpha + 2, 2 beta + 2: twice the Gamma arguments
    for (int i = 0; i < 2; i++) {
        mpq_srcptr v = i == 0 ? alpha : beta;
        bool half = mpz_cmp_ui(mpq_denref(v), 2) == 0;
        if ((!half && mpz_cmp_ui(mpq_denref(v), 1) != 0) || mpz_cmp_ui(mpq_numref(v), half ? 2 * LIM : LIM) > 0) return false;
        twice[i] = (unsigned long)(mpz_get_si(mpq_numref(v)) * (half ? 1 : 2) + 2);   // alpha > -1: numerator >= -1, so >= 1
    }
    mpz_t num, den, f; mpz_inits(num, den, f, NULL);
    mpz_set_ui(num, 1); mpz_set_ui(den, 1);
    int halves = 0;                                                  // sqrt(pi) factors in the numerator minus the denominator
    auto gamma_half = [&](unsigned long t, mpz_t into_num, mpz_t into_den) {   // Gamma(t/2) / sqrt(pi)^(t odd)
        if (t % 2 == 0) { mpz_fac_ui(f, t / 2 - 1); mpz_mul(into_num, into_num, f); return 0; }
        unsigned long j = (t - 1) / 2;                               // Gamma(j + 1/2) = (2j)! / (4^j j!) sqrt(pi)
        mpz_fac_ui(f, 2 * j); mpz_mul(into_num, into_num, f);
        mpz_fac_ui(f, j); mpz_mul(into_den, into_den, f); mpz_mul_2exp(into_den, into_den, 2 * j);
        return 1;
    };
    halves += gamma_half(twice[0], num, den);                        // Gamma(alpha + 1)
    halves += gamma_half(twice[1], num, den);                        // Gamma(beta + 1)
    halves -= gamma_half(twice[0] + twice[1], den, num);             // / Gamma(s + 2), 2(s + 2) = 2 alpha + 2 beta + 4
    unsigned long two_s1 = twice[0] + twice[1] - 2;                  // 2 (s + 1) >= 0
    mpz_mul_2exp(num, num, two_s1 / 2);                              // 2^(s+1) = 2^floor(s+1) (* sqrt(2) if s + 1 is a half)
    mpq_t R; mpq_init(R); mpz_set(mpq_numref(R), num); mpz_set(mpq_denref(R), den); mpq_canonicalize(R);
    mpfr_t c; mpfr_init2(c, mpfr_get_prec(lo));
    mpfr_set_q(lo, R, MPFR_RNDD); mpfr_set_q(hi, R, MPFR_RNDU);
    if (halves == 2) { mpfr_const_pi(c, MPFR_RNDD); mpfr_mul(lo, lo, c, MPFR_RNDD); mpfr_const_pi(c, MPFR_RNDU); mpfr_mul(hi, hi, c, MPFR_RNDU); }
    if (two_s1 % 2) { mpfr_sqrt_ui(c, 2, MPFR_RNDD); mpfr_mul(lo, lo, c, MPFR_RNDD); mpfr_sqrt_ui(c, 2, MPFR_RNDU); mpfr_mul(hi, hi, c, MPFR_RNDU); }
    mpfr_clear(c); mpq_clear(R); mpz_clears(num, den, f, NULL);
    return true;
}

// K' = (2n+s+1) mu_0 prod_{i=1..n} (4 b_i^2) / 4 in [lo, hi] (at their precision), mu_0 in [ml, mh]; false if out of range
static bool kprime_enclose(const Coeffs& co, const mpq_t alpha, const mpq_t beta, mpfr_t ml, mpfr_t mh, mpfr_t lo, mpfr_t hi) {
    long n = co.n; mpfr_prec_t p = mpfr_get_prec(lo);
    mpz_t num, den; mpz_inits(num, den, NULL); mpq_t c, t; mpq_inits(c, t, NULL);
    mpfr_t tl, th; mpfr_inits2(p, tl, th, (mpfr_ptr)0);
    mpfr_clear_flags();
    mpq_add(c, alpha, beta); mpq_set_si(t, 2 * n + 1, 1); mpq_add(c, c, t);                    // 2n + s + 1 > 0
    mpfr_set_q(lo, c, MPFR_RNDD); mpfr_set_q(hi, c, MPFR_RNDU);
    mpfr_mul(lo, lo, ml, MPFR_RNDD); mpfr_mul(hi, hi, mh, MPFR_RNDU);
    for (long i = 1; i <= n; i++) {
        co.offdiag2(i, num, den); mpz_mul_2exp(num, num, 2);                                    // 4 b_i^2 = num/den
        mpfr_set_z(tl, num, MPFR_RNDD); mpfr_div_z(tl, tl, den, MPFR_RNDD); mpfr_mul(lo, lo, tl, MPFR_RNDD);
        mpfr_set_z(th, num, MPFR_RNDU); mpfr_div_z(th, th, den, MPFR_RNDU); mpfr_mul(hi, hi, th, MPFR_RNDU);
    }
    mpfr_div_2ui(lo, lo, 2, MPFR_RNDD); mpfr_div_2ui(hi, hi, 2, MPFR_RNDU);
    bool ok = !mpfr_overflow_p() && !mpfr_underflow_p() && !mpfr_nanflag_p() && mpfr_sgn(lo) > 0 && mpfr_number_p(hi)
              && exp_capped(lo) && exp_capped(hi);
    mpfr_clears(tl, th, (mpfr_ptr)0); mpq_clears(c, t, NULL); mpz_clears(num, den, NULL);
    return ok;
}

// 1 - x_0 >= Lp = 2(alpha+1) / (n(n+s+1)) and 1 + x_{n-1} >= Lm = 2(beta+1) / (n(n+s+1)), from sum_j 1/(1 - x_j) =
// P_n'(1)/P_n(1) = n(n+s+1) / (2(alpha+1)) with positive terms (and the mirror identity at -1)
static void endpoint_bounds(long n, const mpq_t alpha, const mpq_t beta, mpq_t Lp, mpq_t Lm) {
    mpq_t d, one; mpq_inits(d, one, NULL); mpq_set_ui(one, 1, 1);
    mpq_add(d, alpha, beta); mpq_add(d, d, one); mpq_set_si(Lp, n, 1); mpq_add(d, d, Lp); mpq_mul(d, d, Lp);   // n(n+s+1)
    mpq_add(Lp, alpha, one); mpq_mul_2exp(Lp, Lp, 1); mpq_div(Lp, Lp, d);
    mpq_add(Lm, beta, one); mpq_mul_2exp(Lm, Lm, 1); mpq_div(Lm, Lm, d);
    mpq_clears(d, one, NULL);
}

// All-roots weight at position p of the n zeros in decreasing order (symmetric: the positive zeros, 0 for odd n, the
// mirror images): zc the exact dyadic centers (precision pd), zr the radii rounded up.  Each difference and 1 -+ x is
// formed exactly at precision pd and rounded outward once to pw (no cancellation near +-1); 1 - x_0 >= Lp and
// 1 + x_{n-1} >= Lm.  Sets [wl, wh], the sensitivity S = sum_j 1/|x_p - x_j| + 2|x_p|/(1 - x_p^2) (an estimate) and
// *edge (the enclosure reaches -1 or 1); returns WT_OK or why there is no positive enclosure.
static int weight_product(long p, long n, mpfr_t* zc, mpfr_t* zr, mpfr_t Kl, mpfr_t Kh, const mpq_t Lp, const mpq_t Lm,
                          mpfr_prec_t pd, mpfr_prec_t pw, mpfr_t wl, mpfr_t wh, mpfr_t S, bool* edge) {
    mpfr_t d, rs, t, fl, fh, ol, oh, Pl, Ph, u;
    mpfr_init2(d, pd); mpfr_inits2(64, rs, t, (mpfr_ptr)0); mpfr_inits2(pw, fl, fh, ol, oh, Pl, Ph, u, (mpfr_ptr)0);
    int why = WT_OK; *edge = false;
    mpfr_clear_flags();
    mpfr_set_ui(Pl, 1, MPFR_RNDN); mpfr_set_ui(Ph, 1, MPFR_RNDN); mpfr_set_ui(S, 0, MPFR_RNDN);
    for (long j = 0; j < n; j++) {
        if (j == p) continue;
        mpfr_sub(d, zc[p], zc[j], MPFR_RNDN); mpfr_abs(d, d, MPFR_RNDN);                         // exact
        mpfr_add(rs, zr[p], zr[j], MPFR_RNDU);
        mpfr_sub(fl, d, rs, MPFR_RNDD); mpfr_add(fh, d, rs, MPFR_RNDU);
        if (mpfr_sgn(fl) <= 0) { why = WT_WIDE; break; }
        mpfr_mul(Pl, Pl, fl, MPFR_RNDD); mpfr_mul(Ph, Ph, fh, MPFR_RNDU);                        // prod |x_p - x_j|
        mpfr_ui_div(t, 1, d, MPFR_RNDN); mpfr_add(S, S, t, MPFR_RNDN);
    }
    if (why == WT_OK) {
        mpfr_mul_2ui(Pl, Pl, (unsigned long)(n - 1), MPFR_RNDD); mpfr_mul_2ui(Ph, Ph, (unsigned long)(n - 1), MPFR_RNDU);
        mpfr_sqr(Pl, Pl, MPFR_RNDD); mpfr_sqr(Ph, Ph, MPFR_RNDU);                                // prod (2(x_p - x_j))^2
        mpfr_ui_sub(d, 1, zc[p], MPFR_RNDN); mpfr_set(t, d, MPFR_RNDN);                         // 1 - c, exact (t: 64 bits)
        mpfr_sub(fl, d, zr[p], MPFR_RNDD); mpfr_add(fh, d, zr[p], MPFR_RNDU);
        if (mpfr_sgn(fl) <= 0) *edge = true;
        if (p == 0) { mpfr_set_q(u, Lp, MPFR_RNDD); mpfr_max(fl, fl, u, MPFR_RNDD); }
        mpfr_add_ui(d, zc[p], 1, MPFR_RNDN); mpfr_mul(t, t, d, MPFR_RNDN);                     // 1 + c, exact; t = 1 - c^2
        mpfr_sub(ol, d, zr[p], MPFR_RNDD); mpfr_add(oh, d, zr[p], MPFR_RNDU);
        if (mpfr_sgn(ol) <= 0) *edge = true;
        if (p == n - 1) { mpfr_set_q(u, Lm, MPFR_RNDD); mpfr_max(ol, ol, u, MPFR_RNDD); }
        if (mpfr_sgn(fl) <= 0 || mpfr_sgn(ol) <= 0) why = WT_EDGE;
        else {
            mpfr_mul(ol, ol, fl, MPFR_RNDD); mpfr_mul(oh, oh, fh, MPFR_RNDU);                  // 1 - x^2 in [ol, oh]
            if (mpfr_sgn(t) > 0) {                                                               // S += 2|c| / (1 - c^2)
                mpfr_abs(rs, zc[p], MPFR_RNDN); mpfr_mul_2ui(rs, rs, 1, MPFR_RNDN); mpfr_div(rs, rs, t, MPFR_RNDN);
                mpfr_add(S, S, rs, MPFR_RNDN);
            } else mpfr_set_inf(S, 1);
            mpfr_mul(u, oh, Ph, MPFR_RNDU); mpfr_div(wl, Kl, u, MPFR_RNDD);
            mpfr_mul(u, ol, Pl, MPFR_RNDD); mpfr_div(wh, Kh, u, MPFR_RNDU);
        }
    }
    if (why == WT_OK && (mpfr_overflow_p() || mpfr_underflow_p() || mpfr_nanflag_p() || mpfr_sgn(wl) <= 0 || !mpfr_number_p(wh)
                         || !exp_capped(wl) || !exp_capped(wh)))
        why = WT_RANGE;
    mpfr_clear(d); mpfr_clears(rs, t, fl, fh, ol, oh, Pl, Ph, u, (mpfr_ptr)0);
    return why;
}

// Bruns (Legendre, -k): x_{k+1} < cos((2k+3)pi/(2n+1)) and x_{k-1} > cos(2k pi/(2n+1)), so the gap to the other zeros is
// delta >= c - the first, and >= the second - c for k >= 1 (directed rounding; indices over all n zeros)
static void bruns_gap(long n, long k, mpfr_prec_t T, const mpq_t c, mpq_t delta) {
    mpfr_t ang, cs; mpfr_init2(ang, T); mpfr_init2(cs, T); mpq_t q; mpq_init(q);
    mpfr_const_pi(ang, MPFR_RNDD); mpfr_mul_ui(ang, ang, (unsigned long)(2 * k + 3), MPFR_RNDD);
    mpfr_div_ui(ang, ang, (unsigned long)(2 * n + 1), MPFR_RNDD);
    mpfr_cos(cs, ang, MPFR_RNDU); mpfr_get_q(q, cs); mpq_sub(delta, c, q);
    if (k >= 1) {
        mpfr_const_pi(ang, MPFR_RNDU); mpfr_mul_ui(ang, ang, (unsigned long)(2 * k), MPFR_RNDU);
        mpfr_div_ui(ang, ang, (unsigned long)(2 * n + 1), MPFR_RNDU);
        mpfr_cos(cs, ang, MPFR_RNDD); mpfr_get_q(q, cs); mpq_sub(q, q, c);
        if (mpq_cmp(q, delta) < 0) mpq_set(delta, q);
    }
    mpfr_clears(ang, cs, (mpfr_ptr)0); mpq_clear(q);
}

// -k: N(c + gu) = k and N(c - gd) = k + 1 (N(t) = eigenvalues > t) leave exactly the k-th eigenvalue in (c - gd, c + gu];
// one side only at the ends (k = 0: nothing above; k = n - 1: nothing below).  gu, gd: the seeds in (raised to at least
// 64 rho), the proven half-widths out (at least 4 rho, so the certified enclosure lies inside and its index is k).  A
// wrong count halves that side (at most 4 times), an undecided one doubles the precision (at most twice); a count still
// undecided at the last precision is treated as wrong (that side is halved).
static bool sturm_gap(const Coeffs& co, long k, const mpq_t c, const mpq_t rho, mpq_t gu, mpq_t gd) {
    long n = co.n;
    bool up = k > 0, dn = k < n - 1;
    mpq_t fl, su, sd; mpq_inits(fl, su, sd, NULL);
    mpq_set_ui(fl, 64, 1); mpq_mul(fl, fl, rho);
    if (mpq_cmp(gu, fl) < 0) mpq_set(gu, fl);
    if (mpq_cmp(gd, fl) < 0) mpq_set(gd, fl);
    mpq_set_ui(fl, 4, 1); mpq_mul(fl, fl, rho);
    bool ok = false;
    for (int h = 0; h <= 4; h++) {
        if ((up && mpq_cmp(gu, fl) < 0) || (dn && mpq_cmp(gd, fl) < 0)) break;
        mpq_add(su, c, gu); mpq_sub(sd, c, gd);
        long cu = -1, cd = -1;
        for (int a = 0; a < 3; a++) {
            long long P = (long long)sturm_prec(n, rho) << a; if (P > MPFR_PREC_MAX) break;
            std::vector<mpq_srcptr> pts; if (up) pts.push_back(su); if (dn) pts.push_back(sd);
            long out[2] = {-1, -1}; sturm_counts(co, pts, (mpfr_prec_t)P, out);
            if (up) cu = out[0];
            if (dn) cd = out[up ? 1 : 0];
            if ((!up || cu >= 0) && (!dn || cd >= 0)) break;
        }
        bool okup = !up || cu == k, okdn = !dn || cd == k + 1;
        if (okup && okdn) { ok = true; break; }
        if (!okup) mpq_div_2exp(gu, gu, 1);
        if (!okdn) mpq_div_2exp(gd, gd, 1);
    }
    mpq_clears(fl, su, sd, NULL);
    return ok;
}

// -k: the weight from the certificate's vector (1/||v|| in [q_lo, q_hi] = [2^B / (isqrt(S_v) + 1), 2^B / isqrt(S_v)])
// and sigma = rho/delta rounded up: w in [mu_lo (q_lo - sigma)^2, mu_hi (q_hi + sigma)^2 / (1 - sigma^2)], at the precision of
// wl, wh.  Valid only if sigma < q_lo (otherwise WT_VECTOR: a non-positive lower bound is never squared).
static int weight_eigen(const Root& r, const mpq_t delta, mpfr_t ml, mpfr_t mh, mpfr_t wl, mpfr_t wh) {
    mpfr_prec_t p = mpfr_get_prec(wl);
    mpz_t s; mpz_init(s); mpz_sqrt(s, r.Sv);                     // >= 2^B, since v_0 = 1
    mpq_t q; mpq_init(q);
    mpfr_t ql, qh, sh, t; mpfr_inits2(p, ql, qh, sh, t, (mpfr_ptr)0);
    mpfr_clear_flags();
    mpz_add_ui(s, s, 1); mpfr_set_z(t, s, MPFR_RNDU); mpfr_ui_div(ql, 1, t, MPFR_RNDD); mpfr_mul_2ui(ql, ql, r.B, MPFR_RNDD);
    mpz_sub_ui(s, s, 1); mpfr_set_z(t, s, MPFR_RNDD); mpfr_ui_div(qh, 1, t, MPFR_RNDU); mpfr_mul_2ui(qh, qh, r.B, MPFR_RNDU);
    mpq_div(q, r.rho, delta); mpfr_set_q(sh, q, MPFR_RNDU);
    int why = WT_OK;
    if (mpfr_cmp(sh, ql) >= 0) why = WT_VECTOR;
    else {
        mpfr_sub(ql, ql, sh, MPFR_RNDD); mpfr_add(qh, qh, sh, MPFR_RNDU);
        mpfr_sqr(t, sh, MPFR_RNDU); mpfr_ui_sub(t, 1, t, MPFR_RNDD);                                // 1 - s^2 > 0
        mpfr_sqr(ql, ql, MPFR_RNDD); mpfr_mul(wl, ml, ql, MPFR_RNDD);
        mpfr_sqr(qh, qh, MPFR_RNDU); mpfr_mul(wh, mh, qh, MPFR_RNDU); mpfr_div(wh, wh, t, MPFR_RNDU);
        if (mpfr_overflow_p() || mpfr_underflow_p() || mpfr_nanflag_p() || mpfr_sgn(wl) <= 0 || !mpfr_number_p(wh)
            || !exp_capped(wl) || !exp_capped(wh)) why = WT_RANGE;
    }
    mpfr_clears(ql, qh, sh, t, (mpfr_ptr)0); mpq_clear(q); mpz_clear(s);
    return why;
}

// x > 0 rounded half away from zero to d significant digits: m 10^(e-d+1), 10^(d-1) <= m < 10^d.  e = floor(log10 x) is
// estimated from the bit lengths and corrected by exact comparisons; m = 10^d carries into the next decade.
static void round_sig(const mpq_t x, long d, mpz_t m, long* e) {
    long b = (long)mpz_sizeinbase(mpq_numref(x), 2) - (long)mpz_sizeinbase(mpq_denref(x), 2);   // 2^(b-1) < x < 2^(b+1)
    long ee = (long)std::floor((double)(b - 1) * 0.30102999566398120);
    mpz_t p, q, t; mpz_inits(p, q, t, NULL);
    auto scaled = [&](long sh) {                                     // p / q = x 10^sh
        mpz_set(p, mpq_numref(x)); mpz_set(q, mpq_denref(x));
        if (sh >= 0) { mpz_ui_pow_ui(t, 10, (unsigned long)sh); mpz_mul(p, p, t); }
        else         { mpz_ui_pow_ui(t, 10, (unsigned long)-sh); mpz_mul(q, q, t); }
    };
    for (;;) { scaled(-ee); if (mpz_cmp(p, q) >= 0) break; ee--; }          // x >= 10^ee
    for (;;) { scaled(-ee - 1); if (mpz_cmp(p, q) < 0) break; ee++; }       // x < 10^(ee+1)
    scaled(d - 1 - ee);                                                     // m = floor(x 10^(d-1-ee) + 1/2)
    mpz_mul_2exp(p, p, 1); mpz_add(p, p, q); mpz_mul_2exp(q, q, 1); mpz_fdiv_q(m, p, q);
    mpz_ui_pow_ui(t, 10, (unsigned long)d);
    if (mpz_cmp(m, t) == 0) { mpz_ui_pow_ui(m, 10, (unsigned long)(d - 1)); ee++; }
    *e = ee;
    mpz_clears(p, q, t, NULL);
}

// m 10^(e-d+1) as a rational, and as text "D.DDDe+EE" (d = 1: "De+EE")
static void sig_value(const mpz_t m, long e, long d, mpq_t W) {
    long k = e - d + 1; mpz_t t; mpz_init(t); mpz_ui_pow_ui(t, 10, (unsigned long)(k < 0 ? -k : k));
    mpq_set_z(W, m);
    if (k >= 0) mpz_mul(mpq_numref(W), mpq_numref(W), t); else mpz_mul(mpq_denref(W), mpq_denref(W), t);
    mpq_canonicalize(W); mpz_clear(t);
}
static std::string sig_string(const mpz_t m, long e, long d) {
    std::string s(mpz_sizeinbase(m, 10) + 2, '\0'); mpz_get_str(&s[0], 10, m); s.resize(strlen(s.c_str()));
    if (d > 1) s.insert(1, ".");
    char buf[32]; snprintf(buf, sizeof buf, "e%c%02ld", e < 0 ? '-' : '+', e < 0 ? -e : e);
    return s + buf;
}

struct Weight {                         // enclosure [lo, hi] (exact) or why there is none; printed value m 10^(e-d+1)
    mpq_t lo, hi; mpz_t m; long e = 0; int why = WT_GAP; bool ok = false;
    Weight() { mpq_inits(lo, hi, NULL); mpz_init(m); }
    ~Weight() { mpq_clears(lo, hi, NULL); mpz_clear(m); }
    Weight(const Weight&) = delete; Weight& operator=(const Weight&) = delete;
};

// ok if both ends of the enclosure round to the same d significant digits (round_sig is monotone); otherwise the
// printed value is the midpoint rounded
static void decide_weight(Weight& w, long d) {
    w.ok = false;
    if (w.why != WT_OK) return;
    mpz_t m2; mpz_init(m2); long e2;
    round_sig(w.lo, d, w.m, &w.e); round_sig(w.hi, d, m2, &e2);
    w.ok = w.e == e2 && mpz_cmp(w.m, m2) == 0;
    if (!w.ok) { mpq_t mid; mpq_init(mid); mpq_add(mid, w.lo, w.hi); mpq_div_2exp(mid, mid, 1); round_sig(mid, d, w.m, &w.e); mpq_clear(mid); }
    mpz_clear(m2);
}

// the value m 10^(e-d+1) as text and the radius about it: max(|value - lo|, |hi - value|)
static std::string sig_text(const Weight& w, const mpz_t m, long e, long d, mpq_t radius) {
    mpq_t W, t; mpq_inits(W, t, NULL);
    sig_value(m, e, d, W);
    mpq_sub(t, W, w.lo); mpq_abs(radius, t);
    mpq_sub(t, w.hi, W); mpq_abs(t, t); if (mpq_cmp(t, radius) > 0) mpq_set(radius, t);
    mpq_clears(W, t, NULL);
    return sig_string(m, e, d);
}

// ---------------------------------------------------------------- files, messages, memory, command line
#ifdef _WIN32                           // arguments and file names are UTF-8; Windows APIs get UTF-16
static std::wstring wide(const char* s, UINT cp = CP_UTF8) {
    int len = MultiByteToWideChar(cp, 0, s, -1, NULL, 0);
    std::wstring w(len > 0 ? (size_t)len : 1, L'\0');
    if (len > 0) MultiByteToWideChar(cp, 0, s, -1, &w[0], len);
    w.resize(wcslen(w.c_str())); return w;
}
static bool utf8(const wchar_t* w, std::string& s, bool strict) {   // strict: false for text that is not valid UTF-16
    DWORD flags = strict ? WC_ERR_INVALID_CHARS : 0;
    int len = WideCharToMultiByte(CP_UTF8, flags, w, -1, NULL, 0, NULL, NULL);
    if (len <= 0) return false;
    s.assign((size_t)len, '\0'); WideCharToMultiByte(CP_UTF8, flags, w, -1, &s[0], len, NULL, NULL);
    s.resize(strlen(s.c_str())); return true;
}
static bool device_path(const std::wstring& w) {               // \\.\NAME, //./NAME: devices and pipes, but not
    auto sep = [](wchar_t ch) { return ch == L'\\' || ch == L'/'; };   // file paths like \\.\C:\..., \\.\UNC\...
    if (!(w.size() >= 4 && sep(w[0]) && sep(w[1]) && w[2] == L'.' && sep(w[3]))) return false;
    size_t end = w.find_first_of(L"\\/", 4);
    if (end == std::wstring::npos) return true;                                   // \\.\NUL, \\.\CON, \\.\C:
    std::wstring root = w.substr(4, end - 4);
    bool drive = root.size() == 2 && root[1] == L':';
    return !(drive || _wcsicmp(root.c_str(), L"UNC") == 0 || _wcsnicmp(root.c_str(), L"Volume{", 7) == 0);
}
static std::wstring wpath(const char* name) {                  // paths whose full form is long get the \\?\ prefix
    std::wstring w = wide(name);
    if (device_path(w) || w.rfind(L"\\\\?\\", 0) == 0 || w.rfind(L"//?/", 0) == 0) return w;
    DWORD len = GetFullPathNameW(w.c_str(), 0, NULL, NULL); if (len == 0) return w;
    std::wstring full(len, L'\0'); len = GetFullPathNameW(w.c_str(), len, &full[0], NULL); full.resize(len);
    if (full.size() < MAX_PATH - 12 || device_path(full) || full.rfind(L"\\\\?\\", 0) == 0) return w;
    if (full.rfind(L"\\\\.\\", 0) == 0) return L"\\\\?\\" + full.substr(4);         // \\.\C:\... -> \\?\C:\...
    return full.rfind(L"\\\\", 0) == 0 ? L"\\\\?\\UNC\\" + full.substr(2) : L"\\\\?\\" + full;
}
static void write_err(const char* s) {                         // console: as UTF-16 text, otherwise the UTF-8 bytes
    HANDLE h = GetStdHandle(STD_ERROR_HANDLE); DWORD mode, done;
    if (h != INVALID_HANDLE_VALUE && GetConsoleMode(h, &mode)) { std::wstring w = wide(s); WriteConsoleW(h, w.c_str(), (DWORD)w.size(), &done, NULL); }
    else fputs(s, stderr);
}
static FILE* open_utf8(const char* name, const char* mode) { return _wfopen(wpath(name).c_str(), wide(mode).c_str()); }
static bool exists_utf8(const char* name) { return _waccess(wpath(name).c_str(), 0) == 0; }
static bool is_dir_utf8(const char* name) { DWORD at = GetFileAttributesW(wpath(name).c_str()); return at != INVALID_FILE_ATTRIBUTES && (at & FILE_ATTRIBUTE_DIRECTORY); }
static bool special_file(const char* name) {                   // devices and pipes (\\.\..., CON, NUL, ...)
    std::wstring w = wide(name);
    if (device_path(w)) return true;
    if ((w.rfind(L"\\\\?\\", 0) == 0 || w.rfind(L"//?/", 0) == 0) &&
        (w.find_first_of(L"\\/:", 4) == std::wstring::npos || _wcsnicmp(w.c_str() + 4, L"GLOBALROOT", 10) == 0))
        return true;                                                                  // \\?\NUL, \\?\GLOBALROOT\Device\Null
    DWORD len = GetFullPathNameW(w.c_str(), 0, NULL, NULL); if (len == 0) return false;
    std::wstring full(len, L'\0'); len = GetFullPathNameW(w.c_str(), len, &full[0], NULL); full.resize(len);
    return device_path(full);
}
static int remove_utf8(const char* name) { return _wremove(wpath(name).c_str()); }
static bool regular_file(FILE* f) { return GetFileType((HANDLE)_get_osfhandle(_fileno(f))) == FILE_TYPE_DISK; }
static bool lock_file(FILE* f) {                               // false while another process locks part of the file
    OVERLAPPED ov = {};                                        // (file systems without byte-range locks: true)
    if (LockFileEx((HANDLE)_get_osfhandle(_fileno(f)), LOCKFILE_EXCLUSIVE_LOCK | LOCKFILE_FAIL_IMMEDIATELY, 0, MAXDWORD, MAXDWORD, &ov)) return true;
    DWORD e = GetLastError();
    return e != ERROR_LOCK_VIOLATION && e != ERROR_SHARING_VIOLATION;
}
static int truncate_file(FILE* f) { return _chsize(_fileno(f), 0); }
static void text_mode(FILE* f) { _setmode(_fileno(f), _O_TEXT); }
static void clear_io_error() { errno = 0; _doserrno = 0; }
static const char* io_error() {
    unsigned long e = _doserrno;
    if (e == ERROR_SHARING_VIOLATION || e == ERROR_LOCK_VIOLATION || e == ERROR_USER_MAPPED_FILE) return "in use by another process";
    if (e == ERROR_PIPE_BUSY) return "the pipe is busy";
    if (e == ERROR_NO_DATA || e == ERROR_BROKEN_PIPE) return "the reader closed the pipe";
    return errno ? strerror(errno) : "input/output error";
}
#else
static void write_err(const char* s) { fputs(s, stderr); }
static FILE* open_utf8(const char* name, const char* mode) { return fopen(name, mode); }
static bool exists_utf8(const char* name) { struct stat st; return stat(name, &st) == 0; }
static bool is_dir_utf8(const char* name) { struct stat st; return stat(name, &st) == 0 && S_ISDIR(st.st_mode); }
static bool special_file(const char* name) {                   // FIFOs, devices: not probed at the start
    struct stat st; return stat(name, &st) == 0 && !S_ISREG(st.st_mode) && !S_ISDIR(st.st_mode);
}
static int remove_utf8(const char* name) { return remove(name); }
static bool regular_file(FILE* f) { struct stat st; return fstat(fileno(f), &st) == 0 && S_ISREG(st.st_mode); }
static bool lock_file(FILE*) { return true; }
static int truncate_file(FILE* f) { return ftruncate(fileno(f), 0); }
static void text_mode(FILE*) {}
static void clear_io_error() { errno = 0; }
static const char* io_error() { return errno ? strerror(errno) : "input/output error"; }
#endif

// message on stderr (printf conversions plus MPFR's %R...)
static void errorf(const char* fmt, ...) {
    va_list ap; va_start(ap, fmt); char* s = NULL;
    if (mpfr_vasprintf(&s, fmt, ap) >= 0) { write_err(s); mpfr_free_str(s); }
    va_end(ap);
}

// directory that a new file of this name would be created in, and whether the name itself can be a file name
static size_t name_start(const std::string& s) {
#ifdef _WIN32
    size_t k = s.find_last_of("/\\");
    if (k == std::string::npos) return s.size() >= 2 && s[1] == ':' ? 2 : 0;       // C:name
#else
    size_t k = s.find_last_of('/');
#endif
    return k == std::string::npos ? 0 : k + 1;
}
static std::string parent_dir(const char* name) {
    std::string s(name); size_t k = name_start(s);
    return k == 0 ? std::string(".") : (s[k - 1] == ':' ? s.substr(0, k) + "." : s.substr(0, k));
}
static bool valid_file_name(const char* name) {
    std::string base = std::string(name).substr(name_start(name));
    if (base.find_first_not_of(". ") == std::string::npos) return false;           // empty, ".", "..", blanks
#ifdef _WIN32
    for (unsigned char ch : base) if (ch < 32 || strchr("<>:\"|?*", ch)) return false;
    return wide(base.c_str()).size() <= 255;                                       // component length limit
#else
    return base.size() <= 255;
#endif
}

// -o: an existing file is opened for appending (binary: nothing in it changes before the result is known; write-only
// files work).  When the result is written, a regular file is locked (another process's lock is detected before
// anything is lost) and emptied; a new file, a device or a pipe is opened only then, as "w".  Sets *why on failure.
static FILE* open_output(const char* name, bool existed, bool truncate, const char** why) {
    clear_io_error();
    FILE* f = open_utf8(name, existed ? "ab" : "w");
    if (!f) { *why = io_error(); return NULL; }
    if (existed && regular_file(f)) {
        if (!lock_file(f)) { *why = "in use by another process"; fclose(f); return NULL; }
        if (truncate && truncate_file(f) != 0) { *why = io_error(); fclose(f); return NULL; }
    }
    if (existed) text_mode(f);
    return f;
}

static thread_local bool on_worker_thread = false;             // a worker thread cannot unwind: it ends the process at once
[[noreturn]] static void out_of_memory() { fputs("out of memory\n", stderr); if (on_worker_thread) _Exit(2); exit(2); }
static void* xmalloc(size_t size) { void* ptr = malloc(size); if (!ptr) out_of_memory(); return ptr; }
static void* xrealloc(void* ptr, size_t, size_t size) { ptr = realloc(ptr, size); if (!ptr) out_of_memory(); return ptr; }
static void xfree(void* ptr, size_t) { free(ptr); }

static bool parse_long(const char* s, long lo, long hi, long* out) {   // a decimal integer in [lo, hi], no leading blanks
    errno = 0; char* end; long v = strtol(s, &end, 10);
    bool start_ok = (s[0] >= '0' && s[0] <= '9') || s[0] == '-' || s[0] == '+';
    if (start_ok && end != s && *end == 0 && errno == 0 && v >= lo && v <= hi) { *out = v; return true; }
    return false;
}
static bool get_long(const char* opt, const char* s, long lo, long hi, long* out) {
    if (parse_long(s, lo, hi, out)) return true;
    errorf("%s expects an integer in [%ld, %ld], got '%s'\n", opt, lo, hi, s);
    return false;
}

// a as an exact rational: integer, fraction P/Q or decimal (3, -1/2, 1.5, -.75, 2.); false if malformed or Q = 0
static bool parse_rational(const char* str, mpq_t a) {
    auto integer = [](std::string t, mpz_ptr z) {        // one optional sign, then digits only
        size_t i = (!t.empty() && (t[0] == '+' || t[0] == '-')) ? 1 : 0;
        if (i >= t.size() || t.find_first_not_of("0123456789", i) != std::string::npos) return false;
        if (t[0] == '+') t.erase(0, 1);
        return mpz_set_str(z, t.c_str(), 10) == 0;
    };
    std::string s(str);
    size_t slash = s.find('/'), dot = s.find('.');
    if (slash != std::string::npos) {
        if (!integer(s.substr(0, slash), mpq_numref(a)) || !integer(s.substr(slash + 1), mpq_denref(a))) return false;
        if (mpz_sgn(mpq_denref(a)) == 0) return false;
    } else if (dot != std::string::npos) {
        std::string ip = s.substr(0, dot), fp = s.substr(dot + 1);
        bool no_int = ip.empty() || ip == "-" || ip == "+";
        if ((no_int && fp.empty()) || fp.find_first_not_of("0123456789") != std::string::npos) return false;
        if (no_int) ip += "0";
        if (!integer(ip + fp, mpq_numref(a))) return false;
        mpz_ui_pow_ui(mpq_denref(a), 10, (unsigned long)fp.size());
    } else {
        if (!integer(s, mpq_numref(a))) return false;
        mpz_set_ui(mpq_denref(a), 1);
    }
    mpq_canonicalize(a);
    return true;
}

// ---------------------------------------------------------------- parallel all-roots computation (-j)
// In all-roots mode the work per zero is independent.  A root task is the candidate at precision P, or the refinement
// of an exact x at P (P > 0), then the certificate with B bits (B > 0); a weight task is weight_product at one position
// over the exact centers and radii of all zeros.  Both are pure functions of exact inputs, so every backend gives the
// same bits: serial runs them in index order (the loops of the 2009 program), threads in K std::threads (MPFR built
// thread-safe), processes in K copies of this executable started with --worker (a line protocol over pipes, exact
// values only).  Workers compute; the main thread merges by index and makes every decision.  Selection per run:
// serial for -k, -j 1, one task, or cnt n T below PAR_MIN_WORK_* (threads, processes); the test-only environment
// variable JACOBI_PARALLEL=serial|thread|process forces a backend and ignores the thresholds.
enum ParMode { PAR_SERIAL, PAR_THREADS, PAR_PROCESSES };
// cnt * n * T below which a run stays serial; -j 16 suggestions double the measured crossovers, rounded up.
// (tests/benchmark_parallel.py --calibrate --runs 5, 2026-10-08, Ryzen 9 7950X, creation-time job assignment:
// processes 160 ms -> 6e7, threads 15 ms -> 7e5 suggested; retained 3e7/5e5 are within 2x, not exact doubled crossovers.)
static const double PAR_MIN_WORK_THREADS = 5e5, PAR_MIN_WORK_PROCESSES = 3e7;
static const char* const PROTOCOL = "JACOBI 1";                                // the worker protocol's version
static const char* g_argv0 = NULL;                                             // POSIX: the executable, if /proc fails

struct Problem {                        // the exact setup of every root task, built the same way in run() and in a worker
    Coeffs co; mpq_t a, b; double alpha, beta; int cheb;      // cheb: exact Chebyshev starts (alpha = beta = -1/2: -1, 1/2: +1)
    std::unique_ptr<StartValues> sv;                           // start_values(): where run() times it (newton=)
    Problem(long n, const mpq_t aq, const mpq_t bq) : co(n, aq, bq), alpha(mpq_get_d(aq)), beta(mpq_get_d(bq)), cheb(0) {
        mpq_inits(a, b, NULL); mpq_set(a, aq); mpq_set(b, bq);
        if (co.symmetric && mpz_cmp_ui(mpq_denref(aq), 2) == 0 && mpz_cmp_si(mpq_numref(aq), -1) == 0) cheb = -1;
        if (co.symmetric && mpz_cmp_ui(mpq_denref(aq), 2) == 0 && mpz_cmp_si(mpq_numref(aq), 1) == 0) cheb = +1;
    }
    ~Problem() { mpq_clears(a, b, NULL); }
    Problem(const Problem&) = delete; Problem& operator=(const Problem&) = delete;
    void start_values() { if (cheb == 0 && !sv) sv.reset(new StartValues(co)); }
};
static void wide_exponent_range() { mpfr_set_emax(mpfr_get_emax_max()); mpfr_set_emin(mpfr_get_emin_min()); }   // -w

// one root task on r = root l: steps is set by the candidate and added to by a refinement
static void root_task(const Problem& pr, Newton* N, long l, bool from_candidate, mpfr_prec_t P, unsigned long B, Root& r, int& steps) {
    if (from_candidate) { mpfr_set_prec(r.x, P); steps = N->candidate(l, pr.alpha, pr.beta, pr.cheb, pr.sv.get(), r.x); }
    else if (P > 0) { mpfr_prec_round(r.x, P, MPFR_RNDN); steps += N->refine(r.x); }
    if (B > 0) certify_root(pr.co, r, B);
}

struct WeightCtx {                      // one weight pass: the exact centers (pd bits) and radii (64) of the n zeros, K', L+-
    long n; mpfr_t* zc; mpfr_t* zr; mpfr_ptr Kl, Kh; mpq_srcptr Lp, Lm; mpfr_prec_t pd, pw;
};
// one weight task: position p into w.why, w.lo, w.hi (exact), S (64 bits) and edge
static void weight_task(const WeightCtx& c, long p, Weight& w, mpfr_t S, char& edge) {
    mpfr_t wl, wh; mpfr_inits2(c.pw, wl, wh, (mpfr_ptr)0); bool e;
    w.why = weight_product(p, c.n, c.zc, c.zr, c.Kl, c.Kh, c.Lp, c.Lm, c.pd, c.pw, wl, wh, S, &e);
    edge = (char)e;
    if (w.why == WT_OK) { mpfr_get_q(w.lo, wl); mpfr_get_q(w.hi, wh); }
    mpfr_clears(wl, wh, (mpfr_ptr)0);
}

// K threads take the next task from a counter (the costly zeros near +-1 do not stall the region); with -w each sets
// the exponent range; an exception is kept and rethrown on the main thread after the join (out of memory, exit 2);
// MPFR's per-thread caches are freed before a thread ends.  A thread that cannot be started (std::system_error) stops
// the ones already running, "cannot start a worker thread", exit 2.
template <class F> static void run_threads(size_t tasks, size_t K, bool wide, F task) {
    std::atomic<size_t> next(0); std::atomic<bool> stop(false); std::exception_ptr err; std::mutex guard;
    std::vector<std::thread> th; th.reserve(K);
    try {
        for (size_t w = 0; w < K; w++) th.emplace_back([&]() {
            on_worker_thread = true;
            if (wide) wide_exponent_range();
            try { for (size_t t; !stop && (t = next.fetch_add(1)) < tasks; ) task(t); }
            catch (...) { std::lock_guard<std::mutex> lock(guard); if (!err) err = std::current_exception(); stop = true; }
            mpfr_free_cache2(MPFR_FREE_LOCAL_CACHE);
        });
    } catch (const std::system_error&) {
        stop = true; for (std::thread& t : th) t.join();
        errorf("cannot start a worker thread\n"); exit(2);
    } catch (...) {                      // e.g. bad_alloc in a thread constructor: never destroy joinable threads
        stop = true; for (std::thread& t : th) t.join();
        throw;
    }
    for (std::thread& t : th) t.join();
    if (err) std::rethrow_exception(err);
}

// ---- the worker protocol (docs/superpowers/plans/2026-10-07-parallel-roots.md fixes it): one request or result per
// line, fields separated by one space.  Exact values: integers in hex, fractions num/den in hex (canonical), MPFR numbers
// <prec>:<mantissa hex>:<exponent> from mpfr_get_z_2exp (zero <prec>:0:0; <prec>:inf, <prec>:-inf, <prec>:nan); "-" is absent.
//   main -> worker   JACOBI 1 <n> <alpha> <beta> <cheb> <wide>                    once; wide 1: the -w exponent range
//                    R <from_candidate> <P> <B>  then  <id> <l> <x|->  ...  then  .     a root batch
//                    W <n> <pd> <pw> <Kl> <Kh> <Lp> <Lm>  then n lines  <zc> <zr>  then  <id> <p>  ...  then  .
//   worker -> main   <id> <steps> <x> <c|-> <rho|->  ...  then  .                  root results, in the batch's order
//                    <id> <why> <edge> <S> <wl|-> <wh|->  ...  then  .              weight results
// Task ids count every task sent to workers, consecutively from 0 (a region of one task stays serial and takes no id);
// worker w of K gets tasks w, w + K, ... of a region (JACOBI_WORKER_FAIL_AT).
static std::string hex_z(mpz_srcptr z) { std::string s(mpz_sizeinbase(z, 16) + 2, '\0'); mpz_get_str(&s[0], 16, z); s.resize(strlen(s.c_str())); return s; }
static std::string hex_q(mpq_srcptr q) { return hex_z(mpq_numref(q)) + "/" + hex_z(mpq_denref(q)); }
static std::string enc_f(mpfr_srcptr x) {
    std::string s = std::to_string((long)mpfr_get_prec(x)) + ":";
    if (mpfr_nan_p(x)) return s + "nan";
    if (mpfr_inf_p(x)) return s + (mpfr_sgn(x) > 0 ? "inf" : "-inf");
    if (mpfr_zero_p(x)) return s + "0:0";
    mpz_t m; mpz_init(m); mpfr_exp_t e = mpfr_get_z_2exp(m, x);
    s += hex_z(m) + ":" + std::to_string((long)e); mpz_clear(m);
    return s;
}
static bool read_line(FILE* f, std::string& line) {           // without its '\n'; false at EOF or an unterminated end
    line.clear(); char buf[1 << 16];
    while (fgets(buf, sizeof buf, f)) {
        line += buf;
        if (line.back() == '\n') { line.pop_back(); return true; }
    }
    return false;
}
struct Fields {                         // the fields of one line, consumed left to right; ok stays false after a bad one
    std::string line; size_t pos = 0; bool ok = true;
    explicit Fields(const std::string& l) : line(l) {}
    std::string next() {                                       // "" after the end (every field is non-empty)
        if (pos > line.size()) { ok = false; return ""; }
        size_t e = line.find(' ', pos); if (e == std::string::npos) e = line.size();
        std::string f = line.substr(pos, e - pos); pos = e + 1;
        if (f.empty()) ok = false;
        return f;
    }
    bool done() { if (pos <= line.size()) ok = false; return ok; }   // nothing may follow the last field
    long num(long lo, long hi) { std::string f = next(); long v = 0; if (!f.empty() && !parse_long(f.c_str(), lo, hi, &v)) ok = false; return v; }
    void z(mpz_t out) { std::string f = next(); if (!f.empty() && mpz_set_str(out, f.c_str(), 16) != 0) ok = false; }
    void q(mpq_t out) {
        std::string f = next(); size_t s = f.find('/');
        if (f.empty()) return;
        if (s == std::string::npos || s == 0 || s + 1 >= f.size() || mpz_set_str(mpq_numref(out), f.substr(0, s).c_str(), 16) != 0
            || mpz_set_str(mpq_denref(out), f.substr(s + 1).c_str(), 16) != 0 || mpz_sgn(mpq_denref(out)) <= 0) { ok = false; return; }
        mpq_canonicalize(out);
    }
    void f(mpfr_t out) {                                       // sets out's precision; the value is exact
        std::string s = next(); if (s.empty()) return;
        size_t c1 = s.find(':'); long prec;
        if (c1 == std::string::npos || !parse_long(s.substr(0, c1).c_str(), MPFR_PREC_MIN, MPFR_PREC_MAX, &prec)) { ok = false; return; }
        mpfr_set_prec(out, (mpfr_prec_t)prec);
        std::string rest = s.substr(c1 + 1);
        if (rest == "nan") { mpfr_set_nan(out); return; }
        if (rest == "inf") { mpfr_set_inf(out, 1); return; }
        if (rest == "-inf") { mpfr_set_inf(out, -1); return; }
        size_t c2 = rest.find(':'); long e;
        if (c2 == std::string::npos || !parse_long(rest.substr(c2 + 1).c_str(), LONG_MIN, LONG_MAX, &e)) { ok = false; return; }
        mpz_t m; mpz_init(m);
        if (mpz_set_str(m, rest.substr(0, c2).c_str(), 16) != 0 || mpz_sizeinbase(m, 2) > (size_t)prec) ok = false;
        else if (mpz_sgn(m) == 0) mpfr_set_ui(out, 0, MPFR_RNDN);
        else if (mpfr_set_z_2exp(out, m, (mpfr_exp_t)e, MPFR_RNDN) != 0) ok = false;
        mpz_clear(m);
    }
};

struct ProcPool;                        // the worker processes (below)

// --worker: serves root and weight batches on stdin/stdout until EOF, writing only protocol data to stdout.  Exit 2
// after its own message (a protocol error; out of memory through out_of_memory), 3 at JACOBI_WORKER_FAIL_AT (test-only,
// no message), 0 at EOF.  The Newton table of the most recent precision is kept, no other.  A worker dies with the main
// process: Windows through the job object it was assigned to; Linux by PR_SET_PDEATHSIG; other POSIX systems when it
// sees a new parent between two tasks (and, idle, at the EOF on stdin); under JACOBI_PARALLEL_NO_JOB none of this: it
// ends its batch and finds the pipe gone.
// JACOBI_PARALLEL_NO_JOB (test-only): the workers are not tied to the main process's lifetime (Windows: no job object;
// Linux: no PR_SET_PDEATHSIG; other POSIX: no parent check), so that a test which kills the main process can see what
// the workers hold of its handles (stderr, nothing else); with the tie they die with it, whatever they hold.
static bool workers_untied() { const char* s = getenv("JACOBI_PARALLEL_NO_JOB"); return s && *s; }
[[noreturn]] static void worker_error(const char* what) { errorf("worker: %s\n", what); exit(2); }
static void read_batch(std::vector<std::string>& items) {    // the lines up to the end marker
    items.clear(); std::string line;
    while (read_line(stdin, line) && line != ".") items.push_back(line);
    if (line != ".") worker_error("truncated batch");
}
static int worker_main(int argc, char** argv) {
#ifdef _WIN32
    (void)argc; (void)argv;
    _setmode(_fileno(stdin), _O_BINARY); _setmode(_fileno(stdout), _O_BINARY);
    auto orphaned = []() { return false; };
#else
    signal(SIGPIPE, SIG_IGN);                                  // the main process gone: a failed write, not a signal
    bool tied = !workers_untied();
    pid_t parent = getppid();                 // bare --worker remains usable for manual protocol probes
    if (argc >= 3) {
        long expected;
        if (argc != 3 || !parse_long(argv[2], 1, LONG_MAX, &expected) || (long)(pid_t)expected != expected)
            worker_error("bad parent pid");
        parent = (pid_t)expected;
    }
    if (tied && getppid() != parent) return 2;   // the spawning parent may have died before we started
#ifdef __linux__
    if (tied && prctl(PR_SET_PDEATHSIG, SIGKILL) != 0) worker_error("cannot tie worker to parent");
#endif
    if (tied && getppid() != parent) return 2;   // close the registration race with PR_SET_PDEATHSIG
    auto orphaned = [parent, tied]() { return tied && getppid() != parent; };
#endif
    long fail_at = -1; if (const char* s = getenv("JACOBI_WORKER_FAIL_AT")) if (!parse_long(s, 0, LONG_MAX, &fail_at)) fail_at = -1;
    std::string line;
    if (!read_line(stdin, line)) return 0;
    Fields h(line);
    if (h.next() != "JACOBI" || h.next() != "1") worker_error("protocol version mismatch");
    long n = h.num(2, LONG_MAX / 4); mpq_t aq, bq; mpq_inits(aq, bq, NULL); h.q(aq); h.q(bq);
    long cheb = h.num(-1, 1), wide = h.num(0, 1);
    if (!h.done() || mpq_cmp_si(aq, -1, 1) <= 0 || mpq_cmp_si(bq, -1, 1) <= 0) worker_error("bad header");
    if (wide) wide_exponent_range();
    Problem pr(n, aq, bq); mpq_clears(aq, bq, NULL);
    if (pr.cheb != cheb) worker_error("bad header");
    std::unique_ptr<Newton> N; mpfr_prec_t NP = 0;
    std::vector<std::string> items; std::string out; Root r;
    while (read_line(stdin, line)) {
        Fields b(line); std::string kind = b.next(); out.clear();
        if (kind == "R") {
            long from_candidate = b.num(0, 1), P = b.num(0, MPFR_PREC_MAX), B = b.num(0, LONG_MAX);
            if (!b.done() || (from_candidate && P == 0)) worker_error("bad root batch");
            read_batch(items);
            if (from_candidate) pr.start_values();
            if (P > 0 && NP != (mpfr_prec_t)P) { N.reset(new Newton(pr.co, (mpfr_prec_t)P)); NP = (mpfr_prec_t)P; }
            for (const std::string& it : items) {
                Fields f(it); long id = f.num(0, LONG_MAX), l = f.num(0, n - 1); int steps = 0;
                if (from_candidate) { if (f.next() != "-") f.ok = false; } else f.f(r.x);
                if (!f.done()) worker_error("bad root task");
                if (id == fail_at) exit(3);
                if (orphaned()) _Exit(2);
                root_task(pr, N.get(), l, from_candidate != 0, (mpfr_prec_t)P, (unsigned long)B, r, steps);
                out += std::to_string(id) + " " + std::to_string(steps) + " " + enc_f(r.x) + " "
                     + (B > 0 ? hex_q(r.c) + " " + hex_q(r.rho) : std::string("- -")) + "\n";
            }
        } else if (kind == "W") {
            long wn = b.num(1, LONG_MAX / 4), pd = b.num(MPFR_PREC_MIN, MPFR_PREC_MAX), pw = b.num(MPFR_PREC_MIN, MPFR_PREC_MAX);
            mpfr_t Kl, Kh, wl, wh, S; mpfr_inits2(MPFR_PREC_MIN, Kl, Kh, (mpfr_ptr)0); b.f(Kl); b.f(Kh);
            mpq_t Lp, Lm; mpq_inits(Lp, Lm, NULL); b.q(Lp); b.q(Lm);
            if (!b.done() || wn != n) worker_error("bad weight pass");
            MpfrVec zc, zr; zc.init((size_t)n, (mpfr_prec_t)pd); zr.init((size_t)n, 64);
            for (long q = 0; q < n; q++) {
                if (!read_line(stdin, line)) worker_error("truncated weight pass");
                Fields f(line); f.f(zc[q]); f.f(zr[q]);
                if (!f.done() || mpfr_get_prec(zc[q]) != (mpfr_prec_t)pd || mpfr_get_prec(zr[q]) != 64) worker_error("bad center");
            }
            read_batch(items);
            mpfr_inits2((mpfr_prec_t)pw, wl, wh, (mpfr_ptr)0); mpfr_init2(S, 64);
            for (const std::string& it : items) {
                Fields f(it); long id = f.num(0, LONG_MAX), p = f.num(0, n - 1);
                if (!f.done()) worker_error("bad weight task");
                if (id == fail_at) exit(3);
                if (orphaned()) _Exit(2);
                bool edge;
                int why = weight_product(p, n, zc.v.get(), zr.v.get(), Kl, Kh, Lp, Lm, (mpfr_prec_t)pd, (mpfr_prec_t)pw, wl, wh, S, &edge);
                out += std::to_string(id) + " " + std::to_string(why) + " " + (edge ? "1 " : "0 ") + enc_f(S) + " "
                     + (why == WT_OK ? enc_f(wl) + " " + enc_f(wh) : std::string("- -")) + "\n";
            }
            mpfr_clears(Kl, Kh, wl, wh, S, (mpfr_ptr)0); mpq_clears(Lp, Lm, NULL);
        } else worker_error("unknown command");
        out += ".\n";
        if (fwrite(out.data(), 1, out.size(), stdout) != out.size() || fflush(stdout) != 0) return 2;   // the main process is gone
    }
    return 0;
}

struct Parallel {                       // the backend of the all-roots regions
    ParMode mode; size_t K; bool wide; const Problem& pr; const std::vector<long>& idx; Root* roots; int* steps;
    std::unique_ptr<ProcPool> pool;     // PAR_PROCESSES: started at the first region, ended by finish() or the destructor
    Parallel(ParMode m, size_t K_, bool wide_, const Problem& p, const std::vector<long>& i, Root* r, int* s)
        : mode(m), K(K_), wide(wide_), pr(p), idx(i), roots(r), steps(s) {}
    ~Parallel();
    void finish();                      // ends the workers; called before the output stage (the pool changes no output)
    ProcPool& workers();
    // the root tasks js: candidates at P (from_candidate), or refinements at P (P > 0), then certificates with B bits
    void roots_region(const std::vector<size_t>& js, bool from_candidate, mpfr_prec_t P, unsigned long B);
    // the weight tasks 0..nw-1: wts[i].why/lo/hi, S[i], edge[i]
    void weights_region(const WeightCtx& c, size_t nw, Weight* wts, mpfr_t* S, char* edge);
    void roots_by_processes(const std::vector<size_t>& js, bool from_candidate, mpfr_prec_t P, unsigned long B);
    void weights_by_processes(const WeightCtx& c, size_t nw, Weight* wts, mpfr_t* S, char* edge);
};
void Parallel::roots_region(const std::vector<size_t>& js, bool from_candidate, mpfr_prec_t P, unsigned long B) {
    size_t tasks = js.size();
    if (mode == PAR_PROCESSES && tasks >= 2) { roots_by_processes(js, from_candidate, P, B); return; }
    std::unique_ptr<Newton> N; if (from_candidate || P > 0) N.reset(new Newton(pr.co, P));
    auto task = [&](size_t t) { size_t j = js[t]; root_task(pr, N.get(), idx[j], from_candidate, P, B, roots[j], steps[j]); };
    if (mode == PAR_THREADS && tasks >= 2) run_threads(tasks, std::min(K, tasks), wide, task);
    else for (size_t t = 0; t < tasks; t++) task(t);
}
void Parallel::weights_region(const WeightCtx& c, size_t nw, Weight* wts, mpfr_t* S, char* edge) {
    if (mode == PAR_PROCESSES && nw >= 2) { weights_by_processes(c, nw, wts, S, edge); return; }
    auto task = [&](size_t t) { weight_task(c, (long)t, wts[t], S[t], edge[t]); };
    if (mode == PAR_THREADS && nw >= 2) run_threads(nw, std::min(K, nw), wide, task);
    else for (size_t t = 0; t < nw; t++) task(t);
}

// K worker processes: this executable with --worker, a pipe to its stdin and one from its stdout, stderr inherited.
// Started one after the other (about 10 ms each); Windows restricts inheritance to the three standard handles with
// PROC_THREAD_ATTRIBUTE_HANDLE_LIST. POSIX marks the pool's parent pipe ends FD_CLOEXEC; other inherited descriptors
// without FD_CLOEXEC may pass to workers. A worker dies with the main process
// (Windows 10+/Server 2016+: creation-time job assignment with KILL_ON_JOB_CLOSE; POSIX: see worker_main; neither under the test-only
// JACOBI_PARALLEL_NO_JOB, workers_untied).  The pipes are raw OS handles, not FILE*
// streams, so no CRT stream limit caps -j.  The main process writes every worker's batch, then reads every worker's
// results, in the order the tasks were dealt out; a worker reads its whole batch before it computes, and writes all
// results after it, so neither side ever blocks the other.  A worker that ends early stops the run: the others are
// terminated, "parallel worker failed" is printed unless the worker ended with code 2 after its own message (it gets
// 5 s to end), exit 2; a malformed answer is the same, the worker killed at once.  The pool ends before the output
// stage (Parallel::finish: every stdin closed, exit 0 at the EOF, waited for; POSIX: SIGPIPE restored) or, unwinding
// an out-of-memory exception in the middle of a region, by the destructor, which terminates the workers.
struct ProcPool {
    struct Pipe {                       // one end of a worker's pipe in the main process, raw OS I/O with read-ahead
#ifdef _WIN32
        HANDLE h = INVALID_HANDLE_VALUE;
        bool valid() const { return h != NULL && h != INVALID_HANDLE_VALUE; }
        size_t read(char* p, size_t n) { DWORD k = 0; return ReadFile(h, p, (DWORD)n, &k, NULL) ? k : 0; }   // 0: EOF (or an error)
        bool write(const char* p, size_t n) {
            while (n) { DWORD k = 0; if (!WriteFile(h, p, (DWORD)std::min<size_t>(n, 1u << 20), &k, NULL) || k == 0) return false; p += k; n -= k; }
            return true;
        }
        void close() { if (valid()) CloseHandle(h); h = INVALID_HANDLE_VALUE; }
#else
        int h = -1;
        bool valid() const { return h >= 0; }
        size_t read(char* p, size_t n) { for (;;) { ssize_t k = ::read(h, p, n); if (k >= 0) return (size_t)k; if (errno != EINTR) return 0; } }
        bool write(const char* p, size_t n) {
            while (n) { ssize_t k = ::write(h, p, n); if (k < 0) { if (errno == EINTR) continue; return false; } if (k == 0) return false; p += k; n -= (size_t)k; }
            return true;
        }
        void close() { if (valid()) ::close(h); h = -1; }
#endif
        std::string buf; size_t pos = 0;                       // read ahead, consumed up to pos
        bool line(std::string& out) {                          // the next line without its '\n'; false at EOF (an unterminated tail is dropped)
            size_t from = pos;
            for (;;) {
                size_t nl = buf.find('\n', from);
                if (nl != std::string::npos) { out.assign(buf, pos, nl - pos); pos = nl + 1; return true; }
                buf.erase(0, pos); pos = 0; from = buf.size();
                char chunk[1 << 16]; size_t got = read(chunk, sizeof chunk);
                if (got == 0) return false;
                buf.append(chunk, got);
            }
        }
    };
    struct W { Pipe to, from;
#ifdef _WIN32
        HANDLE proc = NULL;
#else
        pid_t pid = -1;
#endif
    };
    std::vector<W> w; long next_id = 0; bool busy = false;     // busy: a region is in flight
#ifdef _WIN32
    HANDLE job = NULL;
#else
    void (*old_sigpipe)(int) = SIG_DFL;
    bool sigpipe_saved = false;
    bool filled_standard[3] = {};           // only /dev/null descriptors created by this pool
#endif
    ProcPool(size_t K, const std::string& header) {
        w.resize(K);                         // no allocation after spawn to transfer ownership into the pool
        const std::string greeting = header + "\n";
        try {
#ifdef _WIN32
        if (!workers_untied()) {                               // the job object is closed with our last handle, i.e. when we end: kills the workers
            job = CreateJobObjectW(NULL, NULL);
            JOBOBJECT_EXTENDED_LIMIT_INFORMATION li = {}; li.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
            if (!job || !SetInformationJobObject(job, JobObjectExtendedLimitInformation, &li, sizeof li)) startup_fail();
        }
#else
        for (int fd = 0; fd < 3; fd++) if (fcntl(fd, F_GETFD) < 0) {
            if (errno != EBADF) startup_fail();
            int filler = open("/dev/null", O_RDWR);
            if (filler != fd) { if (filler >= 0) ::close(filler); startup_fail(); }
            filled_standard[fd] = true;
        }                                    // temporarily fill closed standard descriptors: pipe ends stay above 2
        struct rlimit rl;                                      // two descriptors per worker: raise the soft limit if it allows
        if (getrlimit(RLIMIT_NOFILE, &rl) == 0 && rl.rlim_cur < 2 * K + 16) { rl.rlim_cur = std::min<rlim_t>(rl.rlim_max, 2 * K + 16); setrlimit(RLIMIT_NOFILE, &rl); }
        old_sigpipe = signal(SIGPIPE, SIG_IGN);                // a dead worker: EPIPE on the write, not a signal (restored at the end)
        if (old_sigpipe == SIG_ERR) startup_fail();
        sigpipe_saved = true;
#endif
        for (size_t i = 0; i < K; i++) {
            if (!spawn(w[i])) startup_fail();
        }
        for (size_t i = 0; i < K; i++) send(i, greeting);
        } catch (...) { cleanup(true); throw; }    // a constructor has no destructor on an exception
    }
    ~ProcPool() { cleanup(busy); }
    void cleanup(bool terminate) noexcept {
        for (size_t i = 0; i < w.size(); i++) { if (terminate) kill(i); w[i].to.close(); w[i].from.close(); }   // idle: EOF on stdin, exit 0
        for (W& wi : w) wait(wi);
#ifdef _WIN32
        if (job) CloseHandle(job);
        job = NULL;
#else
        if (sigpipe_saved) signal(SIGPIPE, old_sigpipe);
        sigpipe_saved = false;
        for (int fd = 0; fd < 3; fd++) if (filled_standard[fd]) { ::close(fd); filled_standard[fd] = false; }
                                             // restore missing stdio before output, or during constructor rollback
#endif
    }
    [[noreturn]] void startup_fail() { cleanup(true); errorf("cannot start a worker process\n"); exit(2); }
    ProcPool(const ProcPool&) = delete; ProcPool& operator=(const ProcPool&) = delete;
    void send(size_t i, const std::string& s) { if (!w[i].to.write(s.data(), s.size())) fail(i, true); }
    [[noreturn]] void fail(size_t i, bool ended) {           // ended (EOF, a refused write): its exit code decides the message; a bad answer: killed
        busy = false;
        for (size_t j = 0; j < w.size(); j++) if (j != i) kill(j);
        int code = -1;
        if (ended) { w[i].to.close(); code = finish(i, 5000); } else kill(i);
        if (code != 2) errorf("parallel worker failed\n");
        exit(2);
    }
#ifdef _WIN32
    static std::wstring self_path() {
        std::wstring p(MAX_PATH, L'\0');
        for (;;) {
            DWORD len = GetModuleFileNameW(NULL, &p[0], (DWORD)p.size());
            if (len == 0) return L"";
            if (len < p.size()) { p.resize(len); return p; }
            p.resize(p.size() * 2);
        }
    }
    bool spawn(W& wi) {
        std::wstring exe = self_path(), cmd = L"\"" + exe + L"\" --worker";
        DWORD attributes = job ? 2 : 1;
        SIZE_T size = 0; InitializeProcThreadAttributeList(NULL, attributes, 0, &size);
        if (exe.empty() || size == 0) return false;
        std::vector<char> mem(size);          // finish throwing allocations before taking raw handles
        LPPROC_THREAD_ATTRIBUTE_LIST al = (LPPROC_THREAD_ATTRIBUTE_LIST)mem.data();
        SECURITY_ATTRIBUTES sa = { sizeof sa, NULL, TRUE };
        HANDLE in_r, in_w, out_r, out_w, err = NULL;
        if (!CreatePipe(&in_r, &in_w, &sa, 0)) return false;
        if (!CreatePipe(&out_r, &out_w, &sa, 0)) { CloseHandle(in_r); CloseHandle(in_w); return false; }
        bool ok = SetHandleInformation(in_w, HANDLE_FLAG_INHERIT, 0) && SetHandleInformation(out_r, HANDLE_FLAG_INHERIT, 0);
        HANDLE e = GetStdHandle(STD_ERROR_HANDLE);           // the worker's stderr is ours (an inheritable duplicate)
        if (e != NULL && e != INVALID_HANDLE_VALUE)
            ok = ok && DuplicateHandle(GetCurrentProcess(), e, GetCurrentProcess(), &err, 0, TRUE, DUPLICATE_SAME_ACCESS);
        HANDLE inherit[3] = { in_r, out_w, err };            // the only handles the worker gets
        bool listed = InitializeProcThreadAttributeList(al, attributes, 0, &size);
        ok = ok && listed && UpdateProcThreadAttribute(al, 0, PROC_THREAD_ATTRIBUTE_HANDLE_LIST, inherit, (err ? 3 : 2) * sizeof(HANDLE), NULL, NULL);
        if (job) ok = ok && UpdateProcThreadAttribute(al, 0, PROC_THREAD_ATTRIBUTE_JOB_LIST, &job, sizeof job, NULL, NULL);
        STARTUPINFOEXW si = {}; si.StartupInfo.cb = sizeof si; si.StartupInfo.dwFlags = STARTF_USESTDHANDLES; si.lpAttributeList = al;
        si.StartupInfo.hStdInput = in_r; si.StartupInfo.hStdOutput = out_w; si.StartupInfo.hStdError = err;
        PROCESS_INFORMATION pi = {};
        ok = ok && !exe.empty() && CreateProcessW(exe.c_str(), &cmd[0], NULL, NULL, TRUE, CREATE_SUSPENDED | EXTENDED_STARTUPINFO_PRESENT,
                                                  NULL, NULL, &si.StartupInfo, &pi);
        if (listed) DeleteProcThreadAttributeList(al);
        CloseHandle(in_r); CloseHandle(out_w); if (err) CloseHandle(err);
        if (!ok) { CloseHandle(in_w); CloseHandle(out_r); return false; }
        // Creation already assigned the required job: parent death cannot strand a suspended child before assignment.
        if (ResumeThread(pi.hThread) == (DWORD)-1) {
            TerminateProcess(pi.hProcess, 1); WaitForSingleObject(pi.hProcess, INFINITE);
            CloseHandle(pi.hThread); CloseHandle(pi.hProcess); CloseHandle(in_w); CloseHandle(out_r);
            return false;
        }
        CloseHandle(pi.hThread); wi.proc = pi.hProcess;
        wi.to.h = in_w; wi.from.h = out_r;
        return true;
    }
    void kill(size_t i) { if (w[i].proc) { TerminateProcess(w[i].proc, 1); WaitForSingleObject(w[i].proc, INFINITE); } }
    int finish(size_t i, DWORD ms) {                           // its exit code once it ends (terminated after ms)
        if (!w[i].proc) return -1;
        if (WaitForSingleObject(w[i].proc, ms) != WAIT_OBJECT_0) kill(i);
        DWORD code = 1; return GetExitCodeProcess(w[i].proc, &code) ? (int)code : -1;
    }
    static void wait(W& wi) { if (wi.proc) { WaitForSingleObject(wi.proc, INFINITE); CloseHandle(wi.proc); wi.proc = NULL; } }
#else
    static std::string self_path() {
#ifdef __APPLE__
        uint32_t size = 0; _NSGetExecutablePath(NULL, &size); std::string p(size + 1, '\0');
        if (size > 0 && _NSGetExecutablePath(&p[0], &size) == 0) { p.resize(strlen(p.c_str())); return p; }
#else
        char buf[4096]; ssize_t len = readlink("/proc/self/exe", buf, sizeof buf);
        if (len > 0 && (size_t)len < sizeof buf) return std::string(buf, (size_t)len);   // a full buffer may be truncated
#endif
        return g_argv0 ? std::string(g_argv0) : std::string();   // no /proc: argv[0] (a bare name is searched on PATH)
    }
    bool spawn(W& wi) {
        std::string exe = self_path(), parent = std::to_string((long)getpid());
        if (exe.empty()) return false;        // allocations precede the raw descriptors
        char arg[] = "--worker"; char* argv[] = { &exe[0], arg, &parent[0], NULL };
        int in[2], out[2];
        if (pipe(in) != 0) return false;
        if (pipe(out) != 0) { ::close(in[0]); ::close(in[1]); return false; }
        if (fcntl(in[1], F_SETFD, FD_CLOEXEC) < 0 || fcntl(out[0], F_SETFD, FD_CLOEXEC) < 0) {
            ::close(in[0]); ::close(in[1]); ::close(out[0]); ::close(out[1]); return false;
        }                                    // our ends: for no child
        posix_spawn_file_actions_t fa; int rc = posix_spawn_file_actions_init(&fa);
        if (rc == 0) {
            if (rc == 0) rc = posix_spawn_file_actions_adddup2(&fa, in[0], 0);
            if (rc == 0) rc = posix_spawn_file_actions_adddup2(&fa, out[1], 1);
            if (rc == 0) rc = posix_spawn_file_actions_addclose(&fa, in[0]);    // above 2: see the constructor
            if (rc == 0) rc = posix_spawn_file_actions_addclose(&fa, out[1]);
            if (rc == 0) rc = exe.empty() ? -1 : exe.find('/') == std::string::npos
                           ? posix_spawnp(&wi.pid, exe.c_str(), &fa, NULL, argv, environ) : posix_spawn(&wi.pid, exe.c_str(), &fa, NULL, argv, environ);
            int destroyed = posix_spawn_file_actions_destroy(&fa);
            if (rc == 0 && destroyed != 0) {
                ::kill(wi.pid, SIGKILL); int st;
                while (waitpid(wi.pid, &st, 0) < 0 && errno == EINTR) {}
                rc = destroyed;
            }
        }
        ::close(in[0]); ::close(out[1]);                       // the child's ends
        if (rc != 0) { ::close(in[1]); ::close(out[0]); wi.pid = -1; return false; }
        wi.to.h = in[1]; wi.from.h = out[0];
        return true;
    }
    void kill(size_t i) { if (w[i].pid > 0) { ::kill(w[i].pid, SIGKILL); wait(w[i]); } }
    int finish(size_t i, int ms) {                             // its exit code once it ends (killed after ms)
        int st = 0; if (w[i].pid <= 0) return -1;
        for (int t = 0; t < ms; t += 10) {
            pid_t ended = waitpid(w[i].pid, &st, WNOHANG);
            if (ended == w[i].pid) { w[i].pid = -1; return WIFEXITED(st) ? WEXITSTATUS(st) : -1; }
            if (ended < 0 && errno != EINTR) { w[i].pid = -1; return -1; }
            usleep(10000);
        }
        kill(i); return -1;
    }
    static void wait(W& wi) { if (wi.pid > 0) { int st = 0; while (waitpid(wi.pid, &st, 0) < 0 && errno == EINTR) {} wi.pid = -1; } }
#endif
    // a root region: worker i gets the tasks i, i + K, ... and answers them in that order
    void roots(const std::vector<size_t>& js, bool from_candidate, mpfr_prec_t P, unsigned long B, const std::vector<long>& idx, Root* roots, int* steps) {
        size_t K = std::min(w.size(), js.size()); busy = true;
        for (size_t i = 0; i < K; i++) {
            std::string batch = "R " + std::string(from_candidate ? "1 " : "0 ") + std::to_string((long)P) + " " + std::to_string(B) + "\n";
            for (size_t t = i; t < js.size(); t += K) {
                size_t j = js[t];
                batch += std::to_string(next_id + (long)t) + " " + std::to_string(idx[j]) + " " + (from_candidate ? std::string("-") : enc_f(roots[j].x)) + "\n";
            }
            send(i, batch + ".\n");
        }
        std::string line;
        for (size_t i = 0; i < K; i++) {
            for (size_t t = i; t < js.size(); t += K) {
                if (!w[i].from.line(line)) fail(i, true);
                Fields f(line); size_t j = js[t];
                long id = f.num(0, LONG_MAX), s = f.num(0, INT_MAX); if (id != next_id + (long)t) f.ok = false;
                f.f(roots[j].x);
                if (B > 0) { f.q(roots[j].c); f.q(roots[j].rho); if (mpq_sgn(roots[j].rho) < 0) f.ok = false; }
                else if (f.next() != "-" || f.next() != "-") f.ok = false;
                if (!f.done()) fail(i, false);
                if (B > 0) roots[j].B = B;
                steps[j] = from_candidate ? (int)s : steps[j] + (int)s;
            }
            if (!w[i].from.line(line)) fail(i, true);
            if (line != ".") fail(i, false);
        }
        next_id += (long)js.size(); busy = false;
    }
    // a weight pass: the context (all n centers) to every worker, then its positions
    void weights(const WeightCtx& c, size_t nw, Weight* wts, mpfr_t* S, char* edge) {
        size_t K = std::min(w.size(), nw); busy = true;
        std::string ctx = "W " + std::to_string(c.n) + " " + std::to_string((long)c.pd) + " " + std::to_string((long)c.pw) + " "
                        + enc_f(c.Kl) + " " + enc_f(c.Kh) + " " + hex_q(c.Lp) + " " + hex_q(c.Lm) + "\n";
        for (long q = 0; q < c.n; q++) ctx += enc_f(c.zc[q]) + " " + enc_f(c.zr[q]) + "\n";
        for (size_t i = 0; i < K; i++) {
            std::string batch = ctx;
            for (size_t t = i; t < nw; t += K) batch += std::to_string(next_id + (long)t) + " " + std::to_string((long)t) + "\n";
            send(i, batch + ".\n");
        }
        std::string line; mpfr_t wl, wh; mpfr_inits2(c.pw, wl, wh, (mpfr_ptr)0);
        for (size_t i = 0; i < K; i++) {
            for (size_t t = i; t < nw; t += K) {
                if (!w[i].from.line(line)) fail(i, true);
                Fields f(line);
                long id = f.num(0, LONG_MAX), why = f.num(WT_OK, WT_VECTOR), e = f.num(0, 1); if (id != next_id + (long)t) f.ok = false;
                f.f(S[t]); if (mpfr_get_prec(S[t]) != 64) f.ok = false;
                if (why == WT_OK) {
                    f.f(wl); f.f(wh);
                    if (!f.ok || mpfr_get_prec(wl) != c.pw || mpfr_get_prec(wh) != c.pw || !mpfr_regular_p(wl) || !mpfr_regular_p(wh)) f.ok = false;
                    else { mpfr_get_q(wts[t].lo, wl); mpfr_get_q(wts[t].hi, wh); }
                } else if (f.next() != "-" || f.next() != "-") f.ok = false;
                if (!f.done()) fail(i, false);
                wts[t].why = (int)why; edge[t] = (char)e;
            }
            if (!w[i].from.line(line)) fail(i, true);
            if (line != ".") fail(i, false);
        }
        mpfr_clears(wl, wh, (mpfr_ptr)0);
        next_id += (long)nw; busy = false;
    }
};
Parallel::~Parallel() {}
void Parallel::finish() { pool.reset(); }
ProcPool& Parallel::workers() {
    if (!pool) {
        std::string h = std::string(PROTOCOL) + " " + std::to_string(pr.co.n) + " " + hex_q(pr.a) + " " + hex_q(pr.b) + " "
                      + std::to_string(pr.cheb) + (wide ? " 1" : " 0");
        pool.reset(new ProcPool(K, h));
    }
    return *pool;
}
void Parallel::roots_by_processes(const std::vector<size_t>& js, bool from_candidate, mpfr_prec_t P, unsigned long B) {
    workers().roots(js, from_candidate, P, B, idx, roots, steps);
}
void Parallel::weights_by_processes(const WeightCtx& c, size_t nw, Weight* wts, mpfr_t* S, char* edge) {
    workers().weights(c, nw, wts, S, edge);
}

static int usage(const char* prog) {
    errorf("usage: %s -n N [-a P/Q] [-b P/Q] [-d DIGITS] [-B BITS] [-k INDEX] [-j N] [-q] [-w] [-o FILE]\n", prog);
    return 2;
}

// ---------------------------------------------------------------- main
static int run(int argc, char** argv) {
    long n = 100, k = -1, digits = 100, Bopt = 0; bool quiet = false, want_w = false; const char* outfile = NULL;
    long jobs = std::min<long>(std::max<long>(1, (long)std::thread::hardware_concurrency()), 1024);   // -j default
    const char* astr = "0"; const char* bstr = NULL;
    const long N_MAX = LONG_MAX / 4, D_MAX = 100000000, B_MAX = 400000000;   // keeps 2n+1, precisions, 2B in range
    for (int i = 1; i < argc; i++) {
        const char* opt = argv[i];
        if (!strcmp(opt, "-q")) { quiet = true; continue; }
        if (!strcmp(opt, "-w")) { want_w = true; continue; }
        if (i + 1 >= argc) return usage(argv[0]);
        const char* val = argv[++i];
        if      (!strcmp(opt, "-n")) { if (!get_long(opt, val, 2, N_MAX, &n)) return 2; }
        else if (!strcmp(opt, "-a")) astr = val;
        else if (!strcmp(opt, "-b")) bstr = val;
        else if (!strcmp(opt, "-d")) { if (!get_long(opt, val, 1, D_MAX, &digits)) return 2; }
        else if (!strcmp(opt, "-B")) { if (!get_long(opt, val, 1, B_MAX, &Bopt)) return 2; }
        else if (!strcmp(opt, "-k")) { if (!get_long(opt, val, 0, LONG_MAX, &k)) return 2; }
        else if (!strcmp(opt, "-j")) { if (!get_long(opt, val, 1, 1024, &jobs)) return 2; }
        else if (!strcmp(opt, "-o")) outfile = val;
        else return usage(argv[0]);
    }
    const char* force = getenv("JACOBI_PARALLEL"); if (force && !*force) force = NULL;   // test-only: forces a backend
    if (force && strcmp(force, "serial") && strcmp(force, "thread") && strcmp(force, "process")) {
        errorf("JACOBI_PARALLEL must be serial, thread or process, got '%s'\n", force); return 2;
    }
    if (force && !strcmp(force, "thread") && !mpfr_buildopt_tls_p()) { errorf("JACOBI_PARALLEL=thread: the linked MPFR is not thread-safe\n"); return 2; }
    if (!bstr && k >= n / 2) { errorf("-k must be in [0, %ld)\n", n / 2); return 2; }   // symmetric: checked first, as before
    mpq_t aq, bq; mpq_inits(aq, bq, NULL);
    for (int which = 0; which < 2; which++) {                        // alpha, then beta (beta = alpha if not given)
        const char* opt = which == 0 ? "-a" : "-b"; const char* str = which == 0 ? astr : bstr; mpq_ptr v = which == 0 ? aq : bq;
        if (which == 1 && !bstr) { mpq_set(bq, aq); break; }
        bool parsed = parse_rational(str, v);
        if (!parsed || mpq_cmp_si(v, -1, 1) <= 0) {
            if (!parsed) errorf("%s: cannot read '%s' (use an integer, a fraction P/Q or a decimal)\n", opt, str);
            else         errorf("%s must be > -1, got '%s'\n", opt, str);
            mpq_clears(aq, bq, NULL); return 2;
        }
    }
    Problem pr(n, aq, bq); const Coeffs& co = pr.co;                // symmetric: alpha = beta, positive zeros only
    long m = co.symmetric ? n / 2 : n;
    if (k >= m) { errorf("-k must be in [0, %ld)\n", m); mpq_clears(aq, bq, NULL); return 2; }
    bool out_existed = false, out_special = false;
    if (outfile) {                                                   // fail now, not after the computation
        const char* why = NULL;
        if ((out_special = special_file(outfile))) {}                // device or pipe: opened only at the end
        else if ((out_existed = exists_utf8(outfile))) {
            if (is_dir_utf8(outfile)) why = "it is a directory";
            else { FILE* f = open_output(outfile, true, false, &why); if (f) fclose(f); }
        }
        else if (!valid_file_name(outfile)) why = "invalid file name";
        else if (!is_dir_utf8(parent_dir(outfile).c_str())) why = "no such directory";
        if (why) { errorf("cannot write %s: %s\n", outfile, why); mpq_clears(aq, bq, NULL); return 2; }
    }
    // -w: mu_0 (and in all-roots mode K') up front, in MPFR's widest exponent range; refused if out of range
    MpfrVec wc;                                                      // mu_0 in [wc[0], wc[1]], K' in [wc[2], wc[3]]
    mpq_t Lp, Lm; mpq_inits(Lp, Lm, NULL);                           // 1 - x_0 >= Lp, 1 + x_{n-1} >= Lm
    if (want_w) {
        wide_exponent_range();
        wc.init(4, mu0_prec(n, digits, aq, bq));
        bool inrange = (mu0_exact(aq, bq, wc[0], wc[1]) || mu0_enclose(aq, bq, wc[0], wc[1]))
                       && (k >= 0 || kprime_enclose(co, aq, bq, wc[0], wc[1], wc[2], wc[3]));
        endpoint_bounds(n, aq, bq, Lp, Lm);
        if (!inrange) {
            errorf("-w: the weights are out of range for these parameters\n");
            mpq_clears(aq, bq, Lp, Lm, NULL); return 2;
        }
    }
    auto canon = [](const mpq_t v) {
        std::string s(mpz_sizeinbase(mpq_numref(v), 10) + mpz_sizeinbase(mpq_denref(v), 10) + 3, '\0');
        mpq_get_str(&s[0], 10, v); s.resize(strlen(s.c_str())); return s;
    };
    std::string params = "a=" + canon(aq) + (co.symmetric ? "" : " b=" + canon(bq));
    double alpha = pr.alpha, beta = pr.beta; int cheb = pr.cheb;    // exact Chebyshev starts: alpha = beta = -1/2, 1/2
    bool a_is_zero = co.symmetric && mpq_sgn(aq) == 0;              // Legendre: Bruns' isolation available
    mpq_clears(aq, bq, NULL);

    auto t0 = Clock::now();
    pr.start_values(); StartValues* sv = pr.sv.get();
    // target bits + 32 guard bits, and at least enough to resolve zeros about 1/n^2 apart; plus the bits that zeros
    // clustered near +-1 need (alpha != beta only)
    mpfr_prec_t T = std::max<mpfr_prec_t>((mpfr_prec_t)std::ceil((double)digits * 3.3219280948873626) + 32, 32 + 2 * bitlen(n))
                  + (mpfr_prec_t)(sv ? sv->extra : 0) + (want_w && k < 0 ? 2 * bitlen(n) : 0);
    unsigned long B = Bopt > 0 ? (unsigned long)Bopt : (unsigned long)(T + 64);
    std::vector<long> idx;
    if (k >= 0) idx.push_back(k);
    else for (long l = 0; l < m; l++) idx.push_back(l);
    size_t cnt = idx.size();
    std::unique_ptr<Root[]> roots(new Root[cnt]); std::vector<int> steps(cnt, 0);
    if (want_w && k >= 0) roots[0].keep_sv = true;                     // only the -k weight reads ||v||
    // -j: the backend of the all-roots regions; -k, -j 1, one task and little work stay serial
    ParMode mode = PAR_SERIAL;
    if (k < 0 && jobs > 1 && cnt >= 2) {
        double work = (double)cnt * (double)n * (double)T; bool tls = mpfr_buildopt_tls_p() != 0;
        if (force) mode = !strcmp(force, "serial") ? PAR_SERIAL : !strcmp(force, "thread") ? PAR_THREADS : PAR_PROCESSES;
        else if (tls) mode = work >= PAR_MIN_WORK_THREADS ? PAR_THREADS : PAR_SERIAL;
        else mode = work >= PAR_MIN_WORK_PROCESSES ? PAR_PROCESSES : PAR_SERIAL;
    }
    Parallel par(mode, (size_t)std::min<long>(jobs, (long)cnt), want_w, pr, idx, roots.get(), steps.data());
    std::vector<size_t> every(cnt); for (size_t j = 0; j < cnt; j++) every[j] = j;   // the tasks of a full region

    if (k >= 0) {                                                    // -k: one zero, with -w at the certificate's precision
        Newton N(co, T, want_w ? std::max<mpfr_prec_t>(T, (mpfr_prec_t)B) : 0);
        mpfr_set_prec(roots[0].x, T); steps[0] = N.candidate(k, alpha, beta, cheb, sv, roots[0].x);
        if (want_w) steps[0] += extra_step(N, roots[0].x, std::max<mpfr_prec_t>(T, (mpfr_prec_t)B));
    } else par.roots_region(every, true, T, 0);
    mpq_t seed_up, seed_dn; mpq_inits(seed_up, seed_dn, NULL);      // -w -k: half the estimated distances to zeros k -+ 1
    if (want_w && k >= 0) {
        auto guess = [&](long l) { return std::cos(std::numbers::pi * (4.0 * (double)l + 2.0 * alpha + 3.0)
                                                   / (4.0 * (double)n + 2.0 * (alpha + beta) + 2.0)); };
        if (sv) {
            double yk = sv->scaled(k, guess(k));
            if (k > 0) { sv->distance(yk, sv->scaled(k - 1, guess(k - 1)), seed_up); mpq_div_2exp(seed_up, seed_up, 1); }
            if (k + 1 < m) { sv->distance(yk, sv->scaled(k + 1, guess(k + 1)), seed_dn); mpq_div_2exp(seed_dn, seed_dn, 1); }
        } else {                                                     // Chebyshev: closed forms
            auto z = [&](long l) { return cheb < 0 ? std::cos(std::numbers::pi * (2.0 * (double)l + 1.0) / (2.0 * (double)n))
                                                   : std::cos(std::numbers::pi * ((double)l + 1.0) / ((double)n + 1.0)); };
            if (k > 0) mpq_set_d(seed_up, 0.5 * std::fabs(z(k) - z(k - 1)));
            if (k + 1 < m) mpq_set_d(seed_dn, 0.5 * std::fabs(z(k) - z(k + 1)));
        }
    }
    pr.sv.reset(); sv = NULL;
    double t_newton = secs(t0);

    auto t1 = Clock::now();
    if (k >= 0) certify_root(co, roots[0], B); else par.roots_region(every, false, 0, B);

    // checks: completeness (all-roots mode) or index (single-root mode); digits of every root
    mpz_t pw, pw5, X5; mpz_inits(pw, pw5, X5, NULL); mpz_ui_pow_ui(pw, 10, digits); mpz_ui_pow_ui(pw5, 10, digits + 5);
    std::unique_ptr<mpz_t[]> tie_lo(new mpz_t[cnt]); for (size_t j = 0; j < cnt; j++) mpz_init(tie_lo[j]);
    std::vector<char> digit_ok(cnt), tie(cnt), tie_tried(cnt, 0), tie_done(cnt, 0), raised(cnt, 0);
    std::vector<char> overlap(cnt), nonpos(cnt);                     // why completeness failed, per root
    bool complete = false, index_ok = false, bruns = k >= 0 && cheb == 0 && a_is_zero;
    const char* index_how = "";
    mpq_t x, y; mpq_inits(x, y, NULL);
    std::vector<size_t> bad;
    // -w -k: a gap kdelta to the other eigenvalues; (kiv_lo, kiv_hi] (finite ends: kiv_dn, kiv_up) holds only lambda_k
    bool kgap = false, kiv = false, kiv_up = false, kiv_dn = false;
    mpq_t kdelta, kiv_lo, kiv_hi, ksu, ksd; mpq_inits(kdelta, kiv_lo, kiv_hi, ksu, ksd, NULL);
    auto assess = [&]() {
        std::vector<char> mark(cnt, 0);
        if (k < 0) {
            complete = true;   // enclosures in decreasing order (index 0 largest), pairwise disjoint: n distinct eigenvalues
            std::fill(overlap.begin(), overlap.end(), 0); std::fill(nonpos.begin(), nonpos.end(), 0);
            for (size_t j = 0; j < cnt; j++) {
                mpq_sub(x, roots[j].c, roots[j].rho);                                  // center - rho
                if (co.symmetric && mpq_sgn(x) <= 0) { complete = false; mark[j] = nonpos[j] = 1; }   // positive zeros only
                if (j + 1 < cnt) {                                                     // next (smaller) root
                    mpq_add(y, roots[j + 1].c, roots[j + 1].rho);                      // center' + rho'
                    if (mpq_cmp(y, x) >= 0) { complete = false; mark[j] = mark[j + 1] = overlap[j] = overlap[j + 1] = 1; }
                }
            }
        } else {
            index_ok = false; kgap = false;
            if (bruns) {                                                               // a = 0: Bruns isolation
                mpq_t lo, hi; mpq_inits(lo, hi, NULL); bruns_bounds(n, k, mpfr_get_prec(roots[0].x) + 64, lo, hi);
                mpq_sub(x, roots[0].c, roots[0].rho); mpq_add(y, roots[0].c, roots[0].rho);
                if (mpq_cmp(x, lo) > 0 && mpq_cmp(y, hi) < 0) { index_ok = true; index_how = "ISOLATED_BY_BRUNS"; }
                mpq_clears(lo, hi, NULL);
                if (index_ok && want_w) { bruns_gap(n, k, mpfr_get_prec(roots[0].x) + 64, roots[0].c, kdelta); kgap = mpq_sgn(kdelta) > 0; }
            }
            if (!index_ok && want_w) {                                                 // -w: the gap counts prove the index
                mpq_sub(x, roots[0].c, roots[0].rho); mpq_add(y, roots[0].c, roots[0].rho);
                bool inside = kiv && (!kiv_dn || mpq_cmp(x, kiv_lo) > 0) && (!kiv_up || mpq_cmp(y, kiv_hi) <= 0);
                if (!inside) {                                                         // new counts, from the seeds
                    mpq_set(ksu, seed_up); mpq_set(ksd, seed_dn);
                    if (co.symmetric && k == m - 1) {                                  // below: 0 (odd n) or -x_k (even n)
                        mpq_set(ksd, roots[0].c);
                        if (n & 1) mpq_div_2exp(ksd, ksd, 1);
                        else { mpq_div_2exp(ksd, roots[0].c, 6); mpq_sub(ksd, roots[0].c, ksd); }   // not the structural zero pivot at 0
                    }
                    if (sturm_gap(co, k, roots[0].c, roots[0].rho, ksu, ksd)) {
                        kiv = inside = true; kiv_up = k > 0; kiv_dn = k < n - 1;
                        mpq_add(kiv_hi, roots[0].c, ksu); mpq_sub(kiv_lo, roots[0].c, ksd);
                    }
                }
                if (inside) {                                                          // delta to the interval's finite ends
                    index_ok = kgap = true; index_how = "ISOLATED_BY_STURM";
                    if (kiv_up) mpq_sub(kdelta, kiv_hi, roots[0].c);
                    if (kiv_dn) { mpq_sub(x, roots[0].c, kiv_lo); if (!kiv_up || mpq_cmp(x, kdelta) < 0) mpq_set(kdelta, x); }
                }
            }
            if (!index_ok && sturm_isolates(co, k, roots[0].c, roots[0].rho)) { index_ok = true; index_how = "ISOLATED_BY_STURM"; }
            if (!index_ok) mark[0] = 1;
        }
        bool proven = k < 0 ? complete : index_ok;                  // then a rounding tie in an enclosure can be decided
        for (size_t j = 0; j < cnt; j++) {
            if (tie_done[j]) { digit_ok[j] = 1; continue; }         // decided earlier, enclosure unchanged since
            bool t; digit_ok[j] = digits_certified(roots[j], pw, tie_lo[j], &t); tie[j] = t;
            if (!digit_ok[j] && t && proven) {
                tie_tried[j] = 1;
                if (resolve_tie(co, idx[j], roots[j], pw, tie_lo[j])) digit_ok[j] = tie_done[j] = 1;
            }
            if (!digit_ok[j]) mark[j] = 1;
        }
        bad.clear();
        for (size_t j = 0; j < cnt; j++) if (mark[j]) bad.push_back(j);
    };
    assess();
    double t_cert = secs(t1);

    // recompute the failing roots with more precision (not with a fixed -B)
    mpfr_prec_t Tused = T; unsigned long Bused = B;
    for (int r = 0; r < 3 && Bopt == 0 && !bad.empty(); r++) {
        Tused += (mpfr_prec_t)64 << r; Bused = (unsigned long)(Tused + 64);
        auto t2 = Clock::now();
        if (k >= 0) {
            Newton N(co, Tused, want_w ? std::max<mpfr_prec_t>(Tused, (mpfr_prec_t)Bused) : 0);
            mpfr_prec_round(roots[0].x, Tused, MPFR_RNDN); steps[0] += N.refine(roots[0].x);
            if (want_w) steps[0] += extra_step(N, roots[0].x, std::max<mpfr_prec_t>(Tused, (mpfr_prec_t)Bused));
        } else par.roots_region(bad, false, Tused, 0);
        for (size_t j : bad) { raised[j] = 1; tie_done[j] = tie_tried[j] = 0; }
        t_newton += secs(t2); t2 = Clock::now();
        if (k >= 0) certify_root(co, roots[0], Bused); else par.roots_region(bad, false, 0, Bused);
        assess();
        t_cert += secs(t2);
    }

    // -w: the weights once the indices are proven, raising the precision of the zeros while a weight is undecided
    const long eps_bits = (long)std::ceil((double)digits * 3.3219280948873626) + 8;   // relative half-width that decides
    const mpfr_prec_t pw0 = (mpfr_prec_t)eps_bits + 2 * bitlen(n) + 32;
    const bool middle = want_w && k < 0 && co.symmetric && (n & 1);   // the exact zero 0 is printed too
    const size_t nw = want_w ? cnt + (middle ? 1 : 0) : 0;            // weight i belongs to root line i (middle: m)
    std::unique_ptr<Weight[]> wts(nw ? new Weight[nw] : nullptr);
    if (want_w) {
        auto t3 = Clock::now();
        auto bits_up = [](double b) { return (mpfr_prec_t)(64 * std::ceil(b / 64)); };
        auto raise = [&](const std::vector<mpfr_prec_t>& target) {   // zero j to target[j] (never lower), grouped
            std::vector<std::pair<mpfr_prec_t, size_t>> todo;
            for (size_t j = 0; j < cnt; j++) if (target[j] > mpfr_get_prec(roots[j].x)) todo.push_back({target[j], j});
            std::sort(todo.begin(), todo.end());
            for (size_t a = 0; a < todo.size(); ) {                  // one region per precision: refine at P, certify at P + 64
                mpfr_prec_t P = todo[a].first; std::vector<size_t> group;
                for (; a < todo.size() && todo[a].first == P; a++) group.push_back(todo[a].second);
                par.roots_region(group, false, P, (unsigned long)P + 64);
                for (size_t j : group) { raised[j] = 1; tie_done[j] = tie_tried[j] = 0; }
            }
            assess();
        };
        if (k < 0) {
            // the zeros in decreasing order: root j at position j; symmetric: 0 at m (odd n), -x_j at n - 1 - j
            auto root_at = [&](long q) -> long { return !co.symmetric || q < m ? q : (q == m && (n & 1)) ? -1 : n - 1 - q; };
            MpfrVec zc, zr, S; std::vector<char> edge(nw);
            mpfr_prec_t pd = 0;
            auto weight_pass = [&](mpfr_prec_t wprec) {
                unsigned long Bmax = 0; for (size_t j = 0; j < cnt; j++) Bmax = std::max(Bmax, roots[j].B);
                pd = (mpfr_prec_t)Bmax + 8;                              // exact dyadic centers and differences
                zc.init((size_t)n, pd); zr.init((size_t)n, 64); S.init(nw, 64);
                for (long q = 0; q < n; q++) {
                    long j = root_at(q);
                    if (j < 0) { mpfr_set_ui(zc[q], 0, MPFR_RNDN); mpfr_set_ui(zr[q], 0, MPFR_RNDN); continue; }
                    mpfr_set_q(zc[q], roots[j].c, MPFR_RNDN); if (co.symmetric && q >= m) mpfr_neg(zc[q], zc[q], MPFR_RNDN);
                    mpfr_set_q(zr[q], roots[j].rho, MPFR_RNDU);
                }
                WeightCtx ctx = { n, zc.v.get(), zr.v.get(), wc[2], wc[3], Lp, Lm, pd, wprec };
                par.weights_region(ctx, nw, wts.get(), S.v.get(), edge.data());
                bool all = true;
                for (size_t i = 0; i < nw; i++) { decide_weight(wts[i], digits); all = all && wts[i].ok; }
                return all;
            };
            bool all = complete && weight_pass(pw0);
            if (complete && !all && Bopt == 0) {                         // tiers: rho_j <= eps / (4n S_j), from each zero's own
                std::vector<mpfr_prec_t> target(cnt, 0);                 // precision; the center is not used near +-1
                mpfr_t t; mpfr_init2(t, 64);
                for (size_t j = 0; j < cnt; j++) {
                    mpfr_set_q(t, roots[j].rho, MPFR_RNDU); mpfr_log2(t, t, MPFR_RNDU); double lr = mpfr_get_d(t, MPFR_RNDU), D;
                    if (edge[j] || !mpfr_number_p(S[j])) {
                        mpfr_set_q(t, (!co.symmetric && (long)j == n - 1) ? Lm : Lp, MPFR_RNDD); mpfr_log2(t, t, MPFR_RNDD);
                        D = std::ceil(lr - mpfr_get_d(t, MPFR_RNDD)) + (double)eps_bits;
                    } else {
                        mpfr_log2(t, S[j], MPFR_RNDU);
                        double lrj = std::log2(4.0 * (double)n) + mpfr_get_d(t, MPFR_RNDU) + lr + (double)eps_bits;
                        D = lrj > 0 ? std::ceil(lrj) + 4 : 0;
                    }
                    if (std::isfinite(D) && D > 0) target[j] = mpfr_get_prec(roots[j].x) + bits_up(D);
                }
                mpfr_clear(t);
                if (std::any_of(target.begin(), target.end(), [](mpfr_prec_t p) { return p > 0; })) {
                    raise(target);
                    all = complete && weight_pass(pw0);
                }
            }
            for (int r = 0; r < 3 && complete && !all && Bopt == 0; r++) {   // ladder: every zero whose term is too large
                double er = (double)eps_bits + (double)(64L << r);
                std::vector<mpfr_prec_t> target(cnt, 0);
                mpfr_t d, t; mpfr_inits2(64, d, t, (mpfr_ptr)0);
                for (size_t i = 0; i < nw; i++) {
                    if (wts[i].ok) continue;
                    for (long q = 0; q < n; q++) {
                        long j = root_at(q); if (j < 0) continue;
                        double need;
                        if (q == (long)i && (edge[i] || !mpfr_number_p(S[i]))) {
                            mpfr_set_q(t, (!co.symmetric && q == n - 1) ? Lm : Lp, MPFR_RNDD); mpfr_log2(t, t, MPFR_RNDD);
                            mpfr_log2(d, zr[q], MPFR_RNDU); need = mpfr_get_d(d, MPFR_RNDU) - mpfr_get_d(t, MPFR_RNDD) + er;
                        } else {
                            if (q == (long)i) mpfr_mul(t, zr[q], S[i], MPFR_RNDU);                // rho_k S_k
                            else { mpfr_sub(d, zc[i], zc[q], MPFR_RNDN); mpfr_abs(d, d, MPFR_RNDN); mpfr_div(t, zr[q], d, MPFR_RNDU); }
                            mpfr_mul_2ui(t, t, 1, MPFR_RNDU); mpfr_log2(t, t, MPFR_RNDU);         // doubled: 2 rho_k S_k or 2 rho_j / |x_k - x_j|
                            need = mpfr_get_d(t, MPFR_RNDU) + std::log2(2.0 * (double)n) + er;
                        }
                        if (std::isfinite(need) && need > 0) target[j] = std::max(target[j], mpfr_get_prec(roots[j].x) + bits_up(need));
                    }
                }
                mpfr_clears(d, t, (mpfr_ptr)0);
                raise(target);
                all = complete && weight_pass(pw0 + (64L << r));
            }
        } else if (index_ok) {
            Weight& w = wts[0]; Root& r0 = roots[0];
            mpfr_t wl, wh; mpfr_inits2(pw0 + 448, wl, wh, (mpfr_ptr)0);  // the ladder's bits, as mu_0 carries them
            auto kpass = [&]() {                                         // the weight from the gap that assess() proved
                w.why = kgap ? weight_eigen(r0, kdelta, wc[0], wc[1], wl, wh) : WT_GAP;
                if (w.why == WT_OK) { mpfr_get_q(w.lo, wl); mpfr_get_q(w.hi, wh); }
                decide_weight(w, digits);
                return w.ok;
            };
            bool okw = kpass();
            // the deficit measured from the certificate (2 rho ||v|| / delta <= 2^-eps_bits), then +64, +128, +256 bits;
            // each raise refines at B' - 64, steps to B' and certifies with B = B'
            for (int r = -1; r < 3 && !okw && Bopt == 0 && index_ok; r++) {
                mpfr_prec_t cur = mpfr_get_prec(r0.x), Bn;
                if (r < 0) {
                    if (!kgap) continue;
                    mpfr_t t; mpfr_init2(t, 64);
                    mpfr_set_q(t, r0.rho, MPFR_RNDU); mpfr_log2(t, t, MPFR_RNDU); double lrho = mpfr_get_d(t, MPFR_RNDU);
                    mpfr_set_q(t, kdelta, MPFR_RNDD); mpfr_log2(t, t, MPFR_RNDD); double ldelta = mpfr_get_d(t, MPFR_RNDD);
                    mpfr_clear(t);
                    double lv = ((double)mpz_sizeinbase(r0.Sv, 2) - 2.0 * (double)r0.B) / 2;      // log2 ||v||
                    double miss = 1 + lrho + lv - ldelta + (double)eps_bits;
                    if (!std::isfinite(miss) || miss <= 0) continue;        // near a rounding boundary: the ladder
                    Bn = cur + (mpfr_prec_t)std::ceil(miss) + 16;
                } else Bn = cur + (64L << r);
                {
                    Newton N(co, Bn - 64, Bn);
                    if (Bn - 64 > cur) { mpfr_prec_round(r0.x, Bn - 64, MPFR_RNDN); steps[0] += N.refine(r0.x); }
                    steps[0] += extra_step(N, r0.x, Bn);
                }
                certify_root(co, r0, (unsigned long)Bn); raised[0] = 1; tie_done[0] = tie_tried[0] = 0;
                assess();
                if (index_ok) okw = kpass();
            }
            mpfr_clears(wl, wh, (mpfr_ptr)0);
        }
        t_cert += secs(t3);
    }

    bool digits_ok = std::all_of(digit_ok.begin(), digit_ok.end(), [](char c) { return c != 0; });
    const bool proven = k < 0 ? complete : index_ok;
    bool weights_ok = !want_w || proven;
    for (size_t i = 0; i < nw && weights_ok; i++) weights_ok = wts[i].ok;
    bool ok = proven && digits_ok && weights_ok;
    const char* status = k < 0 ? (!complete ? "NOT_CERTIFIED" : !digits_ok ? "DIGITS_NOT_CERTIFIED"
                                  : !weights_ok ? "WEIGHTS_NOT_CERTIFIED" : "COMPLETE_ENCLOSURE")
                               : (!index_ok ? (bruns ? "BRUNS_AND_STURM_FAILED" : "STURM_FAILED")
                                            : !digits_ok ? "DIGITS_NOT_CERTIFIED" : !weights_ok ? "WEIGHTS_NOT_CERTIFIED" : index_how);
    int rc = ok ? 0 : 1;
    par.finish();                                                    // the workers end before anything is printed

    // output: the printed value X / 10^d, the radius is about the printed value; the -o text is prepared first,
    // so that an existing file is emptied only right before it is written
    mpfr_t rf; mpfr_init2(rf, 64); mpq_t rad, rmax; mpq_inits(rad, rmax, NULL); std::string text, ftext;
    mpfr_t rel, relmax; mpfr_inits2(64, rel, relmax, (mpfr_ptr)0); mpfr_set_ui(relmax, 0, MPFR_RNDN);
    bool rel_inf = !proven;                                          // max_weight_relradius: r / w_lo over the weights
    auto weight_out = [&](size_t i, long index, const std::string& node5, mpfr_t noderad5) {
        Weight& w = wts[i];
        if (w.why != WT_OK) { if (!quiet) printf("weight[%ld] = undecided\n", index); rel_inf = true; return; }
        std::string wt = sig_text(w, w.m, w.e, digits, rad);
        mpfr_set_q(rf, rad, MPFR_RNDU);
        if (!quiet) mpfr_printf("weight[%ld] = %s  radius <= %.2RUe\n", index, wt.c_str(), rf);
        mpq_div(rad, rad, w.lo); mpfr_set_q(rel, rad, MPFR_RNDU); mpfr_max(relmax, relmax, rel, MPFR_RNDU);
        if (outfile && ok) {                                         // the midpoint to d + 5 significant digits
            mpq_t mid; mpq_init(mid); mpq_add(mid, w.lo, w.hi); mpq_div_2exp(mid, mid, 1);
            mpz_t m5; mpz_init(m5); long e5; round_sig(mid, digits + 5, m5, &e5);
            std::string w5 = sig_text(w, m5, e5, digits + 5, rad); mpfr_set_q(rf, rad, MPFR_RNDU);
            char* line = NULL;
            if (mpfr_asprintf(&line, "%ld %s %.2RUe %s %.2RUe\n", index, node5.c_str(), noderad5, w5.c_str(), rf) >= 0) { ftext += line; mpfr_free_str(line); }
            mpz_clear(m5); mpq_clear(mid);
        }
    };
    mpfr_t nr5; mpfr_init2(nr5, 64);
    for (size_t j = 0; j < cnt; j++) {
        printed(roots[j], roots[j].X, pw, digits, text, rad); if (mpq_cmp(rad, rmax) > 0) mpq_set(rmax, rad);
        mpfr_set_q(rf, rad, MPFR_RNDU);
        if (!quiet) mpfr_printf("root[%ld] = %s  radius <= %.2RUe\n", idx[j], text.c_str(), rf);
        std::string text5;
        if (outfile && ok) {
            round_scaled(X5, roots[j].c, pw5); printed(roots[j], X5, pw5, digits + 5, text5, rad); mpfr_set_q(nr5, rad, MPFR_RNDU);
            char* line = NULL;
            if (!want_w && mpfr_asprintf(&line, "%ld %s %.2RUe\n", idx[j], text5.c_str(), nr5) >= 0) { ftext += line; mpfr_free_str(line); }
        }
        if (want_w && proven) weight_out(j, idx[j], text5, nr5);
    }
    if (middle) {                                                    // the exact zero 0 (odd n, alpha = beta)
        mpz_t z; mpz_init(z); std::string zt = fixed_string(z, digits), zt5 = fixed_string(z, digits + 5); mpz_clear(z);
        mpfr_set_ui(nr5, 0, MPFR_RNDN);
        if (!quiet) mpfr_printf("root[%ld] = %s  radius <= %.2RUe\n", m, zt.c_str(), nr5);
        if (proven) weight_out(cnt, m, zt5, nr5);
    }
    mpfr_clear(nr5);
    fflush(stdout);                                                  // diagnostics after the root lines
    if (outfile && ok) {
        const char* why = NULL; FILE* fo = open_output(outfile, out_existed, true, &why);
        if (!fo) { errorf("cannot write %s: %s\n", outfile, why); rc = 2; }
        else {
            clear_io_error();
            bool err = fwrite(ftext.data(), 1, ftext.size(), fo) != ftext.size();
            if (err) why = io_error();
            if (fclose(fo) != 0 && !err) { err = true; why = io_error(); }
            if (err) {
                bool left = !out_special && (out_existed || remove_utf8(outfile) != 0);   // never delete a device
                errorf("error writing %s: %s%s\n", outfile, why, left ? " (the file may be incomplete)" : "");
                rc = 2;
            }
        }
    } else if (outfile) errorf("%s not written: the result is not certified\n", outfile);
    if (!(k < 0 ? complete : index_ok)) {        // the labels root[l] are not proven; each enclosure still holds a zero
        if (k < 0) {
            std::string why;
            auto list = [&](const std::vector<char>& f, const char* what) {
                std::string s; size_t c = 0;
                for (size_t j = 0; j < cnt; j++)
                    if (f[j] && ++c <= 5) s += (c > 1 ? ", root[" : "root[") + std::to_string(idx[j]) + "]";
                if (c > 5) s += " and " + std::to_string(c - 5) + " more";
                if (c > 0) why += (why.empty() ? "" : "; ") + std::string(what) + ": " + s;
            };
            list(overlap, "enclosures overlapping a neighbour"); list(nonpos, "enclosures not above 0");
            errorf("completeness not proven (%s)\n", why.c_str());
            if (!quiet) errorf("each printed interval contains a zero of P_n, but not necessarily the zero with its index\n");
        } else {
            errorf("index not proven: %s the enclosure of root[%ld]\n",
                   bruns ? "neither Bruns' bounds nor Sturm counts isolate" : "Sturm counts do not isolate", k);
            if (!quiet) errorf("the printed interval contains a zero of P_n, but not necessarily the zero with index %ld\n", k);
        }
    }
    if (want_w && !proven) errorf("weights not computed: the root indices are not proven\n");
    size_t shown = 0, undecided = 0;
    for (size_t j = 0; j < cnt; j++) {
        if (digit_ok[j]) continue;
        undecided++; if (++shown > 5) continue;
        mpfr_set_q(rf, roots[j].rho, MPFR_RNDU);
        errorf("root[%ld]: the certified enclosure (radius %.2RUe about its exact center) does not fix decimal %ld%s\n",
               idx[j], rf, digits, !tie[j] ? "" : tie_tried[j] ? "; it contains a rounding tie that could not be decided"
                                                            : "; it contains a rounding tie (not decided: index not proven)");
    }
    if (undecided > 5) errorf("... and %lu more\n", (unsigned long)(undecided - 5));
    if (want_w && proven) {
        size_t wshown = 0, wundecided = 0;
        for (size_t i = 0; i < nw; i++) {
            Weight& w = wts[i]; if (w.ok) continue;
            wundecided++; if (++wshown > 5) continue;
            long index = i < cnt ? idx[i] : m;
            if (w.why != WT_OK) { errorf("weight[%ld]: no enclosure (%s)\n", index, weight_why[w.why]); continue; }
            mpq_sub(rad, w.hi, w.lo); mpq_div(rad, rad, w.lo); mpq_div_2exp(rad, rad, 1); mpfr_set_q(rf, rad, MPFR_RNDU);
            errorf("weight[%ld]: the certified enclosure (relative radius %.2RUe) does not fix significant digit %ld\n", index, rf, digits);
        }
        if (wundecided > 5) errorf("... and %lu more\n", (unsigned long)(wundecided - 5));
    }
    long bits_out = (long)Tused; unsigned long B_out = Bused;        // -w: zeros at their own precisions
    if (want_w) for (size_t j = 0; j < cnt; j++) {
        bits_out = std::max(bits_out, (long)mpfr_get_prec(roots[j].x)); B_out = std::max(B_out, roots[j].B);
    }
    size_t n_raised = (size_t)std::count(raised.begin(), raised.end(), 1);
    if (n_raised > 0 && !quiet) errorf("note: %lu root(s) recomputed with up to %ld bits\n", (unsigned long)n_raised, bits_out);
    std::string wfields;                                             // -w: "weights=N max_weight_relradius<=R "
    if (want_w) {
        char* f = NULL;
        if (rel_inf ? mpfr_asprintf(&f, "weights=%lu max_weight_relradius<=inf ", (unsigned long)(proven ? nw : 0)) >= 0
                    : mpfr_asprintf(&f, "weights=%lu max_weight_relradius<=%.2RUe ", (unsigned long)nw, relmax) >= 0) { wfields = f; mpfr_free_str(f); }
    }
    mpfr_set_q(rf, rmax, MPFR_RNDU);
    mpfr_printf("n=%ld %s digits=%ld bits=%ld B=%lu roots=%lu max_newton_steps=%d max_radius<=%.2RUe "
                "newton=%.2fs certificate=%.2fs %s%s\n", n, params.c_str(), digits, bits_out, B_out,
                (unsigned long)(cnt + (middle ? 1 : 0)), *std::max_element(steps.begin(), steps.end()), rf, t_newton, t_cert,
                wfields.c_str(), status);
    if (fflush(stdout) != 0 || ferror(stdout)) { errorf("error writing standard output\n"); rc = 2; }
    for (size_t j = 0; j < cnt; j++) mpz_clear(tie_lo[j]);
    mpq_clears(x, y, rad, rmax, Lp, Lm, seed_up, seed_dn, kdelta, kiv_lo, kiv_hi, ksu, ksd, NULL); mpfr_clears(rf, rel, relmax, (mpfr_ptr)0);
    mpz_clears(pw, pw5, X5, NULL);
    return rc;
}

static int start(int argc, char** argv) {
    mp_set_memory_functions(xmalloc, xrealloc, xfree);               // GMP/MPFR out of memory: exit 2, not abort
    g_argv0 = argc > 0 ? argv[0] : NULL;
    try { return argc >= 2 && !strcmp(argv[1], "--worker") ? worker_main(argc, argv) : run(argc, argv); }
    catch (const std::bad_alloc&) { out_of_memory(); }
    catch (const std::exception& e) { errorf("unexpected exception: %s\n", e.what()); return 2; }
    catch (...) { errorf("unexpected exception\n"); return 2; }
}

#ifdef _WIN32
// arguments as UTF-8: from UTF-16 through wmain (MinGW -municode, as in the CMake build), otherwise from the ANSI
// code page through main.  MinGW links whichever entry point its -municode setting asks for.
static int start_windows(int argc, const wchar_t* const* wargv) {
    std::vector<std::string> args((size_t)argc); std::vector<char*> ptrs;
    for (int i = 0; i < argc; i++)
        if (!utf8(wargv[i], args[(size_t)i], i > 0)) { errorf("argument %d is not valid Unicode text\n", i); return 2; }
    for (std::string& a : args) ptrs.push_back(&a[0]);
    ptrs.push_back(NULL);
    return start(argc, ptrs.data());
}
int wmain(int argc, wchar_t** wargv) { return start_windows(argc, wargv); }
#if !defined(_MSC_VER) || !defined(UNICODE)
int main(int argc, char** argv) {
    std::vector<std::wstring> w; std::vector<const wchar_t*> wp;
    for (int i = 0; i < argc; i++) w.push_back(wide(argv[i], CP_ACP));
    for (const std::wstring& a : w) wp.push_back(a.c_str());
    return start_windows(argc, wp.data());
}
#endif
#else
int main(int argc, char** argv) { return start(argc, argv); }
#endif
