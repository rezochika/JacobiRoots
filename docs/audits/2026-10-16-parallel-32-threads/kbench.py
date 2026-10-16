"""Selected node and weight (-k): does -j 32 change the time? The eight route-S cases of the report's chart.

Configurations (no JACOBI_PARALLEL forcing, i.e. what a user gets): the normal build at -j 1 and at -j 32, and the
thread-safe build at -j 32. Each sample is a fresh -q process started below 10% system load; configurations are
interleaved. Writes kresults.json after every sample and prints progress.
"""
import json
import pathlib
import statistics
import time

import bench

HERE = pathlib.Path(__file__).resolve().parent
CFG = {'serial': (bench.NORMAL, ['-j', '1']), 'normal-j32': (bench.NORMAL, ['-j', '32']), 'tls-j32': (bench.TLS, ['-j', '32'])}
CASES = [  # n, k, d, runs
    (10000, 5000, 50, 3), (100000, 0, 50, 3), (100000, 50000, 50, 3), (1000000, 500000, 30, 3),
    (1000000, 0, 100, 3), (10000000, 5000000, 20, 2), (100, 0, 1000, 3), (50, 0, 10000, 2)]


def run(cfg, args):
    exe, j = CFG[cfg]
    import subprocess
    env = {k: v for k, v in bench.os.environ.items() if not k.startswith('JACOBI_')}
    t0 = time.perf_counter()
    p = subprocess.run([str(exe)] + args.split() + j + ['-q'], capture_output=True, env=env, timeout=3600)
    return time.perf_counter() - t0, p.returncode, p.stdout.decode('utf-8', 'replace').strip().splitlines()[-1]


def main():
    out, t00 = [], time.time()
    for n, k, d, runs in CASES:
        args = f'-n {n} -a 1/3 -b -1/4 -k {k} -d {d} -w'
        case = {'args': args, 'configs': {c: [] for c in CFG}}
        out.append(case)
        for r in range(runs):
            for c in CFG:
                pre = bench.wait_quiet()
                wall, rc, line = run(c, args)
                case['configs'][c].append({'wall': wall, 'rc': rc, 'pre_busy': pre, 'summary': line})
                print(f'[{time.time() - t00:6.0f}s] {args:45s} {c:10s} {wall:8.3f} s rc={rc} pre={pre}%', flush=True)
                (HERE / 'kresults.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
        for c in CFG:
            ws = [s['wall'] for s in case['configs'][c]]
            case[c + '_min'] = min(ws)
            case[c + '_median'] = statistics.median(ws)
        sums = {bench.norm(s['summary']) for c in CFG for s in case['configs'][c]}
        case['summaries_identical'] = len(sums) == 1
        case['all_rc0'] = all(s['rc'] == 0 for c in CFG for s in case['configs'][c])
        (HERE / 'kresults.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    print('DONE', round(time.time() - t00))


if __name__ == '__main__':
    main()
