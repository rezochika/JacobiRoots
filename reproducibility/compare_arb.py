"""Native comparison of JacobiRoots with the closest certified Arb/FLINT routes (zeros AND Gauss weights).

Both sides deliver the same certified, correctly rounded product: every node to D decimal places and every
Gauss-Jacobi weight to D significant digits, both rounded half away from zero.

Route L (Legendre, a = b = 0)
    JacobiRoots  '-n N -d D -w -j 1 -q' (all roots) or '-n N -k K -d D -w -j 1 -q' (one root), whole process.
    Arb          python-flint arb.legendre_p_root(n, k, weight=True) (Johansson-Mezzarobba) for the same indices,
                 starting at prec = ceil(D log2 10) + 30 bits; the indices whose node or weight ball does not decide
                 its rounding are recomputed at doubled precision until every ball decides.
Route G (general rational a, b; all roots)
    JacobiRoots  '-n N -a A -b B -d D -w -j 1 -q', whole process.
    FLINT/Arb    (1) construction: P_n^(a,b) exactly (fmpq_poly, DLMF 18.9.1 recurrence), its primitive integer
                 polynomial p = P_n * lc(p) / k_n, with k_n = prod_{j=1..n} (n+a+b+j) / (2^n n!) checked against
                 the recurrence's leading coefficient;
                 (2) isolation: FLINT's arb_fmpz_poly_real_roots on p (ctypes; python-flint does not wrap it) at
                 prec = ceil(D log2 10) + 30, doubled until n disjoint balls are returned and each selected one
                 decides its D-place rounding. For a == b the selected zeros are the positive ones (checked to lie
                 above 0; for odd n the middle ball must contain 0, and the zero 0 is exact). Isolating the
                 half-degree q of p(x) = x^e q(x^2) (e = n mod 2) instead is no faster with FLINT 3.6.0 (best of 3
                 at 197 bits for (a, n) = (3/2, 200), (-1/2, 201), (0, 400), (3/2, 400): 70, 71, 683, 595 ms for q
                 against 71, 67, 540, 575 ms for p);
                 (3) weights in Arb ball arithmetic by Szego's formula w = K_n / ((1 - x^2) P_n'(x)^2),
                 K_n = 2^(a+b+1) G(n+a+1) G(n+b+1) / (G(n+a+b+1) G(n+1)), P_n' = (k_n / lc(p)) p'. With C =
                 K_n (lc(p) / k_n)^2: w = C / ((1 - x^2) p'(x)^2), on R = p. For a == b they use the symmetry, as
                 JacobiRoots does: R = q at y = x^2 (the ball [A, B] 2^E of a positive zero maps exactly to
                 [A^2, B^2] 2^2E), w = C / (4 (1 - y) y^(e+1) q'(y)^2), and w = C / q(0)^2 at the zero 0. R' is
                 evaluated by FLINT's ball Horner on the exact integer polynomial (arb_fmpz_poly_evaluate_arb) in
                 mean-value form R'(c) + R''(Y) [-r, r] over the root ball Y = [c - r, c + r]. Horner loses bits to
                 cancellation;
                 the working precision starts at ceil(D log2 10) + 30 + L + bitlength(deg R) + 1, where
                 L = log2(sum_j j |R_j|) - log2(C / mu_0) / 2 bounds the bits lost at any zero (|R'| >= the
                 square root of C / mu_0 there, because every weight is below mu_0 = int (1-x)^a (1+x)^b dx), and is
                 doubled for the weights that still do not decide their D-significant-digit rounding. A root ball
                 is refined only when its width, not the rounding error, limits the weight ball: by default
                 (--g-refine newton) by point Newton steps on R, certified again by an exact sign change of R at
                 two dyadic points inside the previous certified ball (which contains exactly one zero);
                 --g-refine reisolate instead repeats the isolation at the higher precision.
                 Route G decides a node that is an exact decimal tie (e.g. the zero 1/4 of P_2^(7/10,-1/2) at
                 D = 1) only if real_roots happens to return the exact dyadic ball (FLINT 3.6.0 does at 2176
                 bits, the 7th attempt); ball code has no rigorous tie test. No grid case has a tie.
Route S (general rational a, b; ONE node and its weight, from scratch)
    JacobiRoots  '-n N -a A -b B -k K -d D -w -j 1 -q', whole process.
    Arb          the strongest certified generic route we know for a single zero, written as Python user code on
                 python-flint, in the same environment as the independent checker and with its machinery
                 (arb_reference.py: DLMF ratio recurrence in ball arithmetic, Sturm counts, Newton, proofs, Szego
                 weights, exact rounding), imported, not copied, and NO start value from JacobiRoots:
                 (0) the recurrence coefficients of P_n^(a,b) (used by every count and Newton step) cached once as
                 exact Arb numbers (arb of a Python integer is exact), for n - 1 <= --s-cache-steps (default
                 S_CACHE_STEPS = 2^24: every grid case; n = 10^6: 0.4 GB, 10^7: 3.7 GB). arb_reference itself keeps
                 them only up to 2^15 steps and otherwise regenerates them as Python integers in every pass, which
                 measured 2.2-2.5x slower per pass at n = 10^6 and 10^7. The weight's family (a+1, b+1), used by one
                 pass unless the weight needs a refinement, is generated per pass (caching it would cost as much);
                 (1) bracketing: from [-1, 1] (V = n, 0), Sturm counts V(x) = #zeros > x at exact dyadic points, at
                 64 + 16 + guard bits (arb_reference's guard grows with n), until V(lo) = K + 1 and V(hi) = K, then
                 two more halvings (S_EXTRA_HALVINGS). --s-bracket angle (default): cuts in the angle t = arccos(x)/pi
                 aimed by linear interpolation of the counts at the gap next to zero K (the zeros of every orthogonal
                 polynomial family on [-1, 1] are equidistributed in t asymptotically; no Jacobi asymptotics), with a
                 halving of the angle bracket after an aimed cut that missed and after isolation: 1-2 counts isolate
                 the zero for (a, b) = (1/3, -1/4) at every tested n and K. --s-bracket x: plain bisection in x
                 (about log2 n counts inside, 2 log2 n near the ends);
                 (2) Newton from the midpoint with precision doubling (each step at the precision of the bits it is
                 predicted to deliver), until one more step at the proof precision suffices; a restart after one
                 more halving if an iterate escapes or stalls;
                 (3) proof: Reference.locate -- that last Newton step, then Sturm counts at exact dyadics x* -/+ 2^-E
                 with E = arb_reference's start_bits(weight=True) (bisection inside the isolating bracket otherwise);
                 (4) the D-place rounding of the node decided exactly (a rounding boundary inside the enclosure costs
                 one more count), the Szego weight w = K_n / ((1 - x^2) P_n'(x)^2) with K_n from Arb lgamma, and its
                 D-significant-digit rounding, refining E and the precision until decided.
                 Exact decimal ties are out of scope: a weight on a rounding boundary is never decided, and a node on
                 one only for n <= 2000, where arb_reference evaluates P_n exactly (no grid case has a tie). Every
                 recurrence pass (a count, a Newton step, the weight's ratio product: each O(n)) is counted per phase.
                 Route S's time per recurrence step depends little on the precision (the untimed cross-check run
                 also times one count at the bracketing and at the proof precision): it is mostly interpreter and
                 python-flint call overhead (about four calls per step), so its times measure this implementation,
                 and its implementation-independent cost is the pass count, which the report shows first.

Timing (medians of R fresh processes; R = 5 if the first run took < 10 s, else 3; --repeat overrides)
    JacobiRoots: whole process (perf_counter around process start .. exit, as seen by this parent).
    Arb/FLINT: a fresh worker process per run. 'compute' = perf_counter around the library calls (L: the
    legendre_p_root calls of all attempts; G: construction + isolation + weights of all attempts), excluding
    interpreter start, 'import flint', and the exact rounding decisions (reported separately as 'exact_checks';
    S: coefficient cache + bracketing + Newton + proof + weight of all rounds, including the counts that decide a
    node's rounding);
    'process' = the whole worker process as seen by the parent: interpreter start-up, importing this module,
    'import flint' (route G: also loading libflint through ctypes and its layout self-check), compute, the exact
    rounding decisions, and interpreter teardown; every part is timed and tabulated. On Windows the worker runs
    on the base interpreter of a venv (the venv python.exe is a launcher that would add its own start-up and
    hide the child's CPU time and memory).
    Start-up baselines (context, never subtracted from the timings): a trivial JacobiRoots run
    ('-n 2 -d 1 -w -j 1 -q'), an empty worker interpreter and one with 'import flint'. A time below twice its side's
    baseline is marked as start-up dominated, and the ratio 'JacobiRoots net of start-up vs Arb compute' =
    (JacobiRoots - its baseline) / Arb compute is given only where JacobiRoots is not start-up dominated.
    Before each timed run the parent waits until system-wide CPU busy over 1 s is below --load-threshold
    (default 15 % of all logical CPUs; Windows GetSystemTimes, Linux /proc/stat); --no-load-wait skips it. A
    run that starts without reaching the threshold (after --load-max-wait) is kept in the JSON but replaced by
    another run (up to twice the repeats in all) and left out of the medians; if no run of a side reaches the
    threshold, that side's medians use all its runs and the case is flagged. The busy % during every run (which
    includes the measured process itself) is reported per case. Both sides use one core: every JacobiRoots
    invocation explicitly requests -j 1 (including the startup baseline and already-serial -k cases); the worker
    sets flint ctx.threads = 1. Select a build supporting -j with --exe; historical builds need their historical
    comparison harness (see reproducibility/README.md). The process CPU time / wall ratio is
    reported only for runs of at least 0.5 s (Windows process CPU time has a 15.6 ms granularity).

Correctness cross-check (mandatory, untimed): for every case JacobiRoots runs once WITHOUT -q and every printed
node and weight string must equal the correctly rounded value derived from the Arb/FLINT balls (strictly: a
different spelling of the same value also fails; exact rational comparisons; the JacobiRoots enclosure
[x - r, x + r] must also meet the Arb ball), with a certified status and exit 0. Every timed worker run reports a
SHA-256 of its rounded product, which must equal the cross-checked one. Every timed JacobiRoots run (-q prints
only the summary line, but computes every rounded value) must be certified, exit 0, and print the same summary
line as the cross-checked run apart from its timers (same max_radius, max_weight_relradius, status, ...).

Usage, from the worktree root, with a Python that has python-flint (standard library + python-flint only):
    python -m reproducibility.compare_arb                      default grid
    python -m reproducibility.compare_arb --quick              tiny smoke grid
    python -m reproducibility.compare_arb --cases G:1/2:-1/3:20:50,L:1000:250:30,L:21:30
    python -m reproducibility.compare_arb --routes S             only the route S cases of the default grid
    python -m reproducibility.compare_arb --cases S:1/3:-1/4:100000:0:50 --s-bracket x
    python -m reproducibility.compare_arb --routes S --s-cache-steps 0   route S without its coefficient cache
    python -m reproducibility.compare_arb --list
    python -m reproducibility.compare_arb --tables-only        rewrite the markdown from the JSON
    python -m reproducibility.compare_arb --resume             keep the passed cases of an interrupted run
                                                               (same executable, harness, FLINT and settings)
Case specs: 'L:N:D' (all roots), 'L:N:K:D' (one root), 'G:A:B:N:D' (all roots), 'S:A:B:N:K:D' (one root), or a
built-in case id; --routes keeps only the cases of the given routes.
Outputs: <outdir>/compare-arb.json (environment, settings, every sample), <outdir>/compare-arb.md (tables), and
<outdir>/runs/<case>.jacobiroots.txt / .reference.txt (the cross-checked output and the Arb/FLINT rounded product).
Exit status: 0 iff every case passed the cross-check and every timed run was certified / fully decided.
"""
import hashlib
import json
import math
import os
import re
import struct
import sys
import time
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
PINNED_EXE = 'C:/Users/rezoc/CLionProjects/JacobiRoots-5fb6e43/build-release/JacobiRoots.exe'
PINNED_SHA256_PREFIX = '8db53f0b'
PINNED_COMMIT = '5fb6e43'
DEFAULT_OUTDIR = os.path.join(REPO_ROOT, 'reproducibility', 'results', 'latest-compare')
LOG2_10 = math.log2(10)
LOG10_2 = math.log10(2)
GUARD_BITS = 30
MAX_ATTEMPTS = 9                 # precisions p0, 2 p0, ..., 256 p0
REPEAT_SPLIT_S = 10.0            # default repeats: 5 if the first run took less than this, else 3
CERTIFIED = ('COMPLETE_ENCLOSURE', 'ISOLATED_BY_BRUNS', 'ISOLATED_BY_STURM')
JR_BASELINE_ARGS = ['-n', '2', '-d', '1', '-w', '-j', '1', '-q']   # serial trivial run: process start-up and exit
STARTUP_FACTOR = 2.0             # a time below this multiple of its side's start-up baseline is start-up dominated
CPU_WALL_MIN_S = 0.5             # CPU/wall is reported only for runs at least this long (15.6 ms CPU-time ticks)
TIMER_TOKEN = re.compile(r'^[A-Za-z_]+=[0-9.]+s$')      # 'newton=0.00s', 'certificate=12.03s' in the summary line
S_BRACKET_DEFAULT = 'angle'      # route S bracketing: 'angle' (count-aimed cuts in arccos x) or 'x' (bisection in x)
S_LOW_BITS = 64                  # route S: E of the bracketing counts and first Newton steps (precision E + 16 + guard)
S_EXTRA_HALVINGS = 2             # route S: halvings of the isolating bracket before Newton starts at its midpoint
S_MAX_NEWTON_RETRIES = 8         # route S: one more halving each time Newton leaves the bracket or stalls
S_MAX_WEIGHT_ROUNDS = 8          # route S: refinements of the proof interval and precision for the weight rounding
S_CACHE_STEPS = 1 << 24          # route S: P_n's recurrence coefficients cached as exact Arb numbers for n - 1 <= this
#                                  (--s-cache-steps; 0: arb_reference's own rule, cached only up to 2^15 steps)
ROUTE_LABELS = {'L': 'L (legendre_p_root)', 'G': 'G (real_roots + Szego)', 'S': 'S (Sturm + Newton + Szego)'}
S_BRACKET_TEXT = {'angle': 'cuts in the angle arccos(x) aimed by the counts, with halving as a safeguard',
                  'x': 'bisection in x'}
S_GRID = ((10 ** 4, 5000, 50), (10 ** 5, 0, 50), (10 ** 5, 50000, 50), (10 ** 6, 500000, 30), (10 ** 6, 0, 100),
          (10 ** 7, 5000000, 20), (100, 0, 1000), (50, 0, 10000))      # route S default grid (N, K, D), a, b = 1/3, -1/4

if hasattr(sys, 'set_int_max_str_digits'):
    sys.set_int_max_str_digits(0)


# ====================================================================== exact helpers (no python-flint needed)
def prec0(d):
    """starting precision in bits for d decimal places / significant digits"""
    return math.ceil(d * LOG2_10) + GUARD_BITS


def parse_rational(text):
    """exact value of a parameter string as JacobiRoots accepts it: integer, P/Q, or finite decimal"""
    return Fraction(str(text).strip())


def round_dec(q, d):
    """q rounded half away from zero to d decimal places, as the integer X with value X / 10^d"""
    num, den = q.numerator, q.denominator
    x = (2 * abs(num) * 10 ** d + den) // (2 * den)
    return -x if num < 0 else x


def fixed_string(x, d):
    """the integer X (value X / 10^d) as a fixed-point string with exactly d decimals"""
    s = str(abs(x))
    if d > 0:
        s = s.rjust(d + 1, '0')
        s = s[:-d] + '.' + s[-d:]
    return ('-' if x < 0 else '') + s


def _floor_log10(q):
    """floor(log10 q) for a Fraction q > 0, exactly"""
    num, den = q.numerator, q.denominator
    e = math.floor((num.bit_length() - den.bit_length()) * LOG10_2)

    def at_least(k):                                   # q >= 10^k
        return num >= den * 10 ** k if k >= 0 else num * 10 ** (-k) >= den
    while not at_least(e):
        e -= 1
    while at_least(e + 1):
        e += 1
    return e


def round_sig(q, d):
    """q > 0 rounded half away from zero to d significant digits: (m, e) with value m 10^(e-d+1), 10^(d-1) <= m < 10^d"""
    if q <= 0:
        raise ValueError('round_sig needs a positive value')
    e = _floor_log10(q)
    sh = d - 1 - e
    num, den = q.numerator, q.denominator
    p, r = (num * 10 ** sh, den) if sh >= 0 else (num, den * 10 ** (-sh))
    m = (2 * p + r) // (2 * r)
    if m == 10 ** d:                                   # carry: 9.99..5 -> 10.0..0
        m, e = 10 ** (d - 1), e + 1
    return m, e


def sig_string(m, e, d):
    """(m, e) from round_sig as JacobiRoots prints a weight: m.mmm...e+-yy (at least two exponent digits)"""
    s = str(m)
    if d > 1:
        s = s[0] + '.' + s[1:]
    return s + 'e%s%02d' % ('-' if e < 0 else '+', abs(e))


def sig_value(m, e, d):
    return Fraction(m) * Fraction(10) ** (e - d + 1)


def parse_sig(text):
    """exact value of a string m.mmm...e+-yy"""
    mant, ex = text.lower().split('e')
    return Fraction(mant) * Fraction(10) ** int(ex)


def sig_digit_count(text):
    """number of significant digits in the mantissa of m.mmm...e+-yy"""
    return len(text.lower().split('e')[0].lstrip('+-').replace('.', ''))


def decimal_places(text):
    t = text.strip()
    return len(t.split('.', 1)[1]) if '.' in t else 0


def decide_node(lo, hi, d):
    """the D-place rounding of every point of [lo, hi] if they all agree, else None"""
    if lo is None or hi is None:
        return None
    a = round_dec(lo, d)
    return a if a == round_dec(hi, d) else None


def decide_weight(lo, hi, d):
    """the d-significant-digit rounding (m, e) of every point of [lo, hi] (lo > 0 required) if they agree, else None"""
    if lo is None or hi is None or lo <= 0:
        return None
    a = round_sig(lo, d)
    return a if a == round_sig(hi, d) else None


def dyadic(m, e):
    """the exact value m 2^e"""
    return Fraction(m << e) if e >= 0 else Fraction(m, 1 << (-e))


def frac_str(q):
    return '%d/%d' % (q.numerator, q.denominator)


def jacobi_leading_coefficient(n, a, b):
    """k_n = prod_{j=1..n} (n+a+b+j) / (2^n n!), the leading coefficient of P_n^(a,b) (DLMF 18.3)"""
    k = Fraction(1)
    for j in range(1, n + 1):
        k *= (n + a + b + j)
    return k / (2 ** n * math.factorial(n))


def jacobi_coefficients(n, a, b):
    """exact monomial coefficients (constant term first) of P_n^(a,b) by the DLMF 18.9.1 recurrence (Fractions;
    slow for large n -- the worker uses the same recurrence in python-flint's fmpq_poly)"""
    s = a + b
    p0 = [Fraction(1)]
    if n == 0:
        return p0
    p1 = [(a - b) / 2, (s + 2) / 2]
    for m in range(2, n + 1):
        c1 = 2 * m * (m + s) * (2 * m + s - 2)
        c2 = (2 * m + s - 1) * (a * a - b * b)
        c3 = (2 * m + s - 1) * (2 * m + s) * (2 * m + s - 2)
        c4 = 2 * (m + a - 1) * (m + b - 1) * (2 * m + s)
        nxt = []
        for i in range(m + 1):
            v = Fraction(0)
            if i < len(p1):
                v += c2 * p1[i]
            if 1 <= i <= len(p1):
                v += c3 * p1[i - 1]
            if i < len(p0):
                v -= c4 * p0[i]
            nxt.append(v / c1)
        p0, p1 = p1, nxt
    return p1


def primitive_integer_polynomial(coeffs):
    """the primitive integer polynomial with positive leading coefficient proportional to rational coeffs"""
    den = 1
    for c in coeffs:
        den = den * c.denominator // math.gcd(den, c.denominator)
    ints = [int(c * den) for c in coeffs]
    g = 0
    for c in ints:
        g = math.gcd(g, c)
    ints = [c // g for c in ints]
    return ints if ints[-1] > 0 else [-c for c in ints]


def expected_indices(n, a, b, mode, k=None):
    """the root/weight indices JacobiRoots prints with -w: all n; for a == b the positive zeros, plus the zero 0
    (index n//2) for odd n in all-roots mode; in -k mode just k"""
    if mode == 'k':
        return [k]
    if Fraction(a) == Fraction(b):
        idx = list(range(n // 2))
        if n % 2:
            idx.append(n // 2)
        return idx
    return list(range(n))


def parse_jr_output(stdout):
    """root/weight lines and the summary of a JacobiRoots run; lines that start like a root or weight line but do
    not parse are collected in 'unparsable' (the cross-check then fails) instead of raising"""
    roots, weights, summary, bad = [], [], '', []
    for line in stdout.splitlines():
        line = line.rstrip('\r')
        try:
            if line.startswith('root['):
                head, rest = line.split('] = ', 1)
                val, rad = rest.split('  radius <= ')
                roots.append((int(head[5:]), val.strip(), rad.strip()))
            elif line.startswith('weight['):
                head, rest = line.split('] = ', 1)
                if rest.strip() == 'undecided':
                    weights.append((int(head[7:]), None, None))
                else:
                    val, rad = rest.split('  radius <= ')
                    weights.append((int(head[7:]), val.strip(), rad.strip()))
            elif line.startswith('n='):
                summary = line.strip()
        except ValueError:
            bad.append(line[:200])
    status = summary.split()[-1] if summary else None
    fields = {}
    for tok in summary.split():
        for sep in ('<=', '='):
            if sep in tok:
                key, val = tok.split(sep, 1)
                fields[key] = val
                break
    return {'roots': roots, 'weights': weights, 'summary': summary, 'status': status, 'fields': fields,
            'unparsable': bad}


def summary_signature(summary):
    """the summary line without its timers (newton=..s certificate=..s): equal for runs with and without -q"""
    return ' '.join(t for t in (summary or '').split() if not TIMER_TOKEN.match(t))


def _fraction(text, parse=Fraction):
    """exact value of a printed number, or None if it does not parse (e.g. 'inf', a truncated line)"""
    try:
        return parse(text)
    except (ValueError, ZeroDivisionError, OverflowError, TypeError, IndexError):
        return None


def _meets(lo, hi, z, r):
    return lo <= z + r and hi >= z - r


def crosscheck(d, expected, jr, ref):
    """digit-for-digit comparison of a JacobiRoots run (parse_jr_output + 'exit') with reference values.

    ref = {'nodes': {l: (rounded_string, lo, hi)}, 'weights': {l: (sig_string, lo, hi)}} with Fraction lo, hi:
    exact ends of the reference ball, whose every point rounds to rounded_string. Strict: a printed string must
    equal the reference string; one that has the same value but another spelling ('format only') is counted
    separately and also fails."""
    res = {'expected': len(expected), 'status': jr.get('status'), 'exit': jr.get('exit'),
           'nodes_compared': 0, 'nodes_agree': 0, 'weights_compared': 0, 'weights_agree': 0,
           'format_only': 0, 'enclosure_disjoint': 0, 'enclosure_unchecked': 0, 'problems': []}
    probs = res['problems']
    if jr.get('status') not in CERTIFIED:
        probs.append({'kind': 'status not certified', 'status': jr.get('status')})
    if jr.get('exit') != 0:
        probs.append({'kind': 'exit code', 'exit': jr.get('exit')})
    bad = jr.get('unparsable') or []
    if bad:
        probs.append({'kind': 'unparsable JacobiRoots lines', 'count': len(bad), 'lines': bad[:3]})
    jr_idx = [l for l, _, _ in jr['roots']]
    jw_idx = [l for l, _, _ in jr['weights']]
    res['root_indices_ok'] = jr_idx == list(expected)
    res['weight_indices_ok'] = jw_idx == list(expected)
    if not res['root_indices_ok']:
        probs.append({'kind': 'root indices', 'jr': jr_idx[:10], 'expected': list(expected)[:10]})
    if not res['weight_indices_ok']:
        probs.append({'kind': 'weight indices', 'jr': jw_idx[:10], 'expected': list(expected)[:10]})
    missing = [l for l in expected if l not in ref['nodes'] or l not in ref['weights']]
    if missing:
        probs.append({'kind': 'reference undecided or missing', 'indices': missing[:10], 'count': len(missing)})

    def enclosure(kind, l, lo, hi, z, r):
        rad = _fraction(r)
        if z is None or rad is None:
            res['enclosure_unchecked'] += 1
            probs.append({'kind': '%s radius unparsable' % kind, 'index': l, 'radius': r})
        elif not _meets(lo, hi, z, rad):
            res['enclosure_disjoint'] += 1
            probs.append({'kind': '%s enclosure disjoint from reference ball' % kind, 'index': l})

    for l, s, r in jr['roots']:
        if l not in ref['nodes']:
            continue
        want, lo, hi = ref['nodes'][l]
        res['nodes_compared'] += 1
        z = _fraction(s)
        if s == want:
            res['nodes_agree'] += 1
        elif z is not None and z == Fraction(want) and decimal_places(s) == d:
            res['format_only'] += 1
            probs.append({'kind': 'node format only', 'index': l, 'jr': s, 'ref': want})
        else:
            probs.append({'kind': 'node digits', 'index': l, 'jr': s[-40:], 'ref': want[-40:]})
        enclosure('node', l, lo, hi, z, r)
    for l, s, r in jr['weights']:
        if l not in ref['weights']:
            continue
        want, lo, hi = ref['weights'][l]
        res['weights_compared'] += 1
        if s is None:
            probs.append({'kind': 'weight undecided in JacobiRoots', 'index': l})
            continue
        w = _fraction(s, parse_sig)
        if s == want:
            res['weights_agree'] += 1
        elif w is not None and w == parse_sig(want) and sig_digit_count(s) == d:
            res['format_only'] += 1
            probs.append({'kind': 'weight format only', 'index': l, 'jr': s, 'ref': want})
        else:
            probs.append({'kind': 'weight digits', 'index': l, 'jr': s[:24] + '..' + s[-10:],
                          'ref': want[:24] + '..' + want[-10:]})
        enclosure('weight', l, lo, hi, w, r)
    res['passed'] = (jr.get('status') in CERTIFIED and jr.get('exit') == 0 and not bad and res['root_indices_ok']
                     and res['weight_indices_ok'] and not missing
                     and res['nodes_compared'] == res['nodes_agree'] == len(expected)
                     and res['weights_compared'] == res['weights_agree'] == len(expected)
                     and res['format_only'] == 0 and res['enclosure_disjoint'] == 0
                     and res['enclosure_unchecked'] == 0)
    del probs[30:]
    return res


def median(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    m = len(xs) // 2
    return xs[m] if len(xs) % 2 else (xs[m - 1] + xs[m]) / 2


def fmt_time(t):
    if t is None:
        return '-'
    if t < 1:
        return '%.3g ms' % (t * 1e3)
    if t < 100:
        return '%.3g s' % t
    return '%.0f s' % t


def fmt_us(t):
    """a time per step or per unit of n, in microseconds"""
    return '-' if t is None else '%.3g us' % (t * 1e6)


def fmt_ratio(r):
    if r is None:
        return '-'
    if r >= 100:
        return '{:,.0f}x'.format(r)
    if r >= 10:
        return '%.0fx' % r
    return '%.2gx' % r


def fmt_faster(ratio):
    """a ratio JacobiRoots time / Arb time as the faster side and its factor: 'Arb 26x', 'JR 4.2x'"""
    if ratio is None or ratio <= 0:
        return '-'
    return 'Arb ' + fmt_ratio(ratio) if ratio >= 1 else 'JR ' + fmt_ratio(1 / ratio)


# ====================================================================== cases
def case_id(route, n, d, a='0', b='0', k=None):
    if route == 'L':
        return 'L-all-n%d-d%d' % (n, d) if k is None else 'L-k-n%d-k%d-d%d' % (n, k, d)
    if route == 'S':
        return 'S-a%s-b%s-n%d-k%d-d%d' % (a, b, n, k, d)
    return 'G-a%s-b%s-n%d-d%d' % (a, b, n, d)


def make_case(route, n, d, a='0', b='0', k=None):
    if route == 'L':
        a = b = '0'
    if n < 2 or d < 1:
        raise ValueError('need n >= 2 (as JacobiRoots) and D >= 1')
    if k is not None and not (0 <= k < n):
        raise ValueError('k out of range')
    if route == 'L' and k is not None and 2 * k + 1 > n:
        raise ValueError('Legendre -k must index a positive zero (k < n/2)')
    if route == 'G' and k is not None:
        raise ValueError('route G is all-roots only')
    if route == 'S':
        if k is None:
            raise ValueError('route S needs the index K of one zero')
        for t in (a, b):
            if parse_rational(t) <= -1:
                raise ValueError('parameters must exceed -1')
        if parse_rational(a) == parse_rational(b) and not k < n // 2:
            raise ValueError('a == b: JacobiRoots -k indexes the positive zeros (k < n // 2)')
    if route not in ('L', 'G', 'S'):
        raise ValueError('unknown route %r' % route)
    return {'id': case_id(route, n, d, a, b, k), 'route': route, 'n': n, 'd': d, 'a': a, 'b': b,
            'mode': 'all' if k is None else 'k', 'k': k}


def default_grid():
    cases = [make_case('L', n, d) for n, d in ((100, 100), (1000, 16), (1000, 100), (1000, 1000), (3000, 100))]
    cases += [make_case('L', n, d, k=k) for n, k, d in ((10 ** 4, 2500, 100), (10 ** 6, 0, 50), (10 ** 6, 250000, 50))]
    for a, b in (('1/2', '-1/3'), ('1/3', '-1/4')):
        cases += [make_case('G', n, 50, a, b) for n in (10, 20, 50, 100, 200, 400)]
        cases += [make_case('G', 100, d, a, b) for d in (16, 200)]
    cases += [make_case('S', n, d, '1/3', '-1/4', k=k) for n, k, d in S_GRID]
    return cases


def quick_grid():
    return [make_case('L', 21, 30), make_case('L', 1000, 30, k=250),
            make_case('G', 10, 30, '1/2', '-1/3'), make_case('G', 12, 16, '1/3', '-1/4'),
            make_case('S', 1000, 30, '1/3', '-1/4', k=300)]


def select_routes(cases, routes):
    """the cases of the given routes (an iterable of 'L', 'G', 'S'; None or empty: all)"""
    routes = set(routes or ())
    return [c for c in cases if not routes or c['route'] in routes]


def parse_case_spec(spec, known=None):
    """'L:N:D', 'L:N:K:D', 'G:A:B:N:D', 'S:A:B:N:K:D', or a built-in case id"""
    spec = spec.strip()
    for c in known or []:
        if c['id'] == spec:
            return c
    parts = spec.split(':')
    if parts[0] == 'L' and len(parts) == 3:
        return make_case('L', int(parts[1]), int(parts[2]))
    if parts[0] == 'L' and len(parts) == 4:
        return make_case('L', int(parts[1]), int(parts[3]), k=int(parts[2]))
    if parts[0] == 'G' and len(parts) == 5:
        a, b = parts[1], parts[2]
        for t in (a, b):
            if parse_rational(t) <= -1:
                raise ValueError('parameters must exceed -1')
        return make_case('G', int(parts[3]), int(parts[4]), a, b)
    if parts[0] == 'S' and len(parts) == 6:
        return make_case('S', int(parts[3]), int(parts[5]), parts[1], parts[2], k=int(parts[4]))
    raise ValueError('unknown case spec %r (use L:N:D, L:N:K:D, G:A:B:N:D, S:A:B:N:K:D or a built-in id)' % spec)


def jr_args(case, quiet):
    args = ['-n', str(case['n'])]
    if case['route'] in ('G', 'S'):
        args += ['-a', case['a'], '-b', case['b']]
    if case['mode'] == 'k':
        args += ['-k', str(case['k'])]
    args += ['-d', str(case['d']), '-w', '-j', '1']
    return args + (['-q'] if quiet else [])


# ====================================================================== worker (python-flint)
def _arb_ends(x):
    """exact ends (Fractions) of an arb ball; (None, None) if it is not finite"""
    if not x.is_finite():
        return None, None
    mm, me = x.mid().man_exp()
    rm, re_ = x.rad().man_exp()
    mid, rad = dyadic(int(mm), int(me)), dyadic(int(rm), int(re_))
    return mid - rad, mid + rad


def _product_hash(entries):
    h = hashlib.sha256()
    for l, node, weight in entries:
        h.update(('%d %s %s\n' % (l, node, weight)).encode())
    return h.hexdigest()


class FlintC:
    """the few FLINT C functions python-flint does not wrap, through ctypes on python-flint's own libflint"""
    ARB_SIZE = 48                                      # sizeof(arb_struct) on 64-bit: arf (8+8+16) + mag (8+8)

    def __init__(self):
        import ctypes
        import glob
        import flint
        self.ct = ctypes
        pkg = os.path.dirname(os.path.dirname(os.path.abspath(flint.__file__)))
        cands = []
        for pat in ('python_flint.libs/libflint*.dll', 'python_flint.libs/libflint*.so*', 'flint/.dylibs/libflint*',
                    'python_flint.libs/libflint*'):
            cands += glob.glob(os.path.join(pkg, *pat.split('/')))
        if not cands:
            raise RuntimeError('cannot find the libflint shared library bundled with python-flint under ' + pkg)
        self.path = cands[0]
        if hasattr(os, 'add_dll_directory'):
            os.add_dll_directory(os.path.dirname(self.path))
        lib = ctypes.CDLL(self.path)
        vp, sl = ctypes.c_void_p, ctypes.c_int64
        lib.fmpz_poly_init.argtypes = [vp]
        lib.fmpz_poly_clear.argtypes = [vp]
        lib.fmpz_poly_set_str.argtypes = [vp, ctypes.c_char_p]
        lib.fmpz_poly_set_str.restype = ctypes.c_int
        lib._arb_vec_init.argtypes = [sl]
        lib._arb_vec_init.restype = vp
        lib._arb_vec_clear.argtypes = [vp, sl]
        lib.arb_fmpz_poly_real_roots.argtypes = [vp, vp, ctypes.c_int, sl]
        lib.arb_fmpz_poly_real_roots.restype = sl
        lib.arb_get_interval_fmpz_2exp.argtypes = [vp, vp, vp, vp]
        lib.arb_set_si.argtypes = [vp, sl]
        lib.fmpz_get_str.argtypes = [ctypes.c_char_p, ctypes.c_int, vp]
        lib.fmpz_get_str.restype = vp
        lib.fmpz_clear.argtypes = [vp]
        lib.flint_free.argtypes = [vp]
        lib._arb_vec_set_powers.argtypes = [vp, vp, sl, sl]
        self.lib = lib
        self._f = [ctypes.create_string_buffer(8) for _ in range(3)]    # three fmpz, zero-initialised
        self.self_check()

    def self_check(self):
        """the stride ARB_SIZE used to index arb vectors must be the library's sizeof(arb_struct): FLINT writes
        1, 3, 9, 27 into a vector with its own indexing (_arb_vec_set_powers), and the raw words at multiples of
        ARB_SIZE must be those arf structs (exponent 1, 2, 4, 5; size word 2 = one limb, positive; top limb);
        only then are they read back through arb_get_interval_fmpz_2exp, and arb_fmpz_poly_real_roots must
        return two disjoint balls containing 1 and -2 for (x - 1)(x + 2). 8 elements are allocated so that the
        raw reads stay inside the vector for any stride up to twice the true one."""
        ct, lib, size = self.ct, self.lib, self.ARB_SIZE
        vp = ct.c_void_p
        v, x = lib._arb_vec_init(8), lib._arb_vec_init(1)
        try:
            lib.arb_set_si(vp(x), 3)
            lib._arb_vec_set_powers(vp(v), vp(x), 4, 64)
            raw = ct.string_at(v, 3 * size + 24)
            for i, (ex, top) in enumerate(((1, 1 << 63), (2, 3 << 62), (4, 9 << 60), (5, 27 << 59))):
                if struct.unpack_from('<qqQ', raw, i * size) != (ex, 2, top):
                    raise RuntimeError('unexpected arb_struct layout: ARB_SIZE = %d is not the stride of arb '
                                       'vectors in %s' % (size, self.path))
            for i in range(4):
                if self.interval(v, i) != (3 ** i, 3 ** i, 0):
                    raise RuntimeError('arb_get_interval_fmpz_2exp read-back failed at element %d' % i)
        finally:
            lib._arb_vec_clear(vp(v), 8)
            lib._arb_vec_clear(vp(x), 1)
        cp = self.poly([-2, 1, 1])
        cnt, _, vec = self.real_roots(cp, 2, 64)
        try:
            iv = _sorted_disjoint([self.interval(vec, i) for i in range(2)]) if cnt == 2 else None
        finally:
            self.free_vec(vec, 2)
            lib.fmpz_poly_clear(cp)
        if (iv is None or not dyadic(iv[0][0], iv[0][2]) <= 1 <= dyadic(iv[0][1], iv[0][2])
                or not dyadic(iv[1][0], iv[1][2]) <= -2 <= dyadic(iv[1][1], iv[1][2])):
            raise RuntimeError('arb_fmpz_poly_real_roots self-check on (x - 1)(x + 2) failed')

    def _int(self, f):
        p = self.lib.fmpz_get_str(None, 16, f)
        v = int(self.ct.string_at(p).decode(), 16)
        self.lib.flint_free(p)
        return v

    def interval(self, vec, i):
        """exact interval of the i-th arb of vec as integers (A, B, E): [A 2^E, B 2^E]"""
        a, b, e = self._f
        self.lib.arb_get_interval_fmpz_2exp(a, b, e, self.ct.c_void_p(vec + i * self.ARB_SIZE))
        return self._int(a), self._int(b), self._int(e)

    def poly(self, ints):
        buf = self.ct.create_string_buffer(64)
        self.lib.fmpz_poly_init(buf)
        s = ('%d  ' % len(ints) + ' '.join(str(c) for c in ints)).encode()
        if self.lib.fmpz_poly_set_str(buf, s) != 0:
            raise RuntimeError('fmpz_poly_set_str failed')
        return buf

    def real_roots(self, poly, n, prec):
        """(count, call seconds, vec) from arb_fmpz_poly_real_roots; free vec with free_vec"""
        vec = self.lib._arb_vec_init(n)
        t = time.perf_counter()
        cnt = self.lib.arb_fmpz_poly_real_roots(vec, poly, 0, prec)
        return cnt, time.perf_counter() - t, vec

    def free_vec(self, vec, n):
        self.lib._arb_vec_clear(vec, n)


def _sorted_disjoint(ivals):
    """intervals (A, B, E) sorted by decreasing value; None if two of them meet"""
    q = sorted(((dyadic(A, E), dyadic(B, E), (A, B, E)) for A, B, E in ivals), key=lambda t: t[0], reverse=True)
    for i in range(len(q) - 1):
        if not q[i][0] > q[i + 1][1]:
            return None
    return [t[2] for t in q]


def worker_L(spec, out):
    t0 = time.perf_counter()
    import flint
    from flint import arb, ctx
    out['t_import'] = out['t_import_flint'] = time.perf_counter() - t0
    ctx.threads = 1
    n, d = spec['n'], spec['d']
    ks = expected_indices(n, 0, 0, spec['mode'], spec.get('k'))
    p = spec.get('prec0') or prec0(d)
    nodes, weights, todo, attempts = {}, {}, list(ks), []
    compute = exact = 0.0
    for _ in range(spec.get('max_attempts', MAX_ATTEMPTS)):
        ctx.prec = p
        t = time.perf_counter()
        res = [arb.legendre_p_root(n, k, weight=True) for k in todo]
        el = time.perf_counter() - t
        compute += el
        t = time.perf_counter()
        still, und_x, und_w = [], 0, 0
        for k, (x, w) in zip(todo, res):
            xl, xh = _arb_ends(x)
            wl, wh = _arb_ends(w)
            X, W = decide_node(xl, xh, d), decide_weight(wl, wh, d)
            und_x += X is None
            und_w += W is None
            if X is None or W is None:
                still.append(k)
            else:
                nodes[k] = (X, xl, xh)
                weights[k] = (W, wl, wh)
        exact += time.perf_counter() - t
        attempts.append({'prec': p, 'calls': len(todo), 'seconds': el, 'undecided_nodes': und_x,
                         'undecided_weights': und_w, 'undecided_idx': still[:10]})
        todo = still
        if not todo:
            break
        p *= 2
    t = time.perf_counter()
    entries = [(k, fixed_string(nodes[k][0], d), sig_string(*weights[k][0], d)) for k in ks if k in nodes]
    out['product_sha256'] = _product_hash(entries)
    exact += time.perf_counter() - t
    out.update(ok=not todo, undecided=todo[:20], n_undecided=len(todo), attempts=attempts,
               prec_start=attempts[0]['prec'], prec_final=attempts[-1]['prec'], raised=len(attempts) > 1,
               compute=compute, phases={'legendre_p_root': compute}, exact_checks=exact,
               flint_version=getattr(flint, '__FLINT_VERSION__', None), python_flint_version=flint.__version__,
               flint_threads=ctx.threads, flint_file=flint.__file__)
    if spec.get('emit'):
        out['nodes'] = [[k, fixed_string(nodes[k][0], d), frac_str(nodes[k][1]), frac_str(nodes[k][2])]
                        for k in ks if k in nodes]
        out['weights'] = [[k, sig_string(*weights[k][0], d), frac_str(weights[k][1]), frac_str(weights[k][2])]
                          for k in ks if k in weights]


def _arb_log2(z):
    """about log2(z) for an arb z > 0 of any magnitude (within one unit; only chooses a precision)"""
    m, e = z.mid().man_exp()
    return int(e) + int(m).bit_length()


def worker_G(spec, out):
    t0 = time.perf_counter()
    import flint
    from flint import arb, arf, ctx, fmpq, fmpq_poly, fmpz_poly
    t1 = time.perf_counter()
    lib = FlintC()
    t2 = time.perf_counter()
    out.update(t_import=t2 - t0, t_import_flint=t1 - t0, t_ctypes=t2 - t1)
    ctx.threads = 1
    n, d = spec['n'], spec['d']
    A_, B_ = parse_rational(spec['a']), parse_rational(spec['b'])
    a, b = fmpq(A_.numerator, A_.denominator), fmpq(B_.numerator, B_.denominator)
    refine_mode = spec.get('refine', 'newton')
    max_attempts = spec.get('max_attempts', MAX_ATTEMPTS)
    sym = A_ == B_
    par = n % 2
    sel_idx = expected_indices(n, A_, B_, 'all')
    nsel = len(sel_idx)
    info = {'symmetric': sym}

    # ---- (1) construction: exact P_n, primitive integer polynomial p (isolated, C-side copy), the polynomial R of
    #      the weights phase (a == b: p(x) = x^par q(x^2), R = q of degree n // 2, at y = x^2; else R = p)
    t = time.perf_counter()
    s = a + b
    x = fmpq_poly([0, 1])
    P0, P = fmpq_poly([1]), fmpq_poly([(a - b) / 2, (s + 2) / 2])
    for m in range(2, n + 1):
        c1 = 2 * m * (m + s) * (2 * m + s - 2)
        P0, P = P, ((2 * m + s - 1) * ((2 * m + s) * (2 * m + s - 2) * x + (a * a - b * b)) * P
                    - 2 * (m + a - 1) * (m + b - 1) * (2 * m + s) * P0) / c1
    kn = fmpq(1)
    for j in range(1, n + 1):
        kn *= (n + s + j)
    kn /= fmpq(2 ** n * math.factorial(n))
    num = [int(c) for c in P.numer().coeffs()]
    g = 0
    for c in num:
        g = math.gcd(g, c)
    ints = [c // g for c in num]
    if ints[-1] < 0:
        ints = [-c for c in ints]
    if sym:
        if any(ints[j] for j in range(1 - par, n + 1, 2)):
            raise RuntimeError('a == b but P_n does not have the parity of n')
        rints = ints[par::2]
    else:
        rints = ints
    deg = len(rints) - 1
    R = fmpz_poly(rints)
    dR1 = R.derivative()
    dR2 = dR1.derivative()
    scale = kn / ints[-1]                              # P_n = scale * p
    cpoly = lib.poly(ints)
    t_construct = time.perf_counter() - t
    info.update(leading_coefficient_matches_k_n=bool(P.coeffs()[-1] == kn),
                max_coeff_bits=max(abs(c).bit_length() for c in ints), weights_polynomial_degree=deg)
    if not info['leading_coefficient_matches_k_n']:
        raise RuntimeError('recurrence leading coefficient differs from k_n')
    if deg < 1:
        raise RuntimeError('n >= 2 required')

    exact = 0.0

    def read(vec, cnt):
        """the exact intervals (A, B, E) of the selected zeros of p sorted by decreasing value (a == b: the n // 2
        positive ones, checked to lie above 0, with the middle ball containing 0 for odd n), or a reason string"""
        if cnt != n:
            return 'count %d != n' % cnt
        iv = _sorted_disjoint([lib.interval(vec, i) for i in range(cnt)])
        if iv is None:
            return 'balls not disjoint'
        if sym:
            if n // 2 and iv[n // 2 - 1][0] <= 0:
                return 'a ball of a positive zero reaches 0'
            if par and not iv[n // 2][0] <= 0 <= iv[n // 2][1]:
                return 'the middle ball does not contain 0'
            return iv[:n // 2]
        return iv

    def to_R(iv):
        """a zero's interval for R: the same, or (a == b) y = x^2 on [A, B] 2^E with A > 0: exactly [A^2, B^2] 2^2E,
        which contains exactly one zero of q since [A, B] 2^E contains exactly one positive zero of p"""
        A, B, E = iv
        return (A * A, B * B, 2 * E) if sym else iv

    def node_ends_R(iv):
        """exact ends of a node ball from an interval for R: itself, or (a == b) x = sqrt(y) in Arb at ctx.prec"""
        A, B, E = iv
        if not sym:
            return dyadic(A, E), dyadic(B, E)
        return _arb_ends(arb((A, E)).sqrt())[0], _arb_ends(arb((B, E)).sqrt())[1]

    # ---- (2) isolation of p until n disjoint balls are returned and each selected one decides its node
    p = spec.get('prec0') or prec0(d)
    iso_attempts, t_isolate, iso, node_round, node_iv = [], 0.0, None, None, None
    for _ in range(max_attempts):
        cnt, el, vec = lib.real_roots(cpoly, n, p)
        t = time.perf_counter()
        r = read(vec, cnt)
        lib.free_vec(vec, n)
        und = None
        if not isinstance(r, str):
            ends = [(dyadic(A, E), dyadic(B, E)) for A, B, E in r]
            rnd = [decide_node(lo, hi, d) for lo, hi in ends]
            und = sum(v is None for v in rnd)
        exact += time.perf_counter() - t
        t_isolate += el
        iso_attempts.append({'prec': p, 'seconds': el, 'count': cnt,
                             'problem': r if isinstance(r, str) else None, 'undecided_nodes': und})
        if und == 0:
            iso, node_round, node_iv = list(r), rnd, ends
            break
        p *= 2
    p_nodes = p
    out.update(construct=t_construct, isolate=t_isolate, isolate_attempts=iso_attempts, info=info,
               flint_version=getattr(flint, '__FLINT_VERSION__', None), python_flint_version=flint.__version__,
               flint_threads=ctx.threads, flint_file=flint.__file__, libflint=os.path.basename(lib.path),
               refine=refine_mode)
    if iso is None:
        out.update(ok=False, error='isolation did not decide every node', compute=t_construct + t_isolate,
                   exact_checks=exact)
        return
    if sym and par:                                     # the zero 0 (index n // 2), exact
        iso.append(None)
        node_round.append(0)
        node_iv.append((Fraction(0), Fraction(0)))

    # ---- (3) weights: Szego's formula in ball arithmetic
    def ball(iv):
        A, B, E = iv
        if A == B:
            return arb((A, E)), None, None
        return arb(arf((A + B, E - 1)), arf((B - A, E - 1))), arb((A + B, E - 1)), arb((B - A, E - 1))

    def weight_ball(iv, C):
        """(weight ball, None or -- if the width of the root ball rather than the rounding error limits it -- the
        number of bits by which to narrow the root ball)"""
        if iv is None:                                  # the zero 0 of P_n, a == b, n odd: P_n'(0) = scale q(0)
            return C / arb(rints[0]) ** 2, None
        Y, c, r = ball(iv)
        gain = None
        if c is None:                                   # exact point
            dv = dR1(Y)
        else:                                           # mean-value form R'(c) + R''(Y) [-r, r]
            v, mv = dR1(c), dR2(Y) * arb(0, r)
            dv = v + mv
            if mv.rad() > v.rad() and not v.contains(0):
                gain = max(0, _arb_log2(mv.rad()) - _arb_log2(abs(v).lower()) + prec0(d)) + 8
        g = 4 * (1 - Y) * Y ** (par + 1) if sym else (1 - Y) * (1 + Y)
        return C / (g * dv * dv), gain

    def sign(v):
        if v.is_zero():
            return 0
        if v > 0:
            return 1
        if v < 0:
            return -1
        return None

    def to_iv(lo, hi):
        (ma, ea), (mb, eb) = lo.mid().man_exp(), hi.mid().man_exp()
        ma, ea, mb, eb = int(ma), int(ea), int(mb), int(eb)
        if ma == 0:
            ea = eb
        if mb == 0:
            eb = ea
        E = min(ea, eb)
        return ma << (ea - E), mb << (eb - E), E

    def refine_newton(iv, gain):
        """(interval, improved): a certified sub-interval of iv -- which contains exactly one zero of R -- from
        point Newton steps at the current precision (until a step is below 2^-gain times the width of iv, or
        down to the rounding noise) and an exact sign change of R at two dyadic points in iv; iv itself if this
        precision cannot certify a narrower one. Every returned point or interval lies in iv."""
        A, B, E = iv
        if A == B:
            return iv, False
        L, H = arb((A, E)), arb((B, E))
        m = arb((A + B, E - 1))
        enough = arb((B - A, E - gain))
        last = None
        for it in range(64):
            v, dv = R(m), dR1(m)
            if v.is_zero():                             # m is an exact dyadic zero, inside iv (checked below)
                return to_iv(m, m), True
            if dv.contains(0):
                return iv, False
            step = (v / dv).mid()
            m = (m - step).mid()
            if not (L <= m and m <= H):                 # the iteration left the certified interval
                return iv, False
            size = abs(step)
            if step.is_zero() or size <= enough or size <= v.rad() / abs(dv).lower():
                break                                   # narrow enough, or down to the rounding noise
            if last is not None and it > 2 and size > last / 2:
                break                                   # not converging quadratically: certify what we have
            last = size
        v, dv = R(m), dR1(m)
        if v.is_zero():
            return to_iv(m, m), True
        if dv.contains(0):
            return iv, False
        delta = ((abs(v.mid()) + v.rad()) / abs(dv).lower()).upper()
        e = (4 * delta).upper().mid()
        if 2 * e >= H - L:                              # iv is already as narrow as this precision can certify
            return iv, False
        lo, hi = (m - e).mid(), (m + e).mid()
        if lo < L:
            lo = L
        if hi > H:
            hi = H
        if not lo < hi:
            return iv, False
        sl, sh = sign(R(lo)), sign(R(hi))
        if sl == 0:
            return to_iv(lo, lo), True
        if sh == 0:
            return to_iv(hi, hi), True
        if sl is None or sh is None or sl == sh:
            return iv, False
        return to_iv(lo, hi), True

    # the starting precision: rounding error of ball Horner at precision w ~ deg 2^-w sum_j j |R_j| |c|^(j-1),
    # with sum_j j |R_j| >= that sum on [-1, 1]; and at a zero |R'| >= sqrt(C / mu_0) because every weight
    # w = C / (g R'^2) is below mu_0 and g = 1 - x^2 (or 4 (1 - y) y^(par+1)) <= 1
    t = time.perf_counter()
    ctx.prec = 64
    sab1 = s + 1
    mu0 = arb(2) ** arb(sab1) * arb.gamma_fmpq(a + 1) * arb.gamma_fmpq(b + 1) / arb.gamma_fmpq(s + 2)
    K64 = (arb(2) ** arb(sab1) * arb.gamma_fmpq(n + a + 1) * arb.gamma_fmpq(n + b + 1)
           / (arb.gamma_fmpq(n + sab1) * arb(math.factorial(n))))
    loss = sum(j * abs(c) for j, c in enumerate(rints)).bit_length() - _arb_log2(K64 / arb(scale) ** 2 / mu0) / 2
    wp0 = prec0(d) + max(0, math.ceil(loss)) + deg.bit_length() + 1
    t_model = time.perf_counter() - t

    w_attempts, t_weights, t_refine = [], t_model, 0.0
    cur = [None if iv is None else to_R(iv) for iv in iso]   # current certified interval of each zero of R
    wres, gains = {}, [None] * nsel
    todo = list(range(nsel))
    wp = wp0
    for att in range(max_attempts):
        ctx.prec = wp
        t = time.perf_counter()
        K = (arb(2) ** arb(sab1) * arb.gamma_fmpq(n + a + 1) * arb.gamma_fmpq(n + b + 1)
             / (arb.gamma_fmpq(n + sab1) * arb(math.factorial(n))))
        C = K / arb(scale) ** 2
        want = [i for i in todo if gains[i] is not None]    # root ball too wide: refine it at this precision
        rt, n_ref, n_fail = 0.0, 0, 0
        if want and refine_mode == 'reisolate':
            t1 = time.perf_counter()
            cnt, el, vec = lib.real_roots(cpoly, n, wp)
            r = read(vec, cnt)
            lib.free_vec(vec, n)
            if isinstance(r, str):
                raise RuntimeError('re-isolation at %d bits: %s' % (wp, r))
            for i in want:
                cur[i] = to_R(r[i])
            n_ref = len(want)
            rt += time.perf_counter() - t1
        else:
            for i in want:
                t1 = time.perf_counter()
                iv, improved = refine_newton(cur[i], gains[i])
                rt += time.perf_counter() - t1
                if improved:
                    cur[i] = iv
                    n_ref += 1
                else:
                    n_fail += 1
        results = [(i, cur[i]) + weight_ball(cur[i], C) for i in todo]
        el = time.perf_counter() - t
        t_weights += el
        t_refine += rt
        t = time.perf_counter()
        for i in want:                                  # a refined ball must keep the rounding of its node
            nr = decide_node(*node_ends_R(cur[i]), d)
            if nr is not None and nr != node_round[i]:
                raise RuntimeError('refined ball of root %d changed its rounding' % sel_idx[i])
        still = []
        for i, iv, w, gain in results:
            gains[i] = gain
            wl, wh = _arb_ends(w)
            W = decide_weight(wl, wh, d)
            if W is None:
                still.append(i)
            else:
                wres[i] = (W, wl, wh)
        exact += time.perf_counter() - t
        w_attempts.append({'prec': wp, 'weights': len(todo), 'seconds': el, 'refine_seconds': rt,
                           'refined': n_ref, 'not_refined': n_fail, 'undecided_weights': len(still),
                           'undecided_limited_by_root_ball': sum(1 for i in still if gains[i] is not None)})
        todo = still
        if not todo:
            break
        wp *= 2
    t = time.perf_counter()
    entries = [(sel_idx[i], fixed_string(node_round[i], d), sig_string(*wres[i][0], d))
               for i in range(nsel) if i in wres]
    out['product_sha256'] = _product_hash(entries)
    exact += time.perf_counter() - t
    compute = t_construct + t_isolate + t_weights
    out.update(ok=not todo, n_undecided=len(todo), undecided=[sel_idx[i] for i in todo[:20]],
               weights=t_weights, refine_seconds=t_refine, weight_attempts=w_attempts,
               weight_precision_model={'loss_bits': loss, 'start': wp0, 'seconds': t_model},
               prec_nodes=p_nodes, prec_weights_start=wp0, prec_weights=w_attempts[-1]['prec'], compute=compute,
               exact_checks=exact, phases={'construct': t_construct, 'isolate': t_isolate, 'weights': t_weights},
               raised=len(iso_attempts) > 1 or len(w_attempts) > 1, prec_start=iso_attempts[0]['prec'])
    if spec.get('emit'):
        out['nodes'] = [[sel_idx[i], fixed_string(node_round[i], d), frac_str(node_iv[i][0]),
                         frac_str(node_iv[i][1])] for i in range(nsel)]
        out['weights'] = [[sel_idx[i], sig_string(*wres[i][0], d), frac_str(wres[i][1]), frac_str(wres[i][2])]
                          for i in range(nsel) if i in wres]


# ---------------------------------------------------------------------- route S: one node and its weight, from scratch
def _arb_reference():
    """the independent checker module (its ratio recurrence, Sturm counts, Newton, proofs, Szego weights and exact
    rounding helpers are reused, not copied): a package import when this file runs as reproducibility.compare_arb,
    a top-level import in the worker (which puts this directory on sys.path and imports compare_arb directly)"""
    try:
        from . import arb_reference as ar
    except ImportError:
        import arb_reference as ar
    return ar


class _PassCounter:
    """counts the O(n) recurrence passes of arb_reference (sturm_count, log_derivative, ratio_product) by wrapping them
    in its module namespace for the duration (its Reference methods look them up there at call time)"""
    NAMES = ('sturm_count', 'log_derivative', 'ratio_product')

    def __init__(self, ar):
        self.ar, self.n, self._orig = ar, dict.fromkeys(self.NAMES, 0), {}

    def __enter__(self):
        for name in self.NAMES:
            f = getattr(self.ar, name)
            self._orig[name] = f

            def wrap(*args, _f=f, _name=name):
                self.n[_name] += 1
                return _f(*args)
            setattr(self.ar, name, wrap)
        return self

    def __exit__(self, *exc):
        for name, f in self._orig.items():
            setattr(self.ar, name, f)
        return False

    def snapshot(self):
        return dict(self.n)


def _angle_cut(ar, lo, hi, f):
    """an exact dyadic point strictly inside (lo, hi): x = cos(pi t) at t = t_hi + f (t_lo - t_hi), the fraction f
    (an fmpq in (0, 1)) of the bracket in the angle t = arccos(x) / pi, measured from hi; None if, at the working
    precision (64 bits finer than the bracket width), it does not fall strictly inside"""
    w = hi - lo
    bits = 64 + max(0, int(w.q).bit_length() - int(w.p).bit_length())
    with ar._prec(bits):
        t_hi = ar.arb(hi).acos() / ar.arb.pi()
        t_lo = ar.arb(lo).acos() / ar.arb.pi()
        q = ar._exact_fmpq((t_hi + (t_lo - t_hi) * ar.arb(f)).cos_pi().mid())
    return q if lo < q < hi else None


def _count_near(ref, x, lo, hi, prec):
    """(point, V(point)) for the first of x and a few nearby exact points inside (lo, hi) whose Sturm count is decided
    at prec (Reference.count raises the precision while a ratio ball contains 0; a point on, or extremely near, a zero
    of P_n stays undecided and is replaced)"""
    ar = _arb_reference()
    w = hi - lo
    for delta in (0, ar.fmpq(1, 64), ar.fmpq(-1, 64), ar.fmpq(3, 16), ar.fmpq(-3, 16)):
        q = x + w * delta
        if lo < q < hi:
            V = ref.count(q, prec)
            if V is not None:
                return q, V
    raise RuntimeError('Sturm counts undecided at and near %s' % x)


def s_bracket(ref, l, prec, mode='angle', extra=0, state=None, stats=None):
    """Isolate zero l of P_n^(a,b) -- the (l+1)-th largest, JacobiRoots' root[l] -- by Sturm counts V(x) = #zeros > x
    at exact dyadic points (arb_reference: signs of the ratio recurrence in ball arithmetic, at precision prec).

    Returns (lo, hi, V(lo), V(hi)) with V(lo) = l + 1 and V(hi) = l -- z_l is the only zero in (lo, hi) -- after
    `extra` further halvings of the isolating bracket. Starts from [-1, 1] (V = n, 0: for a, b > -1 every zero lies in
    (-1, 1)) or from state = (lo, hi, V(lo), V(hi)) with V(lo) >= l + 1 > l >= V(hi).
    mode 'x': bisection in x. mode 'angle': in the angle t = arccos(x) / pi, in which the zeros of every orthogonal
    polynomial family on [-1, 1] are asymptotically equidistributed (arcsine law; no Jacobi-specific asymptotics):
    each cut is aimed, by linear interpolation of the counts at the bracket ends, at the gap next to zero l (above it
    while V(hi) < l, else below it), and the angle bracket is halved instead after an aimed cut that neither reached
    its gap nor halved the number of other zeros in the bracket, and after isolation. Either way only exact counts
    move the bracket ends; the counts done are added to stats['counts']."""
    ar = _arb_reference()
    fmpq = ar.fmpq
    if not 0 <= l < ref.n:
        raise ValueError('zero index %d out of range for n = %d' % (l, ref.n))
    if mode not in ('angle', 'x'):
        raise ValueError('unknown bracketing mode %r' % mode)
    lo, hi, Vlo, Vhi = state if state is not None else (fmpq(-1), fmpq(1), ref.n, 0)
    if not (lo < hi and Vlo >= l + 1 > l >= Vhi):
        raise ValueError('not a bracket of zero %d' % l)
    halve, halvings, counts = False, 0, 0
    while True:
        isolated = Vlo == l + 1 and Vhi == l
        if isolated and halvings >= extra:
            break
        x, aim = None, None
        if mode == 'angle':
            if isolated or halve:
                f = fmpq(1, 2)
            elif Vhi < l:
                f, aim = fmpq(l - Vhi, Vlo - Vhi), 'above'
            else:
                f, aim = fmpq(l + 1 - Vhi, Vlo - Vhi), 'below'
            x = _angle_cut(ar, lo, hi, f)
        if x is None:
            x = (lo + hi) / 2
        others = Vlo - Vhi - 1
        x, V = _count_near(ref, x, lo, hi, prec)
        counts += 1
        if not Vhi <= V <= Vlo:
            raise RuntimeError('Sturm count %d at %s outside [%d, %d]: not monotone' % (V, x, Vhi, Vlo))
        if V >= l + 1:
            lo, Vlo = x, V
        else:
            hi, Vhi = x, V
        if isolated:
            halvings += 1
        hit = (aim == 'above' and Vhi == l) or (aim == 'below' and Vlo == l + 1)
        halve = aim is not None and not hit and 2 * (Vlo - Vhi - 1) > others
    if stats is not None:
        stats['counts'] = stats.get('counts', 0) + counts
    return lo, hi, Vlo, Vhi


def s_newton(ref, lo, hi, E_final, stats=None, max_steps=40):
    """Newton's method for the zero isolated in (lo, hi), from the midpoint, with precision doubling: each step runs
    at ref.prec_for(E) for the E bits it is predicted to deliver (e' ~ C e^2, log2 C measured from the last two step
    sizes, at most Reference.newton's bound), from S_LOW_BITS up to E_final. Stops once one more step at E_final -- the
    one Reference.locate takes before its proof -- is predicted to reach 2^-(E_final + 12) (Reference.newton then stops
    after it), and returns that exact Arb point; None if that point is not inside (lo, hi), an iterate leaves the
    bracket widened by its width on each side (an early step may overshoot the zero past an end and still converge),
    a step is not finite, or the steps stop shrinking (the caller halves the bracket and retries). Finds points only:
    the proof is Reference.locate's."""
    ar = _arb_reference()
    lg = 2 * ref.n.bit_length() + 8                     # Reference.newton's bound on log2 of the quadratic constant
    goal = (E_final + 12 + lg) // 2 + 1                 # accuracy (bits) after which Reference.newton takes one step
    #                                                     (handing over early costs it one more step: no loss)
    w = hi - lo
    acc = ar._log2_ratio(ar.fmpq(2), w)                 # the midpoint is within (hi - lo) / 2 of the zero
    with ar._prec(ref.prec_for(S_LOW_BITS)):
        x = ar.arb((lo + hi) / 2).mid()
    c, lh_prev, steps = lg, None, 0
    try:
        while acc < goal:
            if steps >= max_steps:
                return None
            E = min(E_final, max(S_LOW_BITS, 2 * acc - c + 16))
            P = ref.prec_for(E)
            ref._use(P)
            with ar._prec(P):
                h = 1 / ar.log_derivative(ref.steps, x)
                steps += 1
                if not h.is_finite():
                    return None
                h = h.mid()
                if h.is_zero():                         # x is the zero to the working precision
                    break
                x = (x - h).mid()
            if not lo - w < ar._exact_fmpq(x) < hi + w:    # an early step may overshoot the zero past an end
                return None
            lh = ar._log2_abs(h)
            if stats is not None:
                stats.setdefault('newton_trace', []).append([E, lh])
            if lh_prev is not None:
                if lh >= lh_prev:                       # not converging (or the noise level of a too low precision)
                    return None
                c = min(lg, max(0, lh - 2 * lh_prev))
            acc = max(acc, min(E, -(c + 2 * lh)))
            lh_prev = lh
        return x if lo < ar._exact_fmpq(x) < hi else None
    finally:
        if stats is not None:
            stats['newton_steps'] = stats.get('newton_steps', 0) + steps


def s_proof_bits(ar, n, d):
    """E of the first proof interval [x* - 2^-E, x* + 2^-E] for a node AND its weight: the checker's own choice
    (arb_reference._Run.start_bits(weight=True)), so that the weight ball usually decides its rounding at once"""
    import types
    return ar._Run.start_bits(types.SimpleNamespace(n=n, d=d), True)


def s_cached_steps(ar, fam, m):
    """arb_reference.Steps for the ratios r_1..r_m of fam with ALL their coefficients cached as exact Arb numbers
    (arb of a Python integer is exact at every precision, so every pass computes the same balls as from the chunks of
    Python integers), built chunk by chunk (no list of all the Python integers at once). arb_reference caches them only
    for m - 1 <= Steps.CACHE_STEPS (2^15, its memory bound for n up to 10^7) and otherwise regenerates them in every
    pass (Python integer arithmetic, then a conversion in every operation)."""
    st = ar.Steps(fam, m)
    if m - 1 > ar.Steps.CACHE_STEPS:
        cols = ([], [], [], [])
        for chunk in st.chunks():
            for col, vals in zip(cols, chunk):
                col.extend(map(ar.arb, vals))
        st._cache = [cols]                              # what Steps keeps for m - 1 <= CACHE_STEPS, for every m
    return st


def s_step_calibration(ar, ref, q, precs):
    """[[prec, seconds per recurrence step], ...] of one Sturm count at the exact point q at each precision (untimed
    context: how much of a pass is arithmetic; None where the count is undecided at that precision)"""
    res = []
    for P in precs:
        with ar._prec(P):
            x = ar.arb(q)
            t = time.perf_counter()
            V = ar.sturm_count(ref.steps, x)
            res.append([int(P), (time.perf_counter() - t) / max(1, ref.n) if V is not None else None])
    return res


def _fmpq_str(q):
    return '%d/%d' % (int(q.p), int(q.q))


def worker_S(spec, out):
    t0 = time.perf_counter()
    import flint
    from flint import ctx
    t1 = time.perf_counter()
    ar = _arb_reference()
    t2 = time.perf_counter()
    out.update(t_import=t2 - t0, t_import_flint=t1 - t0, flint_version=getattr(flint, '__FLINT_VERSION__', None),
               python_flint_version=flint.__version__, flint_file=flint.__file__)
    ctx.threads = 1
    out['flint_threads'] = ctx.threads
    n, d, l = spec['n'], spec['d'], spec['k']
    A_, B_ = parse_rational(spec['a']), parse_rational(spec['b'])
    a, b = ar.fmpq(A_.numerator, A_.denominator), ar.fmpq(B_.numerator, B_.denominator)
    mode = spec.get('bracket') or S_BRACKET_DEFAULT
    cache_steps = spec.get('cache_steps', S_CACHE_STEPS)
    if a == b and not l < n // 2:
        raise ValueError('a == b: JacobiRoots -k indexes the positive zeros, k < n // 2')
    phases = dict.fromkeys(('coefficients', 'bracket', 'newton', 'proof', 'weight'), 0.0)
    passes, info, stats = {}, {'mode': mode, 'low_bits': S_LOW_BITS, 'cache_steps': cache_steps}, {}
    exact = 0.0
    ok, error, node, weight = False, None, None, None
    with _PassCounter(ar) as pc:
        def run(phase, fn, *args):
            """fn(*args), its time and its recurrence passes added to the phase"""
            before = pc.snapshot()
            t = time.perf_counter()
            try:
                return fn(*args)
            finally:
                phases[phase] += time.perf_counter() - t
                tot = passes.setdefault(phase, dict.fromkeys(_PassCounter.NAMES, 0))
                for k, v in pc.snapshot().items():
                    tot[k] += v - before[k]
        try:
            ref = ar.Reference(n, a, b)
            P_lo = ref.prec_for(S_LOW_BITS)
            E = s_proof_bits(ar, n, d)
            info.update(prec_low=P_lo, E_start=E)
            # ---- (0) P_n's recurrence coefficients, cached once as exact Arb numbers (else: per pass, as arb_reference)
            info['coefficient_cache'] = n - 1 <= max(cache_steps, ar.Steps.CACHE_STEPS)
            if n - 1 <= cache_steps:
                ref._steps = run('coefficients', s_cached_steps, ar, ref.fam, n)   # Reference.steps returns it
            # ---- (1) bracketing from [-1, 1] by Sturm counts at low precision, (2) Newton with precision doubling
            state = run('bracket', s_bracket, ref, l, P_lo, mode, S_EXTRA_HALVINGS, None, stats)
            info['isolation_counts'] = stats['counts'] - S_EXTRA_HALVINGS     # each further halving is one count
            x, retries = None, 0
            while True:
                x = run('newton', s_newton, ref, state[0], state[1], E, stats)
                if x is not None or retries >= S_MAX_NEWTON_RETRIES:
                    break
                retries += 1                            # Newton left the bracket or stalled: halve it, retry
                state = run('bracket', s_bracket, ref, l, P_lo, mode, 1, state, stats)
            info.update(newton_retries=retries, bracket_width_log2=ar._log2_ratio(state[1] - state[0], ar.fmpq(1)))
            if x is None:
                raise ar._Undecided('Newton did not converge inside the isolating bracket')
            # ---- (3) proof: Sturm counts at exact dyadics x* -/+ 2^-E (Newton inside the isolating bracket if not)
            loc = run('proof', ref.locate, l, x, E, state[0], state[1])
            # ---- (4) the D-place rounding of the node, decided exactly (a boundary inside: one more count)
            t = time.perf_counter()
            lo_n, hi_n, z_exact = loc.lo, loc.hi, None
            Nlo, Nhi = ar.round_fixed(lo_n, d), ar.round_fixed(hi_n, d)
            exact += time.perf_counter() - t
            N = Nlo if Nlo == Nhi else None
            if N is None and Nhi == Nlo + 1:
                m = ar.fixed_boundary(Nlo, Nhi, d)
                s = run('proof', ref.side, l, m, loc)
                if s is not None and s > 0:
                    lo_n, N = m, Nhi
                elif s is not None and s < 0:
                    hi_n, N = m, Nlo
                elif s == 0:                            # exactly the decimal tie m (exact evaluation, n <= 2000)
                    z_exact, N = m, ar.round_fixed(m, d)
                    lo_n = hi_n = m
                    info['node_tie'] = True
            if N is None:
                raise ar._Undecided('node rounding not decided (an exact decimal tie, or the zero within 2^-%d of a '
                                    'rounding boundary)' % loc.P)
            # ---- (5) the Szego weight in ball arithmetic and its D-significant-digit rounding, refined until decided
            P, W, rounds, wl, wh = loc.P, None, 0, None, None
            while True:
                with ar._prec(P):
                    X = ar.ball(z_exact) if z_exact is not None else ar.ball(lo_n, hi_n)
                W = run('weight', ref.weight, X, P)
                t = time.perf_counter()
                M = None
                if W.is_finite() and W > 0:
                    wl, wh = ar.arb_bounds(W)
                    r1, r2 = ar.round_sig(wl, d), ar.round_sig(wh, d)
                    M = r1 if r1 == r2 else None
                exact += time.perf_counter() - t
                if M is not None or rounds >= S_MAX_WEIGHT_ROUNDS:
                    break
                rounds += 1                             # narrower zero enclosure and more precision
                step = 64 << rounds
                E += step
                P += step
                if z_exact is None:
                    loc = run('proof', ref.locate, l, loc.x, E, state[0], state[1])
                    lo_n, hi_n = max(lo_n, loc.lo), min(hi_n, loc.hi)
                    P = max(P, loc.P)
            info.update(weight_rounds=rounds, E_final=E, prec_final=ref.max_prec)
            if M is None:
                raise ar._Undecided('weight rounding not decided after %d refinements (an exact decimal tie, or '
                                    'extremely close to a rounding boundary)' % rounds)
            node = (fixed_string(N, d), _fmpq_str(lo_n), _fmpq_str(hi_n))
            weight = (sig_string(M[0], M[1], d), _fmpq_str(wl), _fmpq_str(wh))
            ok = True
        except (ar._Undecided, ar._Fail) as e:
            error = 'undecided: %s' % e
    compute = sum(phases.values())
    info.update(stats)
    passes['total'] = pc.snapshot()
    entries = [(l, node[0], weight[0])] if ok else []
    out.update(ok=ok, n_undecided=0 if ok else 1, undecided=[] if ok else [l], compute=compute, phases=phases,
               exact_checks=exact, passes=passes, s_info=info, prec_start=info.get('prec_low'),
               prec_final=info.get('prec_final'), raised=bool(info.get('newton_retries') or info.get('weight_rounds')),
               product_sha256=_product_hash(entries))
    if error:
        out['error'] = error
    if spec.get('emit') and ok:
        out['nodes'] = [[l, node[0], node[1], node[2]]]
        out['weights'] = [[l, weight[0], weight[1], weight[2]]]
        # untimed context, in the cross-check run only: the time per step of one count at the bracketing precision
        # and at the proof precision (at the lower end of the isolating bracket, a point counted at the former)
        out['s_info']['step_calibration'] = s_step_calibration(ar, ref, state[0], (info['prec_low'], loc.P))


def worker_entry(spec_json, t_first=None):
    """run one Arb/FLINT route in this (fresh) process and print one JSON line. t_first: perf_counter at the first
    statement of the worker command (before this module is imported); with the entry and exit times it lets the
    parent split the process time (perf_counter is a system-wide clock on Windows and Linux; the parent checks
    that the stamps fall inside the process lifetime it saw)"""
    t_entry = time.perf_counter()
    spec = json.loads(spec_json)
    out = {'route': spec['route']}
    try:
        {'L': worker_L, 'G': worker_G, 'S': worker_S}[spec['route']](spec, out)
    except Exception as e:                              # report, never hang the parent
        import traceback
        out.update(ok=False, error='%s: %s' % (type(e).__name__, e), traceback=traceback.format_exc()[-3000:])
    t_exit = time.perf_counter()
    out['t_worker'] = t_exit - t_entry
    out['clock'] = {'first': t_first, 'entry': t_entry, 'exit': t_exit}
    sys.stdout.write(json.dumps(out) + '\n')
    sys.stdout.flush()


# ====================================================================== parent: processes, load, environment
def worker_interpreter():
    """(interpreter, site-packages to prepend). On Windows a venv's python.exe is a launcher that starts the base
    interpreter as a child; workers run on the base interpreter directly, with the venv's site-packages first on
    sys.path, so that the measured process is the one doing the work (and no launcher start-up is added)."""
    import site
    base = getattr(sys, '_base_executable', None)
    if (os.name == 'nt' and sys.prefix != sys.base_prefix and base and os.path.isfile(base)
            and os.path.normcase(os.path.abspath(base)) != os.path.normcase(os.path.abspath(sys.executable))):
        return base, [p for p in site.getsitepackages() if p.lower().endswith('site-packages')]
    return sys.executable, []


def python_command(code, *args):
    exe, sites = worker_interpreter()
    if sites:
        code = 'import sys; sys.path[0:0] = %r; ' % sites + code
    return [exe, '-I', '-c', code] + [str(a) for a in args]


def worker_command(spec):
    return python_command('import time; _t = time.perf_counter(); import sys; sys.path.insert(0, sys.argv[1]); '
                          'import compare_arb; compare_arb.worker_entry(sys.argv[2], _t)', HERE, json.dumps(spec))


def _win_k32():
    import ctypes
    return ctypes.windll.kernel32


def _ft(x):
    return (x.dwHighDateTime << 32) | x.dwLowDateTime


def system_times():
    """(idle, total) cumulative CPU times of the whole system, or None if unsupported"""
    if os.name == 'nt':
        import ctypes
        from ctypes import wintypes
        i, k, u = wintypes.FILETIME(), wintypes.FILETIME(), wintypes.FILETIME()
        if not _win_k32().GetSystemTimes(ctypes.byref(i), ctypes.byref(k), ctypes.byref(u)):
            return None
        return _ft(i), _ft(k) + _ft(u)                  # kernel time includes idle time
    try:
        with open('/proc/stat') as f:
            vals = [int(v) for v in f.readline().split()[1:]]
        return vals[3] + (vals[4] if len(vals) > 4 else 0), sum(vals)
    except OSError:
        return None


def busy_percent(a, b):
    if a is None or b is None or b[1] <= a[1]:
        return None
    return 100.0 * (1 - (b[0] - a[0]) / (b[1] - a[1]))


def wait_quiet(threshold, max_wait):
    t0 = time.perf_counter()
    while True:
        a = system_times()
        time.sleep(1.0)
        bp = busy_percent(a, system_times())
        waited = time.perf_counter() - t0
        if bp is None:
            return {'pre_busy': None, 'waited': round(waited, 1), 'quiet': None}
        if bp < threshold:
            return {'pre_busy': round(bp, 1), 'waited': round(waited, 1), 'quiet': True}
        if waited > max_wait:
            return {'pre_busy': round(bp, 1), 'waited': round(waited, 1), 'quiet': False}


def _proc_metrics(proc):
    """lifetime, CPU seconds and peak working set of an exited child (Windows), else Nones"""
    if os.name != 'nt':
        return None, None, None
    import ctypes
    from ctypes import wintypes
    k32 = _win_k32()
    h = wintypes.HANDLE(int(proc._handle))
    c, e, k, u = (wintypes.FILETIME() for _ in range(4))
    life = cpu = peak = None
    if k32.GetProcessTimes(h, ctypes.byref(c), ctypes.byref(e), ctypes.byref(k), ctypes.byref(u)):
        life, cpu = (_ft(e) - _ft(c)) / 1e7, (_ft(k) + _ft(u)) / 1e7

    class PMC(ctypes.Structure):
        _fields_ = [('cb', wintypes.DWORD), ('PageFaultCount', wintypes.DWORD)] + \
                   [(f, ctypes.c_size_t) for f in ('PeakWorkingSetSize', 'WorkingSetSize', 'QuotaPeakPagedPoolUsage',
                                                   'QuotaPagedPoolUsage', 'QuotaPeakNonPagedPoolUsage',
                                                   'QuotaNonPagedPoolUsage', 'PagefileUsage', 'PeakPagefileUsage')]
    pmc = PMC()
    pmc.cb = ctypes.sizeof(PMC)
    if k32.K32GetProcessMemoryInfo(h, ctypes.byref(pmc), pmc.cb):
        peak = pmc.PeakWorkingSetSize
    return life, cpu, peak


def run_timed(cmd, timeout, cwd=None):
    """run a process; wall time as seen by the parent, plus CPU time, lifetime, peak memory, machine busy %"""
    import subprocess
    a = system_times()
    t = time.perf_counter()
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=cwd)
    try:
        out, err = p.communicate(timeout=timeout)
        timed_out = False
    except subprocess.TimeoutExpired:
        p.kill()
        out, err = p.communicate()
        timed_out = True
    t_end = time.perf_counter()
    wall = t_end - t
    busy = busy_percent(a, system_times())
    life, cpu, peak = _proc_metrics(p)
    return {'wall': wall, 't_start': t, 't_end': t_end, 'proc_life': life, 'proc_cpu': cpu,
            'peak_ws_mb': None if peak is None else peak / 2 ** 20,
            'exit': p.returncode, 'timed_out': timed_out, 'run_busy': None if busy is None else round(busy, 1),
            'stdout': out.decode('utf-8', 'replace'), 'stderr': err.decode('utf-8', 'replace')}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def cpu_name():
    try:
        if os.name == 'nt':
            import winreg
            k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r'HARDWARE\DESCRIPTION\System\CentralProcessor\0')
            return winreg.QueryValueEx(k, 'ProcessorNameString')[0].strip()
        with open('/proc/cpuinfo') as f:
            for line in f:
                if line.startswith('model name'):
                    return line.split(':', 1)[1].strip()
    except OSError:
        pass
    import platform
    return platform.processor() or None


def ram_bytes():
    try:
        if os.name == 'nt':
            import ctypes

            class MS(ctypes.Structure):
                _fields_ = [('dwLength', ctypes.c_uint32), ('dwMemoryLoad', ctypes.c_uint32)] + \
                           [(f, ctypes.c_uint64) for f in ('ullTotalPhys', 'ullAvailPhys', 'ullTotalPageFile',
                                                           'ullAvailPageFile', 'ullTotalVirtual', 'ullAvailVirtual',
                                                           'ullAvailExtendedVirtual')]
            ms = MS()
            ms.dwLength = ctypes.sizeof(MS)
            _win_k32().GlobalMemoryStatusEx(ctypes.byref(ms))
            return ms.ullTotalPhys
        return os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES')
    except (OSError, ValueError, AttributeError):
        return None


def _git(*args):
    import subprocess
    try:
        r = subprocess.run(['git', '-C', REPO_ROOT] + list(args), capture_output=True, text=True, timeout=30)
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def startup_baselines(exe, reps=5, load=None):
    """context only (never subtracted from a timing): whole-process times of a trivial JacobiRoots run
    (JR_BASELINE_ARGS: process start-up, a degree-2 problem, exit), of an empty interpreter and of 'import flint'
    on the interpreter the workers use, and of 'import flint' through this script's own interpreter (on Windows a
    venv launcher); each run after the same load wait as the timed runs"""
    trials = {'jacobiroots_trivial': [exe] + JR_BASELINE_ARGS,
              'worker_interpreter_pass': python_command('pass'),
              'worker_interpreter_import_flint': python_command('import flint'),
              'this_interpreter_import_flint': [sys.executable, '-c', 'import flint']}
    res = {}
    for name, cmd in trials.items():
        ws = []
        for _ in range(reps):
            if load:
                wait_quiet(*load)
            ws.append(run_timed(cmd, 120)['wall'])
        res[name] = {'median': median(ws), 'min': min(ws), 'reps': reps}
    res['jacobiroots_trivial']['args'] = JR_BASELINE_ARGS
    return res


def environment(exe):
    import platform
    import subprocess
    env = {'os': platform.platform(), 'cpu': cpu_name(), 'logical_cpus': os.cpu_count(), 'ram_bytes': ram_bytes(),
           'python': sys.version.split()[0], 'python_executable': sys.executable,
           'worker_interpreter': worker_interpreter()[0]}
    try:
        r = subprocess.run(python_command('import flint, json; print(json.dumps([flint.__version__, '
                                          'getattr(flint, "__FLINT_VERSION__", None), flint.__file__]))'),
                           capture_output=True, text=True, timeout=120)
        env['python_flint'], env['flint'], env['flint_module'] = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception as e:                              # noqa: BLE001
        env['python_flint_error'] = str(e)
    env['exe'] = os.path.abspath(exe)
    env['exe_sha256'] = sha256_file(exe)
    env['exe_is_pinned_path'] = os.path.normcase(os.path.abspath(exe)) == os.path.normcase(os.path.abspath(PINNED_EXE))
    env['exe_sha256_matches_pinned_prefix'] = env['exe_sha256'].startswith(PINNED_SHA256_PREFIX)
    env['pinned_commit'] = PINNED_COMMIT
    env['worktree_commit'] = _git('rev-parse', 'HEAD')
    diff = _git('diff', '--name-only', PINNED_COMMIT, '--', 'main.cpp', 'CMakeLists.txt')
    env['sources_differ_from_pinned'] = None if diff is None else bool(diff)
    return env


# ====================================================================== parent: one case
def log(msg):
    print(msg, flush=True)


def run_worker(spec, timeout, load):
    rec = {'load': wait_quiet(*load) if load else None}
    r = run_timed(worker_command(spec), timeout, cwd=REPO_ROOT)
    res = None
    for line in reversed(r['stdout'].splitlines()):
        if line.startswith('{'):
            try:
                res = json.loads(line)
            except ValueError:
                res = None
            break
    if res is None:
        res = {'ok': False, 'error': 'timeout' if r['timed_out'] else 'no worker output', 'stderr': r['stderr'][-2000:]}
    rec.update({k: v for k, v in r.items() if k not in ('stdout', 'stderr')})
    rec['result'] = res
    rec['breakdown'] = process_breakdown(r, res)
    return rec


def process_breakdown(run, res):
    """the worker's whole-process wall time split into parts (seconds), from the parent's start/end stamps and the
    worker's own perf_counter stamps; None unless the stamps are consistent (shared clock, ordered)"""
    c = res.get('clock') or {}
    ts, tf, te, tx, tend = run.get('t_start'), c.get('first'), c.get('entry'), c.get('exit'), run.get('t_end')
    if None in (ts, tf, te, tx, tend) or not ts <= tf <= te <= tx <= tend:
        return None
    worker = tx - te
    parts = [res.get('t_import'), res.get('compute'), res.get('exact_checks')]
    return {'interpreter_start': tf - ts, 'harness_import': te - tf,
            'import_flint': res.get('t_import_flint'), 'ctypes_setup': res.get('t_ctypes'),
            'compute': res.get('compute'), 'exact_checks': res.get('exact_checks'),
            'other_in_worker': None if None in parts else worker - sum(parts),
            'teardown': tend - tx, 'process': tend - ts}


def run_jr(exe, args, timeout, load):
    rec = {'load': wait_quiet(*load) if load else None}
    r = run_timed([exe] + args, timeout)
    parsed = parse_jr_output(r['stdout'])
    rec.update({k: v for k, v in r.items() if k not in ('stdout', 'stderr')})
    rec.update(status=parsed['status'], summary=parsed['summary'], stderr=r['stderr'].strip()[:1000])
    parsed['stdout'] = r['stdout']
    return rec, parsed


def reference_from_worker(res):
    nodes = {l: (s, Fraction(lo), Fraction(hi)) for l, s, lo, hi in res.get('nodes', [])}
    weights = {l: (s, Fraction(lo), Fraction(hi)) for l, s, lo, hi in res.get('weights', [])}
    return {'nodes': nodes, 'weights': weights}


def _slim_alt(rec):
    """a timed worker sample without the bulky reference values"""
    res = rec['result']
    keep = ('ok', 'error', 'compute', 'phases', 'exact_checks', 't_import', 't_import_flint', 't_ctypes', 't_worker',
            'prec_start', 'prec_final', 'prec_nodes', 'prec_weights_start', 'prec_weights', 'raised', 'attempts',
            'isolate_attempts', 'weight_attempts', 'weight_precision_model', 'refine_seconds', 'product_sha256',
            'n_undecided', 'flint_threads', 'info', 'undecided', 'traceback', 'stderr', 'passes', 's_info')
    out = {k: v for k, v in rec.items() if k != 'result'}
    out.update({k: res[k] for k in keep if k in res})
    return out


def _quiet(s):
    """False for a timed sample that started only after giving up on the load threshold (--load-max-wait)"""
    return not (s.get('load') and s['load'].get('quiet') is False)


def _cpu_per_wall(samples):
    """median process CPU time / wall time over the samples of at least CPU_WALL_MIN_S (Windows process CPU time
    has a 15.6 ms granularity, so shorter runs say nothing about the number of busy cores)"""
    return median([s['proc_cpu'] / s['wall'] for s in samples
                   if s.get('proc_cpu') is not None and s['wall'] >= CPU_WALL_MIN_S])


BREAKDOWN_KEYS = ('interpreter_start', 'harness_import', 'import_flint', 'ctypes_setup', 'compute', 'exact_checks',
                  'other_in_worker', 'teardown', 'process')


def run_case(case, opts, exe, fingerprint=None):
    d, n = case['d'], case['n']
    expected = expected_indices(n, case['a'], case['b'], case['mode'], case['k'])
    spec = {'route': case['route'], 'n': n, 'd': d, 'a': case['a'], 'b': case['b'], 'mode': case['mode'],
            'k': case['k'], 'refine': opts.g_refine, 'bracket': getattr(opts, 's_bracket', S_BRACKET_DEFAULT),
            'cache_steps': getattr(opts, 's_cache_steps', S_CACHE_STEPS)}
    rec = {'id': case['id'], 'case': case, 'expected_count': len(expected), 'fingerprint': fingerprint,
           'jr_args_timed': jr_args(case, True), 'jr_args_check': jr_args(case, False)}
    log('== %s' % case['id'])
    # ---- correctness cross-check (untimed): JacobiRoots without -q against the emitted reference values
    jr_rec, jr_parsed = run_jr(exe, rec['jr_args_check'], opts.timeout, None)
    jr_parsed['exit'] = jr_rec['exit']
    ref_rec = run_worker(dict(spec, emit=True), opts.timeout, None)
    ref = ref_rec['result']
    if ref.get('ok'):
        cc = crosscheck(d, expected, jr_parsed, reference_from_worker(ref))
    else:
        cc = {'passed': False, 'problems': [{'kind': 'reference route failed', 'error': ref.get('error'),
                                             'traceback': ref.get('traceback'), 'stderr': ref.get('stderr')}]}
    cc['jr_untimed'] = {k: jr_rec[k] for k in ('wall', 'exit', 'status', 'summary', 'stderr')}
    cc['reference_untimed'] = _slim_alt(ref_rec)
    rec['crosscheck'] = cc
    rec['artifacts'] = save_artifacts(opts.outdir, case, jr_parsed['stdout'], ref)
    log('   cross-check: %s  nodes %s/%s  weights %s/%s  JacobiRoots %s exit %s%s' % (
        'PASSED' if cc['passed'] else 'FAILED', cc.get('nodes_agree'), len(expected), cc.get('weights_agree'),
        len(expected), jr_rec['status'], jr_rec['exit'],
        '' if cc['passed'] else '  ' + json.dumps(cc.get('problems', [])[:3])[:600]))
    if not ref.get('ok'):                               # no reference product: nothing comparable to time
        rec.update(jr_samples=[], alt_samples=[], medians={}, timed_runs_ok=False, not_quiet_samples=0, passed=False)
        log('   reference route failed: %s; timing skipped' % ref.get('error'))
        return rec
    jr_sig = summary_signature(jr_rec['summary'])
    # ---- timed runs, interleaved: JacobiRoots (-q) and a fresh Arb/FLINT worker. A sample that started without
    #      reaching the load threshold is kept but does not count: another one is taken (at most 2x the repeats)
    load = None if opts.no_load_wait else (opts.load_threshold, opts.load_max_wait)
    jr_s, alt_s = [], []
    want = {'jr': opts.repeat or None, 'alt': opts.repeat or None}

    def need(side, samples):
        w = want[side]
        return w is None or (sum(map(_quiet, samples)) < w and len(samples) < 2 * w)

    while need('jr', jr_s) or need('alt', alt_s):
        if need('jr', jr_s):
            s, _ = run_jr(exe, rec['jr_args_timed'], opts.timeout, load)
            s['summary_matches_untimed'] = summary_signature(s['summary']) == jr_sig
            jr_s.append(s)
            if want['jr'] is None:
                want['jr'] = 5 if s['wall'] < REPEAT_SPLIT_S else 3
            log('   JR  #%d %-20s exit %s summary %s wall %.4f s cpu %s pre-busy %s run-busy %s' % (
                len(jr_s), s['status'], s['exit'], 'same' if s['summary_matches_untimed'] else 'DIFFERENT',
                s['wall'], _f(s['proc_cpu']), (s['load'] or {}).get('pre_busy'), s['run_busy']))
        if need('alt', alt_s):
            s = _slim_alt(run_worker(spec, opts.timeout, load))
            alt_s.append(s)
            if want['alt'] is None:
                want['alt'] = 5 if s['wall'] < REPEAT_SPLIT_S else 3
            log('   ALT #%d ok %s compute %s process %.4f s cpu %s prec %s->%s pre-busy %s run-busy %s' % (
                len(alt_s), s.get('ok'), _f(s.get('compute')), s['wall'], _f(s['proc_cpu']), s.get('prec_start'),
                s.get('prec_final', s.get('prec_weights')), (s['load'] or {}).get('pre_busy'), s['run_busy']))
    rec['jr_samples'], rec['alt_samples'] = jr_s, alt_s
    ref_hash = ref.get('product_sha256')
    jr_ok = all(s['exit'] == 0 and s['status'] in CERTIFIED and s['summary_matches_untimed'] for s in jr_s)
    alt_ok = all(s.get('ok') and s.get('product_sha256') == ref_hash for s in alt_s)
    jr_q, alt_q = [s for s in jr_s if _quiet(s)], [s for s in alt_s if _quiet(s)]
    jr_m, alt_m = jr_q or jr_s, alt_q or alt_s          # the samples that reached the threshold; if none did, all
    busy = [s['run_busy'] for s in jr_s + alt_s if s.get('run_busy') is not None]
    pre = [s['load']['pre_busy'] for s in jr_s + alt_s if s.get('load') and s['load'].get('pre_busy') is not None]
    med = {'jr_wall': median([s['wall'] for s in jr_m]), 'jr_cpu': median([s['proc_cpu'] for s in jr_m]),
           'alt_compute': median([s.get('compute') for s in alt_m]), 'alt_wall': median([s['wall'] for s in alt_m]),
           'alt_cpu': median([s['proc_cpu'] for s in alt_m]),
           'alt_exact_checks': median([s.get('exact_checks') for s in alt_m]),
           'jr_peak_mb': max([s['peak_ws_mb'] for s in jr_s if s['peak_ws_mb'] is not None], default=None),
           'alt_peak_mb': max([s['peak_ws_mb'] for s in alt_s if s['peak_ws_mb'] is not None], default=None),
           'samples_used': [len(jr_m), len(alt_m)], 'samples_taken': [len(jr_s), len(alt_s)],
           'medians_include_not_quiet': [not jr_q, not alt_q],
           'run_busy_range': [min(busy), max(busy)] if busy else None, 'pre_busy_max': max(pre) if pre else None,
           'jr_cpu_per_wall': _cpu_per_wall(jr_m), 'alt_cpu_per_wall': _cpu_per_wall(alt_m)}
    for ph in ('construct', 'isolate', 'weights', 'legendre_p_root', 'coefficients', 'bracket', 'newton', 'proof',
               'weight'):
        vals = [s.get('phases', {}).get(ph) for s in alt_m]
        if any(v is not None for v in vals):
            med['alt_' + ph] = median(vals)
    if case['route'] == 'G':
        med['alt_refine'] = median([s.get('refine_seconds') for s in alt_m])
    if case['route'] == 'S':                            # deterministic: the same in every run (checked)
        med['alt_passes'] = (alt_m[0].get('passes') or {}).get('total') if alt_m else None
        med['alt_passes_same'] = len({json.dumps(s.get('passes'), sort_keys=True) for s in alt_s}) == 1
    bds = [s['breakdown'] for s in alt_m if s.get('breakdown')]
    med['alt_breakdown'] = {k: median([b.get(k) for b in bds]) for k in BREAKDOWN_KEYS} if bds else None
    med['ratio_vs_compute'] = med['jr_wall'] / med['alt_compute'] if med['alt_compute'] else None
    med['ratio_vs_process'] = med['jr_wall'] / med['alt_wall'] if med['alt_wall'] else None
    rec['medians'] = med
    rec['timed_runs_ok'] = jr_ok and alt_ok
    rec['not_quiet_samples'] = sum(1 for s in jr_s + alt_s if not _quiet(s))
    rec['passed'] = bool(cc['passed'] and jr_ok and alt_ok)
    log('   median: JR %s | alt compute %s, process %s | JR/Arb %s / %s | %s' % (
        fmt_time(med['jr_wall']), fmt_time(med['alt_compute']), fmt_time(med['alt_wall']),
        fmt_ratio(med['ratio_vs_compute']), fmt_ratio(med['ratio_vs_process']), 'OK' if rec['passed'] else 'FAILED'))
    return rec


def failed_record(case, exc, fingerprint=None):
    """a case whose run raised: recorded as failed (with the exception) so that the remaining cases still run"""
    import traceback
    return {'id': case['id'], 'case': case, 'fingerprint': fingerprint,
            'expected_count': len(expected_indices(case['n'], case['a'], case['b'], case['mode'], case['k'])),
            'crosscheck': {'passed': False, 'problems': [{'kind': 'harness exception',
                                                          'error': '%s: %s' % (type(exc).__name__, exc)}]},
            'error': '%s: %s' % (type(exc).__name__, exc), 'traceback': traceback.format_exc()[-3000:],
            'jr_samples': [], 'alt_samples': [], 'medians': {}, 'timed_runs_ok': False, 'not_quiet_samples': 0,
            'passed': False}


def startup_annotations(med, baselines):
    """start-up context of a case: whether each side's median is below STARTUP_FACTOR x its start-up baseline
    (JacobiRoots: the trivial run; Arb: worker interpreter with 'import flint'), and the ratio of JacobiRoots net
    of its start-up to Arb compute, given only where JacobiRoots is not start-up dominated"""
    bl = baselines or {}
    jb = (bl.get('jacobiroots_trivial') or {}).get('median')
    ab = (bl.get('worker_interpreter_import_flint') or {}).get('median')
    jw, aw, ac = med.get('jr_wall'), med.get('alt_wall'), med.get('alt_compute')
    out = {'jr_baseline': jb, 'alt_baseline': ab, 'factor': STARTUP_FACTOR,
           'jr_startup_dominated': None if jb is None or jw is None else jw < STARTUP_FACTOR * jb,
           'alt_startup_dominated': None if ab is None or aw is None else aw < STARTUP_FACTOR * ab}
    out['ratio_net_vs_compute'] = (jw - jb) / ac if out['jr_startup_dominated'] is False and ac else None
    return out


def annotate(report):
    for rec in report['cases']:
        rec['startup'] = startup_annotations(rec.get('medians') or {}, report.get('baselines'))
    return report


def _f(x):
    return '-' if x is None else '%.4f' % x


def save_artifacts(outdir, case, jr_stdout, ref):
    """the cross-checked JacobiRoots output and the Arb/FLINT-derived rounded product, under <outdir>/runs"""
    runs = os.path.join(outdir, 'runs')
    os.makedirs(runs, exist_ok=True)
    safe = case['id'].replace('/', '_')
    paths = {'jacobiroots_stdout': os.path.join(runs, safe + '.jacobiroots.txt'),
             'reference_product': os.path.join(runs, safe + '.reference.txt')}
    _atomic_write(paths['jacobiroots_stdout'], jr_stdout.replace('\r\n', '\n'))
    weights = {w[0]: w[1] for w in ref.get('weights', [])}
    lines = ['# %s: index, node rounded to %d places, weight rounded to %d significant digits (from Arb/FLINT balls)'
             % (case['id'], case['d'], case['d'])]
    lines += ['%d %s %s' % (l, x, weights.get(l, 'undecided')) for l, x, _, _ in ref.get('nodes', [])]
    _atomic_write(paths['reference_product'], '\n'.join(lines) + '\n')
    return {k: os.path.relpath(v, outdir).replace(os.sep, '/') for k, v in paths.items()}


# ====================================================================== report
def _digits_cell(rec):
    cc = rec['crosscheck']
    n = rec['expected_count']
    if cc.get('passed'):
        return 'yes (%d+%d)' % (cc['nodes_agree'], cc['weights_agree'])
    extra = []
    if cc.get('format_only'):
        extra.append('%d format-only' % cc['format_only'])
    if ('status' in cc and cc['status'] not in CERTIFIED) or ('exit' in cc and cc['exit'] != 0):
        extra.append('JacobiRoots status %s, exit %s' % (cc.get('status'), cc.get('exit')))
    kinds = sorted({p.get('kind') for p in cc.get('problems', [])}
                   - {'node digits', 'weight digits', 'node format only', 'weight format only',
                      'status not certified', 'exit code'})
    if kinds:
        extra.append('; '.join(kinds))
    return 'NO (nodes %s/%d, weights %s/%d%s)' % (cc.get('nodes_agree', 0), n, cc.get('weights_agree', 0), n,
                                                 ''.join('; ' + e for e in extra))


def _prec_note(rec):
    s = rec['alt_samples'][0] if rec.get('alt_samples') else {}
    if not s:
        return '-'
    if rec['case']['route'] == 'S':
        si = s.get('s_info') or {}
        extra = []
        if si.get('newton_retries'):
            extra.append('%d Newton restarts' % si['newton_retries'])
        if si.get('weight_rounds'):
            extra.append('%d weight refinements' % si['weight_rounds'])
        if si.get('coefficient_cache') is False:
            extra.append('coefficients regenerated in every pass')
        return 'counts %s bits (%s); proof 2^-%s, up to %s bits%s' % (
            si.get('prec_low'), si.get('mode'), si.get('E_start'), si.get('prec_final'),
            ''.join('; ' + e for e in extra))
    if rec['case']['route'] == 'L':
        att = s.get('attempts') or []
        if len(att) <= 1:
            return '%s bits, no raise' % s.get('prec_start')
        return '%s bits; %d of %d raised, up to %s bits' % (att[0]['prec'], att[1]['calls'], att[0]['calls'],
                                                           att[-1]['prec'])
    ia, wa = s.get('isolate_attempts') or [], s.get('weight_attempts') or []
    refined = sum(a.get('refined', 0) for a in wa)
    return 'nodes %s bits%s; weights %s bits%s%s' % (
        s.get('prec_nodes'), '' if len(ia) <= 1 else ' (%d attempts)' % len(ia), s.get('prec_weights_start'),
        '' if len(wa) <= 1 else ', %d attempts up to %s bits' % (len(wa), s.get('prec_weights')),
        ', %d root balls refined' % refined if refined else '')


def _startup_mark(flag):
    return ' [s]' if flag else ''


def render_markdown(report):
    env, st = report['environment'], report['settings']
    annotate(report)
    lines = ['# JacobiRoots compared with Arb/FLINT: certified, correctly rounded nodes and weights', '',
             'Generated %s by `reproducibility/compare_arb.py`.' % report['generated'], '']
    ram = env.get('ram_bytes')
    ncpu = env.get('logical_cpus')
    lines += ['**Environment.** %s, %s logical CPUs, %s; %s. Python %s, python-flint %s (FLINT %s). JacobiRoots: '
              '`%s` (SHA-256 `%s`%s). Workers run on `%s`.' % (
                  env.get('cpu'), ncpu, '%.0f GB RAM' % (ram / 2 ** 30) if ram else 'RAM unknown',
                  env.get('os'), env.get('python'), env.get('python_flint'), env.get('flint'), env.get('exe'),
                  (env.get('exe_sha256') or '')[:16] + '...',
                  ', pinned build of commit %s' % PINNED_COMMIT if env.get('exe_sha256_matches_pinned_prefix') else '',
                  env.get('worker_interpreter')), '']
    bl = report.get('baselines') or {}
    if bl:
        jb = bl.get('jacobiroots_trivial') or {}
        lines += ['**Process start-up baselines (context; never subtracted from a timing).** JacobiRoots, trivial run '
                  '`%s`: %s. Worker interpreter, empty: %s; with `import flint`: %s. This script\'s interpreter with '
                  '`import flint`: %s (medians of %s runs). **[s]** marks a median below %g times its side\'s baseline '
                  '(JacobiRoots: the trivial run; Arb: the worker interpreter with `import flint`): such a time is '
                  'mostly process start-up, not computation.' % (
                      ' '.join(jb.get('args') or JR_BASELINE_ARGS), fmt_time(jb.get('median')),
                      fmt_time((bl.get('worker_interpreter_pass') or {}).get('median')),
                      fmt_time((bl.get('worker_interpreter_import_flint') or {}).get('median')),
                      fmt_time((bl.get('this_interpreter_import_flint') or {}).get('median')),
                      jb.get('reps'), STARTUP_FACTOR), '']
    else:
        lines += ['**Process start-up baselines** were not measured (--no-baselines): start-up dominated times are not '
                  'marked and the net ratio is not given.', '']
    thr = st.get('load_threshold')
    load_txt = ('off (--no-load-wait)' if st.get('no_load_wait') else
                'before each timed run, system-wide CPU busy below %s%% of all %s logical CPUs (about %.1f CPUs) '
                'over 1 s; a run that started only after giving up (%s s) is replaced (up to twice the repeats in '
                'all) and left out of the medians unless no run of that side reached the threshold' % (
                    thr, ncpu, (thr or 0) * (ncpu or 0) / 100, st.get('load_max_wait')))
    lines += ['**Method.** Both sides deliver every node correctly rounded to D decimal places and every weight to D '
              'significant digits (half away from zero), certified. *JacobiRoots*: whole process with `-w -j 1 -q` (`-q` '
              'prints only the summary line but computes every rounded value). *Arb compute*: in a fresh worker '
              'process, the library calls of all precision attempts (route L: `arb.legendre_p_root(n, k, '
              'weight=True)`; route G: exact polynomial construction, FLINT `arb_fmpz_poly_real_roots` on the full '
              'polynomial, and Szego weights in Arb ball arithmetic (for a = b on the half-degree polynomial in x^2) '
              'with a starting precision covering the Horner cancellation bound, root balls refined (%s) only when '
              'they limit a weight; route S, one node and its weight from scratch, Python user code on python-flint '
              'with the machinery of `arb_reference.py`: the recurrence coefficients cached as exact Arb numbers, the '
              'zero bracketed from [-1, 1] by Sturm counts of the ratio recurrence in Arb ball arithmetic (%s), Newton '
              'with precision doubling, the index proved by Sturm counts at exact dyadics around the Newton point, the '
              'Szego weight with Arb `lgamma`; see its cost model below). *Arb process*: the whole worker process as '
              'seen by the parent: interpreter '
              'start-up, importing the harness module, `import flint` (route G: also loading libflint through ctypes '
              'and its layout self-check), compute, the exact rounding decisions, and teardown (split in the last '
              'table). Times are medians of %s fresh processes per side; load wait: %s. **Faster** columns: the '
              'faster side and by what factor, from the ratio JacobiRoots time / Arb time (vs compute, vs process); '
              '*JR net vs compute* uses (JacobiRoots - its trivial-run baseline) / Arb compute and is given only for '
              'rows where JacobiRoots is not start-up dominated. *Digits agree*: an untimed JacobiRoots run without '
              '`-q` printed every node and weight string identical to the value rounded from the Arb/FLINT balls '
              '(count nodes+weights; a different spelling of the same value would fail), with a certified status, '
              'exit 0, and enclosures meeting the Arb balls. Every timed Arb run produced the same SHA-256 of its '
              'rounded product; every timed JacobiRoots run was certified, exited 0 and printed the same summary line '
              '(apart from timers) as the cross-checked run.' % (
                  st.get('g_refine'), S_BRACKET_TEXT.get(st.get('s_bracket') or S_BRACKET_DEFAULT, st.get('s_bracket')),
                  st.get('repeat') or '5 (3 if a run takes >= 10 s)', load_txt), '']
    lines += ['| Route | a | b | n | k | D | JacobiRoots | Arb compute / process | Faster: vs compute / vs process '
              '| Faster: JR net vs compute | Digits agree |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for rec in report['cases']:
        c, m, su = rec['case'], rec.get('medians') or {}, rec.get('startup') or {}
        net = ('start-up dominated' if su.get('jr_startup_dominated') else fmt_faster(su.get('ratio_net_vs_compute')))
        lines.append('| %s | %s | %s | %d | %s | %d | %s%s | %s / %s%s | %s / %s | %s | %s |' % (
            ROUTE_LABELS.get(c['route'], c['route']), c['a'], c['b'], c['n'],
            'all' if c['mode'] == 'all' else c['k'], c['d'], fmt_time(m.get('jr_wall')),
            _startup_mark(su.get('jr_startup_dominated')), fmt_time(m.get('alt_compute')), fmt_time(m.get('alt_wall')),
            _startup_mark(su.get('alt_startup_dominated')), fmt_faster(m.get('ratio_vs_compute')),
            fmt_faster(m.get('ratio_vs_process')), net if m else '-', _digits_cell(rec)))
    lines += ['', '**Per-case details.** Load: system-wide CPU busy %% during the timed runs (min-max over both sides; '
              'it includes the measured process itself, about %s%% for one busy CPU). CPU/wall: median process CPU '
              'time / wall time, only over runs of at least %g s (Windows process CPU time has a 15.6 ms '
              'granularity); about 1 means one busy core.' % (
                  '%.1f' % (100.0 / ncpu) if ncpu else '100/N', CPU_WALL_MIN_S), '',
              '| Case | Arb/FLINT precision | Load % (min-max) | Samples used JR / Arb (taken) | CPU/wall JR / Arb '
              '| Peak memory JR / Arb |', '|---|---|---|---|---|---|']
    for rec in report['cases']:
        m = rec.get('medians') or {}
        rb, su, tk = m.get('run_busy_range'), m.get('samples_used'), m.get('samples_taken')
        nq = [side for side, f in zip(('JR', 'Arb'), m.get('medians_include_not_quiet') or []) if f]
        lines.append('| %s | %s | %s | %s%s | %s / %s | %s / %s |' % (
            rec['id'], _prec_note(rec), '%s-%s' % tuple(rb) if rb else '-',
            '%d / %d (%d / %d)' % tuple(su + tk) if su and tk else '-',
            '; NO %s run reached the load threshold: medians over all runs' % ' or '.join(nq) if nq else '',
            '%.2f' % m['jr_cpu_per_wall'] if m.get('jr_cpu_per_wall') is not None else '-',
            '%.2f' % m['alt_cpu_per_wall'] if m.get('alt_cpu_per_wall') is not None else '-',
            '%.0f MB' % m['jr_peak_mb'] if m.get('jr_peak_mb') is not None else '-',
            '%.0f MB' % m['alt_peak_mb'] if m.get('alt_peak_mb') is not None else '-'))
    g = [r for r in report['cases'] if r['case']['route'] == 'G']
    if g:
        lines += ['', '**Route G phases** (medians; the weights phase includes choosing its precision and the '
                  'root-ball refinement, also shown on its own):', '',
                  '| a | b | n | D | construction | isolation | weights | of which refinement | compute total | '
                  'exact checks | process |', '|---|---|---|---|---|---|---|---|---|---|---|']
        for rec in g:
            c, m = rec['case'], rec.get('medians') or {}
            lines.append('| %s | %s | %d | %d | %s | %s | %s | %s | %s | %s | %s |' % (
                c['a'], c['b'], c['n'], c['d'], fmt_time(m.get('alt_construct')), fmt_time(m.get('alt_isolate')),
                fmt_time(m.get('alt_weights')), fmt_time(m.get('alt_refine')), fmt_time(m.get('alt_compute')),
                fmt_time(m.get('alt_exact_checks')), fmt_time(m.get('alt_wall'))))
    sr = [r for r in report['cases'] if r['case']['route'] == 'S']
    if sr:
        cs = st.get('s_cache_steps')
        cache_txt = ('for n - 1 <= %d' % cs if cs else 'only up to 2^15 steps (%s: regenerated in every pass above)'
                     % ('--s-cache-steps 0' if cs == 0 else 'a report from before --s-cache-steps'))
        lines += ['', '**Route S: cost model.** Route S is Python user code on python-flint, in the same environment as '
                  'the independent checker; each step of a pass is about four python-flint calls from the interpreter. '
                  'Its implementation-independent cost is the number of passes: a pass is one run of the ratio '
                  'recurrence over the n steps (a Sturm count, a Newton step (log-derivative), or the ratio product '
                  'of P_{n-1}^(a+1,b+1) for the weight). *Compute per step* = (compute - coefficient cache) / '
                  '(passes x n). *One count per step*: an untimed calibration in the cross-check run, one Sturm count '
                  'at the bracketing precision and at the proof precision. The time per step depends little on the '
                  'precision: it is mostly interpreter and call overhead, not arithmetic, so route S\'s times measure '
                  'this implementation (a compiled implementation of the same passes would plausibly be several times '
                  'faster), and the pass counts are the comparison that does not depend on it. The coefficients of '
                  'P_n are cached once as exact Arb numbers %s (inside compute; the peak memory is in the per-case '
                  'table).' % cache_txt, '',
                  '| a | b | n | k | D | passes: counts / Newton / weight | compute per step '
                  '| one count per step: bracketing / proof precision | JacobiRoots time / n |',
                  '|---|---|---|---|---|---|---|---|---|']
        for rec in sr:
            c, m = rec['case'], rec.get('medians') or {}
            ps = m.get('alt_passes') or {}
            npass = sum(ps.get(k) or 0 for k in _PassCounter.NAMES)
            net = (m['alt_compute'] - (m.get('alt_coefficients') or 0.0)) if m.get('alt_compute') is not None else None
            cal = ((((rec.get('crosscheck') or {}).get('reference_untimed') or {}).get('s_info') or {})
                   .get('step_calibration') or [])
            lines.append('| %s | %s | %d | %s | %d | %s | %s | %s | %s |' % (
                c['a'], c['b'], c['n'], c['k'], c['d'],
                '%s / %s / %s' % (ps.get('sturm_count'), ps.get('log_derivative'), ps.get('ratio_product'))
                if ps else '-', fmt_us(net / (npass * c['n'])) if net is not None and npass else '-',
                ' / '.join('%s (%s bits)' % (fmt_us(t), P) for P, t in cal) if cal else '-',
                fmt_us(m['jr_wall'] / c['n']) if m.get('jr_wall') is not None else '-'))
        lines += ['', '**Route S phases** (medians; the bracketing counts run at low precision, everything else at the '
                  'precision of its step):', '',
                  '| a | b | n | k | D | coefficient cache | bracketing | Newton | proof | weight | compute total '
                  '| exact checks | process |', '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
        for rec in sr:
            c, m = rec['case'], rec.get('medians') or {}
            lines.append('| %s | %s | %d | %s | %d | %s | %s | %s | %s | %s | %s | %s | %s |' % (
                c['a'], c['b'], c['n'], c['k'], c['d'], fmt_time(m.get('alt_coefficients')),
                fmt_time(m.get('alt_bracket')), fmt_time(m.get('alt_newton')), fmt_time(m.get('alt_proof')),
                fmt_time(m.get('alt_weight')), fmt_time(m.get('alt_compute')), fmt_time(m.get('alt_exact_checks')),
                fmt_time(m.get('alt_wall'))))
    lines += ['', '**Where the Arb/FLINT worker process time goes** (medians of each part; they need not add up '
              'exactly to the median process time):', '',
              '| Case | process | interpreter start | harness import | import flint | ctypes + self-check | compute '
              '| exact checks | other in worker | teardown |', '|---|---|---|---|---|---|---|---|---|---|']
    for rec in report['cases']:
        b = (rec.get('medians') or {}).get('alt_breakdown') or {}
        lines.append('| %s | %s |' % (rec['id'], ' | '.join(fmt_time(b.get(k)) for k in (
            'process', 'interpreter_start', 'harness_import', 'import_flint', 'ctypes_setup', 'compute',
            'exact_checks', 'other_in_worker', 'teardown'))))
    bad = [r['id'] for r in report['cases'] if not r.get('passed')]
    lines += ['', 'All cases passed the cross-check and every timed run was certified.' if not bad else
              'FAILED cases: ' + ', '.join(bad)]
    nq = sum(r.get('not_quiet_samples', 0) for r in report['cases'])
    if nq:
        lines.append('%d timed runs started without reaching the load threshold; they were replaced and are left out '
                     'of the medians (see the JSON), except where no run of a side reached it.' % nq)
    loud = [r['id'] for r in report['cases'] if any((r.get('medians') or {}).get('medians_include_not_quiet') or [])]
    if loud:
        lines.append('WARNING: in %s no run of at least one side reached the load threshold; those medians are over '
                     'runs on a busy machine.' % ', '.join(loud))
    res = [r['id'] for r in report['cases'] if r.get('resumed')]
    if res:
        lines.append('Kept from an earlier run with the same executable, harness, FLINT and settings (--resume): '
                     + ', '.join(res) + '.')
    return '\n'.join(lines) + '\n'


def _atomic_write(path, text):
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    os.replace(tmp, path)


def write_report(report, outdir):
    os.makedirs(outdir, exist_ok=True)
    annotate(report)
    _atomic_write(os.path.join(outdir, 'compare-arb.json'), json.dumps(report, indent=1))
    _atomic_write(os.path.join(outdir, 'compare-arb.md'), render_markdown(report))


def case_fingerprint(env, settings):
    """what a kept (--resume) case must share with the current run: executable, harness source, FLINT versions,
    worker interpreter, and every setting that affects a measurement"""
    keys = ('repeat', 'no_load_wait', 'load_threshold', 'load_max_wait', 'g_refine', 'guard_bits', 'max_attempts',
            's_bracket', 's_cache_steps')
    fp = {k: settings.get(k) for k in keys}
    fp.update({k: env.get(k) for k in ('exe_sha256', 'harness_sha256', 'python_flint', 'flint', 'worker_interpreter')})
    return fp


def resumable(old_report, case, fingerprint):
    """the record of case in an earlier report if it passed and was measured for the same case definition with the
    same fingerprint (records without a fingerprint, from older harness versions, are never kept); else None"""
    for r in (old_report or {}).get('cases', []):
        if (r.get('id') == case['id'] and r.get('passed') and r.get('case') == case
                and r.get('fingerprint') == fingerprint):
            return r
    return None


# ====================================================================== main
def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ['worker']:
        worker_entry(argv[1])
        return 0
    import argparse
    from datetime import datetime, timezone
    ap = argparse.ArgumentParser(prog='python -m reproducibility.compare_arb',
                                 description='JacobiRoots vs Arb/FLINT: certified, correctly rounded nodes and weights.')
    ap.add_argument('--exe', default=os.environ.get('JACOBIROOTS_EXE', PINNED_EXE))
    ap.add_argument('--cases', help='comma-separated case specs L:N:D, L:N:K:D, G:A:B:N:D, S:A:B:N:K:D or built-in ids')
    ap.add_argument('--quick', action='store_true', help='tiny smoke grid')
    ap.add_argument('--routes', help='keep only the cases of these routes, e.g. S or L,G (applies to the grid or --cases)')
    ap.add_argument('--outdir', default=DEFAULT_OUTDIR)
    ap.add_argument('--repeat', type=int, help='fresh processes per side (default 5, or 3 if a run takes >= 10 s)')
    ap.add_argument('--no-load-wait', action='store_true')
    ap.add_argument('--load-threshold', type=float, default=15.0,
                    help='system-wide CPU busy %% (of all logical CPUs) required before a run')
    ap.add_argument('--load-max-wait', type=float, default=600.0,
                    help='then run anyway; that sample is replaced and left out of the medians')
    ap.add_argument('--timeout', type=float, default=3600.0, help='per process, seconds')
    ap.add_argument('--g-refine', choices=('newton', 'reisolate'), default='newton')
    ap.add_argument('--s-bracket', choices=('angle', 'x'), default=S_BRACKET_DEFAULT,
                    help='route S bracketing: count-aimed cuts in the angle arccos(x) (default) or plain bisection in x')
    ap.add_argument('--s-cache-steps', type=int, default=S_CACHE_STEPS,
                    help='route S: cache the recurrence coefficients of P_n as exact Arb numbers if n - 1 <= this '
                         "(default %(default)s: every grid case, 3.7 GB at n = 10^7; 0: the checker's own rule, "
                         'cached only up to 2^15 steps, regenerated in every pass above)')
    ap.add_argument('--no-baselines', action='store_true', help='skip the process start-up baselines')
    ap.add_argument('--resume', action='store_true',
                    help='keep passed cases from an existing compare-arb.json in --outdir that were measured with the '
                         'same executable, harness, FLINT and settings')
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--tables-only', action='store_true', help='rewrite compare-arb.md from compare-arb.json')
    ns = ap.parse_args(argv)
    known = default_grid() + quick_grid()
    routes = [r.strip() for r in ns.routes.split(',') if r.strip()] if ns.routes else None
    if routes and not set(routes) <= {'L', 'G', 'S'}:
        ap.error('--routes takes L, G and/or S')
    if ns.list:
        for c in select_routes(known, routes):
            print(c['id'])
        return 0
    if ns.tables_only:
        with open(os.path.join(ns.outdir, 'compare-arb.json'), encoding='utf-8') as f:
            report = json.load(f)
        _atomic_write(os.path.join(ns.outdir, 'compare-arb.md'), render_markdown(report))
        return 0
    if ns.cases:
        try:
            cases = [parse_case_spec(s, known) for s in ns.cases.split(',') if s.strip()]
        except ValueError as e:
            ap.error(str(e))
    else:
        cases = quick_grid() if ns.quick else default_grid()
    cases = select_routes(cases, routes)
    if not cases:
        ap.error('no cases selected')
    if not os.path.isfile(ns.exe):
        ap.error('executable not found: %s' % ns.exe)
    report = {'generated': datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'),
              'settings': {'repeat': ns.repeat, 'no_load_wait': ns.no_load_wait, 'load_threshold': ns.load_threshold,
                           'load_max_wait': ns.load_max_wait, 'timeout': ns.timeout, 'g_refine': ns.g_refine,
                           's_bracket': ns.s_bracket, 's_cache_steps': ns.s_cache_steps, 'routes': routes,
                           'guard_bits': GUARD_BITS, 'max_attempts': MAX_ATTEMPTS, 'quick': ns.quick,
                           'startup_factor': STARTUP_FACTOR, 'cpu_wall_min_s': CPU_WALL_MIN_S,
                           'cases': [c['id'] for c in cases]},
              'environment': environment(ns.exe), 'baselines': None, 'cases': []}
    report['environment']['harness_sha256'] = sha256_file(os.path.abspath(__file__))
    fingerprint = case_fingerprint(report['environment'], report['settings'])
    log('environment: ' + json.dumps({k: report['environment'].get(k) for k in
                                      ('cpu', 'os', 'python_flint', 'flint', 'exe', 'exe_sha256', 'worker_interpreter')}))
    load = None if ns.no_load_wait else (ns.load_threshold, ns.load_max_wait)
    if not ns.no_baselines:
        report['baselines'] = startup_baselines(ns.exe, load=load)
        log('baselines: ' + json.dumps({k: round(v['median'], 4) for k, v in report['baselines'].items()}))
    old = {}
    if ns.resume and os.path.isfile(os.path.join(ns.outdir, 'compare-arb.json')):
        with open(os.path.join(ns.outdir, 'compare-arb.json'), encoding='utf-8') as f:
            old = json.load(f)
    for c in cases:
        p = resumable(old, c, fingerprint)
        if p is not None:
            log('== %s (kept from the previous run, --resume)' % c['id'])
            report['cases'].append(dict(p, resumed=True))
            continue
        if any(r.get('id') == c['id'] for r in old.get('cases', [])):
            log('== %s: previous result not kept (failed, or another case, executable, harness, FLINT or settings)'
                % c['id'])
        try:
            rec = run_case(c, ns, ns.exe, fingerprint)
        except Exception as e:                          # noqa: BLE001 -- record the case as failed, run the rest
            rec = failed_record(c, e, fingerprint)
            log('   FAILED with %s' % rec['error'])
        report['cases'].append(rec)
        write_report(report, ns.outdir)
    write_report(report, ns.outdir)
    bad = [r['id'] for r in report['cases'] if not r['passed']]
    log('wrote %s; %s' % (os.path.join(ns.outdir, 'compare-arb.md'),
                          'all %d cases passed' % len(cases) if not bad else 'FAILED: ' + ', '.join(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
