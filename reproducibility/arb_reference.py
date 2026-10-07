"""Independent Arb reference checker for JacobiRoots output.

Checks the claims a JacobiRoots run makes on stdout (nodes correctly rounded to d decimals, weights correctly
rounded to d significant digits, radii that bound the errors, the summary fields), with the strength the printed
status asserts, against a computation that shares nothing with the program:

* normalisation: the standard (DLMF 18.9.1-18.9.2) P_n^{(a,b)}, not the program's monic Jacobi matrix;
* arithmetic: Arb ball arithmetic through python-flint, not MPFR/GMP;
* zeros: Sturm counts from the signs of the ratios r_k = P_k / P_{k-1} at exact dyadic points (the ratio
  recurrence; the value recurrence loses ~0.4 bits per step in ball arithmetic);
* weights: Szego's derivative formula w = K_n / ((1 - x^2) P_n'(x)^2) with P_n' = (n+a+b+1)/2 P_{n-1}^{(a+1,b+1)},
  the latter a product of ratio balls; K_n from Arb's lgamma (the program uses a node product or an eigenvector
  formula and MPFR's lnGamma or a closed form for mu_0);
* moments: mu_m from Arb's gamma_fmpq, compared with sum_l W_l X_l^m over balls built from the printed values;
* Legendre (a = b = 0): additionally Arb's own arb.legendre_p_root (Johansson-Mezzarobba).

Soundness: printed decimals are parsed to exact rationals, Arb balls are converted to exact rational endpoints, a
zero is located by exact Sturm counts V(lo) = l + 1, V(hi) = l at exact dyadic points lo < hi (Newton's method only
finds the points), and every comparison with a printed value is exact.  A claim is accepted only if it is proved;
it is rejected only if it is proved false; anything else is reported as undecided (and the run does not pass).

Precision: eps = 2^-E with E = ceil(3.33 (d + 30)) (more when the weight is checked, see start_bits), working
precision E + 16 + guard bits.  The guard covers the polynomial growth of the ratio-recurrence radii and a measured
property of Arb's ball division: it bounds the quotient's radius with a relative slack of about 2^-16 (2.4e-5 bits
per division), which compounds over the n steps (~240 bits at n = 10^7).  At these sizes the cost of an evaluation
is dominated by Python overhead (~2 us per step), not by the precision.

Usage, from the worktree root (needs python-flint):
    python -m reproducibility.arb_reference --exe EXE -- -n 1000 -a 1/3 -b -1/4 -d 100 -w
    python -m reproducibility.arb_reference --stdout out.txt --stderr err.txt --args "-n 1000 -d 100 -w" --exit-code 0
(without --exit-code the status/exit-code claim stays undecided, so a saved run does not pass)
API: check_run(args_list, stdout, stderr, exit_code, full_limit=1000, sample_seed=12345) -> dict.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import shlex
import subprocess
import sys
import time
from contextlib import contextmanager

try:
    from flint import arb, ctx, fmpq
    import flint as _flint
    HAVE_FLINT = True
    FLINT_VERSION = getattr(_flint, '__version__', '?')
except ImportError:  # pragma: no cover - the CLI reports it, the unit tests skip
    arb = ctx = fmpq = None
    HAVE_FLINT = False
    FLINT_VERSION = None

if hasattr(sys, 'set_int_max_str_digits'):      # printed values can have 10^4 and more digits
    sys.set_int_max_str_digits(0)

CERTIFIED = ('COMPLETE_ENCLOSURE', 'ISOLATED_BY_STURM', 'ISOLATED_BY_BRUNS')
PARTIAL = ('DIGITS_NOT_CERTIFIED', 'WEIGHTS_NOT_CERTIFIED')
WEAK = ('NOT_CERTIFIED', 'STURM_FAILED', 'BRUNS_AND_STURM_FAILED')   # each interval contains SOME zero
STATUSES = CERTIFIED + PARTIAL + WEAK
ALL_ROOTS_STATUSES = ('COMPLETE_ENCLOSURE', 'NOT_CERTIFIED') + PARTIAL
K_STATUSES = ('ISOLATED_BY_STURM', 'ISOLATED_BY_BRUNS', 'STURM_FAILED', 'BRUNS_AND_STURM_FAILED') + PARTIAL

EXACT_N_MAX = 2000        # exact rational evaluation of P_n (tie / boundary decisions) only up to this degree
GRID_BITS = 16            # proof points lie on the dyadic grid 2^-(E + GRID_BITS); eps = 2^-E
WEIGHT_EXTRA_DIGITS = 10  # first weight enclosure: relative radius < 10^-(d + 10)
MAX_WEIGHT_ROUNDS = 6     # refinements of a weight enclosure before it is reported undecided
MAX_COUNT_RAISES = 4      # precision x1.5 this many times when a ratio ball contains 0
LOG10_2 = 0.30102999566398120


# ================================================================== exact parsing and rounding (no flint numerics)
_INT_RE = re.compile(r'[+-]?[0-9]+')
_DIGITS_RE = re.compile(r'[0-9]*')
_FIXED_RE = re.compile(r'([+-]?)([0-9]+)\.([0-9]+)')
_SCI_RE = re.compile(r'([+-]?)([0-9])(?:\.([0-9]+))?[eE]([+-]?[0-9]+)')


def parse_param(text):
    """An -a/-b argument as an exact fmpq: an integer, P/Q, or a finite decimal ('-0.99', '.75', '2.')."""
    s = str(text)
    if '/' in s:
        num, den = s.split('/', 1)
        if not _INT_RE.fullmatch(num) or not _INT_RE.fullmatch(den) or int(den) == 0:
            raise ValueError('cannot read the parameter %r' % s)
        return fmpq(int(num), int(den))
    if '.' in s:
        ip, fp = s.split('.', 1)
        no_int = ip in ('', '-', '+')
        if (no_int and fp == '') or not _DIGITS_RE.fullmatch(fp):
            raise ValueError('cannot read the parameter %r' % s)
        if no_int:
            ip += '0'
        if not _INT_RE.fullmatch(ip + fp):
            raise ValueError('cannot read the parameter %r' % s)
        return fmpq(int(ip + fp), 10 ** len(fp))
    if not _INT_RE.fullmatch(s):
        raise ValueError('cannot read the parameter %r' % s)
    return fmpq(int(s))


def pow10(e):
    """10^e as an exact fmpq (e may be negative)."""
    return fmpq(10 ** e) if e >= 0 else fmpq(1, 10 ** (-e))


def parse_fixed(text):
    """'-0.8666' -> (N, places): the exact value is N / 10^places."""
    m = _FIXED_RE.fullmatch(text)
    if not m:
        raise ValueError('not a fixed-point decimal: %r' % text)
    sign, ip, fp = m.groups()
    N = int(ip + fp)
    return (-N if sign == '-' else N), len(fp)


def parse_sci(text):
    """'1.428571429e+01' -> (M, e, digits): value M * 10^(e - digits + 1), M has `digits` digits (sign in M)."""
    m = _SCI_RE.fullmatch(text)
    if not m:
        raise ValueError('not a scientific decimal: %r' % text)
    sign, lead, frac, exp = m.groups()
    frac = frac or ''
    M = int(lead + frac)
    return (-M if sign == '-' else M), int(exp), 1 + len(frac)


def sci_value(M, e, digits):
    return fmpq(M) * pow10(e - digits + 1)


def parse_decimal(text):
    """Any printed decimal (integer, fixed or scientific) as an exact fmpq; never via float."""
    t = text.strip()
    if _SCI_RE.fullmatch(t):
        return sci_value(*parse_sci(t))
    if _FIXED_RE.fullmatch(t):
        N, places = parse_fixed(t)
        return fmpq(N, 10 ** places)
    if _INT_RE.fullmatch(t):
        return fmpq(int(t))
    raise ValueError('not a decimal number: %r' % text)


def round_fixed(q, d):
    """N with R_d(q) = N / 10^d = sgn(q) floor(|q| 10^d + 1/2) / 10^d (ties away from zero)."""
    p, r = int(q.p), int(q.q)
    N = (2 * abs(p) * 10 ** d + r) // (2 * r)
    return -N if p < 0 else N


def fixed_boundary(Nlo, Nhi, d):
    """The rounding boundary between consecutive R_d values Nlo < Nhi (Nhi = Nlo + 1)."""
    return fmpq(2 * Nlo + 1, 2 * 10 ** d) if Nlo >= 0 else fmpq(2 * Nhi - 1, 2 * 10 ** d)


def _cmp_pow10(p, r, e):
    """sign(p/r - 10^e) for positive integers p, r."""
    a, b = (p, r * 10 ** e) if e >= 0 else (p * 10 ** (-e), r)
    return (a > b) - (a < b)


def floor_log10(q):
    """floor(log10 q) for a positive fmpq, exactly."""
    p, r = int(q.p), int(q.q)
    if p <= 0:
        raise ValueError('floor_log10 needs a positive number')
    e = int(math.floor((p.bit_length() - r.bit_length()) * LOG10_2))
    while _cmp_pow10(p, r, e) < 0:
        e -= 1
    while _cmp_pow10(p, r, e + 1) >= 0:
        e += 1
    return e


def round_sig(q, d):
    """(M, e): q > 0 correctly rounded to d significant digits, ties away from zero, value M 10^(e-d+1),
    10^(d-1) <= M < 10^d (a carry 9.99.. -> 10.0 renormalises the exponent)."""
    p, r = int(q.p), int(q.q)
    e = floor_log10(q)
    sh = d - 1 - e
    num, den = (p * 10 ** sh, r) if sh >= 0 else (p, r * 10 ** (-sh))
    M = (2 * num + den) // (2 * den)
    if M == 10 ** d:
        M //= 10
        e += 1
    return M, e


def sig_boundary(M, e, d):
    """The rounding boundary just above the d-digit value M 10^(e-d+1): (M + 1/2) 10^(e-d+1)."""
    return fmpq(2 * M + 1, 2) * pow10(e - d + 1)


def prev_printed(text):
    """For a printed radius m.mm..e+-yy (rounded up), the next smaller value with the same number of digits:
    the exact radius it rounds up exceeds this value (0 for a zero radius)."""
    M, e, digits = parse_sci(text)
    if M == 0:
        return fmpq(0)
    if M > 10 ** (digits - 1):
        return sci_value(M - 1, e, digits)
    return sci_value(10 ** digits - 1, e - 1, digits)


# ================================================================== Arb helpers
@contextmanager
def _prec(bits):
    old = ctx.prec
    ctx.prec = max(int(bits), 32)
    try:
        yield
    finally:
        ctx.prec = old


def _exact_fmpq(a):
    m, e = a.man_exp()
    m, e = int(m), int(e)
    return fmpq(m << e) if e >= 0 else fmpq(m, 1 << (-e))


def arb_bounds(a):
    """Exact rational endpoints (lo, hi) = (m - r, m + r) of a finite Arb ball [m +/- r].  (arb.lower()/upper() would
    round the endpoints outward to the working precision.)"""
    if not a.is_finite():
        raise ValueError('ball is not finite')
    m, r = _exact_fmpq(a.mid()), _exact_fmpq(a.rad())
    return m - r, m + r


def ball(lo, hi=None):
    """An Arb ball containing the exact rational interval [lo, hi] (at the current precision)."""
    if hi is None or hi == lo:
        return arb(lo)
    return arb(lo).union(arb(hi))


def _log2_ratio(p, q):
    """About log2(p / q) for positive fmpq p, q (an integer, within +-2)."""
    return (int(p.p).bit_length() - int(p.q).bit_length()) - (int(q.p).bit_length() - int(q.q).bit_length())


def _log2_abs(a):
    """About log2 |a| for a nonzero exact arb."""
    m, e = a.man_exp()
    return int(m).bit_length() + int(e)


# ================================================================== the Jacobi family (DLMF normalisation)
class Family:
    """P_k^{(a,b)} in the standard normalisation (DLMF 18.9.1, 18.9.2), with a = A/Q, b = B/Q (Q > 0).

    With S = 2kQ + A + B the three-term recurrence, multiplied by Q^3, has integer coefficients (k >= 1):
        D_k P_{k+1} = (alpha_k x + beta_k) P_k - gamma_k P_{k-1},
        alpha_k = (S+Q)(S+2Q)S,  beta_k = (S+Q)(A^2-B^2),  gamma_k = 2(kQ+A)(kQ+B)(S+2Q),  D_k = 2(k+1)((k+1)Q+A+B)SQ,
    and P_0 = 1, P_1 = ((A+B+2Q)x + (A-B)) / (2Q) explicitly (the general step has 0/0 at a+b = 0 or -1 for k = 0).
    For a, b > -1 and k >= 1: alpha_k, gamma_k, D_k > 0, so P_0..P_n is a Sturm sequence.  The scaled ratios
    t_k = D_{k-1} P_k / P_{k-1} (D_0 = 2Q) satisfy t_1 = (A+B+2Q)x + (A-B) and
        t_{k+1} = alpha_k x + beta_k - c_k / t_k,      c_k = gamma_k D_{k-1} > 0,
    and sign(t_k) = sign(P_k / P_{k-1}).
    """

    def __init__(self, a, b):
        a, b = fmpq(a), fmpq(b)
        qa, qb = int(a.q), int(b.q)
        Q = qa * qb // math.gcd(qa, qb)
        self.a, self.b = a, b
        self.Q = Q
        self.A = int(a.p) * (Q // qa)
        self.B = int(b.p) * (Q // qb)
        self.a1 = self.A + self.B + 2 * Q
        self.b1 = self.A - self.B

    def raw(self, k):
        """(alpha_k, beta_k, gamma_k, D_k) for k >= 1."""
        A, B, Q = self.A, self.B, self.Q
        kQ = k * Q
        S = 2 * kQ + A + B
        return ((S + Q) * (S + 2 * Q) * S, (S + Q) * (A * A - B * B), 2 * (kQ + A) * (kQ + B) * (S + 2 * Q),
                2 * (k + 1) * (kQ + Q + A + B) * S * Q)

    def steps(self, k0, k1):
        """Lists (alpha_k, beta_k, c_k, D_k) for k0 <= k < k1 (k0 >= 1), as Python integers."""
        A, B, Q = self.A, self.B, self.Q
        ApB, AB2, Q2 = A + B, A * A - B * B, 2 * Q
        al, be, cc, dd = [], [], [], []
        for k in range(k0, k1):
            kQ = k * Q
            S = 2 * kQ + ApB
            S1 = S + Q
            S2 = S1 + Q
            Dprev = Q2 if k == 1 else 2 * k * (kQ + ApB) * (S - Q2) * Q
            al.append(S1 * S2 * S)
            be.append(S1 * AB2)
            cc.append(2 * (kQ + A) * (kQ + B) * S2 * Dprev)
            dd.append(2 * (k + 1) * (kQ + Q + ApB) * S * Q)
        return al, be, cc, dd


class Steps:
    """The recurrence coefficients for the ratios r_1..r_m of a family, produced in chunks (n can be 10^7: nothing
    O(n) is kept unless m is small, in which case they are cached as exact Arb numbers for repeated evaluations)."""
    CHUNK = 1 << 14
    CACHE_STEPS = 1 << 15

    def __init__(self, fam, m):
        self.fam, self.m = fam, m
        self.a1, self.b1, self.D0 = fam.a1, fam.b1, 2 * fam.Q
        self._cache = None
        if m - 1 <= self.CACHE_STEPS:
            al, be, cc, dd = fam.steps(1, m)
            self._cache = [([arb(v) for v in al], [arb(v) for v in be], [arb(v) for v in cc],
                            [arb(v) for v in dd])]

    def chunks(self):
        if self._cache is not None:
            return self._cache
        return self._generate()

    def _generate(self):
        for k0 in range(1, self.m, self.CHUNK):
            yield self.fam.steps(k0, min(k0 + self.CHUNK, self.m))


def sturm_count(steps, x):
    """V(x) = the number of sign changes in P_0(x), ..., P_m(x) = the number of zeros of P_m greater than x, valid
    for every point of the ball x; None if undecided at this precision.

    Normally V = #{k : r_k(x) < 0} from the ratio recurrence.  Where a ratio ball t_k contains 0 (x at or near a
    zero of an intermediate P_k), the pair (P_{k-1}, P_k, P_{k+1}) is counted as one sign change instead, which is
    exact as soon as P_{k+1}/P_{k-1} < 0 on the ball (in scaled form w = (alpha_k x + beta_k) t_k - c_k < 0; at a
    zero of P_k the recurrence gives exactly this), and the recurrence continues with s = 1/t_{k+1} = t_k / w, so
    no ball containing 0 is ever divided by.  P_m(x) != 0 on the ball whenever a count is returned."""
    if steps.m == 0:               # P_0 = 1: no sign change (the loop below starts from r_1)
        return 0
    zero = arb(0)
    t = x * steps.a1 + steps.b1
    s = None                       # not None: the signs of r_k (and r_{k-1}) are counted and s = 1/t_k
    V = 0
    for al, be, cc, _ in steps.chunks():
        for A_, B_, C_ in zip(al, be, cc):
            if s is not None:
                t = x * A_ + B_ - C_ * s
                s = None
                continue
            if t < zero:
                V += 1
            elif not t > zero:
                w = (x * A_ + B_) * t - C_
                if not w < zero:
                    return None
                V += 1
                s = t / w
                continue
            t = x * A_ + B_ - C_ / t
    if s is None:
        if t < zero:
            V += 1
        elif not t > zero:
            return None
    return V


def log_derivative(steps, x):
    """P_m'(x)/P_m(x) = sum_k r_k'/r_k = sum_k t_k'/t_k, with t_{k+1}' = alpha_k + c_k t_k'/t_k^2 (for Newton only)."""
    if steps.m == 0:               # P_0 = 1
        return arb(0)
    t = x * steps.a1 + steps.b1
    u = steps.a1 / t
    s = u
    for al, be, cc, _ in steps.chunks():
        for A_, B_, C_ in zip(al, be, cc):
            q = C_ / t
            t = x * A_ + B_ - q
            u = (A_ + q * u) / t
            s += u
    return s


def ratio_product(steps, x):
    """P_m(x) = prod_{k=1..m} r_k(x) = prod t_k / prod D_{k-1}, as a product of ratio balls (never the value
    recurrence over many steps: its ball radii grow exponentially).  Where a ratio ball t_k contains 0 (a zero of
    an intermediate P_k, e.g. Chebyshev zeros shared by U_k), the scaled values are advanced over the pair instead:
    prod_{k+1} = prod_{k-1} w with w = (alpha_k x + beta_k) t_k - c_k, and s = 1/t_{k+1} = t_k / w."""
    if steps.m == 0:               # P_0 = 1 (the loop below starts from t_1 = D_0 P_1: it would return P_1)
        return arb(1)
    zero = arb(0)
    t = x * steps.a1 + steps.b1
    prev, prod = arb(1), t         # prod_{k-1}, prod_k = t_1 ... t_k
    s = None
    dprod = arb(steps.D0)
    for al, be, cc, dd in steps.chunks():
        for A_, B_, C_, D_ in zip(al, be, cc, dd):
            if s is not None:
                t = x * A_ + B_ - C_ * s
                s = None
                prev, prod = prod, prod * t
            elif t > zero or t < zero:
                t = x * A_ + B_ - C_ / t
                prev, prod = prod, prod * t
            else:
                w = (x * A_ + B_) * t - C_
                if not (w > zero or w < zero):
                    return arb('nan')
                s = t / w
                prev, prod = prod, prev * w
            dprod = dprod * D_
    return prod / dprod


def exact_value(fam, n, x):
    """P_n(x) for an exact rational x, exactly (DLMF recurrence in fmpq arithmetic; for moderate n only)."""
    x = fmpq(x)
    p0, p1 = fmpq(1), (fam.a1 * x + fam.b1) / (2 * fam.Q)
    if n == 0:
        return p0
    for k in range(1, n):
        al, be, ga, D = fam.raw(k)
        p0, p1 = p1, ((al * x + be) * p1 - ga * p0) / D
    return p1


def mu0_ball(a, b):
    """mu_0 = int_{-1}^{1} (1-x)^a (1+x)^b dx = 2^(a+b+1) G(a+1) G(b+1) / G(a+b+2), Arb at the current precision."""
    return ((arb(a + b + 1) * arb(2).log()).exp() * arb.gamma_fmpq(a + 1) * arb.gamma_fmpq(b + 1)
            / arb.gamma_fmpq(a + b + 2))


def moment_factor(a, b, m):
    """mu_m / mu_0 exactly: sum_j C(m,j) 2^j (-1)^(m-j) B(b+j+1, a+1) / B(b+1, a+1)."""
    total = fmpq(0)
    for j in range(m + 1):
        ratio = fmpq(1)
        for i in range(j):
            ratio *= (b + 1 + i) / (a + b + 2 + i)
        total += math.comb(m, j) * 2 ** j * (-1) ** (m - j) * ratio
    return total


class _Fail(Exception):
    def __init__(self, kind, detail):
        super().__init__(detail)
        self.kind, self.detail = kind, detail


class _Undecided(Exception):
    pass


class _Loc:
    """Zero l proven to lie in the open interval (lo, hi); x is the exact Arb point found by Newton."""
    __slots__ = ('lo', 'hi', 'x', 'E', 'P')

    def __init__(self, lo, hi, x, E, P):
        self.lo, self.hi, self.x, self.E, self.P = lo, hi, x, E, P


# ================================================================== the numerical core for one (n, a, b)
class Reference:
    """Independent evaluations for P_n^{(a,b)}: Sturm counts, zero location proofs, Gauss-Jacobi weight balls."""

    def __init__(self, n, a, b):
        self.n, self.a, self.b = int(n), fmpq(a), fmpq(b)
        self.symmetric = self.a == self.b
        self.fam = Family(self.a, self.b)
        self.fam1 = Family(self.a + 1, self.b + 1)
        self._steps = None
        self._steps1 = None
        # guard bits: the ratio recurrence's radii grow polynomially in n, and Arb's division bounds its radius
        # with a relative slack of about 2^-16 (measured: 2.4e-5 bits per division), which compounds over the
        # steps (2 divisions per step in the Newton recurrence): +6e-5 n bits (n = 10^7: +600 bits; the cost of
        # the evaluations hardly depends on the precision at these sizes)
        self.guard = 32 + 2 * self.n.bit_length() + math.ceil(6e-5 * self.n)
        self.max_prec = 0
        self.notes = []
        self._kn = {}

    @property
    def steps(self):
        if self._steps is None:
            self._steps = Steps(self.fam, self.n)
        return self._steps

    @property
    def steps1(self):
        if self._steps1 is None:
            self._steps1 = Steps(self.fam1, self.n - 1)
        return self._steps1

    def prec_for(self, E):
        return E + GRID_BITS + self.guard

    def _use(self, P):
        self.max_prec = max(self.max_prec, int(P))

    # ---------------------------------------------------------------- counts
    def count(self, q, P):
        """V at the exact rational q (as a ball containing it, so V holds for q itself), raising the precision
        while a ratio ball contains 0; None if still undecided."""
        for _ in range(MAX_COUNT_RAISES + 1):
            self._use(P)
            with _prec(P):
                V = sturm_count(self.steps, arb(fmpq(q)))
            if V is not None:
                return V
            P = P * 3 // 2
        return None

    def side(self, l, q, loc):
        """sign(z_l - q) for an exact rational q inside (loc.lo, loc.hi), which holds the single zero z_l:
        +1, -1, 0 (q is the zero), or None (undecided)."""
        V = self.count(q, loc.P)
        if V is not None:
            return 1 if V >= l + 1 else -1
        if self.n <= EXACT_N_MAX:
            val = exact_value(self.fam, self.n, q)
            if val == 0:
                return 0
            hi_positive = (l % 2 == 0)              # sign P_n(hi) = (-1)^V(hi), V(hi) = l
            return -1 if (val > 0) == hi_positive else 1
        return None

    # ---------------------------------------------------------------- Newton (finds points only)
    def newton(self, x, E, P, strict=False, max_iter=40):
        lg = 2 * self.n.bit_length() + 8
        tol = E + 12
        prev = None
        self._use(P)
        with _prec(P):
            for _ in range(max_iter):
                h = 1 / log_derivative(self.steps, x)
                if not h.is_finite():                      # x hits a zero of some P_k: step off it
                    x = (x + arb((1, -(E + GRID_BITS)))).mid()
                    continue
                h = h.mid()
                if h.is_zero():
                    break
                x = (x - h).mid()
                lh = _log2_abs(h)
                if lh < 16 - P:
                    break
                if not strict and 2 * lh + lg < -tol:      # quadratic convergence: next error << 2^-E
                    break
                if prev is not None and lh < -(tol // 2) and lh > prev - 2:
                    break                                  # fine steps no longer shrinking: the noise level
                prev = lh
        return x

    @staticmethod
    def _grid(x, E, widen=0):
        m, e = x.man_exp()
        m, e = int(m), int(e)
        sh = e + E + GRID_BITS
        M = m << sh if sh >= 0 else (m + (1 << (-sh - 1))) >> (-sh)
        den = 1 << (E + GRID_BITS)
        step = (1 << GRID_BITS) + widen
        return fmpq(M - step, den), fmpq(M + step, den)

    def locate(self, l, x0, E, u=None, v=None):
        """Prove that zero l (l zeros above it) lies in (lo, hi) with V(lo) = l+1 and V(hi) = l, lo and hi exact
        dyadics about 2^-E from the Newton point; falls back to bisection inside the printed interval [u, v]."""
        P = self.prec_for(E)
        x = self.newton(x0, E, P)
        for attempt in range(3):
            for widen in (0, 3, 17):          # a point on a zero of some P_k: perturb it (a different eps)
                lo, hi = self._grid(x, E, widen)
                Vlo, Vhi = self.count(lo, P), self.count(hi, P)
                if Vlo is not None and Vhi is not None:
                    if widen:
                        self.notes.append('zero %d: Sturm points perturbed (eps + %d 2^-%d)' % (l, widen,
                                                                                            E + GRID_BITS))
                    break
            if Vlo == l + 1 and Vhi == l:
                return _Loc(lo, hi, x, E, P)
            x = self.newton(x, E, P, strict=True)
        if u is None:
            raise _Undecided('zero %d: Newton did not lead to a Sturm-isolating interval' % l)
        self.notes.append('zero %d: located by bisection in the printed interval' % l)
        return self._bracket(l, u, v, E)

    def _bracket(self, l, u, v, E):
        P = self.prec_for(E)
        Vu, Vv = self.count(u, P), self.count(v, P)
        if Vu is None or Vv is None:
            raise _Undecided('zero %d: Sturm counts at the printed interval ends undecided' % l)
        if Vu <= l:
            raise _Fail('node-index', 'zero %d lies below the printed interval: V(x-r) = %d' % (l, Vu))
        if Vv >= l + 1:
            raise _Fail('node-index', 'zero %d lies above the printed interval: V(x+r) = %d' % (l, Vv))
        a_, b_, Va, Vb = fmpq(u), fmpq(v), Vu, Vv
        x = None
        with _prec(P):
            for _ in range(4 * E + 400):
                mid = arb((a_ + b_) / 2).mid()
                if Va == l + 1 and Vb == l:
                    if x is None:
                        x = mid
                    else:
                        h = (1 / log_derivative(self.steps, x))
                        xn = (x - h.mid()).mid() if h.is_finite() else mid
                        xq = _exact_fmpq(xn)
                        x = xn if a_ < xq < b_ else mid
                else:
                    x = mid
                lo, hi = self._grid(x, E)
                Vlo, Vhi = self.count(lo, P), self.count(hi, P)
                if Vlo == l + 1 and Vhi == l:
                    return _Loc(lo, hi, x, E, P)
                for p, Vp in ((lo, Vlo), (hi, Vhi)):
                    if Vp is None:
                        continue
                    if Vp >= l + 1 and p > a_:
                        a_, Va = p, Vp
                    elif Vp <= l and p < b_:
                        b_, Vb = p, Vp
                if b_ - a_ < fmpq(1, 1 << (E + GRID_BITS - 2)):
                    break
        raise _Undecided('zero %d: bisection did not isolate it' % l)

    # ---------------------------------------------------------------- weights
    def Kn(self, P):
        """K_n = 2^(a+b+1) G(n+a+1) G(n+b+1) / (G(n+a+b+1) G(n+1)) from Arb lgamma at exact rational arguments,
        combined in log space."""
        if P not in self._kn:
            n, a, b = self.n, self.a, self.b
            Pk = P + 2 * n.bit_length() + 32
            self._use(Pk)
            with _prec(Pk):
                L = (arb(a + b + 1) * arb(2).log() + arb(n + a + 1).lgamma() + arb(n + b + 1).lgamma()
                     - arb(n + a + b + 1).lgamma() - arb(fmpq(n + 1)).lgamma())
                self._kn[P] = L.exp()
        return self._kn[P]

    def weight(self, X, P):
        """Gauss-Jacobi weight ball w(X) = K_n / ((1-X)(1+X) P_n'(X)^2), P_n' = (n+a+b+1)/2 P_{n-1}^{(a+1,b+1)}."""
        self._use(P)
        Kn = self.Kn(P)
        with _prec(P):
            p = arb(self.n + self.a + self.b + 1) / 2 * ratio_product(self.steps1, X)
            return Kn / ((1 - X) * (1 + X) * (p * p))

    def centre_weight(self, P):
        """The weight of the exact zero 0 (a = b, odd n): P_{n-1}^{(a+1,a+1)}(0) from the two-step recurrence
        P_{k+1}(0) = -gamma_k / D_k P_{k-1}(0) (beta_k = 0), a product of exact rationals."""
        if not (self.symmetric and self.n % 2 == 1):
            raise ValueError('centre weight needs a = b and odd n')
        self._use(P + 32)
        Kn = self.Kn(P)
        with _prec(P + 32):
            num, den = arb(1), arb(1)
            for k in range(1, self.n - 1, 2):
                _, _, ga, D = self.fam1.raw(k)
                num, den = num * ga, den * D
            p = arb(self.n + self.a + self.b + 1) / 2 * num / den
            return Kn / (p * p)


# ================================================================== output parsing
_ROOT_RE = re.compile(r'root\[(\d+)\] = (\S+)  radius <= (\S+)')
_WEIGHT_RE = re.compile(r'weight\[(\d+)\] = (\S+)(?:  radius <= (\S+))?')
_NODE_NAMED_RE = re.compile(r'root\[(\d+)\]: the certified enclosure .* does not fix decimal \d+.*')
_WEIGHT_NAMED_RE = re.compile(r'weight\[(\d+)\]: (?:the certified enclosure .* does not fix significant digit \d+|'
                              r'no enclosure .*)')
_MORE_RE = re.compile(r'\.\.\. and (\d+) more')


class _Item:
    """One printed root line (print position, index l, texts, exact values) and its weight line, if any."""
    __slots__ = ('pos', 'l', 'xtext', 'rtext', 'wtext', 'rhotext', 'N', 'x', 'r', 'wM', 'we', 'w', 'rho', 'centre')

    def __init__(self, pos, l, xtext, rtext):
        self.pos, self.l, self.xtext, self.rtext = pos, l, xtext, rtext
        self.wtext = self.rhotext = None
        self.N = self.x = self.r = self.wM = self.we = self.w = self.rho = None
        self.centre = False


def parse_program_args(args_list):
    """The JacobiRoots options as the program reads them (defaults n = 100, d = 100, a = 0, b = a)."""
    opts = {'-n': '100', '-a': '0', '-b': None, '-d': '100', '-B': None, '-k': None, '-o': None}
    quiet = want_w = False
    i = 0
    args = list(args_list)
    while i < len(args):
        opt = args[i]
        if opt == '-q':
            quiet = True
        elif opt == '-w':
            want_w = True
        elif opt in opts and i + 1 < len(args):
            opts[opt] = args[i + 1]
            i += 1
        else:
            raise ValueError('unknown or incomplete program option %r' % opt)
        i += 1
    n, d = int(opts['-n']), int(opts['-d'])
    a = parse_param(opts['-a'])
    b = parse_param(opts['-b']) if opts['-b'] is not None else a
    k = int(opts['-k']) if opts['-k'] is not None else None
    # the program's own limits (it exits 2 otherwise); a, b > -1 also makes P_0..P_n a Sturm sequence
    if n < 2:
        raise ValueError('-n %d: the program requires n >= 2' % n)
    if d < 1:
        raise ValueError('-d %d: the program requires d >= 1' % d)
    if a <= -1 or b <= -1:
        raise ValueError('-a/-b must be > -1 (got a = %s, b = %s)' % (a, b))
    if k is not None and k < 0:
        raise ValueError('-k %d: the index must be >= 0' % k)
    return dict(n=n, d=d, a=a, b=b, k=k, want_w=want_w, quiet=quiet, B=opts['-B'], b_given=opts['-b'] is not None)


def parse_summary(line):
    toks = line.split()
    fields = {}
    for t in toks[:-1]:
        if '<=' in t:
            key, val = t.split('<=', 1)
        elif '=' in t:
            key, val = t.split('=', 1)
        else:
            raise ValueError('unexpected summary token %r' % t)
        fields[key] = val
    return fields, toks[-1]


def _fmt(q, digits=6):
    """A short float-like rendering of an fmpq for messages."""
    try:
        return '%.*e' % (digits, float(q))
    except (OverflowError, ValueError):
        return str(q)


def _ratio_float(num, den):
    """float(num/den) for fmpq (with huge exponents handled)."""
    if den == 0:
        return float('inf') if num != 0 else 0.0
    q = num / den
    try:
        return float(q)
    except OverflowError:
        return float('inf')


# ================================================================== the checker
class _Run:
    def __init__(self, args_list, stdout, stderr, exit_code, full_limit, sample_seed):
        self.args_list, self.stdout, self.stderr, self.exit_code = list(args_list), stdout or '', stderr or '', \
            exit_code
        self.full_limit, self.seed = full_limit, sample_seed
        self.res = {
            'passed': False, 'status': None, 'mode': None, 'checked_nodes': [], 'checked_weights': [],
            'node_index_proofs': 0, 'rounding_checks': 0, 'radius_checks': 0, 'moment_checks': [],
            'legendre_arb_checks': 0, 'max_node_error_over_radius': None, 'max_weight_error_over_radius': None,
            'failures': [], 'undecided': [], 'notes': [], 'seconds': 0.0, 'max_precision_bits': 0,
            'printed_nodes': 0, 'printed_weights': 0, 'sampled': False, 'python_flint': FLINT_VERSION,
        }
        self.tail_fail = {'node': 0, 'weight': 0}

    # ---------------------------------------------------------------- bookkeeping
    def fail(self, index, kind, detail):
        self.res['failures'].append({'index': index, 'kind': kind, 'detail': detail})

    def undecided(self, index, kind, detail):
        self.res['undecided'].append({'index': index, 'kind': kind, 'detail': detail})

    def note(self, text):
        self.res['notes'].append(text)

    def _max(self, key, value):
        if value is None:
            return
        cur = self.res[key]
        self.res[key] = value if cur is None else max(cur, value)

    # ---------------------------------------------------------------- parsing
    def parse(self):
        p = parse_program_args(self.args_list)
        self.n, self.d, self.a, self.b, self.k = p['n'], p['d'], p['a'], p['b'], p['k']
        self.want_w = p['want_w']
        if p['quiet']:
            raise _Fail('input', '-q prints no root lines: nothing to check')
        self.symmetric = self.a == self.b
        self.res['mode'] = 'all' if self.k is None else 'k=%d' % self.k

        lines = [ln.rstrip('\r') for ln in self.stdout.splitlines()]
        lines = [ln for ln in lines if ln.strip()]
        if not lines:
            raise _Fail('output', 'empty stdout')
        self.summary, self.status = parse_summary(lines[-1])
        self.res['status'] = self.status
        if self.status not in STATUSES:
            raise _Fail('output', 'unknown status %r' % self.status)
        items, by_l = [], {}
        for pos, ln in enumerate(lines[:-1]):
            m = _ROOT_RE.fullmatch(ln)
            if m:
                it = _Item(len(items), int(m.group(1)), m.group(2), m.group(3))
                if it.l in by_l:
                    self.fail(it.l, 'format', 'root[%d] printed twice' % it.l)
                by_l[it.l] = it
                items.append(it)
                continue
            m = _WEIGHT_RE.fullmatch(ln)
            if m:
                l = int(m.group(1))
                if not items or items[-1].l != l or items[-1].wtext is not None:
                    self.fail(l, 'format', 'weight[%d] does not follow root[%d]' % (l, l))
                    continue
                items[-1].wtext, items[-1].rhotext = m.group(2), m.group(3)
                continue
            self.fail(None, 'format', 'unexpected stdout line: %r' % ln[:120])
        self.items = items
        self.res['printed_nodes'] = len(items)
        self.res['printed_weights'] = sum(1 for it in items if it.wtext is not None)

        # values, exactly
        d = self.d
        for it in items:
            try:
                N, places = parse_fixed(it.xtext)
                if places != d:
                    self.fail(it.l, 'format', 'root[%d] has %d decimals, not %d' % (it.l, places, d))
                it.N, it.x = N, fmpq(N, 10 ** places)
                it.r = parse_decimal(it.rtext)
            except ValueError as e:
                self.fail(it.l, 'format', 'root[%d]: %s' % (it.l, e))
                it.x = None
            it.w = None
            if it.wtext is not None and it.wtext != 'undecided':
                try:
                    M, e, digits = parse_sci(it.wtext)
                    if digits != d or M < 10 ** (d - 1):
                        self.fail(it.l, 'format', 'weight[%d] = %s does not have %d significant digits'
                                  % (it.l, it.wtext, d))
                    it.wM, it.we, it.w = M, e, sci_value(M, e, digits)
                    if it.rhotext is None:
                        raise ValueError('no radius')
                    it.rho = parse_decimal(it.rhotext)
                except ValueError as e:
                    self.fail(it.l, 'format', 'weight[%d]: %s' % (it.l, e))
                    it.w = None
            elif it.wtext == 'undecided' and it.rhotext is not None:
                self.fail(it.l, 'format', 'weight[%d] = undecided with a radius' % it.l)

        # stderr: entries without a rounding claim (first 5 named in print order, then "... and K more")
        self.named = {'node': [], 'weight': []}
        self.more = {'node': 0, 'weight': 0}
        last = None
        for ln in self.stderr.splitlines():
            ln = ln.rstrip('\r')
            m = _NODE_NAMED_RE.fullmatch(ln)
            if m:
                self.named['node'].append(int(m.group(1)))
                last = 'node'
                continue
            m = _WEIGHT_NAMED_RE.fullmatch(ln)
            if m:
                self.named['weight'].append(int(m.group(1)))
                last = 'weight'
                continue
            m = _MORE_RE.fullmatch(ln)
            if m and last is not None:
                self.more[last] += int(m.group(1))
        self.last_named_pos = {}
        for kind in ('node', 'weight'):
            names = set(self.named[kind])
            self.last_named_pos[kind] = max((it.pos for it in items if it.l in names), default=-1)
        # The weight list's "... and K more" counts EVERY failed weight after the first 5 in print order (main.cpp):
        # weights without an enclosure (stdout 'weight[l] = undecided', no claim at all) as well as weights whose
        # digits are not fixed.  The unnamed undecided lines use up part of K; only the rest (self.more) may excuse
        # unnamed printed weights that are not correctly rounded.  (The node list counts digit failures only, and
        # every node is printed with a value.)
        self.more_printed = dict(self.more)
        named_w = set(self.named['weight'])
        unnamed_undecided = [it for it in items if it.wtext == 'undecided' and it.l not in named_w]
        for it in unnamed_undecided:
            if it.pos < self.last_named_pos['weight']:
                self.fail(it.l, 'stderr', 'weight[%d] = undecided is not named on stderr, but a later weight is '
                                          '(the program names the first 5 failed weights in print order)' % it.l)
        left = self.more['weight'] - len(unnamed_undecided)
        if left < 0:
            self.fail(None, 'stderr', '%d weight line(s) = undecided not named on stderr, but stderr accounts for only '
                                      '%d more failed weight(s)' % (len(unnamed_undecided), self.more['weight']))
        self.more['weight'] = max(left, 0)
        for kind in ('node', 'weight'):
            if self.named[kind]:
                self.note('stderr names %d %s(s) without a rounding claim%s' % (
                    len(self.named[kind]), kind,
                    ' and %d more not named' % self.more_printed[kind] if self.more_printed[kind] else ''))
        if unnamed_undecided:
            self.note('%d of the %d unnamed failed weights are printed as undecided; %d unnamed printed weight(s) '
                      'may lack the rounding claim' % (len(unnamed_undecided), self.more_printed['weight'],
                                                        self.more['weight']))

    # ---------------------------------------------------------------- contract-level checks
    def check_contract(self):
        st, n, d = self.status, self.n, self.d
        f = self.summary
        expect_exit = 0 if st in CERTIFIED else 1
        if self.exit_code is None:      # an unchecked claim is not a proved one: the run cannot pass
            self.undecided(None, 'exit-code', 'exit code not given: the status/exit-code claim is not checked')
        elif int(self.exit_code) != expect_exit:
            self.fail(None, 'exit-code', 'status %s with exit code %s (expected %d)' % (st, self.exit_code,
                                                                                         expect_exit))
        if st not in (ALL_ROOTS_STATUSES if self.k is None else K_STATUSES):
            self.fail(None, 'status', 'status %s does not belong to the %s mode' % (st, self.res['mode']))
        try:
            if int(f.get('n', -1)) != n:
                self.fail(None, 'summary', 'n=%s, expected %d' % (f.get('n'), n))
            if int(f.get('digits', -1)) != d:
                self.fail(None, 'summary', 'digits=%s, expected %d' % (f.get('digits'), d))
            if 'a' not in f or parse_param(f['a']) != self.a:
                self.fail(None, 'summary', 'a=%s, expected %s' % (f.get('a'), self.a))
            if self.symmetric != ('b' not in f) or ('b' in f and parse_param(f['b']) != self.b):
                self.fail(None, 'summary', 'b=%s, expected %s' % (f.get('b'), None if self.symmetric else self.b))
            if int(f.get('roots', -1)) != len(self.items):
                self.fail(None, 'summary', 'roots=%s but %d root lines' % (f.get('roots'), len(self.items)))
        except ValueError as e:
            self.fail(None, 'summary', 'cannot read the summary: %s' % e)

        # the printed indices
        ls = [it.l for it in self.items]
        if self.k is not None:
            expected = [self.k]
        else:                       # a = b: the positive zeros, and with -w for odd n also the exact zero 0
            expected = list(range(n // 2 if self.symmetric else n))
            if self.symmetric and n % 2 == 1 and self.want_w:
                expected.append(n // 2)
        if ls != expected:
            self.fail(None, 'indices', 'printed indices %s do not match the mode (expected %s)'
                      % (_short(ls), _short(expected)))
        for it in self.items:
            it.centre = self.symmetric and n % 2 == 1 and it.l == n // 2

        # weights printed as the status says
        weights_expected = self.want_w and st not in WEAK
        for it in self.items:
            if weights_expected and it.wtext is None:
                self.fail(it.l, 'format', 'weight[%d] missing' % it.l)
            if not weights_expected and it.wtext is not None:
                self.fail(it.l, 'format', 'weight[%d] printed with status %s / without -w' % (it.l, st))
            if it.wtext == 'undecided' and st != 'WEIGHTS_NOT_CERTIFIED' and st != 'DIGITS_NOT_CERTIFIED':
                self.fail(it.l, 'weight-claim', 'weight[%d] = undecided with status %s' % (it.l, st))
        if st in CERTIFIED and (self.named['node'] or self.named['weight']):
            self.fail(None, 'status', 'certified status %s but stderr names uncertified digits' % st)
        if st == 'WEIGHTS_NOT_CERTIFIED' and self.named['node']:
            self.fail(None, 'status', 'WEIGHTS_NOT_CERTIFIED but stderr names uncertified node digits')

        # summary radius fields (printed radii are rounded up, so the printed maximum covers each printed radius)
        try:
            maxr = parse_decimal(f['max_radius']) if 'max_radius' in f else None
        except ValueError:
            maxr = None
            self.fail(None, 'summary', 'cannot read max_radius=%s' % f.get('max_radius'))
        if maxr is None:
            self.fail(None, 'summary', 'no max_radius field')
        else:
            for it in self.items:
                if it.x is not None and it.r > maxr:
                    self.fail(it.l, 'summary', 'max_radius<=%s is below the radius %s of root[%d]'
                              % (f['max_radius'], it.rtext, it.l))
        self.relmax = None
        if self.want_w:
            if 'weights' not in f or 'max_weight_relradius' not in f:
                self.fail(None, 'summary', 'no weights / max_weight_relradius fields with -w')
            else:
                nw = sum(1 for it in self.items if it.wtext is not None)
                if int(f['weights']) != nw:
                    self.fail(None, 'summary', 'weights=%s but %d weight lines' % (f['weights'], nw))
                val = f['max_weight_relradius']
                any_undecided = any(it.wtext == 'undecided' for it in self.items)
                if val == 'inf':
                    if not (any_undecided or st in WEAK):
                        self.fail(None, 'summary', 'max_weight_relradius<=inf although all weights are enclosed')
                else:
                    if any_undecided or st in WEAK:
                        self.fail(None, 'summary', 'finite max_weight_relradius with undecided weights')
                    try:
                        self.relmax = parse_decimal(val)
                    except ValueError:
                        self.fail(None, 'summary', 'cannot read max_weight_relradius=%s' % val)

    # ---------------------------------------------------------------- claims per entry
    def rounding_mode(self, kind, it):
        """'claimed', 'exempt' (named on stderr), or 'tail' (maybe among the '... and K more' not named)."""
        if self.status in WEAK or it.l in self.named[kind]:
            return 'exempt'
        if self.more[kind] and it.pos > self.last_named_pos[kind]:
            return 'tail'               # the program names the first 5 in print order; the rest come later
        return 'claimed'

    def rounding_result(self, kind, it, ok, detail, mode):
        if mode == 'exempt':
            return
        self.res['rounding_checks'] += 1
        if ok:
            return
        if mode == 'tail':
            self.tail_fail[kind] += 1
            self.note('%s[%d]: not correctly rounded, counted against the %d unnamed uncertified printed %ss'
                      % ('root' if kind == 'node' else 'weight', it.l, self.more[kind], kind))
            return
        self.fail(it.l, '%s-rounding' % kind, detail)

    # ---------------------------------------------------------------- nodes
    def sample(self):
        cnt = len(self.items)
        if cnt <= self.full_limit:
            return list(range(cnt))
        chosen = {0, 1, 2, cnt - 3, cnt - 2, cnt - 1}
        valid = [p for p in range(cnt) if self.items[p].x is not None]
        if valid:
            chosen.add(min(valid, key=lambda p: abs(self.items[p].x)))
        rest = [p for p in range(cnt) if p not in chosen]
        chosen.update(random.Random(self.seed).sample(rest, min(20, len(rest))))
        self.res['sampled'] = True
        return sorted(chosen)

    def check_centre(self, it):
        """The exact zero 0 of P_n (a = b, odd n), printed with radius 0, index n//2."""
        l = it.l
        if it.x != 0:
            self.fail(l, 'node-rounding', 'root[%d] is the zero 0 but prints %s' % (l, it.xtext))
            return None
        # P_1(0) = (a-b)/2 = 0 and beta_k = 0 (a = b): every odd P_k vanishes at 0 (induction on the recurrence)
        h = fmpq(1, 1 << 64)
        P = 64 + 64 + self.ref.guard
        Vp, Vm = self.ref.count(h, P), self.ref.count(-h, P)
        if Vp == l and Vm == l + 1:
            self.res['node_index_proofs'] += 1
        elif Vp is None or Vm is None:
            self.undecided(l, 'node-index', 'centre: Sturm counts at +-2^-64 undecided')
        else:
            self.fail(l, 'node-index', 'centre: V(2^-64) = %s, V(-2^-64) = %s, expected %d, %d' % (Vp, Vm, l, l + 1))
        self.res['radius_checks'] += 1           # radius 0 is valid: the zero is exactly 0
        self.rounding_result('node', it, True, '', self.rounding_mode('node', it))
        self._max('max_node_error_over_radius', 0.0)
        return 'centre'

    def start_bits(self, weight):
        """E for the first proof interval (eps = 2^-E): 2^-ceil(3.33 (d+30)); when the weight is checked too, at
        least so small that the width of [lo, hi], amplified in the ratio product by up to ~n^3 and by Arb's
        division slack (~2^-16 per step, see Reference.guard), keeps the weight ball below 10^-(d+10) relative
        (no refinement round needed; at n = 10^7 the slack alone is ~240 bits)."""
        E = math.ceil(3.33 * (self.d + 30))
        if weight:
            E = max(E, math.ceil(3.33 * (self.d + WEIGHT_EXTRA_DIGITS)) + 3 * self.n.bit_length() + 16
                    + math.ceil(3e-5 * self.n))
        return E

    def check_node(self, it):
        """Returns (loc, z_exact) for the weight check, or None."""
        ref, d, l = self.ref, self.d, it.l
        if it.centre and it.r == 0:
            return self.check_centre(it)
        u, v = it.x - it.r, it.x + it.r
        E = self.start_bits(it.w is not None)
        P = ref.prec_for(E)
        with _prec(P):
            x0 = arb(it.x).mid()
        try:
            loc = ref.locate(l, x0, E, u, v)
        except _Fail as e:
            self.fail(l, e.kind, e.detail)
            return None
        except _Undecided as e:
            self.undecided(l, 'node-index', str(e))
            return None
        self.res['node_index_proofs'] += 1
        lo, hi, z_exact = loc.lo, loc.hi, None

        # rounding: R_d over the enclosure; a boundary inside it is decided by the side of the zero
        mode = self.rounding_mode('node', it)
        Nlo, Nhi = round_fixed(lo, d), round_fixed(hi, d)
        correct = None
        if Nlo == Nhi:
            correct = Nlo
        elif Nhi == Nlo + 1:
            m = fixed_boundary(Nlo, Nhi, d)
            s = ref.side(l, m, loc)
            if s is None:
                if mode != 'exempt':
                    self.undecided(l, 'node-rounding', 'root[%d]: the zero is too close to the rounding '
                                                       'boundary %s' % (l, m))
            elif s > 0:
                lo, correct = m, Nhi
            elif s < 0:
                hi, correct = m, Nlo
            else:
                z_exact, correct = m, round_fixed(m, d)
                self.note('root[%d]: the zero is exactly the decimal tie %s (rounded away from zero)' % (l, m))
        elif mode != 'exempt':
            self.undecided(l, 'node-rounding', 'root[%d]: enclosure wider than a decimal step' % l)
        if correct is not None:
            self.rounding_result('node', it, correct == it.N,
                                 'root[%d] = %s but the zero rounds to %s' % (l, it.xtext, _fixed_text(correct, d)),
                                 mode)

        # radius: zero l in [x - r, x + r]
        ok = self.contain(l, loc, lo, hi, u, v, z_exact, 'root[%d]' % l)
        if ok is not None:
            self.res['radius_checks'] += 1
            if ok:                       # the far end of the enclosure (clipped where an end count decided it)
                lo, hi = max(lo, u), min(hi, v)
                far = (abs(it.x - z_exact) if z_exact is not None else max(abs(it.x - lo), abs(it.x - hi)))
                self._max('max_node_error_over_radius', _ratio_float(far, it.r) if it.r > 0 else
                          (0.0 if far == 0 else float('inf')))
        return loc, z_exact

    def contain(self, l, loc, lo, hi, u, v, z_exact, what):
        """Is zero l (in the open (lo, hi), or exactly z_exact) in [u, v]?  True / False (recorded) / None."""
        if z_exact is not None:
            if u <= z_exact <= v:
                return True
            self.fail(l, 'node-radius', '%s: the zero %s is outside [x-r, x+r]' % (what, z_exact))
            return False
        if hi <= u or lo >= v:
            self.fail(l, 'node-radius', '%s: the zero (in [%s, %s]) is outside [x-r, x+r]'
                      % (what, _fmt(lo, 20), _fmt(hi, 20)))
            return False
        for end, inside, good in ((u, lo < u, (1, 0)), (v, hi > v, (-1, 0))):
            if not inside:
                continue
            s = self.ref.side(l, end, loc)
            if s is None:
                self.undecided(l, 'node-radius', '%s: the zero is too close to an end of [x-r, x+r]' % what)
                return None
            if s not in good:
                self.fail(l, 'node-radius', '%s: the zero lies outside [x-r, x+r] (beyond %s)' % (what, end))
                return False
            self.note('%s: radius decided by a Sturm count at the interval end' % what)
        return True

    # ---------------------------------------------------------------- weights
    def check_weight(self, it, located):
        """Weight claims for one printed weight: rounding to d significant digits (unless exempt), the radius, and
        the summary bound max_weight_relradius, refining the zero enclosure and the precision while undecided."""
        ref, d, l = self.ref, self.d, it.l
        w_hat, rho = it.w, it.rho
        mode = self.rounding_mode('weight', it)
        tau = fmpq(1, 10 ** (d + WEIGHT_EXTRA_DIGITS))
        centre = located == 'centre'
        if centre:
            loc, z_exact, E, P = None, fmpq(0), None, ref.prec_for(math.ceil(3.33 * (d + 30)))
        else:
            loc, z_exact = located
            E, P = loc.E, loc.P
        decided = {}
        W = rel = None
        for rnd in range(MAX_WEIGHT_ROUNDS):
            if centre:
                W = ref.centre_weight(P)
            else:
                with _prec(P):
                    X = ball(z_exact) if z_exact is not None else ball(loc.lo, loc.hi)
                W = ref.weight(X, P)
            if not W.is_finite() or not W > 0:
                need = 64 + math.ceil(3e-5 * self.n)
            else:
                wlo, whi = arb_bounds(W)
                rel = (whi - wlo) / (2 * wlo)
                needs = [tau] if rel > tau else []      # required relative radii
                if mode != 'exempt' and 'round' not in decided:        # rounding to d significant digits
                    rlo, rhi = round_sig(wlo, d), round_sig(whi, d)
                    if rlo == rhi:
                        decided['round'] = (rlo == (it.wM, it.we), rlo)
                    else:
                        needs.append(abs(sig_boundary(rlo[0], rlo[1], d) - (wlo + whi) / 2) / (4 * wlo))
                if 'radius' not in decided:                            # |w_hat - w| <= rho
                    if w_hat - rho <= wlo and whi <= w_hat + rho:
                        decided['radius'] = (True, max(abs(w_hat - wlo), abs(w_hat - whi)))
                    elif whi < w_hat - rho or wlo > w_hat + rho:
                        decided['radius'] = (False, None)
                    else:
                        gap = rho - abs(w_hat - (wlo + whi) / 2)
                        needs.append(gap / (4 * wlo) if gap > 0 else rel / 4)
                if self.relmax is not None and 'rel' not in decided:   # |w_hat - w| / w <= R
                    R = self.relmax
                    if max(abs(w_hat - wlo), abs(w_hat - whi)) <= R * wlo:
                        decided['rel'] = True
                    elif (w_hat > whi and w_hat - whi > R * whi) or (w_hat < wlo and wlo - w_hat > R * wlo):
                        decided['rel'] = False
                    else:
                        needs.append(rel / 4)
                if not needs:
                    break
                tgt = min(needs)
                need = 16 + max(0, _log2_ratio(rel, tgt)) if tgt > 0 else 64
            if rnd == MAX_WEIGHT_ROUNDS - 1:
                break
            need = min(need, 4096 + P)                 # refine: narrower zero enclosure, more precision
            P += need
            if not centre and z_exact is None:
                E += need
                try:
                    loc = ref.locate(l, loc.x, E, it.x - it.r, it.x + it.r)
                except (_Fail, _Undecided) as e:
                    self.undecided(l, 'weight', 'weight[%d]: refinement of the zero failed: %s' % (l, e))
                    return
                P = max(P, loc.P)
        self.res['max_precision_bits'] = max(self.res['max_precision_bits'], P)
        if not W.is_finite() or not W > 0:
            self.undecided(l, 'weight', 'weight[%d]: no finite positive enclosure' % l)
            return
        self.res['checked_weights'].append(l)
        wlo, whi = arb_bounds(W)
        if rel > tau:
            self.note('weight[%d]: Arb enclosure relative radius %s > 10^-(d+%d) (claims decided anyway)'
                      % (l, _fmt(rel, 2), WEIGHT_EXTRA_DIGITS))
        if mode != 'exempt':
            if 'round' in decided:
                ok, rl = decided['round']
                self.rounding_result('weight', it, ok, 'weight[%d] = %s but the weight rounds to %s'
                                     % (l, it.wtext, _sig_text(rl[0], rl[1], d)), mode)
            else:
                self.undecided(l, 'weight-rounding', 'weight[%d]: too close to a rounding boundary' % l)
        if 'radius' in decided:
            self.res['radius_checks'] += 1
            ok, far = decided['radius']
            if ok:
                self._max('max_weight_error_over_radius', _ratio_float(far, rho) if rho > 0 else
                          (0.0 if far == 0 else float('inf')))
            else:
                self.fail(l, 'weight-radius', 'weight[%d] = %s radius %s does not cover the weight in [%s, %s]'
                          % (l, it.wtext, it.rhotext, _fmt(wlo, 20), _fmt(whi, 20)))
        else:
            self.undecided(l, 'weight-radius', 'weight[%d]: radius not decided' % l)
        if self.relmax is not None:
            if 'rel' in decided:
                if not decided['rel']:
                    self.fail(l, 'summary', 'max_weight_relradius<=%s is below the relative error of weight[%d]'
                              % (self.summary['max_weight_relradius'], l))
            else:
                self.undecided(l, 'summary', 'max_weight_relradius vs weight[%d] not decided' % l)
            # the printed radius rounds up (64-bit, then 3 digits) an exact radius r > prev_printed(rho), and
            # R >= r / w_lo(program) >= r / w; so R * w_hi < prev_printed(rho) (1 - 2^-60) is a false claim
            if prev_printed(it.rhotext) * (1 - fmpq(1, 1 << 60)) > self.relmax * whi:
                self.fail(l, 'summary', 'max_weight_relradius<=%s is below radius/weight of weight[%d]'
                          % (self.summary['max_weight_relradius'], l))

    # ---------------------------------------------------------------- Legendre: Arb's own nodes and weights
    def check_legendre(self, it, check_weight):
        d, l, n = self.d, it.l, self.n
        P = math.ceil(3.33 * (d + 20)) + 32
        node_mode = self.rounding_mode('node', it)
        w_mode = self.rounding_mode('weight', it) if check_weight else 'exempt'
        for _ in range(4):
            self.ref._use(P)
            with _prec(P):
                xa, wa = arb.legendre_p_root(n, l, weight=True)
            xlo, xhi = arb_bounds(xa)
            res = []
            u, v = it.x - it.r, it.x + it.r
            if xhi < u or xlo > v:
                res.append(False)
            else:
                res.append(True if u <= xlo and xhi <= v else None)
            if node_mode == 'claimed':
                a_, b_ = round_fixed(xlo, d), round_fixed(xhi, d)
                res.append((a_ == it.N) if a_ == b_ else None)
            if check_weight:
                wlo, whi = arb_bounds(wa)
                if whi < it.w - it.rho or wlo > it.w + it.rho:
                    res.append(False)
                else:
                    res.append(True if it.w - it.rho <= wlo and whi <= it.w + it.rho else None)
                if w_mode == 'claimed':
                    a_, b_ = round_sig(wlo, d), round_sig(whi, d)
                    res.append((a_ == (it.wM, it.we)) if a_ == b_ else None)
            if False in res:
                self.fail(l, 'legendre-arb', 'root/weight[%d] disagrees with arb.legendre_p_root' % l)
                return
            if None not in res:
                self.res['legendre_arb_checks'] += 1
                return
            P *= 2
        self.undecided(l, 'legendre-arb', 'root/weight[%d]: arb.legendre_p_root comparison not decided' % l)

    # ---------------------------------------------------------------- moments over all printed weights
    def check_moments(self):
        if self.k is not None or not self.want_w or self.status in WEAK:
            return
        if any(it.w is None or it.x is None for it in self.items):
            self.note('moment checks skipped: not every weight is printed with an enclosure')
            return
        rule = []
        for it in self.items:
            rule.append((it.x - it.r, it.x + it.r, it.w - it.rho, it.w + it.rho))
            if self.symmetric and not it.centre:
                rule.append((-it.x - it.r, -it.x + it.r, it.w - it.rho, it.w + it.rho))
        if len(rule) != self.n:
            self.fail(None, 'moments', 'the printed rule has %d nodes, not n = %d' % (len(rule), self.n))
            return
        top = min(2 * self.n - 1, 4)
        P = math.ceil(3.33 * self.d) + 64 + 2 * len(rule).bit_length()
        self.ref._use(P)
        with _prec(P):
            S = [arb(0)] * (top + 1)
            for xl, xh, wl, wh in rule:
                X, p = ball(xl, xh), ball(wl, wh)
                for m in range(top + 1):
                    S[m] += p
                    p *= X
        for m in range(top + 1):
            verdict = None
            for PP in (P, 2 * P, 4 * P):
                self.ref._use(PP)
                with _prec(PP):
                    mu = mu0_ball(self.a, self.b) * arb(moment_factor(self.a, self.b, m))
                if S[m].contains(mu):
                    verdict = True
                    break
                if not S[m].overlaps(mu):
                    verdict = False
                    break
            entry = {'m': m, 'passed': verdict is True, 'sum': S[m].str(10, radius=True), 'exact': mu.str(10)}
            self.res['moment_checks'].append(entry)
            if verdict is False:
                self.fail(None, 'moments', 'sum_l w_l x_l^%d = %s excludes mu_%d = %s'
                          % (m, entry['sum'], m, entry['exact']))
            elif verdict is None:
                self.undecided(None, 'moments', 'moment %d not decided' % m)

    # ---------------------------------------------------------------- weak statuses: each interval holds a zero
    def check_some_zero(self, it):
        l = it.l
        if self.symmetric and self.n % 2 == 1 and it.x == 0 and it.r == 0:
            self.res['radius_checks'] += 1       # 0 is exactly a zero (a = b, odd n)
            return True
        if it.r == 0:
            if self.n <= EXACT_N_MAX and exact_value(self.ref.fam, self.n, it.x) == 0:
                self.res['radius_checks'] += 1
                return True
            self.undecided(l, 'node-radius', 'root[%d]: zero radius about a point not known to be a zero' % l)
            return None
        u, v = it.x - it.r, it.x + it.r
        P = math.ceil(3.33 * self.d) + 64 + self.ref.guard
        Vu, Vv = self.ref.count(u, P), self.ref.count(v, P)
        if Vu is None or Vv is None:
            for end, V in ((u, Vu), (v, Vv)):     # an end exactly at a zero of P_n also satisfies the claim
                if V is None and self.n <= EXACT_N_MAX and exact_value(self.ref.fam, self.n, end) == 0:
                    self.res['radius_checks'] += 1
                    return True
            self.undecided(l, 'node-radius', 'root[%d]: Sturm count at an interval end undecided' % l)
            return None
        self.res['radius_checks'] += 1
        if Vu > Vv:
            return True
        self.fail(l, 'node-radius', 'root[%d]: [x-r, x+r] contains no zero of P_n (V = %d at both ends)' % (l, Vu))
        return False

    # ---------------------------------------------------------------- driver
    def run(self):
        self.parse()
        self.ref = Reference(self.n, self.a, self.b)
        self.check_contract()
        if self.res['failures'] and any(f['kind'] == 'input' for f in self.res['failures']):
            return
        chosen = self.sample()
        st = self.status
        for p in chosen:
            it = self.items[p]
            if it.x is None:
                continue
            self.res['checked_nodes'].append(it.l)
            if st in WEAK:
                self.check_some_zero(it)
                continue
            located = self.check_node(it)
            if located is None:
                continue
            if it.w is not None:
                self.check_weight(it, located)
            if self.a == 0 and self.b == 0:
                self.check_legendre(it, it.w is not None)
        self.check_moments()
        for kind in ('node', 'weight'):         # self.more: the unnamed allowance left for printed values
            if self.tail_fail[kind] > self.more[kind]:
                self.fail(None, '%s-rounding' % kind, '%d unnamed %ss are not correctly rounded but stderr allows '
                          'only %d more' % (self.tail_fail[kind], kind, self.more[kind]))
        self.res['notes'].extend(self.ref.notes)
        self.res['max_precision_bits'] = max(self.res['max_precision_bits'], self.ref.max_prec)


def _short(lst, k=8):
    return str(lst) if len(lst) <= 2 * k else '[%s, ..., %s] (%d)' % (
        ', '.join(map(str, lst[:k])), ', '.join(map(str, lst[-k:])), len(lst))


def _fixed_text(N, d):
    s = str(abs(N)).rjust(d + 1, '0')
    return ('-' if N < 0 else '') + s[:-d] + '.' + s[-d:]


def _sig_text(M, e, d):
    s = str(M)
    return (s[0] + ('.' + s[1:] if d > 1 else '')) + 'e%+03d' % e


def check_run(args_list, stdout, stderr, exit_code, *, full_limit=1000, sample_seed=12345):
    """Check one JacobiRoots run (program arguments without the executable, its stdout, stderr and exit code).

    Returns a dict: passed, status, checked_nodes, checked_weights, node_index_proofs, rounding_checks,
    radius_checks, moment_checks, legendre_arb_checks, max_node_error_over_radius, max_weight_error_over_radius,
    failures [{index, kind, detail}], undecided [...], notes, seconds, max_precision_bits, and a few counts.
    `passed` is True iff no claim was disproved and none stayed undecided (exit_code None leaves the status/exit-code
    claim undecided)."""
    if not HAVE_FLINT:
        raise RuntimeError('python-flint is not installed')
    t0 = time.perf_counter()
    run = _Run(args_list, stdout, stderr, exit_code, full_limit, sample_seed)
    old = ctx.prec
    try:
        run.run()
    except _Fail as e:
        run.fail(None, e.kind, e.detail)
    except ValueError as e:
        run.fail(None, 'input', str(e))
    finally:
        ctx.prec = old
    res = run.res
    res['seconds'] = time.perf_counter() - t0
    res['passed'] = not res['failures'] and not res['undecided'] and res['status'] is not None
    return res


def summary_line(res):
    return ('%s status=%s nodes=%d weights=%d index_proofs=%d rounding=%d radius=%d moments=%s legendre=%d '
            'max_err/r node=%s weight=%s failures=%d undecided=%d %.2fs %dbits' % (
                'PASSED' if res['passed'] else 'FAILED', res['status'], len(res['checked_nodes']),
                len(res['checked_weights']), res['node_index_proofs'], res['rounding_checks'], res['radius_checks'],
                ','.join(str(m['m']) for m in res['moment_checks'] if m['passed']) or '-',
                res['legendre_arb_checks'], _g(res['max_node_error_over_radius']),
                _g(res['max_weight_error_over_radius']), len(res['failures']), len(res['undecided']),
                res['seconds'], res['max_precision_bits']))


def _g(x):
    return '-' if x is None else '%.3g' % x


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--exe', help='run this JacobiRoots executable with the program arguments after --')
    ap.add_argument('--stdout', help='saved stdout to check')
    ap.add_argument('--stderr', help='saved stderr to check')
    ap.add_argument('--args', help='program arguments of the saved run (one string)')
    ap.add_argument('--exit-code', type=int, default=None,
                    help='exit code of the saved run (needed for a pass: without it the status/exit-code claim '
                         'stays undecided)')
    ap.add_argument('--full-limit', type=int, default=1000)
    ap.add_argument('--seed', type=int, default=12345)
    ap.add_argument('--json', help='write the full result dict to this file')
    ap.add_argument('--verbose', action='store_true', help='print failures, undecided checks and notes')
    ap.add_argument('program_args', nargs=argparse.REMAINDER)
    ns = ap.parse_args(argv)
    if not HAVE_FLINT:
        print('arb_reference: python-flint is not installed', file=sys.stderr)
        return 2
    prog = ns.program_args
    if prog and prog[0] == '--':
        prog = prog[1:]
    if ns.exe:
        t = time.perf_counter()
        proc = subprocess.run([ns.exe] + prog, capture_output=True, text=True)
        print('program: exit %d, %.2fs' % (proc.returncode, time.perf_counter() - t), file=sys.stderr)
        stdout, stderr, code, args = proc.stdout, proc.stderr, proc.returncode, prog
    elif ns.stdout:
        with open(ns.stdout, encoding='utf-8') as fh:
            stdout = fh.read()
        stderr = ''
        if ns.stderr:
            with open(ns.stderr, encoding='utf-8') as fh:
                stderr = fh.read()
        args = shlex.split(ns.args or '') + prog
        code = ns.exit_code
    else:
        ap.error('give --exe EXE -- <args>, or --stdout FILE [--stderr FILE] --args "<args>"')
        return 2
    res = check_run(args, stdout, stderr, code, full_limit=ns.full_limit, sample_seed=ns.seed)
    print(summary_line(res))
    if ns.verbose:
        for key in ('failures', 'undecided'):
            for f in res[key]:
                print('  %s: %s' % (key[:-1] if key == 'failures' else key, f))
        for nt in res['notes'][:50]:
            print('  note: %s' % nt)
    if ns.json:
        with open(ns.json, 'w', encoding='utf-8') as fh:
            json.dump(res, fh, indent=1, default=str)
    return 0 if res['passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
