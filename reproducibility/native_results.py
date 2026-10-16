"""Native runner and table generator for the JacobiRoots paper.

Runs the pinned JacobiRoots executable on a fixed matrix of cases. For every case it measures the end-to-end
wall time and the peak memory of the process, checks that repeated runs print the same stdout (apart from the
newton=/certificate= timing fields), runs the independent Arb checker
(reproducibility.arb_reference.check_run) on the first run's output, and writes

    <outdir>/native-results.json        everything, including the environment and the raw measurements
    <outdir>/native-table.md            GitHub markdown table and an environment paragraph
    <outdir>/native-table.tex           booktabs tabular (the environment paragraph is in comments)
    <outdir>/runs/<case>.stdout.txt     stdout and stderr of the first run of each case
    <outdir>/runs/<case>.stderr.txt

Every number in the tables is a formatted copy of a value in the JSON (radii as printed by the program, times to
2-3 significant digits, memory in MB = 2^20 bytes with one decimal); each case's formatted cells are stored in the
JSON under "table".

Peak memory: on Windows, psapi GetProcessMemoryInfo on the process handle after the process has exited
(PeakWorkingSetSize is shown in the table; PeakPagefileUsage, the peak private commit, is also recorded); on POSIX,
ru_maxrss from os.wait4. Only the process started is measured, not its children. JacobiRoots starts none in serial
runs (-k, -j 1, small runs) or with the -j thread backend, but its -j process backend (all-roots runs above the
work threshold when the linked MPFR is not thread-safe, as in the repository's normal Windows MinGW build) starts
--worker processes, whose memory this figure does not add. A
Windows venv python.exe is a launcher that starts the base interpreter, so --self-test-memory uses the base one.

Usage, from the worktree root (python-flint is needed for the checks only):
    python -m reproducibility.native_results                     full matrix, with checks
    python -m reproducibility.native_results --quick             fast subset (smoke test)
    python -m reproducibility.native_results --cases a,b --no-check
    python -m reproducibility.native_results --check-only        check saved runs in --outdir again
    python -m reproducibility.native_results --tables-only       rewrite the tables from the JSON
    python -m reproducibility.native_results --list
    python -m reproducibility.native_results --self-test-memory  validate the peak-memory measurement
Each check runs in a child process that is terminated after --check-timeout seconds (default 3600; a recorded check
failure).  A check passes only if the checker reports passed = True with no failures and nothing undecided.
Exit status: 0 iff every selected case ran with its expected exit code and status and every check that ran passed;
with --strict, in addition every case must have been checked (summary all_verified; cases without a check are listed
in summary.unchecked and in the table notes either way).
"""
import argparse
import hashlib
import importlib
import json
import math
import os
import pathlib
import platform
import re
import signal
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from dataclasses import dataclass
from datetime import datetime, timezone

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
PINNED_EXE = pathlib.Path('C:/Users/rezoc/CLionProjects/JacobiRoots-5fb6e43/build-release/JacobiRoots.exe')
PINNED_SHA256_PREFIX = '8db53f0b'
PINNED_COMMIT = '5fb6e43'
PINNED_SOURCES = ('main.cpp', 'CMakeLists.txt')
DEFAULT_OUTDIR = REPO_ROOT / 'reproducibility' / 'results' / 'latest'
REPEAT_THRESHOLD_S = 20.0           # default: 3 runs if the first took less than this, else 1
DEFAULT_FULL_LIMIT = 1000           # the checker checks every printed node up to this count, else a sample
DEFAULT_CHECK_TIMEOUT_S = 3600.0
MB = 2 ** 20

CERTIFIED = ('COMPLETE_ENCLOSURE', 'ISOLATED_BY_STURM', 'ISOLATED_BY_BRUNS')
SOME_ZERO_ONLY = ('NOT_CERTIFIED', 'STURM_FAILED', 'BRUNS_AND_STURM_FAILED')


# ---------------------------------------------------------------------------------------------------- case matrix
@dataclass(frozen=True)
class Case:
    id: str
    args: str
    purpose: str
    group: str
    expected_status: str
    expected_exit: int
    quick: bool = False
    quick_only: bool = False        # not part of the paper's matrix; only a fast stand-in in --quick
    full_limit: int = None          # the checker's full_limit for this case (None: DEFAULT_FULL_LIMIT)

    @property
    def argv(self):
        return self.args.split()


GROUPS = {
    'complete': 'Complete rule (all roots), with weights',
    'single': 'Selected node and weight (-k), with weights',
    'noweights': 'Cost of weights: the same inputs without -w',
    'failure': 'Explicit failure semantics (fixed -B, no automatic retries; one natural failure)',
}


def _complete(cid, args, purpose, quick=False, quick_only=False, full_limit=None):
    return Case(cid, args, purpose, 'complete', 'COMPLETE_ENCLOSURE', 0, quick, quick_only, full_limit)


def _single(cid, args, purpose, status='ISOLATED_BY_STURM', quick=False):
    return Case(cid, args, purpose, 'single', status, 0, quick)


def _failure(cid, args, purpose, status, quick=False):
    return Case(cid, args, purpose, 'failure', status, 1, quick)


CASES = (
    # Complete rule (all roots), with -w: COMPLETE_ENCLOSURE, exit 0.
    _complete('leg-1000-d100', '-n 1000 -d 100 -w', 'Legendre; symmetric; closed-form mu_0; + Arb Legendre route'),
    _complete('cheb1-1000-d100', '-n 1000 -a -1/2 -d 100 -w', 'Chebyshev T; exact starts; mu_0 = pi (closed form)'),
    _complete('geg-1001-d60', '-n 1001 -a 3/2 -d 60 -w',
              'symmetric half-integer, odd n: exact central zero and its weight'),
    _complete('int-1000-d100', '-n 1000 -a 3 -b 1 -d 100 -w', 'unequal integers; closed-form rational mu_0'),
    _complete('gen-1000-d100', '-n 1000 -a 1/3 -b -1/4 -d 100 -w', 'general rational: MPFR lnGamma normalization'),
    _complete('gen-100-d1000', '-n 100 -a 1/3 -b -1/4 -d 1000 -w', 'high precision, lnGamma', quick=True),
    _complete('gen-1000-d1000', '-n 1000 -a 1/3 -b -1/4 -d 1000 -w',
              'high precision and moderate n (expect ~30 s)'),
    _complete('endpoint-500-d100', '-n 500 -a -99/100 -b 1/2 -d 100 -w',
              'alpha near -1: singular weight, extreme zero clustered at +1'),
    _complete('sym-endpoint-1000-d50', '-n 1000 -a -999/1000 -d 50 -w', 'symmetric, alpha = beta near -1 (lnGamma)'),
    _complete('large-alpha-500-d50', '-n 500 -a 50 -b 1/7 -d 50 -w',
              'large asymmetric alpha: tiny weights near +1 (lnGamma)'),
    _complete('decimal-200-d60', '-n 200 -a 0.7 -b -0.5 -d 60 -w', 'decimal parameter input (exact); lnGamma'),
    # every one of the 3000 entries is checked (~40 s of checker time): a sample would miss a wrong digit in an
    # unsampled line, and the moment checks alone miss a normalization error of a single weight
    _complete('gen-3000-d100', '-n 3000 -a 1/3 -b -1/4 -d 100 -w',
              'larger complete rule (every node and weight checked)', full_limit=3000),
    _complete('gen-10000-d20', '-n 10000 -a 1/3 -b -1/4 -d 20 -w',
              'large complete rule (sampled check; may take minutes)'),
    _complete('tie-n2-d1', '-n 2 -a 7/10 -b -1/2 -d 1 -w', 'exact decimal tie: zero 1/4 printed 0.3', quick=True),
    _complete('tie-n2-d1-refl', '-n 2 -a -1/2 -b 7/10 -d 1 -w', 'reflected tie: zero -1/4 printed -0.3'),
    _complete('exact-n2-d10', '-n 2 -a 0 -b 6 -d 10 -w', 'exact rational zeros 13/15, 1/3 and weights 100/7, 4',
              quick=True),
    # Quick-only stand-in for leg-1000-d100 (the spec allows -n 50 variants in --quick): symmetric, Arb Legendre.
    _complete('leg-50-d50', '-n 50 -d 50 -w',
              'quick-mode stand-in for leg-1000-d100: Legendre, symmetric, + Arb Legendre route',
              quick=True, quick_only=True),

    # Selected node and weight (-k), with -w: ISOLATED_BY_STURM (Legendre: ISOLATED_BY_BRUNS), exit 0.
    _single('leg-1e6-k250000-d50', '-n 1000000 -k 250000 -d 50 -w',
            'Legendre at n = 10^6 (Bruns index); + Arb Legendre route', status='ISOLATED_BY_BRUNS'),
    _single('gen-1e5-k0-d50', '-n 100000 -a 1/3 -b -1/4 -k 0 -d 50 -w', 'extreme zero near +1'),
    _single('gen-1e5-k50000-d50', '-n 100000 -a 1/3 -b -1/4 -k 50000 -d 50 -w', 'interior zero', quick=True),
    _single('gen-1e5-k99999-d50', '-n 100000 -a 1/3 -b -1/4 -k 99999 -d 50 -w', 'extreme zero near -1'),
    _single('gen-1e6-k500000-d30', '-n 1000000 -a 1/3 -b -1/4 -k 500000 -d 30 -w',
            'general parameters at n = 10^6'),
    _single('gen-1e6-k0-d100', '-n 1000000 -a 1/3 -b -1/4 -k 0 -d 100 -w', 'n = 10^6 extreme zero, 100 digits'),
    _single('gen-1e7-k5000000-d20', '-n 10000000 -a 1/3 -b -1/4 -k 5000000 -d 20 -w',
            'n = 10^7 (memory/time stress; checker may take long)'),
    _single('endpoint-1e5-k0-d50', '-n 100000 -a -99/100 -b 1/2 -k 0 -d 50 -w',
            'clustered extreme zero, singular endpoint'),
    _single('large-alpha-1e4-k0-d30', '-n 10000 -a 50 -b 1/7 -k 0 -d 30 -w',
            'tiny weight: small first eigenvector component'),
    _single('int-1e5-k12345-d100', '-n 100000 -a 3 -b 1 -k 12345 -d 100 -w', 'unequal integers, 100 digits'),
    _single('gen-1000-k10-d1000', '-n 1000 -a 1/3 -b -1/4 -k 10 -d 1000 -w', '1000 digits, single zero'),
    _single('gen-100-k0-d5000', '-n 100 -a 1/3 -b -1/4 -k 0 -d 5000 -w', '5000 digits: lnGamma setup cost'),
    _single('gen-50-k0-d10000', '-n 50 -a 1/3 -b -1/4 -k 0 -d 10000 -w', '10^4 digits: documented ~40 s lnGamma cost'),
    _single('tie-n2-k0-d1', '-n 2 -a 7/10 -b -1/2 -k 0 -d 1 -w', 'exact tie in single-root mode', quick=True),
    _single('tie-n2-k1-d1-refl', '-n 2 -a -1/2 -b 7/10 -k 1 -d 1 -w',
            'reflected exact tie in single-root mode: zero -1/4 printed -0.3'),
    _single('hard-alpha-2e5-k0-d20', '-n 200000 -a 1000 -b 0 -k 0 -d 20 -w',
            'known hard regime: a tiny endpoint weight (alpha = 1000) raises the precision of all n coefficients'),

    # Cost of weights: the same inputs without -w, exit 0.
    Case('gen-1000-d100-nw', '-n 1000 -a 1/3 -b -1/4 -d 100', 'nodes only, compare with gen-1000-d100',
         'noweights', 'COMPLETE_ENCLOSURE', 0),
    Case('gen-1e6-k500000-d30-nw', '-n 1000000 -a 1/3 -b -1/4 -k 500000 -d 30',
         'nodes only, compare with gen-1e6-k500000-d30', 'noweights', 'ISOLATED_BY_STURM', 0),

    # Explicit failure semantics: exit 1 with the given status; the checker verifies the weaker remaining claims.
    _failure('fail-digits-B70', '-n 20 -a 1/3 -b -1/4 -d 20 -B 70 -w',
             'DIGITS_NOT_CERTIFIED (indices and radii still valid)', 'DIGITS_NOT_CERTIFIED'),
    _failure('fail-weights-B115', '-n 50 -d 30 -B 115 -w',
             'WEIGHTS_NOT_CERTIFIED (valid but too-wide weight enclosures)', 'WEIGHTS_NOT_CERTIFIED', quick=True),
    _failure('fail-complete-B1', '-n 13 -a -1/2 -d 5 -B 1 -w',
             'NOT_CERTIFIED (intervals contain some zero; no weights)', 'NOT_CERTIFIED'),
    _failure('fail-index-k-B1', '-n 6 -a 1/3 -b -1/4 -d 5 -k 2 -B 2 -w',
             'STURM_FAILED (interval contains some zero; no weight)', 'STURM_FAILED'),
    _failure('fail-bruns-k-B1', '-n 4 -d 5 -k 0 -B 1 -w',
             'BRUNS_AND_STURM_FAILED (Legendre single root; interval contains some zero; no weight)',
             'BRUNS_AND_STURM_FAILED'),
    # a natural failure, no fixed -B: absolute accuracy cannot separate zeros this close to each other
    _failure('natural-fail-huge-alpha', '-n 5 -a 10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000 -b 10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001 -d 20 -w',
             'natural failure without -B: alpha = 10^400, beta = alpha + 1 (zeros too close for absolute accuracy)',
             'NOT_CERTIFIED'),
)
CASE_BY_ID = {case.id: case for case in CASES}
assert len(CASE_BY_ID) == len(CASES), 'duplicate case id'


def full_matrix():
    return [case for case in CASES if not case.quick_only]


def quick_subset():
    return [case for case in CASES if case.quick]


def case_parameters(argv):
    """n, alpha, beta, digits, k, B and -w from the program arguments (program defaults filled in)."""
    values, flags = {}, set()
    i = 0
    while i < len(argv):
        token = argv[i]
        if token in ('-n', '-a', '-b', '-d', '-B', '-k', '-o') and i + 1 < len(argv):
            values[token] = argv[i + 1]
            i += 2
        else:
            flags.add(token)
            i += 1
    alpha = values.get('-a', '0')
    k = int(values['-k']) if '-k' in values else None
    return {'n': int(values['-n']), 'alpha': alpha, 'beta': values.get('-b', alpha),
            'beta_given': '-b' in values, 'digits': int(values.get('-d', '100')), 'k': k,
            'B': int(values['-B']) if '-B' in values else None, 'weights': '-w' in flags,
            'mode': 'all' if k is None else 'k=%d' % k}


# ---------------------------------------------------------------------------------------------------- output parsing
_ROOT_LINE = re.compile(r'^root\[(\d+)\] = (\S+)  radius <= (\S+)$')
_WEIGHT_LINE = re.compile(r'^weight\[(\d+)\] = (\S+)  radius <= (\S+)$')
_UNDECIDED_LINE = re.compile(r'^weight\[(\d+)\] = undecided$')
_SUMMARY_TOKEN = re.compile(r'^([A-Za-z_]+)(<=|=)(.*)$')
_TIMING_FIELDS = re.compile(rb'newton=[^ \r\n]*s certificate=[^ \r\n]*s')


def decode(data):
    return data.decode('utf-8', errors='replace').replace('\r\n', '\n')


def _number(text):
    try:
        value = float(text)
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def parse_summary(line):
    """Fields of the program's last stdout line, typed; the status is the trailing bare token."""
    raw, status = {}, None
    for token in line.split():
        match = _SUMMARY_TOKEN.match(token)
        if match:
            raw[match.group(1)] = match.group(3)
        else:
            status = token
    out = {'line': line, 'status': status, 'raw': raw}
    for key in ('n', 'digits', 'bits', 'B', 'roots', 'max_newton_steps', 'weights'):
        if key in raw:
            try:
                out[key] = int(raw[key])
            except ValueError:
                out[key] = None
    for key in ('a', 'b'):
        if key in raw:
            out[key] = raw[key]
    for key in ('newton', 'certificate'):
        if key in raw:
            out[key + '_s'] = _number(raw[key].rstrip('s'))
    for key in ('max_radius', 'max_weight_relradius'):
        if key in raw:
            out[key] = raw[key]                       # exactly as printed
            out[key + '_value'] = _number(raw[key])   # None for inf
    return out


def parse_output(stdout_text, stderr_text):
    lines = [line for line in stdout_text.split('\n') if line.strip()]
    roots = weights = undecided = 0
    for line in lines:
        if _ROOT_LINE.match(line):
            roots += 1
        elif _WEIGHT_LINE.match(line):
            weights += 1
        elif _UNDECIDED_LINE.match(line):
            undecided += 1
    if lines and lines[-1].startswith('n='):
        summary = parse_summary(lines[-1])
    else:                                          # crash, timeout or argument error: no summary line
        summary = {'line': lines[-1] if lines else '', 'status': None, 'raw': {}, 'missing': True}
    return {'summary': summary, 'root_lines': roots, 'weight_lines': weights, 'undecided_weight_lines': undecided,
            'stdout_lines': len(lines),
            'stderr_lines': len([line for line in stderr_text.split('\n') if line.strip()]),
            'stderr_nodes_without_rounding_claim': stderr_text.count('does not fix decimal'),
            'stderr_weights_without_rounding_claim': stderr_text.count('does not fix significant digit')}


def normalized_stdout(data):
    """stdout bytes with the timing fields blanked (for the determinism comparison)."""
    return _TIMING_FIELDS.sub(b'newton=*s certificate=*s', data.replace(b'\r\n', b'\n'))


# ---------------------------------------------------------------------------------------------------- measurement
if os.name == 'nt':
    import ctypes
    from ctypes import wintypes

    class _ProcessMemoryCountersEx(ctypes.Structure):
        # PROCESS_MEMORY_COUNTERS_EX (psapi.h): two DWORDs, then nine SIZE_T (80 bytes on 64-bit, 44 on 32-bit).
        _fields_ = [('cb', wintypes.DWORD), ('PageFaultCount', wintypes.DWORD),
                    ('PeakWorkingSetSize', ctypes.c_size_t), ('WorkingSetSize', ctypes.c_size_t),
                    ('QuotaPeakPagedPoolUsage', ctypes.c_size_t), ('QuotaPagedPoolUsage', ctypes.c_size_t),
                    ('QuotaPeakNonPagedPoolUsage', ctypes.c_size_t), ('QuotaNonPagedPoolUsage', ctypes.c_size_t),
                    ('PagefileUsage', ctypes.c_size_t), ('PeakPagefileUsage', ctypes.c_size_t),
                    ('PrivateUsage', ctypes.c_size_t)]

    assert ctypes.sizeof(_ProcessMemoryCountersEx) == 8 + 9 * ctypes.sizeof(ctypes.c_size_t)

    class _MemoryStatusEx(ctypes.Structure):
        _fields_ = [('dwLength', wintypes.DWORD), ('dwMemoryLoad', wintypes.DWORD),
                    ('ullTotalPhys', ctypes.c_ulonglong), ('ullAvailPhys', ctypes.c_ulonglong),
                    ('ullTotalPageFile', ctypes.c_ulonglong), ('ullAvailPageFile', ctypes.c_ulonglong),
                    ('ullTotalVirtual', ctypes.c_ulonglong), ('ullAvailVirtual', ctypes.c_ulonglong),
                    ('ullAvailExtendedVirtual', ctypes.c_ulonglong)]

    _psapi = ctypes.WinDLL('psapi', use_last_error=True)
    _psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(_ProcessMemoryCountersEx),
                                            wintypes.DWORD]
    _psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
    _kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
    _LPFILETIME = ctypes.POINTER(wintypes.FILETIME)
    _kernel32.GetProcessTimes.argtypes = [wintypes.HANDLE, _LPFILETIME, _LPFILETIME, _LPFILETIME, _LPFILETIME]
    _kernel32.GetProcessTimes.restype = wintypes.BOOL
    _kernel32.GetSystemTimes.argtypes = [_LPFILETIME, _LPFILETIME, _LPFILETIME]
    _kernel32.GetSystemTimes.restype = wintypes.BOOL
    _kernel32.GlobalMemoryStatusEx.argtypes = [ctypes.POINTER(_MemoryStatusEx)]
    _kernel32.GlobalMemoryStatusEx.restype = wintypes.BOOL

    def _filetime(ft):
        return (ft.dwHighDateTime << 32) | ft.dwLowDateTime          # 100 ns units

    def _process_handle(proc):
        # Popen keeps the process handle (PROCESS_ALL_ACCESS) open until the Popen object is finalized, so it is
        # valid after wait(); the caller keeps proc alive while querying.
        return wintypes.HANDLE(int(proc._handle))

    def _windows_memory(proc):
        counters = _ProcessMemoryCountersEx()
        counters.cb = ctypes.sizeof(counters)
        if not _psapi.GetProcessMemoryInfo(_process_handle(proc), ctypes.byref(counters), counters.cb):
            return {'method': 'psapi.GetProcessMemoryInfo', 'error': 'WinError %d' % ctypes.get_last_error()}
        return {'method': 'psapi.GetProcessMemoryInfo (PROCESS_MEMORY_COUNTERS_EX)',
                'peak_memory_bytes': counters.PeakWorkingSetSize,
                'peak_working_set_bytes': counters.PeakWorkingSetSize,
                'peak_private_commit_bytes': counters.PeakPagefileUsage,
                'page_faults': counters.PageFaultCount}

    def _windows_times(proc):
        creation, exit_, kernel, user = (wintypes.FILETIME() for _ in range(4))
        if not _kernel32.GetProcessTimes(_process_handle(proc), ctypes.byref(creation), ctypes.byref(exit_),
                                         ctypes.byref(kernel), ctypes.byref(user)):
            return {}
        return {'process_lifetime_s': (_filetime(exit_) - _filetime(creation)) * 1e-7,
                'cpu_user_s': _filetime(user) * 1e-7, 'cpu_kernel_s': _filetime(kernel) * 1e-7}

    def _system_times():
        idle, kernel, user = (wintypes.FILETIME() for _ in range(3))
        if not _kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)):
            return None
        return _filetime(idle), _filetime(kernel) + _filetime(user)  # kernel time includes idle time

    def _busy_fraction(before, after):
        if not before or not after or after[1] <= before[1]:
            return None
        return 1.0 - (after[0] - before[0]) / (after[1] - before[1])
else:
    def _system_times():
        return None

    def _busy_fraction(before, after):
        return None


def run_process(command, stdout_path, stderr_path, timeout, cwd=None):
    """Runs command once with stdout/stderr redirected to files. Wall time is perf_counter around process
    creation .. exit; peak memory as described in the module docstring."""
    record = {'timed_out': False}
    with open(stdout_path, 'wb') as out, open(stderr_path, 'wb') as err:
        before = _system_times()
        load_before = os.getloadavg() if hasattr(os, 'getloadavg') else None
        start = time.perf_counter()
        proc = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=out, stderr=err, cwd=cwd)
        if os.name == 'nt':
            try:
                code = proc.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                proc.kill()
                code = proc.wait()
                record['timed_out'] = True
            record['wall_s'] = time.perf_counter() - start
            record['memory'] = _windows_memory(proc)
            record.update(_windows_times(proc))
            record['system_cpu_busy_fraction'] = _busy_fraction(before, _system_times())
        else:
            reaped = threading.Event()

            def kill():
                if not reaped.is_set():
                    record['timed_out'] = True
                    try:
                        os.kill(proc.pid, signal.SIGKILL)
                    except OSError:
                        pass

            timer = threading.Timer(timeout, kill)
            timer.start()
            try:
                _, status, usage = os.wait4(proc.pid, 0)
            finally:
                reaped.set()
                timer.cancel()
            record['wall_s'] = time.perf_counter() - start
            code = os.waitstatus_to_exitcode(status)
            proc.returncode = code                # reaped here; keep Popen from waiting again
            scale = 1 if sys.platform == 'darwin' else 1024           # ru_maxrss: bytes on macOS, KiB on Linux
            record['memory'] = {'method': 'os.wait4 ru_maxrss', 'peak_memory_bytes': usage.ru_maxrss * scale,
                                'peak_rss_bytes': usage.ru_maxrss * scale}
            record['cpu_user_s'] = usage.ru_utime
            record['cpu_kernel_s'] = usage.ru_stime
            record['loadavg_before'] = list(load_before) if load_before else None
    record['exit_code'] = code
    return record


# ---------------------------------------------------------------------------------------------------- environment
def _run_text(command, timeout=30, cwd=None):
    try:
        env = dict(os.environ, GIT_OPTIONAL_LOCKS='0')     # never let a read-only git query write an index
        result = subprocess.run(command, capture_output=True, timeout=timeout, cwd=cwd, env=env)
    except (OSError, subprocess.SubprocessError):
        return None, None
    return result.returncode, result.stdout.decode('utf-8', errors='replace').strip()


def cpu_name():
    if os.name == 'nt':
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                r'HARDWARE\DESCRIPTION\System\CentralProcessor\0') as key:
                return winreg.QueryValueEx(key, 'ProcessorNameString')[0].strip()
        except OSError:
            code, text = _run_text(['powershell', '-NoProfile', '-Command',
                                    '(Get-CimInstance Win32_Processor | Select-Object -First 1).Name'])
            return text if code == 0 and text else platform.processor() or None
    if sys.platform == 'darwin':
        code, text = _run_text(['sysctl', '-n', 'machdep.cpu.brand_string'])
        return text if code == 0 and text else platform.processor() or None
    try:
        with open('/proc/cpuinfo', encoding='utf-8', errors='replace') as source:
            for line in source:
                if line.lower().startswith('model name'):
                    return line.split(':', 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or None


def total_ram_bytes():
    if os.name == 'nt':
        status = _MemoryStatusEx()
        status.dwLength = ctypes.sizeof(status)
        return status.ullTotalPhys if _kernel32.GlobalMemoryStatusEx(ctypes.byref(status)) else None
    if sys.platform == 'darwin':
        code, text = _run_text(['sysctl', '-n', 'hw.memsize'])
        return int(text) if code == 0 and text.isdigit() else None
    try:
        return os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES')
    except (ValueError, OSError, AttributeError):
        return None


def flint_versions():
    try:
        import flint
    except Exception as error:                         # missing, or a broken install
        return {'python_flint': None, 'flint': None, 'error': '%s: %s' % (type(error).__name__, error)}
    return {'python_flint': getattr(flint, '__version__', None), 'flint': getattr(flint, '__FLINT_VERSION__', None)}


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as source:
        for chunk in iter(lambda: source.read(1 << 20), b''):
            digest.update(chunk)
    return digest.hexdigest()


def executable_metadata(exe):
    path = pathlib.Path(exe).resolve()
    data = path.read_bytes()
    stat = path.stat()
    sha = hashlib.sha256(data).hexdigest()
    compilers = sorted(set(m.decode('ascii', errors='replace')
                           for m in re.findall(rb'GCC: \([^)\x00]{0,80}\) [0-9][0-9.]*', data)))
    meta = {'path': str(path), 'sha256': sha, 'size_bytes': stat.st_size,
            'mtime_utc': datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(),
            'pinned_path': str(PINNED_EXE), 'is_pinned_path': PINNED_EXE.exists() and path == PINNED_EXE.resolve(),
            'sha256_matches_pinned_prefix': sha.startswith(PINNED_SHA256_PREFIX),
            'embedded_compiler_strings': compilers}
    # Provenance of the source checkout next to the build directory (read-only queries only).
    checkout = path.parent.parent
    if (checkout / '.git').exists():
        code, head = _run_text(['git', '-C', str(checkout), 'rev-parse', 'HEAD'])
        meta['source_checkout'] = {'path': str(checkout), 'head': head if code == 0 else None,
                                   'sources_match_pinned_commit': _sources_match(checkout)}
    return meta


def _git_blob(checkout, name):
    try:
        result = subprocess.run(['git', '-C', str(checkout), 'cat-file', 'blob', '%s:%s' % (PINNED_COMMIT, name)],
                                capture_output=True, timeout=30, env=dict(os.environ, GIT_OPTIONAL_LOCKS='0'))
    except (OSError, subprocess.SubprocessError):
        return None
    return result.stdout if result.returncode == 0 else None


def _sources_match(checkout):
    """Per pinned source file, compared with the blob in the pinned commit (read-only git queries):
    git_object_match: git's object id of the file on disk (after git's line-ending filters, hash-object without -w);
    raw_bytes_identical: the file on disk byte for byte; identical_after_crlf_to_lf: the same with CRLF -> LF
    (a core.autocrlf checkout differs from the blob only in line endings)."""
    result = {}
    for name in PINNED_SOURCES:
        code_a, blob_id = _run_text(['git', '-C', str(checkout), 'rev-parse', '%s:%s' % (PINNED_COMMIT, name)])
        code_b, disk_id = _run_text(['git', '-C', str(checkout), 'hash-object', '--', name])
        blob = _git_blob(checkout, name)
        try:
            disk = (pathlib.Path(checkout) / name).read_bytes()
        except OSError:
            disk = None
        both = blob is not None and disk is not None
        result[name] = {'git_object_match': (code_a == 0 and code_b == 0 and blob_id == disk_id)
                        if blob_id and disk_id else None,
                        'raw_bytes_identical': (blob == disk) if both else None,
                        'identical_after_crlf_to_lf': (blob.replace(b'\r\n', b'\n') == disk.replace(b'\r\n', b'\n'))
                        if both else None}
    return result


def git_metadata():
    root = str(REPO_ROOT)
    code, head = _run_text(['git', '-C', root, 'rev-parse', 'HEAD'])
    if code != 0:
        return {'available': False}
    _, branch = _run_text(['git', '-C', root, 'rev-parse', '--abbrev-ref', 'HEAD'])
    _, pinned = _run_text(['git', '-C', root, 'rev-parse', PINNED_COMMIT + '^{commit}'])
    diff_code, _ = _run_text(['git', '-C', root, 'diff', '--quiet', PINNED_COMMIT, '--', *PINNED_SOURCES])
    _, porcelain = _run_text(['git', '-C', root, 'status', '--porcelain', '--', *PINNED_SOURCES, 'tests'])
    return {'available': True, 'worktree': root, 'head': head, 'branch': branch, 'pinned_commit': pinned,
            'sources': list(PINNED_SOURCES),
            # git diff --quiet: 0 = identical to the pinned commit, 1 = different, anything else = git error.
            'sources_identical_to_pinned': {0: True, 1: False}.get(diff_code),
            'sources_comparison': _sources_match(REPO_ROOT),
            'uncommitted_changes_in_sources_or_tests': porcelain.splitlines() if porcelain else []}


def environment_metadata(exe):
    ram = total_ram_bytes()
    return {'generated_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
            'os': {'system': platform.system(), 'release': platform.release(), 'version': platform.version(),
                   'platform': platform.platform(), 'machine': platform.machine()},
            'cpu': cpu_name(), 'logical_cores': os.cpu_count(), 'ram_bytes': ram,
            'python': {'version': platform.python_version(), 'implementation': platform.python_implementation(),
                       'executable': sys.executable, 'build': sys.version},
            'flint': flint_versions(),
            'executable': executable_metadata(exe),
            'git': git_metadata()}


def discover_executable():
    """Prefer the pinned build; else JACOBI_EXE; else the usual build directories of this checkout."""
    if PINNED_EXE.is_file():
        return str(PINNED_EXE)
    env = os.environ.get('JACOBI_EXE')
    if env:
        return env
    for build in ('build-release', 'cmake-build-release', 'cmake-build-debug', 'build'):
        for config in ('', 'Release', 'Debug', 'RelWithDebInfo', 'MinSizeRel'):
            for name in ('JacobiRoots.exe', 'JacobiRoots'):
                candidate = REPO_ROOT / build / config / name
                if candidate.is_file():
                    return str(candidate)
    return None


# ---------------------------------------------------------------------------------------------------- checker
def jsonable(value):
    """Plain JSON data (strict: no NaN/Infinity) from whatever the checker returns."""
    if value is None or isinstance(value, (bool, int, str)):
        return value
    if isinstance(value, float):
        return value if math.isfinite(value) else repr(value)
    if isinstance(value, dict):
        return {str(key): jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(item) for item in value]
    if isinstance(value, (set, frozenset)):
        try:
            return [jsonable(item) for item in sorted(value)]
        except TypeError:
            return [jsonable(item) for item in value]
    return str(value)


def _checker_module():
    name = (__package__ + '.arb_reference') if __package__ else 'arb_reference'
    return importlib.import_module(name)


def _call_checker(argv, stdout_text, stderr_text, exit_code, full_limit, sample_seed):
    """One arb_reference.check_run call: {'result': plain dict} or {'error': text[, 'traceback': text]}."""
    try:
        module = _checker_module()
    except Exception as error:
        return {'error': 'cannot import the checker: %s: %s' % (type(error).__name__, error)}
    try:
        result = module.check_run(list(argv), stdout_text, stderr_text, exit_code,
                                  full_limit=full_limit, sample_seed=sample_seed)
    except Exception as error:
        return {'error': 'checker raised %s: %s' % (type(error).__name__, error), 'traceback': traceback.format_exc()}
    if not isinstance(result, dict):
        return {'error': 'checker returned %s, not a dict' % type(result).__name__}
    return {'result': jsonable(result)}


def _checker_child(conn, call_args):
    """Entry point of the checker's child process (multiprocessing, spawn)."""
    try:
        try:
            outcome = _call_checker(*call_args)
        except BaseException as error:                 # e.g. MemoryError outside check_run's own handling
            outcome = {'error': 'checker process raised %s: %s' % (type(error).__name__, error),
                       'traceback': traceback.format_exc()}
        conn.send(outcome)
    finally:
        conn.close()


def _call_checker_isolated(call_args, timeout):
    """_call_checker in a child process that is terminated after `timeout` seconds.  multiprocessing's spawn starts
    the base interpreter directly (not a venv launcher), so terminate() ends the process doing the work."""
    import multiprocessing
    context = multiprocessing.get_context('spawn')
    receiver, sender = context.Pipe(duplex=False)
    proc = context.Process(target=_checker_child, args=(sender, call_args), daemon=True)
    proc.start()
    sender.close()                                     # the child holds the only write end: EOF when it ends
    deadline = time.monotonic() + timeout
    outcome = None
    try:
        while outcome is None:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            try:
                ready = receiver.poll(min(remaining, 0.5))
            except (OSError, EOFError):                # broken pipe: the child ended
                ready = True
            if not ready and proc.is_alive():
                continue
            try:
                outcome = receiver.recv() if ready or receiver.poll(0.2) else None
            except (OSError, EOFError):
                outcome = None
            if outcome is None:
                proc.join(5)
                outcome = {'error': 'checker process ended without a result (exit code %s)' % proc.exitcode}
    finally:
        if proc.is_alive():
            proc.terminate()
        proc.join(10)
        if proc.is_alive():
            proc.kill()
            proc.join()
        receiver.close()
    if outcome is None:
        outcome = {'error': 'checker timed out after %g s (process terminated)' % timeout, 'timed_out': True}
    return outcome


def _root_line_count(stdout_text):
    return sum(1 for line in stdout_text.split('\n') if _ROOT_LINE.match(line.rstrip('\r')))


def run_checker(argv, stdout_text, stderr_text, exit_code, full_limit, sample_seed, timeout=None):
    """Calls arb_reference.check_run (in a child process killed after `timeout` seconds, or in this process if
    timeout is None or 0); a missing module, an exception, a timeout or an inconsistent result is a recorded
    checker failure.  A check passes only if the checker says passed = True with no failures, nothing undecided,
    and checked nodes whenever nodes were printed."""
    start = time.perf_counter()
    entry = {'ran': True, 'full_limit': full_limit, 'timeout_s': timeout or None, 'isolated': bool(timeout)}
    call_args = (list(argv), stdout_text, stderr_text, exit_code, full_limit, sample_seed)
    outcome = _call_checker_isolated(call_args, timeout) if timeout else _call_checker(*call_args)
    entry.update((key, value) for key, value in outcome.items() if key != 'result')
    if 'result' not in outcome:
        entry['passed'] = False
    else:
        result = entry['result'] = outcome['result']
        passed = result.get('passed') is True
        problems = []
        if passed:
            failures, undecided, checked = result.get('failures'), result.get('undecided'), result.get('checked_nodes')
            if not isinstance(failures, list) or failures:
                problems.append('passed = true with failures = %s' % _brief(failures))
            if undecided not in (None, []):
                problems.append('passed = true with undecided = %s' % _brief(undecided))
            printed = _root_line_count(stdout_text)
            if not isinstance(checked, list):
                problems.append('passed = true without a list of checked nodes')
            elif printed and not checked:
                problems.append('passed = true but none of the %d printed nodes was checked' % printed)
        if problems:
            entry['error'] = 'inconsistent checker result: ' + '; '.join(problems)
            passed = False
        entry['passed'] = passed
    entry['wall_s'] = time.perf_counter() - start
    return entry


def _brief(value, limit=200):
    text = repr(value)
    return text if len(text) <= limit else text[:limit] + '...'


def case_full_limit(case_id, args):
    """The checker's full_limit for a case: --full-limit if given, else the case's own, else DEFAULT_FULL_LIMIT."""
    if args.full_limit is not None:
        return args.full_limit
    case = CASE_BY_ID.get(case_id)
    return case.full_limit if case is not None and case.full_limit is not None else DEFAULT_FULL_LIMIT


def _count(value):
    if value is None:
        return 0
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, int):
        return value
    if isinstance(value, (list, tuple, set, dict)):
        return len(value)
    return 0


def _moment_orders(value):
    """Moment orders m found in the checker's moment_checks: a dict keyed by m, or a list of m or of dicts with 'm'."""
    if isinstance(value, dict):
        return sorted(int(key) for key in value if str(key).isdigit())
    orders = set()
    for item in value if isinstance(value, (list, tuple)) else []:
        if isinstance(item, dict):
            item = next((item[key] for key in ('m', 'order', 'moment') if key in item), None)
        if isinstance(item, int) and not isinstance(item, bool):
            orders.add(item)
    return sorted(orders)


def check_text(case_entry):
    """The 'Independent check' table cell."""
    check = case_entry.get('check') or {}
    if not check.get('ran'):
        return check.get('reason', 'not run')
    result = check.get('result') or {}
    if not check.get('passed'):
        undecided = len(_items(result.get('undecided')))
        if undecided and not _items(result.get('failures')) and 'error' not in check:
            return 'FAILED (%d undecided, no failures)' % undecided
        return 'FAILED'
    out = case_entry.get('output') or {}
    status = result.get('status') or (out.get('summary') or {}).get('status')
    printed = out.get('root_lines', 0)
    nodes = _count(result.get('checked_nodes'))
    weights = _count(result.get('checked_weights'))
    if status in SOME_ZERO_ONLY:
        text = ('interval contains a zero' if printed == 1 else 'all %d intervals contain a zero' % printed
                if nodes >= printed else '%d of %d intervals contain a zero' % (nodes, printed))
    elif case_entry.get('mode', 'all') != 'all':
        text = 'node+weight' if weights else 'node'
    else:
        what = 'nodes+weights' if weights and weights >= nodes else 'nodes' if not weights else \
            'nodes, %d weights' % weights
        n = case_entry.get('n')
        # alpha = beta: the program prints only the positive zeros (and with -w for odd n the zero 0); the negative
        # zeros and their weights are the mirror images, so the checked lines cover the whole rule
        symmetric = isinstance(n, int) and 0 < printed < n
        if nodes >= printed:
            if symmetric:
                rule = 2 * printed - (1 if n % 2 == 1 and printed == n // 2 + 1 else 0)
                text = 'all %d %s (%d printed, symmetric)' % (rule, what, printed)
            else:
                text = 'all %d %s' % (printed, what)
        else:
            text = '%d of %d sampled' % (nodes, printed) + (' (printed half, symmetric)' if symmetric else '')
    orders = _moment_orders(result.get('moment_checks'))
    if orders:
        moments = 'moment %d' % orders[0] if len(orders) == 1 else 'moments %d-%d' % (orders[0], orders[-1])
        text += ('; ' if 'sampled' not in text else ' + ') + moments
    elif _count(result.get('moment_checks')):
        text += ' + moments'
    if _count(result.get('legendre_arb_checks')):
        text += ' + Arb Legendre'
    if case_entry.get('expected_exit') == 1 and status not in SOME_ZERO_ONLY:
        text += ' (weaker claims)'
    return text


# ---------------------------------------------------------------------------------------------------- running a case
def run_case(case, exe, runs_dir, args):
    params = case_parameters(case.argv)
    entry = {'id': case.id, 'args': case.args, 'argv': case.argv, 'purpose': case.purpose, 'group': case.group,
             'quick_only': case.quick_only, 'expected_status': case.expected_status,
             'expected_exit': case.expected_exit, **params}
    stdout_path = runs_dir / ('%s.stdout.txt' % case.id)
    stderr_path = runs_dir / ('%s.stderr.txt' % case.id)
    command = [exe, *case.argv]
    runs, first_stdout, first_stderr = [], None, None
    planned = args.repeat
    number = 0
    while True:
        number += 1
        if number == 1:
            out_path, err_path = stdout_path, stderr_path
        else:
            out_path = runs_dir / ('%s.rep%d.stdout.txt' % (case.id, number))
            err_path = runs_dir / ('%s.rep%d.stderr.txt' % (case.id, number))
        record = run_process(command, out_path, err_path, args.timeout, cwd=str(runs_dir))
        stdout_bytes, stderr_bytes = out_path.read_bytes(), err_path.read_bytes()
        parsed = parse_output(decode(stdout_bytes), decode(stderr_bytes))
        record['status'] = parsed['summary']['status']
        record['stdout_sha256'] = hashlib.sha256(normalized_stdout(stdout_bytes)).hexdigest()
        record['stderr_sha256'] = hashlib.sha256(stderr_bytes.replace(b'\r\n', b'\n')).hexdigest()
        if number == 1:
            first_stdout, first_stderr, entry['output'] = stdout_bytes, stderr_bytes, parsed
            if planned is None:
                planned = 3 if record['wall_s'] < REPEAT_THRESHOLD_S and not record['timed_out'] else 1
        else:
            same = (normalized_stdout(stdout_bytes) == normalized_stdout(first_stdout)
                    and stderr_bytes == first_stderr)
            if same:                                   # keep a differing repeat for inspection
                out_path.unlink()
                err_path.unlink()
            else:
                record['kept_output'] = [out_path.name, err_path.name]
        runs.append(record)
        mem = record['memory'].get('peak_memory_bytes')
        log('  run %d/%d: %.3f s, %s, exit %s, %s%s' % (
            number, planned, record['wall_s'], '%.1f MB' % (mem / MB) if mem is not None else 'memory n/a',
            record['exit_code'], record['status'], ' (TIMEOUT)' if record['timed_out'] else ''))
        if number >= planned or record['timed_out']:
            break

    walls = [run['wall_s'] for run in runs]
    mems = [run['memory'].get('peak_memory_bytes') for run in runs]
    mems = [m for m in mems if m is not None]
    entry['runs'] = runs
    entry['repeats'] = len(runs)
    entry['repeat_policy'] = ('--repeat %d' % args.repeat if args.repeat is not None else
                              'default: 3 if the first run took < %g s, else 1' % REPEAT_THRESHOLD_S)
    entry['wall_median_s'] = statistics.median(walls)
    entry['wall_min_s'] = min(walls)
    entry['peak_memory_max_bytes'] = max(mems) if mems else None
    privates = [run['memory'].get('peak_private_commit_bytes') for run in runs]
    privates = [p for p in privates if p is not None]
    entry['peak_private_commit_max_bytes'] = max(privates) if privates else None
    busy = [run.get('system_cpu_busy_fraction') for run in runs]
    busy = [b for b in busy if b is not None]
    # Whole-machine CPU use during the runs (this process included; 1/logical_cores = one busy core): a load hint.
    entry['system_cpu_busy_fraction_max'] = max(busy) if busy else None
    entry['status'] = runs[0]['status']            # of the first run (the one saved and checked)
    entry['exit_code'] = runs[0]['exit_code']
    entry['exit_codes'] = [run['exit_code'] for run in runs]
    entry['statuses'] = [run['status'] for run in runs]
    entry['timed_out'] = any(run['timed_out'] for run in runs)
    entry['stdout_identical_across_repeats'] = len(set(run['stdout_sha256'] for run in runs)) == 1
    entry['stderr_identical_across_repeats'] = len(set(run['stderr_sha256'] for run in runs)) == 1
    entry['expected_ok'] = (not entry['timed_out']
                            and all(code == case.expected_exit for code in entry['exit_codes'])
                            and all(status == case.expected_status for status in entry['statuses']))
    entry['timeout_s'] = args.timeout
    entry['stdout_file'] = 'runs/' + stdout_path.name
    entry['stderr_file'] = 'runs/' + stderr_path.name

    if args.no_check:
        entry['check'] = {'ran': False, 'reason': 'not run (--no-check)'}
    elif entry['timed_out']:
        entry['check'] = {'ran': False, 'reason': 'not run (program timed out)'}
    elif case.id in args.skip_check:
        entry['check'] = {'ran': False, 'reason': 'skipped (--skip-check)'}
    else:
        log('  checking ...')
        entry['check'] = run_checker(case.argv, decode(first_stdout), decode(first_stderr), runs[0]['exit_code'],
                                     case_full_limit(case.id, args), args.sample_seed, args.check_timeout)
        log_check(entry['check'])
    finalize_case(entry)
    return entry


def log_check(check):
    log('  check: %s in %.1f s%s' % ('passed' if check['passed'] else 'FAILED', check['wall_s'],
                                     (' (%s)' % check['error']) if 'error' in check else ''))


def finalize_case(entry):
    if entry.get('runs'):                          # (also fills these in for a JSON written by an older version)
        entry.setdefault('status', entry['runs'][0].get('status'))
        entry.setdefault('exit_code', entry['runs'][0].get('exit_code'))
    check = entry.get('check') or {}
    entry['check_ok'] = None if not check.get('ran') else check.get('passed') is True
    # passed: ran as expected and no check failed; verified: in addition the independent check ran and passed
    entry['passed'] = bool(entry.get('expected_ok')) and entry['check_ok'] is not False
    entry['verified'] = bool(entry.get('expected_ok')) and entry['check_ok'] is True
    entry['table'] = table_cells(entry)


# ---------------------------------------------------------------------------------------------------- tables
def fmt_time(seconds):
    """2-3 significant digits, never in exponent notation."""
    if seconds is None:
        return '-'
    if seconds < 1000:
        seconds = float('%.3g' % seconds)           # round first, so 9.996 gives 10.0, not 10.00
    if seconds >= 100:
        return '%.0f' % seconds
    if seconds >= 10:
        return '%.1f' % seconds
    if seconds >= 1:
        return '%.2f' % seconds
    return format(seconds, '#.2g')


def fmt_memory(nbytes):
    return '-' if nbytes is None else '%.1f' % (nbytes / MB)


def table_cells(entry):
    summary = (entry.get('output') or {}).get('summary') or {}
    status = summary.get('status') or ('TIMEOUT' if entry.get('timed_out') else 'no output')
    if status != entry['expected_status']:
        status = '%s (expected %s)' % (status, entry['expected_status'])
    if (not entry.get('timed_out') and entry.get('exit_codes')
            and any(code != entry['expected_exit'] for code in entry['exit_codes'])):
        status += ' [exit %s, expected %d]' % ('/'.join(str(c) for c in sorted(set(entry['exit_codes']))),
                                               entry['expected_exit'])
    output = entry.get('output') or {}
    weights_printed = output.get('weight_lines', 0) + output.get('undecided_weight_lines', 0)
    relradius = summary.get('max_weight_relradius') if weights_printed else None
    if entry.get('timed_out'):          # a killed process: no time or memory measurement, only the bound
        wall = '>' + fmt_time(entry['timeout_s']) if entry.get('timeout_s') else '-'
        memory = '-'
    else:
        wall, memory = fmt_time(entry.get('wall_median_s')), fmt_memory(entry.get('peak_memory_max_bytes'))
    return {'case': entry['id'], 'n': str(entry['n']), 'alpha': entry['alpha'], 'beta': entry['beta'],
            'd': str(entry['digits']), 'mode': entry['mode'], 'status': status,
            'max_node_radius': summary.get('max_radius') or '-',
            'max_weight_relradius': relradius or '-',
            'wall_median_s': wall, 'peak_memory_mb': memory,
            'check': check_text(entry)}


COLUMNS = (('case', 'Case'), ('n', 'n'), ('alpha', 'alpha'), ('beta', 'beta'), ('d', 'd'), ('mode', 'Mode'),
           ('status', 'Status'), ('max_node_radius', 'max node radius'),
           ('max_weight_relradius', 'max weight rel. radius'), ('wall_median_s', 'Wall time (s, median)'),
           ('peak_memory_mb', 'Peak memory (MB)'), ('check', 'Independent check'))


def environment_paragraph(report, latex=False):
    env = report['environment']
    exe = env['executable']
    git = env.get('git') or {}
    py = env['python']
    flint = env.get('flint') or {}
    ram = env.get('ram_bytes')
    identical = git.get('sources_identical_to_pinned')
    comparison = list((git.get('sources_comparison') or {}).values())
    if identical and comparison and all(c.get('raw_bytes_identical') for c in comparison):
        sameness = 'byte-identical to'
    elif identical and comparison and all(c.get('identical_after_crlf_to_lf') for c in comparison):
        sameness = ('identical (git diff --quiet; byte-identical once the CRLF line endings of the checkout are '
                    'converted to LF) to')
    elif identical:
        sameness = 'identical (git diff --quiet) to'
    else:
        sameness = {False: 'DIFFERENT from'}.get(identical, 'not compared with')
    checker = report.get('checker_environment') or {}
    fixed = (report.get('configuration') or {}).get('repeat')
    if fixed:
        repeats = '%d run%s per case (--repeat %d)' % (fixed, '' if fixed == 1 else 's', fixed)
    else:
        counts = sorted(set(case.get('repeats', 0) for case in report['cases']))
        repeats = '%s run%s per case (3 if the first run took under %g s, else 1)' % (
            ' or '.join(str(c) for c in counts) or '?', '' if counts == [1] else 's', REPEAT_THRESHOLD_S)
    text = ('Machine: %s, %s logical cores, %s RAM; %s. Executable %s (SHA-256 %s), %s; main.cpp and CMakeLists.txt '
            'in the worktree (commit %s) are %s commit %s. Python %s, python-flint %s (FLINT %s)%s. '
            'Wall time: median of %s, measured end to end '
            'around process creation and exit with perf_counter; peak memory: %s, the maximum over the runs '
            '(1 MB = 2^20 bytes). Generated %s.') % (
        env.get('cpu') or 'unknown CPU', env.get('logical_cores'),
        '%.1f GB' % (ram / 2 ** 30) if ram else 'unknown', env['os'].get('platform'),
        exe['path'].replace('\\', '/') if latex else exe['path'], exe['sha256'],
        ('compiler strings: ' + '; '.join(exe['embedded_compiler_strings'])) if exe.get('embedded_compiler_strings')
        else 'no embedded compiler string',
        (git.get('head') or '?')[:12], sameness, PINNED_COMMIT, py['version'], flint.get('python_flint'), flint.get('flint'),
        ('; checks run with python-flint %s on %s' % (checker.get('python_flint'), checker.get('generated_utc'))
         if checker else ''),
        repeats,
        'peak working set (psapi GetProcessMemoryInfo after exit)' if env['os'].get('system') == 'Windows'
        else 'peak resident set (wait4 ru_maxrss)', env.get('generated_utc'))
    if latex:
        text = latex_escape(text).replace('2\\textasciicircum{}20', '$2^{20}$')
    return text


def latex_escape(text):
    replacements = {'\\': r'\textbackslash{}', '&': r'\&', '%': r'\%', '$': r'\$', '#': r'\#', '_': r'\_',
                    '{': r'\{', '}': r'\}', '~': r'\textasciitilde{}', '^': r'\textasciicircum{}'}
    return ''.join(replacements.get(ch, ch) for ch in text).replace('--', '-{}-')   # no en dash from '--'


def _latex_number(text):
    """'5.00e-101' -> '$5.00\\cdot 10^{-101}$' (same digits); other text escaped."""
    match = re.fullmatch(r'(-?\d+(?:\.\d+)?)e([+-]\d+)', text)
    if match:
        return r'$%s\cdot 10^{%d}$' % (match.group(1), int(match.group(2)))
    if text == 'inf':
        return r'$\infty$'
    return latex_escape(text)


def _latex_bound(text):
    """'>3600' (a timed-out run) -> '$>$3600' (a bare > is an inverted question mark in OT1 text)."""
    return '$>$' + latex_escape(text[1:]) if text.startswith('>') else latex_escape(text)


def _latex_param(text):
    return '$%s$' % text if re.fullmatch(r'-?[0-9./]+', text) else latex_escape(text)


def markdown_table(report):
    lines = ['# JacobiRoots native results', '',
             '| ' + ' | '.join(title for _, title in COLUMNS) + ' |',
             '|' + '|'.join('---:' if key in ('n', 'd', 'wall_median_s', 'peak_memory_mb') else '---'
                            for key, _ in COLUMNS) + '|']
    group = None
    for case in report['cases']:
        if case['group'] != group:
            group = case['group']
            lines.append('| **%s** |%s' % (GROUPS.get(group, group), ' |' * (len(COLUMNS) - 1)))
        cells = case['table']
        lines.append('| ' + ' | '.join(cells[key].replace('|', '\\|') for key, _ in COLUMNS) + ' |')
    lines += ['', environment_paragraph(report), '']
    notes = table_notes(report)
    if notes:
        lines += ['Notes:', ''] + ['- ' + note for note in notes] + ['']
    lines += ['Data: `native-results.json` (raw values; each row\'s formatted cells are under `cases[].table`).', '']
    return '\n'.join(lines)


def latex_table(report):
    head = ' & '.join([r'Case', r'$n$', r'$\alpha$', r'$\beta$', r'$d$', r'Mode', r'Status', r'max node radius',
                       r'max weight rel.\ radius', r'Wall time (s, median)', r'Peak memory (MB)',
                       r'Independent check']) + r' \\'
    out = ['% Generated by reproducibility/native_results.py from native-results.json (' +
           report['environment'].get('generated_utc', '') + '). Needs \\usepackage{booktabs}.',
           '% Environment paragraph:']
    out += ['%   ' + line for line in _wrap(environment_paragraph(report, latex=True), 110)]
    for note in table_notes(report):
        out.append('%   Note: ' + latex_escape(note))
    out += [r'\begin{tabular}{lrllrllllrrl}', r'\toprule', head, r'\midrule']
    group = None
    for case in report['cases']:
        if case['group'] != group:
            if group is not None:
                out.append(r'\midrule')
            group = case['group']
            out.append(r'\multicolumn{%d}{l}{\emph{%s}} \\' % (len(COLUMNS), latex_escape(GROUPS.get(group, group))))
        c = case['table']
        row = [r'\texttt{%s}' % latex_escape(c['case']), c['n'], _latex_param(c['alpha']), _latex_param(c['beta']),
               c['d'], latex_escape(c['mode']), r'\texttt{%s}' % latex_escape(c['status']),
               _latex_number(c['max_node_radius']), _latex_number(c['max_weight_relradius']),
               _latex_bound(c['wall_median_s']), c['peak_memory_mb'], latex_escape(c['check'])]
        out.append(' & '.join(row) + r' \\')
    out += [r'\bottomrule', r'\end{tabular}', '']
    return '\n'.join(out)


def _wrap(text, width):
    lines, line = [], ''
    for word in text.split():
        if line and len(line) + 1 + len(word) > width:
            lines.append(line)
            line = word
        else:
            line = (line + ' ' + word) if line else word
    return lines + ([line] if line else [])


def table_notes(report):
    notes = []
    unchecked = {}                                      # reason -> ids of the cases whose check did not run
    for case in report['cases']:
        check = case.get('check') or {}
        if not check.get('ran'):
            unchecked.setdefault(check.get('reason') or 'not run', []).append(case['id'])
    if len(unchecked) == 1 and len(next(iter(unchecked.values()))) == len(report['cases']):
        notes.append('No independent check was run (%s): the Independent check column certifies nothing.'
                     % next(iter(unchecked)))
    else:
        for reason, ids in unchecked.items():
            notes.append('%s: no independent check (%s).' % (', '.join(ids), reason))
    for case in report['cases']:
        if not case.get('stdout_identical_across_repeats', True):
            notes.append('%s: stdout differed between repeats (timing fields ignored).' % case['id'])
        if case.get('timed_out'):
            notes.append('%s: timed out%s; the time column shows the limit, not a measurement, and no memory.'
                         % (case['id'], ' after %s s' % fmt_time(case['timeout_s']) if case.get('timeout_s') else ''))
        if case.get('quick_only'):
            notes.append('%s: quick-mode stand-in, not part of the paper\'s matrix.' % case['id'])
        check = case.get('check') or {}
        if check.get('ran') and not check.get('passed'):
            result = check.get('result') or {}
            failures, undecided = _items(result.get('failures')), _items(result.get('undecided'))
            detail = check.get('error') or '; '.join(
                [_describe('failure', f) for f in failures[:3]] + [_describe('undecided', u) for u in undecided[:3]])
            if len(failures) > 3 or len(undecided) > 3:
                detail += '; %d failures and %d undecided items in all' % (len(failures), len(undecided))
            notes.append('%s: independent check FAILED (%s).' % (case['id'], detail or 'passed is not true'))
    return notes


def _items(value):
    return list(value) if isinstance(value, (list, tuple)) else []


def _describe(label, item):
    if isinstance(item, dict):
        text = item.get('detail') or ' '.join(str(item.get(key, '')) for key in ('kind', 'index'))
        return '%s: %s' % (label, text)
    return '%s: %s' % (label, item)


def write_outputs(report, outdir):
    cases = report['cases']
    unchecked = [case['id'] for case in cases if not (case.get('check') or {}).get('ran')]
    report['summary'] = {
        'cases': len(cases),
        'passed': sum(1 for case in cases if case.get('passed')),
        'failed': [case['id'] for case in cases if not case.get('passed')],
        'checks_run': len(cases) - len(unchecked),
        'unchecked': unchecked,
        # all_passed: every case ran with its expected status and exit code and no check that ran failed;
        # all_verified: in addition every case's independent check ran and passed (what a paper table needs)
        'all_passed': all(case.get('passed') for case in cases) and bool(cases),
        'all_verified': all(case.get('verified') for case in cases) and bool(cases)}
    _atomic_write(outdir / 'native-results.json', json.dumps(report, indent=2, allow_nan=False) + '\n')
    _atomic_write(outdir / 'native-table.md', markdown_table(report))
    _atomic_write(outdir / 'native-table.tex', latex_table(report))


def _atomic_write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temp = tempfile.mkstemp(dir=str(path.parent), prefix=path.name + '.', suffix='.tmp')
    with os.fdopen(handle, 'w', encoding='utf-8', newline='\n') as target:
        target.write(text)
    os.replace(temp, path)


# ---------------------------------------------------------------------------------------------------- memory self-test
_ALLOCATE = ('import sys\n'
             'n = 400 * 2 ** 20\n'
             'b = bytearray(n)\n'
             'b[::4096] = b"\\x01" * len(range(0, n, 4096))   # touch every page\n'
             'sys.stdout.write("%d\\n" % sum(b[::4096]))\n')


def self_test_memory(exe=None):
    """Validates the peak-memory measurement: a ~400 MB allocation must read >= 400 MB, a tiny process a few MB."""
    interpreter = getattr(sys, '_base_executable', None) or sys.executable
    if not os.path.isfile(interpreter):
        interpreter = sys.executable
    trials = [('python -c pass (base interpreter)', [interpreter, '-c', 'pass']),
              ('python allocating and touching 400 MiB (base interpreter)', [interpreter, '-c', _ALLOCATE])]
    if os.path.normcase(os.path.abspath(sys.executable)) != os.path.normcase(os.path.abspath(interpreter)):
        trials.append(('python allocating 400 MiB via this venv launcher (measures the launcher only)',
                       [sys.executable, '-c', _ALLOCATE]))
    if exe:
        trials.append(('JacobiRoots -n 2 -a 0 -b 6 -d 10 -w', [exe, '-n', '2', '-a', '0', '-b', '6', '-d', '10', '-w']))
    results = []
    with tempfile.TemporaryDirectory() as scratch:
        for label, command in trials:
            record = run_process(command, pathlib.Path(scratch) / 'out.txt', pathlib.Path(scratch) / 'err.txt', 600)
            mem = record['memory']
            results.append({'label': label, 'command': command, 'exit_code': record['exit_code'],
                            'wall_s': record['wall_s'], **mem})
            line = '%-75s exit %s  %.3f s' % (label, record['exit_code'], record['wall_s'])
            for key in ('peak_working_set_bytes', 'peak_private_commit_bytes', 'peak_rss_bytes'):
                if key in mem:
                    line += '  %s=%.1f MB' % (key.replace('_bytes', ''), mem[key] / MB)
            print(line)
    big = results[1].get('peak_memory_bytes') or 0
    tiny = results[0].get('peak_memory_bytes') or 0
    ok = big >= 400 * MB and 0 < tiny < 64 * MB
    print('struct PROCESS_MEMORY_COUNTERS_EX size: %d bytes' % ctypes.sizeof(_ProcessMemoryCountersEx)
          if os.name == 'nt' else 'POSIX: os.wait4 ru_maxrss')
    print('self-test %s: 400 MiB allocation measured %.1f MB (>= 400 required), tiny process %.1f MB (< 64 required)'
          % ('PASSED' if ok else 'FAILED', big / MB, tiny / MB))
    return ok, results


# ---------------------------------------------------------------------------------------------------- main
def log(message):
    print(message, file=sys.stderr, flush=True)


def _id_list(text):
    return [item.strip() for item in text.split(',') if item.strip()] if text else []


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--exe', help='JacobiRoots executable (default: the pinned build if present, else JACOBI_EXE, '
                                      'else build directories of this checkout)')
    parser.add_argument('--outdir', default=str(DEFAULT_OUTDIR), help='output directory (default: %(default)s)')
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument('--cases', help='comma-separated case ids (see --list)')
    selection.add_argument('--quick', action='store_true', help='fast subset for smoke tests/CI')
    parser.add_argument('--repeat', type=int, help='runs per case (default: 3 if the first run took < 20 s, else 1)')
    parser.add_argument('--timeout', type=float, default=3600, help='seconds per program run (default: 3600)')
    parser.add_argument('--no-check', action='store_true', help='do not run the Arb reference checker')
    parser.add_argument('--skip-check', default='', help='comma-separated case ids whose check is skipped')
    parser.add_argument('--full-limit', type=int, default=None,
                        help='check every printed node up to this count, else a sample (default: %d; '
                             'gen-3000-d100: 3000, i.e. all)' % DEFAULT_FULL_LIMIT)
    parser.add_argument('--sample-seed', type=int, default=12345, help='seed of the checker\'s sample')
    parser.add_argument('--check-timeout', type=float, default=DEFAULT_CHECK_TIMEOUT_S,
                        help='seconds per check, run in a child process that is terminated at the limit (a recorded '
                             'check failure); 0 = in this process, no limit (default: %(default)g)')
    parser.add_argument('--strict', action='store_true',
                        help='exit status 0 only if every selected case was also checked (summary all_verified)')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check-only', action='store_true',
                      help='run the checker on the saved runs in --outdir and update the JSON and tables')
    mode.add_argument('--tables-only', action='store_true', help='rewrite the tables from the JSON in --outdir')
    mode.add_argument('--list', action='store_true', help='list the cases and exit')
    mode.add_argument('--self-test-memory', action='store_true', help='validate the peak-memory measurement')
    args = parser.parse_args(argv)
    args.skip_check = set(_id_list(args.skip_check))
    outdir = pathlib.Path(args.outdir).resolve()

    if args.list:
        for case in CASES:
            print('%-24s %-6s %-22s exit %d %s%s  %s' % (
                case.id, case.group, case.expected_status, case.expected_exit,
                'quick ' if case.quick else '', '(quick only) ' if case.quick_only else '', case.args))
        return 0
    if args.repeat is not None and args.repeat < 1:
        parser.error('--repeat must be positive')
    if args.timeout <= 0:
        parser.error('--timeout must be positive')
    if args.check_timeout < 0:
        parser.error('--check-timeout must be >= 0')
    if args.full_limit is not None and args.full_limit < 0:
        parser.error('--full-limit must be >= 0')
    unknown = sorted((set(_id_list(args.cases)) | args.skip_check) - set(CASE_BY_ID))
    if unknown and not (args.check_only or args.tables_only):     # (those are checked against the JSON's ids)
        parser.error('unknown case id(s): %s' % ', '.join(unknown))

    exe = args.exe or discover_executable()
    if args.self_test_memory:
        ok, _ = self_test_memory(exe if exe and os.path.isfile(exe) else None)
        return 0 if ok else 1

    if args.tables_only or args.check_only:
        report_path = outdir / 'native-results.json'
        try:
            report = json.loads(report_path.read_text(encoding='utf-8'))
        except (OSError, ValueError) as error:
            parser.error('cannot read %s: %s' % (report_path, error))
        known = [entry['id'] for entry in report.get('cases', [])]
        unknown = sorted((set(_id_list(args.cases)) | args.skip_check) - set(known))
        if unknown:
            parser.error('case id(s) not in %s: %s' % (report_path, ', '.join(unknown)))
        for entry in report['cases']:
            entry.setdefault('timeout_s', (report.get('configuration') or {}).get('timeout_s'))   # (older JSON)
            case = CASE_BY_ID.get(entry['id'])
            if case is not None and case.args == entry.get('args'):
                entry['purpose'] = case.purpose        # the case table's current wording
        if args.check_only:
            wanted = (set(_id_list(args.cases)) if args.cases else
                      set(case.id for case in quick_subset()) if args.quick else None)
            if wanted is not None and not wanted & set(known):
                parser.error('none of the selected cases is in %s' % report_path)
            report['checker_environment'] = {
                'generated_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
                'python': platform.python_version(), **flint_versions(),
                'selection': sorted(wanted & set(known)) if wanted is not None else 'all',
                'skip_check': sorted(args.skip_check), 'full_limit': args.full_limit,
                'default_full_limit': DEFAULT_FULL_LIMIT, 'sample_seed': args.sample_seed,
                'check_timeout_s': args.check_timeout or None}
            for entry in report['cases']:
                if wanted is not None and entry['id'] not in wanted:
                    continue
                if entry['id'] in args.skip_check:
                    entry['check'] = {'ran': False, 'reason': 'skipped (--skip-check)'}
                elif entry.get('timed_out'):
                    entry['check'] = {'ran': False, 'reason': 'not run (program timed out)'}
                else:
                    log('checking %s ...' % entry['id'])
                    try:
                        out = (outdir / entry['stdout_file']).read_bytes()
                        err = (outdir / entry['stderr_file']).read_bytes()
                    except OSError as error:
                        entry['check'] = {'ran': True, 'passed': False, 'wall_s': 0.0,
                                          'error': 'saved output unreadable: %s' % error}
                    else:
                        entry['check'] = run_checker(entry['argv'], decode(out), decode(err),
                                                     entry['runs'][0]['exit_code'],
                                                     case_full_limit(entry['id'], args), args.sample_seed,
                                                     args.check_timeout)
                    log_check(entry['check'])
                finalize_case(entry)
                write_outputs(report, outdir)
            # the configuration now describes the checks in the JSON, not those of the original run
            configuration = report.setdefault('configuration', {})
            configuration['check'] = any((entry.get('check') or {}).get('ran') for entry in report['cases'])
            configuration['skip_check'] = sorted(entry['id'] for entry in report['cases']
                                                 if (entry.get('check') or {}).get('reason') == 'skipped (--skip-check)')
            configuration['checks_updated_by'] = 'check-only run of %s' % report['checker_environment']['generated_utc']
        for entry in report['cases']:
            finalize_case(entry)                       # refresh every row with the current formatting
        write_outputs(report, outdir)
        log('wrote %s' % outdir)
        return exit_status(report, args)

    if not exe or not os.path.isfile(exe):
        parser.error('JacobiRoots executable not found (%s); use --exe' % exe)
    exe = str(pathlib.Path(exe).resolve())
    if args.quick:
        cases = quick_subset()
    elif args.cases:
        seen, cases = set(), []
        for cid in _id_list(args.cases):
            if cid not in seen:
                seen.add(cid)
                cases.append(CASE_BY_ID[cid])
    else:
        cases = full_matrix()

    runs_dir = outdir / 'runs'
    runs_dir.mkdir(parents=True, exist_ok=True)
    report = {'schema_version': 1, 'tool': 'reproducibility/native_results.py',
              'command_line': [sys.executable, '-m', 'reproducibility.native_results', *(sys.argv[1:] if argv is None
                                                                                       else argv)],
              'configuration': {'selection': 'quick' if args.quick else 'cases' if args.cases else 'full',
                                'repeat': args.repeat, 'repeat_threshold_s': REPEAT_THRESHOLD_S,
                                'timeout_s': args.timeout, 'check': not args.no_check,
                                'skip_check': sorted(args.skip_check), 'full_limit': args.full_limit,
                                'default_full_limit': DEFAULT_FULL_LIMIT,
                                'case_full_limits': {case.id: case.full_limit for case in cases
                                                     if case.full_limit is not None},
                                'check_timeout_s': args.check_timeout or None, 'strict': args.strict,
                                'sample_seed': args.sample_seed, 'memory_unit': 'MB = 2^20 bytes'},
              'environment': environment_metadata(exe), 'cases': []}
    exe_meta = report['environment']['executable']
    log('executable %s (sha256 %s%s)' % (exe, exe_meta['sha256'][:16],
                                         '' if exe_meta['sha256_matches_pinned_prefix'] else ', NOT the pinned build'))
    started = time.perf_counter()
    for number, case in enumerate(cases, 1):
        log('[%d/%d] %s: %s' % (number, len(cases), case.id, case.args))
        report['cases'].append(run_case(case, exe, runs_dir, args))
        write_outputs(report, outdir)              # incremental: a long run is never lost
    report['total_wall_s'] = time.perf_counter() - started
    write_outputs(report, outdir)
    summary = report['summary']
    log('%d/%d cases passed in %.0f s%s%s; wrote %s' % (
        summary['passed'], summary['cases'], report['total_wall_s'],
        (' (failed: %s)' % ', '.join(summary['failed'])) if summary['failed'] else '',
        ('; NOT independently checked: %s' % ', '.join(summary['unchecked'])) if summary['unchecked'] else '', outdir))
    return exit_status(report, args)


def exit_status(report, args):
    """0 iff every case ran as expected and no check failed (with --strict: and every case was checked)."""
    summary = report['summary']
    if summary['unchecked']:
        log('note: %d case(s) without an independent check: %s%s' % (
            len(summary['unchecked']), ', '.join(summary['unchecked']),
            ' (--strict: exit status 1)' if args.strict else ''))
    return 0 if summary['all_verified' if args.strict else 'all_passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
