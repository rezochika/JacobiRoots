"""Independent exact checker for zeros of Jacobi polynomials P_n^(alpha,beta), alpha, beta > -1.

Shares nothing with main.cpp: it uses the classical non-monic three-term recurrence in exact integers.
With alpha = A/Q, beta = B/Q and x = u/v the integer sequence T_0..T_n below equals P_k(x) times positive
integers, so the sign changes of T_0..T_n count the zeros of P_n above x, and T_n = 0 means x is a zero.
"""
from fractions import Fraction
from math import lcm
import re


def parse_rational(s):
    """'3/2', '-1/2', '1.5', '5' -> Fraction (the program's -a/-b syntax)."""
    s = s.strip()
    if '/' in s:
        p, q = s.split('/')
        return Fraction(int(p), int(q))
    return Fraction(s)


def common(alpha, beta):
    """alpha = A/Q, beta = B/Q over a common denominator."""
    Q = lcm(alpha.denominator, beta.denominator)
    return alpha.numerator * (Q // alpha.denominator), beta.numerator * (Q // beta.denominator), Q


def sturm_ints(n, A, B, Q, u, v):
    """T_0..T_n at x = u/v (v > 0): P_k(x) times positive integers.

    P_0 = 1,  P_1 = ((alpha+beta+2) x + alpha - beta) / 2, and for k >= 2 (s = alpha + beta)
      2k(k+s)(2k+s-2) P_k = (2k+s-1)[(2k+s)(2k+s-2) x + alpha^2 - beta^2] P_{k-1} - 2(k+alpha-1)(k+beta-1)(2k+s) P_{k-2}.
    Multiplied by Q^3 v and with x = u/v:
      c1 P_k = (c2 u + c3 v) P_{k-1} - c4 v P_{k-2},  c1 = 2k(kQ+A+B)((2k-2)Q+A+B) Q v > 0,
      c2 = ((2k-1)Q+A+B)(2kQ+A+B)((2k-2)Q+A+B), c3 = ((2k-1)Q+A+B)(A^2-B^2), c4 = 2((k-1)Q+A)((k-1)Q+B)(2kQ+A+B).
    T_k = s_k P_k with s_0 = 1, s_1 = 2Qv, s_k = s_{k-1} c1_k (k >= 2).  Multiplying the recurrence by s_{k-1}:
      T_k = (c2 u + c3 v) T_{k-1} - c4 v r_{k-1} T_{k-2},  r_{k-1} = s_{k-1}/s_{k-2}  (r_1 = 2Qv, r_k = c1_k for k >= 2).
    Check (Legendre, k = 2, Q = 1, A = B = 0): T_2 = 48 u^2 - 16 v^2, proportional to P_2 = (3x^2 - 1)/2.
    """
    T = [1, (A + B + 2 * Q) * u + (A - B) * v]
    r_prev = 2 * Q * v                                   # r_1
    for k in range(2, n + 1):
        c1 = 2 * k * (k * Q + A + B) * ((2 * k - 2) * Q + A + B) * Q * v
        c2 = ((2 * k - 1) * Q + A + B) * (2 * k * Q + A + B) * ((2 * k - 2) * Q + A + B)
        c3 = ((2 * k - 1) * Q + A + B) * (A * A - B * B)
        c4 = 2 * ((k - 1) * Q + A) * ((k - 1) * Q + B) * (2 * k * Q + A + B)
        T.append((c2 * u + c3 * v) * T[-1] - c4 * v * r_prev * T[-2])
        r_prev = c1                                      # r_k
    return T[:n + 1]


def count_above(n, A, B, Q, x):
    """Number of zeros of P_n strictly greater than the Fraction x."""
    T = sturm_ints(n, A, B, Q, x.numerator, x.denominator)
    changes, prev = 0, 1
    for t in T:
        if t != 0:
            if (t > 0) != (prev > 0):
                changes += 1
            prev = t
    return changes


def is_zero(n, A, B, Q, x):
    return sturm_ints(n, A, B, Q, x.numerator, x.denominator)[n] == 0


def count_at_least(n, A, B, Q, x):
    """Number of zeros of P_n greater than or equal to x."""
    return count_above(n, A, B, Q, x) + (1 if is_zero(n, A, B, Q, x) else 0)


def round_away(x, d):
    """sign(x) * floor(|x| 10^d + 1/2) as an integer (the printed value times 10^d)."""
    m = (abs(x) * 10 ** d + Fraction(1, 2)).__floor__()
    return -m if x < 0 else m


def check_root(n, alpha, beta, l, value, radius, d):
    """Verifies one printed line 'root[l] = value  radius <= radius' at d digits.

    Returns a list of failure descriptions (empty when the line is correct):
      1. the l-th largest zero z_l (l = 0 largest) lies in [value - radius, value + radius];
      2. value has exactly d decimals and is z_l correctly rounded half away from zero.
    """
    if re.fullmatch(r'-?(?:0|[1-9][0-9]*)\.[0-9]{%d}' % d, value) is None:
        return ['%r must be a decimal with exactly %d fractional digits' % (value, d)]
    X = Fraction(value)
    if X == 0 and value.startswith('-'):
        return ['zero must be printed without a minus sign']
    A, B, Q = common(alpha, beta)
    r = Fraction(radius)
    fails = []
    if count_at_least(n, A, B, Q, X - r) < l + 1 or count_above(n, A, B, Q, X + r) > l:
        fails.append('zero %d is not in [%s - %s, %s + %s]' % (l, value, radius, value, radius))
    h = Fraction(1, 2 * 10 ** d)
    if X > 0:
        ok = count_at_least(n, A, B, Q, X - h) >= l + 1 and count_at_least(n, A, B, Q, X + h) <= l
    elif X < 0:
        ok = count_above(n, A, B, Q, X - h) >= l + 1 and count_above(n, A, B, Q, X + h) <= l
    else:
        ok = count_above(n, A, B, Q, -h) >= l + 1 and count_at_least(n, A, B, Q, h) <= l
    if not ok:
        fails.append('%s is not zero %d correctly rounded to %d decimals' % (value, l, d))
    return fails


def check_output(n, alpha, beta, roots, d, expected_indices=None):
    """Checks parsed roots and their labels; single-root runs must supply expected_indices.

    The default is every positive root in symmetric mode, or every root in general mode.
    """
    roots = list(roots)
    expected = list(range(n // 2 if alpha == beta else n)) if expected_indices is None else list(expected_indices)
    indices = [root[0] for root in roots]
    fails = []
    if not roots or indices != expected:
        fails.append('root indices %s do not match expected %s' % (indices, expected))
    for l, value, radius in roots:
        fails += check_root(n, alpha, beta, l, value, radius, d)
    return fails
