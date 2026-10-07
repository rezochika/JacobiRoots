import unittest
from fractions import Fraction

from tests.jacobi_check import parse_rational, common, count_above, is_zero, round_away, check_root, check_output
from tests.jacobi_check import (szego_ratio, mu0_bounds, round_sig, parse_weight, check_weight, moments_exact,
                                normalized_moments, check_moments, full_rule, PI120, SQRT2_BOUNDS)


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

    def test_check_root_requires_stdout_decimal_format(self):
        # The largest P_2^(0,1) zero is (1 + sqrt(6))/5: at d=1 its text must be 0.7.
        self.assertEqual(check_root(2, Fraction(0), Fraction(1), 0, '0.7', '0.02', 1), [])
        self.assertTrue(check_root(2, Fraction(0), Fraction(1), 0, '0.69', '0.001', 1))
        for value in ('0.69', '0.70', '0', '.7', '0.', '+0.7', '00.7', '7e-1', ' 0.7', '0.7 ', 'bad'):
            with self.subTest(value=value):
                self.assertTrue(check_root(2, Fraction(0), Fraction(1), 0, value, '0.02', 1))
        self.assertEqual(check_root(3, Fraction(0), Fraction(0), 1, '0.0', '0.01', 1), [])
        self.assertTrue(check_root(3, Fraction(0), Fraction(0), 1, '-0.0', '0.01', 1))

    def test_check_output_requires_all_indices_in_order(self):
        # P_2^(7/10,-1/2) has exact roots 1/4 and -23/28.
        roots = [(0, '0.3', '0.05'), (1, '-0.8', '0.03')]
        self.assertEqual(check_output(2, Fraction(7, 10), Fraction(-1, 2), roots, 1), [])
        for invalid in ([], roots[:1], roots[1:], roots[::-1], [roots[0], roots[0]]):
            with self.subTest(roots=invalid):
                self.assertTrue(check_output(2, Fraction(7, 10), Fraction(-1, 2), invalid, 1))

    def test_check_output_preserves_symmetric_and_single_root_modes(self):
        self.assertEqual(check_output(2, Fraction(13, 2), Fraction(13, 2), [(0, '0.3', '0.05')], 1), [])
        single = [(1, '-0.8', '0.03')]
        self.assertEqual(check_output(2, Fraction(7, 10), Fraction(-1, 2), single, 1, expected_indices=[1]), [])
        for invalid in ([], [(0, '0.3', '0.05')], single + single, [(2, '-0.8', '0.03')]):
            with self.subTest(roots=invalid):
                self.assertTrue(check_output(2, Fraction(7, 10), Fraction(-1, 2), invalid, 1, expected_indices=[1]))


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
        lo, hi = mu0_bounds(0, Fraction(-1, 2))                               # 2 sqrt(2)
        self.assertTrue(lo < hi and lo == 2 * SQRT2_BOUNDS[0])
        self.assertEqual(mu0_bounds(Fraction(5, 2), 1), mu0_bounds(1, Fraction(5, 2)))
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

    def test_sum_rule(self):
        # Chebyshev T, n = 4, d = 10 (the program's lines): check_weight is always inconclusive here and the normalized
        # moments cannot see a common scale error; the sum rule against mu_0 = pi can
        a = Fraction(-1, 2)
        roots = [(0, '0.9238795325', '1.13e-11'), (1, '0.3826834324', '3.50e-11')]
        good = [(0, '7.853981634e-01', '2.56e-12'), (1, '7.853981634e-01', '2.56e-12')]
        self.assertEqual(check_moments(full_rule(roots, good, True), a, a, 4), [])
        scaled = [(l, '7.853982419e-01', r) for l, _, r in good]                     # times 1 + 1e-7
        fails = check_moments(full_rule(roots, scaled, True), a, a, 4)
        self.assertEqual(len(fails), 1, fails)
        self.assertTrue(fails[0].startswith('sum rule: '), fails)


if __name__ == '__main__':
    unittest.main()
