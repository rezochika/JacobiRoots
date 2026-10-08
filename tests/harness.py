"""Run the JacobiRoots executable and parse its output."""
import os
import ctypes
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent


def exe():
    p = os.environ.get('JACOBI_EXE')
    if p:
        return str(pathlib.Path(p).resolve())   # absolute: subprocess on Windows does not find 'dir/x.exe' without a './'
    for build in ('cmake-build-release', 'cmake-build-debug', 'build'):
        for config in ('', 'Release', 'Debug', 'RelWithDebInfo', 'MinSizeRel'):
            for name in ('JacobiRoots.exe', 'JacobiRoots'):
                candidate = ROOT / build / config / name
                if candidate.is_file():
                    return str(candidate)
    raise RuntimeError('JacobiRoots executable not found; build it or set JACOBI_EXE')


def run(*args, cwd=None, timeout=1200, env=None):
    """Returns (exit code, stdout, stderr); a run longer than timeout seconds raises subprocess.TimeoutExpired.

    env adds to (or overrides) the inherited environment variables, e.g. {'JACOBI_PARALLEL': 'process'}.
    """
    environment = None if env is None else {**os.environ, **env}
    r = subprocess.run([exe(), *map(str, args)], capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=cwd, timeout=timeout, env=environment)
    return r.returncode, r.stdout, r.stderr


ROOT_LINE = re.compile(r'^root\[(\d+)\] = (-?\d+\.\d+)  radius <= (\S+)$')
WEIGHT_LINE = re.compile(r'^weight\[(\d+)\] = (\S+)(?:  radius <= (\S+))?$')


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


def parse_weights(stdout):
    """The -w weight lines [(index, value text, radius text)]; an undecided weight has the value 'undecided' and radius None."""
    weights = []
    for line in stdout.splitlines():
        m = WEIGHT_LINE.match(line)
        if m:
            weights.append((int(m.group(1)), m.group(2), m.group(3)))
    return weights


def normalize(text):
    """Blanks timings and the native C long limit for portable golden records.

    Only the correct native limit is replaced, so a wrong range diagnostic still fails.
    """
    n_max = ((1 << (8 * ctypes.sizeof(ctypes.c_long) - 1)) - 1) // 4
    text = text.replace('-n expects an integer in [2, %d]' % n_max,
                        '-n expects an integer in [2, <N_MAX>]')
    return re.sub(r'newton=\d+\.\d+s certificate=\d+\.\d+s', 'newton=Ts certificate=Ts', text)
