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
