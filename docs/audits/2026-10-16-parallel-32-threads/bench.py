"""Parallel all-roots timing on the 32-thread Ryzen 9 7950X (JacobiRoots parallel-roots branch, commit 4411240).

Every timed sample is a fresh process with -q, started only after system-wide CPU busy falls below 10% over 1 s.
Configurations are interleaved round-robin within a case. Backends are forced with JACOBI_PARALLEL (as in
tests/benchmark_parallel.py), so thresholds do not interfere; -j 1 is the serial path of the normal build.
Output identity: full (non -q) outputs at -j 32 are compared, timers removed, with the saved pinned-build evidence
(reproducibility/results/2026-10-07-windows/runs/<case>.stdout.txt) where it exists, otherwise with each other;
every timed summary line is compared with the serial one (timers removed).
Results go to results.json after every sample; progress to stdout.
"""
import ctypes
import json
import os
import pathlib
import re
import statistics
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
PAR = pathlib.Path(r'C:\Users\rezoc\CLionProjects\JacobiRoots-parallel')
EVID = pathlib.Path(r'C:\Users\rezoc\CLionProjects\JacobiRoots\reproducibility\results\2026-10-07-windows\runs')
NORMAL = PAR / 'cmake-build-release' / 'JacobiRoots.exe'
TLS = PAR / 'cmake-build-ts' / 'JacobiRoots.exe'
CONFIGS = {
    'serial':    (NORMAL, ['-j', '1'], None),
    'process16': (NORMAL, ['-j', '16'], 'process'),
    'process32': (NORMAL, ['-j', '32'], 'process'),
    'thread16':  (TLS, ['-j', '16'], 'thread'),
    'thread32':  (TLS, ['-j', '32'], 'thread'),
}
ALL = list(CONFIGS)
T5 = [  # Table 5 complete rules (args exactly as in the saved evidence)
    ('leg-1000-d100', '-n 1000 -d 100 -w'), ('cheb1-1000-d100', '-n 1000 -a -1/2 -d 100 -w'),
    ('geg-1001-d60', '-n 1001 -a 3/2 -d 60 -w'), ('int-1000-d100', '-n 1000 -a 3 -b 1 -d 100 -w'),
    ('gen-1000-d100', '-n 1000 -a 1/3 -b -1/4 -d 100 -w'), ('gen-100-d1000', '-n 100 -a 1/3 -b -1/4 -d 1000 -w'),
    ('gen-1000-d1000', '-n 1000 -a 1/3 -b -1/4 -d 1000 -w'), ('endpoint-500-d100', '-n 500 -a -99/100 -b 1/2 -d 100 -w'),
    ('sym-endpoint-1000-d50', '-n 1000 -a -999/1000 -d 50 -w'), ('large-alpha-500-d50', '-n 500 -a 50 -b 1/7 -d 50 -w'),
    ('decimal-200-d60', '-n 200 -a 0.7 -b -0.5 -d 60 -w'), ('gen-3000-d100', '-n 3000 -a 1/3 -b -1/4 -d 100 -w'),
    ('gen-10000-d20', '-n 10000 -a 1/3 -b -1/4 -d 20 -w'),
]
# (id, args, configs, runs per config, full-output identity configs)
PLAN = [(cid, a, ALL, 2 if cid == 'gen-10000-d20' else 3, ['process32', 'thread32']) for cid, a in T5] + [
    ('gen-10000-d100', '-n 10000 -a 1/3 -b -1/4 -d 100 -w', ALL, 2, ['process32', 'thread32']),
    ('leg-10000-d1000', '-n 10000 -d 1000 -w', ALL, 1, []),
    ('gen-10000-d1000', '-n 10000 -a 1/3 -b -1/4 -d 1000 -w', ['process32', 'thread32'], 1, []),
]
TIMERS = re.compile(r' newton=\S+ certificate=\S+')


class FT(ctypes.Structure):
    _fields_ = [('lo', ctypes.c_uint32), ('hi', ctypes.c_uint32)]


def systimes():
    i, k, u = FT(), FT(), FT()
    ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(i), ctypes.byref(k), ctypes.byref(u))
    v = lambda f: (f.hi << 32) | f.lo
    return v(i), v(k), v(u)


def busy(window=1.0):
    i0, k0, u0 = systimes(); time.sleep(window); i1, k1, u1 = systimes()
    tot = (k1 - k0) + (u1 - u0)
    return 100.0 * (1 - (i1 - i0) / tot) if tot else 0.0


def wait_quiet(th=10.0, max_wait=180):
    t0, b = time.time(), busy()
    while b >= th and time.time() - t0 < max_wait:
        b = busy()
    return round(b, 1)


def env_for(backend):
    e = {k: v for k, v in os.environ.items() if not k.startswith('JACOBI_')}
    if backend:
        e['JACOBI_PARALLEL'] = backend
    return e


def run(cfg, args, quiet=True, timeout=7200):
    exe, jargs, backend = CONFIGS[cfg]
    argv = [str(exe)] + args.split() + jargs + (['-q'] if quiet else [])
    t0 = time.perf_counter()
    p = subprocess.run(argv, capture_output=True, env=env_for(backend), timeout=timeout)
    wall = time.perf_counter() - t0
    out = p.stdout.decode('utf-8', 'replace')
    return wall, p.returncode, out, p.stderr.decode('utf-8', 'replace')


def norm(text):
    return TIMERS.sub('', text.replace('\r\n', '\n')).rstrip('\n')


def main():
    res_path = HERE / 'results.json'
    R = {'host': 'AMD Ryzen 9 7950X, 16 cores / 32 logical processors, 63 GiB, Windows 11 Pro',
         'source': 'JacobiRoots parallel-roots branch at 4411240 (JacobiRoots-parallel worktree)',
         'exes': {}, 'cases': []}
    import hashlib
    for name, path in (('normal', NORMAL), ('tls', TLS)):
        R['exes'][name] = {'path': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
    started = time.time()
    for cid, args, cfgs, runs, ident in PLAN:
        case = {'id': cid, 'args': args, 'configs': {c: {'samples': []} for c in cfgs}, 'identity': {}}
        R['cases'].append(case)
        ref_summary = None
        for r in range(runs):
            for c in cfgs:
                pre = wait_quiet()
                wall, rc, out, err = run(c, args)
                line = out.strip().splitlines()[-1] if out.strip() else ''
                case['configs'][c]['samples'].append({'wall': wall, 'rc': rc, 'pre_busy': pre, 'summary': line,
                                                      'stderr': err[-500:]})
                if c == 'serial' and ref_summary is None:
                    ref_summary = norm(line)
                print(f'[{time.time() - started:7.0f}s] {cid:22s} {c:10s} run {r + 1}: {wall:9.3f} s rc={rc} pre={pre}%', flush=True)
                res_path.write_text(json.dumps(R, indent=1), encoding='utf-8')
        for c in cfgs:
            ws = [s['wall'] for s in case['configs'][c]['samples']]
            case['configs'][c]['min'] = min(ws)
            case['configs'][c]['median'] = statistics.median(ws)
            sums = {norm(s['summary']) for s in case['configs'][c]['samples']}
            case['configs'][c]['summary_consistent'] = len(sums) == 1
            case['configs'][c]['all_rc0'] = all(s['rc'] == 0 for s in case['configs'][c]['samples'])
        allsum = {norm(s['summary']) for c in cfgs for s in case['configs'][c]['samples']}
        case['identity']['summary_lines_identical_across_configs'] = len(allsum) == 1
        case['identity']['summary'] = sorted(allsum)[0] if allsum else ''
        evid = EVID / f'{cid}.stdout.txt'
        full = {}
        for c in ident:
            wall, rc, out, err = run(c, args, quiet=False)
            (HERE / f'{cid}.{c}.stdout.txt').write_text(out, encoding='utf-8')
            full[c] = norm(out)
            print(f'[{time.time() - started:7.0f}s] {cid:22s} {c:10s} full output ({len(out.splitlines())} lines) rc={rc}', flush=True)
        if full:
            vals = list(full.values())
            case['identity']['full_outputs_identical_across_backends'] = all(v == vals[0] for v in vals)
            case['identity']['full_lines'] = len(vals[0].splitlines())
            if evid.exists():
                ev = norm(evid.read_text(encoding='utf-8', errors='replace'))
                case['identity']['identical_to_pinned_evidence'] = all(v == ev for v in vals)
        res_path.write_text(json.dumps(R, indent=1), encoding='utf-8')
    R['elapsed_s'] = time.time() - started
    res_path.write_text(json.dumps(R, indent=1), encoding='utf-8')
    print('DONE', R['elapsed_s'])


if __name__ == '__main__':
    main()
