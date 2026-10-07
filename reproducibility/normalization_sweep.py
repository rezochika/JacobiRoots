"""Normalization sweep: the measure normalization mu_0 over many distinct (alpha, beta).

The program's Gauss-Jacobi weights are proportional to mu_0 = int_{-1}^{1} (1-x)^alpha (1+x)^beta dx
= 2^(s+1) Gamma(alpha+1) Gamma(beta+1) / Gamma(s+2), s = alpha + beta.  mu_0 is one number per (alpha, beta), so a
matrix of a few parameter pairs checks only a few values of it.  This sweep runs the pinned executable on ~100
distinct pairs chosen to exercise every branch of main.cpp's normalization code (mu0_exact, mu0_enclose,
lngamma_enclose, the -w range check):

* closed forms (mu0_exact: integer and half-integer alpha, beta <= 2^16): R (two integers), R pi (two half-integers),
  R sqrt(2) (one of each), from Legendre to the limit 2^16 = 65536 and the largest half-integer 131071/2 below it;
* MPFR lnGamma (mu0_enclose): ordinary and large-height rationals, decimal inputs, rationals within 10^-21 of an
  integer or half-integer, integers and half-integers just above 2^16, s + 1 = 0, s + 1 < 0, s + 1 near 0, alpha or
  beta near -1, large parameters up to 2 bits below the exponent cap, lnGamma arguments in each monotonic region of
  lnGamma, exactly at the double bounds of its minimum x0 and between them (the third branch of lngamma_enclose);
* the -w range check: parameters with mu_0 beyond 2^(+-2^24) (from 2 bits above the cap), which the program must
  refuse with exit code 2.  These cases are flagged expect_refused: their refusals are reported separately ("refused",
  not a failure); a refusal of any other case, or an expect_refused case that is not refused, is a failure.

Each pair runs in all-roots mode with -w for n in {3, 8} and d in {30, 100}; about 20 pairs also run with -k (the
eigenvector bound, which uses mu_0 without the product K').  Every output is checked by
reproducibility.arb_reference.check_run, which proves every node and every unnormalized weight (Szego's formula with
Arb's lgamma, sharing nothing with the program), the correct rounding, the radii and, for complete rules, the moment
sum rule mu_0..mu_4 over all printed weights.  The branch of each pair is derived from the parameters with the rule
of main.cpp (classify()); the program does not print it.  For the closed forms the script also checks the
mathematical identity behind the label: the closed form R, R pi or R sqrt(2), computed here exactly, agrees with Arb's
mu_0 to 2^-200 relative.

Outputs, in --outdir (default reproducibility/results/latest-sweep):
    normalization-sweep.json      everything: environment, per case the branch and per run args, exit code, status,
                                  wall time and the checker's result; summary counts by branch
    normalization-sweep.md        summary tables grouped by branch, refused runs, failures, one line per case
    runs/<case>__<run>.stdout.txt and .stderr.txt     raw output of every run

Usage, from the worktree root (python-flint needed for the checks):
    python -m reproducibility.normalization_sweep [--exe EXE] [--outdir DIR] [--quick]
    python -m reproducibility.normalization_sweep --list
--quick runs a subset (one or two pairs per branch, no heavy cases).  Exit status 0 iff no run failed (an expected
refusal is not a failure; an unexpected refusal or an accepted expect_refused case is).
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import re
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from fractions import Fraction

try:
    from . import native_results as NR
except ImportError:  # pragma: no cover - run as a plain script
    import native_results as NR

if hasattr(sys, 'set_int_max_str_digits'):      # R of the closed forms at 2^16 has ~40,000 digits
    sys.set_int_max_str_digits(0)

REPO_ROOT = NR.REPO_ROOT
DEFAULT_OUTDIR = REPO_ROOT / 'reproducibility' / 'results' / 'latest-sweep'
DEFAULT_TIMEOUT_S = 600.0
SAMPLE_SEED = 12345

# main.cpp's constants
CLOSED_LIMIT = 1 << 16               # mu0_exact: integer and half-integer alpha, beta up to 2^16
W_EXP_MAX = 1 << 24                  # weights, mu_0 and K' kept within 2^(+-2^24) (exp_capped)
X0_LO = Fraction(1.461632144968362)  # lngamma_enclose compares with these doubles (exactly these binary values);
X0_HI = Fraction(1.461632144968363)  # lnGamma's minimum x0 = 1.46163214496836234... lies strictly between them

GRID = ((3, 30), (3, 100), (8, 30), (8, 100))   # all-roots runs (n, d), with -w
CERTIFIED = ('COMPLETE_ENCLOSURE', 'ISOLATED_BY_STURM', 'ISOLATED_BY_BRUNS')
REFUSAL_TEXT = 'the weights are out of range'

BRANCHES = ('closed-rational', 'closed-pi', 'closed-sqrt2', 'lngamma-rational', 'lngamma-large')
BRANCH_LABELS = {
    'closed-rational': 'closed form R (two integers <= 2^16)',
    'closed-pi': 'closed form R*pi (two half-integers <= 2^16)',
    'closed-sqrt2': 'closed form R*sqrt(2) (integer and half-integer <= 2^16)',
    'lngamma-rational': 'MPFR lnGamma (alpha or beta not an integer/half-integer)',
    'lngamma-large': 'MPFR lnGamma (integers/half-integers, one above 2^16)',
}
FEATURES = ('s+1>0', 's+1=0', 's+1<0', 'straddles-x0', 'at-x0-bound', 'near-minus-one', 'large', 'large-height',
            'decimal-input', 'symmetric')
FEATURE_LABELS = {
    's+1>0': 's + 1 > 0',
    's+1=0': 's + 1 = 0 (the (s+1) ln 2 term vanishes, lnGamma(s+2) = lnGamma(1) = 0)',
    's+1<0': 's + 1 < 0 (negative (s+1) ln 2 term, s + 2 in (0, 1))',
    'straddles-x0': 'a lnGamma argument strictly between the double bounds of x0 (third branch of lngamma_enclose)',
    'at-x0-bound': 'a lnGamma argument exactly at a double bound of x0',
    'near-minus-one': 'alpha or beta within 10^-6 of -1',
    'large': 'max(alpha, beta) >= 1000',
    'large-height': 'a denominator above 1000',
    'decimal-input': 'decimal or non-canonical input text',
    'symmetric': 'alpha = beta',
}


# ---------------------------------------------------------------------------------------------------- the rule
_INT_RE = re.compile(r'[+-]?[0-9]+')
_DIGITS_RE = re.compile(r'[0-9]*')


def parse_rational(text):
    """An -a/-b argument as the exact Fraction main.cpp's parse_rational reads: an integer, P/Q (either part signed)
    or a finite decimal (3, -1/2, 1.5, -.75, 2.); ValueError if the program would not read it."""
    s = str(text)
    if '/' in s:
        num, den = s.split('/', 1)
        if not _INT_RE.fullmatch(num) or not _INT_RE.fullmatch(den) or int(den) == 0:
            raise ValueError('cannot read the parameter %r' % s)
        return Fraction(int(num), int(den))
    if '.' in s:
        ip, fp = s.split('.', 1)
        no_int = ip in ('', '-', '+')
        if (no_int and fp == '') or not _DIGITS_RE.fullmatch(fp):
            raise ValueError('cannot read the parameter %r' % s)
        if no_int:
            ip += '0'
        if not _INT_RE.fullmatch(ip + fp):
            raise ValueError('cannot read the parameter %r' % s)
        return Fraction(int(ip + fp), 10 ** len(fp))
    if not _INT_RE.fullmatch(s):
        raise ValueError('cannot read the parameter %r' % s)
    return Fraction(int(s))


def canonical(q):
    """mpq_get_str's form, as the program echoes a= / b= in its summary: '3', '-1/4'."""
    return str(q.numerator) if q.denominator == 1 else '%d/%d' % (q.numerator, q.denominator)


def closed_form_applies(a, b):
    """main.cpp mu0_exact's test: both canonical denominators 1 or 2 and numerators <= 2^16 (integers) or <= 2^17
    (half-integers), i.e. alpha, beta in {..., -1/2, 0, 1/2, ...} and <= 2^16."""
    for v in (a, b):
        half = v.denominator == 2
        if (not half and v.denominator != 1) or v.numerator > (2 * CLOSED_LIMIT if half else CLOSED_LIMIT):
            return False
    return True


def _gamma_half(t):
    """(num, den, odd): Gamma(t/2) / sqrt(pi)^odd = num / den for an integer t >= 1 (main.cpp's gamma_half)."""
    if t % 2 == 0:
        return math.factorial(t // 2 - 1), 1, 0
    j = (t - 1) // 2                     # Gamma(j + 1/2) = (2j)! / (4^j j!) sqrt(pi)
    return math.factorial(2 * j), math.factorial(j) << (2 * j), 1


def closed_form_parts(a, b):
    """(num, den, constant) with mu_0 = num / den * constant, constant in {'1', 'pi', 'sqrt2'}, built as main.cpp's
    mu0_exact builds it (Gamma(j) = (j-1)!, Gamma(j + 1/2) = (2j)!/(4^j j!) sqrt(pi), 2^(s+1) with a half-integer
    exponent giving sqrt(2)); num/den is not reduced (Python's gcd of the ~10^5-bit factorials at 2^16 takes
    seconds).  None if the closed form does not apply."""
    if not closed_form_applies(a, b):
        return None
    t0, t1 = int(2 * a + 2), int(2 * b + 2)       # twice the Gamma arguments, >= 1
    n0, d0, h0 = _gamma_half(t0)
    n1, d1, h1 = _gamma_half(t1)
    n2, d2, h2 = _gamma_half(t0 + t1)             # Gamma(s + 2), in the denominator
    halves = h0 + h1 - h2
    two_s1 = t0 + t1 - 2                          # 2 (s + 1) >= 0
    const = 'pi' if halves == 2 else 'sqrt2' if two_s1 % 2 else '1'
    return (n0 * n1 * d2) << (two_s1 // 2), d0 * d1 * n2, const


def closed_form_constant(a, b):
    """The constant of the closed form ('1', 'pi', 'sqrt2') from the parities alone, or None if it does not apply:
    two half-integers give Gamma(1/2)^2 = pi, an integer and a half-integer give 2^(s+1) with s + 1 a half-integer."""
    if not closed_form_applies(a, b):
        return None
    halves = (a.denominator == 2) + (b.denominator == 2)
    return 'pi' if halves == 2 else 'sqrt2' if halves == 1 else '1'


def closed_form_mu0(a, b):
    """(R, constant) with mu_0 = R * constant and R an exact Fraction (closed_form_parts reduced); None if the closed
    form does not apply.  Slow for parameters near 2^16 (the gcd)."""
    parts = closed_form_parts(a, b)
    return None if parts is None else (Fraction(parts[0], parts[1]), parts[2])


def lngamma_region(x):
    """Which branch of main.cpp's lngamma_enclose an exact argument x > 0 takes: 'decreasing' (its upper rounding
    <= the double 1.461632144968362, exactly when x is), 'increasing' (its lower rounding >= 1.461632144968363,
    exactly when x is), else 'straddles-x0'.  The doubles are exact at MPFR's precision (>= 64 bits), so a rounding
    crosses neither bound."""
    if x <= X0_LO:
        return 'decreasing'
    if x >= X0_HI:
        return 'increasing'
    return 'straddles-x0'


def classify(a_text, b_text=None):
    """The normalization branch main.cpp takes for -a a_text [-b b_text], with the features the sweep counts.

    branch: 'closed-rational' | 'closed-pi' | 'closed-sqrt2' (mu0_exact), or 'lngamma-rational' (alpha or beta not
    an integer/half-integer) | 'lngamma-large' (integers/half-integers, at least one above 2^16) (mu0_enclose).
    For the lnGamma path also the sign of s + 1 (the (s+1) ln 2 term's three cases) and the lngamma_enclose region of
    each argument alpha + 1, beta + 1, s + 2."""
    a = parse_rational(a_text)
    b = parse_rational(b_text) if b_text is not None else a
    if a <= -1 or b <= -1:
        raise ValueError('alpha, beta must be > -1 (got %s, %s)' % (a, b))
    s1 = a + b + 1
    info = {'alpha': canonical(a), 'beta': canonical(b), 'symmetric': a == b, 'b_given': b_text is not None,
            's_plus_1': canonical(s1), 's_plus_1_sign': (s1 > 0) - (s1 < 0)}
    const = closed_form_constant(a, b)
    if const is not None:
        info['branch'] = {'1': 'closed-rational', 'pi': 'closed-pi', 'sqrt2': 'closed-sqrt2'}[const]
        R = closed_form_mu0(a, b)[0] if max(a, b) <= 200 else None     # reduced only while it is cheap
        info['closed_form'] = {'constant': const, 'R': canonical(R) if R is not None else None}
        info['lngamma_args'] = None
    else:
        halfint = all(v.denominator in (1, 2) for v in (a, b))
        info['branch'] = 'lngamma-large' if halfint else 'lngamma-rational'
        info['closed_form'] = None
        info['lngamma_args'] = {'alpha+1': lngamma_region(a + 1), 'beta+1': lngamma_region(b + 1),
                                's+2': lngamma_region(s1 + 1)}
    info['branch_label'] = BRANCH_LABELS[info['branch']]
    feats = ['s+1>0' if s1 > 0 else 's+1=0' if s1 == 0 else 's+1<0']
    args = (a + 1, b + 1, s1 + 1)
    if info['lngamma_args'] and 'straddles-x0' in info['lngamma_args'].values():
        feats.append('straddles-x0')
    if info['lngamma_args'] and any(x in (X0_LO, X0_HI) for x in args):
        feats.append('at-x0-bound')
    if min(a, b) + 1 <= Fraction(1, 10 ** 6):
        feats.append('near-minus-one')
    if max(a, b) >= 1000:
        feats.append('large')
    if max(a.denominator, b.denominator) > 1000:
        feats.append('large-height')
    if any(t is not None and str(t) != canonical(parse_rational(t)) for t in (a_text, b_text)):
        feats.append('decimal-input')
    if a == b:
        feats.append('symmetric')
    info['features'] = feats
    info['log2_mu0_estimate'] = log2_mu0_estimate(a, b)
    return info


# ---------------------------------------------------------------------------------------------------- range estimates
_LN2 = math.log(2.0)


def log2_mu0_estimate(a, b):
    """log2 mu_0 in floating point (lgamma of the exact arguments rounded to doubles); for the refusal prediction."""
    s1 = a + b + 1
    return (float(s1) * _LN2 + math.lgamma(float(a + 1)) + math.lgamma(float(b + 1))
            - math.lgamma(float(s1 + 1))) / _LN2


def log2_kprime_estimate(n, a, b, log2_mu0):
    """log2 K', K' = 4^(n-1) (2n+s+1) mu_0 prod_{i=1..n} b_i^2 (main.cpp's kprime_enclose; all-roots mode only), with
    b_1^2 = 4(1+a)(1+b)/((s+2)^2(s+3)) and b_k^2 = 4k(k+a)(k+b)(k+s)/((2k+s)^2(2k+s+1)(2k+s-1)) for k >= 2."""
    s = a + b
    total = 2 * (n - 1) + math.log2(float(2 * n + s + 1)) + log2_mu0
    for k in range(1, n + 1):
        if k == 1:
            b2 = 4 * (1 + a) * (1 + b) / ((s + 2) ** 2 * (s + 3))
        else:
            b2 = 4 * k * (k + a) * (k + b) * (k + s) / ((2 * k + s) ** 2 * (2 * k + s + 1) * (2 * k + s - 1))
        total += math.log2(b2.numerator) - math.log2(b2.denominator)
    return total


def predict_refusal(log2_values):
    """True if some estimated log2 lies outside the program's range (an MPFR exponent floor(log2 x) + 1 outside
    [-2^24, 2^24]), False if all lie inside by more than one bit, None if within one bit of the edge."""
    verdict = False
    for v in log2_values:
        if v >= W_EXP_MAX + 1 or v < -W_EXP_MAX - 2:
            return True
        if v >= W_EXP_MAX - 1 or v < -W_EXP_MAX:
            verdict = None
    return verdict


# ---------------------------------------------------------------------------------------------------- the cases
D1_MINUS_1 = canonical(X0_LO - 1)        # alpha + 1 exactly the double 1.461632144968362 (lngamma: decreasing)
D2_MINUS_1 = canonical(X0_HI - 1)        # alpha + 1 exactly the double 1.461632144968363 (lngamma: increasing)


@dataclass(frozen=True)
class SweepCase:
    id: str
    a: str
    b: str = None                       # None: -b not given (beta = alpha)
    note: str = ''
    grid: tuple = GRID                  # all-roots runs (n, d)
    k_runs: tuple = ()                  # -k runs (n, d, k)
    quick: bool = False
    heavy: bool = False                 # the checker needs ~25 s per run (Python integers of ~10^6 digits)
    expect_refused: bool = False        # mu_0 beyond the cap: every run must be the -w refusal (exit 2)

    def runs(self):
        """(run_id, argv, mode, n, d, k) of every run of this case."""
        base = ['-a', self.a] + (['-b', self.b] if self.b is not None else [])
        out = []
        for n, d in self.grid:
            out.append(('n%d-d%d' % (n, d), ['-n', str(n)] + base + ['-d', str(d), '-w'], 'all', n, d, None))
        for n, d, k in self.k_runs:
            out.append(('n%d-d%d-k%d' % (n, d, k), ['-n', str(n)] + base + ['-d', str(d), '-k', str(k), '-w'],
                        'k', n, d, k))
        return out


def _k(sym):
    """Two -k runs at n = 8: the largest zero and the smallest printed one (n/2 - 1 when alpha = beta)."""
    return ((8, 30, 0), (8, 100, 3 if sym else 7))


def _c(cid, a, b=None, note='', k=False, **kw):
    sym = b is None or parse_rational(a) == parse_rational(b)
    return SweepCase(cid, a, b, note, k_runs=_k(sym) if k else (), **kw)


CASES = (
    # ---- closed form R: two integers <= 2^16
    _c('cr-legendre', '0', None, 'Legendre (+ Arb legendre_p_root; -k: Bruns)', k=True, quick=True),
    _c('cr-1-sym', '1', None, 'symmetric integer'),
    _c('cr-0-1', '0', '1', 'unequal integers'),
    _c('cr-3-1', '3', '1', 'the matrix pair', k=True),
    _c('cr-1-3', '1', '3', 'mirror of (3, 1)'),
    _c('cr-0-6', '0', '6', 'exact rational zeros at n = 2'),
    _c('cr-2-5', '2', '5', ''),
    _c('cr-10-0', '10', '0', ''),
    _c('cr-100-7', '100', '7', 'large integer, closed form'),
    _c('cr-1000-sym', '1000', None, 'large symmetric integer, closed form'),
    _c('cr-decimal-2-3', '2.0', '3.', 'decimal input of integers'),
    _c('cr-fraction-8over4-0', '8/4', '0', 'non-canonical fraction input of an integer'),
    _c('cr-65536-0', '65536', '0', 'at the limit 2^16', k=True, quick=True),
    _c('cr-0-65536', '0', '65536', 'at the limit 2^16 (beta)'),
    _c('cr-65535-65536', '65535', '65536', 'both just below / at the limit'),
    _c('cr-65536-sym', '65536', None, 'symmetric at the limit'),
    # ---- closed form R pi: two half-integers <= 2^16
    _c('cp-cheb-t', '-1/2', None, 'Chebyshev T (exact starts), mu_0 = pi', k=True, quick=True),
    _c('cp-cheb-u', '1/2', None, 'Chebyshev U'),
    _c('cp-cheb-v', '-1/2', '1/2', 'Chebyshev V'),
    _c('cp-cheb-w', '1/2', '-1/2', 'Chebyshev W'),
    _c('cp-geg-3h', '3/2', None, 'Gegenbauer, half-integer'),
    _c('cp-5h-m1h', '5/2', '-1/2', ''),
    _c('cp-signed-fraction', '-3/-2', '-1/2', 'fraction with two signs: 3/2'),
    _c('cp-decimal-0.5-7h', '0.5', '7/2', 'decimal input of a half-integer'),
    _c('cp-decimal-2.50-1.5', '2.50', '1.5', 'decimal input of half-integers'),
    _c('cp-199h-201h', '199/2', '201/2', 'moderate half-integers'),
    _c('cp-131071h-sym', '131071/2', None, 'largest half-integer of the closed form (65535.5)', k=True),
    _c('cp-131071h-m1h', '131071/2', '-1/2', 'largest half-integer, asymmetric'),
    # ---- closed form R sqrt(2): an integer and a half-integer <= 2^16
    _c('cs-m1h-0', '-1/2', '0', 'mu_0 = 2 sqrt(2)', k=True, quick=True),
    _c('cs-0-m1h', '0', '-1/2', 'mirror'),
    _c('cs-1h-3', '1/2', '3', ''),
    _c('cs-7-m1h', '7', '-1/2', ''),
    _c('cs-decimal-1.5-4', '1.5', '4', 'decimal input'),
    _c('cs-65536-1h', '65536', '1/2', 'integer at the limit with a half-integer', k=True),
    _c('cs-131071h-65536', '131071/2', '65536', 'both at the limits'),
    _c('cs-m1h-65535', '-1/2', '65535', ''),
    # ---- lnGamma: ordinary rationals
    _c('lr-1third-m1q', '1/3', '-1/4', 'the matrix pair', k=True, quick=True),
    _c('lr-1third-sym', '1/3', None, 'symmetric rational'),
    _c('lr-m1q-1third', '-1/4', '1/3', 'mirror'),
    _c('lr-2thirds-1sev', '2/3', '1/7', ''),
    _c('lr-7tenths-m1h', '7/10', '-1/2', 'a half-integer with a non-half rational'),
    _c('lr-1third-2', '1/3', '2', 'an integer with a non-half rational'),
    _c('lr-m1third-0', '-1/3', '0', ''),
    _c('lr-decimal-0.7-0.25', '0.7', '0.25', 'decimal input'),
    _c('lr-decimal-m0.25-3.75', '-0.25', '3.75', 'decimal input'),
    _c('lr-1thousandth-sym', '1/1000', None, 'just above 0'),
    _c('lr-5q-9q', '5/4', '9/4', ''),
    _c('lr-decimal-0.1-0.2', '0.1', '0.2', ''),
    _c('lr-50-1sev', '50', '1/7', 'large alpha with a rational beta'),
    _c('lr-65536+1third-0', '196609/3', '0', '2^16 + 1/3'),
    # ---- lnGamma: large-height rationals
    _c('lh-12345o6789-m99999o100000', '12345/6789', '-99999/100000', 'large heights', k=True, quick=True),
    _c('lh-m99999o100000-sym', '-99999/100000', None, 'large height, symmetric, near -1'),
    _c('lh-123456789o987654321-3sev', '123456789/987654321', '3/7', ''),
    _c('lh-near-integer', '1000000000000000000001/1000000000000000000000', '0', '1 + 10^-21: not an integer'),
    _c('lh-near-half', '50000000000000000001/100000000000000000000', '-1/2', '1/2 + 10^-20: not a half-integer'),
    _c('lh-near-half-sym', '-49999999999999999999/100000000000000000000', None, '-1/2 + 10^-20, symmetric'),
    _c('lh-pi-e', '314159265358979/100000000000000', '271828182845905/100000000000000', 'decimal approximations'),
    _c('lh-decimal-long', '0.12345678901234567890123456789', '-0.987654321', '29-digit decimal input'),
    # ---- lnGamma: integers and half-integers above 2^16
    _c('ab-65537-0', '65537', '0', 'just above 2^16', k=True, quick=True),
    _c('ab-0-65537', '0', '65537', 'just above 2^16 (beta)'),
    _c('ab-65537-sym', '65537', None, 'symmetric, just above 2^16'),
    _c('ab-131073h-sym', '131073/2', None, 'smallest half-integer above 2^16 (65536.5)', k=True),
    _c('ab-131073h-m1h', '131073/2', '-1/2', 'half-integers, one above 2^16'),
    _c('ab-65536-65537', '65536', '65537', 'one at the limit, one above'),
    _c('ab-decimal-65536.5-0', '65536.5', '0', 'decimal input above 2^16'),
    _c('ab-100000-1h', '100000', '1/2', ''),
    _c('ab-1000000-3', '1000000', '3', 'large integer'),
    # ---- lnGamma: s + 1 = 0
    _c('sz-m1third-m2thirds', '-1/3', '-2/3', 's + 1 = 0', k=True, quick=True),
    _c('sz-decimal-m0.25-m0.75', '-0.25', '-0.75', 's + 1 = 0, decimal input'),
    _c('sz-m1sev-m6sev', '-1/7', '-6/7', 's + 1 = 0'),
    _c('sz-decimal-m0.3-m0.7', '-0.3', '-0.7', 's + 1 = 0'),
    _c('sz-decimal-m0.4-m0.6', '-0.4', '-0.6', 's + 1 = 0'),
    _c('sz-m99999o100000-m1o100000', '-99999/100000', '-1/100000', 's + 1 = 0, alpha near -1'),
    # ---- lnGamma: s + 1 < 0
    _c('sn-m0.6-sym', '-0.6', None, 's = -1.2', k=True, quick=True),
    _c('sn-m0.9-m0.2', '-0.9', '-0.2', 's = -1.1'),
    _c('sn-m0.999999-sym', '-0.999999', None, 's + 2 = 2e-6'),
    _c('sn-m0.75-m0.3', '-0.75', '-0.3', ''),
    _c('sn-m1h-m2thirds', '-1/2', '-2/3', 'a half-integer with s + 1 = -1/6'),
    # ---- lnGamma: s + 1 near 0 (s + 2 near 1)
    _c('st-neg', '-1/3', '-0.666667', 's + 1 = -1/3 10^-6'),
    _c('st-pos', '-1/3', '-0.666666', 's + 1 = +2/3 10^-6'),
    _c('st-pos-decimal', '-0.5', '-0.4999999', 's + 1 = 10^-7'),
    # ---- lnGamma: alpha or beta near -1
    _c('nm-m0.999999-0', '-0.999999', '0', 'alpha = -1 + 10^-6', k=True),
    _c('nm-5h-m0.999999', '5/2', '-0.999999', 'beta = -1 + 10^-6'),
    _c('nm-m1+1e-9-1third', '-999999999/1000000000', '1/3', 'alpha = -1 + 10^-9'),
    _c('nm-m1+1e-30-0', '-0.999999999999999999999999999999', '0', 'alpha = -1 + 10^-30'),
    # ---- lnGamma: large parameters (log2 mu_0 up to ~1.7e7, inside the cap 2^24)
    _c('lg-decimal-1000.3-0', '1000.3', '0', 'large decimal alpha', k=True),
    _c('lg-1e4+1third-sym', '30001/3', None, '10^4 + 1/3, symmetric'),
    _c('lg-1e4+1third-1sev', '30001/3', '1/7', '10^4 + 1/3'),
    _c('lg-1e6+1third-1sev', '3000001/3', '1/7', '10^6 + 1/3: log2 mu_0 ~ 10^6', k=True),
    _c('lg-decimal-100000.25-m0.5', '100000.25', '-0.5', ''),
    SweepCase('lg-1e7+1third-0', '30000001/3', '0', '10^7 + 1/3: log2 mu_0 ~ 10^7 (one run)', grid=((3, 30),),
              heavy=True),
    SweepCase('lg-16777200-0-cap', '16777200', '0', 'log2 mu_0 ~ 2^24 - 39: just inside the cap (one -k run)',
              grid=(), k_runs=((8, 30, 7),), heavy=True),
    SweepCase('lg-16777237-0-cap', '16777237', '0', 'log2 mu_0 ~ 2^24 - 2.0: 2 bits inside the cap (one -k run)',
              grid=(), k_runs=((8, 30, 7),), heavy=True),
    # ---- refused: mu_0 beyond 2^(2^24) (exit 2 expected, reported separately)
    _c('rf-16777241-0', '16777241', '0', 'log2 mu_0 ~ 2^24 + 2.0: 2 bits beyond the cap', k=True, expect_refused=True),
    _c('rf-16777300-0', '16777300', '0', 'log2 mu_0 ~ 2^24 + 61: refused', k=True, quick=True, expect_refused=True),
    _c('rf-1e8-0', '100000000', '0', 'refused', expect_refused=True),
    _c('rf-2e7+1third-1third', '60000001/3', '1/3', 'refused', expect_refused=True),
    # ---- lnGamma arguments at and around lnGamma's minimum x0
    _c('x0-straddle-alpha', '0.4616321449683625', '0', 'alpha + 1 strictly between the bounds of x0', k=True,
       quick=True),
    _c('x0-straddle-beta', '3', '0.4616321449683625', 'beta + 1 between the bounds'),
    _c('x0-straddle-s2', '-0.25', '-0.2883678550316375', 's + 2 between the bounds', k=True),
    _c('x0-straddle-sym', '0.4616321449683625', None, 'alpha + 1 = beta + 1 between the bounds'),
    _c('x0-at-lower-bound', D1_MINUS_1, '0', 'alpha + 1 = the double 1.461632144968362 exactly: decreasing'),
    _c('x0-at-upper-bound', D2_MINUS_1, '0', 'alpha + 1 = the double 1.461632144968363 exactly: increasing'),
    _c('x0-below', '0.461632144968362', '0', 'alpha + 1 just below the lower bound'),
    _c('x0-above', '0.461632144968363', '0', 'alpha + 1 just above the upper bound'),
)
CASE_BY_ID = {case.id: case for case in CASES}


def selected_cases(quick=False, ids=None):
    if ids:
        missing = [i for i in ids if i not in CASE_BY_ID]
        if missing:
            raise SystemExit('unknown case id(s): %s' % ', '.join(missing))
        return [CASE_BY_ID[i] for i in ids]
    return [c for c in CASES if c.quick and not c.heavy] if quick else list(CASES)


# ---------------------------------------------------------------------------------------------------- running
def _status_of(stdout_text):
    lines = [ln for ln in stdout_text.split('\n') if ln.strip()]
    if lines and lines[-1].startswith('n='):
        return lines[-1].split()[-1]
    return None


def _check_brief(check):
    """The checker's verdict in compact form (the full result is kept beside it)."""
    res = check.get('result') or {}
    moments = res.get('moment_checks') or []
    return {'passed': bool(check.get('passed')), 'error': check.get('error'),
            'nodes_checked': len(res.get('checked_nodes') or []),
            'weights_checked': len(res.get('checked_weights') or []),
            'moment_orders_verified': [m.get('m') for m in moments if m.get('passed')],
            'sum_rule_verified': bool(moments) and all(m.get('passed') for m in moments),
            'failures': len(res.get('failures') or []), 'undecided': len(res.get('undecided') or []),
            'legendre_arb_checks': res.get('legendre_arb_checks'), 'check_s': check.get('wall_s')}


def run_one(exe, case, info, spec, runs_dir, timeout, check_timeout):
    run_id, argv, mode, n, d, k = spec
    stem = '%s__%s' % (case.id, run_id)
    out_path, err_path = runs_dir / (stem + '.stdout.txt'), runs_dir / (stem + '.stderr.txt')
    proc = NR.run_process([exe] + argv, out_path, err_path, timeout)
    stdout, stderr = NR.decode(out_path.read_bytes()), NR.decode(err_path.read_bytes())
    a, b = Fraction(info['alpha']), Fraction(info['beta'])
    estimates = {'log2_mu0': info['log2_mu0_estimate']}
    if mode == 'all':
        estimates['log2_kprime'] = log2_kprime_estimate(n, a, b, info['log2_mu0_estimate'])
    predicted = predict_refusal(estimates.values())
    entry = {'run': run_id, 'args': ' '.join(argv), 'argv': argv, 'mode': mode, 'n': n, 'd': d, 'k': k,
             'exit_code': proc['exit_code'], 'status': _status_of(stdout), 'wall_s': proc['wall_s'],
             'timed_out': proc['timed_out'], 'peak_memory_bytes': (proc.get('memory') or {}).get('peak_memory_bytes'),
             'stdout_file': 'runs/%s' % out_path.name, 'stderr_file': 'runs/%s' % err_path.name,
             'range_estimates': estimates, 'refusal_predicted': predicted, 'refusal_expected': case.expect_refused}
    entry['refused'] = proc['exit_code'] == 2 and REFUSAL_TEXT in stderr and not proc['timed_out']
    est = 'estimated log2 mu_0 = %.1f, the cap 2^24 = %d' % (info['log2_mu0_estimate'], W_EXP_MAX)
    if entry['refused']:
        entry.update(refusal_message=stderr.strip(), check={'ran': False, 'reason': 'refused'})
        entry['refusal_as_predicted'] = predicted is not False
        if case.expect_refused:
            entry['outcome'] = 'refused'
        else:
            entry.update(outcome='failed', reason='refused ("%s", exit 2), but the case is meant to be inside the '
                                                  'range (%s)' % (REFUSAL_TEXT, est))
        return entry
    if case.expect_refused:                     # beyond the cap: anything but the refusal is a failure (no check)
        entry.update(outcome='failed', check={'ran': False, 'reason': 'not refused although a refusal was expected'},
                     reason='not refused (exit %s%s), but mu_0 is beyond the range: the -w refusal (exit 2) was '
                            'expected (%s)' % (proc['exit_code'], ', timed out' if proc['timed_out'] else '', est))
        return entry
    if proc['timed_out']:
        entry.update(outcome='failed', reason='timed out after %g s' % timeout,
                     check={'ran': False, 'reason': 'program timed out'})
        return entry
    check = NR.run_checker(argv, stdout, stderr, proc['exit_code'], NR.DEFAULT_FULL_LIMIT, SAMPLE_SEED,
                           timeout=check_timeout or None)
    entry['check'] = check
    entry['check_brief'] = _check_brief(check)
    entry['certified'] = entry['status'] in CERTIFIED and proc['exit_code'] == 0
    entry['outcome'] = 'passed' if check.get('passed') else 'failed'
    if entry['outcome'] == 'failed':
        entry['reason'] = check.get('error') or 'checker: %d failure(s), %d undecided' % (
            entry['check_brief']['failures'], entry['check_brief']['undecided'])
    if predicted is True:
        entry['note'] = 'accepted although the float estimate predicted a refusal'
    return entry


# ---------------------------------------------------------------------------------------------------- closed forms
def closed_form_identity(a, b, info, prec=400):
    """For a closed-form case: does R * constant (computed here exactly as main.cpp's mu0_exact does) agree with
    Arb's mu_0 = 2^(s+1) Gamma(a+1) Gamma(b+1) / Gamma(s+2) (gamma_fmpq) to 2^-200 relative?  Checks the label, not
    the program (the program's mu_0 is pinned by the weight and moment checks)."""
    try:
        from flint import arb, fmpq
        from . import arb_reference as AR
    except ImportError as error:                    # pragma: no cover
        return {'checked': False, 'reason': str(error)}
    num, den, const = closed_form_parts(a, b)
    P = prec + 2 * max(1, int(abs(a + b) + 2)).bit_length()
    with AR._prec(P):
        mu = AR.mu0_ball(fmpq(a.numerator, a.denominator), fmpq(b.numerator, b.denominator))
        cf = arb(fmpq(num, den))                    # FLINT reduces it fast
        if const == 'pi':
            cf = cf * arb.pi()
        elif const == 'sqrt2':
            cf = cf * arb(2).sqrt()
        diff = abs(mu - cf)
        lo, _ = AR.arb_bounds(mu)
        _, dhi = AR.arb_bounds(diff)
        agrees = lo > 0 and dhi <= lo * fmpq(1, 1 << 200)
    return {'checked': True, 'agrees': bool(agrees), 'constant': const, 'precision_bits': P,
            'tolerance': '2^-200 relative'}


# ---------------------------------------------------------------------------------------------------- summary
def _case_runs(case_entry):
    return case_entry.get('runs') or []


def summarize(cases):
    """Counts per branch, per lnGamma feature and overall from the case entries."""
    def blank():
        return {'pairs': set(), 'verified': set(), 'cases': 0, 'runs': 0, 'all_roots_runs': 0, 'k_runs': 0,
                'weights_checked': 0, 'nodes_checked': 0, 'sum_rules_verified': 0, 'passed': 0, 'certified': 0,
                'refused': 0, 'failed': 0, 'closed_form_identity_agrees': 0, 'wall_s_total': 0.0, 'wall_s_max': 0.0}

    def add(acc, ce):
        acc['pairs'].add((ce['alpha'], ce['beta']))
        acc['cases'] += 1
        cfi = ce.get('closed_form_identity') or {}
        if cfi.get('agrees'):
            acc['closed_form_identity_agrees'] += 1
        for r in _case_runs(ce):
            acc['runs'] += 1
            acc['all_roots_runs' if r['mode'] == 'all' else 'k_runs'] += 1
            acc[r['outcome']] += 1
            acc['wall_s_total'] += r.get('wall_s') or 0.0
            acc['wall_s_max'] = max(acc['wall_s_max'], r.get('wall_s') or 0.0)
            brief = r.get('check_brief')
            if brief:
                acc['weights_checked'] += brief['weights_checked']
                acc['nodes_checked'] += brief['nodes_checked']
                if brief['sum_rule_verified']:
                    acc['sum_rules_verified'] += 1
            if r.get('certified') and r['outcome'] == 'passed':
                acc['certified'] += 1
        runs = _case_runs(ce)
        if any(r['outcome'] == 'passed' and (r.get('check_brief') or {}).get('weights_checked') for r in runs) \
                and not any(r['outcome'] == 'failed' for r in runs):
            acc['verified'].add((ce['alpha'], ce['beta']))

    def finish(acc):
        out = dict(acc)
        out['distinct_pairs'] = len(acc['pairs'])
        out['pairs_verified'] = len(acc['verified'])     # a passed run with checked weights, no failed run
        del out['pairs'], out['verified']
        return out

    by_branch = {b: blank() for b in BRANCHES}
    by_feature = {f: blank() for f in FEATURES}
    total = blank()
    for ce in cases:
        add(by_branch[ce['branch']], ce)
        add(total, ce)
        if ce['branch'].startswith('lngamma'):
            for f in ce['features']:
                add(by_feature[f], ce)
    failed_runs = ['%s %s' % (ce['id'], r['run']) for ce in cases for r in _case_runs(ce) if r['outcome'] == 'failed']
    refused_runs = [{'case': ce['id'], 'run': r['run'], 'args': r['args'], 'log2_mu0_estimate':
                     ce['log2_mu0_estimate'], 'as_predicted': r.get('refusal_as_predicted')}
                    for ce in cases for r in _case_runs(ce) if r['outcome'] == 'refused']
    unexpected = ['%s %s' % (ce['id'], r['run']) for ce in cases for r in _case_runs(ce)
                  if r.get('refused') and not r.get('refusal_expected')]
    unaccepted = ['%s %s' % (ce['id'], r['run']) for ce in cases for r in _case_runs(ce)
                  if r.get('refusal_expected') and not r.get('refused')]
    refused_cases = []
    for ce in cases:
        mine = [x for x in refused_runs if x['case'] == ce['id']]
        if mine:
            refused_cases.append({'case': ce['id'], 'alpha': ce['alpha'], 'beta': ce['beta'],
                                  'log2_mu0_estimate': ce['log2_mu0_estimate'], 'refused_runs': len(mine),
                                  'runs': len(_case_runs(ce)), 'runs_text': [x['run'] for x in mine],
                                  'all_as_predicted': all(x['as_predicted'] for x in mine)})
    closed_bad = [ce['id'] for ce in cases if (ce.get('closed_form_identity') or {}).get('agrees') is False]
    return {'total': finish(total), 'by_branch': {b: finish(v) for b, v in by_branch.items()},
            'lngamma_features': {f: finish(v) for f, v in by_feature.items()},
            'failed_runs': failed_runs, 'refused_runs': refused_runs, 'refused_cases': refused_cases,
            'unexpected_refusals': unexpected, 'expected_refusals_not_refused': unaccepted,
            'refusals_not_predicted': ['%s %s' % (x['case'], x['run']) for x in refused_runs if not x['as_predicted']],
            'closed_form_identity_disagreements': closed_bad,
            'all_passed': not failed_runs and not closed_bad and not unexpected and not unaccepted and bool(cases)}


def _fmt_s(x):
    return '-' if x is None else ('%.3f' % x if x < 10 else '%.1f' % x)


def markdown(report):
    s, env = report['summary'], report.get('environment') or {}
    exe = env.get('executable') or {}
    tot = s['total']
    lines = ['# Normalization sweep: mu_0 over %d distinct (alpha, beta)' % tot['distinct_pairs'], '',
             'Generated %s with `%s` (SHA-256 `%s`), python-flint %s.  Every run is checked by '
             '`reproducibility.arb_reference.check_run` (every node and unnormalized weight, the rounding, the radii, '
             'and for complete rules the moment sum rule mu_0..mu_4, which pins mu_0).  The branch is derived from the '
             'parameters with main.cpp\'s rule (the program does not print it).  Refused runs of the cases meant to '
             'be refused (exit 2: mu_0 beyond 2^(+-2^24)) are counted separately, not as failures; a refusal of any '
             'other case, or such a case not refused, is a failure.'
             % (env.get('generated_utc', '?'), exe.get('path', '?'), (exe.get('sha256') or '?')[:16],
                (env.get('flint') or {}).get('python_flint', '?')), '',
             '**%d runs: %d passed (%d certified), %d refused, %d failed.**  %d weights and %d nodes checked; '
             '%d sum rules verified.' % (tot['runs'], tot['passed'], tot['certified'], tot['refused'], tot['failed'],
                            tot['weights_checked'], tot['nodes_checked'], tot['sum_rules_verified']), '',
             '## By normalization branch', '',
             '| Branch (main.cpp rule) | distinct (alpha, beta) | of them verified | runs (all-roots + -k) | '
             'weights checked | sum rules verified | passed | certified | refused | failed | closed form = Arb mu_0 | '
             'max program wall (s) |',
             '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']

    def row(label, v, closed):
        return '| %s | %d | %d | %d (%d + %d) | %d | %d | %d | %d | %d | %d | %s | %s |' % (
            label, v['distinct_pairs'], v['pairs_verified'], v['runs'], v['all_roots_runs'], v['k_runs'],
            v['weights_checked'], v['sum_rules_verified'], v['passed'], v['certified'], v['refused'], v['failed'],
            '%d/%d' % (v['closed_form_identity_agrees'], v['cases']) if closed else '-', _fmt_s(v['wall_s_max']))

    for b in BRANCHES:
        lines.append(row(BRANCH_LABELS[b], s['by_branch'][b], b.startswith('closed')))
    lines.append(row('**all**', tot, False))
    lines += ['', '## lnGamma path: features', '',
              '| Feature (lnGamma cases only) | distinct (alpha, beta) | of them verified | runs | weights checked | '
              'passed | refused | failed |', '|---|---:|---:|---:|---:|---:|---:|---:|']
    for f in FEATURES:
        v = s['lngamma_features'][f]
        if v['cases']:
            lines.append('| %s | %d | %d | %d | %d | %d | %d | %d |' % (FEATURE_LABELS[f], v['distinct_pairs'],
                                                                      v['pairs_verified'], v['runs'],
                                                                 v['weights_checked'], v['passed'], v['refused'],
                                                                 v['failed']))
    lines += ['', '## Expected refusals (exit 2, "-w: the weights are out of range")', '']
    if s['refused_cases']:
        for x in s['refused_cases']:
            lines.append('- %s (alpha = %s, beta = %s): %d of %d runs refused (%s); estimated log2 mu_0 = %.1f, '
                         'the cap is 2^24 = %d%s' % (
                             x['case'], x['alpha'], x['beta'], x['refused_runs'], x['runs'], ', '.join(x['runs_text']),
                             x['log2_mu0_estimate'], W_EXP_MAX,
                             '' if x['all_as_predicted'] else ' -- NOT predicted by the estimate'))
    else:
        lines.append('None.')
    lines += ['', '## Failures', '']
    if s['failed_runs'] or s['closed_form_identity_disagreements']:
        for ce in report['cases']:
            for r in _case_runs(ce):
                if r['outcome'] == 'failed':
                    lines.append('- `%s` (%s): exit %s, status %s: %s' % (r['args'], ce['id'], r['exit_code'],
                                                                          r['status'], r.get('reason')))
        for cid in s['closed_form_identity_disagreements']:
            lines.append('- %s: the closed form disagrees with Arb\'s mu_0' % cid)
    else:
        lines.append('None.')
    lines += ['', '## Cases', '',
              '| Case | alpha | beta | branch | s+1 | lnGamma regions (alpha+1, beta+1, s+2) | runs | passed | '
              'refused | failed | log2 mu_0 (est.) |', '|---|---|---|---|---|---|---:|---:|---:|---:|---:|']
    short = {'decreasing': 'dec', 'increasing': 'inc', 'straddles-x0': 'x0'}
    for ce in report['cases']:
        runs = _case_runs(ce)
        regions = ', '.join(short[ce['lngamma_args'][k]] for k in ('alpha+1', 'beta+1', 's+2')) \
            if ce['lngamma_args'] else '-'
        lines.append('| %s | `%s` | `%s` | %s | %s | %s | %d | %d | %d | %d | %.6g |' % (
            ce['id'], ce['a_text'], ce['b_text'] if ce['b_text'] is not None else '(= alpha)', ce['branch'],
            {1: '>0', 0: '=0', -1: '<0'}[ce['s_plus_1_sign']], regions, len(runs),
            sum(r['outcome'] == 'passed' for r in runs), sum(r['outcome'] == 'refused' for r in runs),
            sum(r['outcome'] == 'failed' for r in runs), ce['log2_mu0_estimate']))
    return '\n'.join(lines) + '\n'


# ---------------------------------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--exe', help='JacobiRoots executable (default: the pinned build if present, else JACOBI_EXE, '
                                  'else build directories of this checkout)')
    ap.add_argument('--outdir', default=str(DEFAULT_OUTDIR), help='output directory (default: %(default)s)')
    ap.add_argument('--quick', action='store_true', help='a subset: one or two pairs per branch, no heavy cases')
    ap.add_argument('--cases', help='comma-separated case ids (overrides --quick)')
    ap.add_argument('--timeout', type=float, default=DEFAULT_TIMEOUT_S, help='per program run (s)')
    ap.add_argument('--check-timeout', type=float, default=0.0,
                    help='run each check in a child process killed after this many seconds (default 0: in this '
                         'process, no limit)')
    ap.add_argument('--list', action='store_true', help='list the cases with their branches and exit')
    ns = ap.parse_args(argv)

    cases = selected_cases(ns.quick, NR._id_list(ns.cases))
    if ns.list:
        for c in cases:
            info = classify(c.a, c.b)
            print('%-32s %-17s a=%s b=%s runs=%d%s' % (c.id, info['branch'], info['alpha'], info['beta'],
                                                       len(c.runs()), ' heavy' if c.heavy else ''))
        return 0
    exe = ns.exe or NR.discover_executable()
    if not exe or not pathlib.Path(exe).is_file():
        print('normalization_sweep: no executable (use --exe)', file=sys.stderr)
        return 2
    outdir = pathlib.Path(ns.outdir)
    runs_dir = outdir / 'runs'
    runs_dir.mkdir(parents=True, exist_ok=True)
    t_start = time.perf_counter()
    report = {'schema_version': 1, 'tool': 'reproducibility.normalization_sweep',
              'configuration': {'quick': ns.quick, 'cases': [c.id for c in cases], 'grid': [list(g) for g in GRID],
                                'timeout_s': ns.timeout, 'check_timeout_s': ns.check_timeout or None,
                                'full_limit': NR.DEFAULT_FULL_LIMIT, 'sample_seed': SAMPLE_SEED},
              'environment': NR.environment_metadata(exe), 'cases': []}
    for c in cases:
        info = classify(c.a, c.b)
        ce = {'id': c.id, 'a_text': c.a, 'b_text': c.b, 'note': c.note, 'heavy': c.heavy, **info, 'runs': []}
        if info['closed_form']:
            ce['closed_form_identity'] = closed_form_identity(Fraction(info['alpha']), Fraction(info['beta']), info)
        for spec in c.runs():
            r = run_one(exe, c, info, spec, runs_dir, ns.timeout, ns.check_timeout)
            ce['runs'].append(r)
            brief = r.get('check_brief') or {}
            NR.log('%-32s %-12s %-8s exit=%s %-20s %6.2fs weights=%s sum_rule=%s' % (
                c.id, r['run'], r['outcome'].upper(), r['exit_code'], r['status'] or '-', r['wall_s'],
                brief.get('weights_checked', '-'),
                brief.get('sum_rule_verified', '-') if r['mode'] == 'all' else 'n/a'))
        report['cases'].append(ce)
    report['summary'] = summarize(report['cases'])
    report['summary']['elapsed_s'] = time.perf_counter() - t_start
    report['finished_utc'] = datetime.now(timezone.utc).isoformat(timespec='seconds')
    NR._atomic_write(outdir / 'normalization-sweep.json',
                     json.dumps(NR.jsonable(report), indent=1, allow_nan=False) + '\n')
    NR._atomic_write(outdir / 'normalization-sweep.md', markdown(report))
    tot = report['summary']['total']
    NR.log('%d distinct pairs (%d verified), %d runs: %d passed (%d certified), %d refused, %d failed; '
           '%d weights checked; %.0f s'
           % (tot['distinct_pairs'], tot['pairs_verified'], tot['runs'], tot['passed'], tot['certified'],
              tot['refused'], tot['failed'], tot['weights_checked'], report['summary']['elapsed_s']))
    return 0 if report['summary']['all_passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
