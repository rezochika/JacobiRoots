"""Format the article's compact Tables 5 and 8 (LaTeX, booktabs) from the saved JSON reports.

Every number in the two tables comes from the reports; nothing is typed by hand.

  python -m reproducibility.paper_tables native  OUT.tex  native-results.json [more ...] [times=REPEATS.json]
  python -m reproducibility.paper_tables compare OUT.tex  compare-arb.json [more compare-arb.json ...]

`native` merges several native_results reports (cases ordered by group, then by report order); a `times=` report
(a native_results run with --repeat and --no-check) adds runs for the cases it contains: their time becomes the minimum
over all runs of both reports (the usual estimate under interference from other processes) and their memory the
maximum; such cases are marked with a dagger. `compare` merges
compare_arb reports (routes L, G, S in that order).
"""
import json
import re
import sys

STATUS = {'COMPLETE_ENCLOSURE': 'CE', 'ISOLATED_BY_STURM': 'IS', 'ISOLATED_BY_BRUNS': 'IB',
          'DIGITS_NOT_CERTIFIED': 'DNC', 'WEIGHTS_NOT_CERTIFIED': 'WNC', 'NOT_CERTIFIED': 'NC',
          'STURM_FAILED': 'SF', 'BRUNS_AND_STURM_FAILED': 'BSF'}
GROUPS = [('complete', r'Complete rules (all nodes and weights)'),
          ('single', r'Selected node and weight (\textup{\texttt{-k}})'),
          ('noweights', r'The same inputs without weights'),
          ('failure', r'Failure statuses: five with a fixed certificate precision \textup{\texttt{-B}}, one natural')]


def sci(text):
    if text in (None, '', '-', 'inf'):
        return '--'
    m = re.match(r'^([0-9.]+)e([+-]\d+)$', text)
    return r'$%s\cdot10^{%d}$' % (m.group(1), int(m.group(2))) if m else text


def power10(n):
    s = str(n)
    return '$10^{%d}$' % (len(s) - 1) if n >= 10000 and s.strip('0') == '1' else s


def index_k(k):
    """A selected index, with thin-space digit groups above 9999."""
    s = str(k)
    if k >= 10000:
        groups = []
        while s:
            groups.insert(0, s[-3:])
            s = s[:-3]
        s = '\\,'.join(groups)
    return '$k=%s$' % s


def param(text):
    """A parameter as printed; huge powers of ten (and one plus them) are abbreviated, e.g. 10^400 + 1."""
    if len(text) > 12 and re.fullmatch(r'10+', text):
        return r'$10^{%d}$' % (len(text) - 1)
    if len(text) > 12 and re.fullmatch(r'10+1', text):
        return r'$10^{%d}{+}1$' % (len(text) - 1)
    return '$%s$' % text


def sig3(x):
    """Three significant digits, trailing zeros kept (33.0, 0.0670); integers from 100 on."""
    if x >= 100:
        return '%.0f' % x
    s = '%#.3g' % x
    return s[:-1] if s.endswith('.') else s


def seconds(x):
    return sig3(x)


def wall(case, extra):
    """Median wall time of a case, or the minimum over its runs and those of a repeat report."""
    if extra is case:
        return case['wall_median_s']
    return min(run['wall_s'] for run in case['runs'] + extra['runs'])


def check_cell(case):
    res = case['check']['result']
    nodes = len(res.get('checked_nodes') or [])
    weights = len(res.get('checked_weights') or [])
    # compact codes, explained in the caption: n+w nodes and weights checked, sym = alpha = beta (positive nodes
    # printed, moments over the reflected rule), M = moment inclusions, A = also Arb's Gauss-Legendre routine,
    # int. = each printed interval contains a zero
    if res.get('node_index_proofs'):
        text = ('%d ' % nodes if case['mode'] == 'all' else '') + ('n+w' if weights else 'n')
        if case['mode'] == 'all' and case['alpha'] == case['beta']:
            text += ' sym'
    else:
        text = ('%d ' % nodes if case['mode'] == 'all' else '') + 'int.'
    if res.get('moment_checks'):
        text += ' M'
    if res.get('legendre_arb_checks'):
        text += ' A'
    return text


def native(out, paths):
    cases, times = [], {}
    for path in paths:
        if path.startswith('times='):
            for c in json.load(open(path[len('times='):], encoding='utf-8'))['cases']:
                times[c['id']] = c
        else:
            cases += json.load(open(path, encoding='utf-8'))['cases']
    order = [g for g, _ in GROUPS]
    cases.sort(key=lambda c: order.index(c['group']))
    rows = []
    for gid, title in GROUPS:
        group = [c for c in cases if c['group'] == gid]
        if not group:
            continue
        rows.append(r'\multicolumn{11}{@{}l}{\emph{%s}}\\' % title)
        for c in group:
            s = c['output']['summary']
            weights_printed = c['weights'] and s.get('weights')
            tc = times.get(c['id'], c)
            if tc is not c and (tc['status'] != c['status'] or not tc['expected_ok']):
                raise SystemExit('times= report disagrees with the checked run for ' + c['id'])
            mark = r'$^\dagger$' if tc is not c else ''
            cells = [power10(c['n']), param(c['alpha']), param(c['beta']), str(c['digits']),
                     'all' if c['mode'] == 'all' else index_k(c['k']), STATUS[c['status']],
                     sci(s.get('max_radius')), sci(s.get('max_weight_relradius')) if weights_printed else '--',
                     seconds(wall(c, tc)) + mark, '%.1f' % (max(c['peak_memory_max_bytes'], tc['peak_memory_max_bytes'])
                                                           / 2 ** 20), check_cell(c)]
            rows.append(' & '.join(cells) + r'\\')
    head = [r'% generated by reproducibility/paper_tables.py from ' + ', '.join(p.replace('\\', '/') for p in paths),
            r'\begin{tabular}{@{}rllrlllllrl@{}}', r'\toprule',
            r'$n$ & $\alpha$ & $\beta$ & $d$ & mode & status & node radius & wt.\ rel.\ radius & time (s)'
            r' & MiB & check\\', r'\midrule']
    open(out, 'w', encoding='utf-8').write('\n'.join(head + rows + [r'\bottomrule', r'\end{tabular}']) + '\n')
    return len(cases)


def duration(s):
    return sig3(s)


def faster(ratio):
    """ratio = JacobiRoots time / alternative compute time."""
    x = ratio if ratio >= 1 else 1 / ratio
    two = ('%#.2g' % x).rstrip('.')
    text = '{:,.0f}'.format(x) if x >= 100 else ('%.0f' % x if x >= 10 else two)
    return ('Arb ' if ratio >= 1 else 'JR ') + text


def delivery(case, baseline):
    """Primary timing boundary: the time to deliver the certified, correctly rounded output, without process start-up.

    JacobiRoots: median wall time of the whole process minus the median of its trivial run (-n 2 -d 1 -w -q), i.e. the
    work of parsing, normalization, certification, rounding and printing. Alternative: its library calls over all
    precision attempts plus its exact rounding decisions, i.e. the same deliverable without interpreter start-up and
    imports. Returns (JacobiRoots seconds or None if start-up dominated, alternative seconds).
    """
    m = case['medians']
    jr = m['jr_wall'] - baseline
    alt = m['alt_compute'] + (m.get('alt_exact_checks') or 0.0)
    return (jr if m['jr_wall'] >= 2 * baseline else None), alt


def compare(out, paths):
    cases = []
    for path in paths:
        report = json.load(open(path, encoding='utf-8'))
        base = report['baselines']['jacobiroots_trivial']['median']
        cases += [(c, base) for c in report['cases']]
    order = {'L': 0, 'G': 1, 'S': 2}
    cases.sort(key=lambda cb: order[cb[0]['case']['route']])
    rows = []
    for c, base in cases:
        cs, m = c['case'], c['medians']
        k = cs.get('k')
        jr_net, alt_net = delivery(c, base)
        if not (c['passed'] and c['crosscheck'].get('passed', True)):
            raise SystemExit('comparison case %s did not pass its digit-for-digit cross-check' % c['id'])
        cells = [cs['route'], '$%s$' % cs['a'], '$%s$' % cs['b'], power10(cs['n']),
                 'all' if k in (None, 'all') else index_k(int(k)), str(cs['d']),
                 duration(jr_net) if jr_net is not None else 's.d.', duration(alt_net),
                 faster(jr_net / alt_net) if jr_net is not None else '--',
                 duration(m['jr_wall']), duration(m['alt_wall']), faster(m['jr_wall'] / m['alt_wall'])]
        rows.append(' & '.join(cells) + r'\\')
    head = [r'% generated by reproducibility/paper_tables.py from ' + ', '.join(p.replace('\\', '/') for p in paths),
            r'% primary: delivery time without process start-up (JacobiRoots wall minus its trivial run; alternative',
            r'% library calls plus exact rounding decisions); secondary: whole processes. s.d. = start-up dominated.',
            r'\begin{tabular}{@{}lllrlrrrlrrl@{}}', r'\toprule',
            r' & & & & & & \multicolumn{3}{c}{delivery without start-up, s (primary)} & '
            r'\multicolumn{3}{c}{whole processes, s}\\',
            r'\cmidrule(lr){7-9}\cmidrule(lr){10-12}',
            r'route & $\alpha$ & $\beta$ & $n$ & nodes & $d$ & \JR{} & alternative & faster'
            r' & \JR{} & alternative & faster\\', r'\midrule']
    open(out, 'w', encoding='utf-8').write('\n'.join(head + rows + [r'\bottomrule', r'\end{tabular}']) + '\n')
    return len(cases)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) < 3 or argv[0] not in ('native', 'compare'):
        print(__doc__)
        return 2
    count = (native if argv[0] == 'native' else compare)(argv[1], argv[2:])
    print('%d rows written to %s' % (count, argv[1]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
