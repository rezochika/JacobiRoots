"""Gauss-Jacobi quadrature weights (-w): known values, format, statuses, refinement, and independent oracles."""
import pathlib
import re
import tempfile
import unittest
from fractions import Fraction

from tests.harness import run, parse, parse_weights
from tests.jacobi_check import (check_output, check_weight, check_moments, full_rule, round_sig, parse_weight, _zero_bracket,
                                jacobi_value_and_derivative, szego_ratio, mu0_bounds)
from tests.make_golden import GOLDEN, WEIGHT_CASES, record


def run_w(*args):
    """(exit code, stdout, stderr, roots, weights, summary, status) of one run."""
    rc, so, se = run(*args)
    roots, summary, status = parse(so)
    return rc, so, se, roots, parse_weights(so), summary, status


def values(rows):
    return [row[1] for row in rows]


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

    def test_single_root_weights_match_all_roots(self):
        for n, a, b in [(6, '7/3', '-1/4'), (7, '1/2', '1/2'), (9, '0', '0'), (8, '3/2', '3/2'), (5, '-99/100', '1/2')]:
            rc, _, _, _, ref, _, status = run_w('-n', n, '-a', a, '-b', b, '-d', 20, '-w')
            self.assertEqual((rc, status), (0, 'COMPLETE_ENCLOSURE'))        # the reference weights are certified
            all_w = values(ref)
            m = n // 2 if a == b else n
            for k in range(m):
                with self.subTest(n=n, a=a, b=b, k=k):
                    rc, _, _, _, weights, _, status = run_w('-n', n, '-a', a, '-b', b, '-d', 20, '-w', '-k', k)
                    self.assertEqual(rc, 0, status)
                    self.assertEqual(values(weights), [all_w[k]])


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
        # the -o checks come first: an unwritable file is reported, not the range
        with tempfile.TemporaryDirectory() as tmp:
            out = str(pathlib.Path(tmp) / 'missing' / 'w.txt')
            self.assertEqual(run('-n', '5', '-a', '100000000', '-b', '0', '-w', '-o', out),
                             (2, '', 'cannot write %s: no such directory\n' % out))

    def test_classical_mu0_is_fast_at_high_precision(self):
        # closed forms for integer and half-integer alpha, beta; MPFR's lnGamma would take about 40 s here
        for args in [('-a', '-1/2'), ('-a', '3', '-b', '1'), ('-a', '0', '-b', '-1/2')]:
            with self.subTest(args=args):
                rc, so, _ = run('-n', '2', *args, '-d', '10000', '-w', '-q', timeout=5)
                self.assertEqual(rc, 0, so)

    def test_huge_parameter_with_a_small_general_one_is_refused_fast(self):
        # each lnGamma term at its own precision: lnGamma(4/3) is not evaluated at the more than 33,000 bits that
        # lnGamma(10^10000) needs (that took about 38 s)
        self.assertEqual(run('-n', '5', '-a', '1' + '0' * 10000, '-b', '1/3', '-d', '10', '-w', timeout=10),
                         (2, '', '-w: the weights are out of range for these parameters\n'))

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
        # DIGITS_NOT_CERTIFIED takes precedence over WEIGHTS_NOT_CERTIFIED, in all-roots and in -k mode
        for args, d in [(('-n', '50', '-d', '30', '-B', '100'), 30),
                        (('-n', '30', '-a', '0', '-b', '1', '-d', '15', '-B', '40', '-k', '7'), 15)]:
            with self.subTest(args=args):
                rc, _, se, _, _, _, status = run_w(*args, '-w')
                self.assertEqual((rc, status), (1, 'DIGITS_NOT_CERTIFIED'))
                self.assertIn('does not fix decimal %d' % d, se)
                self.assertIn('does not fix significant digit %d' % d, se)

    def test_unproven_indices_print_no_weights(self):
        rc, so, se, _, weights, summary, status = run_w('-n', '4', '-d', '5', '-k', '0', '-B', '1', '-w')
        self.assertEqual((rc, status), (1, 'BRUNS_AND_STURM_FAILED'))
        self.assertEqual(weights, [])
        self.assertIn('weights not computed: the root indices are not proven', se)
        self.assertEqual((summary['weights'], summary['max_weight_relradius<']), ('0', 'inf'))
        rc, so, se = run('-n', '4', '-d', '5', '-k', '0', '-B', '1', '-w', '-q')          # -q keeps the diagnostic
        self.assertEqual((rc, parse(so)[2]), (1, 'BRUNS_AND_STURM_FAILED'))
        self.assertIn('weights not computed: the root indices are not proven', se)
        self.assertEqual(len(so.splitlines()), 1)                                         # the summary only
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
        # the 2^(+-2^24) cap from both sides: mu_0 = 2^(a+1) / (a+1) near 2^(2^24 - 239) is certified (about 0.5 s), near
        # 2^(2^24 + 7) refused
        rc, so, _ = run('-n', '2', '-a', '16777000', '-b', '0', '-d', '10', '-w', '-q')
        self.assertEqual((rc, parse(so)[2]), (0, 'COMPLETE_ENCLOSURE'))
        self.assertEqual(run('-n', '2', '-a', '16777246', '-b', '0', '-d', '10', '-w', '-q'),
                         (2, '', '-w: the weights are out of range for these parameters\n'))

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
        # the deficit raise: B' = 130 + 68 + 16 bits and one extra step (without it, the +64 ladder step: 194 bits, 4 steps)
        self.assertEqual((summary['bits'], summary['B'], summary['max_newton_steps']), ('214', '214', '5'))

    def test_single_root_near_minus_one(self):
        args = ('-n', '5', '-a', '-0.' + '9' * 30, '-b', '0', '-d', '10', '-w')
        self.assertEqual(values(run_w(*args)[4])[0], '1.000000000e+30')
        rc, _, _, _, weights, _, status = run_w(*args, '-k', '0')
        self.assertEqual((rc, status, values(weights)), (0, 'ISOLATED_BY_STURM', ['1.000000000e+30']))

    def test_golden_outputs(self):
        for name, args, with_file in WEIGHT_CASES:
            with self.subTest(case=name):
                expected = (GOLDEN / (name + '.txt')).read_text(encoding='utf-8')
                self.assertEqual(record(name, args, with_file), expected)

    def test_undecided_single_root_weight(self):
        # a small fixed -B: the zero is certified and its index proven, but the weight has no enclosure
        for k, B, why in [(0, '5', 'no gap to the other zeros proven'),
                          (7, '7', 'rho/delta >= 1/||v||: the eigenvector bound is void')]:
            with self.subTest(k=k):
                rc, so, se, _, weights, summary, status = run_w('-n', '8', '-a', '1/2', '-b', '1/3', '-k', k, '-d', '1', '-B', B, '-w')
                self.assertEqual((rc, status, weights), (1, 'WEIGHTS_NOT_CERTIFIED', [(k, 'undecided', None)]))
                self.assertIn('weight[%d]: no enclosure (%s)\n' % (k, why), se)
                self.assertEqual((summary['weights'], summary['max_weight_relradius<']), ('1', 'inf'))

    def test_enclosed_single_root_weight(self):
        # a small fixed -B leaves the -k weight enclosure wider than the printed digits: the printed value and radius
        # must contain the true weight (Szego's formula, exact mu_0), and the enclosure's width is pinned
        def true_weight(n, a, b, k):
            lo, hi = _zero_bracket(n, a, b, k, Fraction(1, 2 ** 200))
            out = []
            for x in (lo, hi):
                _, dp = jacobi_value_and_derivative(n, a, b, x)
                out += [szego_ratio(n, a, b) * m / ((1 - x * x) * dp * dp) for m in mu0_bounds(a, b)]
            return out

        def assert_contains(n, a, b, k, d, text, radius):
            parsed = parse_weight(text, d)
            self.assertIsNotNone(parsed, 'weight[%d] = %s is not %d significant digits' % (k, text, d))
            value, r = parsed[1], Fraction(radius)
            for v in true_weight(n, a, b, k):
                self.assertTrue(value - r <= v <= value + r, '%s +- %s misses the weight %.10f' % (text, radius, v))

        # (8, 0, 1): the gap from Sturm counts; Legendre n = 9: Bruns' gap
        for n, a, b, k, B, rel in [(8, 0, 1, 0, 8, '4.23e+01'), (8, 0, 1, 3, 8, '1.59e-01'), (8, 0, 1, 6, 8, '1.49e+00'),
                                   (8, 0, 1, 7, 8, '2.78e+01'), (9, 0, 0, 0, 12, '1.75e-01'), (9, 0, 0, 1, 12, '3.89e-02')]:
            with self.subTest(n=n, a=a, b=b, k=k):
                rc, so, se, _, weights, _, status = run_w('-n', n, '-a', a, '-b', b, '-k', k, '-d', 30, '-B', B, '-w')
                self.assertEqual((rc, status, [w[0] for w in weights]), (1, 'DIGITS_NOT_CERTIFIED', [k]))
                assert_contains(n, a, b, k, 30, weights[0][1], weights[0][2])
                self.assertIn('weight[%d]: the certified enclosure (relative radius %s) does not fix significant digit 30\n'
                              % (k, rel), se)
                if (n, k) == (8, 3):                     # an undecided weight is printed as its enclosure's midpoint, rounded
                    self.assertIn('weight[3] = 4.28535767886351715948437561636e-01  radius <= 5.88e-02\n', so)
        # decided digits, undecided weight: WEIGHTS_NOT_CERTIFIED, and the radius still holds the weight 0.4241894377...
        rc, so, se, _, weights, _, status = run_w('-n', 8, '-a', 0, '-b', 1, '-k', 3, '-d', 2, '-B', 9, '-w')
        self.assertEqual((rc, status, weights), (1, 'WEIGHTS_NOT_CERTIFIED', [(3, '4.2e-01', '3.42e-02')]))
        assert_contains(8, 0, 1, 3, 2, '4.2e-01', '3.42e-02')
        self.assertIn('weight[3]: the certified enclosure (relative radius 7.39e-02) does not fix significant digit 2\n', se)

    def test_weight_diagnostics_are_capped(self):
        # 25 undecided weights: five diagnostics, then the count of the others
        rc, so, se = run('-n', '50', '-d', '30', '-B', '110', '-w', '-q')
        self.assertEqual((rc, parse(so)[2]), (1, 'WEIGHTS_NOT_CERTIFIED'))
        lines = se.splitlines()
        self.assertEqual(len([line for line in lines if line.startswith('weight[')]), 5)
        for line in lines[:5]:
            self.assertRegex(line, r'^weight\[\d+\]: the certified enclosure \(relative radius \S+\) does not fix significant '
                                   r'digit 30$')
        self.assertEqual(lines[5:], ['... and 20 more'])


try:
    import flint
except ImportError:
    flint = None


@unittest.skipUnless(flint, 'python-flint is not installed (optional Arb comparison)')
class ArbComparison(unittest.TestCase):
    def test_legendre_weights_digit_for_digit(self):
        prec = flint.ctx.prec
        try:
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
                            parsed = parse_weight(text, d)
                            self.assertIsNotNone(parsed, text)                  # 'undecided' fails here, not as a TypeError
                            self.assertEqual(parsed[0], round_sig(m - r, d))
                self.assertEqual(compared, len(weights))   # prec leaves Arb's balls about 20 digits tighter than d needs
        finally:
            flint.ctx.prec = prec


if __name__ == '__main__':
    unittest.main()
