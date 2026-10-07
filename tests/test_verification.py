"""Self-tests of the retained, independently derived adversarial verifier."""
import unittest
from fractions import Fraction as F

from tests.verify_adversarial import JacobiVerifier, jacobi_polynomial, tie_parameters, significant
from tests.benchmark import selected_wall, regression_percent


class AdversarialVerifierSelfTest(unittest.TestCase):
    def test_classical_polynomials_from_direct_expansion(self):
        self.assertEqual(jacobi_polynomial(0, F(0), F(0)), [F(1)])
        self.assertEqual(jacobi_polynomial(1, F(1), F(3)), [F(-1), F(3)])
        self.assertEqual(jacobi_polynomial(2, F(0), F(0)), [F(-1, 2), F(0), F(3, 2)])
        self.assertEqual(jacobi_polynomial(3, F(0), F(0)), [F(0), F(-3, 2), F(0), F(5, 2)])
        self.assertEqual(jacobi_polynomial(2, F(1), F(0)), [F(-1, 2), F(1), F(5, 2)])

    def test_sturm_strict_counts_and_zero_endpoint(self):
        verifier = JacobiVerifier(3, F(0), F(0))
        self.assertEqual(verifier.count_above(F(-1)), 3)
        self.assertEqual(verifier.count_above(F(1)), 0)
        self.assertEqual(verifier.count_above(F(0)), 1)
        self.assertEqual(verifier.count_at_least(F(0)), 2)
        self.assertEqual(verifier.count_above(F('0.7745966691')), 1)
        self.assertEqual(verifier.count_above(F('0.7745966693')), 0)

    def test_constructed_ties_are_exact_and_round_away(self):
        for digits in (1, 10, 100):
            a, b, tie = tie_parameters(digits)
            for alpha, beta, point, index in ((a, b, tie, 0), (b, a, -tie, 1)):
                verifier = JacobiVerifier(2, alpha, beta)
                self.assertEqual(verifier.evaluate(point), 0)
                self.assertEqual(verifier.count_above(point), index)
                value = ('-' if point < 0 else '') + '0.' + '0' * (digits - 1) + '1'
                row = (index, value, str(tie))
                self.assertEqual(verifier.check_rows([row], digits, [index]), [])
                rounded_toward_zero = (index, '0.' + '0' * digits, str(tie))
                self.assertTrue(verifier.check_rows([rounded_toward_zero], digits, [index]))

    def test_accepts_independently_known_quadratic_roots(self):
        # P_2^(1,0) = (5 x^2 + 2 x - 1)/2; roots (-1 +/- sqrt(6))/5.
        verifier = JacobiVerifier(2, F(1), F(0))
        self.assertEqual(verifier.check_rows(self.quadratic_rows(), 10, [0, 1]), [])

    @staticmethod
    def quadratic_rows():
        return [(0, '0.2898979486', '5e-11'), (1, '-0.6898979486', '5e-11')]

    def test_mutations_are_rejected(self):
        verifier = JacobiVerifier(2, F(1), F(0))
        valid = self.quadratic_rows()
        mutations = {
            'wrong width': [(0, '0.289897949', '1e-8'), valid[1]],
            'wrong rounding': [(0, '0.2898979485', '1e-8'), valid[1]],
            'wrong index': [(1, valid[0][1], '5e-11'), (0, valid[1][1], '5e-11')],
            'too small radius': [(0, valid[0][1], '1e-11'), valid[1]],
            'negative radius': [(0, valid[0][1], '-1'), valid[1]],
            'missing root': valid[:1],
            'duplicate root': [valid[0], valid[0]],
        }
        for name, rows in mutations.items():
            with self.subTest(mutation=name):
                self.assertTrue(verifier.check_rows(rows, 10, [0, 1]))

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

    def test_significant_beyond_4300_digits(self):
        # Szego values at a twice-refined bracket (n = 8, d = 100) carry about 5800 digits; str() refuses more than 4300
        self.assertEqual(significant(F(10 ** 5000 + 1, 3), 3), (333, 4999))
        self.assertEqual(significant(F(1, 3) + F(1, 2 ** 20000), 5), (33333, -1))
        self.assertEqual(significant(F('9.995e-3'), 3), (100, -2))

    def test_rounding_to_zero_has_open_tie_endpoints(self):
        verifier = JacobiVerifier(1, F(0), F(0))
        self.assertEqual(verifier.check_rows([(0, '0.0', '0')], 1, [0]), [])
        self.assertTrue(verifier.check_rows([(0, '-0.0', '0')], 1, [0]))


class BenchmarkSelfTest(unittest.TestCase):
    def test_selection_excludes_the_first_warmup_run(self):
        self.assertEqual(selected_wall([{'wall_seconds': 100}, {'wall_seconds': 12}, {'wall_seconds': 14}]), 13)

    def test_regression_uses_relative_wall_time(self):
        self.assertAlmostEqual(regression_percent(12, 10), 20)
        self.assertAlmostEqual(regression_percent(9, 10), -10)


if __name__ == '__main__':
    unittest.main()
