"""Command-line behaviour of -b and of the general (alpha != beta) mode."""
import pathlib
import tempfile
import unittest

from tests.harness import run, parse


class CommandLine(unittest.TestCase):
    def test_b_default_is_alpha_and_symmetric_summary_has_no_b(self):
        rc, so, _ = run('-n', '6', '-a', '3/2', '-d', '10', '-q')
        self.assertEqual(rc, 0)
        _, summary, status = parse(so)
        self.assertNotIn('b', summary)
        self.assertEqual(summary['roots'], '3')

    def test_b_only(self):
        rc, so, _ = run('-n', '6', '-b', '3/2', '-d', '10', '-q')
        self.assertEqual(rc, 0)
        _, summary, status = parse(so)
        self.assertEqual((summary['a'], summary['b'], summary['roots'], status), ('0', '3/2', '6', 'COMPLETE_ENCLOSURE'))

    def test_b_is_canonical(self):
        rc, so, _ = run('-n', '6', '-a', '0', '-b', '2.5', '-d', '10', '-q')
        _, summary, _ = parse(so)
        self.assertEqual(summary['b'], '5/2')

    def test_b_errors(self):
        rc, _, se = run('-n', '6', '-b', 'abc')
        self.assertEqual(rc, 2)
        self.assertIn("-b: cannot read 'abc'", se)
        rc, _, se = run('-n', '6', '-b', '-1')
        self.assertEqual(rc, 2)
        self.assertIn('-b must be > -1', se)

    def test_usage_mentions_b(self):
        rc, _, se = run('-x')
        self.assertEqual(rc, 2)
        self.assertIn('[-b P/Q]', se)
        self.assertIn(' [-q] [-w] [-o FILE]', se)

    def test_usage_mentions_j(self):
        rc, _, se = run('-x')
        self.assertEqual(rc, 2)
        self.assertIn('[-k INDEX] [-j N] [-q] [-w] [-o FILE]', se)

    def test_k_range_general(self):
        rc, so, _ = run('-n', '6', '-b', '1', '-k', '5', '-d', '10')
        self.assertEqual(rc, 0)
        roots, _, status = parse(so)
        self.assertEqual([r[0] for r in roots], [5])
        self.assertEqual(status, 'ISOLATED_BY_STURM')
        rc, _, se = run('-n', '6', '-b', '1', '-k', '6', '-d', '10')
        self.assertEqual(rc, 2)
        self.assertIn('-k must be in [0, 6)', se)

    def test_k_range_symmetric_unchanged(self):
        rc, _, se = run('-n', '6', '-k', '3', '-d', '10')
        self.assertEqual(rc, 2)
        self.assertIn('-k must be in [0, 3)', se)

    def test_negative_values_in_output_and_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / 'r.txt'
            rc, so, _ = run('-n', '5', '-a', '0', '-b', '2', '-d', '8', '-o', str(out))
            self.assertEqual(rc, 0)
            roots, _, _ = parse(so)
            self.assertEqual(len(roots), 5)
            self.assertTrue(roots[-1][1].startswith('-'))
            lines = out.read_text(encoding='utf-8').splitlines()
            self.assertEqual(len(lines), 5)
            self.assertTrue(lines[-1].split()[1].startswith('-'))
            self.assertRegex(lines[-1], r'^4 -\d\.\d{13} \S+$')   # index, value with d+5 = 13 decimals, radius


if __name__ == '__main__':
    unittest.main()
