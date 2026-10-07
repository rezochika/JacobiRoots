"""Unit tests for reproducibility.normalization_sweep (run from the worktree root):

    <python with python-flint> -m unittest reproducibility.test_normalization_sweep -v

They test the branch classifier against main.cpp's rule (parameter parsing, the closed-form test with its 2^16
limits, the closed form's constant and exact value, the lnGamma regions at the double bounds of x0, the s + 1 sign),
the range estimates, the case list (distinct pairs, branch coverage, refusal predictions) and the summary on
synthetic entries.  The tests that use Arb are skipped without python-flint.
"""
import math
import pathlib
import re
import tempfile
import unittest
from fractions import Fraction as F

from reproducibility import normalization_sweep as NS

try:
    import flint  # noqa: F401
    from reproducibility import arb_reference as AR
    HAVE_FLINT = True
except ImportError:  # pragma: no cover
    HAVE_FLINT = False


class ParseTests(unittest.TestCase):
    def test_accepted_forms(self):
        for text, value in (('3', F(3)), ('-0', F(0)), ('+7', F(7)), ('-1/2', F(-1, 2)), ('1/-2', F(-1, 2)),
                            ('-3/-2', F(3, 2)), ('8/4', F(2)), ('+1/+3', F(1, 3)), ('1.5', F(3, 2)), ('-.75', F(-3, 4)),
                            ('.5', F(1, 2)), ('+.5', F(1, 2)), ('2.', F(2)), ('2.50', F(5, 2)), ('-0.25', F(-1, 4)),
                            ('0.4616321449683625', F(4616321449683625, 10 ** 16))):
            self.assertEqual(NS.parse_rational(text), value, text)

    def test_rejected_forms(self):
        for text in ('', '-', '.', '-.', '1e5', ' 3', '3 ', '1/0', '1.5/2', '1/2.0', '0x10', '1_000', '--1',
                     '\u0661', '1/', '/2', '1..2', 'inf', 'nan'):
            with self.assertRaises(ValueError, msg=text):
                NS.parse_rational(text)

    def test_canonical(self):
        self.assertEqual(NS.canonical(F(-1, 4)), '-1/4')
        self.assertEqual(NS.canonical(F(65536)), '65536')

    @unittest.skipUnless(HAVE_FLINT, 'python-flint not installed')
    def test_agrees_with_the_checker_parser(self):
        texts = {t for c in NS.CASES for t in (c.a, c.b) if t is not None}
        texts |= {'1/-2', '+.5', '2.', '-0'}
        for text in texts:
            q = AR.parse_param(text)
            self.assertEqual(F(int(q.p), int(q.q)), NS.parse_rational(text), text)


class ClosedFormTests(unittest.TestCase):
    def applies(self, a, b):
        return NS.closed_form_applies(NS.parse_rational(a), NS.parse_rational(b))

    def test_limits(self):
        self.assertTrue(self.applies('65536', '0'))          # integers up to 2^16
        self.assertTrue(self.applies('0', '65536'))
        self.assertTrue(self.applies('65536', '65536'))
        self.assertFalse(self.applies('65537', '0'))
        self.assertFalse(self.applies('0', '65537'))
        self.assertFalse(self.applies('65536', '65537'))
        self.assertTrue(self.applies('131071/2', '0'))       # half-integers up to 65535.5
        self.assertTrue(self.applies('65535.5', '-1/2'))
        self.assertFalse(self.applies('131073/2', '0'))      # 65536.5
        self.assertFalse(self.applies('65536.5', '0'))
        self.assertTrue(self.applies('131072/2', '0'))       # = 65536, an integer after canonicalization

    def test_only_integers_and_half_integers(self):
        self.assertTrue(self.applies('-1/2', '-1/2'))
        self.assertTrue(self.applies('0.5', '3'))
        self.assertTrue(self.applies('8/4', '2.0'))
        for a, b in (('1/3', '0'), ('0', '1/3'), ('7/10', '-1/2'), ('1/4', '1/4'), ('-3/4', '0'),
                     ('1000000000000000000001/1000000000000000000000', '0'),
                     ('50000000000000000001/100000000000000000000', '-1/2')):
            self.assertFalse(self.applies(a, b), (a, b))

    def test_values(self):
        cases = {('0', '0'): (F(2), '1'),                    # Legendre: mu_0 = 2
                 ('-1/2', '-1/2'): (F(1), 'pi'),             # Chebyshev T: pi
                 ('1/2', '1/2'): (F(1, 2), 'pi'),            # Chebyshev U: pi/2
                 ('-1/2', '1/2'): (F(1), 'pi'),              # Chebyshev V: pi
                 ('0', '-1/2'): (F(2), 'sqrt2'),             # int (1+x)^(-1/2) = 2 sqrt(2)
                 ('-1/2', '0'): (F(2), 'sqrt2'),
                 ('3', '1'): (F(8, 5), '1'),                 # 2^5 3! 1! / 5!
                 ('0', '6'): (F(128, 7), '1'),               # = 100/7 + 4, the weights of the n = 2 rule
                 ('1', '0'): (F(2), '1')}
        for (a, b), expected in cases.items():
            self.assertEqual(NS.closed_form_mu0(NS.parse_rational(a), NS.parse_rational(b)), expected, (a, b))
        self.assertIsNone(NS.closed_form_mu0(F(1, 3), F(0)))

    def test_values_match_lgamma(self):
        const = {'1': 1.0, 'pi': math.pi, 'sqrt2': math.sqrt(2)}
        for a, b in (('5/2', '-1/2'), ('7', '-1/2'), ('199/2', '201/2'), ('1/2', '3'), ('100', '7'), ('3/2', '3/2'),
                     ('1000', '1000'), ('-1/2', '65535'), ('65536', '1/2'), ('131071/2', '-1/2')):
            qa, qb = NS.parse_rational(a), NS.parse_rational(b)
            num, den, c = NS.closed_form_parts(qa, qb)
            self.assertEqual(c, NS.closed_form_constant(qa, qb))
            log2 = math.log2(num) - math.log2(den) + math.log2(const[c])
            self.assertAlmostEqual(log2, NS.log2_mu0_estimate(qa, qb), delta=1e-9 * max(1.0, abs(log2)),
                                   msg=(a, b))

    def test_constant_of_every_closed_case(self):
        for c in NS.CASES:
            qa = NS.parse_rational(c.a)
            qb = NS.parse_rational(c.b) if c.b is not None else qa
            parts = NS.closed_form_parts(qa, qb)
            self.assertEqual(None if parts is None else parts[2], NS.closed_form_constant(qa, qb), c.id)

    def test_constant_follows_the_parities(self):
        self.assertEqual(NS.classify('1/2', '3')['branch'], 'closed-sqrt2')
        self.assertEqual(NS.classify('7', '-1/2')['branch'], 'closed-sqrt2')
        self.assertEqual(NS.classify('5/2', '-1/2')['branch'], 'closed-pi')
        self.assertEqual(NS.classify('2', '5')['branch'], 'closed-rational')
        self.assertEqual(NS.classify('0.5')['branch'], 'closed-pi')          # b = a
        self.assertEqual(NS.classify('1.5', '4')['branch'], 'closed-sqrt2')


class ClassifierTests(unittest.TestCase):
    def test_lngamma_reasons(self):
        self.assertEqual(NS.classify('1/3', '-1/4')['branch'], 'lngamma-rational')
        self.assertEqual(NS.classify('7/10', '-1/2')['branch'], 'lngamma-rational')    # one half, one not
        self.assertEqual(NS.classify('1/3', '2')['branch'], 'lngamma-rational')
        self.assertEqual(NS.classify('196609/3', '0')['branch'], 'lngamma-rational')   # 2^16 + 1/3
        self.assertEqual(NS.classify('65537', '0')['branch'], 'lngamma-large')
        self.assertEqual(NS.classify('65536.5')['branch'], 'lngamma-large')
        self.assertEqual(NS.classify('65536', '65537')['branch'], 'lngamma-large')
        self.assertEqual(NS.classify('131073/2', '-1/2')['branch'], 'lngamma-large')

    def test_lngamma_regions_at_the_bounds_of_x0(self):
        self.assertEqual(NS.lngamma_region(NS.X0_LO), 'decreasing')        # ah <= D1
        self.assertEqual(NS.lngamma_region(NS.X0_HI), 'increasing')        # al >= D2
        self.assertEqual(NS.lngamma_region((NS.X0_LO + NS.X0_HI) / 2), 'straddles-x0')
        self.assertEqual(NS.lngamma_region(NS.X0_LO + F(1, 2 ** 200)), 'straddles-x0')
        self.assertEqual(NS.lngamma_region(NS.X0_HI - F(1, 2 ** 200)), 'straddles-x0')
        self.assertEqual(NS.lngamma_region(F(1)), 'decreasing')
        self.assertEqual(NS.lngamma_region(F(2)), 'increasing')
        x0 = F('1.4616321449683623412626595423257213284682')               # lnGamma's minimum
        self.assertTrue(NS.X0_LO < x0 < NS.X0_HI)

    def test_lngamma_features(self):
        info = NS.classify('0.4616321449683625', '0')
        self.assertEqual(info['lngamma_args'], {'alpha+1': 'straddles-x0', 'beta+1': 'decreasing',
                                                's+2': 'increasing'})
        self.assertIn('straddles-x0', info['features'])
        info = NS.classify('-0.25', '-0.2883678550316375')
        self.assertEqual(info['lngamma_args']['s+2'], 'straddles-x0')
        info = NS.classify(NS.D1_MINUS_1, '0')
        self.assertEqual(info['lngamma_args']['alpha+1'], 'decreasing')
        self.assertIn('at-x0-bound', info['features'])
        self.assertNotIn('straddles-x0', info['features'])
        info = NS.classify(NS.D2_MINUS_1, '0')
        self.assertEqual(info['lngamma_args']['alpha+1'], 'increasing')
        self.assertIn('at-x0-bound', info['features'])
        self.assertEqual(NS.classify('0.461632144968362', '0')['lngamma_args']['alpha+1'], 'decreasing')
        self.assertEqual(NS.classify('0.461632144968363', '0')['lngamma_args']['alpha+1'], 'increasing')

    def test_s_plus_1_sign(self):
        self.assertEqual(NS.classify('-1/3', '-2/3')['s_plus_1_sign'], 0)
        self.assertEqual(NS.classify('-0.25', '-0.75')['s_plus_1'], '0')
        self.assertIn('s+1=0', NS.classify('-1/3', '-2/3')['features'])
        self.assertEqual(NS.classify('-0.6')['s_plus_1_sign'], -1)
        self.assertEqual(NS.classify('-1/3', '-0.666667')['s_plus_1_sign'], -1)
        self.assertEqual(NS.classify('-1/3', '-0.666666')['s_plus_1_sign'], 1)
        self.assertEqual(NS.classify('1/3', '-1/4')['s_plus_1_sign'], 1)
        info = NS.classify('-1/3', '-2/3')
        self.assertEqual(info['lngamma_args']['s+2'], 'decreasing')        # s + 2 = 1

    def test_other_features(self):
        self.assertIn('near-minus-one', NS.classify('-0.999999', '0')['features'])
        self.assertNotIn('near-minus-one', NS.classify('-0.99999', '0')['features'])
        self.assertIn('large', NS.classify('1000.3', '0')['features'])
        self.assertIn('large-height', NS.classify('12345/6789', '0')['features'])
        self.assertIn('decimal-input', NS.classify('0.5', '7/2')['features'])
        self.assertIn('decimal-input', NS.classify('8/4', '0')['features'])
        self.assertNotIn('decimal-input', NS.classify('1/3', '-1/4')['features'])
        self.assertIn('symmetric', NS.classify('0.5', '1/2')['features'])
        self.assertTrue(NS.classify('0.5', '1/2')['symmetric'])

    def test_rejects_what_the_program_rejects(self):
        for a, b in (('-1', '0'), ('0', '-1'), ('-3/2', None), ('-1.0', '0'), ('1e3', None)):
            with self.assertRaises(ValueError, msg=(a, b)):
                NS.classify(a, b)

    def test_record(self):
        info = NS.classify('65536', '0')
        self.assertEqual((info['alpha'], info['beta'], info['branch']), ('65536', '0', 'closed-rational'))
        self.assertIsNone(info['closed_form']['R'])                          # too long to store
        self.assertEqual(info['closed_form']['constant'], '1')
        self.assertIsNone(info['lngamma_args'])
        info = NS.classify('3', '1')
        self.assertEqual(info['closed_form']['R'], '8/5')


class RangeTests(unittest.TestCase):
    def test_kprime_estimate(self):
        # Legendre n = 2: K' = 4 (2n+1) mu_0 b_1^2 b_2^2 = 4 * 5 * 2 * (1/3) * (4/15) = 32/9
        self.assertAlmostEqual(NS.log2_kprime_estimate(2, F(0), F(0), 1.0), math.log2(32 / 9), places=12)

    def test_predict_refusal(self):
        cap = NS.W_EXP_MAX
        self.assertIs(NS.predict_refusal([10.0]), False)
        self.assertIs(NS.predict_refusal([cap - 39.0]), False)
        self.assertIsNone(NS.predict_refusal([cap - 0.5]))
        self.assertIs(NS.predict_refusal([cap + 61.0]), True)
        self.assertIs(NS.predict_refusal([10.0, -cap - 10.0]), True)
        self.assertIs(NS.predict_refusal([]), False)

    def test_mu0_estimate(self):
        self.assertAlmostEqual(NS.log2_mu0_estimate(F(0), F(0)), 1.0, places=12)
        self.assertAlmostEqual(NS.log2_mu0_estimate(F(-1, 2), F(-1, 2)), math.log2(math.pi), places=12)
        self.assertGreater(NS.log2_mu0_estimate(F(16777300), F(0)), NS.W_EXP_MAX)
        self.assertLess(NS.log2_mu0_estimate(F(16777200), F(0)), NS.W_EXP_MAX - 30)
        # the pairs 2 bits on either side of the cap: log2 mu_0 = a + 1 - log2(a + 1) for (a, 0)
        lo, hi = NS.log2_mu0_estimate(F(16777237), F(0)), NS.log2_mu0_estimate(F(16777241), F(0))
        self.assertAlmostEqual(lo - NS.W_EXP_MAX, -2.0, places=4)
        self.assertAlmostEqual(hi - NS.W_EXP_MAX, 2.0, places=4)
        self.assertIs(NS.predict_refusal([lo]), False)
        self.assertIs(NS.predict_refusal([hi]), True)


class CaseListTests(unittest.TestCase):
    def test_ids_and_pairs(self):
        ids = [c.id for c in NS.CASES]
        self.assertEqual(len(ids), len(set(ids)))
        for cid in ids:
            self.assertRegex(cid, r'^[a-z0-9][a-z0-9.+-]*[a-z0-9]$')
        pairs = [(NS.parse_rational(c.a), NS.parse_rational(c.b if c.b is not None else c.a)) for c in NS.CASES]
        self.assertEqual(len(pairs), len(set(pairs)), 'two cases with the same (alpha, beta)')
        self.assertTrue(60 <= len(pairs) <= 110)

    def test_branch_and_feature_coverage(self):
        infos = [NS.classify(c.a, c.b) for c in NS.CASES]
        for branch in NS.BRANCHES:
            self.assertGreaterEqual(sum(i['branch'] == branch for i in infos), 5, branch)
        lng = [i for i in infos if i['branch'].startswith('lngamma')]
        for feature in NS.FEATURES:
            self.assertTrue(any(feature in i['features'] for i in lng), feature)
        for key in ('alpha+1', 'beta+1', 's+2'):
            for region in ('decreasing', 'increasing', 'straddles-x0'):
                self.assertTrue(any(i['lngamma_args'][key] == region for i in lng), (key, region))
        quick = {NS.classify(c.a, c.b)['branch'] for c in NS.selected_cases(quick=True)}
        self.assertEqual(quick, set(NS.BRANCHES))
        self.assertFalse(any(c.heavy for c in NS.selected_cases(quick=True)))

    def test_runs(self):
        n_all = n_k = 0
        for c in NS.CASES:
            info = NS.classify(c.a, c.b)
            for run_id, argv, mode, n, d, k in c.runs():
                self.assertTrue(all(isinstance(x, str) for x in argv))
                self.assertIn('-w', argv)
                self.assertRegex(run_id, r'^n\d+-d\d+(-k\d+)?$')
                if mode == 'k':
                    n_k += 1
                    m = n // 2 if info['symmetric'] else n
                    self.assertTrue(0 <= k < m)
                else:
                    n_all += 1
                    self.assertIn((n, d), NS.GRID)
        self.assertGreater(n_all, 300)
        self.assertGreater(n_k, 20)

    def test_refusal_predictions(self):
        for c in NS.CASES:
            info = NS.classify(c.a, c.b)
            a, b = F(info['alpha']), F(info['beta'])
            for _, _, mode, n, _, _ in c.runs():
                values = [info['log2_mu0_estimate']]
                if mode == 'all':
                    values.append(NS.log2_kprime_estimate(n, a, b, info['log2_mu0_estimate']))
                self.assertIs(NS.predict_refusal(values), c.expect_refused, c.id)
            self.assertEqual(c.expect_refused, c.id.startswith('rf-'), c.id)
            if c.expect_refused:
                self.assertTrue(info['branch'].startswith('lngamma'))
        caps = sorted(NS.classify(c.a, c.b)['log2_mu0_estimate'] - NS.W_EXP_MAX for c in NS.CASES
                      if abs(NS.classify(c.a, c.b)['log2_mu0_estimate'] - NS.W_EXP_MAX) < 100)
        self.assertTrue(any(-3 < v < 0 for v in caps) and any(0 < v < 3 for v in caps), caps)

    @unittest.skipUnless(HAVE_FLINT, 'python-flint not installed')
    def test_the_checker_reads_every_run(self):
        for c in NS.CASES:
            for _, argv, mode, n, d, k in c.runs():
                p = AR.parse_program_args(argv)
                self.assertEqual((p['n'], p['d'], p['k'], p['want_w']), (n, d, k, True))
                info = NS.classify(c.a, c.b)
                self.assertEqual(F(int(p['a'].p), int(p['a'].q)), F(info['alpha']))
                self.assertEqual(F(int(p['b'].p), int(p['b'].q)), F(info['beta']))


@unittest.skipUnless(HAVE_FLINT, 'python-flint not installed')
class ClosedFormIdentityTests(unittest.TestCase):
    def test_agrees(self):
        for a, b in (('0', '0'), ('-1/2', '-1/2'), ('0', '-1/2'), ('3', '1'), ('131071/2', '-1/2'),
                     ('65536', '1/2')):
            qa, qb = NS.parse_rational(a), NS.parse_rational(b)
            res = NS.closed_form_identity(qa, qb, NS.classify(a, b))
            self.assertTrue(res['checked'] and res['agrees'], (a, b, res))

    def test_detects_a_wrong_constant(self):
        original = NS.closed_form_parts
        try:
            NS.closed_form_parts = lambda a, b: original(a, b)[:2] + ('1',)  # drop the pi
            res = NS.closed_form_identity(F(-1, 2), F(-1, 2), None)
        finally:
            NS.closed_form_parts = original
        self.assertFalse(res['agrees'])


def synthetic_case(cid, a, b, outcomes):
    info = NS.classify(a, b)
    runs = []
    for i, outcome in enumerate(outcomes):
        r = {'run': 'n3-d30' if i == 0 else 'n8-d30-k%d' % i, 'args': '-n 3 -a %s -d 30 -w' % a,
             'mode': 'all' if i == 0 else 'k', 'exit_code': {'passed': 0, 'refused': 2, 'failed': 1}[outcome],
             'status': None if outcome == 'refused' else 'COMPLETE_ENCLOSURE', 'wall_s': 0.02, 'outcome': outcome}
        if outcome != 'refused':
            r['check_brief'] = {'weights_checked': 3, 'nodes_checked': 3, 'sum_rule_verified': i == 0}
            r['certified'] = True
            r['reason'] = 'checker: 1 failure(s), 0 undecided' if outcome == 'failed' else None
        else:
            r['refusal_as_predicted'] = True
        r['refused'] = r['refusal_expected'] = outcome == 'refused'
        runs.append(r)
    ce = {'id': cid, 'a_text': a, 'b_text': b, **info, 'runs': runs}
    if info['closed_form']:
        ce['closed_form_identity'] = {'checked': True, 'agrees': True}
    return ce


class SummaryTests(unittest.TestCase):
    def report(self):
        cases = [synthetic_case('c1', '0', None, ['passed', 'passed']),
                 synthetic_case('c2', '1/3', '-1/4', ['passed', 'failed']),
                 synthetic_case('c3', '16777300', '0', ['refused']),
                 synthetic_case('c4', '-1/3', '-2/3', ['passed'])]
        return {'environment': {'generated_utc': 'T', 'executable': {'path': 'x', 'sha256': '0' * 64},
                                'flint': {'python_flint': '0.9.0'}},
                'cases': cases, 'summary': NS.summarize(cases)}

    def test_counts(self):
        s = self.report()['summary']
        self.assertEqual(s['total']['runs'], 6)
        self.assertEqual((s['total']['passed'], s['total']['refused'], s['total']['failed']), (4, 1, 1))
        self.assertEqual(s['total']['distinct_pairs'], 4)
        self.assertEqual(s['by_branch']['closed-rational']['runs'], 2)
        self.assertEqual(s['by_branch']['closed-rational']['closed_form_identity_agrees'], 1)
        self.assertEqual(s['by_branch']['lngamma-large']['refused'], 1)
        self.assertEqual(s['by_branch']['lngamma-rational']['weights_checked'], 9)
        self.assertEqual(s['by_branch']['lngamma-rational']['sum_rules_verified'], 2)
        self.assertEqual(s['lngamma_features']['s+1=0']['passed'], 1)
        self.assertEqual(s['failed_runs'], ['c2 n8-d30-k1'])
        self.assertEqual(len(s['refused_runs']), 1)
        self.assertEqual([x['case'] for x in s['refused_cases']], ['c3'])
        self.assertEqual(s['unexpected_refusals'], [])
        # verified pairs: a passed run with checked weights and no failed run (c1, c4; not c2: a failed run; not
        # c3: refused only)
        self.assertEqual(s['total']['pairs_verified'], 2)
        self.assertEqual(s['by_branch']['lngamma-rational']['pairs_verified'], 1)
        self.assertEqual(s['by_branch']['lngamma-large']['pairs_verified'], 0)
        self.assertFalse(s['all_passed'])

    def test_refused_is_not_a_failure(self):
        cases = [synthetic_case('c3', '16777300', '0', ['refused']), synthetic_case('c1', '0', None, ['passed'])]
        self.assertTrue(NS.summarize(cases)['all_passed'])

    def test_an_unexpected_refusal_in_an_entry_fails_the_summary(self):
        # even an entry recorded as 'refused' (e.g. by an older version) fails the sweep if it was not expected
        cases = [synthetic_case('c3', '16777300', '0', ['refused']), synthetic_case('c1', '0', None, ['passed'])]
        cases[0]['runs'][0]['refusal_expected'] = False
        s = NS.summarize(cases)
        self.assertEqual(s['unexpected_refusals'], ['c3 n3-d30'])
        self.assertFalse(s['all_passed'])
        cases = [synthetic_case('c1', '0', None, ['passed'])]
        cases[0]['runs'][0]['refusal_expected'] = True                  # meant to be refused, but accepted
        s = NS.summarize(cases)
        self.assertEqual(s['expected_refusals_not_refused'], ['c1 n3-d30'])
        self.assertFalse(s['all_passed'])

    def test_markdown(self):
        text = NS.markdown(self.report())
        self.assertIn('## By normalization branch', text)
        self.assertIn(NS.BRANCH_LABELS['closed-pi'], text)
        self.assertIn('**6 runs: 4 passed (4 certified), 1 refused, 1 failed.**', text)
        self.assertIn('- c3 (alpha = 16777300, beta = 0): 1 of 1 runs refused (n3-d30)', text)
        self.assertIn('`-n 3 -a 1/3 -d 30 -w` (c2): exit 1', text)          # the failure, with its args
        self.assertRegex(text, re.compile(r'^\| c4 \| `-1/3` \| `-2/3` \| lngamma-rational \| =0 \|', re.M))


class RunOneRefusalTests(unittest.TestCase):
    """run_one on a fake program: a refusal counts as expected only for the expect_refused cases; any other refusal,
    and an expect_refused case that is not refused, is a failure (review finding: an unpredicted refusal used to be
    reported as 'refused' with 0 failures and exit 0)."""

    def run_case(self, cid, refuse):
        case = NS.CASE_BY_ID[cid]
        info = NS.classify(case.a, case.b)
        spec = case.runs()[0]
        original = NS.NR.run_process

        def fake(command, stdout_path, stderr_path, timeout, cwd=None):
            pathlib.Path(stdout_path).write_bytes(b'' if refuse else b'n=3 garbage\n')
            pathlib.Path(stderr_path).write_bytes(
                b'-w: the weights are out of range for these parameters\n' if refuse else b'')
            return {'exit_code': 2 if refuse else 0, 'wall_s': 0.01, 'timed_out': False, 'memory': {}}
        with tempfile.TemporaryDirectory() as tmp:
            NS.NR.run_process = fake
            try:
                entry = NS.run_one('fake.exe', case, info, spec, pathlib.Path(tmp), 10.0, 0.0)
            finally:
                NS.NR.run_process = original
        ce = {'id': cid, 'a_text': case.a, 'b_text': case.b, **info, 'runs': [entry]}
        return entry, NS.summarize([ce])

    def test_expected_refusal(self):
        entry, s = self.run_case('rf-16777300-0', True)
        self.assertEqual(entry['outcome'], 'refused')
        self.assertTrue(entry['refused'] and entry['refusal_expected'] and entry['refusal_as_predicted'])
        self.assertTrue(s['all_passed'])
        self.assertEqual((s['total']['refused'], s['total']['failed']), (1, 0))
        self.assertEqual((s['unexpected_refusals'], s['expected_refusals_not_refused']), ([], []))

    def test_unexpected_refusal_is_a_failure(self):
        entry, s = self.run_case('cr-legendre', True)
        self.assertEqual(entry['outcome'], 'failed')
        self.assertIn('meant to be inside the range', entry['reason'])
        self.assertFalse(entry['check']['ran'])
        self.assertFalse(s['all_passed'])
        self.assertEqual((s['total']['refused'], s['total']['failed']), (0, 1))
        self.assertEqual(s['unexpected_refusals'], ['cr-legendre n3-d30'])
        self.assertIn('meant to be inside the range', NS.markdown(
            {'environment': {}, 'cases': [{'id': 'cr-legendre', 'a_text': '0', 'b_text': None,
                                           **NS.classify('0'), 'runs': [entry]}], 'summary': s}))

    def test_accepted_out_of_range_case_is_a_failure(self):
        entry, s = self.run_case('rf-1e8-0', False)
        self.assertEqual(entry['outcome'], 'failed')
        self.assertIn('the -w refusal (exit 2) was expected', entry['reason'])
        self.assertFalse(entry['check']['ran'])                     # no check of an out-of-range output
        self.assertFalse(s['all_passed'])
        self.assertEqual(s['expected_refusals_not_refused'], ['rf-1e8-0 n3-d30'])


if __name__ == '__main__':
    unittest.main()
