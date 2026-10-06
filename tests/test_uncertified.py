"""Runs whose root indices are not proven (exit 1): what the printed intervals still guarantee, and the diagnostics.

NOT_CERTIFIED, STURM_FAILED and BRUNS_AND_STURM_FAILED leave the index of a printed root unproven: each printed
interval contains a zero of P_n (the residual certificate is unconditional), but not necessarily the zero whose index
it is labelled with.  DIGITS_NOT_CERTIFIED proves the indices and only leaves some roundings undecided.
"""
import unittest
from fractions import Fraction

from tests.harness import run, parse
from tests.jacobi_check import common, count_above, count_at_least
from tests.make_golden import GOLDEN, UNPROVEN_INDEX_CASES, record

ALL_ROOTS = ('-n', '13', '-a', '-1/2', '-d', '5', '-B', '1')               # NOT_CERTIFIED, labels 0, 1, 2, 4 wrong
STURM = ('-n', '10', '-a', '3', '-b', '1', '-d', '5', '-k', '6', '-B', '4')  # STURM_FAILED
BRUNS = ('-n', '4', '-d', '5', '-k', '0', '-B', '1')                       # BRUNS_AND_STURM_FAILED
K_MISLABELLED = ('-n', '7', '-a', '-1/2', '-d', '5', '-k', '2', '-B', '1')  # STURM_FAILED, interval misses zero 2
GENERAL = ('-n', '9', '-a', '3', '-b', '1', '-d', '5', '-B', '1')          # NOT_CERTIFIED, alpha != beta
NOT_ABOVE_ZERO = ('-n', '3', '-d', '5', '-B', '1')                          # NOT_CERTIFIED, only 'not above 0'
INTERVAL_NOTE = 'contains a zero of P_n, but not necessarily the zero with'


def params(args):
    a = args[args.index('-a') + 1] if '-a' in args else '0'
    b = args[args.index('-b') + 1] if '-b' in args else a
    return int(args[args.index('-n') + 1]), Fraction(a), Fraction(b)


def zeros_in(n, alpha, beta, lo, hi):
    """Number of zeros of P_n in [lo, hi]."""
    A, B, Q = common(alpha, beta)
    return count_at_least(n, A, B, Q, lo) - count_above(n, A, B, Q, hi)


def holds_zero(n, alpha, beta, l, lo, hi):
    """Is the l-th largest zero of P_n in [lo, hi]?"""
    A, B, Q = common(alpha, beta)
    return count_at_least(n, A, B, Q, lo) >= l + 1 and count_above(n, A, B, Q, hi) <= l


class IndexNotProven(unittest.TestCase):
    def assert_intervals(self, args, some_label_wrong):
        """Every printed interval holds a zero of P_n; with some_label_wrong, some interval misses its labelled zero."""
        n, alpha, beta = params(args)
        rc, so, _ = run(*args)
        roots, _, _ = parse(so)
        self.assertTrue(roots)
        wrong = 0
        for l, value, radius in roots:
            z, r = Fraction(value), Fraction(radius)
            self.assertGreaterEqual(zeros_in(n, alpha, beta, z - r, z + r), 1, 'root[%d] holds no zero' % l)
            wrong += not holds_zero(n, alpha, beta, l, z - r, z + r)
        if some_label_wrong:
            self.assertGreater(wrong, 0)

    def test_all_roots_mode_reports_unproven_completeness(self):
        rc, so, se = run(*ALL_ROOTS)
        _, _, status = parse(so)
        self.assertEqual((rc, status), (1, 'NOT_CERTIFIED'))
        self.assertIn('completeness not proven (enclosures overlapping a neighbour: root[0], root[1], ', se)
        self.assertIn('each printed interval ' + INTERVAL_NOTE + ' its index', se)
        self.assert_intervals(ALL_ROOTS, some_label_wrong=True)

    def test_symmetric_enclosure_not_above_zero_is_named(self):
        _, _, se = run(*ALL_ROOTS)
        self.assertRegex(se, r'enclosures not above 0: root\[\d+\]')

    def test_symmetric_failure_with_no_overlap(self):
        rc, so, se = run(*NOT_ABOVE_ZERO)
        _, _, status = parse(so)
        self.assertEqual((rc, status), (1, 'NOT_CERTIFIED'))
        self.assertTrue(se.startswith('completeness not proven (enclosures not above 0: root[0])\n'))
        self.assertNotIn('overlapping', se)
        self.assert_intervals(NOT_ABOVE_ZERO, some_label_wrong=False)

    def test_general_case_lists_only_overlaps(self):
        rc, so, se = run(*GENERAL)
        _, _, status = parse(so)
        self.assertEqual((rc, status), (1, 'NOT_CERTIFIED'))
        self.assertIn('completeness not proven (enclosures overlapping a neighbour: '
                      'root[0], root[1], root[2], root[3], root[4] and 4 more)\n', se)
        self.assertNotIn('not above 0', se)
        self.assert_intervals(GENERAL, some_label_wrong=False)

    def test_single_root_sturm_failure(self):
        rc, so, se = run(*STURM)
        _, _, status = parse(so)
        self.assertEqual((rc, status), (1, 'STURM_FAILED'))
        self.assertIn('index not proven: Sturm counts do not isolate the enclosure of root[6]', se)
        self.assertIn('the printed interval ' + INTERVAL_NOTE + ' index 6', se)
        self.assert_intervals(STURM, some_label_wrong=False)

    def test_single_root_bruns_and_sturm_failure(self):
        rc, so, se = run(*BRUNS)
        _, _, status = parse(so)
        self.assertEqual((rc, status), (1, 'BRUNS_AND_STURM_FAILED'))
        self.assertIn("index not proven: neither Bruns' bounds nor Sturm counts isolate the enclosure of root[0]", se)
        self.assertIn('the printed interval ' + INTERVAL_NOTE + ' index 0', se)
        self.assert_intervals(BRUNS, some_label_wrong=False)

    def test_single_root_label_can_be_wrong(self):
        rc, so, se = run(*K_MISLABELLED)
        _, _, status = parse(so)
        self.assertEqual((rc, status), (1, 'STURM_FAILED'))
        self.assertIn('index not proven', se)
        self.assert_intervals(K_MISLABELLED, some_label_wrong=True)

    def test_quiet_keeps_the_reason_but_not_the_interval_note(self):
        for args in (ALL_ROOTS, STURM):
            with self.subTest(args=args):
                rc, so, se = run(*args, '-q')
                self.assertEqual(rc, 1)
                self.assertRegex(se, r'(completeness|index) not proven')
                self.assertNotIn(INTERVAL_NOTE, se)

    def test_diagnostic_precedes_the_digit_diagnostics(self):
        _, _, se = run(*ALL_ROOTS)
        self.assertLess(se.index('completeness not proven'), se.index('does not fix decimal'))

    def test_golden_outputs(self):
        for name, args in UNPROVEN_INDEX_CASES:
            with self.subTest(case=name):
                expected = (GOLDEN / (name + '.txt')).read_text(encoding='utf-8')
                self.assertEqual(record(name, args), expected)

    def test_proven_indices_have_no_index_diagnostic(self):
        cases = [('-n', '10', '-d', '100', '-B', '8', '-q'),               # DIGITS_NOT_CERTIFIED: indices proven
                 ('-n', '13', '-a', '-1/2', '-d', '5'),                     # certified
                 ('-n', '10', '-a', '3', '-b', '1', '-d', '5', '-k', '6')]  # certified, single root
        for args in cases:
            with self.subTest(args=args):
                _, _, se = run(*args)
                self.assertNotIn('not proven', se.replace('(not decided: index not proven)', ''))
                self.assertNotIn(INTERVAL_NOTE, se)


if __name__ == '__main__':
    unittest.main()
