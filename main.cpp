// main.cpp -- Certified zeros of symmetric Jacobi polynomials P_n^{(a,a)}, a = p/q > -1.
//
// Method (unchanged since the 2009 program): the zeros are the eigenvalues of the tridiagonal
// recurrence matrix J_n; Newton's iteration is applied to its characteristic polynomial
// Q_n(s) = det(s I - J_n), evaluated with its derivative by the three-term determinant recurrence
// (rescaled: R_i = 2^i Q_i).  Optimizations: precision doubling, exact Chebyshev starts.
// Start values: a double-precision Newton iteration safeguarded by Sturm counts (the number of
// negative pivots of s I - J_n is the number of eigenvalues above s), so that for every a the
// iteration for root l converges to root l and not to a neighbouring zero.
//
// Certificate (a posteriori, exact): for the symmetric J_n with off-diagonals b_i = sqrt(nu_{i+2}),
// any vector v != 0 and any mu satisfy  min_j |lambda_j(J_n) - mu| <= ||J_n v - mu v||_2 / ||v||_2.
// v is the floating-point eigenvector recurrence at mu, truncated to B bits (so it is an exactly
// known rational vector); the residual is evaluated in GMP integers with outward-rounded square
// roots.  Completeness: n disjoint sets each containing an eigenvalue of an n x n matrix.
// Single-root mode (-k) certifies one zero and proves its index: for a = 0 by Bruns' isolation
// inequality (2k+1)pi/(2n+1) < theta_k < (2k+2)pi/(2n+1) with directed rounding, otherwise by Sturm
// counts in outward-rounded interval arithmetic at two points just outside the enclosure.
// Digits: a root is certified only if its whole enclosure rounds to the same d-digit decimal, so the
// printed value is the correctly rounded zero; otherwise the precision is raised (at most 3 times,
// not with a fixed -B).  The printed radius bounds |printed value - zero|.
//
// Build:  cmake (see CMakeLists.txt), or  g++ -O2 -std=c++20 -o JacobiRoots main.cpp -lmpfr -lgmp
// Usage:  JacobiRoots -n N [-a P/Q] [-d DIGITS] [-B BITS] [-k INDEX] [-q] [-o FILE]
//   -n  polynomial order            -a  parameter a > -1: integer, fraction P/Q or decimal (default 0)
//   -d  target decimal digits (100)  -B  fixed-point bits of the certificate (default: target bits + 64)
//   -k  certify only the root with index k (0 = largest)      -q  summary only     -o  write roots to file
// Exit status: 0 certified, 1 not certified, 2 invalid arguments or output file error.

#include <gmp.h>
#include <mpfr.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <cerrno>
#include <cfloat>
#include <climits>
#include <vector>
#include <string>
#include <chrono>
#include <algorithm>
#include <memory>
#include <new>
#include <numbers>

#ifdef __MINGW32__
extern "C" { int _dowildcard = 0; }   // MinGW: pass arguments verbatim (no wildcard expansion of e.g. -o names)
#endif

typedef std::chrono::steady_clock Clock;
static double secs(Clock::time_point t0) { return std::chrono::duration<double>(Clock::now() - t0).count(); }
static long bitlen(long x) { long b = 0; for (; x > 0; x >>= 1) b++; return b; }

// ---------------------------------------------------------------- recurrence coefficients (exact)
// nu_2 = q / (2p + 3q),   nu_i = (i-1) ((i-1)q + 2p) q / ( ((2i-3)q + 2p) ((2i-1)q + 2p) ),  i >= 3
static void nu_frac(long i, const mpz_t p, const mpz_t q, mpz_t num, mpz_t den) {
    mpz_t t1, t2; mpz_inits(t1, t2, NULL);
    if (i == 2) {
        mpz_set(num, q);
        mpz_mul_ui(den, q, 3); mpz_addmul_ui(den, p, 2);
    } else {
        mpz_mul_ui(t1, q, i - 1); mpz_addmul_ui(t1, p, 2);      // (i-1)q + 2p
        mpz_mul_ui(num, t1, i - 1); mpz_mul(num, num, q);        // (i-1)((i-1)q+2p) q
        mpz_mul_ui(t1, q, 2 * i - 3); mpz_addmul_ui(t1, p, 2);  // (2i-3)q + 2p
        mpz_mul_ui(t2, q, 2 * i - 1); mpz_addmul_ui(t2, p, 2);  // (2i-1)q + 2p
        mpz_mul(den, t1, t2);
    }
    mpz_clears(t1, t2, NULL);
}
static void nu_q(long i, const mpz_t p, const mpz_t q, mpq_t r) {
    nu_frac(i, p, q, mpq_numref(r), mpq_denref(r)); mpq_canonicalize(r);
}

// ---------------------------------------------------------------- start values (Sturm-safeguarded Newton, double)
// Pivots of s I - J_n:  d_1 = s,  d_i = s - nu_i / d_{i-1}.  The number of negative pivots is the number of
// eigenvalues above s (Sylvester), and Q_n'/Q_n = sum d_i'/d_i with d_i' = 1 + nu_i d_{i-1}' / d_{i-1}^2.
// The matrix is scaled by 1/sqrt(nu_2), so that no a under- or overflows the double range.
struct StartValues {
    long n, m;
    std::vector<double> nu;             // nu_i / nu_2, i = 2..n  (nu[1] = nu[n+1] = 0)
    double pivmin, H, inv_scale;        // smallest pivot; bound of the scaled spectrum; 1/sqrt(nu_2)
    mpq_t nu2;
    StartValues(long n_, const mpz_t p, const mpz_t q) : n(n_), m(n_ / 2), nu(n_ + 2, 0.0) {
        mpq_t r; mpq_inits(r, nu2, NULL);
        nu_q(2, p, q, nu2);
        double numax = 0;
        for (long i = 2; i <= n; i++) { nu_q(i, p, q, r); mpq_div(r, r, nu2); nu[i] = mpq_get_d(r); numax = std::max(numax, nu[i]); }
        mpq_clear(r);
        pivmin = DBL_MIN * std::max(1.0, numax);
        H = 0;                                                   // Gershgorin: |lambda| <= max_i (b_{i-1} + b_i)
        for (long i = 1; i <= n; i++) H = std::max(H, std::sqrt(nu[i]) + std::sqrt(nu[i + 1]));
        H = H * (1 + 1e-12) + DBL_MIN;
        while (count(H, nullptr) > 0) H *= 2;                    // guard against rounding in the bound
        inv_scale = 1 / std::sqrt(mpq_get_d(nu2));
    }
    ~StartValues() { mpq_clear(nu2); }
    StartValues(const StartValues&) = delete; StartValues& operator=(const StartValues&) = delete;

    // number of eigenvalues above s; with corr: the Newton correction Q_n(s)/Q_n'(s) (NaN if not finite)
    long count(double s, double* corr) const {
        double d = s, e = 1, sum = 0; long neg = 0;
        for (long i = 1; i <= n; i++) {
            if (i >= 2) { double t = nu[i] / d; if (corr) e = 1 + t * e / d; d = s - t; }
            if (std::fabs(d) < pivmin) d = -pivmin;
            neg += d < 0;
            if (corr) sum += e / d;
        }
        if (corr) *corr = (std::isfinite(sum) && sum != 0) ? 1 / sum : NAN;
        return neg;
    }

    // the l-th largest eigenvalue of the scaled matrix to about 1e-13 H, from the guess x0
    double root(long l, double x0) const {
        double lo = 0, hi = H;                                   // invariant: count(lo) > l >= count(hi); count(0) = m
        const double tol = 1e-13 * H;
        double s = (x0 > lo && x0 < hi) ? x0 : 0.5 * (lo + hi);
        for (int it = 0; it < 300 && hi - lo > 2 * tol; it++) {
            double c; long N = count(s, &c);
            if (N > l) lo = s; else hi = s;
            double t = s - c;                                    // (comparisons below are false for NaN)
            if (it < 100 && t >= lo && t <= hi && std::fabs(c) <= 0.25 * tol) {   // converged (t may equal s = lo or hi)
                if (count(t - tol, nullptr) > l) lo = std::max(lo, t - tol); else hi = std::min(hi, t - tol);
                if (count(t + tol, nullptr) > l) lo = std::max(lo, t + tol); else hi = std::min(hi, t + tol);
                if (lo >= t - tol && hi <= t + tol) return t;    // root l is the zero t
                s = 0.5 * (lo + hi);                             // a neighbouring zero, now outside the bracket
            } else if (it < 100 && t > lo && t < hi) s = t;      // Newton step inside the bracket
            else s = 0.5 * (lo + hi);
        }
        return 0.5 * (lo + hi);
    }
};

// ---------------------------------------------------------------- candidates (Algorithm 2)
struct Newton {
    long n; mpfr_prec_t T;
    std::unique_ptr<mpfr_t[]> fournu;   // 4 nu_i at target precision, index i = 2..n
    Newton(long n_, mpfr_prec_t T_, const mpz_t p, const mpz_t q) : n(n_), T(T_), fournu(new mpfr_t[n_ + 1]) {
        mpz_t num, den; mpz_inits(num, den, NULL); mpq_t r; mpq_init(r);
        for (long i = 2; i <= n; i++) {
            mpfr_init2(fournu[i], T);
            nu_frac(i, p, q, num, den);
            mpz_set(mpq_numref(r), num); mpz_set(mpq_denref(r), den); mpq_canonicalize(r);
            mpfr_set_q(fournu[i], r, MPFR_RNDN); mpfr_mul_2ui(fournu[i], fournu[i], 2, MPFR_RNDN);
        }
        mpq_clear(r); mpz_clears(num, den, NULL);
    }
    ~Newton() { for (long i = 2; i <= n; i++) mpfr_clear(fournu[i]); }
    Newton(const Newton&) = delete; Newton& operator=(const Newton&) = delete;

    // one Newton correction c = R_n(s)/R_n'(s), computed at the precision of s
    void step(mpfr_t s, mpfr_t c) {
        mpfr_prec_t W = mpfr_get_prec(s);
        mpfr_t twos, R0, R1, R2, D0, D1, D2, t;
        mpfr_inits2(W, twos, R0, R1, R2, D0, D1, D2, t, (mpfr_ptr)0);
        mpfr_mul_2ui(twos, s, 1, MPFR_RNDN);
        mpfr_set_ui(R0, 1, MPFR_RNDN); mpfr_set(R1, twos, MPFR_RNDN);
        mpfr_set_ui(D0, 0, MPFR_RNDN); mpfr_set_ui(D1, 2, MPFR_RNDN);
        for (long i = 2; i <= n; i++) {
            mpfr_mul(R2, twos, R1, MPFR_RNDN); mpfr_mul(t, fournu[i], R0, MPFR_RNDN); mpfr_sub(R2, R2, t, MPFR_RNDN);
            mpfr_mul(D2, twos, D1, MPFR_RNDN); mpfr_mul(t, fournu[i], D0, MPFR_RNDN); mpfr_sub(D2, D2, t, MPFR_RNDN);
            mpfr_mul_2ui(t, R1, 1, MPFR_RNDN); mpfr_add(D2, D2, t, MPFR_RNDN);
            mpfr_swap(R0, R1); mpfr_swap(R1, R2); mpfr_swap(D0, D1); mpfr_swap(D1, D2);
        }
        mpfr_div(c, R1, D1, MPFR_RNDN);
        mpfr_clears(twos, R0, R1, R2, D0, D1, D2, t, (mpfr_ptr)0);
    }

    // full-precision iteration on s (precision T).  Stops once |c| < 2^-(T/2 + bitlen(n) + 4), after which the
    // error K c^2 (K <~ n^2) is below 2^-(T+4), or when the corrections stop shrinking (rounding level).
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

    // candidate for the positive root with zero-based index l (l = 0 is the largest root)
    int candidate(long l, double a, int cheb, const StartValues* sv, mpfr_t out /* prec T */) {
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
            double x0 = std::cos(std::numbers::pi * (4.0 * l + 2.0 * a + 3.0) / (4.0 * n + 4.0 * a + 2.0));
            double y = sv->root(l, x0 * sv->inv_scale);     // root l of J_n / sqrt(nu_2)
            mpfr_prec_t W = 64;
            mpfr_t sw, cw; mpfr_init2(sw, W); mpfr_init2(cw, W);
            mpfr_set_q(sw, sv->nu2, MPFR_RNDN); mpfr_sqrt(sw, sw, MPFR_RNDN); mpfr_mul_d(sw, sw, y, MPFR_RNDN);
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

// ---------------------------------------------------------------- certificate (Algorithm 3)
// Returns the certified center M/2^B and a rational upper bound rho of ||J v - mu v||/||v||.
static void trunc_fixed(mpz_t out, const mpfr_t x, unsigned long B, mpfr_t tmp) {
    mpfr_mul_2ui(tmp, x, B, MPFR_RNDN);          // exact (power-of-two scaling)
    mpfr_get_z(out, tmp, MPFR_RNDZ);              // truncation toward zero
}

static void certify(long n, const mpz_t p, const mpz_t q, const mpfr_t mu, unsigned long B,
                    mpz_t M, mpq_t rho) {
    mpfr_prec_t Tc = mpfr_get_prec(mu) + 64;
    mpfr_t muc, pp, pc, pn, bp, bi, t, tmp; mpfr_inits2(Tc, muc, pp, pc, pn, bp, bi, t, (mpfr_ptr)0);
    mpfr_init2(tmp, Tc + B + 16);
    mpz_t num, den, qq, Li, Ui, Lp, Up, Vp, Vc, Vn, lo, hi, Sr, Sv, s1, s2;
    mpz_inits(num, den, qq, Li, Ui, Lp, Up, Vp, Vc, Vn, lo, hi, Sr, Sv, s1, s2, NULL);
    mpq_t r; mpq_init(r);

    trunc_fixed(M, mu, B, tmp);
    mpq_set_z(r, M); mpq_set_ui(rho, 1, 1); mpz_mul_2exp(mpq_denref(rho), mpq_denref(rho), B); mpq_mul(r, r, rho);
    mpfr_set_q(muc, r, MPFR_RNDN);                // the certified center, used for the vector
    mpfr_set_ui(pp, 0, MPFR_RNDN); mpfr_set_ui(pc, 1, MPFR_RNDN); mpfr_set_ui(bp, 0, MPFR_RNDN);
    mpz_set_ui(Vp, 0); trunc_fixed(Vc, pc, B, tmp);
    mpz_set_ui(Sr, 0); mpz_set_ui(Sv, 0); mpz_set_ui(Lp, 0); mpz_set_ui(Up, 0);

    for (long i = 0; i < n; i++) {
        if (i <= n - 2) {
            nu_frac(i + 2, p, q, num, den);
            mpz_set(mpq_numref(r), num); mpz_set(mpq_denref(r), den); mpq_canonicalize(r);
            mpfr_set_q(bi, r, MPFR_RNDN); mpfr_sqrt(bi, bi, MPFR_RNDN);          // b_i (floating)
            mpfr_mul(pn, muc, pc, MPFR_RNDN); mpfr_mul(t, bp, pp, MPFR_RNDN);
            mpfr_sub(pn, pn, t, MPFR_RNDN); mpfr_div(pn, pn, bi, MPFR_RNDN);       // p_{i+1}
            trunc_fixed(Vn, pn, B, tmp);
            mpz_mul_2exp(qq, mpq_numref(r), 2 * B);                                 // outward enclosure of b_i 2^B
            mpz_fdiv_qr(qq, s1, qq, mpq_denref(r));
            mpz_sqrt(Li, qq); mpz_mul(s2, Li, Li);
            if (mpz_cmp(s2, qq) == 0 && mpz_sgn(s1) == 0) mpz_set(Ui, Li); else mpz_add_ui(Ui, Li, 1);
        }
        mpz_mul(lo, M, Vc); mpz_neg(lo, lo); mpz_set(hi, lo);                      // -mu v_i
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

    mpq_clear(r);
    mpz_clears(num, den, qq, Li, Ui, Lp, Up, Vp, Vc, Vn, lo, hi, Sr, Sv, s1, s2, NULL);
    mpfr_clears(muc, pp, pc, pn, bp, bi, t, tmp, (mpfr_ptr)0);
}

// Bruns' inequality for Legendre zeros (a = 0), rigorous bounds with directed rounding:
// x_k in ( cos((2k+2)pi/(2n+1)), cos((2k+1)pi/(2n+1)) ), k = 0 largest.
static void bruns_bounds(long n, long k, mpfr_prec_t T, mpq_t lo, mpq_t hi) {
    mpfr_t ang, c; mpfr_init2(ang, T); mpfr_init2(c, T);
    mpfr_const_pi(ang, MPFR_RNDU); mpfr_mul_ui(ang, ang, 2 * k + 2, MPFR_RNDU); mpfr_div_ui(ang, ang, 2 * n + 1, MPFR_RNDU);
    mpfr_cos(c, ang, MPFR_RNDD); mpfr_get_q(lo, c);           // upper angle bound -> lower cos bound
    mpfr_const_pi(ang, MPFR_RNDD); mpfr_mul_ui(ang, ang, 2 * k + 1, MPFR_RNDD); mpfr_div_ui(ang, ang, 2 * n + 1, MPFR_RNDD);
    mpfr_cos(c, ang, MPFR_RNDU); mpfr_get_q(hi, c);           // lower angle bound -> upper cos bound
    mpfr_clears(ang, c, (mpfr_ptr)0);
}

// Rigorous number of eigenvalues of J_n above the rational s: the pivots of s I - J_n in outward-rounded
// interval arithmetic at precision P.  Returns -1 if a pivot interval contains 0 (undecided at this precision).
static long sturm_count(long n, const mpz_t p, const mpz_t q, const mpq_t s, mpfr_prec_t P) {
    mpfr_t sl, sh, dl, dh, nl, nh, tl, th; mpfr_inits2(P, sl, sh, dl, dh, nl, nh, tl, th, (mpfr_ptr)0);
    mpq_t r; mpq_init(r);
    mpfr_set_q(sl, s, MPFR_RNDD); mpfr_set_q(sh, s, MPFR_RNDU);
    mpfr_set(dl, sl, MPFR_RNDD); mpfr_set(dh, sh, MPFR_RNDU);                 // d_1 = s
    long neg = 0;
    for (long i = 1; ; i++) {
        if (mpfr_sgn(dl) <= 0 && mpfr_sgn(dh) >= 0) { neg = -1; break; }
        if (mpfr_sgn(dh) < 0) neg++;
        if (i == n) break;
        nu_q(i + 1, p, q, r); mpfr_set_q(nl, r, MPFR_RNDD); mpfr_set_q(nh, r, MPFR_RNDU);
        if (mpfr_sgn(dl) > 0) { mpfr_div(tl, nl, dh, MPFR_RNDD); mpfr_div(th, nh, dl, MPFR_RNDU); }   // nu / d, d > 0
        else                  { mpfr_div(tl, nh, dh, MPFR_RNDD); mpfr_div(th, nl, dl, MPFR_RNDU); }   // nu / d, d < 0
        mpfr_sub(dl, sl, th, MPFR_RNDD); mpfr_sub(dh, sh, tl, MPFR_RNDU);    // d_{i+1} = s - nu_{i+1} / d_i
    }
    mpq_clear(r); mpfr_clears(sl, sh, dl, dh, nl, nh, tl, th, (mpfr_ptr)0);
    return neg;
}

// Index check: exactly one eigenvalue, the l-th largest, lies in (c - w, c + w], w = 2 rho (retry: 3 rho, 2P).
// With the residual certificate (an eigenvalue within rho of c) this proves |lambda_l - c| <= rho.
static bool sturm_isolates(long n, const mpz_t p, const mpz_t q, long l, const mpq_t c, const mpq_t rho) {
    long bits = (long)mpz_sizeinbase(mpq_denref(rho), 2) - (long)mpz_sizeinbase(mpq_numref(rho), 2);
    mpq_t w, s; mpq_inits(w, s, NULL);
    bool ok = false;
    for (int attempt = 0; attempt < 2; attempt++) {
        mpfr_prec_t P = (mpfr_prec_t)(std::max(bits, 0L) + 64 + 4 * bitlen(n)) << attempt;
        mpq_set_ui(w, 2 + attempt, 1); mpq_mul(w, w, rho);
        mpq_add(s, c, w); long above_hi = sturm_count(n, p, q, s, P);
        mpq_sub(s, c, w); long above_lo = sturm_count(n, p, q, s, P);
        if (above_hi >= 0 && above_lo >= 0) { ok = (above_hi == l && above_lo == l + 1); break; }
    }
    mpq_clears(w, s, NULL);
    return ok;
}

// ---------------------------------------------------------------- roots and their decimal output
struct Root {                           // one positive zero: candidate x, certified center c and radius rho
    mpfr_t x; mpq_t c, rho;
    Root() { mpfr_init2(x, MPFR_PREC_MIN); mpq_inits(c, rho, NULL); }
    ~Root() { mpfr_clear(x); mpq_clears(c, rho, NULL); }
    Root(const Root&) = delete; Root& operator=(const Root&) = delete;
};

static void certify_root(long n, const mpz_t p, const mpz_t q, Root& r, unsigned long B) {
    mpz_t M; mpz_init(M);
    certify(n, p, q, r.x, B, M, r.rho);
    mpq_set_z(r.c, M); mpq_div_2exp(r.c, r.c, B);
    mpz_clear(M);
}

// floor(x 10^D + 1/2), pw = 10^D
static void round_scaled(mpz_t out, const mpq_t x, const mpz_t pw) {
    mpz_t t, d2; mpz_inits(t, d2, NULL);
    mpz_mul(t, mpq_numref(x), pw); mpz_mul_2exp(t, t, 1); mpz_add(t, t, mpq_denref(x));
    mpz_mul_2exp(d2, mpq_denref(x), 1); mpz_fdiv_q(out, t, d2);
    mpz_clears(t, d2, NULL);
}

// the whole enclosure [c - rho, c + rho] rounds to one decimal with D digits after the point
static bool digits_certified(const Root& r, const mpz_t pw) {
    mpq_t x; mpz_t lo, hi; mpq_init(x); mpz_inits(lo, hi, NULL);
    mpq_sub(x, r.c, r.rho); round_scaled(lo, x, pw);
    mpq_add(x, r.c, r.rho); round_scaled(hi, x, pw);
    bool ok = mpz_cmp(lo, hi) == 0;
    mpq_clear(x); mpz_clears(lo, hi, NULL);
    return ok;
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

// c rounded to D decimals (pw = 10^D) and a radius about that printed value: rho + |value - c|
static void printed(const Root& r, const mpz_t pw, long D, std::string& text, mpq_t radius) {
    mpz_t X; mpz_init(X); round_scaled(X, r.c, pw);
    text = fixed_string(X, D);
    mpq_set_z(radius, X); mpz_set(mpq_denref(radius), pw); mpq_canonicalize(radius);
    mpq_sub(radius, radius, r.c); mpq_abs(radius, radius); mpq_add(radius, radius, r.rho);
    mpz_clear(X);
}

// ---------------------------------------------------------------- command line
static bool get_long(const char* opt, const char* s, long lo, long hi, long* out) {
    errno = 0; char* end; long v = strtol(s, &end, 10);
    if (end != s && *end == 0 && errno == 0 && v >= lo && v <= hi) { *out = v; return true; }
    fprintf(stderr, "%s expects an integer in [%ld, %ld], got '%s'\n", opt, lo, hi, s);
    return false;
}

// a as an exact rational: integer, fraction P/Q or decimal (3, -1/2, 1.5, -.75); false if malformed or Q = 0
static bool parse_rational(const char* str, mpq_t a) {
    auto integer = [](std::string t, mpz_t z) {          // optional sign, then digits only
        if (!t.empty() && t[0] == '+') t.erase(0, 1);
        size_t i = (!t.empty() && t[0] == '-') ? 1 : 0;
        if (i >= t.size() || t.find_first_not_of("0123456789", i) != std::string::npos) return false;
        return mpz_set_str(z, t.c_str(), 10) == 0;
    };
    std::string s(str);
    size_t slash = s.find('/'), dot = s.find('.');
    if (slash != std::string::npos) {
        if (!integer(s.substr(0, slash), mpq_numref(a)) || !integer(s.substr(slash + 1), mpq_denref(a))) return false;
        if (mpz_sgn(mpq_denref(a)) == 0) return false;
    } else if (dot != std::string::npos) {
        std::string ip = s.substr(0, dot), fp = s.substr(dot + 1);
        if (fp.empty() || fp.find_first_not_of("0123456789") != std::string::npos) return false;
        if (ip.empty() || ip == "-" || ip == "+") ip += "0";
        if (!integer(ip + fp, mpq_numref(a))) return false;
        mpz_ui_pow_ui(mpq_denref(a), 10, (unsigned long)fp.size());
    } else {
        if (!integer(s, mpq_numref(a))) return false;
        mpz_set_ui(mpq_denref(a), 1);
    }
    mpq_canonicalize(a);
    return true;
}

static int usage(const char* prog) {
    fprintf(stderr, "usage: %s -n N [-a P/Q] [-d DIGITS] [-B BITS] [-k INDEX] [-q] [-o FILE]\n", prog);
    return 2;
}

// ---------------------------------------------------------------- main
static int run(int argc, char** argv) {
    long n = 100, k = -1, digits = 100, Bopt = 0; bool quiet = false; const char* outfile = NULL;
    const char* astr = "0";
    const long N_MAX = LONG_MAX / 4, D_MAX = 100000000, B_MAX = 400000000;   // keeps 2n+1, precisions, 2B in range
    for (int i = 1; i < argc; i++) {
        const char* opt = argv[i];
        if (!strcmp(opt, "-q")) { quiet = true; continue; }
        if (i + 1 >= argc) return usage(argv[0]);
        const char* val = argv[++i];
        if      (!strcmp(opt, "-n")) { if (!get_long(opt, val, 2, N_MAX, &n)) return 2; }
        else if (!strcmp(opt, "-a")) astr = val;
        else if (!strcmp(opt, "-d")) { if (!get_long(opt, val, 1, D_MAX, &digits)) return 2; }
        else if (!strcmp(opt, "-B")) { if (!get_long(opt, val, 1, B_MAX, &Bopt)) return 2; }
        else if (!strcmp(opt, "-k")) { if (!get_long(opt, val, 0, LONG_MAX, &k)) return 2; }
        else if (!strcmp(opt, "-o")) outfile = val;
        else return usage(argv[0]);
    }
    long m = n / 2;
    if (k >= m) { fprintf(stderr, "-k must be in [0, %ld)\n", m); return 2; }
    mpq_t aq; mpq_init(aq);
    if (!parse_rational(astr, aq) || mpq_cmp_si(aq, -1, 1) <= 0) {
        fprintf(stderr, "-a expects a number > -1 (integer, fraction P/Q or decimal), got '%s'\n", astr);
        mpq_clear(aq); return 2;
    }
    bool out_existed = false;
    if (outfile) {                                                   // fail now, not after the computation
        FILE* f = fopen(outfile, "r"); if (f) { out_existed = true; fclose(f); }
        f = fopen(outfile, "a");
        if (!f) { fprintf(stderr, "cannot write %s: %s\n", outfile, strerror(errno)); mpq_clear(aq); return 2; }
        fclose(f);
    }
    mpz_t p, q; mpz_init_set(p, mpq_numref(aq)); mpz_init_set(q, mpq_denref(aq));   // canonical, q > 0
    std::string acanon(mpz_sizeinbase(p, 10) + mpz_sizeinbase(q, 10) + 3, '\0');
    mpq_get_str(&acanon[0], 10, aq); acanon.resize(strlen(acanon.c_str()));
    double a = mpq_get_d(aq);
    mpq_clear(aq);
    int cheb = 0;
    if (mpz_cmp_ui(q, 2) == 0 && mpz_cmp_si(p, -1) == 0) cheb = -1;
    if (mpz_cmp_ui(q, 2) == 0 && mpz_cmp_si(p, 1) == 0) cheb = +1;

    mpfr_prec_t T = (mpfr_prec_t)std::ceil(digits * 3.3219280948873626) + 32;
    unsigned long B = Bopt > 0 ? (unsigned long)Bopt : (unsigned long)(T + 64);
    std::vector<long> idx;
    if (k >= 0) idx.push_back(k);
    else for (long l = 0; l < m; l++) idx.push_back(l);
    size_t cnt = idx.size();
    std::unique_ptr<Root[]> roots(new Root[cnt]); std::vector<int> steps(cnt, 0);

    auto t0 = Clock::now();
    {
        Newton N(n, T, p, q);
        std::unique_ptr<StartValues> sv; if (cheb == 0) sv.reset(new StartValues(n, p, q));
        for (size_t j = 0; j < cnt; j++) { mpfr_set_prec(roots[j].x, T); steps[j] = N.candidate(idx[j], a, cheb, sv.get(), roots[j].x); }
    }
    double t_newton = secs(t0);

    auto t1 = Clock::now();
    for (size_t j = 0; j < cnt; j++) certify_root(n, p, q, roots[j], B);
    double t_cert = secs(t1);

    // digits: raise the precision of roots whose enclosure does not fix the d-th decimal (not with a fixed -B)
    mpz_t pw, pw5; mpz_inits(pw, pw5, NULL); mpz_ui_pow_ui(pw, 10, digits); mpz_ui_pow_ui(pw5, 10, digits + 5);
    std::vector<size_t> bad;
    for (size_t j = 0; j < cnt; j++) if (!digits_certified(roots[j], pw)) bad.push_back(j);
    size_t raised = Bopt > 0 ? 0 : bad.size(); mpfr_prec_t Tr = T;
    for (int r = 0; r < 3 && Bopt == 0 && !bad.empty(); r++) {
        Tr += (mpfr_prec_t)64 << r;
        auto t2 = Clock::now();
        {
            Newton N(n, Tr, p, q);
            for (size_t j : bad) { mpfr_prec_round(roots[j].x, Tr, MPFR_RNDN); steps[j] += N.refine(roots[j].x); }
        }
        t_newton += secs(t2); t2 = Clock::now();
        std::vector<size_t> still;
        for (size_t j : bad) { certify_root(n, p, q, roots[j], (unsigned long)(Tr + 64)); if (!digits_certified(roots[j], pw)) still.push_back(j); }
        t_cert += secs(t2);
        bad.swap(still);
    }

    // completeness (all-roots mode): centers ascending, positive, disjoint; index (single-root mode)
    bool complete = false, index_ok = false, bruns = k >= 0 && cheb == 0 && mpz_sgn(p) == 0;
    mpq_t x, y; mpq_inits(x, y, NULL);
    if (k < 0) {
        complete = true;   // candidates are in decreasing order of the root (index 0 largest)
        for (size_t j = 0; j < cnt; j++) {
            mpq_sub(x, roots[j].c, roots[j].rho);                                      // center - rho
            if (mpq_sgn(x) <= 0) complete = false;
            if (j + 1 < cnt) {                                                         // next (smaller) root
                mpq_add(y, roots[j + 1].c, roots[j + 1].rho);                          // center' + rho'
                if (mpq_cmp(y, x) >= 0) complete = false;
            }
        }
    } else if (bruns) {                                                                // a = 0: Bruns isolation
        mpq_t lo, hi; mpq_inits(lo, hi, NULL); bruns_bounds(n, k, T, lo, hi);
        mpq_sub(x, roots[0].c, roots[0].rho); mpq_add(y, roots[0].c, roots[0].rho);
        index_ok = (mpq_cmp(x, lo) > 0) && (mpq_cmp(y, hi) < 0);
        mpq_clears(lo, hi, NULL);
    } else index_ok = sturm_isolates(n, p, q, k, roots[0].c, roots[0].rho);          // other a: Sturm counts
    bool digits_ok = bad.empty();
    bool ok = (k < 0 ? complete : index_ok) && digits_ok;
    const char* status = k < 0 ? (!complete ? "NOT_CERTIFIED" : !digits_ok ? "DIGITS_NOT_CERTIFIED" : "COMPLETE_ENCLOSURE")
                               : (!index_ok ? (bruns ? "BRUNS_FAILED" : "STURM_FAILED")
                                            : !digits_ok ? "DIGITS_NOT_CERTIFIED" : bruns ? "ISOLATED_BY_BRUNS" : "ISOLATED_BY_STURM");
    int rc = ok ? 0 : 1;

    // output: the printed value is c rounded to d decimals, the radius is about the printed value
    FILE* fo = NULL;
    if (outfile && ok && !(fo = fopen(outfile, "w"))) { fprintf(stderr, "cannot write %s: %s\n", outfile, strerror(errno)); rc = 2; }
    mpfr_t rf; mpfr_init2(rf, 64); mpq_t rad, rmax; mpq_inits(rad, rmax, NULL); std::string text;
    for (size_t j = 0; j < cnt; j++) {
        printed(roots[j], pw, digits, text, rad); if (mpq_cmp(rad, rmax) > 0) mpq_set(rmax, rad);
        mpfr_set_q(rf, rad, MPFR_RNDU);
        if (!quiet) mpfr_printf("root[%ld] = %s  radius <= %.2RUe\n", idx[j], text.c_str(), rf);
        if (fo) {
            printed(roots[j], pw5, digits + 5, text, rad); mpfr_set_q(rf, rad, MPFR_RNDU);
            mpfr_fprintf(fo, "%ld %s %.2RUe\n", idx[j], text.c_str(), rf);
        }
    }
    fflush(stdout);                                                  // keep diagnostics after the root lines
    if (fo) { bool err = ferror(fo) != 0; if (fclose(fo) != 0 || err) { fprintf(stderr, "error writing %s\n", outfile); rc = 2; } }
    else if (outfile && !ok) {
        if (!out_existed) remove(outfile);
        fprintf(stderr, "%s not written: the result is not certified\n", outfile);
    }
    for (size_t i = 0; i < bad.size() && i < 5; i++) {
        mpfr_set_q(rf, roots[bad[i]].rho, MPFR_RNDU);
        mpfr_fprintf(stderr, "root[%ld]: enclosure radius %.2RUe does not fix decimal %ld\n", idx[bad[i]], rf, digits);
    }
    if (bad.size() > 5) fprintf(stderr, "... and %lu more\n", (unsigned long)(bad.size() - 5));
    if (raised > 0 && !quiet) fprintf(stderr, "note: %lu root(s) needed more than %ld bits\n", (unsigned long)raised, (long)T);
    mpfr_set_q(rf, rmax, MPFR_RNDU);
    mpfr_printf("n=%ld a=%s digits=%ld bits=%ld B=%lu roots=%lu max_newton_steps=%d max_radius<=%.2RUe "
                "newton=%.2fs certificate=%.2fs %s\n", n, acanon.c_str(), digits, (long)T, B, (unsigned long)cnt,
                *std::max_element(steps.begin(), steps.end()), rf, t_newton, t_cert, status);
    mpq_clears(x, y, rad, rmax, NULL); mpfr_clear(rf); mpz_clears(pw, pw5, p, q, NULL);
    return rc;
}

int main(int argc, char** argv) {
    try { return run(argc, argv); }
    catch (const std::bad_alloc&) { fprintf(stderr, "out of memory\n"); return 2; }
}
