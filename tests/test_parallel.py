"""Parallel all-roots computation (-j): the same bytes for every worker count and backend, and the failure paths.

The test-only variable JACOBI_PARALLEL=serial|thread|process forces a backend and ignores the size threshold (see
docs/verification.md).  The thread backend needs an MPFR built thread-safe: with CLion's bundled MPFR those tests are
skipped; JACOBI_EXE=cmake-build-ts/JacobiRoots.exe selects the thread-safe build.  Every determinism case is run at
-j 1 (serial by definition) and at -j 2, 3 and 16 under the forced backend; stdout (timings normalized), stderr, the
exit code and the -o file must be identical.  JACOBI_PARALLEL_REPS=<r> repeats the forced-backend runs r times and
JACOBI_PARALLEL_CONCURRENCY=<c> runs c of them at once: an oversubscribed machine shows the data races that an idle one
hides (the thread stress run of docs/verification.md uses 20 and 4).  JACOBI_PARALLEL_MAX_J=1 adds the 1024-worker case
to test_max_j_starts_1024_workers (about 1,025 processes and 5 GB for 6 s); JACOBI_PARALLEL_NO_JOB=1, set by one lifetime
test, leaves the workers untied from the main process's lifetime.

BUILD_TESTING also builds two private probes: one executes this source's real threads/CLI and isolates Linux parent
death, the other independently asks the same C++ runtime for hardware_concurrency. CTest supplies their exact paths;
direct unittest uses helpers beside JACOBI_EXE (or JACOBI_PARALLEL_PROBE/JACOBI_HARDWARE_PROBE).
"""
import concurrent.futures
import functools
import os
import pathlib
import subprocess
import sys
import threading
import time
import unittest

from tests.harness import exe, normalize, run
from tests.make_golden import CASES, UNPROVEN_INDEX_CASES, WEIGHT_CASES, GOLDEN, record

# (name, arguments, with the -o file): the spec's varied set, on top of every golden command
VARIED = [
    ('general_odd_n', ['-n', '7', '-a', '1/2', '-b', '-1/3', '-d', '40'], True),
    ('general_even_n', ['-n', '8', '-a', '1/2', '-b', '-1/3', '-d', '40'], False),
    ('alpha_near_minus_one', ['-n', '40', '-a', '-999/1000', '-b', '-1/2', '-d', '30'], False),
    ('large_alpha', ['-n', '30', '-a', '200', '-b', '3', '-d', '20'], True),
    ('symmetric_many', ['-n', '120', '-a', '3/2', '-d', '50'], False),
    # P_2 with the exact zero 1/20 (tests.verify_adversarial.tie_parameters(1)): a rounding tie at d = 1 in all-roots
    # mode with two tasks (alpha != beta); root[0] prints 0.1
    ('tie_general_d1', ['-n', '2', '-a', '13/14', '-b', '-35/38', '-d', '1'], False),
    ('fixed_B_uncertified_general', ['-n', '20', '-a', '1', '-b', '2', '-d', '50', '-B', '20'], False),
    ('fixed_B_not_proven', ['-n', '13', '-a', '-1/2', '-d', '5', '-B', '1', '-w'], False),
    ('weights_middle_node', ['-n', '9', '-a', '3/2', '-d', '12', '-w'], True),
    ('weights_deficit_tier', ['-n', '100', '-a', '-999999/1000000', '-b', '0', '-d', '40', '-w'], False),
    ('weights_ladder', ['-n', '3', '-a', '82994019698360706364440853431438851521215197/250000000000000000000000000000000000000000000',
                        '-b', '0', '-d', '3', '-w'], True),
    ('weights_endpoint_step', ['-n', '3', '-a', '-0.' + '9' * 700, '-b', '0', '-d', '10', '-w'], False),
    ('weights_beta_endpoint_edge', ['-n', '9', '-a', '1/2', '-b', '-0.' + '9' * 56, '-d', '40', '-w'], True),
    ('weights_symmetric_refinement_steps', ['-n', '319', '-a', '-0.99999999', '-d', '16', '-w'], True),
    ('weights_fixed_B_general', ['-n', '50', '-a', '1/2', '-b', '-1/3', '-d', '30', '-B', '140', '-w'], False),
]
DETERMINISM = ([(name, args, name == 'legendre_n10_d30') for name, args in CASES]
               + [(name, args, False) for name, args in UNPROVEN_INDEX_CASES]
               + [(name, args, with_file) for name, args, with_file in WEIGHT_CASES]
               + VARIED)
GOLDEN_NAMES = {name for name, _ in CASES + UNPROVEN_INDEX_CASES} | {name for name, _, _ in WEIGHT_CASES}
# Independently captured from the base executable without -j.  Each varied -j 1 reference must retain its expected
# exit code, a case-specific summary, and a real root or weight line before comparisons to parallel runs are meaningful.
VARIED_EXPECTATIONS = {
    'general_odd_n': (0, 'n=7 a=1/2 b=-1/3 digits=40', 'root[0] = 0.9154589385476810351879202711096386425577'),
    'general_even_n': (0, 'n=8 a=1/2 b=-1/3 digits=40', 'root[0] = 0.9337936300264164634574726750011340627851'),
    'alpha_near_minus_one': (0, 'n=40 a=-999/1000 b=-1/2 digits=30', 'root[0] = 0.999998733576671221931419747688'),
    'large_alpha': (0, 'n=30 a=200 b=3 digits=20', 'root[0] = -0.24277961755926348292'),
    'symmetric_many': (0, 'n=120 a=3/2 digits=50', 'root[0] = 0.99932177672374519204147815303172314365812223104712'),
    'tie_general_d1': (0, 'n=2 a=13/14 b=-35/38 digits=1', 'root[0] = 0.1'),
    'fixed_B_uncertified_general': (1, 'n=20 a=1 b=2 digits=50', 'root[0] = 0.98483943939208984375000000000000000000000000000000'),
    'fixed_B_not_proven': (1, 'n=13 a=-1/2 digits=5', 'root[0] = 0.50000'),
    'weights_middle_node': (0, 'n=9 a=3/2 digits=12', 'weight[0] = 7.56360636351e-03'),
    'weights_deficit_tier': (0, 'n=100 a=-999999/1000000 b=0 digits=40', 'weight[0] = 9.999918283768763752697445851703997506883e+05'),
    'weights_ladder': (0, 'n=3 a=82994019698360706364440853431438851521215197/250000000000000000000000000000000000000000000 b=0 digits=3', 'weight[0] = 4.01e-01'),
    'weights_endpoint_step': (0, 'digits=10 bits=3590 B=3654 roots=3', 'weight[0] = 1.000000000e+700'),
    # n=9 has independently known precision/step bounds; n=319 was captured from the untouched b385d205 binary.
    'weights_beta_endpoint_edge': (0, 'digits=40 bits=429 B=493 roots=9 max_newton_steps=5',
                                   'weight[8] = 1.414213562373095048801688724209698078570e+56'),
    'weights_symmetric_refinement_steps': (0, 'digits=16 bits=168 B=232 roots=160 max_newton_steps=4',
                                          'weight[0] = 4.999999510231381e+07'),
    'weights_fixed_B_general': (0, 'n=50 a=1/2 b=-1/3 digits=30', 'weight[0] = 1.34384968744291151554650505947e-04'),
}
PROCESS = {'JACOBI_PARALLEL': 'process'}
THREAD = {'JACOBI_PARALLEL': 'thread'}
NOT_THREAD_SAFE = 'JACOBI_PARALLEL=thread: the linked MPFR is not thread-safe'
REPS = int(os.environ.get('JACOBI_PARALLEL_REPS', '1'))
CONCURRENCY = int(os.environ.get('JACOBI_PARALLEL_CONCURRENCY', '1'))


def fixture(name, variable):
    """CTest supplies exact paths; direct unittest runs use helpers beside the selected executable."""
    suffix = '.exe' if os.name == 'nt' else ''
    path = pathlib.Path(os.environ.get(variable, str(pathlib.Path(exe()).with_name(name + suffix))))
    if not path.is_file():
        raise AssertionError('%s not found: build with BUILD_TESTING=ON or set %s' % (path, variable))
    return str(path.resolve())


@functools.lru_cache(maxsize=None)
def default_jobs():
    """An independent executable asks the same C++ runtime, without including JacobiRoots' default expression."""
    result = subprocess.run([fixture('jacobi_hardware_probe', 'JACOBI_HARDWARE_PROBE')], capture_output=True,
                            text=True, timeout=10, check=True)
    assert result.stderr == '', result.stderr
    hardware = int(result.stdout.strip())
    assert hardware >= 0, hardware
    return min(max(1, hardware), 1024)


@functools.lru_cache(maxsize=None)
def thread_safe():
    """Does the executable's MPFR allow the thread backend?  (The forced-thread run checks mpfr_buildopt_tls_p().)"""
    rc, _, se = run('-n', '4', '-j', '2', env=THREAD)
    if rc == 2:
        assert NOT_THREAD_SAFE in se, se
        return False
    assert rc == 0, se
    return True


class Determinism(unittest.TestCase):
    def check(self, env, cases=DETERMINISM):
        """Every case at -j 2, 3 and 16 under env (REPS times, CONCURRENCY runs at once) equals its -j 1 record."""
        reference = {name: record('parallel', args + ['-j', '1'], with_file, env=env) for name, args, with_file in cases}
        for name in GOLDEN_NAMES & reference.keys():
            with self.subTest(reference=name):
                self.assertEqual(reference[name], (GOLDEN / (name + '.txt')).read_text(encoding='utf-8'))
        for name, expected in VARIED_EXPECTATIONS.items():
            if name not in reference:
                continue
            with self.subTest(reference=name):
                self.assertTrue(reference[name].startswith('rc=%d\n' % expected[0]), reference[name][:300])
                self.assertIn(expected[1], reference[name])
                self.assertIn(expected[2], reference[name])
        runs = [(name, args, with_file, j, rep) for rep in range(REPS) for name, args, with_file in cases for j in (2, 3, 16)]
        with concurrent.futures.ThreadPoolExecutor(max_workers=CONCURRENCY) as pool:
            texts = list(pool.map(lambda r: record('parallel', r[1] + ['-j', str(r[3])], r[2], env=env), runs))
        for (name, _, _, j, rep), text in zip(runs, texts):
            with self.subTest(case=name, j=j, rep=rep):
                self.assertEqual(text, reference[name])

    def test_process_backend(self):
        self.check(PROCESS)

    def test_thread_backend(self):
        if not thread_safe():
            self.skipTest('the executable is linked with an MPFR that is not thread-safe (set JACOBI_EXE to cmake-build-ts)')
        self.check(THREAD)

    def test_weight_refinement_edges_are_anchored(self):
        cases = [case for case in VARIED if case[0] in ('weights_beta_endpoint_edge', 'weights_symmetric_refinement_steps')]
        for env in ([PROCESS, THREAD] if thread_safe() else [PROCESS]):
            with self.subTest(backend=env):
                self.check(env, cases)

    def test_default_j_above_the_threshold_is_the_serial_output(self):
        # no override: these runs are well above both PAR_MIN_WORK_* constants (cnt n T = 3.6e8 and 1.9e8 against 3e7 and
        # 5e5), so the default -j takes the backend the build allows; the output must equal -j 1 (the goldens pin -j 1).
        # The independent same-runtime probe sets the expectation for the default. The process failure hook checks
        # the executable against that expectation, including hardware_concurrency 0 or 1. Explicit -j 2 separately
        # proves backend selection above the threshold even on a machine whose default stays serial.
        rc, so, se = run('-n', '4', '-q', env={**PROCESS, 'JACOBI_WORKER_FAIL_AT': '0'})
        default_parallel = default_jobs() > 1
        self.assertEqual(rc, 2 if default_parallel else 0)
        if default_parallel:
            self.assertEqual((so, se), ('', 'parallel worker failed\n'))
        else:
            self.assertEqual(se, '')
            self.assertIn('roots=2 ', so)
            self.assertIn('COMPLETE_ENCLOSURE', so)
        for name, args, with_file in [('general_n1000_d100', ['-n', '1000', '-a', '1/2', '-b', '-1/3', '-d', '100'], False),
                                      ('legendre_n1000_d100_w', ['-n', '1000', '-d', '100', '-w'], True)]:
            with self.subTest(case=name):
                serial = record('parallel', args + ['-j', '1'], with_file)
                self.assertEqual(record('parallel', args, with_file), serial)
                for jobs in ((), ('-j', '2')):
                    with self.subTest(j=jobs):
                        rc, so, se = run(*args, *jobs, '-q', env={'JACOBI_WORKER_FAIL_AT': '0'})
                        if thread_safe() or (not jobs and not default_parallel):
                            self.assertEqual((rc, se), (0, ''))
                        else:
                            self.assertEqual((rc, so, se), (2, '', 'parallel worker failed\n'))

    def test_default_j_below_the_threshold_is_serial(self):
        # a small run (cnt n T = 6.6e3) stays serial at the default -j: a worker failure request changes nothing
        expected = (GOLDEN / 'legendre_n10_d30.txt').read_text(encoding='utf-8')
        self.assertEqual(record('legendre_n10_d30', ['-n', '10', '-d', '30'], True, env={'JACOBI_WORKER_FAIL_AT': '0'}), expected)


class Engagement(unittest.TestCase):
    """Observe real worker threads and an independent default, rather than inferring them from equal numerics."""

    def probe(self, *args, env=None):
        return subprocess.run([fixture('jacobi_parallel_probe', 'JACOBI_PARALLEL_PROBE'), *args], capture_output=True,
                              text=True, encoding='utf-8', timeout=30, env={**os.environ, **(env or {})})

    def test_run_threads_has_concurrent_distinct_workers(self):
        if not thread_safe():
            self.skipTest('run_threads needs thread-safe MPFR, including its per-thread cache cleanup')
        result = self.probe('--rendezvous')
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, 'concurrent_workers=3\n', ''))

    def check_cli_threads(self, args, env, parallel):
        result = self.probe('--cli', *args, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stderr.splitlines()
        self.assertEqual(len(lines), 1, result.stderr)
        self.assertTrue(lines[0].startswith('observed_worker_threads='), result.stderr)
        workers = int(lines[0].partition('=')[2])
        if parallel:
            self.assertGreaterEqual(workers, 2, 'the actual CLI did not execute worker threads')
        else:
            self.assertEqual(workers, 0)
        self.assertIn('COMPLETE_ENCLOSURE', result.stdout)
        rc, stdout, stderr = run(*args, env=env)
        self.assertEqual((result.returncode, normalize(result.stdout), '\n'.join(lines[:-1])),
                         (rc, normalize(stdout), stderr))

    def test_automatic_tls_selection_executes_threads(self):
        if not thread_safe():
            self.skipTest('automatic threads require an MPFR build with TLS')
        # Far above the thread threshold. This observes engagement, not elapsed time or speedup.
        args = ['-n', '128', '-d', '30', '-q']
        self.check_cli_threads(args + ['-j', '1'], {'JACOBI_PARALLEL': ''}, False)
        self.check_cli_threads(args + ['-j', '2'], {'JACOBI_PARALLEL': ''}, True)
        self.check_cli_threads(args, {'JACOBI_PARALLEL': ''}, default_jobs() > 1)

    def test_forced_thread_cli_executes_threads(self):
        if not thread_safe():
            self.skipTest('forced threads require an MPFR build with TLS')
        # Below both thresholds: the forced CLI backend must still execute its workers.
        self.check_cli_threads(['-n', '4', '-d', '10', '-j', '2', '-q'], THREAD, True)

    def test_default_jobs_matches_independent_runtime_probe(self):
        result = run('-n', '4', '-q', env={**PROCESS, 'JACOBI_WORKER_FAIL_AT': '0'})
        if default_jobs() > 1:
            self.assertEqual(result, (2, '', 'parallel worker failed\n'))
        else:
            self.assertEqual((result[0], result[2]), (0, ''))
            self.assertIn('roots=2 ', result[1])
            self.assertIn('COMPLETE_ENCLOSURE', result[1])


class Failures(unittest.TestCase):
    def test_worker_failure_exits_2(self):
        # the worker exits 3 at task 0 (the first candidate) and at task 7 (inside the weight pass of n = 6: ids 0-2
        # candidates, 3-5 certificates, 6-8 weights); the main process reports it and exits 2
        for fail_at, args in [('0', ['-n', '6', '-d', '10', '-j', '2']), ('7', ['-n', '6', '-d', '10', '-w', '-j', '2'])]:
            with self.subTest(fail_at=fail_at):
                rc, so, se = run(*args, env={**PROCESS, 'JACOBI_WORKER_FAIL_AT': fail_at})
                self.assertEqual((rc, so, se), (2, '', 'parallel worker failed\n'))

    def test_invalid_j(self):
        for bad in ('0', '1025', 'x', ''):
            with self.subTest(j=bad):
                rc, so, se = run('-n', '6', '-j', bad)
                self.assertEqual((rc, so, se), (2, '', "-j expects an integer in [1, 1024], got '%s'\n" % bad))
        rc, _, se = run('-n', '6', '-j')
        self.assertEqual(rc, 2)
        self.assertIn('usage:', se)

    def test_max_j_starts_1024_workers(self):
        # worker counts beyond the 254 that the first revision's FILE* pipes allowed (the CRT's 512 streams), one task
        # per worker (alpha = beta: n/2 positive zeros), the same output as -j 1.  Always: 300 workers (301 processes
        # and about 1.5 GB of working set for 2 s on the 2026-10-07 machine); with JACOBI_PARALLEL_MAX_J=1 (Task 7's
        # final verification sets it) also the documented maximum, 1024 workers with 1024 tasks (1,025 processes and
        # about 5 GB for the 6 s of start-up)
        cases = [('600', '300')] + ([('2048', '1024')] if os.environ.get('JACOBI_PARALLEL_MAX_J') == '1' else [])
        for n, j in cases:
            with self.subTest(j=j):
                args = ['-n', n, '-d', '10', '-q']
                expected = record('parallel', args + ['-j', '1'], False, env=PROCESS)
                self.assertTrue(expected.startswith('rc=0\n'), expected)
                self.assertIn('n=%s ' % n, expected)
                self.assertIn('roots=%s ' % str(int(n) // 2), expected)
                parallel = record('parallel', args + ['-j', j], False, env=PROCESS)
                self.assertTrue(parallel.startswith('rc=0\n'), parallel)
                self.assertIn('n=%s ' % n, parallel)
                self.assertIn('roots=%s ' % str(int(n) // 2), parallel)
                self.assertEqual(parallel, expected)

    def test_j_with_k_is_accepted_and_serial(self):
        expected = (GOLDEN / 'a5_n12_d30_k4.txt').read_text(encoding='utf-8')
        for env in (None, PROCESS):
            with self.subTest(env=env):
                self.assertEqual(record('a5_n12_d30_k4', ['-n', '12', '-a', '5', '-d', '30', '-k', '4', '-j', '3'], False, env=env), expected)

    def test_invalid_override(self):
        rc, so, se = run('-n', '6', env={'JACOBI_PARALLEL': 'bogus'})
        self.assertEqual((rc, so, se), (2, '', "JACOBI_PARALLEL must be serial, thread or process, got 'bogus'\n"))

    def test_thread_override_reports_the_build(self):
        rc, so, se = run('-n', '4', '-j', '2', env=THREAD)
        if thread_safe():
            self.assertEqual((rc, se), (0, ''))
        else:
            self.assertEqual((rc, so, se), (2, '', NOT_THREAD_SAFE + '\n'))

    def test_serial_override_matches_golden(self):
        expected = (GOLDEN / 'legendre_n10_d30.txt').read_text(encoding='utf-8')
        self.assertEqual(record('legendre_n10_d30', ['-n', '10', '-d', '30'], True, env={'JACOBI_PARALLEL': 'serial'}), expected)


class ProcessLifetime(unittest.TestCase):
    """Workers are tied to the main process. Windows restricts inherited handles to protocol stdin/stdout and stderr;
    POSIX marks the pool's parent pipe ends FD_CLOEXEC; unrelated inherited descriptors without that flag may pass.
    """

    @unittest.skipUnless(sys.platform.startswith('linux'), 'PR_SET_PDEATHSIG and child subreaping are Linux-specific')
    def test_stopped_worker_dies_by_pdeathsig_when_parent_is_killed(self):
        # The fixture first gets a real worker response, then the spawning parent confirms SIGSTOP with waitpid.
        # No task can run a parent check; the supervisor retains stdin. Killing the parent must kill the stopped
        # worker with SIGKILL and close its output. A subreaper owns and reaps both processes, also on failures.
        result = subprocess.run([fixture('jacobi_parallel_probe', 'JACOBI_PARALLEL_PROBE'), '--pdeathsig', exe()],
                                capture_output=True, text=True, timeout=20,
                                env={**os.environ, 'JACOBI_PARALLEL_NO_JOB': '', 'JACOBI_WORKER_FAIL_AT': ''})
        self.assertEqual((result.returncode, result.stdout, result.stderr),
                         (0, 'worker_ready=1 stopped=1 signal=9 eof=1 reaped=2\n', ''))

    def test_killed_main_process_takes_its_workers_along(self):
        # a run whose first batch (the candidates of n = 3000 at 3354 bits) keeps every worker busy for many seconds is
        # killed after 1.5 s.  The workers inherit the main process's stderr (by design: their own messages go there),
        # so stderr ends when the last worker is gone: at once (Windows: the job object; Linux: PR_SET_PDEATHSIG; other
        # POSIX: at the next task), not minutes later at the end of the batch.  Whether the workers also hold the main
        # process's stdout cannot be seen here, since they die with it: the next test looks at that
        args = [exe(), '-n', '3000', '-a', '1/2', '-b', '-1/3', '-d', '1000', '-j', '4']
        proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={**os.environ, **PROCESS})
        try:
            time.sleep(1.5)
            proc.kill()
            begin = time.perf_counter()
            out, err = proc.communicate(timeout=120)
            elapsed = time.perf_counter() - begin
        except subprocess.TimeoutExpired:
            proc.kill()
            self.fail('the workers outlived the killed main process by more than 120 s')
        self.assertEqual((out, err), (b'', b''))
        self.assertLess(elapsed, 3.0)

    def test_untied_workers_hold_only_stderr_of_the_main_process(self):
        # JACOBI_PARALLEL_NO_JOB=1 (test-only) leaves the workers untied from the main process's lifetime (Windows: no
        # job object; Linux: no PR_SET_PDEATHSIG; other POSIX: no parent check), so when the main process is killed
        # 0.2 s into the run they live on until their batch ends on its own (the candidates of n = 3000 at 365 bits:
        # about a second at -j 4 on the idle 2026-10-07 machine, 2.5 s under load), and what they hold of the main
        # process's handles shows in the two pipes: stdout reaches EOF with the main process (within 0.5 s of the kill:
        # no worker holds it, by PROC_THREAD_ATTRIBUTE_HANDLE_LIST on Windows, FD_CLOEXEC elsewhere), stderr only when
        # the last worker is gone.  With the tie in place the two pipes end together whether or not the workers hold
        # stdout (a mutant without the handle list passes the test above and fails this one)
        args = [exe(), '-n', '3000', '-a', '1/2', '-b', '-1/3', '-d', '100', '-j', '4']
        proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                env={**os.environ, **PROCESS, 'JACOBI_PARALLEL_NO_JOB': '1'})
        time.sleep(0.2)
        proc.kill()
        begin = time.perf_counter(); ends = {}

        def drain(name):
            ends[name] = (getattr(proc, name).read(), time.perf_counter() - begin)   # (content, seconds after the kill)
        readers = [threading.Thread(target=drain, args=(name,), daemon=True) for name in ('stdout', 'stderr')]
        for reader in readers:
            reader.start()
        for reader, limit in zip(readers, (5, 60)):
            reader.join(limit)
        proc.wait()
        for name in ends:                              # a pipe still being read (the failure below) stays open
            getattr(proc, name).close()
        self.assertEqual(sorted(ends), ['stderr', 'stdout'], 'a pipe did not reach EOF: the untied workers outlived the main process by over 60 s')
        self.assertEqual((ends['stdout'][0], ends['stderr'][0]), (b'', b''))
        self.assertLess(ends['stdout'][1], 0.5)        # no worker holds the main process's stdout
        self.assertGreater(ends['stderr'][1], 0.5)     # the workers, still at their batch, hold its stderr

    def test_closed_stdout_behaves_as_in_a_serial_run(self):
        # the reader of stdout goes away before anything is printed: the same exit code and stderr with and without
        # the process backend (POSIX: the pool ignores SIGPIPE only while it exists and ends before the output stage,
        # so a serial run's death by SIGPIPE stays; Windows: 'error writing standard output', exit 2, in both)
        results = []
        for env in ({'JACOBI_PARALLEL': 'serial'}, PROCESS):
            with subprocess.Popen([exe(), '-n', '100', '-d', '30', '-j', '2'], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  env={**os.environ, **env}) as proc:
                proc.stdout.close()
                err = proc.stderr.read()
            results.append((proc.returncode, err))
        self.assertEqual(results[0], results[1])

    @unittest.skipIf(os.name == 'nt', 'POSIX file descriptors; Windows broken-pipe behavior is tested separately')
    def test_initially_closed_standard_descriptors_preserve_serial_behavior(self):
        # Close the actual descriptor before exec, rather than the reader of an open stdout pipe.  A missing stdout
        # must remain an output error; a missing stdin or stderr must not prevent a valid all-roots computation.
        args = ['-n', '100', '-d', '30']
        rc, baseline, err = run(*args, '-j', '1', env={'JACOBI_PARALLEL': 'serial'})
        self.assertEqual((rc, err), (0, ''))
        self.assertIn('root[0] = ', baseline)
        self.assertIn('roots=50 ', baseline)
        self.assertIn('COMPLETE_ENCLOSURE', baseline)
        for closed in ((0,), (1,), (2,), (0, 1), (0, 2), (1, 2), (0, 1, 2)):
            for j in ('1', '2'):
                def close_descriptors():
                    for fd in closed:
                        os.close(fd)
                with self.subTest(closed=closed, j=j):
                    proc = subprocess.run([exe(), *args, '-j', j], stdin=subprocess.DEVNULL,
                                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, preexec_fn=close_descriptors,
                                          env={**os.environ, **PROCESS}, timeout=120)
                    result = (proc.returncode, normalize(proc.stdout.decode()), proc.stderr.decode())
                    expected = (2, '', '' if 2 in closed else 'error writing standard output\n') if 1 in closed else (0, normalize(baseline), '')
                    self.assertEqual(result, expected)


if __name__ == '__main__':
    unittest.main()
