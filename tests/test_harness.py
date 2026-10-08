"""Executable discovery must cover the documented native CMake layouts."""
import pathlib
import tempfile
import unittest
from unittest.mock import patch

from tests import harness


class ExecutableDiscovery(unittest.TestCase):
    def test_native_build_layouts(self):
        for relative in ('build/JacobiRoots.exe', 'cmake-build-debug/JacobiRoots',
                         'build/Release/JacobiRoots.exe', 'build/Debug/JacobiRoots'):
            with self.subTest(layout=relative), tempfile.TemporaryDirectory() as tmp:
                root = pathlib.Path(tmp)
                binary = root / relative
                binary.parent.mkdir(parents=True)
                binary.touch()
                with patch.object(harness, 'ROOT', root), patch.dict('os.environ', {}, clear=True):
                    self.assertEqual(harness.exe(), str(binary))

    def test_explicit_executable_takes_precedence(self):
        with patch.dict('os.environ', {'JACOBI_EXE': 'chosen-binary'}):
            self.assertEqual(harness.exe(), str(pathlib.Path('chosen-binary').resolve()))   # made absolute

    def test_wrong_order_limit_is_not_normalized(self):
        diagnostic = "-n expects an integer in [2, 123], got '1'\n"
        self.assertEqual(harness.normalize(diagnostic), diagnostic)


class WeightLines(unittest.TestCase):
    def test_parse_weights(self):
        out = ('root[0] = 0.9061798459  radius <= 3.87e-11\n'
               'weight[0] = 2.369268851e-01  radius <= 4.39e-11\n'
               'weight[1] = undecided\n'
               'n=5 a=0 digits=10 COMPLETE_ENCLOSURE\n')
        self.assertEqual(harness.parse_weights(out), [(0, '2.369268851e-01', '4.39e-11'), (1, 'undecided', None)])


if __name__ == '__main__':
    unittest.main()
