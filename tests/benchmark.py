"""Repeat the three timing commands retained in the general-Jacobi plan.

The first execution of each command warms up; reported wall time is the mean of
the remaining executions. An optional pre-feature executable runs only the two
symmetric cases. No absolute machine-speed threshold is imposed.

Run: python -m tests.benchmark --output benchmark.json
"""
import argparse
import statistics
import subprocess
import time

from tests.harness import exe
from tests.verify_adversarial import executable_metadata, environment_metadata, write_report


CASES = [
    ('symmetric_all', ['-n', '2000', '-d', '100', '-q'], True),
    ('general_all', ['-n', '1000', '-a', '0', '-b', '1', '-d', '100', '-q'], False),
    ('symmetric_single_large', ['-n', '1000000', '-k', '0', '-a', '3/2', '-d', '20', '-q'], True),
]


def selected_wall(samples):
    if len(samples) < 2:
        raise ValueError('at least two runs are required for warm measurements')
    return statistics.mean(sample['wall_seconds'] for sample in samples[1:])


def regression_percent(current, baseline):
    if baseline <= 0:
        raise ValueError('baseline time must be positive')
    return 100 * (current / baseline - 1)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--exe', help='current executable; defaults to harness discovery')
    parser.add_argument('--baseline-exe', help='pre-feature executable for symmetric regression comparisons')
    parser.add_argument('--runs', type=int, default=2, help='executions per case, including one warmup (default: 2)')
    parser.add_argument('--timeout', type=float, default=1200, help='seconds allowed per executable run')
    parser.add_argument('--output', help='write the full JSON evidence report')
    args = parser.parse_args(argv)
    if args.runs < 2 or args.timeout <= 0:
        parser.error('runs must be at least 2 and timeout positive')
    try:
        current = executable_metadata(args.exe or exe())
        baseline = executable_metadata(args.baseline_exe) if args.baseline_exe else None
    except (OSError, RuntimeError) as error:
        parser.error(str(error))
    report = {'schema_version': 1, **environment_metadata(), 'executable': current, 'baseline_executable': baseline,
              'runs_per_case': args.runs, 'selection': 'mean wall time of runs 2..N; run 1 is warmup',
              'symmetric_regression_limit_percent': 10, 'cases': [], 'failures': []}

    def measure(executable, name, arguments):
        samples = []
        for number in range(1, args.runs + 1):
            begin = time.perf_counter()
            try:
                result = subprocess.run([executable['path'], *arguments], capture_output=True, text=True,
                                        encoding='utf-8', errors='replace', timeout=args.timeout)
                code, stdout, stderr = result.returncode, result.stdout, result.stderr
            except (OSError, subprocess.TimeoutExpired) as error:
                code, stdout, stderr = None, '', str(error)
            sample = {'run': number, 'warmup': number == 1, 'wall_seconds': time.perf_counter() - begin,
                      'exit_code': code, 'stdout': stdout, 'stderr': stderr}
            samples.append(sample)
            if code != 0:
                report['failures'].append({'case': name, 'executable': executable['path'], 'run': number,
                                           'issue': 'benchmark command failed', 'exit_code': code})
        return {'samples': samples, 'selected_wall_seconds': selected_wall(samples)}

    for name, arguments, symmetric in CASES:
        case = {'name': name, 'arguments': arguments, 'symmetric': symmetric,
                'current': measure(current, name, arguments)}
        if baseline and symmetric:
            case['baseline'] = measure(baseline, name, arguments)
            measurements = [*case['current']['samples'], *case['baseline']['samples']]
            if all(sample['exit_code'] == 0 for sample in measurements):
                regression = regression_percent(case['current']['selected_wall_seconds'], case['baseline']['selected_wall_seconds'])
                case['regression_percent'] = regression
                if regression > 10:
                    report['failures'].append({'case': name, 'issue': 'symmetric wall-time regression exceeds 10%',
                                               'regression_percent': regression})
        report['cases'].append(case)
    report['passed'] = not report['failures']
    write_report(report, args.output)
    if args.output:
        for case in report['cases']:
            comparison = ('; regression %.2f%%' % case['regression_percent']) if 'regression_percent' in case else ''
            print('%s: %.3fs%s' % (case['name'], case['current']['selected_wall_seconds'], comparison))
        print('%d failures; report: %s' % (len(report['failures']), args.output))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
