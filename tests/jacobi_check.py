"""Independent exact checker for zeros of Jacobi polynomials P_n^(alpha,beta), alpha, beta > -1.

Shares nothing with main.cpp: it uses the classical non-monic three-term recurrence in exact integers.
With alpha = A/Q, beta = B/Q and x = u/v the integer sequence T_0..T_n below equals P_k(x) times positive
integers, so the sign changes of T_0..T_n count the zeros of P_n above x, and T_n = 0 means x is a zero.
"""
from fractions import Fraction
from math import comb, factorial, isqrt, lcm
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


def check_output(n, alpha, beta, roots, d, expected_indices=None, with_middle=False):
    """Checks parsed roots and their labels; single-root runs must supply expected_indices.

    The default is every positive root in symmetric mode, or every root in general mode; with_middle (-w, odd n,
    alpha = beta) adds the zero 0 with index n // 2.
    """
    roots = list(roots)
    expected = list(range(n // 2 if alpha == beta else n)) if expected_indices is None else list(expected_indices)
    if with_middle:
        expected.append(n // 2)
    indices = [root[0] for root in roots]
    fails = []
    if not roots or indices != expected:
        fails.append('root indices %s do not match expected %s' % (indices, expected))
    for l, value, radius in roots:
        fails += check_root(n, alpha, beta, l, value, radius, d)
    return fails


# ---------------------------------------------------------------- Gauss-Jacobi weights (-w)
# Independent of main.cpp: Szego's classical form w = C_n / ((1 - x^2) P_n'(x)^2) with the standard normalisation of
# P_n (classical recurrence, exact Fractions), exact mu_0 = int (1-x)^a (1+x)^b dx where it is rational or a rational
# multiple of pi or of sqrt(2), exact moments, and rounding to d significant digits.

# pi to 120 decimals; pi - PI120 is in (0, 10^-120)
PI120 = Fraction('3.14159265358979323846264338327950288419716939937510'
                 '58209749445923078164062862089986280348253421170679'
                 '82148086513282306647')
PI_BOUNDS = (PI120, PI120 + Fraction(1, 10 ** 120))
_S2 = isqrt(2 * 10 ** 240)                                        # sqrt(2) in [_S2, _S2 + 1) / 10^120
SQRT2_BOUNDS = (Fraction(_S2, 10 ** 120), Fraction(_S2 + 1, 10 ** 120))
WEIGHT_RE = re.compile(r'(\d)(?:\.(\d+))?e([+-])(\d{2,})')


def pochhammer(a, k):
    r = Fraction(1)
    for i in range(k):
        r *= a + i
    return r


def szego_ratio(n, alpha, beta):
    """C_n / mu_0 = (alpha+1)_n (beta+1)_n / (n! (alpha+beta+2)_{n-1}), rational for every rational alpha, beta."""
    return pochhammer(alpha + 1, n) * pochhammer(beta + 1, n) / (factorial(n) * pochhammer(alpha + beta + 2, n - 1))


def _gamma_half(m):
    """Gamma(m + 1/2) / sqrt(pi) for an integer m >= 0."""
    return Fraction(factorial(2 * m), 4 ** m * factorial(m))


def mu0_bounds(alpha, beta):
    """(lo, hi) enclosing mu_0 = 2^(s+1) Gamma(alpha+1) Gamma(beta+1) / Gamma(s+2): exact for integer alpha, beta; from
    PI_BOUNDS for two half-integers; from SQRT2_BOUNDS for an integer and a half-integer; None otherwise."""
    alpha, beta = Fraction(alpha), Fraction(beta)
    s = alpha + beta
    if alpha.denominator == 1 and beta.denominator == 1:
        mu = Fraction(2 ** int(s + 1) * factorial(int(alpha)) * factorial(int(beta)), factorial(int(s + 1)))
        return mu, mu
    if alpha.denominator == 2 and beta.denominator == 2:             # then s is an integer >= -1
        r = Fraction(2) ** int(s + 1) * _gamma_half(int(alpha + Fraction(1, 2))) * _gamma_half(int(beta + Fraction(1, 2)))
        r /= factorial(int(s + 1))
        return r * PI_BOUNDS[0], r * PI_BOUNDS[1]
    if {alpha.denominator, beta.denominator} == {1, 2}:              # 2^(s+1) = 2^(s+1/2) sqrt(2); sqrt(pi) cancels
        a, b = (alpha, beta) if alpha.denominator == 1 else (beta, alpha)   # mu_0 is symmetric in alpha, beta
        r = Fraction(2) ** int(s + Fraction(1, 2)) * factorial(int(a)) * _gamma_half(int(b + Fraction(1, 2)))
        r /= _gamma_half(int(s + Fraction(3, 2)))                    # Gamma(s + 2) / sqrt(pi), s + 2 = (s + 3/2) + 1/2
        return r * SQRT2_BOUNDS[0], r * SQRT2_BOUNDS[1]
    return None


def jacobi_value_and_derivative(n, alpha, beta, x):
    """P_n^(alpha,beta)(x) and P_n'(x) in the standard normalisation, exactly, by the classical recurrence
    2k(k+s)(2k+s-2) P_k = (2k+s-1)[(2k+s)(2k+s-2) x + a^2 - b^2] P_{k-1} - 2(k+a-1)(k+b-1)(2k+s) P_{k-2}."""
    a, b, x = Fraction(alpha), Fraction(beta), Fraction(x)
    s = a + b
    p0, d0 = Fraction(1), Fraction(0)
    p1, d1 = ((s + 2) * x + a - b) / 2, (s + 2) / 2
    if n == 0:
        return p0, d0
    for k in range(2, n + 1):
        c1 = 2 * k * (k + s) * (2 * k + s - 2)
        c2 = (2 * k + s - 1) * ((2 * k + s) * (2 * k + s - 2) * x + a * a - b * b)
        c3 = (2 * k + s - 1) * (2 * k + s) * (2 * k + s - 2)
        c4 = 2 * (k + a - 1) * (k + b - 1) * (2 * k + s)
        p0, p1, d0, d1 = p1, (c2 * p1 - c4 * p0) / c1, d1, (c2 * d1 + c3 * p1 - c4 * d0) / c1
    return p1, d1


def round_sig(x, d):
    """(m, e) with x ~ m 10^(e-d+1), 10^(d-1) <= m < 10^d, rounded half away from zero (x > 0)."""
    x = Fraction(x)
    e = ((x.numerator.bit_length() - x.denominator.bit_length()) * 30103) // 100000      # not str(): 4300-digit cap
    while Fraction(10) ** e > x:
        e -= 1
    while Fraction(10) ** (e + 1) <= x:
        e += 1
    m = (x * Fraction(10) ** (d - 1 - e) + Fraction(1, 2)).__floor__()
    if m == 10 ** d:
        m, e = 10 ** (d - 1), e + 1
    return m, e


def parse_weight(text, d):
    """'2.369268851e-01' -> (m, e) and the exact value; None if the format is not d significant digits."""
    g = WEIGHT_RE.fullmatch(text)
    if not g or len(g.group(1) + (g.group(2) or '')) != d or (d > 1) != (g.group(2) is not None):
        return None
    m, e = int(g.group(1) + (g.group(2) or '')), int(g.group(4)) * (-1 if g.group(3) == '-' else 1)
    return (m, e), m * Fraction(10) ** (e - d + 1)


def _zero_bracket(n, alpha, beta, l, width):
    """[lo, hi] containing exactly the l-th largest zero, narrower than width, by exact Sturm counts."""
    A, B, Q = common(Fraction(alpha), Fraction(beta))
    lo, hi = Fraction(-1), Fraction(1)
    while hi - lo >= width:
        mid = (lo + hi) / 2
        if count_above(n, A, B, Q, mid) > l:
            lo = mid
        elif count_at_least(n, A, B, Q, mid) > l:                  # mid is the zero itself
            return mid, mid
        else:
            hi = mid
    return lo, hi


def check_weight(n, alpha, beta, l, text, radius_text, d, middle=False, cap=6):
    """Verifies 'weight[l] = text  radius <= radius_text' (l = 0 the largest zero; middle: the zero 0 of odd n,
    alpha = beta).  Returns (failures, inconclusive): inconclusive if mu_0 is not available here, for alpha = beta =
    -1/2 off the middle, or if the result could not be decided after cap refinements (never a failure)."""
    alpha, beta = Fraction(alpha), Fraction(beta)
    parsed = parse_weight(text, d)
    if parsed is None:
        return ['weight %d: %r is not %d significant digits' % (l, text, d)], False
    printed, value = parsed
    radius = Fraction(radius_text)
    mu = mu0_bounds(alpha, beta)
    if mu is None:
        return [], True
    ratio = szego_ratio(n, alpha, beta)

    def weights_at(x):
        _, dp = jacobi_value_and_derivative(n, alpha, beta, x)
        return [ratio * m / ((1 - x * x) * dp * dp) for m in mu]

    def unanimous(vals):          # one rounding at every end, and all inside the radius or all outside on one side
        v0, v1 = min(vals), max(vals)
        return len({round_sig(v, d) for v in vals}) == 1 and (value - radius <= v0 and v1 <= value + radius
                                                              or v1 < value - radius or v0 > value + radius)

    A1, B1, Q1 = common(alpha + 1, beta + 1)                   # P_n' = (n+s+1)/2 P_{n-1}^(alpha+1,beta+1)

    def slope(x):                                              # g = (1 - x^2) P'^2 has g' = 2 P' slope(x) by the ODE
        p, dp = jacobi_value_and_derivative(n, alpha, beta, x)
        return ((alpha + beta + 1) * x + alpha - beta) * dp - n * (n + alpha + beta + 1) * p

    # w = C_n / g is monotone on [lo, hi] (lo == hi: the zero itself) if -1 < lo, hi < 1, P' has no zero there (Sturm)
    # and slope(lo), slope(hi) agree in sign: g vanishes at -1, 1 and the n-1 zeros of P', so slope (degree n) has
    # exactly one zero, a simple one, between consecutive ones.  slope(z) = ((s+1) z + alpha - beta) P'(z) at a zero z
    # of P_n: for alpha = beta = -1/2 it vanishes at every zero, so no bracket around an (irrational) zero is decided.
    def monotone(lo, hi):
        return lo == hi or (-1 < lo and hi < 1 and slope(lo) * slope(hi) > 0 and
                            count_at_least(n - 1, A1, B1, Q1, lo) == count_above(n - 1, A1, B1, Q1, hi))

    if middle:
        values = weights_at(Fraction(0))                       # w is even at 0: evaluate there, not on a bracket
    elif alpha == beta == Fraction(-1, 2):                     # w is stationary at every zero: not decided here
        return [], True
    else:
        width = Fraction(1, 2 ** (4 * d + 8))
        for _ in range(cap):
            lo, hi = _zero_bracket(n, alpha, beta, l, width)
            if monotone(lo, hi):
                values = weights_at(lo) + weights_at(hi)
                if unanimous(values):
                    break
            width /= 2 ** (4 * d)
        else:
            return [], True
    fails = []
    if {round_sig(v, d) for v in values} != {printed}:
        fails.append('weight %d: %s is not correctly rounded to %d significant digits' % (l, text, d))
    if any(abs(v - value) > radius for v in values):
        fails.append('weight %d: the radius %s does not contain the weight' % (l, radius_text))
    return fails, False


def moments_exact(alpha, beta, jmax):
    """m_j = int x^j (1-x)^alpha (1+x)^beta dx, j = 0 .. jmax, for integers alpha, beta >= 0."""
    a, b = int(alpha), int(beta)
    poly = [Fraction(0)] * (a + b + 1)                             # (1-x)^a (1+x)^b, ascending
    for i in range(a + 1):
        for j in range(b + 1):
            poly[i + j] += comb(a, i) * (-1) ** i * comb(b, j)
    return [sum(c * Fraction(2, i + j + 1) for i, c in enumerate(poly) if (i + j) % 2 == 0) for j in range(jmax + 1)]


def normalized_moments(alpha, beta, jmax):
    """m_j / m_0 for any rational alpha, beta: t = (1+x)/2 ~ Beta(beta+1, alpha+1), E[t^i] = prod_{l<i} (beta+1+l)/(s+2+l)."""
    a, b = Fraction(alpha), Fraction(beta)
    et = [Fraction(1)]
    for i in range(1, jmax + 1):
        et.append(et[-1] * (b + i) / (a + b + 1 + i))
    return [sum(comb(j, i) * 2 ** i * (-1) ** (j - i) * et[i] for i in range(j + 1)) for j in range(jmax + 1)]


def _ipow(lo, hi, j):
    """[lo, hi]^j as an interval."""
    if j == 0:
        return Fraction(1), Fraction(1)
    cands = [lo ** j, hi ** j]
    if j % 2 == 0 and lo <= 0 <= hi:
        return Fraction(0), max(cands)
    return min(cands), max(cands)


def full_rule(roots, weights, symmetric):
    """[(x, rho, w, r)] for all zeros: the printed rows, and for alpha = beta the mirror images of the positive zeros."""
    rule = [(Fraction(x), Fraction(rx), parse_weight(w, len(w.split('e')[0].replace('.', '')))[1], Fraction(rw))
            for (_, x, rx), (_, w, rw) in zip(roots, weights)]
    if symmetric:
        rule += [(-x, rx, w, rw) for x, rx, w, rw in rule if x != 0]
    return rule


def check_moments(rule, alpha, beta, n):
    """Moment inclusion for the full rule, j = 0 .. 2n-1: exact moments (integer alpha, beta), the sum rule sum w = mu_0
    (wherever mu0_bounds knows mu_0) and normalized moments (any rational alpha, beta).  Returns a list of failures."""
    fails = []
    jmax = 2 * n - 1
    sums = []
    for j in range(jmax + 1):
        lo = hi = Fraction(0)
        for x, rx, w, rw in rule:
            pl, ph = _ipow(x - rx, x + rx, j)
            prods = [(w - rw) * pl, (w - rw) * ph, (w + rw) * pl, (w + rw) * ph]
            lo, hi = lo + min(prods), hi + max(prods)
        sums.append((lo, hi))
    a, b = Fraction(alpha), Fraction(beta)
    if a.denominator == 1 and b.denominator == 1:
        for j, m in enumerate(moments_exact(a, b, jmax)):
            if not sums[j][0] <= m <= sums[j][1]:
                fails.append('moment %d: %s not in the rule interval' % (j, m))
    s0lo, s0hi = sums[0]
    mu = mu0_bounds(a, b)                                          # j = 0 (x^0 = 1 exactly): the sum of the weights
    if mu is not None and not (s0lo <= mu[1] and mu[0] <= s0hi):
        fails.append('sum rule: the rule interval [%s, %s] does not meet mu_0 [%s, %s]' % (s0lo, s0hi, mu[0], mu[1]))
    for j, m in enumerate(normalized_moments(a, b, jmax)):
        lo, hi = sums[j]
        q = [lo / s0lo, lo / s0hi, hi / s0lo, hi / s0hi]
        if not min(q) <= m <= max(q):
            fails.append('normalized moment %d: %s not in the rule interval' % (j, m))
    return fails
