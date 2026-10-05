"""The symmetric case (alpha = beta) must keep its output byte for byte."""
import pathlib
import unittest

from tests.harness import run, normalize
from tests.make_golden import CASES, GOLDEN, record


class SymmetricRegression(unittest.TestCase):
    def test_golden_outputs(self):
        for name, args in CASES:
            with self.subTest(case=name):
                expected = (GOLDEN / (name + '.txt')).read_text(encoding='utf-8')
                self.assertEqual(record(name, args), expected)

    def test_b_equal_to_a_is_the_symmetric_case(self):
        # once -b exists, -a 3/2 -b 3/2 (and the non-reduced 6/4) must give exactly the -a 3/2 output
        rc0, so0, _ = run('-n', '12', '-a', '3/2', '-d', '20', '-q')
        for b in ('3/2', '6/4', '1.5'):
            with self.subTest(b=b):
                rc, so, _ = run('-n', '12', '-a', '3/2', '-b', b, '-d', '20', '-q')
                self.assertEqual((rc, normalize(so)), (rc0, normalize(so0)))


if __name__ == '__main__':
    unittest.main()
