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

    def test_extreme_parameters(self):
        # zeros clustered within about 1/alpha of -1 or +1, and parameters within 10^-700 of -1 (used to hang)
        big, tiny = 10 ** 20, Fraction(1, 10 ** 700)
        near = '%d/%d' % ((tiny - 1).numerator, (tiny - 1).denominator)
        both = ['%d/%d' % (f.numerator, f.denominator) for f in (Fraction(-1) + Fraction(c, 10 ** 400) for c in (1, 3))]
        for a, b, n, d in ((str(big), '0', 6, 30), ('0', str(big), 6, 30), (str(10 ** 400), '1', 4, 10),
                           ('0', near, 4, 10), (near, '5', 9, 12), (both[0], both[1], 4, 10)):   # both: b_2 tiny
            with self.subTest(a=a[:12], b=b[:12], n=n):
                roots, _ = self.check(a, b, n, d)
                self.assertEqual(len(roots), n)
        self.check(str(big), '-1/2', 50, 20, ['-k', '7'])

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
