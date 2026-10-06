"""Gauss-Jacobi quadrature weights (-w): known values, format, statuses, refinement, and independent oracles."""
import pathlib
import re
import tempfile
import unittest
from fractions import Fraction

from tests.harness import run, parse, parse_weights
from tests.jacobi_check import check_output, check_weight, check_moments, full_rule


def run_w(*args):
    """(exit code, stdout, stderr, roots, weights, summary, status) of one run."""
    rc, so, se = run(*args)
    roots, summary, status = parse(so)
    return rc, so, se, roots, parse_weights(so), summary, status


def values(rows):
    return [row[1] for row in rows]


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
        self.assertNotEqual(run('-n', '1300', '-a', big, '-k', '0', '-w', '-q')[0], 2)

    def test_classical_mu0_is_fast_at_high_precision(self):
        # closed forms for integer and half-integer alpha, beta; MPFR's lnGamma would take about 40 s here
        for args in [('-a', '-1/2'), ('-a', '3', '-b', '1'), ('-a', '0', '-b', '-1/2')]:
            with self.subTest(args=args):
                rc, so, _ = run('-n', '2', *args, '-d', '10000', '-w', '-q', timeout=20)
                self.assertEqual(rc, 0, so)


if __name__ == '__main__':
    unittest.main()
