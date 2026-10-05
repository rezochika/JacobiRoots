# General Jacobi Polynomials Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make JacobiRoots compute certified zeros of the general Jacobi polynomial P_n^(α,β) with α ≠ β (new option `-b`), while the symmetric case α = β keeps its current output byte for byte.

**Architecture:** One code path in `main.cpp` reads its recurrence coefficients (diagonal a_k, off-diagonal b_k²) from a new `Coeffs` object; Newton, the certificate, the Sturm counts and the tie resolution gain the diagonal term. The symmetric case is the special case a_k = 0 with the existing shortcuts (positive zeros only, Bruns, Chebyshev starts). Tests are Python `unittest` scripts that run the built exe and check its output with an independent exact-integer checker.

**Tech Stack:** C++20 single file (`main.cpp`) with GMP 6.3 / MPFR 4.2; CMake + CLion's bundled MinGW; Python 3.14 (stdlib only: `unittest`, `fractions`, `subprocess`) for tests.

Spec: `docs/superpowers/specs/2026-09-25-general-jacobi-design.md`. Branch: `general-jacobi`.

---

## Conventions used in every task

- **Build** (from the project root, works in Git Bash without the toolchain on PATH):
  ```bash
  "/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin/cmake.exe" --build cmake-build-release
  ```
  The exe is `cmake-build-release/JacobiRoots.exe`. The test harness finds it automatically (or set `JACOBI_EXE`).
- **Strict compile check** (zero warnings expected; run after every C++ change):
  ```bash
  "/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin/g++.exe" -std=c++20 -municode -O2 -Wall -Wextra -Wpedantic -Wshadow -Wconversion -Wno-sign-conversion -fsyntax-only main.cpp
  ```
- **Run all tests:** `python -m unittest discover -s tests -t . -v`
- **Run one test file:** `python -m unittest tests.test_checker -v`
- `main.cpp` and `CMakeLists.txt` use LF line endings. Do not let an editor or script convert them to CRLF (Python text mode on Windows does; write with `newline='\n'` or in binary).
- Index conventions in `main.cpp` (unchanged from the current code): the Jacobi matrix has diagonal a_0 … a_{n−1} and off-diagonal b_1 … b_{n−1}. The old `nu_frac(i, …)` (i = 2 … n) was b_{i−1}²; it becomes `co.offdiag2(i - 1, …)`.
- Commit messages end with the trailer line `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`.

## File structure

- `tests/harness.py` (new): locate the exe, run it, parse its output.
- `tests/jacobi_check.py` (new): independent exact checker (Python integers/`Fraction`): Sturm-sequence counts for P_n^(α,β), rounding rule, per-root verification.
- `tests/test_checker.py` (new): self-tests of the checker.
- `tests/make_golden.py` (new) and `tests/golden/*.txt` (generated once from the current build): reference outputs of the symmetric program.
- `tests/test_symmetric.py` (new): symmetric outputs must stay identical to the golden files.
- `tests/test_general.py` (new): α ≠ β against the checker, reflection identity, closed forms.
- `tests/test_cli.py` (new): `-b` parsing, ranges, summary field, negative values.
- `main.cpp` (modified): `Coeffs`, generalized `StartValues`, `Newton`, `certify`, `sturm_counts`, `exact_count`, rounding, `run()`.

---

### Task 1: Test harness and independent exact checker

**Files:**
- Create: `tests/harness.py`
- Create: `tests/jacobi_check.py`
- Create: `tests/test_checker.py`

- [x] **Step 1: Create `tests/harness.py`**

```python
"""Run the JacobiRoots executable and parse its output."""
import os
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent


def exe():
    p = os.environ.get('JACOBI_EXE')
    if p:
        return p
    for c in (ROOT / 'cmake-build-release' / 'JacobiRoots.exe', ROOT / 'cmake-build-release' / 'JacobiRoots',
              ROOT / 'cmake-build-debug' / 'JacobiRoots.exe', ROOT / 'build' / 'JacobiRoots'):
        if c.exists():
            return str(c)
    raise RuntimeError('JacobiRoots executable not found; build it or set JACOBI_EXE')


def run(*args, cwd=None):
    """Returns (exit code, stdout, stderr)."""
    r = subprocess.run([exe(), *map(str, args)], capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=cwd)
    return r.returncode, r.stdout, r.stderr


ROOT_LINE = re.compile(r'^root\[(\d+)\] = (-?\d+\.\d+)  radius <= (\S+)$')


def parse(stdout):
    """Splits program output into roots [(index, value text, radius text)], summary fields and the status word."""
    roots, summary, status = [], {}, None
    for line in stdout.splitlines():
        m = ROOT_LINE.match(line)
        if m:
            roots.append((int(m.group(1)), m.group(2), m.group(3)))
        elif line.startswith('n='):
            parts = line.split()
            status = parts[-1]
            for tok in parts[:-1]:
                key, _, val = tok.partition('=')
                summary[key] = val
    return roots, summary, status


def normalize(text):
    """Blanks the timing fields so outputs can be compared exactly."""
    return re.sub(r'newton=\d+\.\d+s certificate=\d+\.\d+s', 'newton=Ts certificate=Ts', text)
```

- [x] **Step 2: Create `tests/jacobi_check.py`**

```python
"""Independent exact checker for zeros of Jacobi polynomials P_n^(alpha,beta), alpha, beta > -1.

Shares nothing with main.cpp: it uses the classical non-monic three-term recurrence in exact integers.
With alpha = A/Q, beta = B/Q and x = u/v the integer sequence T_0..T_n below equals P_k(x) times positive
integers, so the sign changes of T_0..T_n count the zeros of P_n above x, and T_n = 0 means x is a zero.
"""
from fractions import Fraction
from math import lcm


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
      2. value is z_l correctly rounded half away from zero to d decimals.
    """
    A, B, Q = common(alpha, beta)
    X = Fraction(value)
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


def check_output(n, alpha, beta, roots, d):
    """Checks every parsed root line; returns all failures."""
    fails = []
    for l, value, radius in roots:
        fails += check_root(n, alpha, beta, l, value, radius, d)
    return fails
```

- [x] **Step 3: Create `tests/test_checker.py` (self-tests of the checker)**

```python
import unittest
from fractions import Fraction

from tests.jacobi_check import parse_rational, common, count_above, is_zero, round_away, check_root


class CheckerSelfTest(unittest.TestCase):
    def test_parse_rational(self):
        self.assertEqual(parse_rational('3/2'), Fraction(3, 2))
        self.assertEqual(parse_rational('-1/2'), Fraction(-1, 2))
        self.assertEqual(parse_rational('1.5'), Fraction(3, 2))
        self.assertEqual(parse_rational('5'), Fraction(5))

    def test_common_denominator(self):
        self.assertEqual(common(Fraction(1, 2), Fraction(-1, 3)), (3, -2, 6))

    def test_p1_zero_is_exact(self):
        # P_1^(alpha,beta) has its zero at (beta - alpha) / (alpha + beta + 2): alpha = 1, beta = 3 gives 1/3
        A, B, Q = common(Fraction(1), Fraction(3))
        self.assertTrue(is_zero(1, A, B, Q, Fraction(1, 3)))
        self.assertEqual(count_above(1, A, B, Q, Fraction(1, 4)), 1)
        self.assertEqual(count_above(1, A, B, Q, Fraction(1, 2)), 0)

    def test_legendre_counts(self):
        # Legendre P_3 zeros: 0 and +-sqrt(3/5) = +-0.7745966692...
        A, B, Q = common(Fraction(0), Fraction(0))
        self.assertEqual(count_above(3, A, B, Q, Fraction(-1)), 3)
        self.assertEqual(count_above(3, A, B, Q, Fraction(0)), 1)
        self.assertTrue(is_zero(3, A, B, Q, Fraction(0)))
        self.assertEqual(count_above(3, A, B, Q, Fraction('0.7745966691')), 1)
        self.assertEqual(count_above(3, A, B, Q, Fraction('0.7745966693')), 0)

    def test_special_sums(self):
        # alpha + beta = 0 and alpha + beta = -1 must not break the recurrence (no zero divisions)
        for a, b in ((Fraction(1, 2), Fraction(-1, 2)), (Fraction(-3, 10), Fraction(-7, 10))):
            A, B, Q = common(a, b)
            self.assertEqual(count_above(6, A, B, Q, Fraction(-1)), 6)
            self.assertEqual(count_above(6, A, B, Q, Fraction(1)), 0)

    def test_round_away(self):
        self.assertEqual(round_away(Fraction(1, 4), 1), 3)
        self.assertEqual(round_away(Fraction(-1, 4), 1), -3)
        self.assertEqual(round_away(Fraction(24, 100), 1), 2)
        self.assertEqual(round_away(Fraction(-24, 100), 1), -2)
        self.assertEqual(round_away(Fraction(0), 3), 0)

    def test_check_root_accepts_correct_line(self):
        # sqrt(3/5) = 0.77459666924148..., so |printed - zero| = 4.1e-11 < 5e-11; 1/3 = 0.33333333333...
        self.assertEqual(check_root(3, Fraction(0), Fraction(0), 0, '0.7745966692', '5e-11', 10), [])
        self.assertEqual(check_root(1, Fraction(1), Fraction(3), 0, '0.3333333333', '5e-11', 10), [])

    def test_check_root_rejects_wrong_digit_index_and_radius(self):
        self.assertTrue(check_root(3, Fraction(0), Fraction(0), 0, '0.7745966693', '5e-11', 10))   # wrong last digit
        self.assertTrue(check_root(3, Fraction(0), Fraction(0), 1, '0.7745966692', '5e-11', 10))   # wrong index
        self.assertTrue(check_root(3, Fraction(0), Fraction(0), 0, '0.7745966692', '1e-11', 10))   # radius too small

    def test_check_root_negative_zero(self):
        # the smallest zero of Legendre P_3 is -0.7745966692...
        self.assertEqual(check_root(3, Fraction(0), Fraction(0), 2, '-0.7745966692', '5e-11', 10), [])
        self.assertTrue(check_root(3, Fraction(0), Fraction(0), 2, '-0.7745966691', '5e-11', 10))


if __name__ == '__main__':
    unittest.main()
```

- [x] **Step 4: Run the self-tests**

Run: `python -m unittest tests.test_checker -v`
Expected: 9 tests, `OK`. (Run from the project root. `tests` is a namespace package, so `tests.harness` imports work without an `__init__.py`; `discover` needs `-t .` so that the project root is the top-level directory.)

- [x] **Step 5: Commit**

```bash
git add tests/harness.py tests/jacobi_check.py tests/test_checker.py
git commit -m "Add test harness and independent exact checker for Jacobi zeros" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 2: Golden outputs of the symmetric program

Do this BEFORE touching `main.cpp`: the golden files are generated from the current build and lock in the symmetric behaviour.

**Files:**
- Create: `tests/make_golden.py`
- Create: `tests/golden/*.txt` (generated)
- Create: `tests/test_symmetric.py`

- [x] **Step 1: Rebuild the current source so that the exe matches the committed `main.cpp`**

Run: `"/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin/cmake.exe" --build cmake-build-release`
Expected: ends with `Linking CXX executable JacobiRoots.exe` or `ninja: no work to do.`

- [x] **Step 2: Create `tests/make_golden.py`**

```python
"""Regenerates tests/golden/*.txt from the current build. Run only when the symmetric output is meant to change."""
import pathlib
import tempfile

from tests.harness import run, normalize

GOLDEN = pathlib.Path(__file__).resolve().parent / 'golden'

CASES = [
    ('legendre_n10_d30', ['-n', '10', '-d', '30']),
    ('default_n100', []),
    ('a32_n257_d60', ['-n', '257', '-a', '3/2', '-d', '60']),
    ('a5_n12_d30', ['-n', '12', '-a', '5', '-d', '30']),
    ('a5_n12_d30_k4', ['-n', '12', '-a', '5', '-d', '30', '-k', '4']),
    ('legendre_n50_k3_d40', ['-n', '50', '-k', '3', '-d', '40']),
    ('chebT_n8_d25', ['-n', '8', '-a', '-1/2', '-d', '25']),
    ('chebU_n5_d15', ['-n', '5', '-a', '1/2', '-d', '15']),
    ('tie_n2_a13_2_d1', ['-n', '2', '-a', '13/2', '-d', '1']),
    ('tie_n2_a397_2_d1_k0', ['-n', '2', '-a', '397/2', '-d', '1', '-k', '0']),
    ('legendre_n7_d3', ['-n', '7', '-d', '3']),
    ('decimal_a_n4_d20', ['-n', '4', '-a', '1.5', '-d', '20']),
    ('a_near_minus1_n9_d30_k0', ['-n', '9', '-a', '-999/1000', '-d', '30', '-k', '0']),
    ('small_B_uncertified', ['-n', '10', '-d', '100', '-B', '8', '-q']),
    ('bad_a', ['-n', '4', '-a', 'abc']),
    ('bad_n', ['-n', '1']),
    ('k_out_of_range', ['-n', '6', '-k', '3']),
]


def record(name, args):
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / 'roots.txt'
        rc, so, se = run(*args, '-o', str(out)) if name == 'legendre_n10_d30' else run(*args)
        text = 'rc=%d\n--- stdout ---\n%s--- stderr ---\n%s' % (rc, normalize(so), se)
        if out.exists():
            text += '--- file ---\n' + out.read_text(encoding='utf-8')
    return text


if __name__ == '__main__':
    GOLDEN.mkdir(exist_ok=True)
    for name, args in CASES:
        (GOLDEN / (name + '.txt')).write_text(record(name, args), encoding='utf-8', newline='\n')
        print('wrote', name)
```

- [x] **Step 3: Generate the golden files and inspect one**

Run: `python -m tests.make_golden`
Expected: 17 lines `wrote <name>`.

Run: `cat tests/golden/legendre_n10_d30.txt`
Expected: `rc=0`, five `root[...]` lines starting with `root[0] = 0.973906528517171720077964012084`, a summary line ending `COMPLETE_ENCLOSURE` with `newton=Ts certificate=Ts`, an empty stderr section, and a `--- file ---` section with five lines like `0 0.97390652851717172007796401208452 1.29e-33`.

- [x] **Step 4: Create `tests/test_symmetric.py`**

```python
"""The symmetric case (alpha = beta) must keep its output byte for byte."""
import pathlib
import unittest

from tests.harness import run
from tests.make_golden import CASES, GOLDEN, record


class SymmetricRegression(unittest.TestCase):
    def test_golden_outputs(self):
        for name, args in CASES:
            with self.subTest(case=name):
                expected = (GOLDEN / (name + '.txt')).read_text(encoding='utf-8')
                self.assertEqual(record(name, args), expected)

    def test_b_equal_to_a_is_the_symmetric_case(self):
        # once -b exists, -a 3/2 -b 3/2 (and the non-reduced 6/4) must give exactly the -a 3/2 output
        rc0, so0, _ = run('-n', '12', '-a', '3/2', '-d', '20', '-q')
        for b in ('3/2', '6/4', '1.5'):
            with self.subTest(b=b):
                rc, so, _ = run('-n', '12', '-a', '3/2', '-b', b, '-d', '20', '-q')
                self.assertEqual((rc, so), (rc0, so0))


if __name__ == '__main__':
    unittest.main()
```

- [x] **Step 5: Run the symmetric tests**

Run: `python -m unittest tests.test_symmetric -v`
Expected: `test_golden_outputs` passes; `test_b_equal_to_a_is_the_symmetric_case` FAILS (the exe prints the usage message for the unknown option `-b`, exit 2). That failure is expected until Task 9.

- [x] **Step 6: Commit**

```bash
git add tests/make_golden.py tests/golden tests/test_symmetric.py
git commit -m "Add golden outputs and regression test for the symmetric case" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 3: Failing tests for the general case

**Files:**
- Create: `tests/test_general.py`
- Create: `tests/test_cli.py`

- [x] **Step 1: Create `tests/test_general.py`**

```python
"""alpha != beta: certified output checked by the independent exact checker, reflection and closed forms."""
import math
import unittest
from fractions import Fraction

from tests.harness import run, parse
from tests.jacobi_check import parse_rational, check_output

PAIRS = ['0 1', '1/2 -1/2', '-1/2 1/2', '-3/10 -7/10', '-99/100 5', '5 -99/100', '1000 0', '0 1000',
         '7/3 -1/4', '1.5 2', '4 9/2']          # includes alpha+beta = 0 and alpha+beta = -1


def certified(args):
    rc, so, se = run(*args)
    roots, summary, status = parse(so)
    return rc, roots, summary, status, se


class GeneralCase(unittest.TestCase):
    def check(self, a, b, n, d, extra=()):
        rc, roots, summary, status, se = certified(['-n', n, '-a', a, '-b', b, '-d', d, *extra])
        self.assertEqual(rc, 0, se)
        self.assertIn(status, ('COMPLETE_ENCLOSURE', 'ISOLATED_BY_STURM'))
        self.assertEqual(summary['a'], str(parse_rational(a)))
        self.assertEqual(summary['b'], str(parse_rational(b)))
        self.assertEqual(check_output(n, parse_rational(a), parse_rational(b), roots, d), [])
        return roots, summary

    def test_all_roots_grid(self):
        for pair in PAIRS:
            a, b = pair.split()
            for n in (2, 3, 4, 7, 10, 25, 64):
                for d in (1, 5, 20, 60):
                    with self.subTest(a=a, b=b, n=n, d=d):
                        roots, summary = self.check(a, b, n, d)
                        self.assertEqual(len(roots), n)
                        self.assertEqual([r[0] for r in roots], list(range(n)))
                        self.assertEqual(summary['roots'], str(n))

    def test_single_root_grid(self):
        for pair in PAIRS:
            a, b = pair.split()
            for n in (3, 10, 64):
                for k in (0, n // 2, n - 1):
                    with self.subTest(a=a, b=b, n=n, k=k):
                        roots, summary = self.check(a, b, n, 30, ['-k', k])
                        self.assertEqual([r[0] for r in roots], [k])

    def test_larger_n(self):
        self.check('7/3', '-1/4', 300, 10)
        self.check('-99/100', '5', 2000, 5, ['-k', '0'])
        self.check('0', '1000', 2000, 5, ['-k', '1999'])

    def test_reflection(self):
        # P_n^(a,b)(-x) = (-1)^n P_n^(b,a)(x): the zeros of (b,a) are the negatives of those of (a,b), so the printed
        # texts (rounded half away from zero) must be exact mirrors
        for pair in PAIRS:
            a, b = pair.split()
            for n, d in ((7, 30), (10, 1), (64, 12)):
                with self.subTest(a=a, b=b, n=n, d=d):
                    _, r1, _, _, _ = certified(['-n', n, '-a', a, '-b', b, '-d', d])
                    _, r2, _, _, _ = certified(['-n', n, '-a', b, '-b', a, '-d', d])
                    self.assertEqual(len(r1), n)
                    self.assertEqual(len(r2), n)
                    for l in range(n):
                        v1 = r1[l][1]
                        v2 = r2[n - 1 - l][1]
                        mirror = v2[1:] if v2.startswith('-') else ('-' + v2 if Fraction(v2) != 0 else v2)
                        self.assertEqual(v1, mirror)

    def test_chebyshev_third_and_fourth_kind(self):
        # alpha = -1/2, beta = 1/2: zeros cos((k - 1/2) pi / (n + 1/2)); alpha = 1/2, beta = -1/2: cos(k pi / (n + 1/2)), k = 1..n
        for a, b, form in (('-1/2', '1/2', lambda k, n: math.cos((k - 0.5) * math.pi / (n + 0.5))),
                           ('1/2', '-1/2', lambda k, n: math.cos(k * math.pi / (n + 0.5)))):
            for n in (3, 8, 33):
                with self.subTest(a=a, b=b, n=n):
                    roots, _ = self.check(a, b, n, 12)
                    for l, value, _r in roots:
                        self.assertAlmostEqual(float(value), form(l + 1, n), delta=1e-12)


if __name__ == '__main__':
    unittest.main()
```

- [x] **Step 2: Create `tests/test_cli.py`**

```python
"""Command-line behaviour of -b and of the general (alpha != beta) mode."""
import pathlib
import tempfile
import unittest

from tests.harness import run, parse


class CommandLine(unittest.TestCase):
    def test_b_default_is_alpha_and_symmetric_summary_has_no_b(self):
        rc, so, _ = run('-n', '6', '-a', '3/2', '-d', '10', '-q')
        self.assertEqual(rc, 0)
        _, summary, status = parse(so)
        self.assertNotIn('b', summary)
        self.assertEqual(summary['roots'], '3')

    def test_b_only(self):
        rc, so, _ = run('-n', '6', '-b', '3/2', '-d', '10', '-q')
        self.assertEqual(rc, 0)
        _, summary, status = parse(so)
        self.assertEqual((summary['a'], summary['b'], summary['roots'], status), ('0', '3/2', '6', 'COMPLETE_ENCLOSURE'))

    def test_b_is_canonical(self):
        rc, so, _ = run('-n', '6', '-a', '0', '-b', '2.5', '-d', '10', '-q')
        _, summary, _ = parse(so)
        self.assertEqual(summary['b'], '5/2')

    def test_b_errors(self):
        rc, _, se = run('-n', '6', '-b', 'abc')
        self.assertEqual(rc, 2)
        self.assertIn("-b: cannot read 'abc'", se)
        rc, _, se = run('-n', '6', '-b', '-1')
        self.assertEqual(rc, 2)
        self.assertIn('-b must be > -1', se)

    def test_usage_mentions_b(self):
        rc, _, se = run('-x')
        self.assertEqual(rc, 2)
        self.assertIn('[-b P/Q]', se)

    def test_k_range_general(self):
        rc, so, _ = run('-n', '6', '-b', '1', '-k', '5', '-d', '10')
        self.assertEqual(rc, 0)
        roots, _, status = parse(so)
        self.assertEqual([r[0] for r in roots], [5])
        self.assertEqual(status, 'ISOLATED_BY_STURM')
        rc, _, se = run('-n', '6', '-b', '1', '-k', '6', '-d', '10')
        self.assertEqual(rc, 2)
        self.assertIn('-k must be in [0, 6)', se)

    def test_k_range_symmetric_unchanged(self):
        rc, _, se = run('-n', '6', '-k', '3', '-d', '10')
        self.assertEqual(rc, 2)
        self.assertIn('-k must be in [0, 3)', se)

    def test_negative_values_in_output_and_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / 'r.txt'
            rc, so, _ = run('-n', '5', '-a', '0', '-b', '2', '-d', '8', '-o', str(out))
            self.assertEqual(rc, 0)
            roots, _, _ = parse(so)
            self.assertEqual(len(roots), 5)
            self.assertTrue(roots[-1][1].startswith('-'))
            lines = out.read_text(encoding='utf-8').splitlines()
            self.assertEqual(len(lines), 5)
            self.assertTrue(lines[-1].split()[1].startswith('-'))
            self.assertRegex(lines[-1], r'^4 -\d\.\d{13} \S+$')   # index, value with d+5 = 13 decimals, radius


if __name__ == '__main__':
    unittest.main()
```

- [x] **Step 3: Run them to verify they fail for the right reason**

Run: `python -m unittest tests.test_general tests.test_cli -v 2>&1 | tail -5`
Expected: all tests FAIL or ERROR; the failing assertions mention exit code 2 / missing `b` / usage. (The exe does not know `-b` yet.)

- [x] **Step 4: Commit**

```bash
git add tests/test_general.py tests/test_cli.py
git commit -m "Add failing tests for general Jacobi (alpha != beta) and the -b option" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 4: `Coeffs` replaces `nu_frac`; thread it through (symmetric behaviour unchanged)

After this task the program behaves exactly as before; the tests of Task 2 verify that.

**Files:**
- Modify: `main.cpp` (the coefficient section, `StartValues`, `Newton`, `certify`, `sturm_counts`, `sturm_isolates`, `exact_count`, `certify_root`, `resolve_tie`, `run`)

- [x] **Step 1: Replace the coefficient section**

Replace everything from the line `// ---------------------------------------------------------------- recurrence coefficients (exact)` up to (not including) `// ---------------------------------------------------------------- start values` — i.e. `nu_frac` and `nu_mant` — with:

```cpp
// ---------------------------------------------------------------- recurrence coefficients (exact)
// alpha = A/Q, beta = B/Q over a common denominator Q > 0.  Jacobi matrix J_n: diagonal a_k (k = 0..n-1),
// off-diagonal b_k (k = 1..n-1); monic recurrence p_{k+1} = (x - a_k) p_k - b_k^2 p_{k-1}:
//   a_0 = (B - A) / (A + B + 2Q),        a_k = (B^2 - A^2) / ((2kQ+A+B)(2kQ+A+B+2Q)),                 k >= 1
//   b_1^2 = 4Q(Q+A)(Q+B) / ((A+B+2Q)^2 (A+B+3Q)),
//   b_k^2 = 4kQ(kQ+A)(kQ+B)(kQ+A+B) / ((2kQ+A+B)^2 (2kQ+A+B+Q)(2kQ+A+B-Q)),                            k >= 2
// The separate a_0 and b_1^2 avoid 0/0 at alpha+beta = 0, -1; all other denominators are positive for alpha, beta > -1.
// For alpha = beta every a_k is 0 (returned as 0/1) and b_k^2 is the nu_{k+1} of the 2009 program.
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
        if (k == 1) {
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

```

- [x] **Step 2: Switch `StartValues` to `Coeffs` (no diagonal yet)**

Replace the `StartValues` constructor signature and body up to `pivmin = ...` (the lines from `StartValues(long n_, const mpz_t p, const mpz_t q)` through `mpz_clears(num, den, NULL);`) with:

```cpp
    StartValues(const Coeffs& co) : n(co.n), m(co.n / 2), nu(co.n + 2, 0.0) {
        mpz_t num, den; mpz_inits(num, den, NULL); mpq_init(nu2);
        co.offdiag2(1, num, den);
        mpz_set(mpq_numref(nu2), num); mpz_set(mpq_denref(nu2), den); mpq_canonicalize(nu2);
        long e2, e; double m2 = Coeffs::mant(num, den, &e2), numax = 0;
        for (long i = 2; i <= n; i++) {
            co.offdiag2(i - 1, num, den);
            double mi = Coeffs::mant(num, den, &e);
            nu[i] = std::ldexp(mi / m2, (int)(e - e2)); numax = std::max(numax, nu[i]);
        }
        mpz_clears(num, den, NULL);
```

- [x] **Step 3: Switch `Newton` to `Coeffs`**

Replace the `Newton` constructor (from `Newton(long n_, mpfr_prec_t T_, const mpz_t p, const mpz_t q)` through its closing `}` before `~Newton()`) with:

```cpp
    Newton(const Coeffs& co, mpfr_prec_t T_) : n(co.n), T(T_), fournu(new mpfr_t[co.n + 1]) {
        mpz_t num, den; mpz_inits(num, den, NULL); mpq_t r; mpq_init(r);
        for (long i = 2; i <= n; i++) {
            mpfr_init2(fournu[i], T);
            co.offdiag2(i - 1, num, den);
            mpz_set(mpq_numref(r), num); mpz_set(mpq_denref(r), den); mpq_canonicalize(r);
            mpfr_set_q(fournu[i], r, MPFR_RNDN); mpfr_mul_2ui(fournu[i], fournu[i], 2, MPFR_RNDN);
        }
        mpq_clear(r); mpz_clears(num, den, NULL);
    }
```

- [x] **Step 4: Switch `certify` to `Coeffs`**

Change the signature `static void certify(long n, const mpz_t p, const mpz_t q, const mpfr_t mu, unsigned long B,` / `mpz_t M, mpq_t rho) {` to:

```cpp
static void certify(const Coeffs& co, const mpfr_t mu, unsigned long B, mpz_t M, mpq_t rho) {
    long n = co.n;
```

and inside the loop replace `nu_frac(i + 2, p, q, num, den);` with `co.offdiag2(i + 1, num, den);`.

- [x] **Step 5: Switch `sturm_counts`, `sturm_isolates`, `exact_count` to `Coeffs`**

`sturm_counts`: change the signature to
`static void sturm_counts(const Coeffs& co, const std::vector<mpq_srcptr>& s, mpfr_prec_t P, long* out) {` and add `long n = co.n;` as its first line; replace `nu_frac(i + 1, p, q, num, den);` with `co.offdiag2(i, num, den);`.

`sturm_isolates`: signature `static bool sturm_isolates(const Coeffs& co, long l, const mpq_t c, const mpq_t rho) {`, first line `long n = co.n;`, and the call becomes `sturm_counts(co, {s_hi, s_lo}, (mpfr_prec_t)P, above);`.

`exact_count`: signature `static long exact_count(const Coeffs& co, const mpq_t t, bool* zero) {`, first line `long n = co.n;`; in the size estimate replace `(mpz_sizeinbase(p, 2) + mpz_sizeinbase(q, 2))` with `(mpz_sizeinbase(co.A, 2) + mpz_sizeinbase(co.B, 2) + mpz_sizeinbase(co.Q, 2))`; replace `nu_frac(i, p, q, a, b);` with `co.offdiag2(i - 1, a, b);`.

- [x] **Step 6: Switch `certify_root` and `resolve_tie`**

```cpp
static void certify_root(const Coeffs& co, Root& r, unsigned long B) {
    mpz_t M; mpz_init(M);
    certify(co, r.x, B, M, r.rho);
    mpq_set_z(r.c, M); mpq_div_2exp(r.c, r.c, B);
    mpz_clear(M);
}
```

In `resolve_tie`: signature `static bool resolve_tie(const Coeffs& co, long l, Root& r, const mpz_t pw, const mpz_t lo) {`, add `long n = co.n;` as first line, and the two calls become `sturm_counts(co, {t}, (mpfr_prec_t)P, &above);` and `above = exact_count(co, t, &zero);`.

- [x] **Step 7: Build a `Coeffs` in `run()` and use it everywhere**

Replace the block from `mpz_t p, q; mpz_init_set(p, mpq_numref(aq)); ...` through `if (mpz_cmp_ui(q, 2) == 0 && mpz_cmp_si(p, 1) == 0) cheb = +1;` with:

```cpp
    std::string acanon(mpz_sizeinbase(mpq_numref(aq), 10) + mpz_sizeinbase(mpq_denref(aq), 10) + 3, '\0');
    mpq_get_str(&acanon[0], 10, aq); acanon.resize(strlen(acanon.c_str()));
    mpq_t bq; mpq_init(bq); mpq_set(bq, aq);                          // beta = alpha (symmetric) for now
    double a = mpq_get_d(aq);
    Coeffs co(n, aq, bq);
    int cheb = 0;
    if (mpz_cmp_ui(mpq_denref(aq), 2) == 0 && mpz_cmp_si(mpq_numref(aq), -1) == 0) cheb = -1;
    if (mpz_cmp_ui(mpq_denref(aq), 2) == 0 && mpz_cmp_si(mpq_numref(aq), 1) == 0) cheb = +1;
    bool a_is_zero = mpq_sgn(aq) == 0;
    mpq_clears(aq, bq, NULL);
```

Then update the remaining uses in `run()`:
- `Newton N(n, T, p, q);` → `Newton N(co, T);` (both places: the first candidate loop and the retry loop)
- `sv.reset(new StartValues(n, p, q));` → `sv.reset(new StartValues(co));`
- `certify_root(n, p, q, roots[j], B);` → `certify_root(co, roots[j], B);` and `certify_root(n, p, q, roots[j], Bused);` → `certify_root(co, roots[j], Bused);`
- `bruns = k >= 0 && cheb == 0 && mpz_sgn(p) == 0;` → `bruns = k >= 0 && cheb == 0 && a_is_zero;`
- `sturm_isolates(n, p, q, k, roots[0].c, roots[0].rho)` → `sturm_isolates(co, k, roots[0].c, roots[0].rho)`
- `resolve_tie(n, p, q, idx[j], roots[j], pw, tie_lo[j])` → `resolve_tie(co, idx[j], roots[j], pw, tie_lo[j])`
- the final cleanup `mpz_clears(pw, pw5, X5, p, q, NULL);` → `mpz_clears(pw, pw5, X5, NULL);`

- [x] **Step 8: Compile strictly, build, run the symmetric regression**

Run the strict compile command (Conventions). Expected: no output (zero warnings; in particular no "unused" warnings — if `nu_frac`/`nu_mant` still exist, delete them).

Run the build command. Expected: `Linking CXX executable JacobiRoots.exe`.

Run: `python -m unittest tests.test_symmetric.SymmetricRegression.test_golden_outputs -v`
Expected: `OK` (17 sub-cases identical to the golden files).

- [x] **Step 9: Commit**

```bash
git add main.cpp
git commit -m "Introduce Coeffs (exact Jacobi recurrence coefficients) and use it everywhere" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 5: Diagonal in the start values and in Newton

Still no observable change for α = β (all diagonal terms are exactly 0 and are skipped).

**Files:**
- Modify: `main.cpp` (`StartValues`, `Newton::step`, `Newton::candidate`, and the call in `run()`)

- [x] **Step 1: Replace the whole `StartValues` struct**

```cpp
// ---------------------------------------------------------------- start values (Sturm-safeguarded Newton, double)
// Pivots of s I - J_n:  d_1 = s - a_0,  d_i = s - a_{i-1} - b_{i-1}^2 / d_{i-1}.  The number of negative pivots is the
// number of eigenvalues above s (Sylvester), and Q_n'/Q_n = sum d_i'/d_i with d_i' = 1 + b_{i-1}^2 d_{i-1}' / d_{i-1}^2.
// The matrix is scaled by 1/sigma, sigma = b_1, so that no alpha, beta under- or overflows the double range.
struct StartValues {
    long n; double lo;                  // bracket start: 0 (symmetric: the positive zeros) or -H (all zeros)
    std::vector<double> nu, dg;         // b_{i-1}^2 / sigma^2 (i = 2..n; nu[1] = nu[n+1] = 0) and a_{i-1} / sigma (i = 1..n)
    double pivmin, H, inv_scale;        // smallest pivot; bound of the scaled spectrum; 1/sigma
    mpq_t sigma2;                       // b_1^2
    StartValues(const Coeffs& co) : n(co.n), nu(co.n + 2, 0.0), dg(co.n + 2, 0.0) {
        mpz_t num, den; mpz_inits(num, den, NULL); mpq_init(sigma2);
        co.offdiag2(1, num, den);
        mpz_set(mpq_numref(sigma2), num); mpz_set(mpq_denref(sigma2), den); mpq_canonicalize(sigma2);
        long e2, e; double m2 = Coeffs::mant(num, den, &e2), numax = 0;
        if (e2 & 1) { m2 *= 2; e2--; }                          // sigma^2 = m2 2^e2 with e2 even, sigma = sqrt(m2) 2^(e2/2)
        double sq = std::sqrt(m2);
        for (long i = 2; i <= n; i++) {
            co.offdiag2(i - 1, num, den);
            double mi = Coeffs::mant(num, den, &e);
            nu[i] = std::ldexp(mi / m2, (int)(e - e2)); numax = std::max(numax, nu[i]);
        }
        if (!co.symmetric)
            for (long i = 1; i <= n; i++) {
                co.diag(i - 1, num, den);
                double mi = Coeffs::mant(num, den, &e);
                dg[i] = std::ldexp(mi / sq, (int)(e - e2 / 2));
            }
        mpz_clears(num, den, NULL);
        pivmin = DBL_MIN * std::max(1.0, numax);
        H = 0;                                                   // Gershgorin: |lambda| <= max_i (|a_i| + b_{i-1} + b_i)
        for (long i = 1; i <= n; i++) H = std::max(H, std::fabs(dg[i]) + std::sqrt(nu[i]) + std::sqrt(nu[i + 1]));
        H = H * (1 + 1e-12) + DBL_MIN;
        while (count(H, nullptr) > 0) H *= 2;                    // guard against rounding in the bound
        if (!co.symmetric) while (count(-H, nullptr) < n) H *= 2;
        lo = co.symmetric ? 0 : -H;
        inv_scale = std::ldexp(1 / sq, (int)(-e2 / 2));
    }
    ~StartValues() { mpq_clear(sigma2); }
    StartValues(const StartValues&) = delete; StartValues& operator=(const StartValues&) = delete;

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
```

Notes for the symmetric case: `dg[i]` is 0.0, so `s - dg[i]` is exactly `s` and `count`/`root` compute the same doubles as before; `m2`, `e2` are only re-scaled by exact powers of two, so `nu[i]` and `inv_scale` are unchanged too.

- [x] **Step 2: Add the diagonal to `Newton`**

Replace the members and constructor of `Newton` (from `long n; mpfr_prec_t T;` through the end of the constructor) with:

```cpp
    long n; mpfr_prec_t T;
    std::unique_ptr<mpfr_t[]> fournu, twoa;   // 4 b_{i-1}^2 (i = 2..n) and, unless symmetric, 2 a_{i-1} (i = 1..n)
    Newton(const Coeffs& co, mpfr_prec_t T_) : n(co.n), T(T_), fournu(new mpfr_t[co.n + 1]) {
        mpz_t num, den; mpz_inits(num, den, NULL); mpq_t r; mpq_init(r);
        for (long i = 2; i <= n; i++) {
            mpfr_init2(fournu[i], T);
            co.offdiag2(i - 1, num, den);
            mpz_set(mpq_numref(r), num); mpz_set(mpq_denref(r), den); mpq_canonicalize(r);
            mpfr_set_q(fournu[i], r, MPFR_RNDN); mpfr_mul_2ui(fournu[i], fournu[i], 2, MPFR_RNDN);
        }
        if (!co.symmetric) {
            twoa.reset(new mpfr_t[n + 1]);
            for (long i = 1; i <= n; i++) {
                mpfr_init2(twoa[i], T);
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
```

(Delete the old one-line `~Newton()`.) Then replace `step` with:

```cpp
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
```

- [x] **Step 3: Generalize the initial guess in `candidate`**

Change the signature to `int candidate(long l, double alpha, double beta, int cheb, const StartValues* sv, mpfr_t out /* prec T */) {` and the comment above it to `// candidate for the root with zero-based index l (l = 0 is the largest root)`. In the `else` branch replace the `x0` line and the `sw` initialisation with:

```cpp
            double x0 = std::cos(std::numbers::pi * (4.0 * l + 2.0 * alpha + 3.0) / (4.0 * n + 2.0 * alpha + 2.0 * beta + 2.0));
            double y = sv->root(l, x0 * sv->inv_scale);     // root l of J_n / sigma
            mpfr_prec_t W = 64;
            mpfr_t sw, cw; mpfr_init2(sw, W); mpfr_init2(cw, W);
            mpfr_set_q(sw, sv->sigma2, MPFR_RNDN); mpfr_sqrt(sw, sw, MPFR_RNDN); mpfr_mul_d(sw, sw, y, MPFR_RNDN);
```

(For α = β, `2.0 * alpha + 2.0 * beta` equals the old `4.0 * a` exactly.)

- [x] **Step 4: Update the call in `run()`**

Replace the line `double a = mpq_get_d(aq);` (it follows the `bq` initialisation) with `double alpha = mpq_get_d(aq), beta = mpq_get_d(bq);` and the candidate call with `steps[j] = N.candidate(idx[j], alpha, beta, cheb, sv.get(), roots[j].x);`.

- [x] **Step 5: Compile strictly, build, run the symmetric regression**

Strict compile: expected no warnings. Build. Run: `python -m unittest tests.test_symmetric.SymmetricRegression.test_golden_outputs -v` — expected `OK`.

- [x] **Step 6: Commit**

```bash
git add main.cpp
git commit -m "Add the diagonal term to the start values and to Newton's recurrence" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 6: Diagonal in the certificate

**Files:**
- Modify: `main.cpp` (`certify`)

- [x] **Step 1: Replace `certify` with the generalized version**

```cpp
static void certify(const Coeffs& co, const mpfr_t mu, unsigned long B, mpz_t M, mpq_t rho) {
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

    mpq_clear(r);
    mpz_clears(num, den, qq, Li, Ui, Lp, Up, Alo, Ahi, Vp, Vc, Vn, lo, hi, Sr, Sv, s1, s2, NULL);
    mpfr_clears(muc, pp, pc, pn, bp, bi, ai, t, tmp, (mpfr_ptr)0);
}
```

Also update the comment above `trunc_fixed`/`certify` if it mentions "b_i = sqrt(nu_{i+2})": it now reads `// Returns the certified center M/2^B and a rational upper bound rho of ||J v - mu v||/||v||, row i being` / `// b_{i-1} v_{i-1} + (a_i - mu) v_i + b_i v_{i+1} with every coefficient enclosed outward in fixed point.`

- [x] **Step 2: Compile strictly, build, run the symmetric regression**

Strict compile: expected no warnings. Build. Run: `python -m unittest tests.test_symmetric.SymmetricRegression.test_golden_outputs -v` — expected `OK`.

- [x] **Step 3: Commit**

```bash
git add main.cpp
git commit -m "Add the diagonal term to the residual certificate" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 7: Diagonal in the Sturm counts and in the exact integer counts

**Files:**
- Modify: `main.cpp` (`sturm_counts`, `exact_count`)

- [x] **Step 1: Replace `sturm_counts`**

```cpp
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
```

- [x] **Step 2: Replace `exact_count`**

```cpp
// Exact number of eigenvalues above the rational t = u/v, and whether t is one (*zero).  With a_{i-1} = c/e and
// b_{i-1}^2 = f/g:  N_0 = 1,  N_1 = u e_0 - c_0 v,
//   N_i = (u e_{i-1} - c_{i-1} v) g_{i-1} N_{i-1} - f_{i-1} v^2 e_{i-1} e_{i-2} g_{i-2} N_{i-2}   (g_0 = 1),
// each N_i being Q_i(t) times a positive integer; the count is the number of sign changes of N_0..N_n, zeros skipped.
// Returns -1 if the integers would get too large (about 2^24 bits).
static long exact_count(const Coeffs& co, const mpq_t t, bool* zero) {
    long n = co.n;
    double per = (double)mpz_sizeinbase(mpq_numref(t), 2) + 2.0 * (double)mpz_sizeinbase(mpq_denref(t), 2)
               + 2.0 * (double)(mpz_sizeinbase(co.A, 2) + mpz_sizeinbase(co.B, 2) + mpz_sizeinbase(co.Q, 2))
               + 8.0 * (double)bitlen(n) + 16;
    if (n * per > 16777216.0) return -1;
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
```

- [x] **Step 3: Compile strictly, build, run the symmetric regression**

Strict compile: expected no warnings. Build. Run: `python -m unittest tests.test_symmetric.SymmetricRegression.test_golden_outputs -v` — expected `OK` (the tie cases `tie_n2_a13_2_d1` and `tie_n2_a397_2_d1_k0` exercise `exact_count`).

- [x] **Step 4: Commit**

```bash
git add main.cpp
git commit -m "Add the diagonal term to the Sturm counts and the exact integer counts" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 8: Rounding half away from zero

**Files:**
- Modify: `main.cpp` (`round_scaled`, `resolve_tie`, comments of `Root`/`digits_certified`)

- [x] **Step 1: Replace `round_scaled`**

```cpp
// sign(x) floor(|x| 10^D + 1/2): rounding half away from zero; pw = 10^D
static void round_scaled(mpz_t out, const mpq_t x, const mpz_t pw) {
    mpz_t t, d2; mpz_inits(t, d2, NULL);
    mpz_mul(t, mpq_numref(x), pw); mpz_abs(t, t); mpz_mul_2exp(t, t, 1); mpz_add(t, t, mpq_denref(x));
    mpz_mul_2exp(d2, mpq_denref(x), 1); mpz_fdiv_q(out, t, d2);
    if (mpq_sgn(x) < 0) mpz_neg(out, out);
    mpz_clears(t, d2, NULL);
}
```

- [x] **Step 2: Make `resolve_tie` round a zero exactly on the tie away from zero**

Replace the line
`    if (decided) { mpz_set(r.X, lo); if (zero || above > l) mpz_add_ui(r.X, r.X, 1); }   // lambda_l >= t rounds up`
with
```cpp
    if (decided) {                                             // lambda_l > t rounds up; lambda_l = t rounds away from zero
        mpz_set(r.X, lo);
        if (above > l || (zero && mpz_sgn(lo) >= 0)) mpz_add_ui(r.X, r.X, 1);
    }
```
(`t = (2 lo + 1) / (2 10^D)` is positive exactly when `lo >= 0`.) Change the comment above `resolve_tie` from "(half-up)" to "(half away from zero)", and the `Root` comment from `one positive zero` to `one zero`.

- [x] **Step 3: Compile strictly, build, run the symmetric regression**

Strict compile: expected no warnings. Build. Run: `python -m unittest tests.test_symmetric.SymmetricRegression.test_golden_outputs -v` — expected `OK` (positive values round exactly as before).

- [x] **Step 4: Commit**

```bash
git add main.cpp
git commit -m "Round printed values half away from zero" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 9: General mode: `-b`, all n zeros, completeness, summary

**Files:**
- Modify: `main.cpp` (header comment, `usage`, `run`)

- [x] **Step 1: Header comment and usage**

In the header comment replace the first line with
`// main.cpp -- Certified zeros of Jacobi polynomials P_n^{(alpha,beta)}, alpha, beta > -1 rational.`
Replace the "Usage:" block with:
```
// Usage:  JacobiRoots -n N [-a P/Q] [-b P/Q] [-d DIGITS] [-B BITS] [-k INDEX] [-q] [-o FILE]
//   -n  polynomial order                -a  alpha > -1: integer, fraction P/Q or decimal (default 0)
//   -b  beta  > -1, same syntax (default: beta = alpha; then only the positive zeros are computed, by symmetry)
//   -d  target decimal digits (100)     -B  fixed-point bits of the certificate (default: target bits + 64)
//   -k  certify only the root with index k (0 = largest)      -q  summary only     -o  write roots to file
```
In the "Method" paragraph replace `the eigenvalues of the tridiagonal recurrence matrix J_n` with `the eigenvalues of the tridiagonal Jacobi matrix J_n (diagonal a_k, off-diagonal b_k; a_k = 0 for alpha = beta)`, and in the "Certificate" paragraph replace `for the symmetric J_n with off-diagonals b_i = sqrt(nu_{i+2}),` with `for the symmetric tridiagonal J_n,`. Add after the Bruns sentence: `Completeness for alpha != beta: n pairwise disjoint enclosures, in decreasing order, hold the n distinct eigenvalues.` Replace "(half-up)" with "(half away from zero)".

In `usage()` change the format string to
`"usage: %s -n N [-a P/Q] [-b P/Q] [-d DIGITS] [-B BITS] [-k INDEX] [-q] [-o FILE]\n"`.

- [x] **Step 2: Parse `-b` and choose the mode in `run()`**

Replace the beginning of `run()` from `const char* astr = "0";` through the line `if (k >= m) { errorf("-k must be in [0, %ld)\n", m); return 2; }` and the `aq` parsing block, i.e. everything up to (not including) `bool out_existed = false, out_special = false;`, with:

```cpp
    const char* astr = "0"; const char* bstr = NULL;
    const long N_MAX = LONG_MAX / 4, D_MAX = 100000000, B_MAX = 400000000;   // keeps 2n+1, precisions, 2B in range
    for (int i = 1; i < argc; i++) {
        const char* opt = argv[i];
        if (!strcmp(opt, "-q")) { quiet = true; continue; }
        if (i + 1 >= argc) return usage(argv[0]);
        const char* val = argv[++i];
        if      (!strcmp(opt, "-n")) { if (!get_long(opt, val, 2, N_MAX, &n)) return 2; }
        else if (!strcmp(opt, "-a")) astr = val;
        else if (!strcmp(opt, "-b")) bstr = val;
        else if (!strcmp(opt, "-d")) { if (!get_long(opt, val, 1, D_MAX, &digits)) return 2; }
        else if (!strcmp(opt, "-B")) { if (!get_long(opt, val, 1, B_MAX, &Bopt)) return 2; }
        else if (!strcmp(opt, "-k")) { if (!get_long(opt, val, 0, LONG_MAX, &k)) return 2; }
        else if (!strcmp(opt, "-o")) outfile = val;
        else return usage(argv[0]);
    }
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
    Coeffs co(n, aq, bq);                                            // symmetric: alpha = beta, positive zeros only
    long m = co.symmetric ? n / 2 : n;
    if (k >= m) { errorf("-k must be in [0, %ld)\n", m); mpq_clears(aq, bq, NULL); return 2; }
```

Then replace the block that starts with `std::string acanon(` and ends with `mpq_clears(aq, bq, NULL);` (from Task 4/5) with:

```cpp
    auto canon = [](const mpq_t v) {
        std::string s(mpz_sizeinbase(mpq_numref(v), 10) + mpz_sizeinbase(mpq_denref(v), 10) + 3, '\0');
        mpq_get_str(&s[0], 10, v); s.resize(strlen(s.c_str())); return s;
    };
    std::string params = "a=" + canon(aq) + (co.symmetric ? "" : " b=" + canon(bq));
    double alpha = mpq_get_d(aq), beta = mpq_get_d(bq);
    int cheb = 0;                                                    // exact Chebyshev starts: alpha = beta = -1/2, 1/2
    if (co.symmetric && mpz_cmp_ui(mpq_denref(aq), 2) == 0 && mpz_cmp_si(mpq_numref(aq), -1) == 0) cheb = -1;
    if (co.symmetric && mpz_cmp_ui(mpq_denref(aq), 2) == 0 && mpz_cmp_si(mpq_numref(aq), 1) == 0) cheb = +1;
    bool a_is_zero = co.symmetric && mpq_sgn(aq) == 0;              // Legendre: Bruns' isolation available
    mpq_clears(aq, bq, NULL);
```

Also fix the `-o` error return in the probe block: `mpq_clear(aq); return 2;` → the probe now runs after `mpq_clears(aq, bq, NULL)`? No: keep the order of the current code — the `-o` probe block comes BEFORE the `canon`/`Coeffs` usage in the current file. Since `Coeffs co` is now constructed before the probe, change the probe's error return from `mpq_clear(aq); return 2;` to `mpq_clears(aq, bq, NULL); return 2;`.

- [x] **Step 3: Completeness for the general case, and the summary line**

In `assess`, change
`                if (mpq_sgn(x) <= 0) { complete = false; mark[j] = 1; }`
to
`                if (co.symmetric && mpq_sgn(x) <= 0) { complete = false; mark[j] = 1; }   // positive zeros only`
and update the comment `// candidates are in decreasing order of the root (index 0 largest)` to `// enclosures in decreasing order (index 0 largest), pairwise disjoint: n distinct eigenvalues`.

In the summary `mpfr_printf`, replace `"n=%ld a=%s digits=%ld ..."` and its `acanon.c_str()` argument with `"n=%ld %s digits=%ld ..."` and `params.c_str()`.

- [x] **Step 4: Compile strictly, build, run everything**

Strict compile: expected no warnings. Build.

Run: `python -m unittest discover -s tests -t . -v 2>&1 | tail -15`
Expected: all tests pass (`OK`), including `test_symmetric` (golden files unchanged, `-b` equal to `-a` identical), `test_general` and `test_cli`. `test_general` takes a few minutes because of the grid and the n = 2000 cases.

If `test_reflection` fails on a value pair like `0.5` vs `-0.5` for α+β = 0 at d = 1: that is a tie decided by `resolve_tie`; check Task 8 Step 2 (`mpz_sgn(lo) >= 0`) before anything else.

- [x] **Step 5: Spot-check by hand**

Run: `cmake-build-release/JacobiRoots.exe -n 5 -a 0 -b 2 -d 20`
Expected: five lines `root[0]` … `root[4]`, the last two negative, summary `n=5 a=0 b=2 digits=20 ... roots=5 ... COMPLETE_ENCLOSURE`, exit 0.

Run: `cmake-build-release/JacobiRoots.exe -n 5 -a 2 -b 0 -d 20`
Expected: the same five values with signs flipped and in reverse order.

- [x] **Step 6: Commit**

```bash
git add main.cpp
git commit -m "Support general Jacobi polynomials: -b beta, all n zeros, general completeness proof" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 10: Verification and hand-off

Execution notes: the original implementation used Linux CMake/GCC in place of the
Windows/CLion commands below and pushed `claude/kind-einstein-avzmxs`. Windows builds,
portable goldens, CTest registration and retained verification tools were added in the
2026-10-06 audit follow-up. See [repeatable verification](../../verification.md) for
current commands and saved results. The checked steps record completion with these
documented adaptations.

**Files:**
- Modify: `docs/superpowers/specs/2026-09-25-general-jacobi-design.md` (only if the implementation deviated)

- [x] **Step 1: Timing check (no regression for the symmetric case, about 2x for the general case)**

Run each twice and take the second:
```bash
cmake-build-release/JacobiRoots.exe -n 2000 -d 100 -q
cmake-build-release/JacobiRoots.exe -n 1000 -a 0 -b 1 -d 100 -q
cmake-build-release/JacobiRoots.exe -n 1000000 -k 0 -a 3/2 -d 20 -q
```
Expected: the first about 5 s (as before this work), the second about 2.5 s (1000 roots), the third about 3 s. A symmetric run more than 10% slower than before this work is a defect (look for a missing `co.symmetric` shortcut).

- [x] **Step 2: Debug build and CLion**

Run: `"/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin/cmake.exe" --build cmake-build-debug`
Expected: builds without warnings; `cmake-build-debug/JacobiRoots.exe -n 6 -b 1 -d 10` prints six certified roots.

- [x] **Step 3: Adversarial verification workflow**

Run the same kind of workflow as in the earlier rounds (two independent verifiers with skeptics):
(a) numerics — a separately written exact checker (C++/GMP or Python; `tests/jacobi_check.py` may only be used as a cross-check) over a wide (α, β, n, d) grid, reflection, closed forms, and exact ties. Use supported orders (`-n` ≥ 2): for n = 2, α = 7/10 and β = −1/2, the zeros are exactly 1/4 and −23/28, so at d = 1 `root[0]` must print `0.3`. With α and β exchanged, `root[1]` is −1/4 and must print `-0.3`. Check both all-roots and `-k` modes;
(b) code review of the diff for rigor: rounding directions with the diagonal, sign handling of negative centres, the `-k` range and the summary line.
Fix anything confirmed, re-run the test suite, commit.

- [x] **Step 4: Update the spec if anything deviated, then commit and push the branch**

```bash
git push -u origin general-jacobi
```

Then report: what changed, test results, timings, and the command to try, e.g.
`& "C:/Users/rezoc/CLionProjects/JacobiRoots/cmake-build-release/JacobiRoots.exe" -n 10 -a 0 -b 1/2 -d 30`.
