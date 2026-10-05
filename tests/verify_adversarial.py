"""Retained exact verification independent of the program's Jacobi recurrence.

Expand the classical generalized-binomial sum into a Fraction polynomial, then
derive its Sturm chain by polynomial Euclidean division. Only executable discovery
and output parsing are shared with the existing test harness. This deterministic
grid is newly retained evidence, not a reconstruction of historical audit runs.

Run: python -m tests.verify_adversarial --output verification.json
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction as F
from hashlib import sha256
from math import comb, gcd, lcm
from pathlib import Path
import platform
import re
import subprocess
import sys
import time
import json

from tests.harness import exe, parse


def _trim(poly):
    while len(poly) > 1 and poly[-1] == 0:
        poly.pop()
    return poly


def _binomial(top, k):
    value = F(1)
    for j in range(k):
        value *= (top - j) / (j + 1)
    return value


def jacobi_polynomial(n, alpha, beta):
    """Ascending coefficients of the direct classical binomial expansion.

    2^-n sum_k binom(n+alpha,k) binom(n+beta,n-k)
                  (x-1)^(n-k) (x+1)^k.
    """
    alpha, beta = F(alpha), F(beta)
    if n < 0 or alpha <= -1 or beta <= -1:
        raise ValueError('degree must be nonnegative and parameters greater than -1')
    poly = [F(0)] * (n + 1)
    for k in range(n + 1):
        weight = _binomial(n + alpha, k) * _binomial(n + beta, n - k) / 2 ** n
        for i in range(n - k + 1):
            for j in range(k + 1):
                poly[i + j] += weight * comb(n - k, i) * (-1) ** (n - k - i) * comb(k, j)
    return _trim(poly)


def _primitive(poly):
    """Remove a positive rational factor without changing any sign."""
    denominator = lcm(*(x.denominator for x in poly))
    integers = [x.numerator * (denominator // x.denominator) for x in poly]
    divisor = gcd(*integers)
    return [F(x // divisor) for x in integers] if divisor else [F(0)]


def _remainder(dividend, divisor):
    result = dividend.copy()
    while len(result) >= len(divisor) and result != [F(0)]:
        shift = len(result) - len(divisor)
        factor = result[-1] / divisor[-1]
        for i, coefficient in enumerate(divisor):
            result[shift + i] -= factor * coefficient
        _trim(result)
    return result


def _evaluate(poly, x):
    value = F(0)
    for coefficient in reversed(poly):
        value = value * x + coefficient
    return value


def _variations(values):
    signs = [1 if value > 0 else -1 for value in values if value]
    return sum(left != right for left, right in zip(signs, signs[1:]))


class JacobiVerifier:
    def __init__(self, n, alpha, beta):
        self.n = n
        self.poly = jacobi_polynomial(n, alpha, beta)
        if n < 1:
            raise ValueError('root verification requires positive degree')
        derivative = [i * self.poly[i] for i in range(1, len(self.poly))]
        self.chain = [_primitive(self.poly), _primitive(derivative)]
        while len(self.chain[-1]) > 1:
            remainder = _remainder(self.chain[-2], self.chain[-1])
            if remainder == [F(0)]:
                raise ValueError('unexpected repeated polynomial root')
            self.chain.append(_primitive([-value for value in remainder]))
        self.at_infinity = _variations([poly[-1] for poly in self.chain])

    def evaluate(self, x):
        return _evaluate(self.poly, F(x))

    def count_above(self, x):
        # At a polynomial zero, skipping zeros gives the right-hand limit, hence
        # the strict count above x. Interior zero members are skipped as usual.
        return _variations([_evaluate(poly, F(x)) for poly in self.chain]) - self.at_infinity

    def count_at_least(self, x):
        return self.count_above(x) + (self.evaluate(x) == 0)

    def check_rows(self, rows, digits, indices):
        failures = []
        if [row[0] for row in rows] != list(indices):
            failures.append('missing, duplicate, out-of-order or unexpected root indices')
        width = re.compile(r'-?(?:0|[1-9][0-9]*)\.[0-9]{%d}\Z' % digits)
        half = F(1, 2 * 10 ** digits)
        for index, text, radius_text in rows:
            if not isinstance(index, int) or not 0 <= index < self.n:
                failures.append('root index outside polynomial degree')
                continue
            if not width.fullmatch(text):
                failures.append('root %d: wrong decimal width or format' % index)
                continue
            try:
                value, radius = F(text), F(radius_text)
            except (ValueError, ZeroDivisionError):
                failures.append('root %d: non-rational value or radius' % index)
                continue
            if value == 0 and text.startswith('-'):
                failures.append('root %d: negative zero' % index)
            if radius < 0:
                failures.append('root %d: negative radius' % index)
                continue
            if self.count_at_least(value - radius) < index + 1 or self.count_above(value + radius) > index:
                failures.append('root %d: radius does not contain the indexed zero' % index)
            if value > 0:
                rounded = self.count_at_least(value - half) >= index + 1 and self.count_at_least(value + half) <= index
            elif value < 0:
                rounded = self.count_above(value - half) >= index + 1 and self.count_above(value + half) <= index
            else:
                rounded = self.count_above(-half) >= index + 1 and self.count_at_least(half) <= index
            if not rounded:
                failures.append('root %d: value is not correctly rounded away from zero' % index)
        return failures


def tie_parameters(digits):
    """Exact P_2 root t=1/(2*10^digits), from a separate algebraic construction."""
    point = F(1, 2 * 10 ** digits)
    return 1 - 3 * point / (2 * (1 + point)), -1 + 3 * point / (2 * (1 - point)), point


def executable_metadata(path):
    path = Path(path).resolve()
    digest = sha256()
    with path.open('rb') as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b''):
            digest.update(chunk)
    return {'path': str(path), 'sha256': digest.hexdigest()}


def environment_metadata():
    return {'generated_utc': datetime.now(timezone.utc).isoformat(),
            'platform': platform.platform(), 'machine': platform.machine(), 'python': sys.version}


def write_report(report, output):
    text = json.dumps(report, indent=2) + '\n'
    if output:
        path = Path(output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
    else:
        print(text, end='')


def _integer_list(text):
    values = sorted(set(int(value) for value in text.split(',')))
    if not values:
        raise ValueError('empty list')
    return values


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--exe', help='JacobiRoots executable; defaults to harness discovery')
    parser.add_argument('--output', help='write the full JSON evidence report')
    parser.add_argument('--quick', action='store_true', help='reduce the ordinary grid; keep extremes and exact ties')
    parser.add_argument('--degrees', help='comma-separated small degrees (default: 2,3,4,5,6,7,8)')
    parser.add_argument('--digits', help='comma-separated decimal widths (default: 1,30)')
    parser.add_argument('--timeout', type=float, default=30, help='seconds allowed per executable run')
    args = parser.parse_args(argv)
    try:
        degrees = _integer_list(args.degrees or ('2,3,8' if args.quick else '2,3,4,5,6,7,8'))
        digits = _integer_list(args.digits or ('1' if args.quick else '1,30'))
        if min(degrees) < 2 or max(degrees) > 8 or min(digits) < 1 or max(digits) > 100 or args.timeout <= 0:
            raise ValueError('degrees must be 2..8, digits 1..100 and timeout positive')
        executable = executable_metadata(args.exe or exe())
    except (ValueError, OSError, RuntimeError) as error:
        parser.error(str(error))

    pairs = [(F(0), F(1)), (F(-1, 2), F(1, 2)), (F(-3, 10), F(-7, 10)), (F(-99, 100), F(5))]
    if args.quick:
        pairs = pairs[:3]
    extremes = [(F(10 ** 400), F(1)), (F(-1) + F(1, 10 ** 400), F(-1) + F(3, 10 ** 400))]
    tie_digits = [1, 5, 20, 100]
    report = {'schema_version': 1, 'verifier': 'exact binomial polynomial expansion and Euclidean Sturm chain',
              **environment_metadata(), 'executable': executable,
              'configuration': {'quick': args.quick, 'degrees': degrees, 'digits': digits,
                                'parameter_pairs': [[str(a), str(b)] for a, b in pairs],
                                'extreme_pairs': [[str(a), str(b)] for a, b in extremes], 'tie_digits': tie_digits},
              'counts': {mode: {'runs': 0, 'certified': 0, 'passed': 0, 'roots_checked': 0, 'statuses': Counter()}
                         for mode in ('full', 'single')},
              'reflection': {'checks': 0, 'passed': 0}, 'exact_ties': {'polynomials_checked': 0},
              'runs': [], 'failures': []}
    started = time.perf_counter()

    def verify_group(n, a, b, d, k, category):
        full_outputs = []
        for alpha, beta, single_index in ((a, b, k), (b, a, n - 1 - k)):
            verifier = JacobiVerifier(n, alpha, beta)
            if category == 'tie':
                point = F(1 if alpha == a else -1, 2 * 10 ** d)
                report['exact_ties']['polynomials_checked'] += 1
                if verifier.evaluate(point) != 0:
                    report['failures'].append({'category': category, 'issues': ['constructed tie is not an exact root']})
            for mode in ('full', 'single'):
                command = [executable['path'], '-n', str(n), '-a', str(alpha), '-b', str(beta), '-d', str(d)]
                indices = list(range(n)) if mode == 'full' else [single_index]
                if mode == 'single':
                    command += ['-k', str(single_index)]
                begin = time.perf_counter()
                try:
                    result = subprocess.run(command, capture_output=True, text=True, encoding='utf-8',
                                            errors='replace', timeout=args.timeout)
                    code, stdout, stderr = result.returncode, result.stdout, result.stderr
                except (OSError, subprocess.TimeoutExpired) as error:
                    code, stdout, stderr = None, '', str(error)
                rows, summary, status = parse(stdout)
                expected_status = 'COMPLETE_ENCLOSURE' if mode == 'full' else 'ISOLATED_BY_STURM'
                issues = []
                if code != 0 or status != expected_status:
                    issues.append('expected exit 0 and %s, got %s and %s' % (expected_status, code, status))
                for key, expected in {'n': str(n), 'a': str(alpha), 'b': str(beta), 'digits': str(d), 'roots': str(len(indices))}.items():
                    if summary.get(key) != expected:
                        issues.append('summary %s differs from %s' % (key, expected))
                issues += verifier.check_rows(rows, d, indices)
                counts = report['counts'][mode]
                counts['runs'] += 1
                counts['certified'] += code == 0 and status == expected_status
                counts['passed'] += not issues
                counts['roots_checked'] += len(rows)
                counts['statuses'][status or 'MISSING'] += 1
                record = {'category': category, 'mode': mode, 'arguments': command[1:], 'exit_code': code,
                          'status': status, 'root_count': len(rows), 'wall_seconds': time.perf_counter() - begin,
                          'roots': rows, 'summary': summary, 'passed': not issues}
                report['runs'].append(record)
                if issues:
                    report['failures'].append({**record, 'issues': issues, 'stdout': stdout, 'stderr': stderr})
                if mode == 'full':
                    full_outputs.append(rows)
        report['reflection']['checks'] += 1
        left, right = full_outputs
        mirrored = [('-' + text if not text.startswith('-') else text[1:]) if F(text) != 0 else text
                    for _, text, _ in reversed(right)]
        if len(left) == n and [text for _, text, _ in left] == mirrored:
            report['reflection']['passed'] += 1
        else:
            report['failures'].append({'category': 'reflection', 'n': n, 'alpha': str(a), 'beta': str(b),
                                       'digits': d, 'issues': ['reflected full-root decimal strings differ']})

    for n in degrees:
        for d in digits:
            for a, b in pairs:
                verify_group(n, a, b, d, 0 if d == digits[0] else n // 2, 'grid')
    for a, b in extremes:
        verify_group(2, a, b, 30, 0, 'extreme')
    for d in tie_digits:
        a, b, _ = tie_parameters(d)
        verify_group(2, a, b, d, 0, 'tie')
    report['wall_seconds'] = time.perf_counter() - started
    report['passed'] = not report['failures']
    write_report(report, args.output)
    if args.output:
        print('%d runs, %d root checks, %d reflection checks; %d failures; report: %s' % (
            len(report['runs']), sum(counts['roots_checked'] for counts in report['counts'].values()),
            report['reflection']['checks'], len(report['failures']), args.output))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
