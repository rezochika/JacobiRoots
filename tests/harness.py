"""Run the JacobiRoots executable and parse its output."""
import os
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent


def exe():
    p = os.environ.get('JACOBI_EXE')
    if p:
        return p
    for c in (ROOT / 'cmake-build-release' / 'JacobiRoots.exe', ROOT / 'cmake-build-release' / 'JacobiRoots',
              ROOT / 'cmake-build-debug' / 'JacobiRoots.exe', ROOT / 'build' / 'JacobiRoots'):
        if c.exists():
            return str(c)
    raise RuntimeError('JacobiRoots executable not found; build it or set JACOBI_EXE')


def run(*args, cwd=None, timeout=1200):
    """Returns (exit code, stdout, stderr); a run longer than timeout seconds raises subprocess.TimeoutExpired."""
    r = subprocess.run([exe(), *map(str, args)], capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=cwd, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


ROOT_LINE = re.compile(r'^root\[(\d+)\] = (-?\d+\.\d+)  radius <= (\S+)$')


def parse(stdout):
    """Splits program output into roots [(index, value text, radius text)], summary fields and the status word."""
    roots, summary, status = [], {}, None
    for line in stdout.splitlines():
        m = ROOT_LINE.match(line)
        if m:
            roots.append((int(m.group(1)), m.group(2), m.group(3)))
        elif line.startswith('n='):
            parts = line.split()
            status = parts[-1]
            for tok in parts[:-1]:
                key, _, val = tok.partition('=')
                summary[key] = val
    return roots, summary, status


def normalize(text):
    """Blanks the timing fields so outputs can be compared exactly."""
    return re.sub(r'newton=\d+\.\d+s certificate=\d+\.\d+s', 'newton=Ts certificate=Ts', text)
