# Repeatable verification

Run these commands from the repository root. Python 3.9+ and the GMP/MPFR C++ build
are required. The scripts use only the Python standard library, except that the
optional `ArbComparison` test imports python-flint when it is installed.

## Regression suite

```text
python -m unittest discover -s tests -t . -v
ctest --test-dir cmake-build-release --output-on-failure
```

CTest selects the executable belonging to its build through `JACOBI_EXE`; it does
not accidentally test a different Release or Debug binary. For multi-config
generators add `-C Release`. Set `Python3_EXECUTABLE` at CMake configure time if
Python cannot be found, or set `BUILD_TESTING=OFF` to build without test discovery.

Outside CTest, the harness discovers `cmake-build-release`, `cmake-build-debug`
and `build`, including their Release/Debug/RelWithDebInfo/MinSizeRel directories
and Windows/POSIX executable names. `JACOBI_EXE` overrides discovery.

`tests/test_weights.py` covers the weights (`-w`): known values, the output format, statuses, the
precision refinements, and two independent oracles from `tests/jacobi_check.py`. Szegő's classical
weight formula is evaluated exactly at both ends of a Sturm-refined zero bracket where the integral
`mu_0` is known: exact for two integer parameters, a rational multiple of pi for two half-integers,
and a rational multiple of sqrt(2) for one of each. The rule's moments are checked for degrees up to
`2n - 1`, and in those three cases the sum rule checks the sum of the weights against `mu_0`.
Its optional `ArbComparison` test compares Gauss–Legendre weights digit for digit with Arb's
certified weights; it runs only when python-flint is installed (`pip install python-flint`) and
is skipped otherwise. Its four golden
records (`tests/golden/weights_*.txt`) are written by `tests/make_golden.py` with the others but are
checked only by `tests/test_weights.py`.

Goldens ignore elapsed time. The invalid-order diagnostic contains `<N_MAX>`:
only the correct native C `long` limit is normalized to that marker. This
preserves a check of the accepted order range on both Windows LLP64 and Linux
LP64. The numerical output, radii, statuses and remaining diagnostics stay exact.
Do not regenerate goldens merely to make a failing test pass.

## Parallel backends (`-j`)

`-j N` accepts 1 through 1024, defaulting to hardware concurrency (or 1 if unknown).
All-roots candidates, certificates, refinement rounds and `-w` weight passes can run
on workers. The main process alone decides completeness, digits, ties and refinements,
merges exact results by index, and prints output after the workers end. Thread-safe
MPFR selects threads; other builds select processes. `-k`, `-j 1`, regions with fewer
than two tasks, and work below the backend's threshold remain serial.

`tests/test_parallel.py` compares all golden commands and varied cases against
anchored `-j 1` references at `-j 2`, `3` and `16` under both forced backends.
The 37 cases include parameters near −1, large and unequal parameters, odd and
even degrees, an exact rounding tie, fixed `-B`, weight tiers and ladder rounds,
and `-o` files. It compares stdout with only timings normalized, stderr, exit
status and output files. It also checks default worker selection above and below
the threshold, CLI failures, `-j` with `-k`, worker failures, 300 worker processes
(beyond the C runtime's 512-stream limit), killed-main containment, inherited
handle isolation and closed stdout. These checks provide output-identity evidence
for their actual cases; benchmark timing does not prove identity for every grid run.

Environment variables below are **for tests only**, absent from public usage:

- `JACOBI_PARALLEL=serial|thread|process` forces a backend and bypasses its size
  threshold. `-k`, `-j 1` and one-task regions stay serial. Forcing threads with
  non-thread-safe MPFR exits 2 with
  `JACOBI_PARALLEL=thread: the linked MPFR is not thread-safe`.
- `JACOBI_WORKER_FAIL_AT=<task id>` makes a worker process exit 3 at that task.
  IDs start at 0 and count tasks sent across regions; serial regions take no ID.
  The main process reports `parallel worker failed`, cleans up and exits 2.
- `JACOBI_PARALLEL_REPS=<r>` and `JACOBI_PARALLEL_CONCURRENCY=<c>` repeat each
  determinism comparison r times with c executable runs at once. For 37 cases
  and three worker counts, `r=20` means 2,220 parallel thread runs; `r=5` means
  555 parallel process runs. Each stress invocation also creates 37 anchored
  serial references. Final thread stress with `r=20,c=4` and process stress with
  `r=5,c=4` both passed. Up to four `-j 16` runs may use 64 workers at once.
- `JACOBI_PARALLEL_NO_JOB=1` disables the process lifetime tie: Windows job,
  Linux parent-death signal, or other POSIX parent checks. This lets the lifetime
  test observe that workers hold only the main process's stderr: its stdout
  reaches EOF when it ends, stderr when the last untied worker ends.
- `JACOBI_PARALLEL_MAX_J=1` adds the maximum `-j 1024` case; ordinary suites
  stop at 300 workers. A manual 1024-worker run on the current Ryzen host took
  **45.043 s**, exited successfully and left no workers. Maximum mode can mean
  1,025 processes and substantial memory: the plan's approximate historical
  footprints were 5 GB for 1024 workers and 1.5 GB for 300, not measured peaks
  on this host. The old 6 s startup estimate is not this host's result.

For example, in Git Bash with the appropriate executable:

```sh
JACOBI_PARALLEL_REPS=20 JACOBI_PARALLEL_CONCURRENCY=4 JACOBI_EXE=cmake-build-ts/JacobiRoots.exe python -m unittest tests.test_parallel.Determinism.test_thread_backend -v
JACOBI_PARALLEL_REPS=5 JACOBI_PARALLEL_CONCURRENCY=4 JACOBI_EXE=cmake-build-release/JacobiRoots.exe python -m unittest tests.test_parallel.Determinism.test_process_backend -v
```

### Selecting and building MPFR

Backend selection uses the linked library's `mpfr_buildopt_tls_p()`, not the
directory name. On this Windows host the two builds use newly prepared static
MPFR 4.2.2: nonTLS in `Temp/jr-mpfr-serial/install`, TLS in
`Temp/jr-mpfr-ts/install`. Both use matching static GMP 6.1.0 headers and archive
staged at `Temp/jr-mpfr-gmp-static`; do not mix these with Conda's GMP 6.3 DLL
headers/import library. The earlier temporary installations were absent and
these dependencies were rebuilt from the official [MPFR 4.2.2 source](https://www.mpfr.org/mpfr-4.2.2/).
The source archive's detached signature was verified against the fingerprint
published on that release page; the source and installed public headers were
kept unmodified. These are local setup paths, not shipped repository assets.

In Git Bash, put CLion 2026.1's MinGW, CMake and Ninja directories on PATH, then:

```sh
export PATH="/c/Program Files/JetBrains/CLion 2026.1/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.1/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.1/bin/ninja/win/x64:$PATH"
cmake -S . -B cmake-build-ts -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER="C:/Program Files/JetBrains/CLion 2026.1/bin/mingw/bin/g++.exe" -DJACOBI_MPFR_ROOT=C:/Users/rezoc/AppData/Local/Temp/jr-mpfr-ts/install -DGMP_INCLUDE_DIR=C:/Users/rezoc/AppData/Local/Temp/jr-mpfr-gmp-static/include -DGMP_LIBRARY=C:/Users/rezoc/AppData/Local/Temp/jr-mpfr-gmp-static/lib/libgmp.a
cmake --build cmake-build-ts
JACOBI_PARALLEL=thread cmake-build-ts/JacobiRoots.exe -n 4 -j 2
JACOBI_EXE=cmake-build-ts/JacobiRoots.exe python -m unittest discover -s tests -t . -v
```

For `cmake-build-release`, use the same configuration with that build-directory
name and `JACOBI_MPFR_ROOT=C:/Users/rezoc/AppData/Local/Temp/jr-mpfr-serial/install`;
keep both GMP arguments unchanged. The forced-thread probe exits 0 on the TLS
application and exits 2 with the exact diagnostic above on the nonTLS application.
Keep MinGW's `libwinpthread-1.dll` available; the normal application build copies
it next to the executable.

An explicit `JACOBI_MPFR_ROOT` searches only that prefix for MPFR and clears stale
MPFR include/library selections, including previously cached `-DMPFR_*` values.
Changing the root reselects both header and library. A missing explicit prefix
is a configuration error; it does not fall back to toolchain or Conda libraries.
Clearing a previously explicit root (`-DJACOBI_MPFR_ROOT=`) discards its MPFR
paths and restores default search. When no explicit root has been selected,
ordinary cached MPFR dependency injection remains supported. These transitions
leave GMP cache selections untouched, so its header/archive must still match.

To reproduce the dependency setup, stage the matching existing GMP 6.1.0
`include/gmp.h` and `lib/libgmp.a` from
`C:/Users/rezoc/anaconda3/envs/gpuTensor_20250715/Library/mingw-w64`, extract separate
official MPFR source copies, and configure each in its own build directory:

```text
../mpfr-4.2.2/configure --host=x86_64-w64-mingw32 --enable-thread-safe --disable-shared --enable-static --disable-dependency-tracking --with-gmp=C:/Users/rezoc/AppData/Local/Temp/jr-mpfr-gmp-static --prefix=C:/Users/rezoc/AppData/Local/Temp/jr-mpfr-ts/install CC=gcc CFLAGS=-O2 MAKE=mingw32-make
```

Use `--disable-thread-safe` and the `jr-mpfr-serial/install` prefix for the other
variant. On this host the libtool command-line quoting prevented the ordinary
build. The fallback compiles with the **generated `DEFS` in `build/src/Makefile`**,
removing only `-DLT_OBJDIR=\".libs/\"`; MPFR has no `config.h` to substitute for
these feature macros. TLS `DEFS` includes `-DMPFR_USE_THREAD_SAFE=1` and
`-DMPFR_USE_C11_THREAD_SAFE=1`. From `build/src`, compile upstream `src/*.c`
and `get_patches.c` (generated with upstream `tools/get_patches.sh` and `PATCHES`)
using `gcc $DEFS -I. -I<upstream-src> -I<staged-GMP-include> -O2 -c`.
The generated `mparam.h` is found through `-I.`. Exactly five included fragments
are excluded as standalone translation units: `add1sp1_extracted.c`,
`jyn_asympt.c`, `mul_1_extracted.c`, `round_raw_generic.c`, `sub1sp1_extracted.c`.
Other compilation failures must be investigated. Archive the 257 objects with
`ar rcs libmpfr.a`; install it and upstream `mpfr.h`, `mpf2mpfr.h` into the
prefix. Verify version, TLS flag and arithmetic before using the library.
The local bootstrap, configuration, direct-build and probe scripts/logs record
this new setup; they must be recreated if these temporary assets are removed.

### Worker lifetime and current coverage

Windows tied process workers require **Windows 10 or Server 2016 or later** and
creation-time `PROC_THREAD_ATTRIBUTE_JOB_LIST` support. The existing kill-on-close
job is associated atomically with child creation, alongside the restricted handle
allowlist; there is no separate creation/assignment interruption window. Job
handles are not inherited by children. Unavailable job-list support or required
job/attribute/process setup failure aborts startup without a racy fallback;
resume failure terminates/reaps the already contained suspended child. An
event-synchronized actual-main probe killed the parent immediately after child
creation: the corrected child terminated and stderr reached EOF at the same
pause point. The old sequence left a suspended child/stderr alive; the test-only
NO_JOB negative control likewise remained alive and was explicitly cleaned.
Seven startup API/rollback probes returned handle counts 62→62 with no remaining
children and no resumes on startup failure. Linux workers require
`PR_SET_PDEATHSIG` and check the expected parent before and after installing it;
other POSIX workers check that parent between tasks. POSIX spawn passes the
hidden `--worker <parent-pid>` argument to avoid adoption before initialization.
The versioned line protocol is unchanged: exact hexadecimal integers/fractions
and MPFR precision, integer mantissa and binary exponent, with no decimal
round-trip. These are internal details, not public CLI options.

Workers inherit only the main process's stderr in addition to their own protocol
stdin/stdout (Windows handle list; POSIX parent pipe ends are `FD_CLOEXEC`).
Construction rollback and exceptional unwinding terminate/reap workers and close
resources. Focused Windows fault probes have checked job setup/assignment/resume
failure and allocation failure during pool construction. Malformed replies and
allocation failure during an already active region currently have code-inspection
coverage rather than repeated fault-injection evidence. No observed refine-only
region case or known finite-S endpoint case proves that a mutation of merged
weight `edge` would be detected; transport and merge are implemented, but these
are accepted coverage gaps.

POSIX-fixed-source verification on 2026-10-08 at `40af980` passed Windows nonTLS and
TLS full suites: 107 methods each, 104/105 passing, three/two skips respectively
(33.794 s and 40.127 s). Both skip optional Arb and the new POSIX descriptor
regression; nonTLS also skips threads. The fix restores initially closed POSIX
stdio after pool cleanup; all seven closed-descriptor combinations passed after
four prior-core process failures. Four cleanup fault probes and a modeled
single-processor test also passed RED/GREEN checks. On this host default `-j`
is 32, bounded by available tasks.

The earlier Windows maximum-worker suites (14 methods, nonTLS one skip/TLS none),
thread stress (2,220 parallel comparisons plus 37 serial references), process
stress (555 plus 37), CTest 1/1 and two adversarial matrices remain predecessor
history. Each earlier adversarial audit passed 248 root runs, 708 root checks,
62 reflections and 112 weight runs with zero failures. Rebuilt Windows binaries
have changed raw SHA-256 due only to four timestamp/checksum header bytes; exact
predecessor reconstruction proves all 11 sections and all other bytes identical.
Those PE proofs describe the interim POSIX fix; the later atomic Windows change
required fresh checks and fresh saved JSON rather than predecessor reuse.

Fixed-core Linux verification in Ubuntu22.04.5/GCC11.4/MPFR4.1 TLS/GMP6.2.1
passed 107 methods (106 pass, one Arb skip, 20.242 s), CTest 1/1 (20.52 s),
and all 15 parallel/MAX_J methods (15.035 s), including 300 and 1024 workers.
Renewed init-enabled Linux verification rebuilt the identical fixed-core SHA,
passed both adversarial backends (248/708/62/112/zero failures), three parent
probes and two actual lifetime tests, and confirmed no live workers or zombies
of any process, with OOM/max counters zero and observed peak 268.0 MiB. The prior
fix fixture had no live workers and 16 dead adopted zombies because its non-init
PID 1 did not reap orphans; that limitation remains disclosed as history. Both
fix/renewal containers and the unique temporary image were cleaned after evidence
retention, with absence confirmed.
macOS/other POSIX remain unverified. Optional large Arb `xcheck` was skipped
because its script/environment were absent; no Arb/tooling was installed. The
earlier timing grid stopped at 24 complete rows after the Windows startup race
was confirmed; those rows remain historical. The atomic correction passed
fresh Windows full suites (107 methods: nonTLS three skips, 33.507 s; TLS two skips, 39.466 s)
and maximum-worker suites (15 methods: nonTLS two skips, 72.002 s; TLS one skip, 74.947 s),
including 1024 workers. Its guarded changes leave the Linux code projection
unchanged; the `40af980` Linux results remain evidence for that unchanged branch,
with no additional Linux run claimed. A fresh 20-row atomic-startup calibration
is complete, retaining existing thresholds under the factor-of-two rule. Scoped
startup review approved `b6ad6a9`; fresh post-comment thread stress (2,220+37,
10.717 s), process stress (555+37,8.336 s), CTest (1/1,32.81 s) and both current
adversarial reports passed. The process/thread JSON each records248 root runs,
708 root checks,62 reflections,112 weight runs, zero failures and passed=true;
their verifier wall times are10.7664605 s and7.4843708 s. Current executable
hashes are recorded in the execution report. The entirely fresh36-row timing
grid completed with direct exit 0: 36 ordered unique cases, 32 measured successfully
and four n=10000/d=1000 cases not measured because normal serial exceeded 300 s
(general/Legendre, roots/weights). Times are minima of two fresh samples with
normal nonTLS serial denominator and separate TLS serial column; no other heavy
jobs overlapped, but the host was not guaranteed otherwise idle. No old 24 rows
are reused. No JacobiRoots process remained after the grid. Documentation-task
and whole-branch final verdict follow this documentation commit and are recorded
in the controller handoff. Detailed attribution, PE proof,
counts, commands, calibration, limits and all 28 rulings are retained in the
[execution report](verification/2026-10-08-parallel-roots-execution.md).

`tests/benchmark_parallel.py --calibrate` measures serial/backend crossover;
`--grid` prints larger speed-up tables. Current thresholds and measurement
conditions are in [related work](related-work.md#measurements).

## Independent numerical verifier

```text
python -m tests.verify_adversarial --output docs/verification/adversarial.json
```

Use `--exe PATH` to choose a binary and `--quick` for a smaller smoke run.
`--degrees` and `--digits` accept comma-separated lists for the regular grid.

This verifier builds Jacobi polynomials from the generalized-binomial explicit
sum in exact rational arithmetic, then forms their polynomial Euclidean Sturm
sequences. It imports neither the recurrence checker nor the program's
coefficient formulas. It checks decimal width, rounding half away from zero,
root indices, reported radii and certification statuses. Its deterministic grid
includes reflection, selected extreme degree-two parameters, and signed exact
ties at 1, 5, 20 and 100 digits in all-roots and single-root modes.

With `-w` it also checks the weights of every regular grid case in both modes: the printed
format, Szegő's formula on its own expanded polynomial where `mu_0` is known exactly, and the
normalized moments of the full rule for every parameter pair. Every pair in that grid has
alpha != beta, so the symmetric case (positive zeros only, and the middle node for odd n) is
checked only by `tests/test_weights.py`.

The JSON report records the executable hash, environment, coverage, per-run
results and failures. A failed executable run or numerical check produces a
nonzero exit status. This is a newly retained verification workflow; it does
not recreate the original unretained approximately 42,000-run experiment.

## Performance comparison

```text
python -m tests.benchmark --baseline-exe PATH_TO_BASELINE --runs 2 --output docs/verification/benchmark.json
```

The runner executes the plan's three timing cases sequentially. It records the
first run and uses later runs for the comparison, enforcing the 10% symmetric
regression budget when a baseline is supplied. Without `--baseline-exe`, it
records current timings and cannot establish a regression comparison. Run it
without other CPU-heavy work. `--exe PATH` selects the current binary.

Use pre-feature commit `f898d1e` as the baseline, built with the same compiler,
Release flags and GMP/MPFR libraries as the current program. A separate checkout
keeps the current source and uncommitted changes intact:

```text
git worktree add --detach ../JacobiRoots-baseline f898d1e
```

On Linux, install the GMP/MPFR development libraries, then configure and build:

```text
cmake -S ../JacobiRoots-baseline -B ../JacobiRoots-baseline/build -DCMAKE_BUILD_TYPE=Release
cmake --build ../JacobiRoots-baseline/build --config Release
```

On Windows, use CLion's bundled MinGW instead of CMake's default compiler selection.
For example, in PowerShell (adjust the CLion installation directory if needed):

```powershell
$clionDir = 'C:/Program Files/JetBrains/CLion 2026.1'
$cmakeTool = "$clionDir/bin/cmake/win/x64/bin/cmake.exe"
& $cmakeTool -S ../JacobiRoots-baseline -B ../JacobiRoots-baseline/build -G Ninja "-DCMAKE_CXX_COMPILER=$clionDir/bin/mingw/bin/g++.exe" "-DCMAKE_MAKE_PROGRAM=$clionDir/bin/ninja/win/x64/ninja.exe" -DCMAKE_BUILD_TYPE=Release
& $cmakeTool --build ../JacobiRoots-baseline/build
python -m tests.benchmark --baseline-exe ../JacobiRoots-baseline/build/JacobiRoots.exe --output docs/verification/benchmark.json
```

To repeat the symmetric output comparisons, run the golden test against both
binaries. The ordinary suite tests the current binary; select the baseline with
`JACOBI_EXE` and run only the golden test (the old binary has no `-b` option):

```sh
JACOBI_EXE=../JacobiRoots-baseline/build/JacobiRoots python -m unittest tests.test_symmetric.SymmetricRegression.test_golden_outputs -v
```

In PowerShell, set `$env:JACOBI_EXE` to the baseline `.exe` path before that
unittest command and restore its previous value afterward. Both binaries must
match the same 18 normalized records, including exit codes, stderr and the
retained `-o` case.

## Saved audit results

Reports under `docs/verification/` retain the 2026-10-06 Windows audit's actual
coverage, executable hashes and timing samples. They are snapshots; rerun the
commands above after changing the executable. The original Linux execution
reported sanitizer runs, 915 stdout comparisons, 193 file comparisons and about
42,000 numerical checks. Those historical counts are distinct from the saved
audit coverage.

| Saved Windows report | Result |
| --- | --- |
| [Regression](verification/2026-10-06-windows-regression.json) | Release/Debug builds, strict compile, 41 passing tests through CTest, Debug spot check |
| [Independent numerics](verification/2026-10-06-windows-adversarial.json) | 248 runs, 708 roots, 62 reflection checks, no failures; actual rows and summaries retained |
| [Symmetric comparisons](verification/2026-10-06-windows-symmetric.json) | All 18 current/pre-feature output records match |
| [Benchmarks](verification/2026-10-06-windows-benchmark.json) | Two runs per case: symmetric all 5.160 s (-1.55%), general all 3.085 s, symmetric single 2.755 s (-2.49%) |
| [Adversarial, worker processes](verification/2026-10-07-parallel-process-adversarial.json) | Fresh 2026-10-08 final atomic-source Windows audit: forced processes at default `-j`; 248 root runs, 708 root checks, 62 reflections, 112 weight runs; zero failures |
| [Adversarial, threads](verification/2026-10-07-parallel-thread-adversarial.json) | Fresh 2026-10-08 final atomic-source TLS Windows audit: forced threads at default `-j`; same counts, zero failures |
| [Parallel execution and verification](verification/2026-10-08-parallel-roots-execution.md) | Current Windows/Linux results, protocol/function map, calibration, build/test commands, accepted limits, 28 chronological rulings and completed grid (32 measured/4 capped cases) |

Small timing differences are noisy. If a comparison approaches the 10% limit,
repeat with `--runs 4` before interpreting it as a regression.
