# Certified Gauss–Jacobi Weights (`-w`) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an opt-in `-w` option to JacobiRoots. With it, the program prints the Gauss–Jacobi quadrature weight of every printed zero, correctly rounded to d significant digits, with a rigorous radius. Without `-w`, every output stays byte for byte the same; the one exception is the usage line, which gains `[-w]`.

**Architecture:** The program is the single file `main.cpp`; keep it that way.
- A new helper section, "quadrature weights (-w)", holds the μ₀ enclosure, the product formula, the `-k` eigenvector bound and significant-digit rounding.
- `run()` gains a weights stage after the existing certificates and refinement ladder, then new output, statuses and summary fields.
- **All-roots mode** uses the product formula over the certified enclosures of all zeros.
- **`-k` mode** uses an eigenvector (sin θ) bound with a gap to the other eigenvalues, proven by Sturm counts (Bruns' brackets for Legendre).
- **Tests** are Python `unittest`, standard library only. They check against independent exact-rational oracles; an optional Arb comparison runs when python-flint is installed.

**Tech Stack:** C++20, GMP 6.3, MPFR 4.2 (CLion's bundled MinGW), CMake + Ninja, Python 3 `unittest`; python-flint is optional.

**Spec:** `docs/superpowers/specs/2026-10-06-gauss-jacobi-weights-design.md` (read its Mathematics section before Tasks 3–7).

---

## Conventions

- **Branch.** Work in a git worktree on a new branch `gauss-jacobi-weights`, created from `general-jacobi` (Task 0). Commit only at the end of each task, as the task says.
- **Shell.** Git Bash. Run every command from the worktree root. Compiler, CMake and Ninja are not on `PATH`; begin every build command with this line (it is repeated in each step):

  ```bash
  export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/ninja/win/x64:$PATH"
  ```

- **Build directory.** Use `cmake-build-release` (git-ignored, and the first place `tests/harness.py` looks for the executable).
- **Editing.** Use the Edit tool for all changes. Every "find" text below is unique in the file. Do not edit through shell heredocs: Git Bash mangles backslashes in them (`\r`, `\n`).
- **Line endings.** `core.autocrlf=true`: a fresh worktree has CRLF files, and files written by the Write tool or by Python are LF. Git normalizes both on commit, so its warning "LF will be replaced by CRLF" is harmless.
- **Goldens.** Never regenerate golden files to make a failing test pass. Task 8 creates four new ones, and the existing ones must stay unchanged.
- **Commits.** End every commit message with this trailer line:

  ```
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

## File structure

| File | Change | Responsibility |
|---|---|---|
| `main.cpp` | modify | `StartValues::scaled/distance`; `Newton` coefficient precision `Tc`; `extra_step`; `certify(..., Sv_out)`; `Root::{Sv, B}`; new section "quadrature weights (-w)" (before "files, messages, memory, command line"); `usage`; `run()` |
| `tests/harness.py` | modify | `WEIGHT_LINE`, `parse_weights()` |
| `tests/jacobi_check.py` | modify | independent weight oracles: Szegő's form, exact μ₀, moments, significant-digit rounding |
| `tests/test_harness.py` | modify | `WeightLines` self-test |
| `tests/test_checker.py` | modify | `WeightOracleSelfTest` |
| `tests/test_weights.py` | create | the `-w` behaviour, known values and oracle tests |
| `tests/make_golden.py` | modify | `WEIGHT_CASES`, `record(..., with_file)` |
| `tests/golden/weights_*.txt` | create (generated) | four `-w` golden records |
| `tests/verify_adversarial.py` | modify | weights in the adversarial grid |
| `tests/test_verification.py` | modify | verifier self-test for weights |
| `docs/certified-jacobi-roots.md`, `docs/related-work.md`, `docs/verification.md` | modify | documentation |

---

### Task 0: Worktree and baseline build

**Files:** none changed.

- [ ] **Step 1: Create the worktree and branch**

```bash
git worktree add ../JacobiRoots-weights -b gauss-jacobi-weights general-jacobi
cd ../JacobiRoots-weights
```

All later commands run from `../JacobiRoots-weights`.

- [ ] **Step 2: Configure and build**

```bash
export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/ninja/win/x64:$PATH"
cmake -S . -B cmake-build-release -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build cmake-build-release
```

Expected: the last line is `[N/N] Linking CXX executable JacobiRoots.exe`. A fresh build directory also prints a step generating `libwinpthread-1.dll`.

- [ ] **Step 3: Run the existing suite**

Run: `python -m unittest discover -s tests -t .`
Expected: `OK`. Write down the number of tests; later tasks only add to it.

---

### Task 1: Parse weight lines in the test harness

**Files:**
- Modify: `tests/harness.py`
- Test: `tests/test_harness.py`

- [ ] **Step 1: Write the failing test**

In `tests/test_harness.py`, insert before the final `if __name__ == '__main__':`:

```python
class WeightLines(unittest.TestCase):
    def test_parse_weights(self):
        out = ('root[0] = 0.9061798459  radius <= 3.87e-11\n'
               'weight[0] = 2.369268851e-01  radius <= 4.39e-11\n'
               'weight[1] = undecided\n'
               'n=5 a=0 digits=10 COMPLETE_ENCLOSURE\n')
        self.assertEqual(harness.parse_weights(out), [(0, '2.369268851e-01', '4.39e-11'), (1, 'undecided', None)])


```

(The class is followed by two blank lines, then `if __name__ == '__main__':`.)

- [ ] **Step 2: Run it to see it fail**

Run: `python -m unittest tests.test_harness -v`
Expected: `ERROR: test_parse_weights` with `AttributeError: module 'tests.harness' has no attribute 'parse_weights'`.

- [ ] **Step 3: Implement**

In `tests/harness.py`, after the line

```python
ROOT_LINE = re.compile(r'^root\[(\d+)\] = (-?\d+\.\d+)  radius <= (\S+)$')
```

add

```python
WEIGHT_LINE = re.compile(r'^weight\[(\d+)\] = (\S+)(?:  radius <= (\S+))?$')
```

and before `def normalize(text):` insert

```python
def parse_weights(stdout):
    """The -w weight lines [(index, value text, radius text)]; an undecided weight has the value 'undecided' and radius None."""
    weights = []
    for line in stdout.splitlines():
        m = WEIGHT_LINE.match(line)
        if m:
            weights.append((int(m.group(1)), m.group(2), m.group(3)))
    return weights


```

- [ ] **Step 4: Run the tests**

Run: `python -m unittest tests.test_harness -v`
Expected: `OK` (4 tests).

- [ ] **Step 5: Commit**

```bash
git add tests/harness.py tests/test_harness.py
git commit -m "Parse -w weight lines in the test harness" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 2: Independent weight oracles

The oracles share nothing with `main.cpp`:
- Szegő's classical form w = C_n / ((1 − x²) P_n′(x)²), with P_n from the classical three-term recurrence in exact `Fraction`s. C_n/μ₀ = (α+1)_n (β+1)_n / (n! (s+2)_{n−1}) is rational for every rational α, β.
- μ₀ exactly for integer α, β, and as a rational multiple of π for half-integers whose sum is an integer. π is enclosed by a 120-digit literal: π − PI120 ∈ (0, 10⁻¹²⁰).
- Exact moments for integer α, β, and normalized moments for any rational pair (t = (1+x)/2 ~ Beta(β+1, α+1)).
- Rounding half away from zero to d significant digits, with the carry 10^d → (10^{d−1}, e+1).

`check_weight` evaluates the weight at both ends of a Sturm-refined bracket around the zero. The ends decide only where w is provably monotone: the bracket lies in (−1, 1), P_n′ has no zero in it (Sturm count), and F = ((s+1)x + α − β) P_n′ − n(n+s+1) P_n has the same sign at both ends (g = (1 − x²) P_n′² has g′ = 2 P_n′ F, and F has exactly one zero between consecutive zeros of g). The ends must also round alike and lie all inside the radius interval or all beyond the same end of it. Otherwise it refines further, and after `cap` refinements it reports "inconclusive"; for α = β = −½ (F vanishes at every zero) it reports "inconclusive" at once. It never reports a failure spuriously.

**Files:**
- Modify: `tests/jacobi_check.py`
- Test: `tests/test_checker.py`

- [ ] **Step 1: Write the failing tests**

In `tests/test_checker.py`, after the line

```python
from tests.jacobi_check import parse_rational, common, count_above, is_zero, round_away, check_root, check_output
```

add

```python
from tests.jacobi_check import (szego_ratio, mu0_bounds, round_sig, parse_weight, check_weight, moments_exact,
                                normalized_moments, check_moments, full_rule, PI120)
```

and insert before the final `if __name__ == '__main__':`:

```python
class WeightOracleSelfTest(unittest.TestCase):
    def test_round_sig_carries_into_the_next_decade(self):
        self.assertEqual(round_sig(Fraction('9.995e-3'), 3), (100, -2))       # a midpoint, rounded away from zero
        self.assertEqual(round_sig(Fraction('1.0001e-2'), 3), (100, -2))
        self.assertEqual(round_sig(Fraction(1), 10), (10 ** 9, 0))
        self.assertEqual(round_sig(Fraction(1, 3) + Fraction(1, 2 ** 20000), 5), (33333, -1))   # beyond 4300 digits
        self.assertEqual(round_sig(Fraction(10 ** 5000 + 1, 3), 3), (333, 4999))

    def test_parse_weight(self):
        self.assertEqual(parse_weight('2.369268851e-01', 10), ((2369268851, -1), Fraction(2369268851, 10 ** 10)))
        self.assertEqual(parse_weight('4e+00', 1), ((4, 0), Fraction(4)))
        self.assertIsNone(parse_weight('2.36926885e-01', 10))

    def test_mu0_and_szego_ratio(self):
        self.assertEqual(mu0_bounds(0, 6), (Fraction(128, 7), Fraction(128, 7)))
        lo, hi = mu0_bounds(Fraction(1, 2), Fraction(3, 2))                   # pi / 2
        self.assertTrue(lo < hi and lo == PI120 / 2)
        self.assertIsNone(mu0_bounds(Fraction(7, 3), Fraction(-1, 4)))
        self.assertEqual(szego_ratio(3, Fraction(0), Fraction(0)), 1)         # Legendre: C_n = mu_0 = 2

    def test_check_weight_known_and_mutated(self):
        self.assertEqual(check_weight(3, 0, 0, 0, '5.55555555556e-01', '4.45e-13', 12), ([], False))
        self.assertEqual(check_weight(3, 0, 0, 1, '8.88888888889e-01', '1.12e-13', 12, middle=True), ([], False))
        self.assertTrue(check_weight(5, 0, 0, 0, '2.369268852e-01', '4.39e-11', 10)[0])   # wrong last digit
        self.assertTrue(check_weight(5, 0, 0, 0, '2.369268851e-01', '1e-13', 10)[0])      # radius too small
        self.assertEqual(check_weight(4, Fraction(7, 3), Fraction(-1, 4), 0, '1.000000000e+00', '1', 10), ([], True))
        # correct -w lines: the bracket ends straddle the radius interval; the minimum of w lies near the zero; the
        # first bracket ends at 1; Chebyshev T, where every zero is a stationary point of w
        self.assertEqual(check_weight(120, 0, 0, 0, '5.110e-04', '2.61e-08', 4), ([], False))
        self.assertEqual(check_weight(120, 0, 0, 33, '2e-02', '9.25e-05', 1), ([], False))
        self.assertEqual(check_weight(120, Fraction(-1, 2), Fraction(1, 2), 0, '5e-02', '2.15e-03', 1), ([], False))
        self.assertEqual(check_weight(30, Fraction(-1, 2), Fraction(-1, 2), 0, '1e-01', '4.72e-03', 1), ([], True))

    def test_moments(self):
        exact = moments_exact(0, 6, 3)
        self.assertEqual(exact, [Fraction(128, 7), Fraction(96, 7), Fraction(704, 63), Fraction(992, 105)])
        self.assertEqual(normalized_moments(0, 6, 3), [m / exact[0] for m in exact])
        roots = [(0, '0.8666666667', '1e-10'), (1, '0.3333333333', '1e-10')]
        good = [(0, '1.428571429e+01', '1e-8'), (1, '4.000000000e+00', '1e-9')]
        self.assertEqual(check_moments(full_rule(roots, good, False), 0, 6, 2), [])
        bad = [(0, '1.428571429e+01', '1e-8'), (1, '4.100000000e+00', '1e-9')]
        self.assertTrue(check_moments(full_rule(roots, bad, False), 0, 6, 2))


```

- [ ] **Step 2: Run them to see them fail**

Run: `python -m unittest tests.test_checker -v`
Expected: `ERROR: test_checker (unittest.loader._FailedTest.test_checker)` with `ImportError: cannot import name 'szego_ratio' from 'tests.jacobi_check'`; the module cannot be imported yet.

- [ ] **Step 3: Implement the oracles**

In `tests/jacobi_check.py`, replace

```python
from math import lcm
```

with

```python
from math import comb, factorial, lcm
```

Replace

```python
def check_output(n, alpha, beta, roots, d, expected_indices=None):
    """Checks parsed roots and their labels; single-root runs must supply expected_indices.

    The default is every positive root in symmetric mode, or every root in general mode.
    """
    roots = list(roots)
    expected = list(range(n // 2 if alpha == beta else n)) if expected_indices is None else list(expected_indices)
```

with

```python
def check_output(n, alpha, beta, roots, d, expected_indices=None, with_middle=False):
    """Checks parsed roots and their labels; single-root runs must supply expected_indices.

    The default is every positive root in symmetric mode, or every root in general mode; with_middle (-w, odd n,
    alpha = beta) adds the zero 0 with index n // 2.
    """
    roots = list(roots)
    expected = list(range(n // 2 if alpha == beta else n)) if expected_indices is None else list(expected_indices)
    if with_middle:
        expected.append(n // 2)
```

Append at the end of the file (after `check_output`'s `return fails`):

```python


# ---------------------------------------------------------------- Gauss-Jacobi weights (-w)
# Independent of main.cpp: Szego's classical form w = C_n / ((1 - x^2) P_n'(x)^2) with the standard normalisation of
# P_n (classical recurrence, exact Fractions), exact mu_0 = int (1-x)^a (1+x)^b dx where it is rational or a rational
# multiple of pi, exact moments, and rounding to d significant digits.

# pi to 120 decimals; pi - PI120 is in (0, 10^-120)
PI120 = Fraction('3.14159265358979323846264338327950288419716939937510'
                 '58209749445923078164062862089986280348253421170679'
                 '82148086513282306647')
PI_BOUNDS = (PI120, PI120 + Fraction(1, 10 ** 120))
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
    PI_BOUNDS for half-integers with alpha + beta an integer; None otherwise."""
    alpha, beta = Fraction(alpha), Fraction(beta)
    s = alpha + beta
    if alpha.denominator == 1 and beta.denominator == 1:
        mu = Fraction(2 ** int(s + 1) * factorial(int(alpha)) * factorial(int(beta)), factorial(int(s + 1)))
        return mu, mu
    if alpha.denominator == 2 and beta.denominator == 2:             # then s is an integer >= -1
        r = Fraction(2) ** int(s + 1) * _gamma_half(int(alpha + Fraction(1, 2))) * _gamma_half(int(beta + Fraction(1, 2)))
        r /= factorial(int(s + 1))
        return r * PI_BOUNDS[0], r * PI_BOUNDS[1]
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
    """Moment inclusion for the full rule, j = 0 .. 2n-1: exact moments (integer alpha, beta) and normalized moments
    (any rational alpha, beta).  Returns a list of failures."""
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
    for j, m in enumerate(normalized_moments(a, b, jmax)):
        lo, hi = sums[j]
        q = [lo / s0lo, lo / s0hi, hi / s0lo, hi / s0hi]
        if not min(q) <= m <= max(q):
            fails.append('normalized moment %d: %s not in the rule interval' % (j, m))
    return fails
```

(`common`, `count_above` and `count_at_least` already exist in this module.)

- [ ] **Step 4: Run the tests**

Run: `python -m unittest tests.test_checker -v`
Expected: `OK` — the existing checker tests plus 5 new ones.

- [ ] **Step 5: Commit**

```bash
git add tests/jacobi_check.py tests/test_checker.py
git commit -m "Add independent oracles for Gauss-Jacobi weights" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---
### Task 3: The `-w` option, μ₀ (closed forms and lnΓ) and K′, refusal when out of range

With `-w`:
- The program widens MPFR's exponent range to its maximum.
- It encloses μ₀ = 2^{s+1} Γ(α+1) Γ(β+1) / Γ(s+2) (s = α + β).
  - **Closed forms first.** When 2α and 2β are integers, at most 2¹⁶ (Legendre, Chebyshev, Gegenbauer with integer or half-integer λ, integer pairs), Γ(j) = (j−1)! and Γ(j+½) = (2j)!/(4^j j!)·√π make μ₀ a rational R (two integers), R·π (two half-integers) or R·√2 (one of each). R is exact, and the constant is enclosed with directed rounding.
  - **Otherwise lnΓ.** μ₀ comes from MPFR's correctly rounded `lngamma`. Its first call builds a Bernoulli-number table whose cost grows steeply with the precision: about 0.35 s at d = 2500, 3.3 s at d = 5000 and 38 s at d = 10⁴. The closed forms take milliseconds, which matters for the classical cases.
- In all-roots mode it also encloses K′ = (2n+s+1) μ₀ ∏_{i=1..n} (4 b_i²) / 4.

All of this happens after the argument and `-o` checks and before the start values and the timer. If either quantity is out of range, the program exits 2 with one message and no summary line. "Out of range" includes the cap |log₂| ≤ 2²⁴: weights are later decided on exact rationals of about that many bits.

The test oracle also learns the closed form for one integer and one half-integer parameter, μ₀ = rational × √2. Task 5's oracle test needs it.

This task prints nothing new. Without `-w`, the only change is the usage line.

**Files:**
- Modify: `tests/jacobi_check.py`, `tests/test_checker.py` (the √2 case of the oracle)
- Create: `tests/test_weights.py`
- Modify: `main.cpp` (`usage`, new helper section, `run()`)

- [ ] **Step 1: Write the failing oracle test**

In `tests/test_checker.py`, replace

```python
                                normalized_moments, check_moments, full_rule, PI120)
```

with

```python
                                normalized_moments, check_moments, full_rule, PI120, SQRT2_BOUNDS)
```

and replace

```python
        self.assertIsNone(mu0_bounds(Fraction(7, 3), Fraction(-1, 4)))
```

with

```python
        lo, hi = mu0_bounds(0, Fraction(-1, 2))                               # 2 sqrt(2)
        self.assertTrue(lo < hi and lo == 2 * SQRT2_BOUNDS[0])
        self.assertEqual(mu0_bounds(Fraction(5, 2), 1), mu0_bounds(1, Fraction(5, 2)))
        self.assertIsNone(mu0_bounds(Fraction(7, 3), Fraction(-1, 4)))
```

- [ ] **Step 2: Run it to see it fail**

Run: `python -m unittest tests.test_checker -v`
Expected: `ERROR: test_checker (unittest.loader._FailedTest.test_checker)` with `ImportError: cannot import name 'SQRT2_BOUNDS' from 'tests.jacobi_check'`.

- [ ] **Step 3: Add the √2 case to the oracle**

In `tests/jacobi_check.py`, replace `from math import comb, factorial, lcm` with `from math import comb, factorial, isqrt, lcm`.

Replace

```python
# multiple of pi, exact moments, and rounding to d significant digits.
```

with

```python
# multiple of pi or of sqrt(2), exact moments, and rounding to d significant digits.
```

After the line `PI_BOUNDS = (PI120, PI120 + Fraction(1, 10 ** 120))` add

```python
_S2 = isqrt(2 * 10 ** 240)                                        # sqrt(2) in [_S2, _S2 + 1) / 10^120
SQRT2_BOUNDS = (Fraction(_S2, 10 ** 120), Fraction(_S2 + 1, 10 ** 120))
```

In `mu0_bounds`, replace the docstring's second line

```python
    PI_BOUNDS for half-integers with alpha + beta an integer; None otherwise."""
```

with

```python
    PI_BOUNDS for two half-integers; from SQRT2_BOUNDS for an integer and a half-integer; None otherwise."""
```

and replace

```python
        r /= factorial(int(s + 1))
        return r * PI_BOUNDS[0], r * PI_BOUNDS[1]
    return None
```

with

```python
        r /= factorial(int(s + 1))
        return r * PI_BOUNDS[0], r * PI_BOUNDS[1]
    if {alpha.denominator, beta.denominator} == {1, 2}:              # 2^(s+1) = 2^(s+1/2) sqrt(2); sqrt(pi) cancels
        a, b = (alpha, beta) if alpha.denominator == 1 else (beta, alpha)   # mu_0 is symmetric in alpha, beta
        r = Fraction(2) ** int(s + Fraction(1, 2)) * factorial(int(a)) * _gamma_half(int(b + Fraction(1, 2)))
        r /= _gamma_half(int(s + Fraction(3, 2)))                    # Gamma(s + 2) / sqrt(pi), s + 2 = (s + 3/2) + 1/2
        return r * SQRT2_BOUNDS[0], r * SQRT2_BOUNDS[1]
    return None
```

(With an integer α and a half-integer β, s + 1 is a half-integer, so 2^(s+1) = 2^(s+½)·√2; Γ(β+1) and Γ(s+2) each carry one √π, and those cancel. Example: α = 0, β = −½ gives μ₀ = 2√2.)

- [ ] **Step 4: Run the oracle tests**

Run: `python -m unittest tests.test_checker -v`
Expected: `OK` (17 tests).

- [ ] **Step 5: Write the failing `-w` tests**

Create `tests/test_weights.py`:

```python
"""Gauss-Jacobi quadrature weights (-w): known values, format, statuses, refinement, and independent oracles."""
import pathlib
import re
import tempfile
import unittest
from fractions import Fraction

from tests.harness import run, parse, parse_weights
from tests.jacobi_check import check_output, check_weight, check_moments, full_rule


def run_w(*args):
    """(exit code, stdout, stderr, roots, weights, summary, status) of one run."""
    rc, so, se = run(*args)
    roots, summary, status = parse(so)
    return rc, so, se, roots, parse_weights(so), summary, status


def values(rows):
    return [row[1] for row in rows]


class Behaviour(unittest.TestCase):
    def test_out_of_range_is_refused(self):
        refused = (2, '', '-w: the weights are out of range for these parameters\n')
        # log2 mu_0 near 10^400 (beyond MPFR's range) and near 10^8 (beyond the 2^24-bit exponent cap)
        for a in ['1' + '0' * 400, '100000000']:
            with self.subTest(a=a[:12]):
                self.assertEqual(run('-n', '5', '-a', a, '-b', '0', '-w'), refused)
        # mu_0 near 10^-2000 is in range, but K' (all-roots mode only) is beyond the cap; -k does not need K'
        big = '1' + '0' * 4000
        self.assertEqual(run('-n', '1300', '-a', big, '-w'), refused)
        rc, _, se = run('-n', '1300', '-a', big, '-k', '0', '-w', '-q')
        self.assertNotEqual(rc, 2)
        self.assertNotIn('out of range', se)

    def test_classical_mu0_is_fast_at_high_precision(self):
        # closed forms for integer and half-integer alpha, beta; MPFR's lnGamma would take about 40 s here
        for args in [('-a', '-1/2'), ('-a', '3', '-b', '1'), ('-a', '0', '-b', '-1/2')]:
            with self.subTest(args=args):
                rc, so, _ = run('-n', '2', *args, '-d', '10000', '-w', '-q', timeout=5)
                self.assertEqual(rc, 0, so)


if __name__ == '__main__':
    unittest.main()
```

- [ ] **Step 6: Run them to see them fail**

Run: `python -m unittest tests.test_weights -v`
Expected: both tests fail. `-w` is still an unknown option, so every run exits 2 with the usage line: `test_out_of_range_is_refused` fails on the stderr text and `test_classical_mu0_is_fast_at_high_precision` on `2 != 0`.

- [ ] **Step 7: Accept `-w`**

In `main.cpp`, in `usage`, replace

```cpp
    errorf("usage: %s -n N [-a P/Q] [-b P/Q] [-d DIGITS] [-B BITS] [-k INDEX] [-q] [-o FILE]\n", prog);
```

with

```cpp
    errorf("usage: %s -n N [-a P/Q] [-b P/Q] [-d DIGITS] [-B BITS] [-k INDEX] [-q] [-w] [-o FILE]\n", prog);
```

In `run`, replace

```cpp
    long n = 100, k = -1, digits = 100, Bopt = 0; bool quiet = false; const char* outfile = NULL;
```

with

```cpp
    long n = 100, k = -1, digits = 100, Bopt = 0; bool quiet = false, want_w = false; const char* outfile = NULL;
```

and after

```cpp
        if (!strcmp(opt, "-q")) { quiet = true; continue; }
```

add

```cpp
        if (!strcmp(opt, "-w")) { want_w = true; continue; }
```

- [ ] **Step 8: Add the μ₀ helpers (lnΓ path)**

In `main.cpp`, insert before the line `// ---------------------------------------------------------------- files, messages, memory, command line`:

```cpp
// ---------------------------------------------------------------- quadrature weights (-w)
// w_k = mu_0 (u_k)_0^2 (Golub-Welsch, u_k the unit eigenvector of J_n), mu_0 = int (1-x)^alpha (1+x)^beta dx
// = 2^(s+1) Gamma(alpha+1) Gamma(beta+1) / Gamma(s+2), s = alpha + beta.
// All-roots mode: the classical product form w_k = K / ((1 - x_k^2) prod_{j!=k} (x_k - x_j)^2), K = (2n+s+1) mu_0
// prod_{i=1..n} b_i^2, over the certified enclosures of all n zeros; computed as K' / ((1 - x_k^2) prod (2(x_k - x_j))^2)
// with K' = K 4^(n-1), which stays in range.  Single-root mode (-k): with the certificate's vector v (v_0 = 1) and a
// proven gap delta to the other eigenvalues, sigma = rho/delta: |(u_k)_0| in [1/||v|| - sigma, (1/||v|| + sigma) / sqrt(1 - sigma^2)].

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
// false if it is out of range (MPFR's, or beyond 2^(+-2^24))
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
    for (int i = 0; i < 3; i++) {                                    // + lnGamma(alpha+1) + lnGamma(beta+1) - lnGamma(s+2)
        mpq_set_ui(a, 1, 1); mpq_add(a, a, i == 0 ? alpha : i == 1 ? beta : s1);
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

```

(The block ends with one blank line, so a blank line separates it from the `files, messages` header.)

- [ ] **Step 9: Evaluate μ₀ and K′ in `run()`, refuse when out of range**

In `run()`, insert before the line `    auto canon = [](const mpq_t v) {`:

```cpp
    // -w: mu_0 (and in all-roots mode K') up front, in MPFR's widest exponent range; refused if out of range
    MpfrVec wc;                                                      // mu_0 in [wc[0], wc[1]], K' in [wc[2], wc[3]]
    mpq_t Lp, Lm; mpq_inits(Lp, Lm, NULL);                           // 1 - x_0 >= Lp, 1 + x_{n-1} >= Lm
    if (want_w) {
        mpfr_set_emax(mpfr_get_emax_max()); mpfr_set_emin(mpfr_get_emin_min());
        wc.init(4, mu0_prec(n, digits, aq, bq));
        bool inrange = mu0_enclose(aq, bq, wc[0], wc[1]) && (k >= 0 || kprime_enclose(co, aq, bq, wc[0], wc[1], wc[2], wc[3]));
        endpoint_bounds(n, aq, bq, Lp, Lm);
        if (!inrange) {
            errorf("-w: the weights are out of range for these parameters\n");
            mpq_clears(aq, bq, Lp, Lm, NULL); return 2;
        }
    }
```

At the end of `run()`, replace

```cpp
    mpq_clears(x, y, rad, rmax, NULL); mpfr_clear(rf); mpz_clears(pw, pw5, X5, NULL);
```

with

```cpp
    mpq_clears(x, y, rad, rmax, Lp, Lm, NULL); mpfr_clear(rf); mpz_clears(pw, pw5, X5, NULL);
```

- [ ] **Step 10: Build and run the tests: the refusal passes, the high-precision runs time out**

```bash
export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/ninja/win/x64:$PATH"
cmake --build cmake-build-release && python -m unittest tests.test_weights -v
```

Expected:
- The build has no warnings or errors, and `test_out_of_range_is_refused ... ok`.
- `test_classical_mu0_is_fast_at_high_precision` ends in ERROR, with `subprocess.TimeoutExpired` in all three subtests. Here lnΓ needs about 38 s per run at d = 10⁴, and each run is stopped after 5 s, so this step takes about 15 s.

- [ ] **Step 11: Add the closed forms**

Insert before the line `// K' = (2n+s+1) mu_0 prod_{i=1..n} (4 b_i^2) / 4 in [lo, hi] (at their precision), mu_0 in [ml, mh]; false if out of range`:

```cpp
// mu_0 in closed form when 2 alpha and 2 beta are integers, both at most 2^16 (Legendre, Chebyshev, Gegenbauer with
// integer or half-integer lambda, integer pairs): Gamma(j) = (j-1)!, Gamma(j + 1/2) = (2j)! / (4^j j!) sqrt(pi), so
// mu_0 is a rational R (two integers), R pi (two half-integers) or R sqrt(2) (one of each: 2^(s+1) has a half-integer
// exponent).  R is exact; R and the constant are rounded outward into [lo, hi] (at their precision).  MPFR's lnGamma
// would cost a one-time setup that grows steeply with the precision (about 40 s at 34,000 bits).  False if not
// applicable.  alpha, beta <= 2^16 keep |log2 mu_0| below 2^17, far inside the 2^24 cap, and nothing can overflow, so
// no range check is needed.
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

```

and in `run()` replace

```cpp
        bool inrange = mu0_enclose(aq, bq, wc[0], wc[1]) && (k >= 0 || kprime_enclose(co, aq, bq, wc[0], wc[1], wc[2], wc[3]));
```

with

```cpp
        bool inrange = (mu0_exact(aq, bq, wc[0], wc[1]) || mu0_enclose(aq, bq, wc[0], wc[1]))
                       && (k >= 0 || kprime_enclose(co, aq, bq, wc[0], wc[1], wc[2], wc[3]));
```

(`mpz_get_si` is required here: for α = −½ the numerator is −1, which `mpz_get_ui` would return as 1.)

- [ ] **Step 12: Build and run the tests**

```bash
export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/ninja/win/x64:$PATH"
cmake --build cmake-build-release && python -m unittest tests.test_weights -v
```

Expected: both tests pass; the three high-precision runs take well under a second each. Then check these by hand:

```bash
./cmake-build-release/JacobiRoots.exe -n 2 -a 1000000 -b 0 -w -q; echo "rc=$?"
./cmake-build-release/JacobiRoots.exe -n 2 -a 100000000 -b 0 -w; echo "rc=$?"
```

Expected:
- The first command prints a normal summary line ending in `COMPLETE_ENCLOSURE`, then `rc=0`.
- The second prints `-w: the weights are out of range for these parameters`, then `rc=2`, within a fraction of a second.

- [ ] **Step 13: Run the full suite**

Run: `python -m unittest discover -s tests -t .`
Expected: `OK`. Nothing changes without `-w`.

- [ ] **Step 14: Commit**

```bash
git add main.cpp tests/test_weights.py tests/jacobi_check.py tests/test_checker.py
git commit -m "Add -w: enclose mu_0 (closed forms or lnGamma) and K', refuse out-of-range parameters" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 4: Keep each certificate's ‖v‖² and B

The `-k` weight bound needs the certificate's vector norm, S_v = 2^{2B} ‖v‖² with v₀ = 1 exactly; only the `-w -k` root keeps it. The all-roots weights need each zero's own fixed-point bits B, because zeros get different precisions in Tasks 6 and 7. This is a pure refactor: behaviour is unchanged.

**Files:**
- Modify: `main.cpp` (`certify`, `Root`, `certify_root`, `run()`)

- [ ] **Step 1: Return S_v from `certify`**

Replace

```cpp
static void certify(const Coeffs& co, const mpfr_t mu, unsigned long B, mpz_t M, mpq_t rho) {
```

with

```cpp
static void certify(const Coeffs& co, const mpfr_t mu, unsigned long B, mpz_t M, mpq_t rho, mpz_ptr Sv_out) {
```

and after the line

```cpp
    mpz_set(mpq_numref(rho), s1); mpz_set(mpq_denref(rho), s2); mpq_canonicalize(rho);
```

add

```cpp
    if (Sv_out) mpz_set(Sv_out, Sv);                              // 2^(2B) ||v||^2, v_0 = 1 exactly (weights, -k)
```

and after the line

```cpp
// b_{i-1} v_{i-1} + (a_i - mu) v_i + b_i v_{i+1} with every coefficient enclosed outward in fixed point.
```

(the second line of the comment above `certify`) add

```cpp
// With Sv_out, also S_v = 2^(2B) ||v||^2 of the same fixed-point vector (v_0 = 1).
```

- [ ] **Step 2: Store S_v and B in `Root`**

Replace

```cpp
    Root() { mpfr_init2(x, MPFR_PREC_MIN); mpq_inits(c, rho, NULL); mpz_init(X); }
    ~Root() { mpfr_clear(x); mpq_clears(c, rho, NULL); mpz_clear(X); }
```

with

```cpp
    mpz_t Sv; unsigned long B = 0;      // the certificate's 2^(2B) ||v||^2 (only if keep_sv: -w -k) and its fixed-point bits B
    bool keep_sv = false;
    Root() { mpfr_init2(x, MPFR_PREC_MIN); mpq_inits(c, rho, NULL); mpz_inits(X, Sv, NULL); }
    ~Root() { mpfr_clear(x); mpq_clears(c, rho, NULL); mpz_clears(X, Sv, NULL); }
```

and in `certify_root` replace

```cpp
    certify(co, r.x, B, M, r.rho);
```

with

```cpp
    certify(co, r.x, B, M, r.rho, r.keep_sv ? r.Sv : nullptr); r.B = B;
```

- [ ] **Step 3: Keep S_v only for the `-w -k` root**

Only the `-w -k` weight reads `Root::Sv`; storing it for every root would cost about 40 % more memory per root, in every mode and even without `-w`. In `run()`, after the line

```cpp
    std::unique_ptr<Root[]> roots(new Root[cnt]); std::vector<int> steps(cnt, 0);
```

add

```cpp
    if (want_w && k >= 0) roots[0].keep_sv = true;                     // only the -k weight reads ||v||
```

- [ ] **Step 4: Build and run the full suite**

```bash
export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/ninja/win/x64:$PATH"
cmake --build cmake-build-release && python -m unittest discover -s tests -t .
```

Expected: `OK` (unchanged behaviour).

- [ ] **Step 5: Commit**

```bash
git add main.cpp
git commit -m "Keep each certificate's ||v||^2 and B in Root" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---
### Task 5: All-roots weights — product formula, rounding, output, statuses

Once completeness is proven, each weight is enclosed by the product formula over the certified enclosures of all n zeros:

    w_k = K′ / ((1 − x_k²) · ∏_{j≠k} (2(x_k − x_j))²)

In the symmetric case the zeros are the positive enclosures, their mirror images, and for odd n the exact zero 0.

- **Rounding errors.** Every difference and every 1 ∓ c_k is formed exactly from the dyadic centers, then rounded outward once. The extreme factors are bounded below by the endpoint bounds L±.
- **Decision.** A weight is decided when both ends of its exact rational enclosure round to the same d significant digits.
- **Precision.** All-roots `-w` adds 2·bitlen(n) bits to T up front.

This task adds the output and statuses for both modes:
- the weight lines, `weight[k] = undecided`, and the middle node pair;
- the five-field `-o` lines;
- WEIGHTS_NOT_CERTIFIED and its stderr list, and the summary fields.

Until Task 7, `-k -w` prints `weight[k] = undecided` with "no gap to the other zeros proven". That is intended.

**Files:**
- Modify: `main.cpp`
- Test: `tests/test_weights.py`

- [ ] **Step 1: Write the failing tests**

In `tests/test_weights.py`, insert before `class Behaviour(unittest.TestCase):`:

```python
class KnownValues(unittest.TestCase):
    def test_legendre_n5(self):
        rc, _, _, roots, weights, summary, status = run_w('-n', '5', '-d', '10', '-w')
        self.assertEqual((rc, status), (0, 'COMPLETE_ENCLOSURE'))
        self.assertEqual(values(weights), ['2.369268851e-01', '4.786286705e-01', '5.688888889e-01'])
        self.assertEqual(weights[0][2], '4.39e-11')
        self.assertEqual(roots[-1], (2, '0.0000000000', '0.00e+00'))           # the exact middle node
        self.assertEqual((summary['roots'], summary['weights']), ('3', '3'))

    def test_exact_weights_one_and_four(self):
        # Legendre n = 2: w = 1 sits on a decade boundary; (0, 6), n = 2: nodes 13/15, 1/3, weights 100/7, 4
        self.assertEqual(values(run_w('-n', '2', '-d', '10', '-w')[4]), ['1.000000000e+00'])
        rc, _, _, roots, weights, _, _ = run_w('-n', '2', '-a', '0', '-b', '6', '-d', '10', '-w')
        self.assertEqual(rc, 0)
        self.assertEqual(values(roots), ['0.8666666667', '0.3333333333'])
        self.assertEqual(values(weights), ['1.428571429e+01', '4.000000000e+00'])

    def test_legendre_n3_rational_weights(self):
        self.assertEqual(values(run_w('-n', '3', '-d', '12', '-w')[4]), ['5.55555555556e-01', '8.88888888889e-01'])

    def test_chebyshev_t_weights_are_pi_over_n(self):
        self.assertEqual(values(run_w('-n', '4', '-a', '-1/2', '-d', '15', '-w')[4]), ['7.85398163397448e-01'] * 2)

    def test_one_digit_format(self):
        self.assertEqual(values(run_w('-n', '5', '-d', '1', '-w')[4]), ['2e-01', '5e-01', '6e-01'])

    def test_three_digit_exponents(self):
        weights = run_w('-n', '200', '-a', '200', '-d', '10', '-w')[4]
        self.assertEqual(weights[0][1], '8.391279827e-115')
        self.assertTrue(any(w[1].endswith('e-99') for w in weights))
        weights = run_w('-n', '10', '-a', '400', '-b', '0', '-d', '10', '-w')[4]
        self.assertTrue(all(re.search(r'e\+1\d\d$', w[1]) for w in weights))


class Oracles(unittest.TestCase):
    # integer, half-integer (mu_0 = R pi), mixed (R sqrt 2) and general pairs; odd and even n
    CASES = [(5, '0', '0'), (6, '0', '0'), (7, '1/2', '1/2'), (4, '-1/2', '-1/2'), (5, '1/2', '3/2'), (6, '-1/2', '5/2'),
             (5, '3', '1'), (4, '0', '6'), (6, '7/3', '-1/4'), (5, '-99/100', '1/2'), (7, '2', '2'), (8, '3/2', '3/2'),
             (5, '0', '-1/2'), (4, '5/2', '1')]

    def test_weights_against_szego_and_moments(self):
        decided = 0
        for n, a, b in self.CASES:
            for d in (10, 30):
                with self.subTest(n=n, a=a, b=b, d=d):
                    alpha, beta = Fraction(a), Fraction(b)
                    sym = alpha == beta
                    rc, _, _, roots, weights, _, status = run_w('-n', n, '-a', a, '-b', b, '-d', d, '-w')
                    self.assertEqual(rc, 0, status)
                    middle = sym and n % 2 == 1
                    self.assertEqual(check_output(n, alpha, beta, roots, d, with_middle=middle), [])
                    self.assertEqual([w[0] for w in weights], [r[0] for r in roots])
                    for (l, text, radius), is_middle in zip(weights, [False] * (len(weights) - middle) + [True] * middle):
                        fails, inconclusive = check_weight(n, alpha, beta, l, text, radius, d, middle=is_middle)
                        self.assertEqual(fails, [])
                        decided += not inconclusive
                    self.assertEqual(check_moments(full_rule(roots, weights, sym), alpha, beta, n), [])
        self.assertGreaterEqual(decided, 92)              # of the 98 with a known mu_0 (Chebyshev T's 4: never decided)


```

In `class Behaviour`, insert after the end of `test_classical_mu0_is_fast_at_high_precision` (its line `self.assertEqual(rc, 0, so)`), separated by one blank line:

```python
    def test_quiet_prints_the_summary_fields_only(self):
        rc, so, _ = run('-n', '5', '-d', '10', '-w', '-q')
        self.assertEqual(rc, 0)
        self.assertEqual(len(so.splitlines()), 1)
        self.assertIn(' weights=3 max_weight_relradius<=', so)

    def test_o_file_has_five_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / 'w.txt'
            rc, _, _ = run('-n', '5', '-d', '10', '-w', '-o', str(out))
            self.assertEqual(rc, 0)
            lines = out.read_text(encoding='utf-8').splitlines()
            self.assertEqual([line.split()[0] for line in lines], ['0', '1', '2'])
            self.assertRegex(lines[0], r'^0 0\.\d{15} \S+ 2\.\d{14}e-01 \S+$')
            self.assertRegex(lines[2], r'^2 0\.0{15} 0\.00e\+00 5\.\d{14}e-01 \S+$')

    def test_weights_not_certified(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / 'w.txt'
            rc, so, se, roots, weights, _, status = run_w('-n', '50', '-d', '30', '-B', '115', '-w', '-o', str(out))
            self.assertEqual((rc, status), (1, 'WEIGHTS_NOT_CERTIFIED'))
            self.assertFalse(out.exists())
        self.assertEqual(len(weights), len(roots))
        self.assertRegex(se, r'weight\[\d+\]: the certified enclosure \(relative radius \S+\) does not fix significant digit 30')

    def test_undecided_digits_also_list_weights(self):
        rc, _, se, _, _, _, status = run_w('-n', '50', '-d', '30', '-B', '100', '-w')
        self.assertEqual((rc, status), (1, 'DIGITS_NOT_CERTIFIED'))
        self.assertIn('does not fix decimal 30', se)
        self.assertIn('does not fix significant digit 30', se)

    def test_unproven_indices_print_no_weights(self):
        rc, so, se, _, weights, summary, status = run_w('-n', '4', '-d', '5', '-k', '0', '-B', '1', '-w')
        self.assertEqual((rc, status), (1, 'BRUNS_AND_STURM_FAILED'))
        self.assertEqual(weights, [])
        self.assertIn('weights not computed: the root indices are not proven', se)
        self.assertEqual((summary['weights'], summary['max_weight_relradius<']), ('0', 'inf'))
        rc, so, se, roots, weights, summary, status = run_w('-n', '13', '-a', '-1/2', '-d', '5', '-B', '1', '-w')
        self.assertEqual((rc, status, weights), (1, 'NOT_CERTIFIED', []))
        self.assertEqual([r[0] for r in roots], list(range(7)))          # the exact middle node 0 is still printed
        self.assertIn('weights not computed: the root indices are not proven', se)
        self.assertEqual((summary['roots'], summary['weights'], summary['max_weight_relradius<']), ('7', '0', 'inf'))

    def test_huge_equal_parameters(self):
        rc, _, _, _, weights, _, status = run_w('-n', '10', '-a', '1' + '0' * 20, '-d', '20', '-w')
        self.assertEqual((rc, status), (0, 'COMPLETE_ENCLOSURE'))
        self.assertEqual(weights[0][1], '7.6404328552326206330e-16')

    def test_huge_weights_below_the_cap(self):
        rc, _, _, _, weights, _, status = run_w('-n', '2', '-a', '1000000', '-b', '0', '-d', '10', '-w')
        self.assertEqual((rc, status), (0, 'COMPLETE_ENCLOSURE'))
        self.assertEqual(weights[0][1], '2.899842673e+301023')
```

(The summary parser splits `key=value` at the first `=`, so `max_weight_relradius<=inf` appears as the key `max_weight_relradius<` with the value `inf`.)

- [ ] **Step 2: Run them to see them fail**

Run: `python -m unittest tests.test_weights -v`
Expected: the new tests fail, because no `weight[...]` lines or summary fields are printed yet (`AssertionError`, `IndexError` or `KeyError`). The two Task 3 tests still pass.

- [ ] **Step 3: Add the weight helpers**

In `main.cpp`, after the line

```cpp
// proven gap delta to the other eigenvalues, sigma = rho/delta: |(u_k)_0| in [1/||v|| - sigma, (1/||v|| + sigma) / sqrt(1 - sigma^2)].
```

insert (no blank line before it):

```cpp
enum { WT_OK = 0, WT_EDGE, WT_WIDE, WT_RANGE, WT_GAP, WT_VECTOR };
static const char* const weight_why[] = {
    "", "the enclosure of its zero reaches -1 or 1", "the enclosures of the zeros are too wide",
    "out of the exponent range 2^(+-2^24)", "no gap to the other zeros proven", "rho/delta >= 1/||v||: the eigenvector bound is void" };
```

(Do not name the constants `W_OK`: MinGW's `io.h` defines `W_OK` as a macro.)

Then insert before the line `// ---------------------------------------------------------------- files, messages, memory, command line`:

```cpp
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

```

(The block ends with one blank line before the `files, messages` header.)

- [ ] **Step 4: Add 2·bitlen(n) working bits in all-roots `-w` mode**

In `run()`, replace

```cpp
                  + (mpfr_prec_t)(sv ? sv->extra : 0);
```

with

```cpp
                  + (mpfr_prec_t)(sv ? sv->extra : 0) + (want_w && k < 0 ? 2 * bitlen(n) : 0);
```

- [ ] **Step 5: Add the weights stage (first pass)**

In `run()`, the existing refinement ladder ends with

```cpp
        for (size_t j : bad) certify_root(co, roots[j], Bused);
        assess();
        t_cert += secs(t2);
    }

```

Directly after it, insert before the line `    bool digits_ok = std::all_of(digit_ok.begin(), digit_ok.end(), [](char c) { return c != 0; });`:

```cpp
    // -w: the weights once the indices are proven, raising the precision of the zeros while a weight is undecided
    const long eps_bits = (long)std::ceil((double)digits * 3.3219280948873626) + 8;   // relative half-width that decides
    const mpfr_prec_t pw0 = (mpfr_prec_t)eps_bits + 2 * bitlen(n) + 32;
    const bool middle = want_w && k < 0 && co.symmetric && (n & 1);   // the exact zero 0 is printed too
    const size_t nw = want_w ? cnt + (middle ? 1 : 0) : 0;            // weight i belongs to root line i (middle: m)
    std::unique_ptr<Weight[]> wts(nw ? new Weight[nw] : nullptr);
    if (want_w) {
        auto t3 = Clock::now();
        if (k < 0) {
            // the zeros in decreasing order: root j at position j; symmetric: 0 at m (odd n), -x_j at n - 1 - j
            auto root_at = [&](long q) -> long { return !co.symmetric || q < m ? q : (q == m && (n & 1)) ? -1 : n - 1 - q; };
            MpfrVec zc, zr, S; std::vector<char> edge(nw);
            mpfr_prec_t pd = 0;
            auto weight_pass = [&](mpfr_prec_t pw) {
                unsigned long Bmax = 0; for (size_t j = 0; j < cnt; j++) Bmax = std::max(Bmax, roots[j].B);
                pd = (mpfr_prec_t)Bmax + 8;                              // exact dyadic centers and differences
                zc.init((size_t)n, pd); zr.init((size_t)n, 64); S.init(nw, 64);
                for (long q = 0; q < n; q++) {
                    long j = root_at(q);
                    if (j < 0) { mpfr_set_ui(zc[q], 0, MPFR_RNDN); mpfr_set_ui(zr[q], 0, MPFR_RNDN); continue; }
                    mpfr_set_q(zc[q], roots[j].c, MPFR_RNDN); if (co.symmetric && q >= m) mpfr_neg(zc[q], zc[q], MPFR_RNDN);
                    mpfr_set_q(zr[q], roots[j].rho, MPFR_RNDU);
                }
                mpfr_t wl, wh; mpfr_inits2(pw, wl, wh, (mpfr_ptr)0);
                bool all = true;
                for (size_t i = 0; i < nw; i++) {
                    bool e; Weight& w = wts[i];
                    w.why = weight_product((long)i, n, zc.v.get(), zr.v.get(), wc[2], wc[3], Lp, Lm, pd, pw, wl, wh, S[i], &e);
                    edge[i] = e;
                    if (w.why == WT_OK) { mpfr_get_q(w.lo, wl); mpfr_get_q(w.hi, wh); }
                    decide_weight(w, digits); all = all && w.ok;
                }
                mpfr_clears(wl, wh, (mpfr_ptr)0);
                return all;
            };
            bool all = complete && weight_pass(pw0);
        }
        t_cert += secs(t3);
    }

```

(Weight i belongs to position i. In the symmetric case, positions 0 … m−1 are the printed positive zeros and position m is the middle node, so `wts[i]` lines up with the output.)

- [ ] **Step 6: Statuses, weight lines, `-o` fields**

Replace

```cpp
    bool digits_ok = std::all_of(digit_ok.begin(), digit_ok.end(), [](char c) { return c != 0; });
    bool ok = (k < 0 ? complete : index_ok) && digits_ok;
    const char* status = k < 0 ? (!complete ? "NOT_CERTIFIED" : !digits_ok ? "DIGITS_NOT_CERTIFIED" : "COMPLETE_ENCLOSURE")
                               : (!index_ok ? (bruns ? "BRUNS_AND_STURM_FAILED" : "STURM_FAILED")
                                            : !digits_ok ? "DIGITS_NOT_CERTIFIED" : index_how);
```

with

```cpp
    bool digits_ok = std::all_of(digit_ok.begin(), digit_ok.end(), [](char c) { return c != 0; });
    const bool proven = k < 0 ? complete : index_ok;
    bool weights_ok = !want_w || proven;
    for (size_t i = 0; i < nw && weights_ok; i++) weights_ok = wts[i].ok;
    bool ok = proven && digits_ok && weights_ok;
    const char* status = k < 0 ? (!complete ? "NOT_CERTIFIED" : !digits_ok ? "DIGITS_NOT_CERTIFIED"
                                  : !weights_ok ? "WEIGHTS_NOT_CERTIFIED" : "COMPLETE_ENCLOSURE")
                               : (!index_ok ? (bruns ? "BRUNS_AND_STURM_FAILED" : "STURM_FAILED")
                                            : !digits_ok ? "DIGITS_NOT_CERTIFIED" : !weights_ok ? "WEIGHTS_NOT_CERTIFIED" : index_how);
```

Then replace

```cpp
    mpfr_t rf; mpfr_init2(rf, 64); mpq_t rad, rmax; mpq_inits(rad, rmax, NULL); std::string text, ftext;
    for (size_t j = 0; j < cnt; j++) {
        printed(roots[j], roots[j].X, pw, digits, text, rad); if (mpq_cmp(rad, rmax) > 0) mpq_set(rmax, rad);
        mpfr_set_q(rf, rad, MPFR_RNDU);
        if (!quiet) mpfr_printf("root[%ld] = %s  radius <= %.2RUe\n", idx[j], text.c_str(), rf);
        if (outfile && ok) {
            round_scaled(X5, roots[j].c, pw5); printed(roots[j], X5, pw5, digits + 5, text, rad); mpfr_set_q(rf, rad, MPFR_RNDU);
            char* line = NULL; if (mpfr_asprintf(&line, "%ld %s %.2RUe\n", idx[j], text.c_str(), rf) >= 0) { ftext += line; mpfr_free_str(line); }
        }
    }
```

with

```cpp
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
```

(Without `-w` the `-o` line is the same as before: the same value and radius, now held in `text5` and `nr5`.)

- [ ] **Step 7: stderr and the summary fields**

Insert before the line `    size_t shown = 0, undecided = 0;`:

```cpp
    if (want_w && !proven) errorf("weights not computed: the root indices are not proven\n");
```

Replace

```cpp
    size_t n_raised = (size_t)std::count(raised.begin(), raised.end(), 1);
    if (n_raised > 0 && !quiet) errorf("note: %lu root(s) recomputed with up to %ld bits\n", (unsigned long)n_raised, (long)Tused);
    mpfr_set_q(rf, rmax, MPFR_RNDU);
    mpfr_printf("n=%ld %s digits=%ld bits=%ld B=%lu roots=%lu max_newton_steps=%d max_radius<=%.2RUe "
                "newton=%.2fs certificate=%.2fs %s\n", n, params.c_str(), digits, (long)Tused, Bused, (unsigned long)cnt,
                *std::max_element(steps.begin(), steps.end()), rf, t_newton, t_cert, status);
```

with

```cpp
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
```

Replace the cleanup line

```cpp
    mpq_clears(x, y, rad, rmax, Lp, Lm, NULL); mpfr_clear(rf); mpz_clears(pw, pw5, X5, NULL);
```

with

```cpp
    mpq_clears(x, y, rad, rmax, Lp, Lm, NULL); mpfr_clears(rf, rel, relmax, (mpfr_ptr)0);
    mpz_clears(pw, pw5, X5, NULL);
```

- [ ] **Step 8: Build and run the weight tests**

```bash
export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/ninja/win/x64:$PATH"
cmake --build cmake-build-release && python -m unittest tests.test_weights -v
```

Expected: all 16 tests in `tests.test_weights` pass. Then:

```bash
./cmake-build-release/JacobiRoots.exe -n 5 -d 10 -w
```

Expected stdout, up to the timings:

```
root[0] = 0.9061798459  radius <= 3.87e-11
weight[0] = 2.369268851e-01  radius <= 4.39e-11
root[1] = 0.5384693101  radius <= 5.69e-12
weight[1] = 4.786286705e-01  radius <= 6.34e-13
root[2] = 0.0000000000  radius <= 0.00e+00
weight[2] = 5.688888889e-01  radius <= 1.12e-11
n=5 a=0 digits=10 bits=72 B=136 roots=3 max_newton_steps=2 max_radius<=3.87e-11 newton=0.00s certificate=0.00s weights=3 max_weight_relradius<=1.85e-10 COMPLETE_ENCLOSURE
```

- [ ] **Step 9: Run the full suite**

Run: `python -m unittest discover -s tests -t .`
Expected: `OK`. Without `-w` all goldens are unchanged.

- [ ] **Step 10: Commit**

```bash
git add main.cpp tests/test_weights.py
git commit -m "Certify Gauss-Jacobi weights in all-roots mode (-w)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---
### Task 6: Precision tiers and the weight ladder (all-roots)

Under the first-order model, each zero j satisfying ρ_j ≤ ε/(4n S_j) bounds every weight's relative error by ε/2. Here ε = 2^−(⌈3.33·d⌉+8), and S_j = Σ_{i≠j} 1/|x_j − x_i| + 2|x_j|/(1 − x_j²). The model only chooses the precision; correctness still comes from the outward-rounded products.

- **Tiers.** If a weight is undecided, each zero is raised by its measured deficit, from its own current precision. A zero whose enclosure reaches ±1 (or whose S_j is not finite) uses the endpoint bound L± instead of its center.
- **Ladder.** It runs up to three rounds (+64, +128, +256 bits on ε). Each round raises every zero whose first-order term is too large for some undecided weight.
- **Fixed `-B`.** It disables both.

In S_j, 1 − c_j² comes from the exact factors (1 − c_j)(1 + c_j), which Task 5 already does. This only sharpens S_j. Formed directly, 1 − c_j² cancels to 0 for 1 + α between about 10⁻⁶⁰ and 10⁻¹⁹; S_j is then +∞, and the non-finite-S_j fallback (the endpoint bound L±, in the tiers and in the ladder) still raises the extreme zero.

**Files:**
- Modify: `main.cpp` (`run()`, weights stage)
- Test: `tests/test_weights.py`

- [ ] **Step 1: Write the failing tests**

In `class Behaviour`, insert after `test_huge_weights_below_the_cap` (after its line `self.assertEqual(weights[0][1], '2.899842673e+301023')`), separated by one blank line:

```python
    def test_deficit_tier(self):
        rc, _, se, _, _, _, status = run_w('-n', '100', '-a', '-999999/1000000', '-b', '0', '-d', '40', '-w')
        self.assertEqual((rc, status), (0, 'COMPLETE_ENCLOSURE'))
        self.assertIn('1 root(s) recomputed with up to 243 bits', se)   # the tier alone; the ladder would raise 100 zeros to 307

    def test_ladder_near_a_rounding_boundary(self):
        # alpha puts weight[0] at 0.4015 - 3e-47, next to the rounding tie at d = 3: the tier raises nothing; the ladder
        # raises all three zeros (the neighbours' terms too) and decides the weight in round 1
        a = '82994019698360706364440853431438851521215197/250000000000000000000000000000000000000000000'
        rc, _, se, _, weights, _, status = run_w('-n', '3', '-a', a, '-b', '0', '-d', '3', '-w')
        self.assertEqual((rc, status), (0, 'COMPLETE_ENCLOSURE'))
        self.assertEqual(weights[0][1], '4.01e-01')
        self.assertIn('3 root(s) recomputed with up to 174 bits', se)

    def test_endpoint_step(self):
        rc, _, _, _, weights, summary, status = run_w('-n', '3', '-a', '-0.' + '9' * 700, '-b', '0', '-d', '10', '-w')
        self.assertEqual((rc, status), (0, 'COMPLETE_ENCLOSURE'))
        self.assertEqual(summary['bits'], '3590')   # the tier's endpoint step to 2310 bits, then ladder round 0; without it: 3718
        self.assertEqual(summary['B'], '3654')   # re-certified with B = P + 64
        self.assertEqual(weights[0][1], '1.000000000e+700')

    def test_endpoint_without_cancellation(self):
        # 1 + alpha or 1 + beta = 1e-20, 1e-36: the extreme zero's first enclosure reaches +-1; it is raised from the
        # endpoint bound L (tier), then by the ladder (without the tier's endpoint step: bits=181 and 264)
        for args, bits in [(('-n', '2', '-a', '-0.' + '9' * 20, '-b', '0', '-d', '5'), '245'),
                           (('-n', '4', '-a', '0', '-b', '-0.' + '9' * 36, '-d', '10'), '328')]:
            with self.subTest(args=args):
                rc, _, _, _, _, summary, status = run_w(*args, '-w')
                self.assertEqual((rc, status), (0, 'COMPLETE_ENCLOSURE'))
                self.assertEqual(summary['bits'], bits)
```

- [ ] **Step 2: Run them to see them fail**

Run: `python -m unittest tests.test_weights.Behaviour -v`
Expected: `test_deficit_tier`, `test_ladder_near_a_rounding_boundary`, `test_endpoint_step` and both subtests of `test_endpoint_without_cancellation` FAIL with `(1, 'WEIGHTS_NOT_CERTIFIED') != (0, 'COMPLETE_ENCLOSURE')`.

- [ ] **Step 3: Add the raise helper**

In `run()`, after the line

```cpp
        auto t3 = Clock::now();
```

insert

```cpp
        auto bits_up = [](double b) { return (mpfr_prec_t)(64 * std::ceil(b / 64)); };
        auto raise = [&](const std::vector<mpfr_prec_t>& target) {   // zero j to target[j] (never lower), grouped
            std::vector<std::pair<mpfr_prec_t, size_t>> todo;
            for (size_t j = 0; j < cnt; j++) if (target[j] > mpfr_get_prec(roots[j].x)) todo.push_back({target[j], j});
            std::sort(todo.begin(), todo.end());
            for (size_t a = 0; a < todo.size(); ) {
                mpfr_prec_t P = todo[a].first; Newton N(co, P);
                for (; a < todo.size() && todo[a].first == P; a++) {
                    size_t j = todo[a].second;
                    mpfr_prec_round(roots[j].x, P, MPFR_RNDN); steps[j] += N.refine(roots[j].x);
                    certify_root(co, roots[j], (unsigned long)P + 64);
                    raised[j] = 1; tie_done[j] = tie_tried[j] = 0;
                }
            }
            assess();
        };
```

- [ ] **Step 4: Add the tiers and the ladder**

After the line

```cpp
            bool all = complete && weight_pass(pw0);
```

insert

```cpp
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
```

Notes:
- Symmetric case: only positions 0 … m−1 (the positive zeros) have their own `roots[j]`. A mirror at position n−1−j shares zero j's precision, so raising j raises its mirror as well.
- `std::isfinite` guards matter. A non-finite D or need would otherwise reach `bits_up`, and a non-finite double converted to an integer is undefined behaviour.

- [ ] **Step 5: Build and run the weight tests**

```bash
export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/ninja/win/x64:$PATH"
cmake --build cmake-build-release && python -m unittest tests.test_weights -v
```

Expected: all 20 tests pass. The 1 + α = 10⁻⁷⁰⁰ case certifies at more than 2,330 bits (`bits=3590`).

- [ ] **Step 6: Run the full suite**

Run: `python -m unittest discover -s tests -t .`
Expected: `OK`.

- [ ] **Step 7: Commit**

```bash
git add main.cpp tests/test_weights.py
git commit -m "Raise the zeros' precision for undecided weights (tiers, ladder)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 7: Single-root weights (`-k`)

With `-k` the other zeros are unknown, so the weight comes from the certificate's vector v (v₀ = 1). Let δ be a proven gap to the other eigenvalues and s = ρ/δ. Then

    |(u_k)₀| ∈ [1/‖v‖ − s, (1/‖v‖ + s)/√(1 − s²)],   valid if s < 1/‖v‖.

**The gap.**
- Sturm counts N(c+g₊) = k and N(c−g₋) = k+1 leave exactly λ_k in (c−g₋, c+g₊], so δ ≥ min(g₊, g₋).
- Both sides are at least 4ρ, so the certified enclosure lies inside that interval. With `-w` these two counts therefore also prove the index; `sturm_isolates` stays as the fallback.
- The proven interval is kept and reused after a precision raise.
- Legendre uses Bruns' brackets first.

**The seeds.** They are half the estimated neighbour distances. They come from the double-precision start values (computed before the start-value object is freed) or from the Chebyshev closed forms. For the smallest positive zero of a symmetric case, the lower seed is x_k/2 (odd n) or 63/64·x_k (even n). With even n, t = 0 would give a structurally zero Sturm pivot.

**Precision.**
- Before each certificate the candidate takes one more Newton step at precision max(T, B). The coefficients come from the same Newton object, rounded to that precision.
- After the first certificate, the deficit is measured: miss = 1 + log₂ρ + log₂‖v‖ − log₂δ + ⌈3.33·d⌉ + 8. If miss is positive, the root is raised once to B′ = B + ⌈miss⌉ + 16. Then the ladder adds +64, +128 and +256 bits.
- The bound is evaluated at p_w + 448 bits.

**Files:**
- Modify: `main.cpp` (`StartValues`, `Newton`, new `extra_step`, helper section, `run()`)
- Test: `tests/test_weights.py`

- [ ] **Step 1: Write the failing tests**

In `class Oracles`, insert after `test_weights_against_szego_and_moments` (after its line `self.assertGreaterEqual(decided, 92)  ...`), separated by one blank line:

```python
    def test_single_root_weights_match_all_roots(self):
        for n, a, b in [(6, '7/3', '-1/4'), (7, '1/2', '1/2'), (9, '0', '0'), (8, '3/2', '3/2'), (5, '-99/100', '1/2')]:
            all_w = values(run_w('-n', n, '-a', a, '-b', b, '-d', 20, '-w')[4])
            m = n // 2 if a == b else n
            for k in range(m):
                with self.subTest(n=n, a=a, b=b, k=k):
                    rc, _, _, _, weights, _, status = run_w('-n', n, '-a', a, '-b', b, '-d', 20, '-w', '-k', k)
                    self.assertEqual(rc, 0, status)
                    self.assertEqual(values(weights), [all_w[k]])
```

In `class Behaviour`, insert after `test_endpoint_without_cancellation`, separated by one blank line:

```python
    def test_node_values_unchanged_by_w(self):
        for args in [('-n', 12, '-a', '7/3', '-b', '-1/4', '-d', 30), ('-n', 9, '-a', '3/2', '-d', 30),
                     ('-n', 40, '-a', '1/2', '-b', '-1/3', '-d', 20, '-k', 7), ('-n', 30, '-d', 25, '-k', 3)]:
            with self.subTest(args=args):
                rc0, so0, _ = run(*args)
                rc1, so1, _ = run(*args, '-w')
                r0, _, s0 = parse(so0)
                r1, _, s1 = parse(so1)
                self.assertEqual((rc0, s0), (rc1, s1))
                self.assertEqual([r[:2] for r in r0], [r[:2] for r in r1][:len(r0)])

    def test_single_root_deficit(self):
        rc, _, se, _, weights, summary, status = run_w('-n', '100', '-a', '100', '-b', '0', '-k', '0', '-d', '10', '-w')
        self.assertEqual((rc, status), (0, 'ISOLATED_BY_STURM'))
        self.assertIn('recomputed with up to', se)
        self.assertEqual(weights[0][1], '9.828077664e-61')

    def test_single_root_near_minus_one(self):
        args = ('-n', '5', '-a', '-0.' + '9' * 30, '-b', '0', '-d', '10', '-w')
        self.assertEqual(values(run_w(*args)[4])[0], '1.000000000e+30')
        rc, _, _, _, weights, _, status = run_w(*args, '-k', '0')
        self.assertEqual((rc, status, values(weights)), (0, 'ISOLATED_BY_STURM', ['1.000000000e+30']))

    def test_undecided_single_root_weight(self):
        # a small fixed -B: the zero is certified and its index proven, but the weight has no enclosure
        for k, B, why in [(0, '5', 'no gap to the other zeros proven'),
                          (7, '7', 'rho/delta >= 1/||v||: the eigenvector bound is void')]:
            with self.subTest(k=k):
                rc, so, se, _, weights, summary, status = run_w('-n', '8', '-a', '1/2', '-b', '1/3', '-k', k, '-d', '1', '-B', B, '-w')
                self.assertEqual((rc, status, weights), (1, 'WEIGHTS_NOT_CERTIFIED', [(k, 'undecided', None)]))
                self.assertIn('weight[%d]: no enclosure (%s)\n' % (k, why), se)
                self.assertEqual((summary['weights'], summary['max_weight_relradius<']), ('1', 'inf'))
```

(`test_undecided_single_root_weight` covers the output of a weight without an enclosure: the `weight[k] = undecided` line, the stderr reason, and `max_weight_relradius<=inf` with `weights=1`.)

- [ ] **Step 2: Run them to see them fail**

Run: `python -m unittest tests.test_weights -v`
Expected: the new tests fail. With `-k`, every weight is `undecided` with the reason "no gap to the other zeros proven", and the status is WEIGHTS_NOT_CERTIFIED. Two tests fail only partly: `test_node_values_unchanged_by_w` in its two `-k` subtests, and `test_undecided_single_root_weight` at least in its k = 7 subtest, whose reason differs.

- [ ] **Step 3: Newton coefficient precision and the extra step**

In `struct Newton`, replace

```cpp
    Newton(const Coeffs& co, mpfr_prec_t T_) : n(co.n), T(T_), fournu(new mpfr_t[co.n + 1]) {
```

with

```cpp
    // the coefficients are rounded to max(T, Tc): Tc is the precision of a later step (-w -k), T the iteration's
    Newton(const Coeffs& co, mpfr_prec_t T_, mpfr_prec_t Tc = 0) : n(co.n), T(T_), fournu(new mpfr_t[co.n + 1]) {
```

replace `            mpfr_init2(fournu[i], T);` with `            mpfr_init2(fournu[i], std::max(T, Tc));`, and replace `                mpfr_init2(twoa[i], T);` with `                mpfr_init2(twoa[i], std::max(T, Tc));`.

Insert before the line `// ---------------------------------------------------------------- certificate (Algorithm 3)`:

```cpp
// one Newton step on x at precision P (-w -k), with N's coefficients rounded to at least P; raises x to precision P
static int extra_step(Newton& N, mpfr_t x, mpfr_prec_t P) {
    if (mpfr_get_prec(x) < P) mpfr_prec_round(x, P, MPFR_RNDN);
    mpfr_t c; mpfr_init2(c, P);
    N.step(x, c); mpfr_sub(x, x, c, MPFR_RNDN); mpfr_clear(c);
    return 1;
}

```

- [ ] **Step 4: Neighbour estimates from the start values**

In `struct StartValues`, insert before the line `    // number of eigenvalues above s; with corr: the Newton correction Q_n(s)/Q_n'(s) (NaN if not finite)`:

```cpp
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

```

(The seeds only guide the search; a wrong seed costs time, never correctness.)

- [ ] **Step 5: The gap and the eigenvector bound**

Insert before the line `// x > 0 rounded half away from zero to d significant digits: m 10^(e-d+1), 10^(d-1) <= m < 10^d.  e = floor(log10 x) is`:

```cpp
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
// wrong count halves that side (at most 4 times), an undecided one doubles the precision (at most twice).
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

```

(`sturm_prec` and `sturm_counts` already exist; this code uses them unchanged.)

- [ ] **Step 6: The candidate's extra step and the gap seeds**

In `run()`, replace

```cpp
    {
        Newton N(co, T);
        for (size_t j = 0; j < cnt; j++) { mpfr_set_prec(roots[j].x, T); steps[j] = N.candidate(idx[j], alpha, beta, cheb, sv.get(), roots[j].x); }
    }
    sv.reset();
```

with

```cpp
    {
        Newton N(co, T, want_w && k >= 0 ? std::max<mpfr_prec_t>(T, (mpfr_prec_t)B) : 0);
        for (size_t j = 0; j < cnt; j++) { mpfr_set_prec(roots[j].x, T); steps[j] = N.candidate(idx[j], alpha, beta, cheb, sv.get(), roots[j].x); }
        if (want_w && k >= 0) steps[0] += extra_step(N, roots[0].x, std::max<mpfr_prec_t>(T, (mpfr_prec_t)B));
    }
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
    sv.reset();
```

- [ ] **Step 7: Prove the gap and the index in `assess()`**

Replace

```cpp
    std::vector<size_t> bad;
    auto assess = [&]() {
```

with

```cpp
    std::vector<size_t> bad;
    // -w -k: a gap kdelta to the other eigenvalues; (kiv_lo, kiv_hi] (finite ends: kiv_dn, kiv_up) holds only lambda_k
    bool kgap = false, kiv = false, kiv_up = false, kiv_dn = false;
    mpq_t kdelta, kiv_lo, kiv_hi, ksu, ksd; mpq_inits(kdelta, kiv_lo, kiv_hi, ksu, ksd, NULL);
    auto assess = [&]() {
```

Then, inside `assess`, replace

```cpp
            index_ok = false;
            if (bruns) {                                                               // a = 0: Bruns isolation
                mpq_t lo, hi; mpq_inits(lo, hi, NULL); bruns_bounds(n, k, mpfr_get_prec(roots[0].x) + 64, lo, hi);
                mpq_sub(x, roots[0].c, roots[0].rho); mpq_add(y, roots[0].c, roots[0].rho);
                if (mpq_cmp(x, lo) > 0 && mpq_cmp(y, hi) < 0) { index_ok = true; index_how = "ISOLATED_BY_BRUNS"; }
                mpq_clears(lo, hi, NULL);
            }
```

with

```cpp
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
                        else { mpq_set_ui(x, 63, 64); mpq_mul(ksd, ksd, x); }          // not the structural zero pivot at 0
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
```

(The existing next line, `if (!index_ok && sturm_isolates(...))`, stays as the fallback. It proves the index when the gap counts fail, so the weight is then undecided but the zero is still certified.)

- [ ] **Step 8: The extra step in the existing ladder**

Replace

```cpp
            Newton N(co, Tused);
            for (size_t j : bad) {
                mpfr_prec_round(roots[j].x, Tused, MPFR_RNDN); steps[j] += N.refine(roots[j].x);
```

with

```cpp
            Newton N(co, Tused, want_w && k >= 0 ? std::max<mpfr_prec_t>(Tused, (mpfr_prec_t)Bused) : 0);
            for (size_t j : bad) {
                mpfr_prec_round(roots[j].x, Tused, MPFR_RNDN); steps[j] += N.refine(roots[j].x);
                if (want_w && k >= 0) steps[j] += extra_step(N, roots[j].x, std::max<mpfr_prec_t>(Tused, (mpfr_prec_t)Bused));
```

- [ ] **Step 9: The `-k` weight and its deficit raise**

In the weights stage, replace

```cpp
                raise(target);
                all = complete && weight_pass(pw0 + (64L << r));
            }
        }
        t_cert += secs(t3);
```

with

```cpp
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
```

Replace the cleanup line

```cpp
    mpq_clears(x, y, rad, rmax, Lp, Lm, NULL); mpfr_clears(rf, rel, relmax, (mpfr_ptr)0);
```

with

```cpp
    mpq_clears(x, y, rad, rmax, Lp, Lm, seed_up, seed_dn, kdelta, kiv_lo, kiv_hi, ksu, ksd, NULL); mpfr_clears(rf, rel, relmax, (mpfr_ptr)0);
```

- [ ] **Step 10: Build and run the weight tests**

```bash
export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/ninja/win/x64:$PATH"
cmake --build cmake-build-release && python -m unittest tests.test_weights -v
```

Expected: all 25 tests pass. Then:

```bash
./cmake-build-release/JacobiRoots.exe -n 4 -a 1/2 -b -1/3 -d 8 -w -k 2
```

Expected stdout, up to the timings:

```
root[2] = -0.46429880  radius <= 8.25e-10
weight[2] = 9.0187083e-01  radius <= 1.48e-09
n=4 a=1/2 b=-1/3 digits=8 bits=123 B=123 roots=1 max_newton_steps=2 max_radius<=8.25e-10 newton=0.00s certificate=0.00s weights=1 max_weight_relradius<=1.64e-09 ISOLATED_BY_STURM
```

- [ ] **Step 11: Run the full suite**

Run: `python -m unittest discover -s tests -t .`
Expected: `OK`. Without `-w`, `-k` runs are unchanged: every new branch is guarded by `want_w`, and the Newton object gets `Tc = 0`.

- [ ] **Step 12: Commit**

```bash
git add main.cpp tests/test_weights.py
git commit -m "Certify the -k weight with an eigenvector bound and a Sturm gap" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---
### Task 8: Golden records for `-w`

Four `-w` records pin the exact output:
- Legendre n = 5 with the `-o` file;
- a general `-k` run with the `-o` file;
- a WEIGHTS_NOT_CERTIFIED run with `-q`;
- an index failure.

They live in `WEIGHT_CASES`, separate from the 18 baseline `CASES`. `record()` takes an explicit flag for the `-o` file.

**Files:**
- Modify: `tests/make_golden.py`, `tests/test_weights.py`
- Create (generated): `tests/golden/weights_legendre_n5_d10.txt`, `tests/golden/weights_general_n4_k2_d8.txt`, `tests/golden/weights_not_certified_n50.txt`, `tests/golden/weights_index_failure_n4.txt`

- [ ] **Step 1: Write the failing test**

In `tests/test_weights.py`, after the line

```python
from tests.jacobi_check import check_output, check_weight, check_moments, full_rule
```

add

```python
from tests.make_golden import GOLDEN, WEIGHT_CASES, record
```

and in `class Behaviour`, after `test_single_root_near_minus_one`, separated by one blank line:

```python
    def test_golden_outputs(self):
        for name, args, with_file in WEIGHT_CASES:
            with self.subTest(case=name):
                expected = (GOLDEN / (name + '.txt')).read_text(encoding='utf-8')
                self.assertEqual(record(name, args, with_file), expected)
```

- [ ] **Step 2: Run it to see it fail**

Run: `python -m unittest tests.test_weights -v`
Expected: `ERROR: test_weights (unittest.loader._FailedTest.test_weights)` with `ImportError: cannot import name 'WEIGHT_CASES' from 'tests.make_golden'`.

- [ ] **Step 3: Add the cases to `make_golden.py`**

In `tests/make_golden.py`, replace

```python
def record(name, args):
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / 'roots.txt'
        rc, so, se = run(*args, '-o', str(out)) if name == 'legendre_n10_d30' else run(*args)
```

with

```python
# -w runs (name, arguments, with the -o file): checked by tests/test_weights.py, not by the baseline comparison
WEIGHT_CASES = [
    ('weights_legendre_n5_d10', ['-n', '5', '-d', '10', '-w'], True),
    ('weights_general_n4_k2_d8', ['-n', '4', '-a', '1/2', '-b', '-1/3', '-d', '8', '-w', '-k', '2'], True),
    ('weights_not_certified_n50', ['-n', '50', '-d', '30', '-B', '115', '-w', '-q'], False),
    ('weights_index_failure_n4', ['-n', '4', '-d', '5', '-k', '0', '-B', '1', '-w'], False),
]


def record(name, args, with_file=None):
    """The normalized record of one run; with_file adds the -o file (default: only for legendre_n10_d30)."""
    if with_file is None:
        with_file = name == 'legendre_n10_d30'
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / 'roots.txt'
        rc, so, se = run(*args, '-o', str(out)) if with_file else run(*args)
```

and at the end of the `__main__` block, after

```python
    for name, args in CASES + UNPROVEN_INDEX_CASES:
        (GOLDEN / (name + '.txt')).write_text(record(name, args), encoding='utf-8', newline='\n')
        print('wrote', name)
```

add

```python
    for name, args, with_file in WEIGHT_CASES:
        (GOLDEN / (name + '.txt')).write_text(record(name, args, with_file), encoding='utf-8', newline='\n')
        print('wrote', name)
```

- [ ] **Step 4: Run the test again**

Run: `python -m unittest tests.test_weights.Behaviour.test_golden_outputs -v`
Expected: `ERROR` in all four subtests with `FileNotFoundError` (the records do not exist yet).

- [ ] **Step 5: Generate the records and inspect them**

```bash
python -m tests.make_golden
git diff --exit-code --stat tests/golden && echo "baseline records unchanged"
```

`make_golden` rewrites every record, the 20 existing ones included, with LF line endings. Expected: no diff, then `baseline records unchanged`. Git compares content after line-ending normalization, so the existing records must be identical. If any existing record differs, stop: output without `-w` has changed, which is a bug. Restore it (next command) and fix the code; never keep a regenerated baseline record.

Restore the existing records' line endings and check what is left:

```bash
git checkout -- $(git ls-files tests/golden)
git status --short tests/golden
```

Expected: exactly the four new files, as `??`.

Compare the new files with the expected contents below. Timings are normalized to `Ts`.

`tests/golden/weights_legendre_n5_d10.txt`:

```
rc=0
--- stdout ---
root[0] = 0.9061798459  radius <= 3.87e-11
weight[0] = 2.369268851e-01  radius <= 4.39e-11
root[1] = 0.5384693101  radius <= 5.69e-12
weight[1] = 4.786286705e-01  radius <= 6.34e-13
root[2] = 0.0000000000  radius <= 0.00e+00
weight[2] = 5.688888889e-01  radius <= 1.12e-11
n=5 a=0 digits=10 bits=72 B=136 roots=3 max_newton_steps=2 max_radius<=3.87e-11 newton=Ts certificate=Ts weights=3 max_weight_relradius<=1.85e-10 COMPLETE_ENCLOSURE
--- stderr ---
--- file ---
0 0.906179845938664 7.21e-18 2.36926885056189e-01 8.76e-17
1 0.538469310105683 9.11e-17 4.78628670499366e-01 4.69e-16
2 0.000000000000000 0.00e+00 5.68888888888889e-01 1.12e-16
```

`tests/golden/weights_general_n4_k2_d8.txt`:

```
rc=0
--- stdout ---
root[2] = -0.46429880  radius <= 8.25e-10
weight[2] = 9.0187083e-01  radius <= 1.48e-09
n=4 a=1/2 b=-1/3 digits=8 bits=123 B=123 roots=1 max_newton_steps=2 max_radius<=8.25e-10 newton=Ts certificate=Ts weights=1 max_weight_relradius<=1.64e-09 ISOLATED_BY_STURM
--- stderr ---
--- file ---
2 -0.4642987991757 1.63e-14 9.018708314778e-01 2.88e-14
```

`tests/golden/weights_not_certified_n50.txt`:

```
rc=1
--- stdout ---
n=50 a=0 digits=30 bits=144 B=115 roots=25 max_newton_steps=3 max_radius<=4.97e-31 newton=Ts certificate=Ts weights=25 max_weight_relradius<=4.88e-30 WEIGHTS_NOT_CERTIFIED
--- stderr ---
weight[0]: the certified enclosure (relative radius 2.89e-30) does not fix significant digit 30
weight[1]: the certified enclosure (relative radius 1.83e-30) does not fix significant digit 30
weight[2]: the certified enclosure (relative radius 9.95e-31) does not fix significant digit 30
weight[19]: the certified enclosure (relative radius 4.56e-32) does not fix significant digit 30
```

`tests/golden/weights_index_failure_n4.txt`:

```
rc=1
--- stdout ---
root[0] = 0.50000  radius <= 8.34e-01
n=4 a=0 digits=5 bits=49 B=1 roots=1 max_newton_steps=2 max_radius<=8.34e-01 newton=Ts certificate=Ts weights=0 max_weight_relradius<=inf BRUNS_AND_STURM_FAILED
--- stderr ---
index not proven: neither Bruns' bounds nor Sturm counts isolate the enclosure of root[0]
the printed interval contains a zero of P_n, but not necessarily the zero with index 0
weights not computed: the root indices are not proven
root[0]: the certified enclosure (radius 8.34e-01 about its exact center) does not fix decimal 5
```

If a record differs, find the cause in the code (Tasks 3–7) before going on. Do not edit a record by hand.

- [ ] **Step 6: Run the weight tests and the full suite**

Run: `python -m unittest tests.test_weights -v` and then `python -m unittest discover -s tests -t .`
Expected: `OK` (26 tests in `tests.test_weights`).

- [ ] **Step 7: Commit**

```bash
git add tests/make_golden.py tests/test_weights.py tests/golden/weights_legendre_n5_d10.txt tests/golden/weights_general_n4_k2_d8.txt tests/golden/weights_not_certified_n50.txt tests/golden/weights_index_failure_n4.txt
git commit -m "Add golden records for -w" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 9: Weights in the adversarial verifier

`tests/verify_adversarial.py` promises independence from the recurrence: it uses its own explicit-sum P_n. So its weight checks use their own code and do not import `jacobi_check`:
- the printed format;
- Szegő's form at both ends of a refined bracket on which w is provably monotone, where μ₀ is known exactly here;
- the normalized moments of the full rule.

**Files:**
- Modify: `tests/verify_adversarial.py`
- Test: `tests/test_verification.py`

- [ ] **Step 1: Write the failing test**

In `tests/test_verification.py`, insert before the line `    def test_rounding_to_zero_has_open_tie_endpoints(self):`:

```python
    def test_weights_of_legendre_n3(self):
        verifier = JacobiVerifier(3, F(0), F(0))
        roots = [(0, '0.7745966692', '5e-11'), (1, '0.0000000000', '0'), (2, '-0.7745966692', '5e-11')]
        weights = [(0, '5.555555556e-01', '5e-11'), (1, '8.888888889e-01', '5e-11'), (2, '5.555555556e-01', '5e-11')]
        self.assertEqual(verifier.check_weights(roots, weights, 10, F(0), F(0)), ([], 3))
        rounded, contains = 'weight %d: not correctly rounded', 'weight %d: the radius does not contain the weight'
        for name, rows, bad, expected in (                # each mutation trips one check; only the moments see a node
                ('wrong digit', roots, [weights[0], (1, '8.888888888e-01', '5e-11'), weights[2]],
                 [rounded % 1, contains % 1]),
                ('wrong digit, covering radius', roots, [weights[0], (1, '8.888888888e-01', '2e-10'), weights[2]],
                 [rounded % 1]),
                ('small radius', roots, [(0, '5.555555556e-01', '1e-12')] + weights[1:], [contains % 0]),
                ('wrong width', roots, [(0, '5.55555556e-01', '5e-11')] + weights[1:],
                 ['weight 0: not 10 significant digits']),
                ('misplaced node', roots[:2] + [(2, '-0.7745976692', '5e-11')], weights,
                 ['normalized moment %d outside the rule interval' % j for j in range(1, 6)])):
            with self.subTest(mutation=name):
                self.assertEqual(verifier.check_weights(rows, bad, 10, F(0), F(0))[0], expected)
        # (0, 6), n = 2: the weight 4 at the node 1/3 (not dyadic); the bracket's ends straddle its tiny radius
        roots = [(0, '0.8666666667', '3.34e-11'), (1, '0.3333333333', '3.34e-11')]
        weights = [(0, '1.428571429e+01', '4.29e-09'), (1, '4.000000000e+00', '4.64e-21')]
        self.assertEqual(JacobiVerifier(2, F(0), F(6)).check_weights(roots, weights, 10, F(0), F(6)), ([], 2))
        # a = b = -1/2: w is stationary at every zero, so only the middle node (the bracket [0, 0]) is decided
        roots = [(0, '0.86602540', '3.79e-09'), (1, '0.00000000', '0')]
        weights = [(0, '1.0471976e+00', '4.89e-08'), (1, '1.0471976e+00', '4.89e-08')]
        verifier = JacobiVerifier(3, F(-1, 2), F(-1, 2))
        self.assertEqual(verifier.check_weights(roots, weights, 8, F(-1, 2), F(-1, 2)), ([], 1))

```

- [ ] **Step 2: Run it to see it fail**

Run: `python -m unittest tests.test_verification -v`
Expected: `ERROR: test_weights_of_legendre_n3` with `AttributeError: 'JacobiVerifier' object has no attribute 'check_weights'`.

- [ ] **Step 3: Implement the weight checks**

In `tests/verify_adversarial.py`, replace `from math import comb, gcd, lcm` with `from math import comb, factorial, gcd, lcm`, and `from tests.harness import exe, parse` with `from tests.harness import exe, parse, parse_weights`.

In `class JacobiVerifier`, after

```python
    def count_at_least(self, x):
        return self.count_above(x) + (self.evaluate(x) == 0)
```

insert (one blank line before, as between methods):

```python

    def derivative(self, x):
        return _evaluate([i * c for i, c in enumerate(self.poly)][1:], F(x))

    def bracket(self, index, width):
        """[lo, hi] holding the zero with this index (0 the largest), narrower than width."""
        lo, hi = F(-1), F(1)
        while hi - lo >= width:
            mid = (lo + hi) / 2
            if self.count_above(mid) > index:
                lo = mid
            elif self.count_at_least(mid) > index:
                return mid, mid
            else:
                hi = mid
        return lo, hi

    def check_weights(self, roots, weights, digits, alpha, beta, cap=4):
        """Weight lines: format, Szego values at both ends of a refined zero bracket (where mu_0 is known here), and for
        full rules the normalized moments j <= 2n - 1.  Returns (failures, weights decided here)."""
        failures, decided = [], 0
        if [w[0] for w in weights] != [r[0] for r in roots]:
            return ['weight lines do not match the root lines'], 0
        ratio, mu = weight_constants(self.n, alpha, beta)
        a, b, n = F(alpha), F(beta), self.n
        prime = JacobiVerifier(n - 1, a + 1, b + 1) if mu is not None and n > 1 else None    # the zeros of P_n'

        def monotone(lo, hi):
            # w = C_n / g with g = (1 - x^2) P_n'^2 and g' = 2 P_n' slope (the ODE).  slope has degree n and one simple
            # zero between consecutive zeros of g (+-1, those of P_n'); for a = b = -1/2 it is x_k: only lo == hi decides.
            slope = lambda x: ((a + b + 1) * x + a - b) * self.derivative(x) - n * (n + a + b + 1) * self.evaluate(x)
            return lo == hi or (-1 < lo and hi < 1 and slope(lo) * slope(hi) > 0 and
                                (prime is None or prime.count_at_least(lo) == prime.count_above(hi)))

        parsed = []
        for index, text, radius_text in weights:
            g = WEIGHT_TEXT.match(text)
            if not g or len(g.group(1) + (g.group(2) or '')) != digits or radius_text is None:
                failures.append('weight %d: not %d significant digits' % (index, digits))
                continue
            m = int(g.group(1) + (g.group(2) or ''))
            e = int(g.group(4)) * (-1 if g.group(3) == '-' else 1)
            value, radius = m * F(10) ** (e - digits + 1), F(radius_text)
            parsed.append((index, value, radius))
            if mu is None:
                continue
            width = F(1, 2 ** (4 * digits + 8))
            for _ in range(cap):
                lo, hi = self.bracket(index, width)
                if monotone(lo, hi):                                      # then the ends enclose the weight
                    ends = [ratio * mm / ((1 - x * x) * self.derivative(x) ** 2) for x in (lo, hi) for mm in mu]
                    v0, v1 = min(ends), max(ends)
                    if len({significant(v, digits) for v in ends}) == 1 and (
                            value - radius <= v0 and v1 <= value + radius or v1 < value - radius or v0 > value + radius):
                        break
                width /= 2 ** (4 * digits)
            else:
                continue                                                  # undecided here: not a failure
            decided += 1
            if {significant(v, digits) for v in ends} != {(m, e)}:
                failures.append('weight %d: not correctly rounded' % index)
            if not value - radius <= v0 <= v1 <= value + radius:
                failures.append('weight %d: the radius does not contain the weight' % index)
        if len(parsed) == self.n and len(roots) == self.n:                # full rule: normalized moments
            et = [F(1)]
            for i in range(1, 2 * self.n):
                et.append(et[-1] * (b + i) / (a + b + 1 + i))
            nodes = [(F(x), F(rx)) for _, x, rx in roots]
            sums = []
            for j in range(2 * self.n):
                lo = hi = F(0)
                for (x, rx), (_, w, rw) in zip(nodes, parsed):
                    cands = [(x - rx) ** j, (x + rx) ** j]
                    pl, ph = (F(0), max(cands)) if j % 2 == 0 and x - rx <= 0 <= x + rx else (min(cands), max(cands))
                    prods = [(w - rw) * pl, (w - rw) * ph, (w + rw) * pl, (w + rw) * ph]
                    lo, hi = lo + min(prods), hi + max(prods)
                sums.append((lo, hi))
            for j in range(2 * self.n):
                exact = sum(comb(j, i) * 2 ** i * (-1) ** (j - i) * et[i] for i in range(j + 1))
                q = [sums[j][0] / sums[0][0], sums[j][0] / sums[0][1], sums[j][1] / sums[0][0], sums[j][1] / sums[0][1]]
                if not min(q) <= exact <= max(q):
                    failures.append('normalized moment %d outside the rule interval' % j)
        return failures, decided
```

Insert before the line `def tie_parameters(digits):`:

```python
# ---- weights (-w): Szego's w = C_n / ((1 - x^2) P_n'(x)^2) on the direct expansion, and normalized moments
PI120 = F('3.14159265358979323846264338327950288419716939937510'
          '58209749445923078164062862089986280348253421170679'
          '82148086513282306647')                               # pi - PI120 in (0, 10^-120)
WEIGHT_TEXT = re.compile(r'(\d)(?:\.(\d+))?e([+-])(\d{2,})\Z')


def _rising(a, k):
    value = F(1)
    for i in range(k):
        value *= a + i
    return value


def weight_constants(n, alpha, beta):
    """(C_n / mu_0, (mu_lo, mu_hi)): mu_0 exact for integer parameters, from PI120 for half-integers whose sum is an
    integer, None otherwise."""
    alpha, beta = F(alpha), F(beta)
    s = alpha + beta
    ratio = _rising(alpha + 1, n) * _rising(beta + 1, n) / (factorial(n) * _rising(s + 2, n - 1))
    if alpha.denominator == 1 and beta.denominator == 1:
        mu = F(2) ** int(s + 1) * factorial(int(alpha)) * factorial(int(beta)) / factorial(int(s + 1))
        return ratio, (mu, mu)
    if alpha.denominator == 2 and beta.denominator == 2:
        half = lambda m: F(factorial(2 * m), 4 ** m * factorial(m))           # Gamma(m + 1/2) / sqrt(pi)
        r = F(2) ** int(s + 1) * half(int(alpha + F(1, 2))) * half(int(beta + F(1, 2))) / factorial(int(s + 1))
        return ratio, (r * PI120, r * (PI120 + F(1, 10 ** 120)))
    return ratio, None


def significant(x, digits):
    """(m, e): x rounded half away from zero to digits significant digits, x ~ m 10^(e - digits + 1)."""
    e = len(str(x.numerator)) - len(str(x.denominator))
    while F(10) ** e > x:
        e -= 1
    while F(10) ** (e + 1) <= x:
        e += 1
    m = (x * F(10) ** (digits - 1 - e) + F(1, 2)).__floor__()
    return (10 ** (digits - 1), e + 1) if m == 10 ** digits else (m, e)


```

In `main()`, after the line

```python
              'reflection': {'checks': 0, 'passed': 0}, 'exact_ties': {'polynomials_checked': 0},
```

add

```python
              'weights': {'runs': 0, 'passed': 0, 'weights_checked': 0, 'weights_decided_here': 0},
```

Insert before the line `    for n in degrees:`:

```python
    def verify_weights(n, a, b, d, k):
        verifier = JacobiVerifier(n, a, b)
        for mode in ('full', 'single'):
            command = [executable['path'], '-n', str(n), '-a', str(a), '-b', str(b), '-d', str(d), '-w']
            if mode == 'single':
                command += ['-k', str(k)]
            try:
                result = subprocess.run(command, capture_output=True, text=True, encoding='utf-8',
                                        errors='replace', timeout=args.timeout)
                code, stdout, stderr = result.returncode, result.stdout, result.stderr
            except (OSError, subprocess.TimeoutExpired) as error:
                code, stdout, stderr = None, '', str(error)
            rows, summary, status = parse(stdout)
            weights = parse_weights(stdout)
            expected_status = 'COMPLETE_ENCLOSURE' if mode == 'full' else 'ISOLATED_BY_STURM'
            issues = [] if code == 0 and status == expected_status else ['expected exit 0 and %s, got %s and %s' % (expected_status, code, status)]
            issues += verifier.check_rows(rows, d, list(range(n)) if mode == 'full' else [k])
            weight_issues, decided = verifier.check_weights(rows, weights, d, a, b)
            issues += weight_issues
            counts = report['weights']
            counts['runs'] += 1
            counts['passed'] += not issues
            counts['weights_checked'] += len(weights)
            counts['weights_decided_here'] += decided
            if issues:
                report['failures'].append({'category': 'weights', 'mode': mode, 'arguments': command[1:], 'exit_code': code,
                                           'status': status, 'issues': issues, 'stdout': stdout, 'stderr': stderr})

```

After the line `                verify_group(n, a, b, d, 0 if d == digits[0] else n // 2, 'grid')` add

```python
                verify_weights(n, a, b, d, 0 if d == digits[0] else n // 2)
```

Replace

```python
        print('%d runs, %d root checks, %d reflection checks; %d failures; report: %s' % (
            len(report['runs']), sum(counts['roots_checked'] for counts in report['counts'].values()),
            report['reflection']['checks'], len(report['failures']), args.output))
```

with

```python
        print('%d runs, %d root checks, %d reflection checks, %d weight runs; %d failures; report: %s' % (
            len(report['runs']), sum(counts['roots_checked'] for counts in report['counts'].values()),
            report['reflection']['checks'], report['weights']['runs'], len(report['failures']), args.output))
```

- [ ] **Step 4: Run the verifier's tests**

Run: `python -m unittest tests.test_verification -v`
Expected: `OK`, including `test_weights_of_legendre_n3`.

- [ ] **Step 5: Run the adversarial verification**

Run: `python -m tests.verify_adversarial --output cmake-build-release/adversarial-weights.json`
Expected: `248 runs, 708 root checks, 62 reflection checks, 112 weight runs; 0 failures; report: cmake-build-release/adversarial-weights.json` (a few seconds).

- [ ] **Step 6: Commit**

```bash
git add tests/verify_adversarial.py tests/test_verification.py
git commit -m "Check -w weights in the adversarial verifier" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 10: Optional Arb comparison

This is a digit-for-digit check against Arb's certified Gauss–Legendre weights (`arb.legendre_p_root(n, k, weight=True)`). It runs only when python-flint imports and is skipped otherwise. It tests behaviour that already exists, so it passes, or is skipped, as soon as it is written. That is expected for an extra oracle.

**Files:**
- Modify: `tests/test_weights.py`

- [ ] **Step 1: Add the test**

In `tests/test_weights.py`, insert before the final `if __name__ == '__main__':`:

```python
try:
    import flint
except ImportError:
    flint = None


@unittest.skipUnless(flint, 'python-flint is not installed (optional Arb comparison)')
class ArbComparison(unittest.TestCase):
    def test_legendre_weights_digit_for_digit(self):
        from tests.jacobi_check import round_sig, parse_weight
        for n, d in [(5, 10), (20, 30), (64, 50)]:
            flint.ctx.prec = int(3.33 * d) + 64
            rc, _, _, _, weights, _, status = run_w('-n', n, '-d', d, '-w')
            self.assertEqual((rc, [w[0] for w in weights]), (0, list(range((n + 1) // 2))), status)
            compared = 0
            for l, text, _ in weights:
                _, w = flint.arb.legendre_p_root(n, l, weight=True)
                mid, rad = w.mid().man_exp(), w.rad().man_exp()
                m = Fraction(int(mid[0])) * Fraction(2) ** int(mid[1])
                r = Fraction(int(rad[0])) * Fraction(2) ** int(rad[1])
                if round_sig(m - r, d) == round_sig(m + r, d):
                    compared += 1
                    with self.subTest(n=n, l=l):
                        self.assertEqual(parse_weight(text, d)[0], round_sig(m - r, d))
            self.assertEqual(compared, len(weights))   # prec leaves Arb's balls about 20 digits tighter than d needs


```

(Two blank lines separate it from `class Behaviour` above and from `if __name__` below. `man_exp()` returns `fmpz` values; convert them with `int()` before building `Fraction`s. The run's exit code, its weight indices and the count of compared weights are asserted, so the test cannot pass without comparing every weight: `prec` leaves Arb's balls tight enough to fix every rounding.)

- [ ] **Step 2: Run it**

Run: `python -m unittest tests.test_weights.ArbComparison -v`
Expected: `skipped 'python-flint is not installed (optional Arb comparison)'`. With python-flint, the result is `ok` instead.

If a Python with python-flint is available, run it there as well. On the development machine that is the venv `C:\Users\rezoc\AppData\Local\Temp\jr-flint`:

```bash
/c/Users/rezoc/AppData/Local/Temp/jr-flint/Scripts/python.exe -m unittest tests.test_weights.ArbComparison -v
```

Expected: `ok`. Do not install packages without asking.

- [ ] **Step 3: Commit**

```bash
git add tests/test_weights.py
git commit -m "Compare Legendre weights with Arb when python-flint is installed" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---
### Task 11: Documentation

**Files:**
- Modify: `main.cpp` (header comment only)
- Modify: `docs/certified-jacobi-roots.md`, `docs/related-work.md`, `docs/verification.md`

These are prose changes; use the Edit tool (the Markdown contains LaTeX backslashes).

- [ ] **Step 1: `main.cpp` header**

After the line

```cpp
// printed interval only contains some zero of P_n, maybe not zero l; stderr then says so.
```

insert

```cpp
// Weights (-w): the Gauss-Jacobi weight of every printed zero, correctly rounded to d significant digits (half away from
// zero) with a radius about the printed value.  All-roots mode: w_k = K / ((1 - x_k^2) prod_{j!=k} (x_k - x_j)^2),
// K = (2n+s+1) mu_0 prod b_i^2, over the certified enclosures of all zeros; -k: an eigenvector (sin theta) bound with a gap
// proven by Sturm counts (Bruns' brackets for Legendre).  mu_0 = 2^(s+1) Gamma(alpha+1) Gamma(beta+1) / Gamma(s+2) in
// closed form for integer and half-integer alpha, beta, otherwise from MPFR's correctly rounded lnGamma (a one-time cost
// of about 3 s at d = 5000, 40 s at d = 10^4).  An undecided weight raises the precision of the zeros (measured deficits,
// then +64, +128, +256 bits); WEIGHTS_NOT_CERTIFIED if it stays undecided.  No weights unless the indices are proven.  With
// alpha = beta and odd n the exact zero 0 is printed too, as root[n/2] with its weight.
```

Replace

```cpp
// Usage:  JacobiRoots -n N [-a P/Q] [-b P/Q] [-d DIGITS] [-B BITS] [-k INDEX] [-q] [-o FILE]
```

with

```cpp
// Usage:  JacobiRoots -n N [-a P/Q] [-b P/Q] [-d DIGITS] [-B BITS] [-k INDEX] [-q] [-w] [-o FILE]
```

and replace

```cpp
// Exit status: 0 certified, 1 not certified, 2 invalid arguments, output error or out of memory.
```

with

```cpp
//   -w  also the quadrature weights (d significant digits)
// Exit status: 0 certified, 1 not certified, 2 invalid arguments, -w weights out of range (mu_0 beyond 2^(+-2^24)),
// output error or out of memory.
```

- [ ] **Step 2: `docs/certified-jacobi-roots.md`**

Replace

```markdown
The optional -o file writes the internal center rounded to $d+5$ decimal places, together with a valid radius about that value. Those extra five places have an error enclosure; the program's correct-rounding check applies to the requested $d$-place output.
```

with

```markdown
The optional -o file writes the internal center rounded to $d+5$ decimal places, together with a valid radius about that value. Those extra five places have an error enclosure; the program's correct-rounding check applies to the requested $d$-place output. With -w each line has two more fields: the weight's enclosure midpoint to $d+5$ significant digits, which are not correctly rounded either, and a radius about that value.
```

In the paragraph beginning `Precision adapts to the certificate.`, replace

```markdown
The implementation permits three such refinement rounds. A user-specified fixed certification scale disables this automatic refinement.
```

with

```markdown
The implementation permits three such refinement rounds. With -w, undecided weights add their own refinements, described under Quadrature weights. A user-specified fixed certification scale disables this automatic refinement.
```

Replace

```markdown
- **DIGITS_NOT_CERTIFIED.** Completeness or the index is proven, so `root[k]` names the root with index $k$, and its radius bounds $|\lambda_k-z|$. Only the rounding of the roots reported on standard error is unproven. Standard error names the first five and counts the rest.
```

with

```markdown
- **DIGITS_NOT_CERTIFIED.** Completeness or the index is proven, so `root[k]` names the root with index $k$, and its radius bounds $|\lambda_k-z|$. Only the rounding of the roots reported on standard error is unproven. Standard error names the first five and counts the rest. With -w the weights are still printed.
- **WEIGHTS_NOT_CERTIFIED** (with -w). The zeros are certified. A weight whose enclosure does not fix $d$ significant digits is printed as its enclosure midpoint, rounded to $d$ significant digits, with a valid radius about that value. A weight without an enclosure (for example in -k mode with a small fixed -B) is printed as `weight[k] = undecided`, with the reason on standard error.
```

The new bullet makes the index-failure bullet the third one, so in the paragraph after the list replace `In the second case, standard error says so.` with `When the index is not proven, standard error says so.`

Insert before the paragraph beginning `Each Newton pass and each residual certificate takes $O(n)$ arithmetic operations for one root.`:

````markdown
## Quadrature weights

With -w the program also certifies the Gauss–Jacobi weight of every zero it prints. If $u_k$ is a unit eigenvector of $J_n$ for $\lambda_k$ and $s=\alpha+\beta$, the Golub–Welsch formula gives

$$
w_k=\mu_0\thinspace(u_k)_0^2,
\qquad
\mu_0=\int_{-1}^1(1-x)^\alpha(1+x)^\beta\thinspace dx=\frac{2^{s+1}\Gamma(\alpha+1)\Gamma(\beta+1)}{\Gamma(s+2)}.
$$

Each weight is printed correctly rounded to $d$ significant digits, again half away from zero, in scientific notation. Its radius is absolute and refers to the printed value; the summary's `max_weight_relradius` is the largest ratio of a printed radius to the lower end of its weight's enclosure, which bounds the relative error. It is `inf` when a weight is printed as `undecided`, and when the root indices are not proven, so that no weights are computed. For Gauss–Legendre with $n=5$ and $d=10$:

    root[0] = 0.9061798459  radius <= 3.87e-11
    weight[0] = 2.369268851e-01  radius <= 4.39e-11

In the symmetric case the output keeps listing the positive zeros only; their mirror images have equal weights. A quadrature rule also needs the zero $0$ when $n$ is odd, so with -w that zero and its weight are printed as well, under the index $\lfloor n/2\rfloor$. It cannot be selected with -k.

**All roots: the product formula.** Once completeness is proven, every zero has a certified enclosure, and the weights follow from the classical formula

$$
w_k=\frac{K}{(1-x_k^2)\prod_{j\ne k}(x_k-x_j)^2},
\qquad
K=(2n+s+1)\thinspace\mu_0\prod_{i=1}^{n}b_i^2.
$$

Here $\mu_0\prod_{i=1}^nb_i^2$ is the squared norm $h_n$ of the monic $q_n$, and $(2n+s+1)h_n$ equals Szegő's constant $C_n$ divided by the square of the leading coefficient of $P_n^{(\alpha,\beta)}$. With $q_n'(x_k)=\prod_{j\ne k}(x_k-x_j)$ this is the classical $w_k=C_n/((1-x_k^2)P_n'(x_k)^2)$. The factor $b_n^2$ lies outside $J_n$ but comes from the same closed form. In the symmetric case the other zeros are the positive enclosures, their mirror images, and the exact $0$ for odd $n$.

Every factor is enclosed from the certified intervals with outward rounding. A difference $c_k-c_j$ of two centers, and each $1\mp c_k$, is formed exactly from the dyadic centers before anything is rounded; rounding the interval ends first would destroy $1-x_0$ when it is tiny. The factor $1-x_k^2$ is enclosed as $(1-x_k)(1+x_k)$. Because $\sum_j1/(1-x_j)=P_n'(1)/P_n(1)=n(n+s+1)/(2(\alpha+1))$ has positive terms,

$$
1-x_0\ \ge\ \frac{2(\alpha+1)}{n(n+s+1)},
\qquad
1+x_{n-1}\ \ge\ \frac{2(\beta+1)}{n(n+s+1)},
$$

which bounds the extreme factors from below even when their enclosures reach $\pm1$.

**The integral $\mu_0$.** When $2\alpha$ and $2\beta$ are integers, at most $2^{16}$, $\mu_0$ has a closed form, because $\Gamma(j)=(j-1)!$ and $\Gamma(j+\tfrac12)=(2j)!\sqrt\pi/(4^jj!)$: a rational number for two integers, a rational multiple of $\pi$ for two half-integers, and a rational multiple of $\sqrt2$ for one of each. This covers Legendre, Chebyshev and Gegenbauer weights with integer or half-integer $\lambda$. Otherwise the program evaluates $\ln\mu_0=(s+1)\ln2+\ln\Gamma(\alpha+1)+\ln\Gamma(\beta+1)-\ln\Gamma(s+2)$ with MPFR, whose `lngamma` is correctly rounded in every direction. Each rational argument is enclosed in a tiny interval. $\ln\Gamma$ decreases up to $x_0\approx1.4616$ and increases after it, which gives the bounds; an interval across $x_0$ lies in $[1,2]$, where $|\psi|<0.58$ bounds the variation. For large parameters the $\ln\Gamma$ terms nearly cancel, so the working precision includes their size. With -w the program widens MPFR's exponent range to its maximum. Weights are decided on exact rationals, so $\mu_0$, $K$ and every weight are kept within $2^{\pm2^{24}}$: beyond that, $\mu_0$ or $K$ is refused with exit code 2 and a weight is left undecided. MPFR's lnGamma prepares a table of Bernoulli numbers on first use. Its cost grows steeply with the precision: about 0.4 s at $d=2500$, 3 s at $d=5000$ and 40 s at $d=10^4$, spent before the timers start. The closed forms take milliseconds.

**One root: an eigenvector bound.** With -k the other zeros are unknown, so the program bounds $(u_k)_0$ through the certificate's vector $v$, which has $v_0=1$. Write $\hat v=v/\Vert v\Vert$ and $\hat v=\sum_j\gamma_ju_j$. If no other eigenvalue lies within $\delta$ of the center $c$, then

$$
\delta^2\sum_{j\ne k}\gamma_j^2
\le\sum_j\gamma_j^2(\lambda_j-c)^2
=\Vert(J_n-c)\hat v\Vert_2^2\le\rho^2.
$$

So $\sum_{j\ne k}\gamma_j^2\le\sigma^2$ with $\sigma=\rho/\delta$. Since $1/\Vert v\Vert=\hat v_0=\gamma_k(u_k)_0+\sum_{j\ne k}\gamma_j(u_j)_0$ and the last sum is at most $\sigma$ in absolute value,

$$
|(u_k)_0|\in\left[\frac{1}{\Vert v\Vert}-\sigma,\ \frac{1/\Vert v\Vert+\sigma}{\sqrt{1-\sigma^2}}\right],
$$

valid when $\sigma<1/\Vert v\Vert$; otherwise the weight is left undecided. The gap comes from two Sturm counts: $N(c+g)=k$ and $N(c-g)=k+1$ leave exactly one eigenvalue in $(c-g,c+g]$, so $\delta\ge g$. With $g\ge4\rho$ the certified enclosure lies inside that interval, so the same two counts also prove the index; after a precision raise the interval is reused while the new enclosure stays inside it. For Legendre polynomials Bruns' brackets give $\delta$ directly. Before the certificate, the program takes one Newton step at the certificate's precision $B$ with coefficients rounded to $B$ bits, because the weight's precision is limited by the candidate's.

**Precision.** To first order, the relative error of $w_k$ in all-roots mode is at most $2\rho_kS_k+2\sum_{j\ne k}\rho_j/|x_k-x_j|$, with $S_j=\sum_{i\ne j}1/|x_j-x_i|+2|x_j|/(1-x_j^2)$. If every zero satisfies $\rho_j\le\varepsilon/(4nS_j)$, every weight's relative error is at most $\varepsilon/2$. This model only chooses the precision; correctness comes from the outward-rounded products. When a weight is undecided, each zero is raised by its measured deficit (using the endpoint bounds above when its enclosure reaches $\pm1$), then by the ladder of 64, 128 and 256 bits. In -k mode the bound costs about $\log_2(\Vert v\Vert/\delta)$ bits, which is large for tiny endpoint weights, so the deficit is measured from the first certificate and the precision raised once. A fixed -B disables these refinements.

**Rounding and ties.** A weight is decided when both ends of its enclosure round to the same $d$-digit decimal, with a carry into the next power of ten counted as the same value. If neither $\alpha$ nor $\beta$ is an integer, $\mu_0$ is transcendental while $(u_k)_0^2$ is algebraic, so no weight can lie exactly on a rounding midpoint. Such ties are possible only if at least one parameter is an integer; they are left undecided.

**Statuses.** With -w, a run whose zeros are certified but some weight is undecided reports WEIGHTS_NOT_CERTIFIED and exits with code 1, naming up to five undecided weights on standard error. DIGITS_NOT_CERTIFIED takes precedence and still prints the weights. If the root indices are not proven, no weights are computed, and standard error says so.

## Cost and guarantees

````

(The new section ends with the heading `## Cost and guarantees` and a blank line; the existing `Each Newton pass …` paragraph follows it.)

- [ ] **Step 3: `docs/related-work.md`**

Make these eight edits.

1. Replace

```markdown
| Weights | No | Legendre only, certified | No | Yes |
```

with

```markdown
| Weights | With `-w`: certified, correctly rounded to $d$ significant digits | Legendre only, certified | No | Yes |
```

2. Replace `It also returns certified weights. It prints only faithful digits.` with `Both programs return certified weights; JacobiRoots (with `-w`) rounds them correctly. Arb prints only faithful digits.`

3. Replace

```markdown
JacobiRoots packages this for arbitrary rational parameters ([Other related work](#other-related-work)).
```

with

```markdown
JacobiRoots packages this for arbitrary rational parameters ([Other related work](#other-related-work)). With `-w` it extends to the Gauss–Jacobi weights, correctly rounded to $d$ significant digits. Two earlier works also enclose Gauss weights rigorously: Storck (1993), whose treatment of Jacobi weights could not be checked, and Cadiot, Jaquette, Lessard and Takayasu, whose computations use integer exponents only.
```

4. Replace the line `  - There are no weights.` with

```markdown
  - Weights (`-w`) cost $O(n^2)$ like the zeros in all-roots mode. In `-k` mode, tiny endpoint weights need about $\log_2(\Vert v\Vert/\delta)$ extra bits. Unless $\alpha$ and $\beta$ are integers or half-integers, the integral $\mu_0$ comes from MPFR's lnGamma, a one-time cost of about 3 s at $d=5000$ and 40 s at $d=10^4$. Each weight is decided on an exact rational about $|\log_2 w|$ bits long, so huge parameters cost time per weight: about 0.13 s at $\alpha=10^7$, $\beta=0$ ($|\log_2 w|\approx10^7$), against 0.01 s at $\alpha=10^6$.
```

5. Replace

```markdown
- **Certified weights.** Arb certifies Gauss–Legendre weights; JacobiRoots computes no weights at all ([directions](#directions-suggested-by-the-comparison)).
```

with

```markdown
- **Certified weights.** Arb certifies Gauss–Legendre weights. JacobiRoots now certifies Gauss–Jacobi weights with `-w` ([method](certified-jacobi-roots.md#quadrature-weights)). Its single-root bound pays about $\log_2(\Vert v\Vert/\delta)$ extra bits for tiny endpoint weights, which Arb's Legendre evaluation avoids.
```

6. Replace `It also gives no weights. In exchange, JacobiRoots proves its values correctly rounded to 16 decimal places.` with `In exchange, JacobiRoots proves its values correctly rounded to 16 decimal places, and with `-w` also certifies the weights.`

7. Replace the whole Directions item 3, from `3. **Certified weights.** The certificate already builds` through the line `   Arb provides certified Gauss–Legendre weights and GST provide Gauss–Jacobi weights; JacobiRoots provides none.` (five lines including the blank one), with

```markdown
3. **Certified weights.** Implemented after this comparison as `-w`: the classical product formula over the certified enclosures in all-roots mode, and an eigenvector (sin θ) bound with a Sturm-proved gap in `-k` mode ([method](certified-jacobi-roots.md#quadrature-weights)).
```

8. After the line `- **GST.** They are fast, but their guarantee is convergence in exact arithmetic on the iterative path.`, insert a blank line and

```markdown
For the weights, Storck (1993) and Cadiot, Jaquette, Lessard and Takayasu (integer exponents only) also produce rigorous enclosures; no tool was found that rounds Gauss–Jacobi weights correctly for general rational parameters.
```

(so a blank line separates it from the list above and from `## Directions suggested by the comparison` below).

Check: `grep -n "no weights\|provides none" docs/related-work.md` prints nothing.

- [ ] **Step 4: `docs/verification.md`**

Insert before the paragraph beginning `Goldens ignore elapsed time.`:

```markdown
`tests/test_weights.py` covers the weights (`-w`): known values, the output format, statuses, the
precision refinements, and two independent oracles from `tests/jacobi_check.py`. Szegő's classical
weight formula is evaluated exactly at both ends of a Sturm-refined zero bracket where the integral
`mu_0` is exact (integer parameters) or a rational multiple of pi (half-integers with an integer sum),
and the rule's moments are checked for degrees up to `2n - 1`. Its optional `ArbComparison` test
compares Gauss–Legendre weights digit for digit with Arb's certified weights; it runs only when
python-flint is installed (`pip install python-flint`) and is skipped otherwise. Its four golden
records (`tests/golden/weights_*.txt`) are written by `tests/make_golden.py` with the others but are
checked only by `tests/test_weights.py`.

```

Insert before the paragraph beginning `The JSON report records the executable hash,`:

```markdown
With `-w` it also checks the weights of every regular grid case in both modes: the printed
format, Szegő's formula on its own expanded polynomial where `mu_0` is known exactly, and the
normalized moments of the full rule for every parameter pair.

```

- [ ] **Step 5: Build (header comment only) and run the full suite**

```bash
export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/ninja/win/x64:$PATH"
cmake --build cmake-build-release && python -m unittest discover -s tests -t .
```

Expected: `OK (skipped=1)`; the skip is `ArbComparison` when python-flint is absent.

- [ ] **Step 6: Commit**

```bash
git add main.cpp docs/certified-jacobi-roots.md docs/related-work.md docs/verification.md
git commit -m "Document certified Gauss-Jacobi weights (-w)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 12: Final verification

**Files:** none changed.

- [ ] **Step 1: Clean build and the full suite**

```bash
export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/ninja/win/x64:$PATH"
cmake --build cmake-build-release --clean-first 2>&1 | tail -3 && python -m unittest discover -s tests -t . -v 2>&1 | tail -4
```

Expected:
- the build prints no warnings;
- `OK (skipped=1)`, the one skip being `ArbComparison` when python-flint is absent;
- the test count is the Task 0 count plus 34: 1 in `test_harness`, 5 in `test_checker`, 27 in `test_weights` and 1 in `test_verification`.

- [ ] **Step 2: Adversarial verification**

Run: `python -m tests.verify_adversarial --output cmake-build-release/adversarial-weights.json`
Expected: `248 runs, 708 root checks, 62 reflection checks, 112 weight runs; 0 failures; ...`

- [ ] **Step 3: Unchanged output without `-w`**

Run: `python -m unittest tests.test_symmetric tests.test_general tests.test_uncertified tests.test_cli -v 2>&1 | tail -3`
Expected: `OK`. These compare the baseline golden records byte for byte.

Then confirm `git status --short tests/golden` prints nothing.

- [ ] **Step 4: Cost spot check**

```bash
for args in "-n 1000 -a 1/3 -b -1/4 -d 100" "-n 2000 -d 30" "-n 2000 -a 100 -b 0 -k 0 -d 50"; do
  echo "== $args"
  time ./cmake-build-release/JacobiRoots.exe $args -q > /dev/null
  time ./cmake-build-release/JacobiRoots.exe $args -q -w > /dev/null
done
```

Expected (`real` times): all-roots `-w` costs about 1.1–1.2× the plain run. The tiny-endpoint `-k 0` case costs up to about 2×, from the deficit raise (both of its runs take well under a second).

- [ ] **Step 5: Review the branch**

Run: `git log --oneline general-jacobi..HEAD`
Expected: the commits of Tasks 1–11, in order. Hand over to superpowers:finishing-a-development-branch. Do not push or merge without the user's go-ahead.

---

## Addendum: final review (Tasks 13–14)

A final whole-branch review (five lenses, adversarial verification) found no false certificate in the shipped code, but one Important test gap (the `-k` weight enclosure was invisible to every test) and a set of minor test, robustness and documentation issues: statements in the docs, the `main.cpp` header and the design spec that were false, misleading, unhedged or incomplete.
Task 13, commit `4369293`, fixed the code and tests: tests for the enclosed `-k` weight, status precedence in `-k` mode, `-q` diagnostics, refusal after the `-o` checks, the usage line, the diagnostics cap, the two-sided exponent cap and a slow refusal; the sum-rule oracle in `check_moments`; each lnΓ term of μ₀ at its own precision; the verifier's `significant()` without the 4300-digit `str()` limit; a `-w` golden record without `-q`.
Task 14, the commit after it ("Final review: correct and hedge the -w documentation and spec"), corrected and hedged `docs/certified-jacobi-roots.md`, `docs/related-work.md`, `docs/verification.md`, the `main.cpp` header and usage comments (no code) and the design spec, with fresh measurements of the lnΓ setup and of the `-k` memory.
