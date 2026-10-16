"""Measure the parallel all-roots backends (-j) for threshold calibration and the speedup grid.

Run: python -m tests.benchmark_parallel --calibrate [--thread-exe cmake-build-ts/JacobiRoots.exe] [--runs 5]
     python -m tests.benchmark_parallel --grid [--thread-exe ...] [--max-seconds 300] [--runs 2]

Every sample is a fresh process with -q; a case's time is the minimum wall time of --runs samples. The process
backend uses the harness executable (JACOBI_EXE or discovery), and the optional thread backend uses --thread-exe,
which must be linked against a thread-safe MPFR build (see docs/verification.md). Backends are forced with
JACOBI_PARALLEL, so the program's thresholds do not interfere. Every speedup uses the normal build's -j 1 time;
the grid also reports the thread build's own -j 1 time and its ratio to the normal serial time. A historical
measurement on the 2026-10-07 MinGW machine found about 1.3x slower serial timings for its emulated TLS thread
build; this is not a claim about the
current machine. Output is Markdown tables on stdout.
"""
import argparse
import math
import os
import pathlib
import subprocess
import time

from tests.harness import exe

GENERAL = ['-a', '1/2', '-b', '-1/3']
CALIBRATION = [(n, d, params) for params in (GENERAL, [])
               for n, d in ((20, 16), (50, 30), (100, 50), (100, 100), (200, 100), (300, 100), (400, 100), (200, 300),
                            (400, 300), (600, 300))]
GRID = [(n, d, params, w) for n in (1000, 3000, 10000) for d in (16, 100, 1000)
        for params in (GENERAL, []) for w in (False, True)]
JOBS = (2, 4, 8, 16)


def work(n, d, params):
    """Return cnt * n * T as run() estimates it (T without extra bits of clustered zeros)."""
    cnt = n if params else n // 2
    return cnt * n * (math.ceil(d * 3.3219280948873626) + 32)


def label(params):
    return 'a=1/2 b=-1/3' if params else 'Legendre'


def timed(executable, args, env, runs, timeout):
    """Return the minimum wall time of fresh processes; raise if any sample fails."""
    best = None
    for _ in range(runs):
        begin = time.perf_counter()
        result = subprocess.run([executable, *args, '-q'], capture_output=True, text=True, encoding='utf-8',
                                errors='replace', env={**os.environ, **env}, timeout=timeout)
        elapsed = time.perf_counter() - begin
        if result.returncode != 0:
            raise RuntimeError('%s %s: exit %d\n%s' % (executable, ' '.join(args), result.returncode,
                                                       result.stderr))
        best = elapsed if best is None else min(best, elapsed)
    return best


def backends(args):
    yield 'process', exe(), {'JACOBI_PARALLEL': 'process'}
    if args.thread_exe:
        yield 'thread', str(pathlib.Path(args.thread_exe).resolve()), {'JACOBI_PARALLEL': 'thread'}


def crossover(samples):
    """Return the smallest measured work where it and every larger case gain at least 10% over serial.

    Samples are (work, serial, parallel) triples in any order. All samples at equal work must pass.
    Return None when the largest measured work does not pass.
    """
    by_work = {}
    for amount, serial, parallel in samples:
        by_work.setdefault(amount, []).append((serial, parallel))
    threshold = None
    for amount in sorted(by_work, reverse=True):
        if not all(parallel <= 0.9 * serial for serial, parallel in by_work[amount]):
            break
        threshold = amount
    return threshold


def calibrate(args):
    selected = list(backends(args))
    names = [name for name, _, _ in selected]
    print('| n | d | parameters | work | serial | ' + ' | '.join('%s -j 16 (speedup)' % name for name in names) + ' |')
    print('|---|---|---|---|---|' + '---|' * len(names))
    samples = {name: [] for name in names}
    for n, d, params in sorted(CALIBRATION, key=lambda case: work(*case)):
        base = ['-n', str(n), '-d', str(d), *params]
        serial = timed(exe(), base + ['-j', '1'], {'JACOBI_PARALLEL': 'serial'}, args.runs, args.timeout)
        cells = []
        for name, executable, env in selected:
            parallel = timed(executable, base + ['-j', '16'], env, args.runs, args.timeout)
            cells.append('%.4f s (%.2fx)' % (parallel, serial / parallel))
            samples[name].append((work(n, d, params), serial, parallel))
        print('| %d | %d | %s | %.3g | %.4f s | %s |' %
              (n, d, label(params), work(n, d, params), serial, ' | '.join(cells)))
    for name in names:
        amount = crossover(samples[name])
        if amount is None:
            largest = max(sample[0] for sample in samples[name])
            print('%s: the largest case (work %.3g) did not gain 10%%; raise the constant above the largest work measured'
                  % (name, largest))
        else:
            suggested = 2 * amount
            digits = 10 ** (len('%d' % suggested) - 1)
            serial_ms = 1000 * min(serial for work_amount, serial, _ in samples[name] if work_amount == amount)
            print('%s: crossover at work %.3g (%.0f ms of serial work); suggested PAR_MIN_WORK = %.1g (twice, rounded up)'
                  % (name, amount, serial_ms, math.ceil(suggested / digits) * digits))


def grid(args):
    selected = list(backends(args))
    names = [name for name, _, _ in selected]
    columns = ['%s -j %d' % (name, jobs) for name in names for jobs in JOBS]
    if args.thread_exe:
        columns.insert(len(JOBS), 'thread build -j 1')
    print('| n | d | parameters | -w | serial | ' + ' | '.join(columns) + ' |')
    print('|---|---|---|---|---|' + '---|' * len(columns))
    for n, d, params, weights in GRID:
        base = ['-n', str(n), '-d', str(d), *params] + (['-w'] if weights else [])
        serial_timeout = args.max_seconds or args.timeout
        try:
            process_serial = timed(exe(), base + ['-j', '1'], {'JACOBI_PARALLEL': 'serial'}, args.runs,
                                   serial_timeout)
        except subprocess.TimeoutExpired:
            print('| %d | %d | %s | %s | not measured (over %g s) |' %
                  (n, d, label(params), 'yes' if weights else 'no', serial_timeout))
            continue
        cells = []
        for name, executable, env in selected:
            if name == 'thread':
                thread_serial = timed(executable, base + ['-j', '1'], {'JACOBI_PARALLEL': 'serial'}, args.runs,
                                      args.timeout)
                cells.append('%.2f s (%.1fx)' % (thread_serial, process_serial / thread_serial))
            for jobs in JOBS:
                parallel = timed(executable, base + ['-j', str(jobs)], env, args.runs, args.timeout)
                cells.append('%.2f s (%.1fx)' % (parallel, process_serial / parallel))
        print('| %d | %d | %s | %s | %.2f s | %s |' %
              (n, d, label(params), 'yes' if weights else 'no', process_serial, ' | '.join(cells)))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--calibrate', action='store_true', help='measure the small cases that place the serial threshold')
    parser.add_argument('--grid', action='store_true', help='measure the speedup grid of docs/related-work.md')
    parser.add_argument('--thread-exe', help='an executable linked against a thread-safe MPFR build')
    parser.add_argument('--runs', type=int, default=3, help='samples per case; the minimum counts (default: 3)')
    parser.add_argument('--max-seconds', type=float, default=300,
                        help='grid: skip a row whose process serial run exceeds this (0: use --timeout)')
    parser.add_argument('--timeout', type=float, default=3600, help='seconds allowed per run')
    args = parser.parse_args(argv)
    if not (args.calibrate or args.grid):
        parser.error('choose --calibrate or --grid')
    if args.runs < 1:
        parser.error('--runs must be at least 1')
    if args.calibrate:
        calibrate(args)
    if args.grid:
        grid(args)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
