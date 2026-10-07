# Parallel all-roots computation (`-j`) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add `-j N` to JacobiRoots so that all-roots runs (with and without `-w`) spread the per-zero work over several cores, with every printed value, radius, status, diagnostic and `-o` file byte-identical for any `-j` and any backend; only the time fields may differ.

**Architecture:** The program stays the single file `main.cpp`. A new section "parallel all-roots computation (-j)" defines two pure task functions (a root task: candidate, or refine at P, then certify with B bits; a weight task: `weight_product` at one position) and a `Parallel` front with three backends behind one interface: serial (today's loops, in index order), `std::thread` workers (when the linked MPFR is thread-safe, `mpfr_buildopt_tls_p()`), and worker processes (this executable started with the hidden argument `--worker`, exchanging exact values over pipes in a line protocol). `run()` routes each all-roots region (candidates, certificates, refinement rounds, weight passes, `-w` raises) through `Parallel`; every decision (`assess()`, refinement, `-w` setup, output) stays sequential in the main process. `-k` mode is untouched.

**Tech Stack:** C++20 (`<thread>`, `<atomic>`, `<mutex>`), GMP 6.3 / MPFR 4.2.2 (CLion's bundled MinGW; a thread-safe MPFR built from source for the thread tests), Win32 (`CreateProcessW` with a handle list, anonymous pipes, a job object) and POSIX (`posix_spawn`, pipes), CMake + Ninja, Python 3 `unittest` (standard library only).

**Spec:** `docs/superpowers/specs/2026-10-07-parallel-roots-design.md`. Read it completely before Task 1; it is authoritative on behaviour. This plan fixes the protocol syntax and the threshold constants that the spec left to the plan.

**Revision:** this is the third revision of the plan. The first was reviewed by assembling its code and running it; every confirmed finding and the cheap Minor ones were addressed in the second, whose review found four more points (a lifetime test that could not see the handle list, two wrong expectations, a wrong MPFR recipe), addressed here (Appendix B lists both rounds with the place of each fix). The code blocks below were assembled from this text, built against both MPFRs and run through every test in this plan on 2026-10-07 before the plan was written down.

---

## Conventions

- **Worktree.** All work happens in `C:\Users\rezoc\CLionProjects\JacobiRoots-parallel` (branch `parallel-roots`, created from `master` in Task 0; `master` carries the spec and this plan). Never touch `C:\Users\rezoc\CLionProjects\JacobiRoots` itself; never push. Commit at the end of every task (checkpoints are welcome in between).
- **Shell.** Git Bash. Run every command from the worktree root. The compiler, CMake and Ninja are not on `PATH`; every build step starts with:

  ```bash
  export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/ninja/win/x64:$PATH"
  ```

- **Builds.** `cmake-build-release` (already configured: Release, Ninja, `-O3 -DNDEBUG`, `CMAKE_HOME_DIRECTORY` = this worktree; the harness finds it first). Task 3 adds `cmake-build-ts`, linked against the thread-safe MPFR; select it with `JACOBI_EXE=cmake-build-ts/JacobiRoots.exe` (Task 1 makes the harness turn that relative path into an absolute one; before Task 1 a relative `JACOBI_EXE` makes every test error on Windows).
- **Tests.** `python -m unittest discover -s tests -t .` (Python 3.14 is on `PATH`). Before this plan: 91 tests, OK, 1 skipped (`ArbComparison`). Goldens in `tests/golden` pin every output without `-j`: never regenerate them.
- **Editing.** Use the Edit and Write tools only. Every "find" text in this plan is unique in its file. Never edit through shell heredocs: Git Bash mangles backslashes.
- **Style.** Dense single-file style, GMP/MPFR C API with explicit init/clear, comments in the existing voice. Python tests use the standard library only.
- **Environment variables in tests.** `JACOBI_PARALLEL=serial|thread|process`, `JACOBI_WORKER_FAIL_AT=<id>`, `JACOBI_PARALLEL_NO_JOB=1` (the workers untied from the main process's lifetime), `JACOBI_PARALLEL_REPS=<r>`, `JACOBI_PARALLEL_CONCURRENCY=<c>` and `JACOBI_PARALLEL_MAX_J=1` (the 1024-worker case) are test-only; they are documented in `docs/verification.md`, not in the usage text.
- **Commits.** End every commit message with this trailer line (a `-m` of its own):

  ```
  Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
  ```

- **Thread-safe MPFR.** It exists: `C:\Users\rezoc\AppData\Local\Temp\jr-mpfr-ts\install\lib\libmpfr.a` (1,042,288 bytes, 257 objects, 2026-10-07 13:24) and `install\include\mpfr.h`, MPFR 4.2.2 built `--enable-thread-safe --disable-shared` with CLion's MinGW gcc; `mpfr_buildopt_tls_p()` returns 1 and its globals (`__gmpfr_flags`, the exponent range, the constant caches) are emulated-TLS symbols. (`build\make.log` still ends in the first attempt's `Error 1`/`Error 2`; the objects were compiled directly afterwards.) Task 3 links `cmake-build-ts` against it, so the thread backend is exercised right after it is written, before the process backend. Appendix A has the build recipe for a machine where the library is missing.
- **Where this plan refines the spec.** (1) Workers are started one after the other (`CreateProcessW`/`posix_spawn` are synchronous), about 6–17 ms each on this machine, not "concurrently" as the spec's cost list says; the threshold calibration absorbs this for the default `-j`, and `-j 1024` pays about 6 s of start-up. (2) The worker pool ends before the output stage, not "at the end of the run": nothing in the output depends on it, the workers' memory is released earlier, and on POSIX the `SIGPIPE` disposition is back to the serial one before the first byte is printed. (3) Workers are tied to the main process's lifetime (a Windows job object, `PR_SET_PDEATHSIG` on Linux, a parent check between tasks elsewhere) and inherit only their three standard handles; the spec did not say what happens when the main process dies.

## File structure

| File | Change | Responsibility |
|---|---|---|
| `main.cpp` | modify | header comment and usage; `parse_long`/`get_long`; `out_of_memory` with the `thread_local` flag; new section "parallel all-roots computation (-j)": `Problem`, `wide_exponent_range`, `root_task`, `WeightCtx`, `weight_task`, `run_threads`, the protocol encoders/decoders (`hex_z`, `hex_q`, `enc_f`, `Fields`, `read_line`), `workers_untied`, `worker_main`, `ProcPool` (with `Pipe`), `Parallel`; `run()` routes the all-roots regions through `Parallel` and ends the pool before the output; `start()` dispatches `--worker` |
| `CMakeLists.txt` | modify | `find_package(Threads)` and `Threads::Threads` (Task 2); option `JACOBI_MPFR_ROOT` (Task 3) |
| `.gitignore` | modify | `/cmake-build-ts/` |
| `tests/harness.py` | modify | `exe()` returns an absolute path for `JACOBI_EXE`; `run(..., env=None)` |
| `tests/test_harness.py` | modify | the `JACOBI_EXE` expectation becomes the absolute path |
| `tests/make_golden.py` | modify | `record(..., env=None)` |
| `tests/test_cli.py` | modify | the usage line contains `[-j N]` |
| `tests/test_parallel.py` | create | determinism under every backend (with an optional repetition/concurrency stress), the default `-j` above and below the threshold, the failure paths, 300 workers (and `-j 1024` on request), `-j` with `-k`, the override checks, the worker lifetime (tied; and untied, to see which handles the workers hold), a closed stdout |
| `tests/benchmark_parallel.py` | create | threshold calibration (sorted crossover) and the speedup grid (with the thread build's own serial column) |
| `docs/verification.md`, `docs/certified-jacobi-roots.md`, `docs/related-work.md` | modify | documentation and the measurements |
| `docs/verification/2026-10-07-parallel-*.json` | create (generated) | the adversarial reports under both backends |

The protocol and the backend interface are fixed here so that later tasks can be read on their own:

**Backend interface** (`struct Parallel`, Task 2): `roots_region(js, from_candidate, P, B)` runs one root task per index `j` in `js` (`idx[j]` is the root's index l, `roots[j]`/`steps[j]` its slots); `weights_region(ctx, nw, wts, S, edge)` runs the weight tasks `0..nw-1`; `finish()` ends the worker processes (called before the output stage; the destructor does it otherwise). A region with fewer than 2 tasks runs serially whatever the mode.

**Root task** (`root_task`): `from_candidate` → `mpfr_set_prec(x, P)`, `steps = N->candidate(...)`; else if `P > 0` → `mpfr_prec_round(x, P)`, `steps += N->refine(x)`; then if `B > 0` → `certify_root(co, r, B)` (sets `r.c`, `r.rho`, `r.B`).

**Regions in `run()`** (all-roots mode only; `-k` keeps today's code):

| Region | Call | Time field |
|---|---|---|
| Candidates | `roots_region(all, true, T, 0)` | `newton=` |
| Initial certificates | `roots_region(all, false, 0, B)` | `certificate=` |
| Refinement round r | `roots_region(bad, false, Tused, 0)` then `roots_region(bad, false, 0, Bused)` | `newton=`, then `certificate=` |
| `weight_pass(wprec)` | `weights_region(ctx, nw, wts, S, edge)` then `decide_weight` in index order | `certificate=` (the weights stage) |
| `raise()`: each group of equal target precision P | `roots_region(group, false, P, P + 64)` | `certificate=` |

The refinement round's refine-only region (`P > 0`, `B = 0`, an exact x sent) is reached by no known input: a root fails the first assessment only through an overlap or a rounding tie, ties are decided in place by a Sturm count, and the precisions T and B are chosen so that the first certificates separate the zeros (a P₂ with both zeros within 10⁻⁴⁰ of a rounding boundary, constructed for this plan, was still decided without a round). Its pieces are each exercised elsewhere: the x field by the certificate region, the refine step and the `steps` accumulation by `raise()`, the `- -` answer by the candidate region. Say so in the report; do not hunt for a case.

**Worker protocol** (Task 4). Lines end in `\n`; fields are separated by one space; integers in the protocol headers are decimal; exact values are: integers in hex (`mpz_get_str` base 16, with sign), fractions `num/den` in hex (canonical), MPFR numbers `<prec>:<mantissa hex>:<exponent>` from `mpfr_get_z_2exp` (zero: `<prec>:0:0`; specials `<prec>:inf`, `<prec>:-inf`, `<prec>:nan`); `-` stands for an absent value.

```
main -> worker   JACOBI 1 <n> <alpha> <beta> <cheb> <wide>                         once; cheb -1|0|1; wide 0|1 (-w: the widest exponent range)
                 R <from_candidate> <P> <B>  then  <id> <l> <x|->  ...  then  .     a root batch (x absent when from_candidate = 1)
                 W <n> <pd> <pw> <Kl> <Kh> <Lp> <Lm>  then n lines  <zc> <zr>  then  <id> <p>  ...  then  .
worker -> main   <id> <steps> <x> <c|-> <rho|->  ...  then  .                       root results, in the batch's order (c, rho when B > 0)
                 <id> <why> <edge> <S> <wl|-> <wh|->  ...  then  .                   weight results (wl, wh when why = 0)
```

Task ids count every task sent to workers, consecutively from 0 over the whole run (a region of one task stays serial and takes no id); worker w of K gets tasks w, w + K, w + 2K, … of a region and answers them in that order. `JACOBI_WORKER_FAIL_AT=<id>` makes the worker `exit(3)` when it reaches that id.

---

### Task 0: Baseline

**Files:** none changed.

- [ ] **Step 1: Create the worktree and the branch**

```bash
cd /c/Users/rezoc/CLionProjects/JacobiRoots && git worktree add ../JacobiRoots-parallel -b parallel-roots master
cd ../JacobiRoots-parallel && git status --short && git branch --show-current && git log --oneline -2
```

Expected: a clean tree, `parallel-roots`, and the two newest commits of `master`: this plan and `fac8877 Add the design spec for parallel all-roots computation (-j)`. All later commands run from `../JacobiRoots-parallel`.

- [ ] **Step 2: Configure, build and run the suite**

```bash
export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/ninja/win/x64:$PATH"
cmake -S . -B cmake-build-release -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build cmake-build-release && python -m unittest discover -s tests -t . 2>&1 | tail -3
```

Expected: `Ran 91 tests in ...s` and `OK (skipped=1)` (about 20 s).

- [ ] **Step 3: Confirm the thread-safe MPFR**

```bash
ls -la /c/Users/rezoc/AppData/Local/Temp/jr-mpfr-ts/install/lib/libmpfr.a /c/Users/rezoc/AppData/Local/Temp/jr-mpfr-ts/install/include/mpfr.h
```

Expected: both files, `libmpfr.a` 1,042,288 bytes. Task 3 proves it thread-safe through the program itself. If either is missing, build it with Appendix A before Task 3 (if that fails, say so in the report, skip Task 3 Steps 3–7 and the thread columns of Task 5, and leave the thread tests skipped).

---

### Task 1: Test harness `env=`, an absolute `JACOBI_EXE`, and the first failing tests

**Files:**
- Modify: `tests/harness.py`
- Modify: `tests/test_harness.py`
- Modify: `tests/make_golden.py`
- Modify: `tests/test_cli.py`
- Create: `tests/test_parallel.py`

- [ ] **Step 1: `exe()` returns an absolute path; `run()` passes environment variables**

In `tests/harness.py` replace

```python
def exe():
    p = os.environ.get('JACOBI_EXE')
    if p:
        return p
```

with

```python
def exe():
    p = os.environ.get('JACOBI_EXE')
    if p:
        return str(pathlib.Path(p).resolve())   # absolute: subprocess on Windows does not find 'dir/x.exe' without a './'
```

In `tests/harness.py` replace

```python
def run(*args, cwd=None, timeout=1200):
    """Returns (exit code, stdout, stderr); a run longer than timeout seconds raises subprocess.TimeoutExpired."""
    r = subprocess.run([exe(), *map(str, args)], capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=cwd, timeout=timeout)
    return r.returncode, r.stdout, r.stderr
```

with

```python
def run(*args, cwd=None, timeout=1200, env=None):
    """Returns (exit code, stdout, stderr); a run longer than timeout seconds raises subprocess.TimeoutExpired.

    env adds to (or overrides) the inherited environment variables, e.g. {'JACOBI_PARALLEL': 'process'}.
    """
    environment = None if env is None else {**os.environ, **env}
    r = subprocess.run([exe(), *map(str, args)], capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=cwd, timeout=timeout, env=environment)
    return r.returncode, r.stdout, r.stderr
```

- [ ] **Step 2: The harness test expects the absolute path**

In `tests/test_harness.py` replace

```python
    def test_explicit_executable_takes_precedence(self):
        with patch.dict('os.environ', {'JACOBI_EXE': 'chosen-binary'}):
            self.assertEqual(harness.exe(), 'chosen-binary')
```

with

```python
    def test_explicit_executable_takes_precedence(self):
        with patch.dict('os.environ', {'JACOBI_EXE': 'chosen-binary'}):
            self.assertEqual(harness.exe(), str(pathlib.Path('chosen-binary').resolve()))   # made absolute
```

- [ ] **Step 3: Let `record()` pass them on**

In `tests/make_golden.py` replace

```python
def record(name, args, with_file=None):
    """The normalized record of one run; with_file adds the -o file (default: only for legendre_n10_d30)."""
    if with_file is None:
        with_file = name == 'legendre_n10_d30'
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / 'roots.txt'
        rc, so, se = run(*args, '-o', str(out)) if with_file else run(*args)
```

with

```python
def record(name, args, with_file=None, env=None):
    """The normalized record of one run; with_file adds the -o file (default: only for legendre_n10_d30); env as in run()."""
    if with_file is None:
        with_file = name == 'legendre_n10_d30'
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / 'roots.txt'
        rc, so, se = run(*args, '-o', str(out), env=env) if with_file else run(*args, env=env)
```

- [ ] **Step 4: The usage-line test**

In `tests/test_cli.py` replace

```python
    def test_usage_mentions_b(self):
        rc, _, se = run('-x')
        self.assertEqual(rc, 2)
        self.assertIn('[-b P/Q]', se)
        self.assertIn(' [-q] [-w] [-o FILE]', se)
```

with

```python
    def test_usage_mentions_b(self):
        rc, _, se = run('-x')
        self.assertEqual(rc, 2)
        self.assertIn('[-b P/Q]', se)
        self.assertIn(' [-q] [-w] [-o FILE]', se)

    def test_usage_mentions_j(self):
        rc, _, se = run('-x')
        self.assertEqual(rc, 2)
        self.assertIn('[-k INDEX] [-j N] [-q] [-w] [-o FILE]', se)
```

- [ ] **Step 5: Create `tests/test_parallel.py`**

```python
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
"""
import concurrent.futures
import functools
import os
import subprocess
import threading
import time
import unittest

from tests.harness import exe, run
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
    ('weights_fixed_B_general', ['-n', '50', '-a', '1/2', '-b', '-1/3', '-d', '30', '-B', '140', '-w'], False),
]
DETERMINISM = ([(name, args, name == 'legendre_n10_d30') for name, args in CASES]
               + [(name, args, False) for name, args in UNPROVEN_INDEX_CASES]
               + [(name, args, with_file) for name, args, with_file in WEIGHT_CASES]
               + VARIED)
PROCESS = {'JACOBI_PARALLEL': 'process'}
THREAD = {'JACOBI_PARALLEL': 'thread'}
NOT_THREAD_SAFE = 'JACOBI_PARALLEL=thread: the linked MPFR is not thread-safe'
REPS = int(os.environ.get('JACOBI_PARALLEL_REPS', '1'))
CONCURRENCY = int(os.environ.get('JACOBI_PARALLEL_CONCURRENCY', '1'))


@functools.lru_cache(maxsize=None)
def thread_safe():
    """Does the executable's MPFR allow the thread backend?  (The forced-thread run checks mpfr_buildopt_tls_p.)"""
    rc, _, se = run('-n', '4', '-j', '2', env=THREAD)
    if rc == 2:
        assert NOT_THREAD_SAFE in se, se
        return False
    assert rc == 0, se
    return True


class Determinism(unittest.TestCase):
    def check(self, env):
        """Every case at -j 2, 3 and 16 under env (REPS times, CONCURRENCY runs at once) equals its -j 1 record."""
        reference = {name: record('parallel', args + ['-j', '1'], with_file, env=env) for name, args, with_file in DETERMINISM}
        runs = [(name, args, with_file, j, rep) for rep in range(REPS) for name, args, with_file in DETERMINISM for j in (2, 3, 16)]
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

    def test_default_j_above_the_threshold_is_the_serial_output(self):
        # no override: these runs are well above both PAR_MIN_WORK_* constants (cnt n T = 3.6e8 and 1.9e8 against 3e7 and
        # 5e5), so the default -j takes the backend the build allows; the output must equal -j 1 (the goldens pin -j 1).
        # On a build without a thread-safe MPFR the backend is processes, which a worker failure at task 0 proves; with
        # one the backend is threads, and the same failure request changes nothing (no worker process exists)
        for name, args, with_file in [('general_n1000_d100', ['-n', '1000', '-a', '1/2', '-b', '-1/3', '-d', '100'], False),
                                      ('legendre_n1000_d100_w', ['-n', '1000', '-d', '100', '-w'], True)]:
            with self.subTest(case=name):
                serial = record('parallel', args + ['-j', '1'], with_file)
                self.assertEqual(record('parallel', args, with_file), serial)
                rc, so, se = run(*args, '-q', env={'JACOBI_WORKER_FAIL_AT': '0'})
                if thread_safe():
                    self.assertEqual((rc, se), (0, ''))
                else:
                    self.assertEqual((rc, so, se), (2, '', 'parallel worker failed\n'))

    def test_default_j_below_the_threshold_is_serial(self):
        # a small run (cnt n T = 6.6e3) stays serial at the default -j: a worker failure request changes nothing
        expected = (GOLDEN / 'legendre_n10_d30.txt').read_text(encoding='utf-8')
        self.assertEqual(record('legendre_n10_d30', ['-n', '10', '-d', '30'], True, env={'JACOBI_WORKER_FAIL_AT': '0'}), expected)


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
                self.assertEqual(record('parallel', args + ['-j', j], False, env=PROCESS), record('parallel', args + ['-j', '1'], False))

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
    """The worker processes are tied to the main process and hold nothing of its parent's but stderr."""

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


if __name__ == '__main__':
    unittest.main()
```

Note on `tie_general_d1`: the parameters come from `tests/verify_adversarial.tie_parameters(1)`: with t = 1/20, α = 1 − 3t/(2(1 + t)) = 13/14 and β = −1 + 3t/(2(1 − t)) = −35/38, so that P₂ has the exact zero 1/20, a rounding tie at d = 1 (verified: `root[0] = 0.1`, `COMPLETE_ENCLOSURE`).

- [ ] **Step 6: Run the new tests and see them fail for the right reason**

```bash
python -m unittest tests.test_harness tests.test_cli.CommandLine.test_usage_mentions_j tests.test_parallel 2>&1 | tail -30
```

Expected: `test_harness` passes (the absolute path); `test_usage_mentions_j` fails (`[-j N]` not in the usage line); of the 14 tests in `test_parallel`, nine fail (`FAILED (failures=15)`: subtests count separately) because the old program rejects `-j` (exit 2 with the usage line) and ignores the environment variables: `test_thread_backend` and `test_thread_override_reports_the_build` fail in `thread_safe()`'s assertion; `test_default_j_above_the_threshold_is_the_serial_output`, `test_worker_failure_exits_2`, `test_invalid_j`, `test_j_with_k_is_accepted_and_serial` and `test_invalid_override` fail on the exit code or the message; `test_killed_main_process_takes_its_workers_along` and `test_untied_workers_hold_only_stderr_of_the_main_process` fail on the non-empty stderr (the usage line). Five tests pass vacuously before the feature exists: `test_process_backend` and `test_max_j_starts_1024_workers` compare two runs that end in the same usage error, and `test_default_j_below_the_threshold_is_serial`, `test_serial_override_matches_golden` and `test_closed_stdout_behaves_as_in_a_serial_run` see the old program ignore the environment variables (the last compares two runs that end the same way); they become meaningful in Tasks 2 and 4.

- [ ] **Step 7: Run the rest of the suite (unchanged) and commit**

```bash
python -m unittest tests.test_harness tests.test_symmetric 2>&1 | tail -3
git add tests/harness.py tests/test_harness.py tests/make_golden.py tests/test_cli.py tests/test_parallel.py
git commit -m "Tests for -j: harness env= and an absolute JACOBI_EXE, the determinism, lifetime and failure-path tests (failing until -j exists)" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 2: `-j`, the shared setup (`Problem`), the serial and thread backends behind the region interface

After this task `-j` is parsed, `JACOBI_PARALLEL` is validated, and every all-roots region goes through `Parallel`, whose working modes are serial and threads: the full suite, including every golden, must still pass, which proves that the serial backend is today's computation. The thread backend (`run_threads`) is complete here and is exercised in Task 3 on the thread-safe build; the process mode is a stub that falls back to serial until Task 4.

**Files:**
- Modify: `main.cpp` (header comment, includes, `out_of_memory`, `get_long`, the new section, `usage`, `run`, `start`)
- Modify: `CMakeLists.txt` (the threads library)

- [ ] **Step 1: Header comment and usage text**

In `main.cpp` replace

```
// Usage:  JacobiRoots -n N [-a P/Q] [-b P/Q] [-d DIGITS] [-B BITS] [-k INDEX] [-q] [-w] [-o FILE]
//   -n  polynomial order
```

with

```
// Usage:  JacobiRoots -n N [-a P/Q] [-b P/Q] [-d DIGITS] [-B BITS] [-k INDEX] [-j N] [-q] [-w] [-o FILE]
//   -n  polynomial order
```

In `main.cpp` replace

```
//   -w  also the quadrature weights (d significant digits)
// Exit status:
```

with

```
//   -w  also the quadrature weights (d significant digits)
//   -j  workers in all-roots mode (default: the logical processors, 1 if unknown).  The zeros' work is independent,
//       so candidates, certificates and weights are computed K at a time: in threads when the linked MPFR is
//       thread-safe (mpfr_buildopt_tls_p), else in worker processes (this executable with the hidden argument
//       --worker, exact values over pipes).  -k, -j 1 and small runs stay serial.  Every printed value, radius,
//       status and file is the same for every -j and backend; only newton= and certificate= differ.
// Exit status:
```

In `main.cpp` replace

```
    errorf("usage: %s -n N [-a P/Q] [-b P/Q] [-d DIGITS] [-B BITS] [-k INDEX] [-q] [-w] [-o FILE]\n", prog);
```

with

```
    errorf("usage: %s -n N [-a P/Q] [-b P/Q] [-d DIGITS] [-B BITS] [-k INDEX] [-j N] [-q] [-w] [-o FILE]\n", prog);
```

- [ ] **Step 2: Includes**

In `main.cpp` replace

```
#include <numbers>
#ifdef _WIN32
#ifndef WIN32_LEAN_AND_MEAN
```

with

```
#include <numbers>
#include <atomic>
#include <cstdint>
#include <exception>
#include <mutex>
#include <system_error>
#include <thread>
#ifdef _WIN32
#ifndef WIN32_LEAN_AND_MEAN
```

In `main.cpp` replace

```
#else
#include <sys/stat.h>
#include <unistd.h>
#endif

#ifdef __MINGW32__
```

with

```
#else
#include <sys/stat.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>
#include <fcntl.h>
#include <signal.h>
#include <spawn.h>
#ifdef __linux__
#include <sys/prctl.h>
#endif
#ifdef __APPLE__
#include <mach-o/dyld.h>
#endif
extern char** environ;
#endif

#ifdef __MINGW32__
```

- [ ] **Step 3: `out_of_memory` on worker threads, and a silent integer parser**

In `main.cpp` replace

```
[[noreturn]] static void out_of_memory() { fputs("out of memory\n", stderr); exit(2); }
```

with

```
static thread_local bool on_worker_thread = false;             // a worker thread cannot unwind: it ends the process at once
[[noreturn]] static void out_of_memory() { fputs("out of memory\n", stderr); if (on_worker_thread) _Exit(2); exit(2); }
```

In `main.cpp` replace

```
static bool get_long(const char* opt, const char* s, long lo, long hi, long* out) {
    errno = 0; char* end; long v = strtol(s, &end, 10);
    bool start_ok = (s[0] >= '0' && s[0] <= '9') || s[0] == '-' || s[0] == '+';          // no leading blanks
    if (start_ok && end != s && *end == 0 && errno == 0 && v >= lo && v <= hi) { *out = v; return true; }
    errorf("%s expects an integer in [%ld, %ld], got '%s'\n", opt, lo, hi, s);
    return false;
}
```

with

```
static bool parse_long(const char* s, long lo, long hi, long* out) {   // a decimal integer in [lo, hi], no leading blanks
    errno = 0; char* end; long v = strtol(s, &end, 10);
    bool start_ok = (s[0] >= '0' && s[0] <= '9') || s[0] == '-' || s[0] == '+';
    if (start_ok && end != s && *end == 0 && errno == 0 && v >= lo && v <= hi) { *out = v; return true; }
    return false;
}
static bool get_long(const char* opt, const char* s, long lo, long hi, long* out) {
    if (parse_long(s, lo, hi, out)) return true;
    errorf("%s expects an integer in [%ld, %ld], got '%s'\n", opt, lo, hi, s);
    return false;
}
```

- [ ] **Step 4: The new section with `Problem`, the task functions, `run_threads` and `Parallel`**

In `main.cpp` replace

```
static int usage(const char* prog) {
```

with the following block, which ends with that same line (`ProcPool` is a forward declaration here; Task 4 defines it. `run_threads` is complete already: a thread that cannot be started stops the ones already running and exits 2 with a message, like a worker process that cannot be started.)

```cpp
// ---------------------------------------------------------------- parallel all-roots computation (-j)
// In all-roots mode the work per zero is independent.  A root task is the candidate at precision P, or the refinement
// of an exact x at P (P > 0), then the certificate with B bits (B > 0); a weight task is weight_product at one position
// over the exact centers and radii of all zeros.  Both are pure functions of exact inputs, so every backend gives the
// same bits: serial runs them in index order (the loops of the 2009 program), threads in K std::threads (MPFR built
// thread-safe), processes in K copies of this executable started with --worker (a line protocol over pipes, exact
// values only).  Workers compute; the main thread merges by index and makes every decision.  Selection per run:
// serial for -k, -j 1, one task, or cnt n T below PAR_MIN_WORK_* (threads, processes); the test-only environment
// variable JACOBI_PARALLEL=serial|thread|process forces a backend and ignores the thresholds.
enum ParMode { PAR_SERIAL, PAR_THREADS, PAR_PROCESSES };
// cnt * n * T below which a run stays serial: twice the work at which -j 16 first beat -j 1 by 10% on the 8-core i9
// (tests/benchmark_parallel.py --calibrate, 2026-10-07: threads from about 30 ms of serial work, processes from about 180 ms)
static const double PAR_MIN_WORK_THREADS = 5e5, PAR_MIN_WORK_PROCESSES = 3e7;
static const char* const PROTOCOL = "JACOBI 1";                                // the worker protocol's version
static const char* g_argv0 = NULL;                                             // POSIX: the executable, if /proc fails

struct Problem {                        // the exact setup of every root task, built the same way in run() and in a worker
    Coeffs co; mpq_t a, b; double alpha, beta; int cheb;      // cheb: exact Chebyshev starts (alpha = beta = -1/2: -1, 1/2: +1)
    std::unique_ptr<StartValues> sv;                           // start_values(): where run() times it (newton=)
    Problem(long n, const mpq_t aq, const mpq_t bq) : co(n, aq, bq), alpha(mpq_get_d(aq)), beta(mpq_get_d(bq)), cheb(0) {
        mpq_inits(a, b, NULL); mpq_set(a, aq); mpq_set(b, bq);
        if (co.symmetric && mpz_cmp_ui(mpq_denref(aq), 2) == 0 && mpz_cmp_si(mpq_numref(aq), -1) == 0) cheb = -1;
        if (co.symmetric && mpz_cmp_ui(mpq_denref(aq), 2) == 0 && mpz_cmp_si(mpq_numref(aq), 1) == 0) cheb = +1;
    }
    ~Problem() { mpq_clears(a, b, NULL); }
    Problem(const Problem&) = delete; Problem& operator=(const Problem&) = delete;
    void start_values() { if (cheb == 0 && !sv) sv.reset(new StartValues(co)); }
};
static void wide_exponent_range() { mpfr_set_emax(mpfr_get_emax_max()); mpfr_set_emin(mpfr_get_emin_min()); }   // -w

// one root task on r = root l: steps is set by the candidate and added to by a refinement
static void root_task(const Problem& pr, Newton* N, long l, bool from_candidate, mpfr_prec_t P, unsigned long B, Root& r, int& steps) {
    if (from_candidate) { mpfr_set_prec(r.x, P); steps = N->candidate(l, pr.alpha, pr.beta, pr.cheb, pr.sv.get(), r.x); }
    else if (P > 0) { mpfr_prec_round(r.x, P, MPFR_RNDN); steps += N->refine(r.x); }
    if (B > 0) certify_root(pr.co, r, B);
}

struct WeightCtx {                      // one weight pass: the exact centers (pd bits) and radii (64) of the n zeros, K', L+-
    long n; mpfr_t* zc; mpfr_t* zr; mpfr_ptr Kl, Kh; mpq_srcptr Lp, Lm; mpfr_prec_t pd, pw;
};
// one weight task: position p into w.why, w.lo, w.hi (exact), S (64 bits) and edge
static void weight_task(const WeightCtx& c, long p, Weight& w, mpfr_t S, char& edge) {
    mpfr_t wl, wh; mpfr_inits2(c.pw, wl, wh, (mpfr_ptr)0); bool e;
    w.why = weight_product(p, c.n, c.zc, c.zr, c.Kl, c.Kh, c.Lp, c.Lm, c.pd, c.pw, wl, wh, S, &e);
    edge = (char)e;
    if (w.why == WT_OK) { mpfr_get_q(w.lo, wl); mpfr_get_q(w.hi, wh); }
    mpfr_clears(wl, wh, (mpfr_ptr)0);
}

// K threads take the next task from a counter (the costly zeros near +-1 do not stall the region); with -w each sets
// the exponent range; an exception is kept and rethrown on the main thread after the join (out of memory, exit 2);
// MPFR's per-thread caches are freed before a thread ends.  A thread that cannot be started (std::system_error) stops
// the ones already running, "cannot start a worker thread", exit 2.
template <class F> static void run_threads(size_t tasks, size_t K, bool wide, F task) {
    std::atomic<size_t> next(0); std::atomic<bool> stop(false); std::exception_ptr err; std::mutex guard;
    std::vector<std::thread> th; th.reserve(K);
    try {
        for (size_t w = 0; w < K; w++) th.emplace_back([&]() {
            on_worker_thread = true;
            if (wide) wide_exponent_range();
            try { for (size_t t; !stop && (t = next.fetch_add(1)) < tasks; ) task(t); }
            catch (...) { std::lock_guard<std::mutex> lock(guard); if (!err) err = std::current_exception(); stop = true; }
            mpfr_free_cache2(MPFR_FREE_LOCAL_CACHE);
        });
    } catch (const std::system_error&) {
        stop = true; for (std::thread& t : th) t.join();
        errorf("cannot start a worker thread\n"); exit(2);
    }
    for (std::thread& t : th) t.join();
    if (err) std::rethrow_exception(err);
}

struct ProcPool;                        // the worker processes (below)

struct Parallel {                       // the backend of the all-roots regions
    ParMode mode; size_t K; bool wide; const Problem& pr; const std::vector<long>& idx; Root* roots; int* steps;
    std::unique_ptr<ProcPool> pool;     // PAR_PROCESSES: started at the first region, ended by finish() or the destructor
    Parallel(ParMode m, size_t K_, bool wide_, const Problem& p, const std::vector<long>& i, Root* r, int* s)
        : mode(m), K(K_), wide(wide_), pr(p), idx(i), roots(r), steps(s) {}
    ~Parallel();
    void finish();                      // ends the workers; called before the output stage (the pool changes no output)
    ProcPool& workers();
    // the root tasks js: candidates at P (from_candidate), or refinements at P (P > 0), then certificates with B bits
    void roots_region(const std::vector<size_t>& js, bool from_candidate, mpfr_prec_t P, unsigned long B);
    // the weight tasks 0..nw-1: wts[i].why/lo/hi, S[i], edge[i]
    void weights_region(const WeightCtx& c, size_t nw, Weight* wts, mpfr_t* S, char* edge);
    void roots_by_processes(const std::vector<size_t>& js, bool from_candidate, mpfr_prec_t P, unsigned long B);
    void weights_by_processes(const WeightCtx& c, size_t nw, Weight* wts, mpfr_t* S, char* edge);
};
void Parallel::roots_region(const std::vector<size_t>& js, bool from_candidate, mpfr_prec_t P, unsigned long B) {
    size_t tasks = js.size();
    if (mode == PAR_PROCESSES && tasks >= 2) { roots_by_processes(js, from_candidate, P, B); return; }
    std::unique_ptr<Newton> N; if (from_candidate || P > 0) N.reset(new Newton(pr.co, P));
    auto task = [&](size_t t) { size_t j = js[t]; root_task(pr, N.get(), idx[j], from_candidate, P, B, roots[j], steps[j]); };
    if (mode == PAR_THREADS && tasks >= 2) run_threads(tasks, std::min(K, tasks), wide, task);
    else for (size_t t = 0; t < tasks; t++) task(t);
}
void Parallel::weights_region(const WeightCtx& c, size_t nw, Weight* wts, mpfr_t* S, char* edge) {
    if (mode == PAR_PROCESSES && nw >= 2) { weights_by_processes(c, nw, wts, S, edge); return; }
    auto task = [&](size_t t) { weight_task(c, (long)t, wts[t], S[t], edge[t]); };
    if (mode == PAR_THREADS && nw >= 2) run_threads(nw, std::min(K, nw), wide, task);
    else for (size_t t = 0; t < nw; t++) task(t);
}

struct ProcPool {};                     // Task 4
Parallel::~Parallel() {}
void Parallel::finish() { pool.reset(); }
ProcPool& Parallel::workers() { return *pool; }
void Parallel::roots_by_processes(const std::vector<size_t>& js, bool from_candidate, mpfr_prec_t P, unsigned long B) {
    std::unique_ptr<Newton> N; if (from_candidate || P > 0) N.reset(new Newton(pr.co, P));
    for (size_t t = 0; t < js.size(); t++) root_task(pr, N.get(), idx[js[t]], from_candidate, P, B, roots[js[t]], steps[js[t]]);
}
void Parallel::weights_by_processes(const WeightCtx& c, size_t nw, Weight* wts, mpfr_t* S, char* edge) {
    for (size_t t = 0; t < nw; t++) weight_task(c, (long)t, wts[t], S[t], edge[t]);
}

static int usage(const char* prog) {
```

(The ten lines from `struct ProcPool {};` to `weights_by_processes` are the Task 2 stubs that Task 4 replaces with the process backend.)

- [ ] **Step 5: `run()`: the option, the override, the setup through `Problem`**

In `main.cpp` replace

```
    long n = 100, k = -1, digits = 100, Bopt = 0; bool quiet = false, want_w = false; const char* outfile = NULL;
    const char* astr = "0"; const char* bstr = NULL;
```

with

```
    long n = 100, k = -1, digits = 100, Bopt = 0; bool quiet = false, want_w = false; const char* outfile = NULL;
    long jobs = std::min<long>(std::max<long>(1, (long)std::thread::hardware_concurrency()), 1024);   // -j default
    const char* astr = "0"; const char* bstr = NULL;
```

In `main.cpp` replace

```
        else if (!strcmp(opt, "-k")) { if (!get_long(opt, val, 0, LONG_MAX, &k)) return 2; }
        else if (!strcmp(opt, "-o")) outfile = val;
```

with

```
        else if (!strcmp(opt, "-k")) { if (!get_long(opt, val, 0, LONG_MAX, &k)) return 2; }
        else if (!strcmp(opt, "-j")) { if (!get_long(opt, val, 1, 1024, &jobs)) return 2; }
        else if (!strcmp(opt, "-o")) outfile = val;
```

In `main.cpp` replace

```
    if (!bstr && k >= n / 2) { errorf("-k must be in [0, %ld)\n", n / 2); return 2; }   // symmetric: checked first, as before
    mpq_t aq, bq; mpq_inits(aq, bq, NULL);
```

with

```
    const char* force = getenv("JACOBI_PARALLEL"); if (force && !*force) force = NULL;   // test-only: forces a backend
    if (force && strcmp(force, "serial") && strcmp(force, "thread") && strcmp(force, "process")) {
        errorf("JACOBI_PARALLEL must be serial, thread or process, got '%s'\n", force); return 2;
    }
    if (force && !strcmp(force, "thread") && !mpfr_buildopt_tls_p()) { errorf("JACOBI_PARALLEL=thread: the linked MPFR is not thread-safe\n"); return 2; }
    if (!bstr && k >= n / 2) { errorf("-k must be in [0, %ld)\n", n / 2); return 2; }   // symmetric: checked first, as before
    mpq_t aq, bq; mpq_inits(aq, bq, NULL);
```

In `main.cpp` replace

```
    Coeffs co(n, aq, bq);                                            // symmetric: alpha = beta, positive zeros only
```

with

```
    Problem pr(n, aq, bq); const Coeffs& co = pr.co;                // symmetric: alpha = beta, positive zeros only
```

In `main.cpp` replace

```
        mpfr_set_emax(mpfr_get_emax_max()); mpfr_set_emin(mpfr_get_emin_min());
        wc.init(4, mu0_prec(n, digits, aq, bq));
```

with

```
        wide_exponent_range();
        wc.init(4, mu0_prec(n, digits, aq, bq));
```

In `main.cpp` replace

```
    double alpha = mpq_get_d(aq), beta = mpq_get_d(bq);
    int cheb = 0;                                                    // exact Chebyshev starts: alpha = beta = -1/2, 1/2
    if (co.symmetric && mpz_cmp_ui(mpq_denref(aq), 2) == 0 && mpz_cmp_si(mpq_numref(aq), -1) == 0) cheb = -1;
    if (co.symmetric && mpz_cmp_ui(mpq_denref(aq), 2) == 0 && mpz_cmp_si(mpq_numref(aq), 1) == 0) cheb = +1;
    bool a_is_zero
```

with

```
    double alpha = pr.alpha, beta = pr.beta; int cheb = pr.cheb;    // exact Chebyshev starts: alpha = beta = -1/2, 1/2
    bool a_is_zero
```

In `main.cpp` replace

```
    std::unique_ptr<StartValues> sv; if (cheb == 0) sv.reset(new StartValues(co));
```

with

```
    pr.start_values(); StartValues* sv = pr.sv.get();
```

- [ ] **Step 6: `run()`: the backend choice, the regions, and the end of the pool before the output**

In `main.cpp` replace

```
    if (want_w && k >= 0) roots[0].keep_sv = true;                     // only the -k weight reads ||v||

    {
        Newton N(co, T, want_w && k >= 0 ? std::max<mpfr_prec_t>(T, (mpfr_prec_t)B) : 0);
        for (size_t j = 0; j < cnt; j++) { mpfr_set_prec(roots[j].x, T); steps[j] = N.candidate(idx[j], alpha, beta, cheb, sv.get(), roots[j].x); }
        if (want_w && k >= 0) steps[0] += extra_step(N, roots[0].x, std::max<mpfr_prec_t>(T, (mpfr_prec_t)B));
    }
```

with

```
    if (want_w && k >= 0) roots[0].keep_sv = true;                     // only the -k weight reads ||v||
    // -j: the backend of the all-roots regions; -k, -j 1, one task and little work stay serial
    ParMode mode = PAR_SERIAL;
    if (k < 0 && jobs > 1 && cnt >= 2) {
        double work = (double)cnt * (double)n * (double)T; bool tls = mpfr_buildopt_tls_p() != 0;
        if (force) mode = !strcmp(force, "serial") ? PAR_SERIAL : !strcmp(force, "thread") ? PAR_THREADS : PAR_PROCESSES;
        else if (tls) mode = work >= PAR_MIN_WORK_THREADS ? PAR_THREADS : PAR_SERIAL;
        else mode = work >= PAR_MIN_WORK_PROCESSES ? PAR_PROCESSES : PAR_SERIAL;
    }
    Parallel par(mode, (size_t)std::min<long>(jobs, (long)cnt), want_w, pr, idx, roots.get(), steps.data());
    std::vector<size_t> every(cnt); for (size_t j = 0; j < cnt; j++) every[j] = j;   // the tasks of a full region

    if (k >= 0) {                                                    // -k: one zero, with -w at the certificate's precision
        Newton N(co, T, want_w ? std::max<mpfr_prec_t>(T, (mpfr_prec_t)B) : 0);
        mpfr_set_prec(roots[0].x, T); steps[0] = N.candidate(k, alpha, beta, cheb, sv, roots[0].x);
        if (want_w) steps[0] += extra_step(N, roots[0].x, std::max<mpfr_prec_t>(T, (mpfr_prec_t)B));
    } else par.roots_region(every, true, T, 0);
```

In `main.cpp` replace

```
    sv.reset();
    double t_newton = secs(t0);

    auto t1 = Clock::now();
    for (size_t j = 0; j < cnt; j++) certify_root(co, roots[j], B);
```

with

```
    pr.sv.reset(); sv = NULL;
    double t_newton = secs(t0);

    auto t1 = Clock::now();
    if (k >= 0) certify_root(co, roots[0], B); else par.roots_region(every, false, 0, B);
```

In `main.cpp` replace

```
        auto t2 = Clock::now();
        {
            Newton N(co, Tused, want_w && k >= 0 ? std::max<mpfr_prec_t>(Tused, (mpfr_prec_t)Bused) : 0);
            for (size_t j : bad) {
                mpfr_prec_round(roots[j].x, Tused, MPFR_RNDN); steps[j] += N.refine(roots[j].x);
                if (want_w && k >= 0) steps[j] += extra_step(N, roots[j].x, std::max<mpfr_prec_t>(Tused, (mpfr_prec_t)Bused));
                raised[j] = 1; tie_done[j] = tie_tried[j] = 0;
            }
        }
        t_newton += secs(t2); t2 = Clock::now();
        for (size_t j : bad) certify_root(co, roots[j], Bused);
        assess();
```

with

```
        auto t2 = Clock::now();
        if (k >= 0) {
            Newton N(co, Tused, want_w ? std::max<mpfr_prec_t>(Tused, (mpfr_prec_t)Bused) : 0);
            mpfr_prec_round(roots[0].x, Tused, MPFR_RNDN); steps[0] += N.refine(roots[0].x);
            if (want_w) steps[0] += extra_step(N, roots[0].x, std::max<mpfr_prec_t>(Tused, (mpfr_prec_t)Bused));
        } else par.roots_region(bad, false, Tused, 0);
        for (size_t j : bad) { raised[j] = 1; tie_done[j] = tie_tried[j] = 0; }
        t_newton += secs(t2); t2 = Clock::now();
        if (k >= 0) certify_root(co, roots[0], Bused); else par.roots_region(bad, false, 0, Bused);
        assess();
```

In `main.cpp` replace (inside the `raise` lambda)

```
            for (size_t a = 0; a < todo.size(); ) {
                mpfr_prec_t P = todo[a].first; Newton N(co, P);
                for (; a < todo.size() && todo[a].first == P; a++) {
                    size_t j = todo[a].second;
                    mpfr_prec_round(roots[j].x, P, MPFR_RNDN); steps[j] += N.refine(roots[j].x);
                    certify_root(co, roots[j], (unsigned long)P + 64);
                    raised[j] = 1; tie_done[j] = tie_tried[j] = 0;
                }
            }
            assess();
```

with

```
            for (size_t a = 0; a < todo.size(); ) {                  // one region per precision: refine at P, certify at P + 64
                mpfr_prec_t P = todo[a].first; std::vector<size_t> group;
                for (; a < todo.size() && todo[a].first == P; a++) group.push_back(todo[a].second);
                par.roots_region(group, false, P, (unsigned long)P + 64);
                for (size_t j : group) { raised[j] = 1; tie_done[j] = tie_tried[j] = 0; }
            }
            assess();
```

In `main.cpp` replace (inside `weight_pass`)

```
                mpfr_t wl, wh; mpfr_inits2(wprec, wl, wh, (mpfr_ptr)0);
                bool all = true;
                for (size_t i = 0; i < nw; i++) {
                    bool e; Weight& w = wts[i];
                    w.why = weight_product((long)i, n, zc.v.get(), zr.v.get(), wc[2], wc[3], Lp, Lm, pd, wprec, wl, wh, S[i], &e);
                    edge[i] = e;
                    if (w.why == WT_OK) { mpfr_get_q(w.lo, wl); mpfr_get_q(w.hi, wh); }
                    decide_weight(w, digits); all = all && w.ok;
                }
                mpfr_clears(wl, wh, (mpfr_ptr)0);
                return all;
```

with

```
                WeightCtx ctx = { n, zc.v.get(), zr.v.get(), wc[2], wc[3], Lp, Lm, pd, wprec };
                par.weights_region(ctx, nw, wts.get(), S.v.get(), edge.data());
                bool all = true;
                for (size_t i = 0; i < nw; i++) { decide_weight(wts[i], digits); all = all && wts[i].ok; }
                return all;
```

In `main.cpp` replace

```
    int rc = ok ? 0 : 1;

    // output: the printed value X / 10^d, the radius is about the printed value; the -o text is prepared first,
```

with

```
    int rc = ok ? 0 : 1;
    par.finish();                                                    // the workers end before anything is printed

    // output: the printed value X / 10^d, the radius is about the printed value; the -o text is prepared first,
```

Two details to keep: the `-w -k` seed code between the candidates and `pr.sv.reset()` uses `sv->scaled(...)`, which still works on the raw pointer; `S.init(nw, 64)` and `edge(nw)` are created before the region as today.

- [ ] **Step 7: `start()`: remember `argv[0]`**

In `main.cpp` replace

```
    mp_set_memory_functions(xmalloc, xrealloc, xfree);               // GMP/MPFR out of memory: exit 2, not abort
    try { return run(argc, argv); }
```

with

```
    mp_set_memory_functions(xmalloc, xrealloc, xfree);               // GMP/MPFR out of memory: exit 2, not abort
    g_argv0 = argc > 0 ? argv[0] : NULL;
    try { return run(argc, argv); }
```

- [ ] **Step 8: Link the threads library**

`std::thread` needs `-pthread` on glibc before 2.34 (Debian 11, Ubuntu 20.04, RHEL 8), where a binary without it fails to link or aborts at the first thread; `find_package(Threads)` adds it there and nothing on MinGW (`CMAKE_HAVE_LIBC_PTHREAD`) or on newer glibc.

In `CMakeLists.txt` replace

```
add_executable(JacobiRoots main.cpp)
target_include_directories(JacobiRoots PRIVATE ${MPFR_INCLUDE_DIR} ${GMP_INCLUDE_DIR})
target_link_libraries(JacobiRoots PRIVATE ${MPFR_LIBRARY} ${GMP_LIBRARY})   # mpfr before gmp
```

with

```
find_package(Threads REQUIRED)   # -j: std::thread workers (a no-op on MinGW and glibc >= 2.34; -pthread on older glibc)

add_executable(JacobiRoots main.cpp)
target_include_directories(JacobiRoots PRIVATE ${MPFR_INCLUDE_DIR} ${GMP_INCLUDE_DIR})
target_link_libraries(JacobiRoots PRIVATE ${MPFR_LIBRARY} ${GMP_LIBRARY} Threads::Threads)   # mpfr before gmp
```

- [ ] **Step 9: Build and run the whole suite**

```bash
export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/ninja/win/x64:$PATH"
cmake -S . -B cmake-build-release 2>&1 | grep -i "threads\|error"; cmake --build cmake-build-release 2>&1 | grep -i "warning\|error"; python -m unittest discover -s tests -t . 2>&1 | tail -15
```

Expected: `-- Found Threads: TRUE`, no warnings or errors from the build. Every pre-existing test passes (the goldens are unchanged: the serial backend is today's computation). Of `tests/test_parallel.py`: `test_usage_mentions_j`, `test_invalid_j`, `test_invalid_override`, `test_thread_override_reports_the_build` (exit 2 with the message on this build), `test_serial_override_matches_golden`, `test_j_with_k_is_accepted_and_serial`, `test_default_j_below_the_threshold_is_serial`, `test_process_backend`, `test_max_j_starts_1024_workers`, `test_killed_main_process_takes_its_workers_along` and `test_closed_stdout_behaves_as_in_a_serial_run` pass (process mode is still the serial fallback, so the last three are vacuous here); `test_worker_failure_exits_2` and `test_default_j_above_the_threshold_is_the_serial_output` fail (exit 0 where a worker failure is expected: no worker yet), and `test_untied_workers_hold_only_stderr_of_the_main_process` fails (stderr ends with the killed main process: no worker outlives it); `test_thread_backend` is skipped. If `-j 1` and the default differ anywhere, the serial path is not today's computation: fix that before going on.

- [ ] **Step 10: Commit**

```bash
git add main.cpp CMakeLists.txt
git commit -m "Add -j: the option, the shared Problem setup, the all-roots regions behind one backend interface (serial, threads)" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 3: `JACOBI_MPFR_ROOT`, `cmake-build-ts` and the thread backend tests

The thread backend is already wired (Task 2). This task builds the program against the thread-safe MPFR and exercises it: the forced-thread proof run, `tests/test_parallel.py`, the whole suite at the default `-j` (threads wherever the threshold admits), and a repetition stress run. It also walks the shared-state argument once against the code.

**Files:**
- Modify: `CMakeLists.txt`, `.gitignore`
- Test: `tests/test_parallel.py` under `JACOBI_EXE=cmake-build-ts/JacobiRoots.exe`

- [ ] **Step 1: The CMake option**

In `CMakeLists.txt` replace

```
find_path(GMP_INCLUDE_DIR gmp.h)
find_path(MPFR_INCLUDE_DIR mpfr.h)
```

with

```
# A different MPFR first, e.g. one built thread-safe for the -j thread backend (docs/verification.md); unset: unchanged.
set(JACOBI_MPFR_ROOT "" CACHE PATH "MPFR install prefix searched before the toolchain's (include/mpfr.h, lib/libmpfr.a)")
if(JACOBI_MPFR_ROOT)
    find_path(MPFR_INCLUDE_DIR mpfr.h PATHS "${JACOBI_MPFR_ROOT}/include" NO_DEFAULT_PATH)
    find_library(MPFR_LIBRARY mpfr PATHS "${JACOBI_MPFR_ROOT}/lib" NO_DEFAULT_PATH)
    if(NOT MPFR_INCLUDE_DIR OR NOT MPFR_LIBRARY)
        message(FATAL_ERROR "JACOBI_MPFR_ROOT=${JACOBI_MPFR_ROOT}: no include/mpfr.h or lib/libmpfr.a there")
    endif()
endif()
find_path(GMP_INCLUDE_DIR gmp.h)
find_path(MPFR_INCLUDE_DIR mpfr.h)
```

(`find_path`/`find_library` do nothing when the cache variable is already set, so the later unconditional calls keep the root's result.)

In `.gitignore` replace

```
/cmake-build-debug/
```

with

```
/cmake-build-debug/
/cmake-build-ts/
```

- [ ] **Step 2: Configure and build `cmake-build-ts`**

```bash
export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/ninja/win/x64:$PATH"
cmake -S . -B cmake-build-ts -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER="C:/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin/c++.exe" -DJACOBI_MPFR_ROOT="C:/Users/rezoc/AppData/Local/Temp/jr-mpfr-ts/install" 2>&1 | tail -3
cmake --build cmake-build-ts 2>&1 | grep -i "warning\|error"
grep "MPFR_LIBRARY:\|MPFR_INCLUDE_DIR:" cmake-build-ts/CMakeCache.txt
cmake --build cmake-build-release 2>&1 | grep -i "warning\|error"
```

Expected: the cache shows `MPFR_LIBRARY:FILEPATH=C:/Users/rezoc/AppData/Local/Temp/jr-mpfr-ts/install/lib/libmpfr.a` and the matching include directory; the normal build is unchanged (its cache still names the CLion MinGW `libmpfr.a`).

- [ ] **Step 3: The proof of thread safety**

```bash
JACOBI_PARALLEL=thread cmake-build-ts/JacobiRoots.exe -n 4 -j 2; echo "rc=$?"
JACOBI_PARALLEL=thread cmake-build-release/JacobiRoots.exe -n 4 -j 2; echo "rc=$?"
JACOBI_PARALLEL=thread cmake-build-ts/JacobiRoots.exe -n 257 -a 3/2 -d 60 -j 16 -q; echo "rc=$?"
```

Expected: `rc=0` with the two roots; `JACOBI_PARALLEL=thread: the linked MPFR is not thread-safe` and `rc=2`; `rc=0` with the same summary (but times) as the golden `a32_n257_d60`.

- [ ] **Step 4: The thread determinism tests and the whole suite on the thread-safe build**

```bash
JACOBI_EXE=cmake-build-ts/JacobiRoots.exe python -m unittest tests.test_parallel -v 2>&1 | tail -20
JACOBI_EXE=cmake-build-ts/JacobiRoots.exe python -m unittest discover -s tests -t . 2>&1 | tail -3
```

Expected: `test_thread_backend` passes (every case, every j); `test_thread_override_reports_the_build` passes with exit 0; `test_default_j_above_the_threshold_is_the_serial_output` passes (threads at the default `-j`, and the worker-failure request changes nothing); `test_worker_failure_exits_2` and `test_untied_workers_hold_only_stderr_of_the_main_process` still fail (no worker process before Task 4); the full suite: `Ran 106 tests`, `FAILED (failures=2, skipped=1)` (those two; the skip is `ArbComparison`): every golden still matches with threads at the default `-j` wherever the threshold admits them.

- [ ] **Step 5: The stress run (repetitions, oversubscribed)**

```bash
JACOBI_PARALLEL_REPS=20 JACOBI_PARALLEL_CONCURRENCY=4 JACOBI_EXE=cmake-build-ts/JacobiRoots.exe python -m unittest tests.test_parallel.Determinism.test_thread_backend 2>&1 | tail -3
```

Expected: `OK` (29 cases × 3 worker counts × 20 repetitions = 1,740 thread runs, 4 at once with `-j 16` each, i.e. up to 64 threads on 16 logical processors; about 12 s). Keep the counts for the report. A single mismatch is a data race: do not retry it away, find the shared object (Step 6).

- [ ] **Step 6: Check the shared-state argument against the code**

Confirm in the code (not from memory) that every object a worker thread touches is one of:

- read-only during the region: `Problem` (`co`, `alpha`, `beta`, `cheb`, `sv`), the region's `Newton` (`step` only reads `fournu`/`twoa`; `candidate` calls `mpfr_const_pi`, whose cache is per thread in a thread-safe MPFR), `WeightCtx` (`zc`, `zr`, `Kl`, `Kh`, `Lp`, `Lm`), `idx`;
- the task's own slot: `roots[j]` (`x`, `c`, `rho`, `B`), `steps[j]`, `wts[t]` (`why`, `lo`, `hi`), `S[t]`, `edge[t]`: distinct objects, written by exactly one task;
- MPFR flags and the exponent range: per thread (`wide_exponent_range()` in every worker with `-w`; `weight_product` clears and reads the flags in the calling thread);
- GMP/MPFR allocation: `xmalloc`/`xrealloc` → `malloc`/`realloc`, thread-safe.

`raised`, `tie_done`, `tie_tried` are set on the main thread after the region (Task 2 moved them out of the loops). `assess()`, `decide_weight`, output: main thread only. Failure paths: `out_of_memory()` on a worker thread prints and `_Exit(2)` (no unwinding through MPFR); `std::bad_alloc` on a worker thread is caught in `run_threads`, `stop` ends the other workers after their current task, the exception is rethrown after the join and reaches `start()`'s handler ("out of memory", exit 2); a `std::thread` that cannot be started (`std::system_error`) joins the started ones and exits 2 with `cannot start a worker thread`.

- [ ] **Step 7: Commit**

```bash
git add CMakeLists.txt .gitignore
git commit -m "CMake option JACOBI_MPFR_ROOT for a thread-safe MPFR (cmake-build-ts); the thread backend passes its tests" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 4: The process backend: protocol, `--worker`, `ProcPool`

**Files:**
- Modify: `main.cpp` (the new section: replace the Task 2 stubs; `start()`)
- Test: `tests/test_parallel.py` (`test_process_backend`, `test_worker_failure_exits_2`, `test_default_j_above_the_threshold_is_the_serial_output`, `test_max_j_starts_1024_workers`, `ProcessLifetime`)

Design points that the first review asked for, all in the code below: the main process talks to the workers through raw OS pipes (`ProcPool::Pipe`: `ReadFile`/`WriteFile`, `read`/`write`), not `FILE*` streams, so the CRT's 512-stream limit does not cap `-j` at 254; each worker inherits exactly its three standard handles (Windows: `PROC_THREAD_ATTRIBUTE_HANDLE_LIST`; POSIX: the main process's pipe ends are `FD_CLOEXEC`), so no worker holds the main process's parent's pipes; the workers die with the main process (Windows: a job object with `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`, assigned while the worker is still suspended; Linux: `PR_SET_PDEATHSIG`; other POSIX: a `getppid()` check between tasks; the test-only `JACOBI_PARALLEL_NO_JOB=1` switches these ties off, so that a test can kill the main process and watch what the workers hold of its handles, which the tie otherwise hides: they die with it); the destructor closes both pipes of every worker before waiting and terminates them if a region is in flight (`busy`), so the `std::bad_alloc` unwinding path ends in "out of memory", exit 2, within a fraction of a second instead of a deadlock; a malformed answer kills the worker at once, the 5 s grace exists only for a worker that ended; on POSIX the previous `SIGPIPE` disposition is saved and restored, the worker sets `SIG_IGN` itself, closed std descriptors are filled with `/dev/null` so no pipe lands on 0 or 1, every `posix_spawn_file_actions_*` result is checked, `RLIMIT_NOFILE` is raised to what the hard limit allows, `self_path()` uses `_NSGetExecutablePath` on macOS, treats a full `readlink` buffer as truncated and falls back to `argv[0]` through `posix_spawnp` when it is a bare name. (Validated on 2026-10-07 with two mutants of this code: a `std::bad_alloc` thrown on the main thread after the batches of a 3000-zero, 1000-digit run were sent gave "out of memory", exit 2 in 0.13 s with no process left; a worker answering `garbage line` and sleeping gave `parallel worker failed`, exit 2 in 0.06 s.)

- [ ] **Step 1: Protocol encoders, decoders and line reading**

In `main.cpp` replace

```cpp
struct ProcPool;                        // the worker processes (below)
```

with

```cpp
// ---- the worker protocol (docs/superpowers/plans/2026-10-07-parallel-roots.md fixes it): one request or result per
// line, fields separated by one space.  Exact values: integers in hex, fractions num/den in hex (canonical), MPFR numbers
// <prec>:<mantissa hex>:<exponent> from mpfr_get_z_2exp (zero <prec>:0:0; <prec>:inf, <prec>:-inf, <prec>:nan); "-" is absent.
//   main -> worker   JACOBI 1 <n> <alpha> <beta> <cheb> <wide>                    once; wide 1: the -w exponent range
//                    R <from_candidate> <P> <B>  then  <id> <l> <x|->  ...  then  .     a root batch
//                    W <n> <pd> <pw> <Kl> <Kh> <Lp> <Lm>  then n lines  <zc> <zr>  then  <id> <p>  ...  then  .
//   worker -> main   <id> <steps> <x> <c|-> <rho|->  ...  then  .                  root results, in the batch's order
//                    <id> <why> <edge> <S> <wl|-> <wh|->  ...  then  .              weight results
// Task ids count every task sent to workers, consecutively from 0 (a region of one task stays serial and takes no id);
// worker w of K gets tasks w, w + K, ... of a region (JACOBI_WORKER_FAIL_AT).
static std::string hex_z(mpz_srcptr z) { std::string s(mpz_sizeinbase(z, 16) + 2, '\0'); mpz_get_str(&s[0], 16, z); s.resize(strlen(s.c_str())); return s; }
static std::string hex_q(mpq_srcptr q) { return hex_z(mpq_numref(q)) + "/" + hex_z(mpq_denref(q)); }
static std::string enc_f(mpfr_srcptr x) {
    std::string s = std::to_string((long)mpfr_get_prec(x)) + ":";
    if (mpfr_nan_p(x)) return s + "nan";
    if (mpfr_inf_p(x)) return s + (mpfr_sgn(x) > 0 ? "inf" : "-inf");
    if (mpfr_zero_p(x)) return s + "0:0";
    mpz_t m; mpz_init(m); mpfr_exp_t e = mpfr_get_z_2exp(m, x);
    s += hex_z(m) + ":" + std::to_string((long)e); mpz_clear(m);
    return s;
}
static bool read_line(FILE* f, std::string& line) {           // without its '\n'; false at EOF or an unterminated end
    line.clear(); char buf[1 << 16];
    while (fgets(buf, sizeof buf, f)) {
        line += buf;
        if (line.back() == '\n') { line.pop_back(); return true; }
    }
    return false;
}
struct Fields {                         // the fields of one line, consumed left to right; ok stays false after a bad one
    std::string line; size_t pos = 0; bool ok = true;
    explicit Fields(const std::string& l) : line(l) {}
    std::string next() {                                       // "" after the end (every field is non-empty)
        if (pos > line.size()) { ok = false; return ""; }
        size_t e = line.find(' ', pos); if (e == std::string::npos) e = line.size();
        std::string f = line.substr(pos, e - pos); pos = e + 1;
        if (f.empty()) ok = false;
        return f;
    }
    bool done() { if (pos <= line.size()) ok = false; return ok; }   // nothing may follow the last field
    long num(long lo, long hi) { std::string f = next(); long v = 0; if (!f.empty() && !parse_long(f.c_str(), lo, hi, &v)) ok = false; return v; }
    void z(mpz_t out) { std::string f = next(); if (!f.empty() && mpz_set_str(out, f.c_str(), 16) != 0) ok = false; }
    void q(mpq_t out) {
        std::string f = next(); size_t s = f.find('/');
        if (f.empty()) return;
        if (s == std::string::npos || s == 0 || s + 1 >= f.size() || mpz_set_str(mpq_numref(out), f.substr(0, s).c_str(), 16) != 0
            || mpz_set_str(mpq_denref(out), f.substr(s + 1).c_str(), 16) != 0 || mpz_sgn(mpq_denref(out)) <= 0) { ok = false; return; }
        mpq_canonicalize(out);
    }
    void f(mpfr_t out) {                                       // sets out's precision; the value is exact
        std::string s = next(); if (s.empty()) return;
        size_t c1 = s.find(':'); long prec;
        if (c1 == std::string::npos || !parse_long(s.substr(0, c1).c_str(), MPFR_PREC_MIN, MPFR_PREC_MAX, &prec)) { ok = false; return; }
        mpfr_set_prec(out, (mpfr_prec_t)prec);
        std::string rest = s.substr(c1 + 1);
        if (rest == "nan") { mpfr_set_nan(out); return; }
        if (rest == "inf") { mpfr_set_inf(out, 1); return; }
        if (rest == "-inf") { mpfr_set_inf(out, -1); return; }
        size_t c2 = rest.find(':'); long e;
        if (c2 == std::string::npos || !parse_long(rest.substr(c2 + 1).c_str(), LONG_MIN, LONG_MAX, &e)) { ok = false; return; }
        mpz_t m; mpz_init(m);
        if (mpz_set_str(m, rest.substr(0, c2).c_str(), 16) != 0 || mpz_sizeinbase(m, 2) > (size_t)prec) ok = false;
        else if (mpz_sgn(m) == 0) mpfr_set_ui(out, 0, MPFR_RNDN);
        else if (mpfr_set_z_2exp(out, m, (mpfr_exp_t)e, MPFR_RNDN) != 0) ok = false;
        mpz_clear(m);
    }
};

struct ProcPool;                        // the worker processes (below)
```

- [ ] **Step 2: Worker mode**

In `main.cpp` replace

```cpp
struct Parallel {                       // the backend of the all-roots regions
```

with

```cpp
// --worker: serves root and weight batches on stdin/stdout until EOF, writing only protocol data to stdout.  Exit 2
// after its own message (a protocol error; out of memory through out_of_memory), 3 at JACOBI_WORKER_FAIL_AT (test-only,
// no message), 0 at EOF.  The Newton table of the most recent precision is kept, no other.  A worker dies with the main
// process: Windows through the job object it was assigned to; Linux by PR_SET_PDEATHSIG; other POSIX systems when it
// sees a new parent between two tasks (and, idle, at the EOF on stdin); under JACOBI_PARALLEL_NO_JOB none of this: it
// ends its batch and finds the pipe gone.
// JACOBI_PARALLEL_NO_JOB (test-only): the workers are not tied to the main process's lifetime (Windows: no job object;
// Linux: no PR_SET_PDEATHSIG; other POSIX: no parent check), so that a test which kills the main process can see what
// the workers hold of its handles (stderr, nothing else); with the tie they die with it, whatever they hold.
static bool workers_untied() { const char* s = getenv("JACOBI_PARALLEL_NO_JOB"); return s && *s; }
[[noreturn]] static void worker_error(const char* what) { errorf("worker: %s\n", what); exit(2); }
static void read_batch(std::vector<std::string>& items) {    // the lines up to the end marker
    items.clear(); std::string line;
    while (read_line(stdin, line) && line != ".") items.push_back(line);
    if (line != ".") worker_error("truncated batch");
}
static int worker_main() {
#ifdef _WIN32
    _setmode(_fileno(stdin), _O_BINARY); _setmode(_fileno(stdout), _O_BINARY);
    auto orphaned = []() { return false; };
#else
    signal(SIGPIPE, SIG_IGN);                                  // the main process gone: a failed write, not a signal
    bool tied = !workers_untied();
#ifdef __linux__
    if (tied) prctl(PR_SET_PDEATHSIG, SIGKILL);
#endif
    pid_t parent = getppid();
    auto orphaned = [parent, tied]() { return tied && getppid() != parent; };
#endif
    long fail_at = -1; if (const char* s = getenv("JACOBI_WORKER_FAIL_AT")) if (!parse_long(s, 0, LONG_MAX, &fail_at)) fail_at = -1;
    std::string line;
    if (!read_line(stdin, line)) return 0;
    Fields h(line);
    if (h.next() != "JACOBI" || h.next() != "1") worker_error("protocol version mismatch");
    long n = h.num(2, LONG_MAX / 4); mpq_t aq, bq; mpq_inits(aq, bq, NULL); h.q(aq); h.q(bq);
    long cheb = h.num(-1, 1), wide = h.num(0, 1);
    if (!h.done() || mpq_cmp_si(aq, -1, 1) <= 0 || mpq_cmp_si(bq, -1, 1) <= 0) worker_error("bad header");
    if (wide) wide_exponent_range();
    Problem pr(n, aq, bq); mpq_clears(aq, bq, NULL);
    if (pr.cheb != cheb) worker_error("bad header");
    std::unique_ptr<Newton> N; mpfr_prec_t NP = 0;
    std::vector<std::string> items; std::string out; Root r;
    while (read_line(stdin, line)) {
        Fields b(line); std::string kind = b.next(); out.clear();
        if (kind == "R") {
            long from_candidate = b.num(0, 1), P = b.num(0, MPFR_PREC_MAX), B = b.num(0, LONG_MAX);
            if (!b.done() || (from_candidate && P == 0)) worker_error("bad root batch");
            read_batch(items);
            if (from_candidate) pr.start_values();
            if (P > 0 && NP != (mpfr_prec_t)P) { N.reset(new Newton(pr.co, (mpfr_prec_t)P)); NP = (mpfr_prec_t)P; }
            for (const std::string& it : items) {
                Fields f(it); long id = f.num(0, LONG_MAX), l = f.num(0, n - 1); int steps = 0;
                if (from_candidate) { if (f.next() != "-") f.ok = false; } else f.f(r.x);
                if (!f.done()) worker_error("bad root task");
                if (id == fail_at) exit(3);
                if (orphaned()) _Exit(2);
                root_task(pr, N.get(), l, from_candidate != 0, (mpfr_prec_t)P, (unsigned long)B, r, steps);
                out += std::to_string(id) + " " + std::to_string(steps) + " " + enc_f(r.x) + " "
                     + (B > 0 ? hex_q(r.c) + " " + hex_q(r.rho) : std::string("- -")) + "\n";
            }
        } else if (kind == "W") {
            long wn = b.num(1, LONG_MAX / 4), pd = b.num(MPFR_PREC_MIN, MPFR_PREC_MAX), pw = b.num(MPFR_PREC_MIN, MPFR_PREC_MAX);
            mpfr_t Kl, Kh, wl, wh, S; mpfr_inits2(MPFR_PREC_MIN, Kl, Kh, (mpfr_ptr)0); b.f(Kl); b.f(Kh);
            mpq_t Lp, Lm; mpq_inits(Lp, Lm, NULL); b.q(Lp); b.q(Lm);
            if (!b.done() || wn != n) worker_error("bad weight pass");
            MpfrVec zc, zr; zc.init((size_t)n, (mpfr_prec_t)pd); zr.init((size_t)n, 64);
            for (long q = 0; q < n; q++) {
                if (!read_line(stdin, line)) worker_error("truncated weight pass");
                Fields f(line); f.f(zc[q]); f.f(zr[q]);
                if (!f.done() || mpfr_get_prec(zc[q]) != (mpfr_prec_t)pd || mpfr_get_prec(zr[q]) != 64) worker_error("bad center");
            }
            read_batch(items);
            mpfr_inits2((mpfr_prec_t)pw, wl, wh, (mpfr_ptr)0); mpfr_init2(S, 64);
            for (const std::string& it : items) {
                Fields f(it); long id = f.num(0, LONG_MAX), p = f.num(0, n - 1);
                if (!f.done()) worker_error("bad weight task");
                if (id == fail_at) exit(3);
                if (orphaned()) _Exit(2);
                bool edge;
                int why = weight_product(p, n, zc.v.get(), zr.v.get(), Kl, Kh, Lp, Lm, (mpfr_prec_t)pd, (mpfr_prec_t)pw, wl, wh, S, &edge);
                out += std::to_string(id) + " " + std::to_string(why) + " " + (edge ? "1 " : "0 ") + enc_f(S) + " "
                     + (why == WT_OK ? enc_f(wl) + " " + enc_f(wh) : std::string("- -")) + "\n";
            }
            mpfr_clears(Kl, Kh, wl, wh, S, (mpfr_ptr)0); mpq_clears(Lp, Lm, NULL);
        } else worker_error("unknown command");
        out += ".\n";
        if (fwrite(out.data(), 1, out.size(), stdout) != out.size() || fflush(stdout) != 0) return 2;   // the main process is gone
    }
    return 0;
}

struct Parallel {                       // the backend of the all-roots regions
```

- [ ] **Step 3: `ProcPool`**

In `main.cpp` replace the Task 2 stubs

```cpp
struct ProcPool {};                     // Task 4
Parallel::~Parallel() {}
void Parallel::finish() { pool.reset(); }
ProcPool& Parallel::workers() { return *pool; }
void Parallel::roots_by_processes(const std::vector<size_t>& js, bool from_candidate, mpfr_prec_t P, unsigned long B) {
    std::unique_ptr<Newton> N; if (from_candidate || P > 0) N.reset(new Newton(pr.co, P));
    for (size_t t = 0; t < js.size(); t++) root_task(pr, N.get(), idx[js[t]], from_candidate, P, B, roots[js[t]], steps[js[t]]);
}
void Parallel::weights_by_processes(const WeightCtx& c, size_t nw, Weight* wts, mpfr_t* S, char* edge) {
    for (size_t t = 0; t < nw; t++) weight_task(c, (long)t, wts[t], S[t], edge[t]);
}
```

with

```cpp
// K worker processes: this executable with --worker, a pipe to its stdin and one from its stdout, stderr inherited.
// Started one after the other (about 10 ms each); a worker inherits exactly its three standard handles (Windows:
// PROC_THREAD_ATTRIBUTE_HANDLE_LIST; POSIX: the main process's pipe ends are FD_CLOEXEC) and dies with the main process
// (Windows: a job object with KILL_ON_JOB_CLOSE; POSIX: see worker_main; neither under the test-only
// JACOBI_PARALLEL_NO_JOB, workers_untied).  The pipes are raw OS handles, not FILE*
// streams, so no CRT stream limit caps -j.  The main process writes every worker's batch, then reads every worker's
// results, in the order the tasks were dealt out; a worker reads its whole batch before it computes, and writes all
// results after it, so neither side ever blocks the other.  A worker that ends early stops the run: the others are
// terminated, "parallel worker failed" is printed unless the worker ended with code 2 after its own message (it gets
// 5 s to end), exit 2; a malformed answer is the same, the worker killed at once.  The pool ends before the output
// stage (Parallel::finish: every stdin closed, exit 0 at the EOF, waited for; POSIX: SIGPIPE restored) or, unwinding
// an out-of-memory exception in the middle of a region, by the destructor, which terminates the workers.
struct ProcPool {
    struct Pipe {                       // one end of a worker's pipe in the main process, raw OS I/O with read-ahead
#ifdef _WIN32
        HANDLE h = INVALID_HANDLE_VALUE;
        bool valid() const { return h != INVALID_HANDLE_VALUE; }
        size_t read(char* p, size_t n) { DWORD k = 0; return ReadFile(h, p, (DWORD)n, &k, NULL) ? k : 0; }   // 0: EOF (or an error)
        bool write(const char* p, size_t n) {
            while (n) { DWORD k = 0; if (!WriteFile(h, p, (DWORD)std::min<size_t>(n, 1u << 20), &k, NULL)) return false; p += k; n -= k; }
            return true;
        }
        void close() { if (valid()) CloseHandle(h); h = INVALID_HANDLE_VALUE; }
#else
        int h = -1;
        bool valid() const { return h >= 0; }
        size_t read(char* p, size_t n) { for (;;) { ssize_t k = ::read(h, p, n); if (k >= 0) return (size_t)k; if (errno != EINTR) return 0; } }
        bool write(const char* p, size_t n) {
            while (n) { ssize_t k = ::write(h, p, n); if (k < 0) { if (errno == EINTR) continue; return false; } p += k; n -= (size_t)k; }
            return true;
        }
        void close() { if (valid()) ::close(h); h = -1; }
#endif
        std::string buf; size_t pos = 0;                       // read ahead, consumed up to pos
        bool line(std::string& out) {                          // the next line without its '\n'; false at EOF (an unterminated tail is dropped)
            size_t from = pos;
            for (;;) {
                size_t nl = buf.find('\n', from);
                if (nl != std::string::npos) { out.assign(buf, pos, nl - pos); pos = nl + 1; return true; }
                buf.erase(0, pos); pos = 0; from = buf.size();
                char chunk[1 << 16]; size_t got = read(chunk, sizeof chunk);
                if (got == 0) return false;
                buf.append(chunk, got);
            }
        }
    };
    struct W { Pipe to, from;
#ifdef _WIN32
        HANDLE proc = NULL;
#else
        pid_t pid = -1;
#endif
    };
    std::vector<W> w; long next_id = 0; bool busy = false;     // busy: a region is in flight
#ifdef _WIN32
    HANDLE job = NULL;
#else
    void (*old_sigpipe)(int) = SIG_DFL;
#endif
    ProcPool(size_t K, const std::string& header) {
#ifdef _WIN32
        if (!workers_untied()) {                               // the job object is closed with our last handle, i.e. when we end: kills the workers
            job = CreateJobObjectW(NULL, NULL);
            JOBOBJECT_EXTENDED_LIMIT_INFORMATION li = {}; li.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
            if (job && !SetInformationJobObject(job, JobObjectExtendedLimitInformation, &li, sizeof li)) { CloseHandle(job); job = NULL; }
        }
#else
        for (int fd = 0; fd < 3; fd++) if (fcntl(fd, F_GETFD) < 0) open("/dev/null", O_RDWR);   // a closed std fd (lands on it): the pipes stay above 2
        struct rlimit rl;                                      // two descriptors per worker: raise the soft limit if it allows
        if (getrlimit(RLIMIT_NOFILE, &rl) == 0 && rl.rlim_cur < 2 * K + 16) { rl.rlim_cur = std::min<rlim_t>(rl.rlim_max, 2 * K + 16); setrlimit(RLIMIT_NOFILE, &rl); }
        old_sigpipe = signal(SIGPIPE, SIG_IGN);                // a dead worker: EPIPE on the write, not a signal (restored at the end)
#endif
        for (size_t i = 0; i < K; i++) {
            W wi;
            if (!spawn(wi)) { errorf("cannot start a worker process\n"); for (size_t j = 0; j < i; j++) kill(j); exit(2); }
            w.push_back(wi);
        }
        for (size_t i = 0; i < K; i++) send(i, header + "\n");
    }
    ~ProcPool() {
        for (size_t i = 0; i < w.size(); i++) { if (busy) kill(i); w[i].to.close(); w[i].from.close(); }   // idle: EOF on stdin, exit 0
        for (W& wi : w) wait(wi);
#ifdef _WIN32
        if (job) CloseHandle(job);
#else
        signal(SIGPIPE, old_sigpipe);
#endif
    }
    ProcPool(const ProcPool&) = delete; ProcPool& operator=(const ProcPool&) = delete;
    void send(size_t i, const std::string& s) { if (!w[i].to.write(s.data(), s.size())) fail(i, true); }
    [[noreturn]] void fail(size_t i, bool ended) {           // ended (EOF, a refused write): its exit code decides the message; a bad answer: killed
        busy = false;
        for (size_t j = 0; j < w.size(); j++) if (j != i) kill(j);
        int code = -1;
        if (ended) { w[i].to.close(); code = finish(i, 5000); } else kill(i);
        if (code != 2) errorf("parallel worker failed\n");
        exit(2);
    }
#ifdef _WIN32
    static std::wstring self_path() {
        std::wstring p(MAX_PATH, L'\0');
        for (;;) {
            DWORD len = GetModuleFileNameW(NULL, &p[0], (DWORD)p.size());
            if (len == 0) return L"";
            if (len < p.size()) { p.resize(len); return p; }
            p.resize(p.size() * 2);
        }
    }
    bool spawn(W& wi) {
        SECURITY_ATTRIBUTES sa = { sizeof sa, NULL, TRUE };
        HANDLE in_r, in_w, out_r, out_w, err = NULL;
        if (!CreatePipe(&in_r, &in_w, &sa, 0)) return false;
        if (!CreatePipe(&out_r, &out_w, &sa, 0)) { CloseHandle(in_r); CloseHandle(in_w); return false; }
        SetHandleInformation(in_w, HANDLE_FLAG_INHERIT, 0); SetHandleInformation(out_r, HANDLE_FLAG_INHERIT, 0);
        HANDLE e = GetStdHandle(STD_ERROR_HANDLE);           // the worker's stderr is ours (an inheritable duplicate)
        if (e != NULL && e != INVALID_HANDLE_VALUE) DuplicateHandle(GetCurrentProcess(), e, GetCurrentProcess(), &err, 0, TRUE, DUPLICATE_SAME_ACCESS);
        HANDLE inherit[3] = { in_r, out_w, err };            // the only handles the worker gets
        SIZE_T size = 0; InitializeProcThreadAttributeList(NULL, 1, 0, &size);
        std::vector<char> mem(size); LPPROC_THREAD_ATTRIBUTE_LIST al = (LPPROC_THREAD_ATTRIBUTE_LIST)mem.data();
        bool listed = size > 0 && InitializeProcThreadAttributeList(al, 1, 0, &size);
        bool ok = listed && UpdateProcThreadAttribute(al, 0, PROC_THREAD_ATTRIBUTE_HANDLE_LIST, inherit, (err ? 3 : 2) * sizeof(HANDLE), NULL, NULL);
        STARTUPINFOEXW si = {}; si.StartupInfo.cb = sizeof si; si.StartupInfo.dwFlags = STARTF_USESTDHANDLES; si.lpAttributeList = al;
        si.StartupInfo.hStdInput = in_r; si.StartupInfo.hStdOutput = out_w; si.StartupInfo.hStdError = err;
        PROCESS_INFORMATION pi = {};
        std::wstring exe = self_path(), cmd = L"\"" + exe + L"\" --worker";
        ok = ok && !exe.empty() && CreateProcessW(exe.c_str(), &cmd[0], NULL, NULL, TRUE, CREATE_SUSPENDED | EXTENDED_STARTUPINFO_PRESENT,
                                                  NULL, NULL, &si.StartupInfo, &pi);
        if (listed) DeleteProcThreadAttributeList(al);
        CloseHandle(in_r); CloseHandle(out_w); if (err) CloseHandle(err);
        if (!ok) { CloseHandle(in_w); CloseHandle(out_r); return false; }
        if (job) AssignProcessToJobObject(job, pi.hProcess);   // best effort (refused by a host whose job forbids nesting)
        ResumeThread(pi.hThread); CloseHandle(pi.hThread); wi.proc = pi.hProcess;
        wi.to.h = in_w; wi.from.h = out_r;
        return true;
    }
    void kill(size_t i) { if (w[i].proc) { TerminateProcess(w[i].proc, 1); WaitForSingleObject(w[i].proc, INFINITE); } }
    int finish(size_t i, DWORD ms) {                           // its exit code once it ends (terminated after ms)
        if (!w[i].proc) return -1;
        if (WaitForSingleObject(w[i].proc, ms) != WAIT_OBJECT_0) kill(i);
        DWORD code = 1; GetExitCodeProcess(w[i].proc, &code); return (int)code;
    }
    static void wait(W& wi) { if (wi.proc) { WaitForSingleObject(wi.proc, INFINITE); CloseHandle(wi.proc); wi.proc = NULL; } }
#else
    static std::string self_path() {
#ifdef __APPLE__
        uint32_t size = 0; _NSGetExecutablePath(NULL, &size); std::string p(size + 1, '\0');
        if (size > 0 && _NSGetExecutablePath(&p[0], &size) == 0) { p.resize(strlen(p.c_str())); return p; }
#else
        char buf[4096]; ssize_t len = readlink("/proc/self/exe", buf, sizeof buf);
        if (len > 0 && (size_t)len < sizeof buf) return std::string(buf, (size_t)len);   // a full buffer may be truncated
#endif
        return g_argv0 ? std::string(g_argv0) : std::string();   // no /proc: argv[0] (a bare name is searched on PATH)
    }
    bool spawn(W& wi) {
        int in[2], out[2];
        if (pipe(in) != 0) return false;
        if (pipe(out) != 0) { ::close(in[0]); ::close(in[1]); return false; }
        fcntl(in[1], F_SETFD, FD_CLOEXEC); fcntl(out[0], F_SETFD, FD_CLOEXEC);   // our ends: for no child
        std::string exe = self_path(); char arg[] = "--worker"; char* argv[] = { &exe[0], arg, NULL };
        posix_spawn_file_actions_t fa; int rc = posix_spawn_file_actions_init(&fa);
        if (rc == 0) {
            if (rc == 0) rc = posix_spawn_file_actions_adddup2(&fa, in[0], 0);
            if (rc == 0) rc = posix_spawn_file_actions_adddup2(&fa, out[1], 1);
            if (rc == 0) rc = posix_spawn_file_actions_addclose(&fa, in[0]);    // above 2: see the constructor
            if (rc == 0) rc = posix_spawn_file_actions_addclose(&fa, out[1]);
            if (rc == 0) rc = exe.empty() ? -1 : exe.find('/') == std::string::npos
                           ? posix_spawnp(&wi.pid, exe.c_str(), &fa, NULL, argv, environ) : posix_spawn(&wi.pid, exe.c_str(), &fa, NULL, argv, environ);
            posix_spawn_file_actions_destroy(&fa);
        }
        ::close(in[0]); ::close(out[1]);                       // the child's ends
        if (rc != 0) { ::close(in[1]); ::close(out[0]); wi.pid = -1; return false; }
        wi.to.h = in[1]; wi.from.h = out[0];
        return true;
    }
    void kill(size_t i) { if (w[i].pid > 0) { ::kill(w[i].pid, SIGKILL); int st = 0; waitpid(w[i].pid, &st, 0); w[i].pid = -1; } }
    int finish(size_t i, int ms) {                             // its exit code once it ends (killed after ms)
        int st = 0; if (w[i].pid <= 0) return -1;
        for (int t = 0; t < ms; t += 10) {
            if (waitpid(w[i].pid, &st, WNOHANG) == w[i].pid) { w[i].pid = -1; return WIFEXITED(st) ? WEXITSTATUS(st) : -1; }
            usleep(10000);
        }
        kill(i); return -1;
    }
    static void wait(W& wi) { if (wi.pid > 0) { int st = 0; waitpid(wi.pid, &st, 0); wi.pid = -1; } }
#endif
    // a root region: worker i gets the tasks i, i + K, ... and answers them in that order
    void roots(const std::vector<size_t>& js, bool from_candidate, mpfr_prec_t P, unsigned long B, const std::vector<long>& idx, Root* roots, int* steps) {
        size_t K = std::min(w.size(), js.size()); busy = true;
        for (size_t i = 0; i < K; i++) {
            std::string batch = "R " + std::string(from_candidate ? "1 " : "0 ") + std::to_string((long)P) + " " + std::to_string(B) + "\n";
            for (size_t t = i; t < js.size(); t += K) {
                size_t j = js[t];
                batch += std::to_string(next_id + (long)t) + " " + std::to_string(idx[j]) + " " + (from_candidate ? std::string("-") : enc_f(roots[j].x)) + "\n";
            }
            send(i, batch + ".\n");
        }
        std::string line;
        for (size_t i = 0; i < K; i++) {
            for (size_t t = i; t < js.size(); t += K) {
                if (!w[i].from.line(line)) fail(i, true);
                Fields f(line); size_t j = js[t];
                long id = f.num(0, LONG_MAX), s = f.num(0, INT_MAX); if (id != next_id + (long)t) f.ok = false;
                f.f(roots[j].x);
                if (B > 0) { f.q(roots[j].c); f.q(roots[j].rho); if (mpq_sgn(roots[j].rho) < 0) f.ok = false; }
                else if (f.next() != "-" || f.next() != "-") f.ok = false;
                if (!f.done()) fail(i, false);
                if (B > 0) roots[j].B = B;
                steps[j] = from_candidate ? (int)s : steps[j] + (int)s;
            }
            if (!w[i].from.line(line)) fail(i, true);
            if (line != ".") fail(i, false);
        }
        next_id += (long)js.size(); busy = false;
    }
    // a weight pass: the context (all n centers) to every worker, then its positions
    void weights(const WeightCtx& c, size_t nw, Weight* wts, mpfr_t* S, char* edge) {
        size_t K = std::min(w.size(), nw); busy = true;
        std::string ctx = "W " + std::to_string(c.n) + " " + std::to_string((long)c.pd) + " " + std::to_string((long)c.pw) + " "
                        + enc_f(c.Kl) + " " + enc_f(c.Kh) + " " + hex_q(c.Lp) + " " + hex_q(c.Lm) + "\n";
        for (long q = 0; q < c.n; q++) ctx += enc_f(c.zc[q]) + " " + enc_f(c.zr[q]) + "\n";
        for (size_t i = 0; i < K; i++) {
            std::string batch = ctx;
            for (size_t t = i; t < nw; t += K) batch += std::to_string(next_id + (long)t) + " " + std::to_string((long)t) + "\n";
            send(i, batch + ".\n");
        }
        std::string line; mpfr_t wl, wh; mpfr_inits2(c.pw, wl, wh, (mpfr_ptr)0);
        for (size_t i = 0; i < K; i++) {
            for (size_t t = i; t < nw; t += K) {
                if (!w[i].from.line(line)) fail(i, true);
                Fields f(line);
                long id = f.num(0, LONG_MAX), why = f.num(WT_OK, WT_VECTOR), e = f.num(0, 1); if (id != next_id + (long)t) f.ok = false;
                f.f(S[t]); if (mpfr_get_prec(S[t]) != 64) f.ok = false;
                if (why == WT_OK) {
                    f.f(wl); f.f(wh);
                    if (!f.ok || mpfr_get_prec(wl) != c.pw || mpfr_get_prec(wh) != c.pw || !mpfr_regular_p(wl) || !mpfr_regular_p(wh)) f.ok = false;
                    else { mpfr_get_q(wts[t].lo, wl); mpfr_get_q(wts[t].hi, wh); }
                } else if (f.next() != "-" || f.next() != "-") f.ok = false;
                if (!f.done()) fail(i, false);
                wts[t].why = (int)why; edge[t] = (char)e;
            }
            if (!w[i].from.line(line)) fail(i, true);
            if (line != ".") fail(i, false);
        }
        mpfr_clears(wl, wh, (mpfr_ptr)0);
        next_id += (long)nw; busy = false;
    }
};
Parallel::~Parallel() {}
void Parallel::finish() { pool.reset(); }
ProcPool& Parallel::workers() {
    if (!pool) {
        std::string h = std::string(PROTOCOL) + " " + std::to_string(pr.co.n) + " " + hex_q(pr.a) + " " + hex_q(pr.b) + " "
                      + std::to_string(pr.cheb) + (wide ? " 1" : " 0");
        pool.reset(new ProcPool(K, h));
    }
    return *pool;
}
void Parallel::roots_by_processes(const std::vector<size_t>& js, bool from_candidate, mpfr_prec_t P, unsigned long B) {
    workers().roots(js, from_candidate, P, B, idx, roots, steps);
}
void Parallel::weights_by_processes(const WeightCtx& c, size_t nw, Weight* wts, mpfr_t* S, char* edge) {
    workers().weights(c, nw, wts, S, edge);
}
```

Known blind spot (accepted): the `edge` field of a weight result is merged into `edge[t]` but no test case observes a wrong value (a mutant storing 0 passed every case in the first review); `edge` only matters when the extreme zero's enclosure reaches ±1 with a finite S, which no known input produces. Say so in the report.

- [ ] **Step 4: Dispatch `--worker` in `start()`**

In `main.cpp` replace

```
    g_argv0 = argc > 0 ? argv[0] : NULL;
    try { return run(argc, argv); }
```

with

```
    g_argv0 = argc > 0 ? argv[0] : NULL;
    try { return argc >= 2 && !strcmp(argv[1], "--worker") ? worker_main() : run(argc, argv); }
```

- [ ] **Step 5: Build, then try the protocol by hand**

```bash
export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/ninja/win/x64:$PATH"
cmake --build cmake-build-release 2>&1 | grep -i "warning\|error"; cmake --build cmake-build-ts 2>&1 | grep -i "warning\|error"
printf 'JACOBI 1 5 0/1 0/1 0 0\nR 1 100 0\n0 0 -\n1 1 -\n.\n' | cmake-build-release/JacobiRoots.exe --worker; echo "rc=$?"
JACOBI_PARALLEL=process cmake-build-release/JacobiRoots.exe -n 10 -d 30 -j 3; echo "rc=$?"
JACOBI_PARALLEL=process cmake-build-release/JacobiRoots.exe -n 10 -d 30 -j 3 -w -q; echo "rc=$?"
JACOBI_PARALLEL=process JACOBI_WORKER_FAIL_AT=0 cmake-build-release/JacobiRoots.exe -n 6 -d 10 -j 2; echo "rc=$?"
time (JACOBI_PARALLEL=process cmake-build-release/JacobiRoots.exe -n 2048 -d 10 -q -j 1024; echo "rc=$?")
```

Expected: the worker prints two result lines `0 2 100:<hex>:-100 - -`, `1 2 ...`, then `.`, `rc=0`; the two runs print the same roots as `cmake-build-release/JacobiRoots.exe -n 10 -d 30` (compare with the golden `tests/golden/legendre_n10_d30.txt`) and exit 0; `parallel worker failed`, `rc=2`; the 1024-worker run exits 0 after about 6 s (start-up, sequential). If the worker hangs, the end marker or the binary mode is wrong; if the main process reports `parallel worker failed`, run the worker by hand with the batch the main process sends (add a temporary `fputs(batch.c_str(), stderr)` in `ProcPool::roots`, remove it afterwards).

- [ ] **Step 6: Run the parallel tests and the full suite on both builds**

```bash
python -m unittest tests.test_parallel -v 2>&1 | tail -20
python -m unittest discover -s tests -t . 2>&1 | tail -3
JACOBI_EXE=cmake-build-ts/JacobiRoots.exe python -m unittest discover -s tests -t . 2>&1 | tail -3
```

Expected: every `test_parallel` test passes on the normal build but the skipped `test_thread_backend` (`test_process_backend`: every case and `j` byte-identical to `-j 1`; `test_worker_failure_exits_2`: both ids; `test_default_j_above_the_threshold_is_the_serial_output`: the worker failure at task 0 proves the process backend at the default `-j`; `test_max_j_starts_1024_workers`: 300 workers, about 2 s (the 1024-worker case needs `JACOBI_PARALLEL_MAX_J=1`: about 6 s and 5 GB); `test_killed_main_process_takes_its_workers_along`: both pipes reach EOF within 0.1 s of the kill; `test_untied_workers_hold_only_stderr_of_the_main_process`: stdout reaches EOF within about 0.1 s of the kill, stderr one to three seconds later, when the workers have finished their candidates (0.011 s and 2.4 s on the loaded 2026-10-07 machine); `test_closed_stdout_behaves_as_in_a_serial_run`). The full suite: `Ran 106 tests` (91 before, 1 in `test_cli`, 14 in `test_parallel`), `OK (skipped=2)` on the normal build (about 50 s) and `OK (skipped=1)` on the thread-safe build (about 60 s).

- [ ] **Step 7: Commit**

```bash
git add main.cpp
git commit -m "Add the worker-process backend: --worker, the line protocol over raw pipes, ProcPool (Win32 job object and handle list; POSIX spawn)" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 5: The benchmark script and the threshold calibration

**Files:**
- Create: `tests/benchmark_parallel.py`
- Modify: `main.cpp` (the two constants and their comment)

- [ ] **Step 1: Create `tests/benchmark_parallel.py`**

```python
"""Timings of the parallel all-roots backends (-j): the threshold calibration and the speedup grid of docs/related-work.md.

Run: python -m tests.benchmark_parallel --calibrate [--thread-exe cmake-build-ts/JacobiRoots.exe] [--runs 5]
     python -m tests.benchmark_parallel --grid [--thread-exe ...] [--max-seconds 300] [--runs 2]
Every run is a fresh process with -q; a case's time is the minimum wall time of --runs samples.  The process backend
uses the harness's executable (JACOBI_EXE or discovery), the thread backend the one given with --thread-exe (a build
linked against a thread-safe MPFR, docs/verification.md); without it the thread columns are skipped.  Backends are
forced with JACOBI_PARALLEL, so the thresholds in the program do not interfere.  Speed-ups are over the normal build's
-j 1 time; the grid also shows the thread build's own -j 1 time, since on MinGW its emulated TLS makes every MPFR
operation slower (about 1.3x in serial on the 2026-10-07 machine; native TLS on Linux has no such cost).  Output:
Markdown tables on stdout.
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
GRID = [(n, d, params, w) for n in (1000, 3000, 10000) for d in (16, 100, 1000) for params in (GENERAL, []) for w in (False, True)]
JOBS = (2, 4, 8, 16)


def work(n, d, params):
    """cnt * n * T as run() estimates it (T without the extra bits of clustered zeros)."""
    cnt = n if params else n // 2
    return cnt * n * (math.ceil(d * 3.3219280948873626) + 32)


def label(params):
    return 'a=1/2 b=-1/3' if params else 'Legendre'


def timed(executable, args, env, runs, timeout):
    """The minimum wall time of runs fresh processes; raises if one fails."""
    best = None
    for _ in range(runs):
        begin = time.perf_counter()
        r = subprocess.run([executable, *args, '-q'], capture_output=True, text=True, encoding='utf-8',
                           errors='replace', env={**os.environ, **env}, timeout=timeout)
        elapsed = time.perf_counter() - begin
        if r.returncode != 0:
            raise RuntimeError('%s %s: exit %d\n%s' % (executable, ' '.join(args), r.returncode, r.stderr))
        best = elapsed if best is None else min(best, elapsed)
    return best


def backends(args):
    yield 'process', exe(), {'JACOBI_PARALLEL': 'process'}
    if args.thread_exe:
        yield 'thread', str(pathlib.Path(args.thread_exe).resolve()), {'JACOBI_PARALLEL': 'thread'}


def crossover(samples):
    """The smallest work W such that every case with work >= W gains at least 10% over serial; None if the largest does not.

    samples: (work, serial, parallel) triples in any order (the calibration list is grouped by family, not sorted).
    """
    best = None
    for w, serial, t in sorted(samples, reverse=True):
        if t <= 0.9 * serial:
            best = w
        else:
            break
    return best


def calibrate(args):
    names = [name for name, _, _ in backends(args)]
    print('| n | d | parameters | work | serial | ' + ' | '.join('%s -j 16 (speedup)' % name for name in names) + ' |')
    print('|---|---|---|---|---|' + '---|' * len(names))
    samples = {name: [] for name in names}
    for n, d, params in sorted(CALIBRATION, key=lambda c: work(*c)):
        base = ['-n', str(n), '-d', str(d), *params]
        serial = timed(exe(), base + ['-j', '1'], {'JACOBI_PARALLEL': 'serial'}, args.runs, args.timeout)
        cells = []
        for name, executable, env in backends(args):
            t = timed(executable, base + ['-j', '16'], env, args.runs, args.timeout)
            cells.append('%.4f s (%.2fx)' % (t, serial / t))
            samples[name].append((work(n, d, params), serial, t))
        print('| %d | %d | %s | %.3g | %.4f s | %s |' % (n, d, label(params), work(n, d, params), serial, ' | '.join(cells)))
    for name in names:
        w = crossover(samples[name])
        if w is None:
            print('%s: the largest case did not gain 10%%; raise the constant above the largest work measured' % name)
        else:
            suggested = 2 * w
            digits = 10 ** (len('%d' % suggested) - 1)
            serial_ms = 1000 * min(serial for ww, serial, _ in samples[name] if ww == w)
            print('%s: crossover at work %.3g (%.0f ms of serial work); suggested PAR_MIN_WORK = %.1g (twice, rounded up)'
                  % (name, w, serial_ms, math.ceil(suggested / digits) * digits))


def grid(args):
    names = [name for name, _, _ in backends(args)]
    columns = ['%s -j %d' % (name, j) for name in names for j in JOBS]
    if args.thread_exe:
        columns.insert(len(JOBS), 'thread build -j 1')
    print('| n | d | parameters | -w | serial | ' + ' | '.join(columns) + ' |')
    print('|---|---|---|---|---|' + '---|' * len(columns))
    for n, d, params, w in GRID:
        base = ['-n', str(n), '-d', str(d), *params] + (['-w'] if w else [])
        try:
            serial = timed(exe(), base + ['-j', '1'], {'JACOBI_PARALLEL': 'serial'}, args.runs,
                           args.max_seconds or args.timeout)
        except subprocess.TimeoutExpired:
            print('| %d | %d | %s | %s | not measured (over %g s) |' % (n, d, label(params), 'yes' if w else 'no', args.max_seconds))
            continue
        cells = []
        for name, executable, env in backends(args):
            if name == 'thread':
                t = timed(executable, base + ['-j', '1'], {'JACOBI_PARALLEL': 'serial'}, args.runs, args.timeout)
                cells.append('%.2f s (%.1fx)' % (t, serial / t))
            for j in JOBS:
                t = timed(executable, base + ['-j', str(j)], env, args.runs, args.timeout)
                cells.append('%.2f s (%.1fx)' % (t, serial / t))
        print('| %d | %d | %s | %s | %.2f s | %s |' % (n, d, label(params), 'yes' if w else 'no', serial, ' | '.join(cells)))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--calibrate', action='store_true', help='the small cases that place the serial threshold')
    parser.add_argument('--grid', action='store_true', help='the speedup grid of docs/related-work.md')
    parser.add_argument('--thread-exe', help='an executable linked against a thread-safe MPFR (the thread backend)')
    parser.add_argument('--runs', type=int, default=3, help='samples per case; the minimum counts (default: 3)')
    parser.add_argument('--max-seconds', type=float, default=300, help='grid: skip a row whose serial run exceeds this (0: no limit)')
    parser.add_argument('--timeout', type=float, default=3600, help='seconds allowed per run')
    args = parser.parse_args(argv)
    if not (args.calibrate or args.grid):
        parser.error('choose --calibrate or --grid')
    if args.calibrate:
        calibrate(args)
    if args.grid:
        grid(args)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
```

`crossover()` collects every case first and walks them from the largest work down, so the family order of `CALIBRATION` (general, then Legendre) and its unsorted (n, d) pairs cannot reset the result; the table is printed sorted by work for the same reason.

- [ ] **Step 2: Measure (machine otherwise idle: close CLion's indexing, no other builds)**

```bash
python -m tests.benchmark_parallel --calibrate --thread-exe cmake-build-ts/JacobiRoots.exe --runs 5 2>&1 | tee /c/Users/rezoc/AppData/Local/Temp/jr-parallel-calibrate.txt
```

(Without the thread-safe build, drop `--thread-exe`.) Expected shape: the serial time grows with `work` at roughly 6–8 ns per unit (plus about 12 ms of process start-up); the process backend starts 16 workers one after the other (about 0.1 s in all) and only gains from a few hundred ms of serial work; the thread backend gains from a few tens of ms. A `--runs 2` run on 2026-10-07, on a machine that was not idle, gave: process crossover at work 2.06e7 (135 ms of serial work; -j 16 then 1.2×, 6.2× at 3.7e8), suggested 5e7; thread crossover at 3.3e5 (20 ms), suggested 7e5. A longer run on an idle machine (medians of 5, 2026-10-08) put the crossovers at 1.1e7 (processes, about 180 ms) and 2.4e5 (threads, about 30 ms), which gave the constants now in `main.cpp` (Step 3). Keep the whole output for the report.

- [ ] **Step 3: Confirm the constants**

The constants in `main.cpp` (Task 2 Step 4) already hold the values measured on 2026-10-07/08 on this machine, by the plan's rule (twice the work at which `-j 16` first beat `-j 1` by 10%, rounded up to one significant digit): threads crossed over at work ≈ 2.4e5 (about 30 ms of serial work) and processes at ≈ 1.1e7 (about 180 ms), giving `PAR_MIN_WORK_THREADS = 5e5` and `PAR_MIN_WORK_PROCESSES = 3e7`:

```
// cnt * n * T below which a run stays serial: twice the work at which -j 16 first beat -j 1 by 10% on the 8-core i9
// (tests/benchmark_parallel.py --calibrate, 2026-10-07: threads from about 30 ms of serial work, processes from about 180 ms)
static const double PAR_MIN_WORK_THREADS = 5e5, PAR_MIN_WORK_PROCESSES = 3e7;
```

Compare the script's suggestions with these. If a suggestion differs from the constant by more than a factor of 2, replace the constant with the suggestion (rounded up to one significant digit), update the comment's milliseconds, and say so in the report; otherwise leave the lines as they are.

The two cases of `test_default_j_above_the_threshold_is_the_serial_output` have work 3.6e8 and 1.9e8; if a constant lands above 1e8, lower it to the suggestion's neighbourhood or raise those cases, and update the comment in the test.

- [ ] **Step 4: Rebuild both builds, confirm the default path, run everything, commit**

```bash
export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/ninja/win/x64:$PATH"
cmake --build cmake-build-release 2>&1 | grep -i "warning\|error"; cmake --build cmake-build-ts 2>&1 | grep -i "warning\|error"
time cmake-build-release/JacobiRoots.exe -n 10 -d 30 -q; time cmake-build-release/JacobiRoots.exe -n 1000 -a 1/2 -b -1/3 -d 100 -q
python -m unittest discover -s tests -t . 2>&1 | tail -3
JACOBI_EXE=cmake-build-ts/JacobiRoots.exe python -m unittest discover -s tests -t . 2>&1 | tail -3
git add tests/benchmark_parallel.py main.cpp
git commit -m "Calibrate the serial threshold of -j; add tests/benchmark_parallel.py" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

Expected: the tiny run takes as long as before (serial: no worker start-up visible), the n = 1000 run is several times faster than its serial time (0.7 s against 3.5 s at `-j 1` on 2026-10-07 under load; about 1.2 s serial on an idle machine); both suites OK.

---

### Task 6: Documentation and the speedup tables

**Files:**
- Modify: `docs/certified-jacobi-roots.md`, `docs/verification.md`, `docs/related-work.md`

Note: `master` commit `5872db6` (the 2026-10-07 Legendre-with-weights pass) rewrote the "Parallel roots" item of `docs/related-work.md`; the find text below is that rewritten line.

- [ ] **Step 1: `docs/certified-jacobi-roots.md`, under "Cost and guarantees"**

In `docs/certified-jacobi-roots.md` replace

```
Closely clustered roots and large rational parameters can increase those costs substantially.
```

with

```
Closely clustered roots and large rational parameters can increase those costs substantially.

In all-roots mode the work of the zeros is independent, and `-j N` spreads it over N workers: the candidates, the certificates, every refinement round and, with `-w`, every weight pass. Workers only compute; the main process merges their exact results by index and takes every decision (completeness, digits, ties, refinements) as in a serial run. The results therefore do not depend on `-j` or on the backend: every printed value, radius, status, diagnostic and `-o` file is the same for every `-j`; only the `newton=` and `certificate=` times differ. Workers are threads when the linked MPFR is thread-safe, otherwise worker processes (the same executable) that exchange exact values over pipes and end before the output is printed. `-k` runs, `-j 1` and small runs are serial.
```

- [ ] **Step 2: `docs/verification.md`: the parallel backends**

In `docs/verification.md` replace

```
## Independent numerical verifier
```

with the following, which ends with that same heading (the four-backtick fence below is the plan's; the inserted text contains a three-backtick `text` block):

````
## Parallel backends (`-j`)

`tests/test_parallel.py` checks that all-roots output is byte-identical for every worker count and
backend: every golden command plus a varied set (α near −1, large α, α ≠ β, odd and even n, a
rounding tie, fixed `-B` runs, `-w` runs that need tiers and ladder rounds, `-o` files) at `-j 1`
and at `-j 2`, `3`, `16`, comparing stdout with the timings normalized, stderr, the exit code and the
`-o` file; the default `-j` above the size threshold (a 1000-zero run, where the backend engages)
and below it (serial); the failure paths; `-j` with `-k`; the usage line; worker counts beyond the
C runtime's 512-stream limit (300 worker processes on a run with 300 zeros in every run of the
suite; the documented maximum `-j 1024`, 1,025 processes and about 5 GB for the 6 s of start-up,
with `JACOBI_PARALLEL_MAX_J=1`); that a killed main process takes its workers with it at once; that
the workers hold nothing of the main process's handles but stderr (seen with
`JACOBI_PARALLEL_NO_JOB=1`, below); and that a stdout whose reader went away ends a run exactly as
it ends a serial one.

Environment variables for tests only (they are not in the usage text):

- `JACOBI_PARALLEL=serial|thread|process` forces a backend and ignores the size threshold, so that
  small cases exercise the pipes and threads. `-k`, `-j 1` and regions with one task stay serial.
  Forcing `thread` on a build whose MPFR is not thread-safe exits 2 with
  `JACOBI_PARALLEL=thread: the linked MPFR is not thread-safe`.
- `JACOBI_WORKER_FAIL_AT=<task id>` makes a worker process exit with code 3 when it reaches that
  task (ids count every task sent to workers, consecutively from 0; a region of one task stays serial
  and takes no id); the main process then prints `parallel worker failed` and exits 2.
- `JACOBI_PARALLEL_REPS=<r>` and `JACOBI_PARALLEL_CONCURRENCY=<c>` repeat the forced-backend
  determinism runs r times, c of them at once. One run per case on an idle machine rarely shows a
  data race; the thread stress run is
  `JACOBI_PARALLEL_REPS=20 JACOBI_PARALLEL_CONCURRENCY=4 JACOBI_EXE=cmake-build-ts/JacobiRoots.exe python -m unittest tests.test_parallel.Determinism.test_thread_backend`
  (1,740 thread runs, up to 64 threads on 16 logical processors).
- `JACOBI_PARALLEL_NO_JOB=1` leaves the worker processes untied from the main process's lifetime
  (Windows: no job object; Linux: no `PR_SET_PDEATHSIG`; other POSIX systems: no parent check
  between tasks), so that a test can kill the main process and watch what the workers hold of its
  handles: its stdout reaches EOF with it, its stderr only when the last worker ends. With the tie
  in place the two pipes end together, whichever handles the workers hold.
- `JACOBI_PARALLEL_MAX_J=1` adds the `-j 1024` case to `tests/test_parallel.py` (1,025 processes and
  about 5 GB for the 6 s of start-up); without it the suite stops at 300 workers (301 processes,
  about 1.5 GB, 2 s).

CLion's bundled MPFR is not thread-safe, so the normal build uses worker processes and the thread
tests are skipped. The thread backend needs MPFR 4.2.2 built from its source tarball with
`./configure --enable-thread-safe --disable-shared --enable-static --with-gmp=<CLion MinGW prefix>`
(CLion's MinGW gcc, Git Bash; on this machine it is installed at
`C:\Users\rezoc\AppData\Local\Temp\jr-mpfr-ts\install`). The libtool build fails on this machine
(the quoting of `-DLT_OBJDIR=\".libs/\"` in `DEFS` breaks the native compiler's command line), so
the library was made by compiling the sources directly: `DEFS` from `build/src/Makefile` without
that flag (MPFR has no `config.h`; `DEFS` carries every feature macro, among them
`-DMPFR_USE_THREAD_SAFE=1 -DMPFR_USE_C11_THREAD_SAFE=1`, which make the library thread-safe),
`gcc $DEFS -I. -I<src> -O2 -c` on each source of `src/` and the generated `get_patches.c` (five
`#include`d fragments fail and are skipped), `ar rcs libmpfr.a`, then `libmpfr.a`, `mpfr.h` and
`mpf2mpfr.h` into the install prefix. The program needs a second build directory configured with
`-DJACOBI_MPFR_ROOT=<install prefix>`; that prefix is searched before the toolchain's:

```text
cmake -S . -B cmake-build-ts -G Ninja -DCMAKE_BUILD_TYPE=Release -DJACOBI_MPFR_ROOT=C:/Users/rezoc/AppData/Local/Temp/jr-mpfr-ts/install
cmake --build cmake-build-ts
JACOBI_PARALLEL=thread cmake-build-ts/JacobiRoots.exe -n 4 -j 2      # exit 0 proves the thread-safe link; the normal build exits 2
JACOBI_EXE=cmake-build-ts/JacobiRoots.exe python -m unittest discover -s tests -t . -v
```

On MinGW the thread-safe library keeps MPFR's flags, exponent range and constant caches in emulated
thread-local storage (`__emutls_get_address` on every access), which makes every MPFR operation
slower: that build runs about 1.3× slower than the normal build in serial (`-j 1`, `-k`). The thread
speed-ups in `docs/related-work.md` are therefore measured against the normal build's `-j 1` time,
with the thread build's own `-j 1` time shown beside them. Linux distributions build MPFR thread-safe
with native TLS, which costs nothing.

Worker processes are tied to the main process: on Windows they belong to a job object that kills
them when the main process ends by any route (a crash, Task Manager, a test runner's timeout); on
Linux `PR_SET_PDEATHSIG` does the same; elsewhere a worker notices the loss of its parent between
two tasks. They inherit the main process's stderr (their own messages go there) and nothing else of
its handles (Windows: `PROC_THREAD_ATTRIBUTE_HANDLE_LIST`; POSIX: the main process's pipe ends are
`FD_CLOEXEC`), which `tests/test_parallel.py` sees with `JACOBI_PARALLEL_NO_JOB=1`, and they end
before the output stage.

`tests/benchmark_parallel.py --calibrate` measures the serial threshold (`PAR_MIN_WORK_*` in
`main.cpp`); `--grid` produces the speedup tables of `docs/related-work.md`.

## Independent numerical verifier
````

Then in the "Saved audit results" table add, after the Benchmarks row:

```
| [Adversarial, worker processes](verification/2026-10-07-parallel-process-adversarial.json) | the independent verifier under `JACOBI_PARALLEL=process` at the default `-j` |
| [Adversarial, threads](verification/2026-10-07-parallel-thread-adversarial.json) | the same under `JACOBI_PARALLEL=thread` with the thread-safe build |
```

(Only the rows whose reports Task 7 actually produces.)

- [ ] **Step 3: `docs/related-work.md`**

In `docs/related-work.md` replace

```
  - All zeros cost $O(n^2)$, and the program is single-threaded.
```

with

```
  - All zeros cost $O(n^2)$. `-j` spreads them over the cores; the speed-up is bounded by the core count ([Measurements](#measurements)).
```

In `docs/related-work.md` replace

```
5. **Parallel roots.** The program is single-threaded. Newton and the certificate are independent across zeros, so they could run in threads, each with its own Newton state. In all-roots mode each weight is a product over all the other zeros, so `-w` would add a second parallel phase after the last zero is certified. For Legendre, even a perfect 8-fold speed-up would leave JacobiRoots 2 to 11 times slower than Arb on one core ([Measurements](#measurements)); the gain would matter more for general $\alpha,\beta$. In `-k` mode only the work inside one zero could be split, such as the $n$ independent terms of the certificate's residual, or the recurrence as products of 2×2 matrices. That might gain a few times.
```

with

```
5. **Parallel roots.** Implemented as `-j`: in all-roots mode the candidates, certificates, refinement rounds and `-w` weight passes run on several workers (threads with a thread-safe MPFR, otherwise worker processes), with byte-identical output for every `-j`. The measured speed-ups are in [Measurements](#measurements). For Legendre, even a perfect 8-fold speed-up leaves Arb's dedicated routine ahead; the gain matters for general $\alpha,\beta$, where no other tool certifies these values. In `-k` mode only the work inside one zero could be split (the residual's $n$ terms, or the recurrence as products of 2×2 matrices), which might gain a few times; not done.
```

In `docs/related-work.md` replace

```
- **Threads:** both programs run single-threaded.
```

with

```
- **Threads:** both programs run single-threaded (JacobiRoots at `-j 1`; its `-j` tables are below).
```

In `docs/related-work.md`, immediately before the paragraph that starts with `**Randomised cross-validation.**`, insert the grid from Task 7 Step 3 in this form (fill in the rows the measurement produced; mark skipped rows "not measured"):

```
**Parallel all-roots runs (`-j`, 2026-10-07).** The same i9-11900K (8 cores, 16 logical processors). Each cell is the minimum wall time of fresh `-q` processes and the speed-up over the normal build's `-j 1`; the output of every run was byte-identical to the `-j 1` output (`tests/test_parallel.py` checks this on smaller cases). Threads: `cmake-build-ts`, linked against MPFR 4.2.2 built `--enable-thread-safe`, whose emulated TLS on MinGW makes it about 1.3× slower in serial than the normal build (its own `-j 1` column; on Linux, with native TLS, there is no such cost); processes: the normal build, whose MPFR is not thread-safe, starting its 16 workers one after the other in about 0.1 s. The serial threshold of the program (`PAR_MIN_WORK_*` in `main.cpp`) was calibrated from `tests/benchmark_parallel.py --calibrate`: threads pay off from about <...> ms of serial work, processes from about <...> ms.

<the Markdown table printed by tests/benchmark_parallel.py --grid>

```

- [ ] **Step 4: Commit**

```bash
git add docs/certified-jacobi-roots.md docs/verification.md docs/related-work.md
git commit -m "Document -j: the guarantee, the test overrides, the thread-safe MPFR build, the worker lifetime and the speed-up tables" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 7: Final verification

**Files:**
- Create (generated): `docs/verification/2026-10-07-parallel-process-adversarial.json`, `docs/verification/2026-10-07-parallel-thread-adversarial.json`
- Modify: `docs/related-work.md` (the grid, Task 6 Step 3)

- [ ] **Step 1: Both suites, default `-j`, the stress run, ctest**

```bash
export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/ninja/win/x64:$PATH"
cmake --build cmake-build-release 2>&1 | grep -i "warning\|error"; cmake --build cmake-build-ts 2>&1 | grep -i "warning\|error"
python -m unittest discover -s tests -t . 2>&1 | tail -3
JACOBI_EXE=cmake-build-ts/JacobiRoots.exe python -m unittest discover -s tests -t . 2>&1 | tail -3
JACOBI_PARALLEL_MAX_J=1 python -m unittest tests.test_parallel -v 2>&1 | tail -18
JACOBI_PARALLEL_MAX_J=1 JACOBI_EXE=cmake-build-ts/JacobiRoots.exe python -m unittest tests.test_parallel -v 2>&1 | tail -18
JACOBI_PARALLEL_REPS=20 JACOBI_PARALLEL_CONCURRENCY=4 JACOBI_EXE=cmake-build-ts/JacobiRoots.exe python -m unittest tests.test_parallel.Determinism.test_thread_backend 2>&1 | tail -3
JACOBI_PARALLEL_REPS=5 JACOBI_PARALLEL_CONCURRENCY=4 python -m unittest tests.test_parallel.Determinism.test_process_backend 2>&1 | tail -3
ctest --test-dir cmake-build-release --output-on-failure 2>&1 | tail -3
```

Expected: `Ran 106 tests ... OK (skipped=2)` on the normal build (ArbComparison and the thread determinism test), `OK (skipped=1)` on the thread-safe build; the two `test_parallel` runs with `JACOBI_PARALLEL_MAX_J=1` include the 1024-worker case (1,025 processes, about 5 GB, 6 s each; the rest of the plan runs the suite without it); the two stress runs `OK` (1,740 thread runs; 435 process runs); `ctest` 1/1 passed.

- [ ] **Step 2: The adversarial verifier under both backends**

```bash
JACOBI_PARALLEL=process python -m tests.verify_adversarial --output docs/verification/2026-10-07-parallel-process-adversarial.json
JACOBI_EXE=cmake-build-ts/JacobiRoots.exe JACOBI_PARALLEL=thread python -m tests.verify_adversarial --output docs/verification/2026-10-07-parallel-thread-adversarial.json
```

Expected: each prints `248 runs, 708 root checks, 62 reflection checks, 112 weight runs; 0 failures` (the counts of the 2026-10-06 run and of the 2026-10-07 assembly check) and exits 0. Every all-roots run with at least two tasks went through the forced backend at the default `-j` (16).

- [ ] **Step 3: The speed-up grid (long; run it in the background while doing Step 4)**

```bash
python -m tests.benchmark_parallel --grid --thread-exe cmake-build-ts/JacobiRoots.exe --runs 2 --max-seconds 300 > /c/Users/rezoc/AppData/Local/Temp/jr-parallel-grid.txt 2>&1
```

With the 300 s budget the n = 10⁴, d = 1000 rows (serial about 20 minutes each) are skipped and shown as "not measured"; if the user wants them, rerun with `--max-seconds 0`. Paste the table into `docs/related-work.md` (Task 6 Step 3) and commit:

```bash
git add docs/related-work.md docs/verification/2026-10-07-parallel-process-adversarial.json docs/verification/2026-10-07-parallel-thread-adversarial.json
git commit -m "Record the -j speed-up grid and the adversarial reports under both backends" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

- [ ] **Step 4: The Arb cross-check sample (if the tooling still exists)**

The scripts and the python-flint venv live in `%TEMP%` and may have vanished. Check, then run a sample under each backend:

```bash
ls /c/Users/rezoc/AppData/Local/Temp/jr-weights/impl-review/xcheck.py /c/Users/rezoc/AppData/Local/Temp/jr-flint/Scripts/python.exe
cd /c/Users/rezoc/AppData/Local/Temp/jr-weights/impl-review
JACOBI_PARALLEL=process /c/Users/rezoc/AppData/Local/Temp/jr-flint/Scripts/python.exe xcheck.py --count 300 --workers 2 --exe /c/Users/rezoc/CLionProjects/JacobiRoots-parallel/cmake-build-release/JacobiRoots.exe --json /c/Users/rezoc/AppData/Local/Temp/jr-parallel-xcheck-process.json 2>&1 | tail -5
JACOBI_PARALLEL=thread /c/Users/rezoc/AppData/Local/Temp/jr-flint/Scripts/python.exe xcheck.py --count 300 --workers 2 --exe /c/Users/rezoc/CLionProjects/JacobiRoots-parallel/cmake-build-ts/JacobiRoots.exe --json /c/Users/rezoc/AppData/Local/Temp/jr-parallel-xcheck-thread.json 2>&1 | tail -5
cd /c/Users/rezoc/CLionProjects/JacobiRoots-parallel
```

Expected: every item agrees with Arb (no failures; "inconclusive" items are allowed, as before). The byte-identity with `-j 1` of these runs is what `tests/test_parallel.py` proves on its cases; here the forced backend runs at the default `-j`. If the tooling is gone, say so in the report and skip.

- [ ] **Step 4b: The Linux run (needs the user's approval, since it pushes the branch)**

The repository's GitHub Actions workflow `.github/workflows/reproduce.yml` builds on `ubuntu-24.04` with the distribution's GMP/MPFR (thread-safe, so the thread backend is the default there), runs CTest (the whole suite, now including `tests/test_parallel.py`), the exact verifier, the reproducibility unit tests and the Arb-checked native results. It is the only way to compile and run the POSIX branches of `ProcPool`, `worker_main` and `self_path`. Ask the user before pushing; with approval:

```bash
git push -u origin parallel-roots
gh workflow run reproduce.yml --repo rezochika/JacobiRoots --ref parallel-roots -f matrix=quick
sleep 60; gh run list --repo rezochika/JacobiRoots --workflow reproduce --branch parallel-roots --limit 1
```

Then `gh run watch <run id> --repo rezochika/JacobiRoots --exit-status` (the quick matrix takes a few minutes; the 2026-10-07 `master` run took 1 m 20 s). Expected: every step green; in the CTest log, `tests/test_parallel.py` ran with the thread tests not skipped (`JACOBI_PARALLEL=thread` works on Ubuntu's MPFR) and the process tests passing through `posix_spawn`. A red step is a POSIX-branch defect: fix it in a commit on the branch, push, and rerun. If the user declines the push, say so in the report and list the POSIX branch as untested.

- [ ] **Step 5: The report**

The final message to the user must contain: the file/function map (this plan's "File structure", with what each function does); the protocol line syntax (the block in "File structure"); the two threshold constants with the calibration table from `jr-parallel-calibrate.txt`; every test result with counts (Step 1 including the stress counts, the two adversarial summaries, the xcheck sample or why it was skipped, the grid or which rows were skipped); the points of "Where this plan refines the spec"; anything unfinished or doubtful (at least: the POSIX branch is untested on this machine unless Step 4b ran; the refine-only region and the weight `edge` field are covered by construction only); and the exact commands to build and test both builds:

```bash
export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.2.3/bin/ninja/win/x64:$PATH"
cmake --build cmake-build-release && python -m unittest discover -s tests -t .
cmake -S . -B cmake-build-ts -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER="C:/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin/c++.exe" -DJACOBI_MPFR_ROOT="C:/Users/rezoc/AppData/Local/Temp/jr-mpfr-ts/install"
cmake --build cmake-build-ts && JACOBI_EXE=cmake-build-ts/JacobiRoots.exe python -m unittest discover -s tests -t .
JACOBI_PARALLEL=process python -m tests.verify_adversarial
JACOBI_EXE=cmake-build-ts/JacobiRoots.exe JACOBI_PARALLEL=thread python -m tests.verify_adversarial
```

---

## Spec coverage

| Spec section | Where |
|---|---|
| `-j N`, 1..1024, default `hardware_concurrency()` or 1, `-j 1` serial | Task 2 Steps 1, 5, 6; `test_invalid_j`, `test_max_j_starts_1024_workers` (300 workers; `-j 1024` with `JACOBI_PARALLEL_MAX_J=1`, Task 7 Step 1) |
| Output unchanged; no `threads=` field; only the usage line changes | Task 2 (goldens), Task 1 (`test_usage_mentions_j`, `test_serial_override_matches_golden`) |
| Root and weight tasks as pure functions; the regions table | "File structure", Task 2 Steps 4, 6 |
| Sequential: `assess()`, refinement decisions, `-w` setup, output | Task 2 Step 6 (unchanged code around the regions) |
| Backend selection, K = min(-j, tasks), threshold | Task 2 Step 6, Task 5; `test_default_j_above/below_the_threshold...` |
| `JACOBI_PARALLEL` override; forced thread on non-TLS exits 2 | Task 2 Step 5, Task 1 tests |
| Thread backend: atomic counter, own slots, per-thread range and caches, exceptions, `_Exit(2)` | Task 2 Steps 3, 4; Task 3 (tests, stress, the shared-state check) |
| Process backend: launch (Win32/POSIX), `--worker`, header, Newton cache, commands, batching, exact encoding, interleaving, failures | Task 4 |
| Workers' lifetime and the main process's death (not in the spec) | Task 4 (job object, `PR_SET_PDEATHSIG`, parent check; `JACOBI_PARALLEL_NO_JOB=1` switches them off for a test), `ProcessLifetime` tests |
| `JACOBI_WORKER_FAIL_AT` | Task 4 Step 2, Task 1 test |
| Thread-safe MPFR build, `JACOBI_MPFR_ROOT`, the proof run | Task 3 (Appendix A for the build) |
| `tests/test_parallel.py`: determinism (goldens + varied set, `-j` 2, 3, 16, both backends, skip with reason), failure paths, `-j` with `-k`, usage | Task 1 |
| Full suite at the default `-j`; `verify_adversarial` under both backends; xcheck sample | Task 7 |
| Measurement tables, threshold calibration, `related-work.md` | Tasks 5, 6, 7 |
| Docs: header and usage, `certified-jacobi-roots.md`, `verification.md` | Task 2 Step 1, Task 6 |
| Non-goals respected: no change to `Newton`/certificate arithmetic, no `-k` parallelism, no OpenMP, no parallel tie resolution | by construction (Task 2 keeps `-k` code verbatim; `resolve_tie` stays in `assess()`) |

---

## Appendix A: Building the thread-safe MPFR (only if `install/lib/libmpfr.a` is missing)

The source tree and the configured build live in `C:\Users\rezoc\AppData\Local\Temp\jr-mpfr-ts` (`mpfr-4.2.2.tar.xz` from mpfr.org, about 1.5 MB; downloading it again needs the user's approval). The configure step succeeded (`build\config.log` line 7 shows `--enable-thread-safe --disable-shared --enable-static --with-gmp=<CLion MinGW>`). MPFR has no `config.h`: every feature macro is on the compiler's command line, in the `DEFS = ...` line of `build\src\Makefile` (line 426), among them `-DMPFR_USE_THREAD_SAFE=1 -DMPFR_USE_C11_THREAD_SAFE=1`, which make the library thread-safe; a compile without `DEFS` is not thread-safe, and `-DHAVE_CONFIG_H` breaks the build. The libtool build does not work on this machine: `-DLT_OBJDIR=\".libs/\"` in `DEFS` breaks every compile line between `sh` and the native `gcc.exe` (`gcc.exe: fatal error: no input files`), and a copy of the tree with that flag removed fell over an unquoted path with spaces in the regeneration rules (`/usr/bin/sh: C:/Program: No such file or directory`); `build\make.log` ends in its `Error 1`/`Error 2`. The installed library was produced by compiling the sources directly with those `DEFS`, which is the recipe to repeat (Git Bash; it ran again on 2026-10-07 in a scratch copy and gave the same 1,042,288-byte archive with the same 257 objects):

```bash
export PATH="/c/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/bin:$PATH"
cd /c/Users/rezoc/AppData/Local/Temp/jr-mpfr-ts/build/src
DEFS=$(grep '^DEFS = ' Makefile | sed -e 's/^DEFS = //' -e 's|-DLT_OBJDIR=\\".libs/\\" ||')
echo "$DEFS" | grep -c "MPFR_USE_THREAD_SAFE=1 -DMPFR_USE_C11_THREAD_SAFE=1"
mkdir -p obj && for f in ../../mpfr-4.2.2/src/*.c get_patches.c; do
  gcc $DEFS -I. -I../../mpfr-4.2.2/src -I"C:/Program Files/JetBrains/CLion 2026.2.3/bin/mingw/include" -O2 -c "$f" -o "obj/$(basename "${f%.c}").o" 2>> compile_errors.log || echo "skipped $(basename "$f")"
done
ar rcs libmpfr.a obj/*.o && ar t libmpfr.a | wc -l
mkdir -p ../../install/lib ../../install/include && cp libmpfr.a ../../install/lib/ && cp ../../mpfr-4.2.2/src/mpfr.h ../../mpfr-4.2.2/src/mpf2mpfr.h ../../install/include/
cd /c/Users/rezoc/CLionProjects/JacobiRoots-parallel
```

(`-I.` finds the generated `mparam.h`; the MinGW include directory holds `gmp.h` and is on gcc's default path anyway; `obj`, `libmpfr.a` and `compile_errors.log` already exist there from the first run and are overwritten.) Expected: `1` from the grep; exactly five files skipped, the `#include`d fragments `add1sp1_extracted.c`, `jyn_asympt.c`, `mul_1_extracted.c`, `round_raw_generic.c`, `sub1sp1_extracted.c` (261 sources in `mpfr-4.2.2/src` plus the generated `get_patches.c`, 262 compiles, 257 objects); `ar t` prints `257`; `libmpfr.a` about 1 MB. The acceptance check is the proof run of Task 3 Step 3: after `cmake-build-ts` is configured and built, `JACOBI_PARALLEL=thread cmake-build-ts/JacobiRoots.exe -n 4 -j 2` must exit 0 (the normal build exits 2 with `JACOBI_PARALLEL=thread: the linked MPFR is not thread-safe`).

## Appendix B: The first revision's review findings and where this revision addresses them

| Finding (first revision) | Fix |
|---|---|
| A relative `JACOBI_EXE=cmake-build-ts/JacobiRoots.exe` errors in every test on Windows | Task 1 Step 1: `exe()` resolves `JACOBI_EXE` to an absolute path; Step 2 adjusts `test_harness.py` |
| `test_default_j_is_the_serial_output` had both cases below the process threshold | Task 1: `test_default_j_above_the_threshold_is_the_serial_output` (work 3.6e8 and 1.9e8, the backend proven engaged through `JACOBI_WORKER_FAIL_AT=0`) and `test_default_j_below_the_threshold_is_serial` |
| Workers outlive a killed main process until their batch ends | Task 4: a job object with `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` (assigned before the worker runs), `PR_SET_PDEATHSIG` on Linux, a `getppid()` check between tasks elsewhere; `test_killed_main_process_takes_its_workers_along` |
| Workers inherited every inheritable handle (the main's stdout/stderr pipes among them) | Task 4: `STARTUPINFOEXW` with `PROC_THREAD_ATTRIBUTE_HANDLE_LIST` holding only the three standard handles; `test_untied_workers_hold_only_stderr_of_the_main_process` checks it with the lifetime tie switched off (`JACOBI_PARALLEL_NO_JOB=1`), since with the tie the workers die with the main process and both pipes end together whatever they hold (the second review's finding, below) |
| `~ProcPool` deadlocked when it ran mid-region (the `std::bad_alloc` unwinding path) | Task 4: both pipes of every worker are closed before the wait, and a region in flight (`busy`) terminates the workers; validated with a mutant |
| `-j >= 255` failed on the CRT's 512-stream limit; a failed `_fdopen` leaked the process | Task 4: raw OS pipes (`ProcPool::Pipe`), no `FILE*` in the main process; `test_max_j_starts_1024_workers` |
| The plan was stale about the thread-safe MPFR; the thread backend was reviewed on paper and probed on the non-thread-safe MPFR | Conventions, Task 0 Step 3, Task 3 (the thread-safe build right after Task 2, the forced-tls probe dropped), Appendix A |
| No `Threads::Threads` link: `std::thread` fails on glibc < 2.34 | Task 2 Step 8 |
| POSIX `self_path()` fell back to `argv[0]` with `posix_spawn`, which does no PATH search; no macOS path; a full `readlink` buffer taken as valid | Task 4: `_NSGetExecutablePath` under `__APPLE__`, `posix_spawnp` for a bare name, the full-buffer check |
| `signal(SIGPIPE, SIG_IGN)` was process-wide, never restored, and lived through the output stage | Task 4: saved and restored by `ProcPool`; `Parallel::finish()` ends the pool before the output stage (Task 2 Step 6); the worker sets `SIG_IGN` itself; `test_closed_stdout_behaves_as_in_a_serial_run` |
| `--calibrate` computed the crossover with a running state over an unsorted, per-family list | Task 5: `crossover()` collects every sample and walks them from the largest work down; the table is sorted by work |
| Minor: a failed `std::thread` construction ended in `std::terminate` | Task 2 Step 4: `run_threads` joins the started threads, `cannot start a worker thread`, exit 2 |
| Minor: pipe `FILE*` mode relied on the CRT default | moot: no `FILE*` in the main process; the worker sets `_O_BINARY` on its std streams |
| Minor: the 5 s grace of `fail()` also applied to a live worker with a malformed answer; `finish()` lacked the pid guard and initialised `st` late | Task 4: `fail(i, ended)` kills at once on a bad answer and closes the worker's stdin before the grace; `finish()` guards `pid <= 0`, `st = 0` |
| Minor: POSIX pipes could land on fd 0/1; `posix_spawn_file_actions_*` results unchecked; `RLIMIT_NOFILE` capped `-j` near 500 | Task 4: `/dev/null` onto closed std descriptors, every result checked, the soft limit raised to `min(hard, 2K + 16)` |
| Minor: the spec says workers start "concurrently"; start-up understated (0.1 s for 16) | Conventions ("Where this plan refines the spec"), the `ProcPool` comment, Task 5 Step 2, Task 6 docs |
| Minor: "ids count every task of the run" | "File structure", the protocol comment, Task 6 (`docs/verification.md`): ids count tasks sent to workers; a one-task region takes none |
| Minor: one run per case is a weak race detector | Task 1: `JACOBI_PARALLEL_REPS` / `JACOBI_PARALLEL_CONCURRENCY`; Task 3 Step 5 and Task 7 Step 1 stress runs |
| Minor: the emulated-TLS cost of the thread-safe MinGW build was undocumented | Task 5 (`--grid` shows the thread build's own `-j 1`), Task 6 (`verification.md`, `related-work.md`) |
| Minor: the refine-only region is reached by no case; the weight `edge` field is unobserved | Documented as covered by construction ("File structure"; Task 4 Step 3); a near-tie construction confirmed that no refinement round occurs |

The second revision's review findings:

| Finding (second revision) | Fix |
|---|---|
| `test_killed_main_process_takes_its_workers_along` could not detect the loss of `PROC_THREAD_ATTRIBUTE_HANDLE_LIST`: with the job object the workers die the instant the main process dies, so stdout and stderr reach EOF together whether or not the workers hold the main's stdout | Task 4: the test-only `JACOBI_PARALLEL_NO_JOB=1` (`workers_untied`) skips the job object on Windows and, for the same test on POSIX, `PR_SET_PDEATHSIG` and the parent check; Task 1: `test_untied_workers_hold_only_stderr_of_the_main_process` kills the main process 0.2 s into a run whose workers finish their candidates on their own (n = 3000, d = 100, `-j 4`: about a second idle, 2.5 s under load; n = 2000 would leave about 0.35 s on an idle machine) and asserts stdout at EOF within 0.5 s of the kill, stderr only later (measured: 0.011 s and 2.4 s; a mutant started without the handle list passes the old test and fails this one); the first test's comment and the Appendix B row above no longer claim the handle list; Task 6 documents the hook |
| Task 1 Step 6 expected three vacuous passes and "every test that passes `-j` fails" | Task 1 Step 6: five pass vacuously (`test_process_backend` and `test_max_j_starts_1024_workers` compare two runs that end in the same usage error), nine fail, each named; verified against the pre-feature build on 2026-10-07 |
| Appendix A's fallback recipe was wrong: MPFR has no `config.h`, `-DHAVE_CONFIG_H` breaks the build, and without `DEFS` the library is not thread-safe | Appendix A: the recipe that produced the installed library (`DEFS` from `build/src/Makefile` minus `-DLT_OBJDIR`, 262 compiles, five fragments skipped, 257 objects), re-run on 2026-10-07 with the identical archive as the result; the Task 3 proof run as the acceptance check; the libtool route dropped from Appendix A and from the `docs/verification.md` text (Task 6 Step 2) as not working here |
| `test_max_j_starts_1024_workers` held about 1,025 processes and 5 GB in every run of the suite | Task 1: 300 workers by default (301 processes, about 1.5 GB of working set, 2 s; above the 254 of the old stream cap), the `-j 1024` case with `JACOBI_PARALLEL_MAX_J=1`, which Task 7 Step 1 sets; the footprints are in the test's comment and in `docs/verification.md` (Task 6 Step 2) |
