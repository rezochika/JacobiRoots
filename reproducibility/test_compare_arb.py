"""Unit tests for the exact helpers of reproducibility/compare_arb.py (and, if python-flint is installed, its two
reference routes on tiny cases with known answers).

    python -m unittest reproducibility.test_compare_arb -v
"""
import copy
import unittest
from fractions import Fraction as F
from unittest.mock import patch

from reproducibility import compare_arb as ca

try:
    import flint  # noqa: F401
    HAVE_FLINT = True
except ImportError:
    HAVE_FLINT = False

# JacobiRoots 5fb6e43: -n 5 -d 12 -w
JR_N5 = """root[0] = 0.906179845939  radius <= 3.37e-13
weight[0] = 2.36926885056e-01  radius <= 1.90e-13
root[1] = 0.538469310106  radius <= 3.17e-13
weight[1] = 4.78628670499e-01  radius <= 3.67e-13
root[2] = 0.000000000000  radius <= 0.00e+00
weight[2] = 5.68888888889e-01  radius <= 1.12e-13
n=5 a=0 digits=12 bits=78 B=142 roots=3 max_newton_steps=2 max_radius<=3.37e-13 newton=0.00s certificate=0.00s weights=3 max_weight_relradius<=7.99e-13 COMPLETE_ENCLOSURE
"""

# Gauss-Legendre n = 5, exact: nodes 0, +-sqrt(5 -+ 2 sqrt(10/7)) / 3, weights 128/225, (322 +- 13 sqrt 70) / 900.
# Reference balls: tight rational brackets of the true values (|error| < 1e-30), rounded values from them.
LEG5 = {0: (F('0.906179845938663992797626878299'), F('0.236926885056189087514264040720')),
        1: (F('0.538469310105683091036314420700'), F('0.478628670499366468041291514836')),
        2: (F(0), F(128, 225))}


def leg5_reference(d=12):
    eps = F(1, 10 ** 30)
    nodes, weights = {}, {}
    for l, (x, w) in LEG5.items():
        xl, xh = (x, x) if x == 0 else (x - eps, x + eps)
        wl, wh = (w, w) if l == 2 else (w - eps, w + eps)
        nodes[l] = (ca.fixed_string(ca.decide_node(xl, xh, d), d), xl, xh)
        weights[l] = (ca.sig_string(*ca.decide_weight(wl, wh, d), d), wl, wh)
    return {'nodes': nodes, 'weights': weights}


class RoundingTest(unittest.TestCase):
    def test_round_dec_half_away(self):
        self.assertEqual(ca.round_dec(F(1, 4), 1), 3)            # exact tie, away from zero
        self.assertEqual(ca.round_dec(F(-1, 4), 1), -3)
        self.assertEqual(ca.round_dec(F(13, 20), 1), 7)          # 0.65 -> 0.7
        self.assertEqual(ca.round_dec(F(249999, 10 ** 6), 1), 2)
        self.assertEqual(ca.round_dec(F(-1, 3), 3), -333)
        self.assertEqual(ca.round_dec(F(2, 3), 0), 1)
        self.assertEqual(ca.round_dec(F(-1, 10 ** 9), 5), 0)

    def test_fixed_string(self):
        self.assertEqual(ca.fixed_string(3, 1), '0.3')
        self.assertEqual(ca.fixed_string(-3, 1), '-0.3')
        self.assertEqual(ca.fixed_string(0, 3), '0.000')
        self.assertEqual(ca.fixed_string(5, 3), '0.005')
        self.assertEqual(ca.fixed_string(-12345, 2), '-123.45')
        self.assertEqual(ca.fixed_string(7, 0), '7')

    def test_floor_log10(self):
        for q, e in ((F(1000), 3), (F(999), 2), (F(1), 0), (F(1, 1000), -3), (F(1, 1001), -4), (F(10 ** 50 + 1), 50)):
            self.assertEqual(ca._floor_log10(q), e, q)

    def test_round_sig(self):
        self.assertEqual(ca.round_sig(F(9995, 1000), 3), (100, 1))          # carry 9.995 -> 1.00e+01
        self.assertEqual(ca.sig_string(*ca.round_sig(F(9995, 1000), 3), 3), '1.00e+01')
        self.assertEqual(ca.sig_string(*ca.round_sig(F(1, 3), 5), 5), '3.3333e-01')
        self.assertEqual(ca.sig_string(*ca.round_sig(F(5, 2), 1), 1), '3e+00')     # tie, away from zero
        self.assertEqual(ca.sig_string(*ca.round_sig(F(1, 8), 2), 2), '1.3e-01')   # 0.125 tie
        self.assertEqual(ca.sig_string(*ca.round_sig(F(100), 3), 3), '1.00e+02')
        self.assertEqual(ca.sig_string(*ca.round_sig(F(1, 10 ** 120), 3), 3), '1.00e-120')
        self.assertEqual(ca.sig_string(*ca.round_sig(F(128, 225), 12), 12), '5.68888888889e-01')
        with self.assertRaises(ValueError):
            ca.round_sig(F(0), 3)

    def test_parse_sig_and_counts(self):
        self.assertEqual(ca.parse_sig('1.428571429e+01'), F(1428571429, 10 ** 8))
        self.assertEqual(ca.parse_sig('4.000000000e+00'), 4)
        self.assertEqual(ca.parse_sig('2.5e-120'), F(25, 10 ** 121))
        self.assertEqual(ca.sig_digit_count('1.428571429e+01'), 10)
        self.assertEqual(ca.decimal_places('-0.3333'), 4)
        m, e = ca.round_sig(F(22, 7), 15)
        self.assertEqual(ca.parse_sig(ca.sig_string(m, e, 15)), ca.sig_value(m, e, 15))

    def test_decide(self):
        self.assertEqual(ca.decide_node(F(1234, 10 ** 4), F(1236, 10 ** 4), 2), 12)
        self.assertIsNone(ca.decide_node(F(124, 1000), F(126, 1000), 2))          # straddles 0.125
        self.assertIsNone(ca.decide_node(None, F(1), 2))
        self.assertEqual(ca.decide_weight(F(1234, 10 ** 4), F(1236, 10 ** 4), 2), (12, -1))
        self.assertIsNone(ca.decide_weight(F(0), F(1, 10), 2))                     # lower end not positive
        self.assertIsNone(ca.decide_weight(F(-1, 10), F(1, 10), 2))
        self.assertIsNone(ca.decide_weight(F(9994, 1000), F(9996, 1000), 3))      # straddles 9.995

    def test_dyadic_and_prec(self):
        self.assertEqual(ca.dyadic(3, -2), F(3, 4))
        self.assertEqual(ca.dyadic(-5, 3), -40)
        self.assertEqual(ca.prec0(100), 363)
        self.assertEqual(ca.prec0(16), 84)
        self.assertEqual(ca.parse_rational('-1/3'), F(-1, 3))
        self.assertEqual(ca.parse_rational('0.7'), F(7, 10))
        self.assertEqual(ca.parse_rational('-0.99'), F(-99, 100))
        self.assertEqual(ca.parse_rational('3'), 3)


class JacobiTest(unittest.TestCase):
    def test_low_degrees(self):
        self.assertEqual(ca.jacobi_coefficients(2, F(0), F(0)), [F(-1, 2), 0, F(3, 2)])
        a, b = F(1, 2), F(-1, 3)
        self.assertEqual(ca.jacobi_coefficients(1, a, b), [(a - b) / 2, (a + b + 2) / 2])
        self.assertEqual(ca.primitive_integer_polynomial([F(-1, 2), 0, F(3, 2)]), [-1, 0, 3])
        self.assertEqual(ca.primitive_integer_polynomial([F(1, 2), F(-1, 3)]), [-3, 2])

    def test_exact_zeros(self):
        c = ca.jacobi_coefficients(2, F(0), F(6))          # zeros 13/15 and 1/3
        for z in (F(13, 15), F(1, 3)):
            self.assertEqual(sum(ci * z ** i for i, ci in enumerate(c)), 0)
        c = ca.jacobi_coefficients(2, F(7, 10), F(-1, 2))  # zero 1/4: the decimal tie of the related-work note
        self.assertEqual(sum(ci * F(1, 4) ** i for i, ci in enumerate(c)), 0)

    def test_leading_coefficient_and_value_at_one(self):
        for n, a, b in ((1, F(0), F(0)), (5, F(1, 2), F(-1, 3)), (8, F(1, 3), F(-1, 4)), (7, F(3, 2), F(3, 2)),
                        (6, F(-1, 2), F(-1, 2)), (4, F(-99, 100), F(1, 2))):
            c = ca.jacobi_coefficients(n, a, b)
            self.assertEqual(c[-1], ca.jacobi_leading_coefficient(n, a, b))
            binom = F(1)                                    # P_n(1) = binom(n + a, n)
            for i in range(n):
                binom = binom * (n + a - i) / (i + 1)
            self.assertEqual(sum(c), binom)

    def test_expected_indices(self):
        self.assertEqual(ca.expected_indices(5, 0, 0, 'all'), [0, 1, 2])
        self.assertEqual(ca.expected_indices(6, '3/2', '3/2', 'all'), [0, 1, 2])
        self.assertEqual(ca.expected_indices(4, '1/2', '-1/3', 'all'), [0, 1, 2, 3])
        self.assertEqual(ca.expected_indices(10 ** 6, 0, 0, 'k', 250000), [250000])


class OutputAndCrosscheckTest(unittest.TestCase):
    def jr(self, text=JR_N5, exit_code=0):
        p = ca.parse_jr_output(text)
        p['exit'] = exit_code
        return p

    def test_parse(self):
        p = self.jr()
        self.assertEqual([l for l, _, _ in p['roots']], [0, 1, 2])
        self.assertEqual(p['weights'][2], (2, '5.68888888889e-01', '1.12e-13'))
        self.assertEqual(p['status'], 'COMPLETE_ENCLOSURE')
        self.assertEqual(p['fields']['max_weight_relradius'], '7.99e-13')
        self.assertEqual(p['fields']['digits'], '12')
        q = ca.parse_jr_output('root[3] = -0.5  radius <= 1e-3\nweight[3] = undecided\nn=1 WEIGHTS_NOT_CERTIFIED\n')
        self.assertEqual(q['weights'], [(3, None, None)])
        self.assertEqual(q['status'], 'WEIGHTS_NOT_CERTIFIED')

    def test_crosscheck_passes(self):
        cc = ca.crosscheck(12, [0, 1, 2], self.jr(), leg5_reference())
        self.assertTrue(cc['passed'], cc)
        self.assertEqual((cc['nodes_agree'], cc['weights_agree'], cc['format_only']), (3, 3, 0))

    def mutated(self, old, new):
        self.assertIn(old, JR_N5)
        return ca.crosscheck(12, [0, 1, 2], self.jr(JR_N5.replace(old, new)), leg5_reference())

    def test_crosscheck_detects_node_digit(self):
        cc = self.mutated('0.538469310106', '0.538469310105')
        self.assertFalse(cc['passed'])
        self.assertIn('node digits', [p['kind'] for p in cc['problems']])

    def test_crosscheck_detects_weight_digit(self):
        cc = self.mutated('2.36926885056e-01', '2.36926885057e-01')
        self.assertFalse(cc['passed'])
        self.assertIn('weight digits', [p['kind'] for p in cc['problems']])

    def test_crosscheck_detects_weight_digit_count(self):
        cc = self.mutated('4.78628670499e-01', '4.786286705e-01')
        self.assertFalse(cc['passed'])

    def test_crosscheck_detects_bad_radius(self):
        # a node off by one unit in the last place with a radius too small to reach the true zero
        cc = self.mutated('root[1] = 0.538469310106  radius <= 3.17e-13', 'root[1] = 0.538469310107  radius <= 1.00e-15')
        kinds = [p['kind'] for p in cc['problems']]
        self.assertIn('node digits', kinds)
        self.assertIn('node enclosure disjoint from reference ball', kinds)
        self.assertFalse(cc['passed'])

    def test_crosscheck_detects_index_swap(self):
        cc = self.mutated('root[0] = 0.906179845939', 'root[1] = 0.906179845939')
        self.assertFalse(cc['passed'])
        self.assertFalse(cc['root_indices_ok'])

    def test_crosscheck_requires_certified_exit(self):
        # every digit agrees: the failure must still name its reason (problems and the report cell)
        cc = ca.crosscheck(12, [0, 1, 2], self.jr(exit_code=1), leg5_reference())
        self.assertFalse(cc['passed'])
        self.assertEqual([p['kind'] for p in cc['problems']], ['exit code'])
        text = JR_N5.replace('COMPLETE_ENCLOSURE', 'DIGITS_NOT_CERTIFIED')
        cc = ca.crosscheck(12, [0, 1, 2], self.jr(text), leg5_reference())
        self.assertFalse(cc['passed'])
        self.assertEqual(cc['problems'], [{'kind': 'status not certified', 'status': 'DIGITS_NOT_CERTIFIED'}])
        cell = ca._digits_cell({'crosscheck': cc, 'expected_count': 3})
        self.assertEqual(cell, 'NO (nodes 3/3, weights 3/3; JacobiRoots status DIGITS_NOT_CERTIFIED, exit 0)')
        cc = ca.crosscheck(12, [0, 1, 2], self.jr(JR_N5.replace('n=5 a=0', 'x=5 a=0')), leg5_reference())
        self.assertEqual(cc['problems'], [{'kind': 'status not certified', 'status': None}])  # no summary line

    def test_crosscheck_requires_complete_reference(self):
        ref = leg5_reference()
        del ref['weights'][1]
        cc = ca.crosscheck(12, [0, 1, 2], self.jr(), ref)
        self.assertFalse(cc['passed'])
        self.assertIn('reference undecided or missing', [p['kind'] for p in cc['problems']])

    def test_crosscheck_format_only_fails_and_is_shown(self):
        ref = copy.deepcopy(leg5_reference())
        s, lo, hi = ref['nodes'][2]
        ref['nodes'][2] = ('-' + s, lo, hi)                # '-0.000000000000': same value, other spelling
        cc = ca.crosscheck(12, [0, 1, 2], self.jr(), ref)
        self.assertFalse(cc['passed'])
        self.assertEqual((cc['format_only'], cc['nodes_agree']), (1, 2))
        self.assertIn('node format only', [p['kind'] for p in cc['problems']])
        self.assertIn('1 format-only', ca._digits_cell({'crosscheck': cc, 'expected_count': 3}))
        cc = self.mutated('2.36926885056e-01', '2.36926885056e-1')   # same value, exponent not two digits
        self.assertFalse(cc['passed'])
        self.assertIn('weight format only', [p['kind'] for p in cc['problems']])

    def test_malformed_output_is_a_failed_check_not_an_exception(self):
        p = ca.parse_jr_output('root[0] = 0.5\nweight[x] = 1e-01  radius <= 1e-2\nn=1 x COMPLETE_ENCLOSURE')
        self.assertEqual((p['roots'], p['weights'], len(p['unparsable'])), ([], [], 2))
        p['exit'] = 0
        cc = ca.crosscheck(12, [0, 1, 2], p, leg5_reference())
        self.assertFalse(cc['passed'])
        self.assertIn('unparsable JacobiRoots lines', [x['kind'] for x in cc['problems']])
        cc = self.mutated('radius <= 3.17e-13', 'radius <= inf')
        self.assertFalse(cc['passed'])
        self.assertEqual(cc['enclosure_unchecked'], 1)
        self.assertIn('node radius unparsable', [x['kind'] for x in cc['problems']])
        cc = self.mutated('0.538469310106', '0.53846931O106')         # not a number
        self.assertFalse(cc['passed'])
        self.assertIn('node digits', [x['kind'] for x in cc['problems']])

    def test_summary_signature_ignores_only_timers(self):
        q = JR_N5.splitlines()[-1].replace('newton=0.00s certificate=0.00s', 'newton=3.90s certificate=12.03s')
        self.assertEqual(ca.summary_signature(q), ca.summary_signature(JR_N5.splitlines()[-1]))
        self.assertNotIn('newton=', ca.summary_signature(q))
        self.assertIn('max_newton_steps=2', ca.summary_signature(q))
        self.assertNotEqual(ca.summary_signature(q.replace('max_radius<=3.37e-13', 'max_radius<=3.38e-13')),
                            ca.summary_signature(JR_N5.splitlines()[-1]))
        self.assertEqual(ca.summary_signature(None), '')


class SerialArgumentsTest(unittest.TestCase):
    def test_every_comparison_route_requests_one_worker(self):
        # Dropping -j 1 would let an all-roots case use the executable's automatic worker count.
        # The same explicit contract applies to -k, which already executes serially.
        cases = (
            ('L:21:30', ['-n', '21', '-d', '30', '-w', '-j', '1']),
            ('L:1000000:250000:50', ['-n', '1000000', '-k', '250000', '-d', '50', '-w', '-j', '1']),
            ('G:0.50:-1/3:20:50', ['-n', '20', '-a', '0.50', '-b', '-1/3', '-d', '50', '-w', '-j', '1']),
            ('S:1/3:-1/4:10000:5000:50',
             ['-n', '10000', '-a', '1/3', '-b', '-1/4', '-k', '5000', '-d', '50', '-w', '-j', '1']),
        )
        for spec, expected in cases:
            case = ca.parse_case_spec(spec)
            for quiet in (False, True):
                with self.subTest(spec=spec, quiet=quiet):
                    self.assertEqual(ca.jr_args(case, quiet), expected + (['-q'] if quiet else []))

    def test_timed_startup_baseline_requests_one_worker(self):
        # Capture the process boundary so removing -j 1 from the baseline also fails.
        # No process or optional python-flint dependency is started by this test.
        with patch.object(ca, 'run_timed', return_value={'wall': 0.01}) as run:
            baselines = ca.startup_baselines('JacobiRoots-test', reps=2)
        expected = ['JacobiRoots-test', '-n', '2', '-d', '1', '-w', '-j', '1', '-q']
        self.assertEqual([call.args[0] for call in run.call_args_list[:2]], [expected, expected])
        self.assertEqual(baselines['jacobiroots_trivial']['args'], expected[1:])


class CasesAndReportTest(unittest.TestCase):
    def test_default_grid(self):
        g = ca.default_grid()
        self.assertEqual(len(g), 5 + 3 + 16 + 8)
        self.assertEqual(len({c['id'] for c in g}), len(g))
        self.assertIn('L-k-n1000000-k250000-d50', [c['id'] for c in g])
        self.assertIn('G-a1/3-b-1/4-n100-d200', [c['id'] for c in g])
        s = ca.select_routes(g, ['S'])
        self.assertEqual([(c['n'], c['k'], c['d']) for c in s],
                         [(10 ** 4, 5000, 50), (10 ** 5, 0, 50), (10 ** 5, 50000, 50), (10 ** 6, 500000, 30),
                          (10 ** 6, 0, 100), (10 ** 7, 5000000, 20), (100, 0, 1000), (50, 0, 10000)])
        self.assertTrue(all((c['a'], c['b'], c['mode']) == ('1/3', '-1/4', 'k') for c in s))
        self.assertIn('S-a1/3-b-1/4-n10000000-k5000000-d20', [c['id'] for c in s])
        self.assertEqual(len(ca.select_routes(g, ['L', 'G'])), 24)
        self.assertEqual(ca.select_routes(g, None), g)

    def test_route_s_case_specs(self):
        c = ca.parse_case_spec('S:1/3:-1/4:10000:5000:50')
        self.assertEqual((c['route'], c['a'], c['b'], c['n'], c['k'], c['d'], c['mode']),
                         ('S', '1/3', '-1/4', 10000, 5000, 50, 'k'))
        self.assertEqual(c['id'], 'S-a1/3-b-1/4-n10000-k5000-d50')
        self.assertEqual(ca.jr_args(c, False),
                         ['-n', '10000', '-a', '1/3', '-b', '-1/4', '-k', '5000', '-d', '50', '-w', '-j', '1'])
        self.assertEqual(ca.jr_args(c, True)[-1], '-q')
        self.assertEqual(ca.expected_indices(c['n'], c['a'], c['b'], c['mode'], c['k']), [5000])
        self.assertEqual(ca.parse_case_spec('S-a1/3-b-1/4-n50-k0-d10000', ca.default_grid())['d'], 10000)
        self.assertEqual(ca.parse_case_spec('S:0:0:10:4:5')['k'], 4)               # a == b: positive zeros only
        for bad in ('S:1/3:-1/4:10:10:5', 'S:0:0:10:5:5', 'S:-1:0:10:1:5', 'S:1/3:-1/4:10:5', 'S:1/3:-1/4:1:0:5'):
            with self.assertRaises(ValueError, msg=bad):
                ca.parse_case_spec(bad)
        with self.assertRaises(ValueError):
            ca.make_case('S', 10, 5, '1/3', '-1/4')                                 # no index

    def test_case_specs(self):
        c = ca.parse_case_spec('G:1/2:-1/3:20:50')
        self.assertEqual((c['route'], c['a'], c['b'], c['n'], c['d'], c['mode']), ('G', '1/2', '-1/3', 20, 50, 'all'))
        self.assertEqual(ca.jr_args(c, True), ['-n', '20', '-a', '1/2', '-b', '-1/3', '-d', '50', '-w', '-j', '1', '-q'])
        c = ca.parse_case_spec('L:1000000:250000:50')
        self.assertEqual(ca.jr_args(c, False), ['-n', '1000000', '-k', '250000', '-d', '50', '-w', '-j', '1'])
        self.assertEqual(ca.parse_case_spec('L:21:30')['mode'], 'all')
        self.assertEqual(ca.parse_case_spec('L-all-n1000-d16', ca.default_grid())['n'], 1000)
        for bad in ('L:10:7:5', 'X:1:2', 'G:-1:0:5:5', 'L:10:0:5:1', 'L:0:5', 'G:0:1:1:5'):
            with self.assertRaises(ValueError, msg=bad):
                ca.parse_case_spec(bad)

    def test_median_and_formatting(self):
        self.assertEqual(ca.median([3, 1, 2]), 2)
        self.assertEqual(ca.median([4, 1, 2, 3]), 2.5)
        self.assertIsNone(ca.median([None]))
        self.assertEqual(ca.fmt_time(0.0272), '27.2 ms')
        self.assertEqual(ca.fmt_time(1.524), '1.52 s')
        self.assertEqual(ca.fmt_time(111.4), '111 s')
        self.assertEqual(ca.fmt_ratio(6600.4), '6,600x')
        self.assertEqual(ca.fmt_ratio(17.6), '18x')
        self.assertEqual(ca.fmt_ratio(0.512), '0.51x')
        self.assertEqual(ca.fmt_faster(26.0), 'Arb 26x')               # JacobiRoots time / Arb time = 26
        self.assertEqual(ca.fmt_faster(0.24), 'JR 4.2x')
        self.assertEqual(ca.fmt_faster(None), '-')

    def test_quiet_samples_and_cpu_per_wall(self):
        self.assertTrue(ca._quiet({'load': None}))
        self.assertTrue(ca._quiet({'load': {'quiet': True}}))
        self.assertTrue(ca._quiet({'load': {'quiet': None}}))         # load not measurable on this platform
        self.assertFalse(ca._quiet({'load': {'quiet': False}}))
        runs = [{'wall': 0.012, 'proc_cpu': 0.0}, {'wall': 0.012, 'proc_cpu': 0.0156},  # below the CPU-time ticks
                {'wall': 2.0, 'proc_cpu': 1.98}, {'wall': 3.0, 'proc_cpu': 3.0}]
        self.assertAlmostEqual(ca._cpu_per_wall(runs), 0.995)
        self.assertIsNone(ca._cpu_per_wall(runs[:2]))

    def test_startup_annotations(self):
        bl = {'jacobiroots_trivial': {'median': 0.012}, 'worker_interpreter_import_flint': {'median': 0.066}}
        su = ca.startup_annotations({'jr_wall': 0.0121, 'alt_wall': 0.085, 'alt_compute': 0.000475}, bl)
        self.assertTrue(su['jr_startup_dominated'])
        self.assertTrue(su['alt_startup_dominated'])
        self.assertIsNone(su['ratio_net_vs_compute'])                 # meaningless: JacobiRoots is mostly start-up
        su = ca.startup_annotations({'jr_wall': 0.124, 'alt_wall': 0.619, 'alt_compute': 0.512}, bl)
        self.assertFalse(su['jr_startup_dominated'] or su['alt_startup_dominated'])
        self.assertAlmostEqual(su['ratio_net_vs_compute'], (0.124 - 0.012) / 0.512)
        self.assertIsNone(ca.startup_annotations({'jr_wall': 0.1}, None)['jr_startup_dominated'])

    def test_process_breakdown(self):
        run = {'t_start': 10.0, 't_end': 10.1}
        res = {'clock': {'first': 10.03, 'entry': 10.06, 'exit': 10.095}, 't_import': 0.02, 't_import_flint': 0.015,
               't_ctypes': 0.005, 'compute': 0.01, 'exact_checks': 0.001}
        b = ca.process_breakdown(run, res)
        for k, v in (('interpreter_start', 0.03), ('harness_import', 0.03), ('other_in_worker', 0.004),
                     ('teardown', 0.005), ('process', 0.1)):
            self.assertAlmostEqual(b[k], v, msg=k)
        res['clock']['first'] = 9.0                                    # not a shared clock: no breakdown
        self.assertIsNone(ca.process_breakdown(run, res))
        self.assertIsNone(ca.process_breakdown(run, {'ok': False}))

    def test_resume_requires_same_fingerprint(self):
        case = ca.make_case('L', 21, 30)
        env = {'exe_sha256': 'e', 'harness_sha256': 'h', 'python_flint': '0.9.0', 'flint': '3.6.0',
               'worker_interpreter': 'py'}
        st = {'repeat': None, 'no_load_wait': False, 'load_threshold': 15.0, 'load_max_wait': 600.0,
              'g_refine': 'newton', 'guard_bits': 30, 'max_attempts': 9, 'timeout': 3600.0}
        fp = ca.case_fingerprint(env, st)
        old = {'cases': [{'id': case['id'], 'case': dict(case), 'passed': True, 'fingerprint': dict(fp)}]}
        self.assertIsNotNone(ca.resumable(old, case, fp))
        self.assertIsNotNone(ca.resumable(old, case, ca.case_fingerprint(env, dict(st, timeout=10.0))))
        for changed_env, changed_st in (({'harness_sha256': 'h2'}, {}), ({'flint': '3.7.0'}, {}),
                                        ({}, {'g_refine': 'reisolate'}), ({}, {'repeat': 3}),
                                        ({}, {'no_load_wait': True}), ({}, {'s_cache_steps': 0})):
            fp2 = ca.case_fingerprint(dict(env, **changed_env), dict(st, **changed_st))
            self.assertIsNone(ca.resumable(old, case, fp2), (changed_env, changed_st))
        del old['cases'][0]['fingerprint']                             # older harness: never kept
        self.assertIsNone(ca.resumable(old, case, fp))
        self.assertIsNone(ca.resumable({}, case, fp))

    def test_save_artifacts(self):
        import os
        import tempfile
        case = ca.make_case('G', 2, 10, '0', '6')
        ref = {'nodes': [[0, '0.8666666667', '0/1', '1/1'], [1, '0.3333333333', '0/1', '1/1']],
               'weights': [[0, '1.428571429e+01', '14/1', '15/1']]}
        with tempfile.TemporaryDirectory() as tmp:
            paths = ca.save_artifacts(tmp, case, 'root[0] = 0.8666666667  radius <= 1e-11\r\n', ref)
            self.assertEqual(paths['reference_product'], 'runs/G-a0-b6-n2-d10.reference.txt')
            with open(os.path.join(tmp, paths['reference_product'])) as f:
                lines = f.read().splitlines()
            self.assertEqual(lines[1:], ['0 0.8666666667 1.428571429e+01', '1 0.3333333333 undecided'])
            with open(os.path.join(tmp, paths['jacobiroots_stdout']), newline='') as f:
                self.assertEqual(f.read(), 'root[0] = 0.8666666667  radius <= 1e-11\n')

    def test_render_markdown(self):
        case = ca.make_case('G', 20, 50, '1/2', '-1/3')
        big = ca.make_case('G', 200, 50, '1/3', '-1/4')
        rec = {'id': case['id'], 'case': case, 'expected_count': 20, 'passed': True, 'not_quiet_samples': 0,
               'crosscheck': {'passed': True, 'nodes_agree': 20, 'weights_agree': 20},
               'medians': {'jr_wall': 0.02, 'alt_compute': 0.002, 'alt_wall': 0.1, 'ratio_vs_compute': 10.0,
                           'ratio_vs_process': 0.2, 'alt_construct': 0.0005, 'alt_isolate': 0.001,
                           'alt_weights': 0.0005, 'alt_refine': 0.0, 'alt_exact_checks': 0.004,
                           'run_busy_range': [7.1, 12.5], 'samples_used': [5, 5], 'samples_taken': [5, 6],
                           'alt_breakdown': {'process': 0.1, 'compute': 0.002}},
               'alt_samples': [{'prec_nodes': 197, 'prec_weights_start': 230, 'prec_weights': 230,
                                'isolate_attempts': [{}], 'weight_attempts': [{'refined': 0}]}]}
        rec2 = {'id': big['id'], 'case': big, 'expected_count': 200, 'passed': True, 'not_quiet_samples': 1,
                'crosscheck': {'passed': True, 'nodes_agree': 200, 'weights_agree': 200},
                'medians': {'jr_wall': 0.124, 'alt_compute': 0.512, 'alt_wall': 0.619,
                            'ratio_vs_compute': 0.124 / 0.512, 'ratio_vs_process': 0.124 / 0.619, 'alt_cpu_per_wall': 0.99, 'samples_used': [5, 6],
                            'samples_taken': [5, 6], 'medians_include_not_quiet': [False, True]},
                'alt_samples': [{'prec_nodes': 197, 'prec_weights_start': 464, 'prec_weights': 928,
                                 'isolate_attempts': [{}], 'weight_attempts': [{'refined': 0}, {'refined': 18}]}]}
        report = {'generated': 'now', 'environment': {'cpu': 'X', 'logical_cpus': 16},
                  'settings': {'g_refine': 'newton', 'load_threshold': 15.0, 'load_max_wait': 600.0},
                  'baselines': {'jacobiroots_trivial': {'median': 0.012, 'reps': 5},
                                'worker_interpreter_import_flint': {'median': 0.066}}, 'cases': [rec, rec2]}
        md = ca.render_markdown(report)
        self.assertIn('| G (real_roots + Szego) | 1/2 | -1/3 | 20 | all | 50 | 20 ms [s] | 2 ms / 100 ms [s] '
                      '| Arb 10x / JR 5x | start-up dominated | yes (20+20) |', md)
        self.assertIn('| G (real_roots + Szego) | 1/3 | -1/4 | 200 | all | 50 | 124 ms | 512 ms / 619 ms '
                      '| JR 4.1x / JR 5x | JR 4.6x | yes (200+200) |', md)
        self.assertIn('| G-a1/2-b-1/3-n20-d50 | nodes 197 bits; weights 230 bits | 7.1-12.5 | 5 / 5 (5 / 6) | - / - |',
                      md)
        self.assertIn('weights 464 bits, 2 attempts up to 928 bits, 18 root balls refined', md)
        self.assertIn('15.0% of all 16 logical CPUs (about 2.4 CPUs)', md)
        self.assertIn('`-n 2 -d 1 -w -j 1 -q`: 12 ms', md)
        self.assertIn('All cases passed', md)
        self.assertIn('1 timed runs started without reaching the load threshold', md)
        self.assertIn('| 5 / 6 (5 / 6); NO Arb run reached the load threshold: medians over all runs | - / 0.99 |', md)
        self.assertIn('WARNING: in G-a1/3-b-1/4-n200-d50 no run of at least one side reached the load threshold', md)
        self.assertNotIn('Kept from an earlier run', md)
        self.assertNotIn('Route S phases', md)
        sc = ca.make_case('S', 10 ** 5, 50, '1/3', '-1/4', k=0)
        rec3 = {'id': sc['id'], 'case': sc, 'expected_count': 1, 'passed': True, 'not_quiet_samples': 0,
                'crosscheck': {'passed': True, 'nodes_agree': 1, 'weights_agree': 1},
                'crosscheck': {'passed': True, 'nodes_agree': 1, 'weights_agree': 1,
                               'reference_untimed': {'s_info': {'step_calibration': [[146, 4.8e-7], [431, 8.1e-7]]}}},
                'medians': {'jr_wall': 0.6, 'alt_compute': 2.0, 'alt_wall': 2.2, 'ratio_vs_compute': 0.3,
                            'ratio_vs_process': 0.6 / 2.2, 'alt_coefficients': 0.08, 'alt_bracket': 0.5,
                            'alt_newton': 0.9, 'alt_proof': 0.32, 'alt_weight': 0.2, 'alt_exact_checks': 0.001,
                            'alt_passes': {'sturm_count': 5, 'log_derivative': 6, 'ratio_product': 1}},
                'alt_samples': [{'s_info': {'mode': 'angle', 'prec_low': 146, 'E_start': 300, 'prec_final': 431}}]}
        md = ca.render_markdown(dict(report, cases=[rec3], settings=dict(report['settings'], s_bracket='angle',
                                                                          s_cache_steps=1 << 24)))
        self.assertIn('| S (Sturm + Newton + Szego) | 1/3 | -1/4 | 100000 | 0 | 50 | 600 ms | 2 s / 2.2 s '
                      '| JR 3.3x / JR 3.7x | JR 3.4x | yes (1+1) |', md)
        # the cost model first: passes, compute per step = (2 - 0.08) s / (12 passes x 10^5), the calibration, JR / n
        self.assertIn('| 1/3 | -1/4 | 100000 | 0 | 50 | 5 / 6 / 1 | 1.6 us | 0.48 us (146 bits) / 0.81 us (431 bits) '
                      '| 6 us |', md)
        self.assertIn('| 1/3 | -1/4 | 100000 | 0 | 50 | 80 ms | 500 ms | 900 ms | 320 ms | 200 ms | 2 s | 1 ms | 2.2 s |',
                      md)
        self.assertIn('Python user code on python-flint, in the same environment as the independent checker', md)
        self.assertIn('cached once as exact Arb numbers for n - 1 <= 16777216', md)
        self.assertIn('counts 146 bits (angle); proof 2^-300, up to 431 bits', md)
        self.assertNotIn('regenerated in every pass', md)
        self.assertIn('cuts in the angle arccos(x) aimed by the counts', md)
        rec3['alt_samples'][0]['s_info']['coefficient_cache'] = False
        del rec3['crosscheck']['reference_untimed']
        md = ca.render_markdown(dict(report, cases=[rec3], settings=dict(report['settings'], s_cache_steps=0)))
        self.assertIn('| 5 / 6 / 1 | 1.6 us | - | 6 us |', md)
        self.assertIn('only up to 2^15 steps (--s-cache-steps 0: regenerated in every pass above)', md)
        self.assertIn('up to 431 bits; coefficients regenerated in every pass', md)
        md = ca.render_markdown(dict(report, baselines=None))
        self.assertIn('were not measured', md)
        self.assertIn('| 20 ms | 2 ms / 100 ms | Arb 10x / JR 5x | - |', md)

    def test_a_case_that_raised_is_reported_as_failed(self):
        case = ca.make_case('L', 21, 30)
        try:
            ca.parse_jr_output(None)
        except AttributeError as e:
            rec = ca.failed_record(case, e)
        self.assertFalse(rec['passed'])
        md = ca.render_markdown({'generated': 'now', 'environment': {}, 'settings': {}, 'baselines': None,
                                 'cases': [rec]})
        self.assertIn('NO (nodes 0/11, weights 0/11; harness exception)', md)
        self.assertIn('FAILED cases: L-all-n21-d30', md)


@unittest.skipUnless(HAVE_FLINT, 'python-flint not installed')
class ReferenceRoutesTest(unittest.TestCase):
    def run_worker(self, **spec):
        out = {}
        spec.setdefault('mode', 'all')
        spec.setdefault('k', None)
        spec['emit'] = True
        (ca.worker_L if spec['route'] == 'L' else ca.worker_G)(spec, out)
        self.assertTrue(out.get('ok'), out)
        return out

    def test_legendre_route_matches_exact_values(self):
        out = self.run_worker(route='L', n=5, d=12, a='0', b='0')
        cc = ca.crosscheck(12, [0, 1, 2], ca.parse_jr_output(JR_N5) | {'exit': 0}, ca.reference_from_worker(out))
        self.assertTrue(cc['passed'], cc)

    def test_generic_route_exact_rational_case(self):
        # P_2^(0,6): zeros 13/15, 1/3, weights 100/7, 4 (JacobiRoots: -n 2 -a 0 -b 6 -d 10 -w)
        for refine in ('newton', 'reisolate'):
            out = self.run_worker(route='G', n=2, d=10, a='0', b='6', refine=refine)
            self.assertEqual([x[1] for x in out['nodes']], ['0.8666666667', '0.3333333333'])
            self.assertEqual([x[1] for x in out['weights']], ['1.428571429e+01', '4.000000000e+00'])
            for _, s, lo, hi in out['weights']:
                self.assertTrue(F(lo) <= ca.parse_sig(s) + F(1, 10 ** 8) and F(hi) >= ca.parse_sig(s) - F(1, 10 ** 8))

    def test_generic_route_decimal_tie(self):
        # P_2^(7/10,-1/2) has the zero 1/4, a tie at D = 1. Ball code has no tie test: a ball of positive width
        # around 1/4 never decides the rounding, so the route decides it only if real_roots returns the exact dyadic
        # ball [1/4, 1/4] -- which FLINT 3.6.0 happens to do at 2176 bits (the 7th attempt); otherwise it gives up
        # after its attempts rather than guess
        out = {}
        ca.worker_G({'route': 'G', 'n': 2, 'd': 1, 'a': '7/10', 'b': '-1/2', 'max_attempts': 3, 'emit': True}, out)
        if out['ok']:                                   # only possible from an exact ball [1/4, 1/4]
            self.assertEqual(out['nodes'][0][1:], ['0.3', '1/4', '1/4'])
        else:
            self.assertEqual(len(out['isolate_attempts']), 3)
            self.assertEqual(out['error'], 'isolation did not decide every node')
        out = {}
        ca.worker_G({'route': 'G', 'n': 2, 'd': 1, 'a': '7/10', 'b': '-1/2', 'emit': True}, out)   # all 9 attempts
        if out['ok']:
            self.assertEqual(out['nodes'][0][1:], ['0.3', '1/4', '1/4'])
            self.assertEqual([a['undecided_nodes'] for a in out['isolate_attempts']][-1], 0)
            self.assertTrue(all(a['undecided_nodes'] == 1 for a in out['isolate_attempts'][:-1]))

    def test_generic_route_symmetric_matches_legendre_route(self):
        # a = b = 0 through route G (isolation of p, weights on q(y), p(x) = x^e q(x^2), the zero 0 for odd n)
        # must give the same rounded product as arb.legendre_p_root
        for n, d in ((9, 20), (20, 30)):
            g = self.run_worker(route='G', n=n, d=d, a='0', b='0')
            leg = self.run_worker(route='L', n=n, d=d, a='0', b='0')
            self.assertEqual(g['product_sha256'], leg['product_sha256'], n)
            self.assertEqual([x[0] for x in g['nodes']], ca.expected_indices(n, 0, 0, 'all'))
            self.assertEqual(g['info']['weights_polynomial_degree'], n // 2)
            if n % 2:                                   # the zero 0, exact
                self.assertEqual(g['nodes'][-1][1:], ['0.' + '0' * d, '0/1', '0/1'])

    def test_generic_route_refines_root_balls_when_they_limit_a_weight(self):
        # isolation started below D log2 10 bits leaves root balls too wide for some weights: they are refined
        # (Newton + sign change, or a second isolation) and the product is unchanged
        want = self.run_worker(route='G', n=60, d=16, a='1/3', b='-1/4')['product_sha256']
        for refine in ('newton', 'reisolate'):
            out = self.run_worker(route='G', n=60, d=16, a='1/3', b='-1/4', refine=refine, prec0=50)
            self.assertEqual(out['product_sha256'], want, refine)
            self.assertEqual(len(out['isolate_attempts']), 1)
            self.assertGreater(sum(a['refined'] for a in out['weight_attempts']), 0, refine)

    def test_flint_layout_self_check_detects_a_wrong_stride(self):
        ca.FlintC()                                     # the true stride passes
        for size in (40, 56, 64):
            bad = type('Bad', (ca.FlintC,), {'ARB_SIZE': size})
            with self.assertRaises(RuntimeError, msg=size):
                bad()

    def test_generic_route_chebyshev_weights(self):
        # a = b = -1/2: weights pi/n; symmetric, so only the positive zeros (and 0 for odd n) are reported
        from flint import arb, ctx
        n, d = 7, 25
        out = self.run_worker(route='G', n=n, d=d, a='-1/2', b='-1/2', refine='newton')
        self.assertEqual([x[0] for x in out['weights']], [0, 1, 2, 3])
        ctx.prec = 300
        lo, hi = ca._arb_ends(arb.pi() / n)
        want = ca.sig_string(*ca.decide_weight(lo, hi, d), d)
        self.assertEqual({x[1] for x in out['weights']}, {want})
        self.assertEqual(out['nodes'][3][1], '0.' + '0' * d)

    def test_generic_route_weight_precision_model(self):
        # Horner on the large integer coefficients cancels: the weights start above the node precision, by the
        # cancellation bound, and need no second attempt here
        out = self.run_worker(route='G', n=60, d=30, a='1/3', b='-1/4', refine='newton')
        self.assertGreater(out['prec_weights_start'], out['prec_nodes'])
        self.assertEqual(out['prec_weights'], out['prec_weights_start'])
        self.assertEqual(len(out['weight_attempts']), 1)
        self.assertFalse(out['raised'])
        self.assertGreater(out['weight_precision_model']['loss_bits'], 30)
        self.assertEqual(len(out['weights']), 60)
        self.assertTrue(out['info']['leading_coefficient_matches_k_n'])


@unittest.skipUnless(HAVE_FLINT, 'python-flint not installed')
class RouteSTest(unittest.TestCase):
    """Route S: the bracketing helper against exact zeros (closed forms, rationals, FLINT's own polynomial roots),
    the Newton handover, and the whole one-node route against routes G and L."""

    @classmethod
    def setUpClass(cls):
        from flint import arb, ctx, fmpq, fmpz_poly
        from reproducibility import arb_reference as ar
        cls.arb, cls.ctx, cls.fmpq, cls.fmpz_poly, cls.ar = arb, ctx, fmpq, fmpz_poly, ar

    def exact_zeros(self, n, a, b):
        """the zeros of P_n^(a,b), decreasing, as exact rational (lo, hi) brackets of width < 2^-150, independently of
        arb_reference: closed forms where known, else FLINT's complex_roots of the exact integer polynomial"""
        arb, fmpq, ar = self.arb, self.fmpq, self.ar
        A, B = F(a), F(b)
        old = self.ctx.prec
        self.ctx.prec = 300
        try:
            if A == B == 0 and n == 5:                  # Gauss-Legendre: 0, +-sqrt(5 -+ 2 sqrt(10/7)) / 3
                r = (arb(10) / 7).sqrt()
                zs = [(5 + 2 * r).sqrt() / 3, (5 - 2 * r).sqrt() / 3, arb(0)]
                zs += [-z for z in zs[1::-1]]
            elif (A, B) == (F(-1, 2), F(1, 2)):         # Chebyshev 3rd kind V_n: cos((2j - 1) pi / (2n + 1))
                zs = [(arb(fmpq(2 * j - 1, 2 * n + 1))).cos_pi() for j in range(1, n + 1)]
            elif (A, B) == (F(1, 2), F(-1, 2)):         # Chebyshev 4th kind W_n: cos(2j pi / (2n + 1))
                zs = [(arb(fmpq(2 * j, 2 * n + 1))).cos_pi() for j in range(1, n + 1)]
            else:
                p = ca.primitive_integer_polynomial(ca.jacobi_coefficients(n, A, B))
                roots = self.fmpz_poly(p).complex_roots()
                self.assertEqual(len(roots), n)
                self.assertTrue(all(m == 1 and r.imag == 0 for r, m in roots))
                zs = sorted((r.real for r, _ in roots), key=lambda z: z.mid(), reverse=True)
            out = [ar.arb_bounds(z) if not z.is_exact() else (ar._exact_fmpq(z),) * 2 for z in zs]
        finally:
            self.ctx.prec = old
        for (lo, hi), (lo2, hi2) in zip(out, out[1:]):
            self.assertLess(hi2, lo)                    # disjoint and decreasing
        return out

    def check_brackets(self, n, a, b, modes=('angle', 'x'), extras=(0, 2)):
        ar = self.ar
        zs = self.exact_zeros(n, a, b)
        ref = ar.Reference(n, self.fmpq(F(a).numerator, F(a).denominator), self.fmpq(F(b).numerator, F(b).denominator))
        P = ref.prec_for(ca.S_LOW_BITS)
        for mode in modes:
            for extra in extras:
                for l in range(n):
                    lo, hi, Vlo, Vhi = ca.s_bracket(ref, l, P, mode, extra)
                    what = (n, a, b, mode, extra, l)
                    self.assertEqual((Vlo, Vhi), (l + 1, l), what)
                    self.assertTrue(lo < zs[l][0] and zs[l][1] < hi, what)           # contains zero l ...
                    if l + 1 < n:
                        self.assertLess(zs[l + 1][1], lo, what)                      # ... and no other zero
                    if l > 0:
                        self.assertLess(hi, zs[l - 1][0], what)
                    self.assertEqual(ref.count(lo, P), l + 1, what)                  # the returned counts are true
                    self.assertEqual(ref.count(hi, P), l, what)

    def test_bracket_legendre(self):
        # n = 5 has the exact zero 0, the first bisection point in x: its count is undecided and a nearby point is used
        self.check_brackets(5, 0, 0)
        self.check_brackets(8, 0, 0, extras=(1,))      # FLINT's roots of the exact polynomial

    def test_bracket_general_pairs(self):
        self.check_brackets(2, 0, 6)                    # P_2^(0,6): zeros 13/15 and 1/3
        self.check_brackets(2, '7/10', '-1/2')          # zeros 1/4 (a dyadic, hit by bisection in x) and -23/28
        self.check_brackets(7, '-1/2', '1/2')           # Chebyshev, third kind
        self.check_brackets(7, '1/2', '-1/2')           # Chebyshev, fourth kind
        self.check_brackets(9, '1/3', '-1/4')           # FLINT's roots of the exact polynomial
        self.check_brackets(12, '-99/100', '1/2', extras=(1,))
        self.check_brackets(10, 50, '1/7', extras=(0,))  # far from equidistributed in the angle: the safeguard works

    def test_count_near_steps_off_an_exact_zero(self):
        ar, fmpq = self.ar, self.fmpq
        ref = ar.Reference(5, 0, 0)
        P = ref.prec_for(ca.S_LOW_BITS)
        self.assertIsNone(ref.count(fmpq(0), P))        # 0 is a zero of P_5: no count there
        q, V = ca._count_near(ref, fmpq(0), fmpq(-1), fmpq(1), P)
        self.assertNotEqual(q, 0)
        self.assertEqual(V, 3 if q < 0 else 2)

    def test_bracket_state_extra_and_validation(self):
        ar, fmpq = self.ar, self.fmpq
        ref = ar.Reference(40, fmpq(1, 3), fmpq(-1, 4))
        P = ref.prec_for(ca.S_LOW_BITS)
        for mode in ('angle', 'x'):
            st = {}
            state = ca.s_bracket(ref, 17, P, mode, 0, None, st)
            n0 = st['counts']
            more = ca.s_bracket(ref, 17, P, mode, 2, state, st)
            self.assertEqual(st['counts'], n0 + 2)      # two halvings of the isolating bracket, two counts
            self.assertEqual(more[2:], (18, 17))
            self.assertTrue(state[0] <= more[0] < more[1] <= state[1])
            if mode == 'x':
                self.assertEqual(more[1] - more[0], (state[1] - state[0]) / 4)
        with self.assertRaises(ValueError):
            ca.s_bracket(ref, 40, P)
        with self.assertRaises(ValueError):
            ca.s_bracket(ref, 3, P, state=(fmpq(-1), fmpq(1), 3, 0))           # V(lo) = 3 does not bracket zero 3
        with self.assertRaises(ValueError):
            ca.s_bracket(ref, 3, P, mode='y')

    def test_angle_bracketing_needs_few_counts(self):
        # the counts aim the cuts in the angle: a handful of counts anywhere, where bisection in x needs about
        # log2(n) (interior) to 2 log2(n) (near the ends, where the zeros are O(1/n^2) apart)
        ar, fmpq = self.ar, self.fmpq
        n = 2000
        ref = ar.Reference(n, fmpq(1, 3), fmpq(-1, 4))
        P = ref.prec_for(ca.S_LOW_BITS)
        for l in (0, 1, 666, 1000, n - 1):
            ca_, cx = {}, {}
            ca.s_bracket(ref, l, P, 'angle', 0, None, ca_)
            ca.s_bracket(ref, l, P, 'x', 0, None, cx)
            self.assertLessEqual(ca_['counts'], 4, l)
            self.assertGreaterEqual(cx['counts'], 10, l)

    def test_newton_from_the_bracket(self):
        ar, fmpq = self.ar, self.fmpq
        n, a, b = 9, '1/3', '-1/4'
        zs = self.exact_zeros(n, a, b)
        ref = ar.Reference(n, fmpq(1, 3), fmpq(-1, 4))
        P = ref.prec_for(ca.S_LOW_BITS)
        E = 200
        lg = 2 * n.bit_length() + 8
        for l in range(n):
            lo, hi, _, _ = ca.s_bracket(ref, l, P, 'angle', 2)
            st = {}
            x = ca.s_newton(ref, lo, hi, E, st)
            self.assertIsNotNone(x, l)
            q = ar._exact_fmpq(x)
            self.assertTrue(lo < q < hi)
            err = max(abs(q - zs[l][0]), abs(q - zs[l][1]))
            self.assertLess(err, fmpq(1, 2 ** ((E + 12 + lg) // 2)), l)      # handed over close enough to the zero
            self.assertEqual(st['newton_steps'], len(st['newton_trace']))
            loc = ref.locate(l, x, E, lo, hi)                                # the proof Reference.locate takes
            self.assertTrue(loc.lo < zs[l][0] and zs[l][1] < loc.hi)
        # misuse, a narrow interval holding no zero, between zeros 3 and 4 (near a critical point of P_n): the first
        # step jumps far out of it, and no point is returned
        m = (zs[3][0] + zs[4][1]) / 2
        self.assertIsNone(ca.s_newton(ref, m - fmpq(1, 1 << 30), m + fmpq(1, 1 << 30), E))

    def run_s(self, n, a, b, k, d, **kw):
        out = {}
        ca.worker_S(dict({'route': 'S', 'n': n, 'a': a, 'b': b, 'k': k, 'd': d, 'mode': 'k', 'emit': True}, **kw), out)
        self.assertTrue(out.get('ok'), out)
        return out

    def test_route_s_matches_route_g(self):
        out = {}
        ca.worker_G({'route': 'G', 'n': 9, 'd': 30, 'a': '1/3', 'b': '-1/4', 'emit': True}, out)
        self.assertTrue(out['ok'])
        for k in range(9):
            s = self.run_s(9, '1/3', '-1/4', k, 30)
            self.assertEqual(s['nodes'][0][:2], out['nodes'][k][:2], k)
            self.assertEqual(s['weights'][0][:2], out['weights'][k][:2], k)
            for _, txt, lo, hi in s['nodes'] + s['weights']:                 # the emitted balls hold the values
                v = F(txt) if 'e' not in txt else ca.parse_sig(txt)
                self.assertLess(abs(v - F(lo)), F(1, 10 ** 29))
                self.assertLess(F(lo), F(hi) + F(1, 10 ** 80))

    def test_route_s_matches_route_l_and_modes_agree(self):
        leg = {}
        ca.worker_L({'route': 'L', 'n': 8, 'd': 40, 'mode': 'all', 'k': None, 'emit': True}, leg)
        for k in range(4):
            s = self.run_s(8, '0', '0', k, 40)
            self.assertEqual((s['nodes'][0][1], s['weights'][0][1]), (leg['nodes'][k][1], leg['weights'][k][1]), k)
        a = self.run_s(200, '1/3', '-1/4', 37, 40, bracket='angle')
        x = self.run_s(200, '1/3', '-1/4', 37, 40, bracket='x')
        self.assertEqual(a['product_sha256'], x['product_sha256'])
        self.assertLess(a['s_info']['counts'], x['s_info']['counts'])

    def test_route_s_records_passes_and_restores_the_checker(self):
        ar = self.ar
        orig = (ar.sturm_count, ar.log_derivative, ar.ratio_product)
        s = self.run_s(1000, '1/3', '-1/4', 300, 30)
        self.assertEqual((ar.sturm_count, ar.log_derivative, ar.ratio_product), orig)
        tot = s['passes']['total']
        self.assertEqual(tot['ratio_product'], 1)                            # one weight evaluation
        self.assertEqual(s['passes']['weight']['ratio_product'], 1)
        self.assertGreaterEqual(s['passes']['proof']['sturm_count'], 2)      # the two proof counts
        self.assertEqual(s['passes']['bracket']['sturm_count'], s['s_info']['counts'])
        self.assertEqual(tot['log_derivative'], s['passes']['newton']['log_derivative']
                         + s['passes']['proof']['log_derivative'])
        self.assertAlmostEqual(s['compute'], sum(s['phases'].values()))
        self.assertEqual(s['s_info']['newton_retries'], 0)

    def test_cached_steps_are_exact_and_give_the_same_balls(self):
        # finding: above arb_reference's Steps.CACHE_STEPS every pass regenerated the coefficients as Python integers;
        # route S caches them as exact Arb numbers, and every pass must compute bit for bit the same balls
        ar, arb, fmpq = self.ar, self.arb, self.fmpq
        old = ar.Steps.CACHE_STEPS
        ar.Steps.CACHE_STEPS = 64                       # so that n = 300 is above it
        try:
            fam = ar.Family(fmpq(1, 3), fmpq(-1, 4))
            plain = ar.Steps(fam, 300)
            cached = ca.s_cached_steps(ar, fam, 300)
            self.assertIsNone(plain._cache)
            (cols,) = cached.chunks()
            self.assertEqual([len(c) for c in cols], [299] * 4)
            ints = fam.steps(1, 300)
            for col, vals in zip(cols, ints):
                self.assertTrue(all(v.rad() == 0 and v == arb(i) for v, i in zip(col, vals)))
            big = 2 ** 200 + 1                          # arb of a Python integer is exact at any precision
            with ar._prec(53):
                self.assertTrue(arb(big).rad() == 0 and ar._exact_fmpq(arb(big).mid()) == big)
            for P in (80, 300):
                for q in (fmpq(1, 7), fmpq(-5, 9), fmpq(99, 100)):
                    with ar._prec(P):
                        x = arb(q)
                        self.assertEqual(ar.sturm_count(plain, x), ar.sturm_count(cached, x))
                        for f in (ar.log_derivative, ar.ratio_product):
                            u, v = f(plain, x), f(cached, x)
                            self.assertTrue(u.mid() == v.mid() and u.rad() == v.rad(), (f.__name__, P, q))
            small = ca.s_cached_steps(ar, fam, 50)      # below CACHE_STEPS: Steps caches them itself
            self.assertIsNotNone(small._cache)
        finally:
            ar.Steps.CACHE_STEPS = old

    def test_route_s_coefficient_cache_changes_nothing_but_time(self):
        ar = self.ar
        old = ar.Steps.CACHE_STEPS
        ar.Steps.CACHE_STEPS = 64
        try:
            on = self.run_s(300, '1/3', '-1/4', 101, 30)
            off = self.run_s(300, '1/3', '-1/4', 101, 30, cache_steps=0)
        finally:
            ar.Steps.CACHE_STEPS = old
        self.assertEqual(on['product_sha256'], off['product_sha256'])
        self.assertEqual((on['nodes'], on['weights']), (off['nodes'], off['weights']))
        self.assertEqual({k: v for k, v in on['passes'].items() if k != 'coefficients'}, off['passes'])
        self.assertTrue(on['s_info']['coefficient_cache'])
        self.assertFalse(off['s_info']['coefficient_cache'])
        self.assertGreater(on['phases']['coefficients'], 0)
        self.assertEqual(off['phases']['coefficients'], 0)
        self.assertEqual(sum(on['passes']['coefficients'].values()), 0)     # building the cache is not a pass
        # the untimed calibration (cross-check run only): one count per step at the bracketing and proof precisions
        cal = on['s_info']['step_calibration']
        self.assertEqual([P for P, _ in cal], [on['s_info']['prec_low'], cal[1][0]])
        self.assertGreater(cal[1][0], cal[0][0])
        self.assertTrue(all(t is not None and 0 < t < 1e-3 for _, t in cal))
        out = {}
        ca.worker_S({'route': 'S', 'n': 300, 'a': '1/3', 'b': '-1/4', 'k': 101, 'd': 30, 'mode': 'k'}, out)
        self.assertNotIn('step_calibration', out['s_info'])                # never in a timed run

    def test_route_s_decimal_tie(self):
        # P_2^(7/10,-1/2) has the zero 1/4, a tie at D = 1: decided exactly (n <= 2000: exact rational evaluation),
        # rounded away from zero, as JacobiRoots prints it (root[0] = 0.3, weight[0] = 9e-01)
        s = self.run_s(2, '7/10', '-1/2', 0, 1)
        self.assertEqual(s['nodes'][0][1:], ['0.3', '1/4', '1/4'])
        self.assertEqual(s['weights'][0][1], '9e-01')
        self.assertTrue(s['s_info']['node_tie'])

    def test_route_s_symmetric_index_range(self):
        out = {}
        with self.assertRaises(ValueError):           # a == b: JacobiRoots -k takes the positive zeros only
            ca.worker_S({'route': 'S', 'n': 8, 'a': '0', 'b': '0', 'k': 4, 'd': 10}, out)


if __name__ == '__main__':
    unittest.main()
