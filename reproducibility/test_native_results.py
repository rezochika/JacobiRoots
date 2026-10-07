"""Unit tests for reproducibility.native_results (run from the worktree root):

    <python with python-flint> -m unittest reproducibility.test_native_results -v

They exercise the bookkeeping around the checker (unchecked cases, inconsistent checker results, the checker's time
limit, check-only selection), the table cells (symmetric rules, timed-out runs) and the per-case full_limit, on
synthetic case entries; the two tests that run the real checker are skipped without python-flint.
"""
import contextlib
import io
import json
import pathlib
import tempfile
import types
import unittest

from reproducibility import native_results as NR
from reproducibility.test_arb_reference import EXACT_OUT

try:
    import flint  # noqa: F401
    HAVE_FLINT = True
except ImportError:  # pragma: no cover
    HAVE_FLINT = False

NOT_RUN = {'ran': False, 'reason': 'not run (--no-check)'}


def fake_environment():
    return {'generated_utc': '2026-10-07T00:00:00+00:00', 'os': {'system': 'Windows', 'platform': 'Windows-11'},
            'cpu': 'test CPU', 'logical_cores': 16, 'ram_bytes': 2 ** 34, 'python': {'version': '3.14.0'},
            'flint': {'python_flint': '0.9.0', 'flint': '3.6.0'},
            'executable': {'path': 'C:/x/JacobiRoots.exe', 'sha256': '0' * 64, 'embedded_compiler_strings': []},
            'git': {}}


def fake_case(cid='exact-n2-d10', check=None, stdout=EXACT_OUT, **extra):
    case = NR.CASE_BY_ID[cid]
    entry = {'id': cid, 'args': case.args, 'argv': case.argv, 'purpose': case.purpose, 'group': case.group,
             'quick_only': case.quick_only, 'expected_status': case.expected_status,
             'expected_exit': case.expected_exit, **NR.case_parameters(case.argv),
             'output': NR.parse_output(stdout, ''),
             'runs': [{'status': case.expected_status, 'exit_code': case.expected_exit, 'wall_s': 0.013,
                       'memory': {}, 'timed_out': False}],
             'repeats': 1, 'wall_median_s': 0.013, 'peak_memory_max_bytes': 5 * NR.MB,
             'status': case.expected_status, 'exit_code': case.expected_exit, 'exit_codes': [case.expected_exit],
             'statuses': [case.expected_status], 'timed_out': False, 'stdout_identical_across_repeats': True,
             'expected_ok': True, 'timeout_s': 3600.0, 'stdout_file': 'runs/%s.stdout.txt' % cid,
             'stderr_file': 'runs/%s.stderr.txt' % cid, 'check': dict(check or NOT_RUN)}
    entry.update(extra)
    NR.finalize_case(entry)
    return entry


def fake_report(cases):
    return {'schema_version': 1, 'configuration': {'check': False, 'skip_check': [], 'timeout_s': 3600.0},
            'environment': fake_environment(), 'cases': cases}


def passed_result(nodes, weights=None, moments=(), legendre=0, status='COMPLETE_ENCLOSURE'):
    return {'passed': True, 'status': status, 'checked_nodes': list(range(nodes)),
            'checked_weights': list(range(nodes if weights is None else weights)), 'failures': [], 'undecided': [],
            'moment_checks': [{'m': m, 'passed': True} for m in moments], 'legendre_arb_checks': legendre}


def symmetric_stdout(printed):
    return ''.join('root[%d] = 0.5  radius <= 1.00e-01\nweight[%d] = 1e+00  radius <= 1.00e-01\n' % (l, l)
                   for l in range(printed)) + 'n=... COMPLETE_ENCLOSURE\n'


def quiet_main(argv):
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        return NR.main(argv)


class TestUncheckedCases(unittest.TestCase):
    """R1: a case whose check did not run is not a verified case, and the tables say so."""

    def test_summary_notes_and_strict_exit(self):
        report = fake_report([fake_case(), fake_case('tie-n2-d1', stdout=EXACT_OUT)])
        with tempfile.TemporaryDirectory() as tmp:
            NR.write_outputs(report, pathlib.Path(tmp))
            table = (pathlib.Path(tmp) / 'native-table.md').read_text(encoding='utf-8')
        summary = report['summary']
        self.assertTrue(summary['all_passed'])
        self.assertFalse(summary['all_verified'])
        self.assertEqual(summary['unchecked'], ['exact-n2-d10', 'tie-n2-d1'])
        self.assertIn('No independent check was run (not run (--no-check))', table)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(NR.exit_status(report, types.SimpleNamespace(strict=False)), 0)
            self.assertEqual(NR.exit_status(report, types.SimpleNamespace(strict=True)), 1)
        # one checked and one skipped case: a note names the skipped one
        checked = {'ran': True, 'passed': True, 'wall_s': 0.1, 'result': passed_result(2, moments=range(4))}
        report = fake_report([fake_case(check=checked),
                              fake_case('tie-n2-d1', check={'ran': False, 'reason': 'skipped (--skip-check)'})])
        notes = NR.table_notes(report)
        self.assertIn('tie-n2-d1: no independent check (skipped (--skip-check)).', notes)
        self.assertFalse(report['cases'][1]['verified'])
        self.assertTrue(report['cases'][0]['verified'])

    def test_check_only_records_skips_and_rejects_unknown_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp)
            (out / 'runs').mkdir()
            (out / 'runs' / 'exact-n2-d10.stdout.txt').write_text(EXACT_OUT, encoding='utf-8')
            (out / 'runs' / 'exact-n2-d10.stderr.txt').write_text('', encoding='utf-8')
            (out / 'native-results.json').write_text(json.dumps(fake_report([fake_case()])), encoding='utf-8')
            # R2: a typo in --cases (or --skip-check) is an error, not a silent no-op
            for bad in (['--cases', 'tpyo'], ['--skip-check', 'tpyo'], ['--cases', 'tie-n2-d1']):   # (not in it)
                with self.assertRaises(SystemExit, msg=bad):
                    quiet_main(['--check-only', '--outdir', tmp] + bad)
            with tempfile.TemporaryDirectory() as other:     # --quick selects no case of a JSON without quick cases
                (pathlib.Path(other) / 'native-results.json').write_text(
                    json.dumps(fake_report([fake_case('tie-n2-d1-refl')])), encoding='utf-8')
                with self.assertRaises(SystemExit):
                    quiet_main(['--check-only', '--quick', '--outdir', other])
            # R1: the skip list is recorded and the configuration describes the checks now in the JSON
            self.assertEqual(quiet_main(['--check-only', '--skip-check', 'exact-n2-d10', '--outdir', tmp]), 0)
            self.assertEqual(quiet_main(['--check-only', '--skip-check', 'exact-n2-d10', '--strict',
                                         '--outdir', tmp]), 1)
            report = json.loads((out / 'native-results.json').read_text(encoding='utf-8'))
        self.assertEqual(report['configuration']['skip_check'], ['exact-n2-d10'])
        self.assertFalse(report['configuration']['check'])
        self.assertEqual(report['checker_environment']['skip_check'], ['exact-n2-d10'])
        self.assertEqual(report['summary']['unchecked'], ['exact-n2-d10'])
        self.assertFalse(report['summary']['all_verified'])

    @unittest.skipUnless(HAVE_FLINT, 'python-flint is not installed')
    def test_check_only_with_the_real_checker(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp)
            (out / 'runs').mkdir()
            (out / 'runs' / 'exact-n2-d10.stdout.txt').write_text(EXACT_OUT, encoding='utf-8')
            (out / 'runs' / 'exact-n2-d10.stderr.txt').write_text('', encoding='utf-8')
            (out / 'native-results.json').write_text(json.dumps(fake_report([fake_case()])), encoding='utf-8')
            self.assertEqual(quiet_main(['--check-only', '--strict', '--check-timeout', '300', '--outdir', tmp]), 0)
            report = json.loads((out / 'native-results.json').read_text(encoding='utf-8'))
        case = report['cases'][0]
        self.assertTrue(case['check']['isolated'])
        self.assertTrue(case['verified'])
        self.assertTrue(report['configuration']['check'])
        self.assertEqual(case['table']['check'], 'all 2 nodes+weights; moments 0-3')


class TestCheckerResultHandling(unittest.TestCase):
    """R5: a check passes only if the checker's result is consistent; R3: the checker has a time limit."""

    def run_fake(self, result, stdout=EXACT_OUT):
        fake = types.SimpleNamespace(check_run=lambda *args, **kwargs: result)
        saved = NR._checker_module
        NR._checker_module = lambda: fake
        try:
            return NR.run_checker(['-n', '2'], stdout, '', 0, 1000, 12345, timeout=None)
        finally:
            NR._checker_module = saved

    def test_inconsistent_results_fail(self):
        good = passed_result(2)
        self.assertTrue(self.run_fake(good)['passed'])
        for bad in ({'passed': True, 'failures': [{'index': 0, 'kind': 'round', 'detail': 'bad'}]},
                    dict(good, failures=[{'index': 0, 'kind': 'x', 'detail': 'y'}]),
                    dict(good, undecided=[{'index': 0, 'kind': 'x', 'detail': 'y'}]),
                    dict(good, checked_nodes=[]),
                    {k: v for k, v in good.items() if k != 'checked_nodes'},
                    {k: v for k, v in good.items() if k != 'failures'},
                    dict(good, passed=1)):
            entry = self.run_fake(bad)
            self.assertFalse(entry['passed'], bad)
        entry = self.run_fake(dict(good, checked_nodes=[]))
        self.assertIn('none of the 2 printed nodes was checked', entry['error'])
        self.assertEqual(NR.check_text(fake_case(check=entry)), 'FAILED')

    def test_checker_timeout(self):
        entry = NR.run_checker(['-n', '2', '-a', '0', '-b', '6', '-d', '10', '-w'], EXACT_OUT, '', 0, 1000, 12345,
                               timeout=0.05)
        self.assertTrue(entry['ran'])
        self.assertFalse(entry['passed'])
        self.assertTrue(entry.get('timed_out'), entry)
        self.assertIn('timed out after 0.05 s', entry['error'])
        self.assertLess(entry['wall_s'], 30)

    @unittest.skipUnless(HAVE_FLINT, 'python-flint is not installed')
    def test_isolated_checker_passes_genuine_output(self):
        entry = NR.run_checker(['-n', '2', '-a', '0', '-b', '6', '-d', '10', '-w'], EXACT_OUT, '', 0, 1000, 12345,
                               timeout=300)
        self.assertTrue(entry['passed'], entry.get('error'))
        self.assertTrue(entry['isolated'])
        self.assertEqual(entry['result']['checked_weights'], [0, 1])


class TestTableCells(unittest.TestCase):
    def test_symmetric_rule_wording(self):
        # R4: a symmetric rule prints only the positive zeros (and the zero 0 for odd n with -w)
        check = {'ran': True, 'passed': True, 'result': passed_result(500, moments=range(5), legendre=500)}
        text = NR.check_text(fake_case('leg-1000-d100', check=check, stdout=symmetric_stdout(500)))
        self.assertEqual(text, 'all 1000 nodes+weights (500 printed, symmetric); moments 0-4 + Arb Legendre')
        check = {'ran': True, 'passed': True, 'result': passed_result(501, moments=range(5))}
        text = NR.check_text(fake_case('geg-1001-d60', check=check, stdout=symmetric_stdout(501)))
        self.assertEqual(text, 'all 1001 nodes+weights (501 printed, symmetric); moments 0-4')
        check = {'ran': True, 'passed': True, 'result': passed_result(1000, moments=range(5))}
        text = NR.check_text(fake_case('gen-1000-d100', check=check, stdout=symmetric_stdout(1000)))
        self.assertEqual(text, 'all 1000 nodes+weights; moments 0-4')

    def test_timed_out_row(self):
        # R6: a killed run shows the limit, not its partial time, and no memory
        entry = fake_case('gen-1e6-k500000-d30-nw', timed_out=True, timeout_s=0.5, wall_median_s=0.51,
                          peak_memory_max_bytes=int(42.9 * NR.MB), output=NR.parse_output('', ''),
                          check={'ran': False, 'reason': 'not run (program timed out)'})
        self.assertEqual(entry['table']['wall_median_s'], '>0.50')
        self.assertEqual(entry['table']['peak_memory_mb'], '-')
        report = fake_report([entry])
        self.assertIn('$>$0.50', NR.latex_table(report))
        self.assertTrue(any('timed out after 0.50 s' in note for note in NR.table_notes(report)))


class TestCaseMatrix(unittest.TestCase):
    def test_full_limit_per_case(self):
        # finding 3: gen-3000-d100 checks every entry; --full-limit overrides every case
        args = types.SimpleNamespace(full_limit=None)
        self.assertEqual(NR.case_full_limit('gen-3000-d100', args), 3000)
        self.assertEqual(NR.case_full_limit('gen-10000-d20', args), NR.DEFAULT_FULL_LIMIT)
        self.assertEqual(NR.case_full_limit('not-a-case', args), NR.DEFAULT_FULL_LIMIT)
        self.assertEqual(NR.case_full_limit('gen-3000-d100', types.SimpleNamespace(full_limit=10)), 10)
        # 36 cases of the first final run plus 4 added after review: the reflected tie in -k mode, the hard
        # large-alpha single weight, BRUNS_AND_STURM_FAILED, and a natural failure without -B
        self.assertEqual(len(NR.full_matrix()), 40)
        for cid in ('tie-n2-k1-d1-refl', 'hard-alpha-2e5-k0-d20', 'fail-bruns-k-B1', 'natural-fail-huge-alpha'):
            self.assertIn(cid, NR.CASE_BY_ID)


if __name__ == '__main__':
    unittest.main()
