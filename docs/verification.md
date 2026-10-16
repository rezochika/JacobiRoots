# Repeatable verification

Run these commands from the repository root. Python 3.9+ and the GMP/MPFR C++ build
are required. The scripts use only the Python standard library, except that the
optional `ArbComparison` test imports python-flint when it is installed.

## Regression suite

```text
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
```

CTest selects the executable belonging to its build through `JACOBI_EXE`; it does
not accidentally test a different Release or Debug binary. `-C Release` selects
the configuration for multi-config generators. Set `Python3_EXECUTABLE` at CMake configure time if
Python cannot be found, or set `BUILD_TESTING=OFF` to build without test discovery.
With testing enabled, CMake also builds the private `jacobi_parallel_probe` and
`jacobi_hardware_probe` executables. CTest supplies their paths through
`JACOBI_PARALLEL_PROBE` and `JACOBI_HARDWARE_PROBE`. Direct Python runs find them
beside `JACOBI_EXE`, unless those variables override the paths. Missing helpers
fail with build instructions; build all targets with `BUILD_TESTING=ON` before
running the parallel suite.

Outside CTest, the harness discovers `cmake-build-release`, `cmake-build-debug`
and `build`, including their Release/Debug/RelWithDebInfo/MinSizeRel directories
and Windows/POSIX executable names. `JACOBI_EXE` overrides discovery.
Run `python -m unittest discover -s tests -t . -v` for the direct Python suite.

`tests/test_weights.py` covers the weights (`-w`): known values, the output format, statuses, the
precision refinements, and two independent oracles from `tests/jacobi_check.py`. Szegő's classical
weight formula is evaluated exactly at both ends of a Sturm-refined zero bracket where the integral
`mu_0` is known: exact for two integer parameters, a rational multiple of pi for two half-integers,
and a rational multiple of sqrt(2) for one of each. The rule's moments are checked for degrees up to
`2n - 1`, and in those three cases the sum rule checks the sum of the weights against `mu_0`.
Its optional `ArbComparison` test compares Gauss–Legendre weights digit for digit with Arb's
certified weights; it runs only when python-flint is installed (`pip install python-flint`) and
is skipped otherwise. Its four golden
records (`tests/golden/weights_*.txt`) are written by `tests/make_golden.py` with the others; they are
checked by `tests/test_weights.py` and, as anchored `-j 1` references, by `tests/test_parallel.py`, but not by
the symmetric baseline comparison.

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
The 39 cases include parameters near −1, large and unequal parameters, odd and
even degrees, an exact rounding tie, fixed `-B`, weight tiers and ladder rounds,
and `-o` files. Two independently anchored weight cases pin the degree-nine
endpoint weight's `bits=429 B=493 max_newton_steps=5` and the degree-319
refinement's `max_newton_steps=4`; both also compare `-o` files.
It compares stdout with only timings normalized, stderr, exit
status and output files. It also checks default worker selection above and below
the threshold, CLI failures, `-j` with `-k`, worker failures, 300 worker processes
(beyond the C runtime's 512-stream limit), killed-main containment, inherited
handle isolation and closed stdout. These checks provide output-identity evidence
for their actual cases; benchmark timing does not prove identity for every grid run.

The private probes establish engagement separately from numerical equality.
Three actual `run_threads` callbacks must reach a bounded rendezvous on distinct
worker threads. A fixture-only observer counts real worker-thread cleanup calls
through the program's automatic and forced CLI paths. An independent program
asks the same C++ runtime for `hardware_concurrency()` and sets the default-job
expectation, including unknown zero and one-worker defaults. Linux lifetime
coverage completes a real worker response, observes that worker stopped by
`SIGSTOP`, then kills its spawning parent while keeping protocol stdin open.
This isolates `PR_SET_PDEATHSIG` from per-task parent checks and stdin EOF.

Environment variables below are **for tests only**, absent from public usage:

- `JACOBI_PARALLEL=serial|thread|process` forces a backend and bypasses its size
  threshold. `-k`, `-j 1` and one-task regions stay serial. Forcing threads with
  non-thread-safe MPFR exits 2 with
  `JACOBI_PARALLEL=thread: the linked MPFR is not thread-safe`.
- `JACOBI_WORKER_FAIL_AT=<task id>` makes a worker process exit 3 at that task.
  IDs start at 0 and count tasks sent across regions; serial regions take no ID.
  The main process reports `parallel worker failed`, cleans up and exits 2.
- `JACOBI_PARALLEL_REPS=<r>` and `JACOBI_PARALLEL_CONCURRENCY=<c>` repeat each
  determinism comparison r times with c executable runs at once. For 39 cases
  and three worker counts, `r=20` means 2,340 parallel thread runs; `r=5` means
  585 parallel process runs. Each stress invocation also creates 39 anchored
  serial references. The original October 8 stresses used 37 cases (2,220/555
  comparisons); their results retain that historical count in the execution
  report. Up to four `-j 16` runs may use 64 workers at once.
- `JACOBI_PARALLEL_NO_JOB=1` disables the process lifetime tie: Windows job,
  Linux parent-death signal, or other POSIX parent checks. In the lifetime test,
  captured main stdout reaches EOF when the main process ends; captured stderr
  remains open until the last untied worker ends.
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
directory name. To verify both automatic backends, prepare separate nonTLS and
TLS MPFR installations. Their GMP headers and library must match the GMP linked
by the application; avoid mixing headers for one GMP installation with another
installation's DLL import library or static archive. The retained Windows run
used static MPFR 4.2.2 and matching static GMP 6.1.0. Its official source signature
was verified and public headers were unmodified; these dependencies are local
build inputs, not shipped repository assets.

For example, in Git Bash with CLion's MinGW, CMake and Ninja on PATH, set the
prefixes below to your actual installations:

```sh
export PATH="/c/Program Files/JetBrains/CLion 2026.1/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.1/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.1/bin/ninja/win/x64:$PATH"
MPFR_TLS_ROOT="C:/deps/mpfr-tls"
MPFR_SERIAL_ROOT="C:/deps/mpfr-serial"
GMP_ROOT="C:/deps/gmp-static"
cmake -S . -B cmake-build-ts -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER="C:/Program Files/JetBrains/CLion 2026.1/bin/mingw/bin/g++.exe" -DJACOBI_MPFR_ROOT="$MPFR_TLS_ROOT" -DGMP_INCLUDE_DIR="$GMP_ROOT/include" -DGMP_LIBRARY="$GMP_ROOT/lib/libgmp.a"
cmake --build cmake-build-ts
JACOBI_PARALLEL=thread cmake-build-ts/JacobiRoots.exe -n 4 -j 2
JACOBI_EXE=cmake-build-ts/JacobiRoots.exe python -m unittest discover -s tests -t . -v
```

For `cmake-build-release`, use the same configuration with that build-directory
name and `-DJACOBI_MPFR_ROOT="$MPFR_SERIAL_ROOT"`;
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

To build the dependencies, provide matching `include/gmp.h` and `lib/libgmp.a`
at `$GMP_ROOT`, extract the official [MPFR source](https://www.mpfr.org/mpfr-4.2.2/),
and configure each variant in its own build directory:

```sh
../mpfr-4.2.2/configure --host=x86_64-w64-mingw32 --enable-thread-safe --disable-shared --enable-static --disable-dependency-tracking --with-gmp="$GMP_ROOT" --prefix="$MPFR_TLS_ROOT" CC=gcc CFLAGS=-O2 MAKE=mingw32-make
mingw32-make
mingw32-make install
```

Use `--disable-thread-safe` and `--prefix="$MPFR_SERIAL_ROOT"` for the other
variant. In the retained Windows setup, libtool command-line quoting prevented
the ordinary build. Its manual fallback used the **generated `DEFS` in `build/src/Makefile`**,
removing only `-DLT_OBJDIR=\".libs/\"`; MPFR has no `config.h` to substitute for
these feature macros. TLS `DEFS` includes `-DMPFR_USE_THREAD_SAFE=1` and
`-DMPFR_USE_C11_THREAD_SAFE=1`. From `build/src`, compile upstream `src/*.c`
and `get_patches.c` (generated with upstream `tools/get_patches.sh` and `PATCHES`).
Each compilation uses those generated flags, `-O2`, the upstream source
directory, `$GMP_ROOT/include` and the current build directory as include paths.
The generated `mparam.h` is found through `-I.`. Exactly five included fragments
are excluded as standalone translation units: `add1sp1_extracted.c`,
`jyn_asympt.c`, `mul_1_extracted.c`, `round_raw_generic.c`, `sub1sp1_extracted.c`.
Other compilation failures must be investigated. Archive the 257 objects with
`ar rcs libmpfr.a`; install it and upstream `mpfr.h`, `mpf2mpfr.h` into the
prefix. Verify version, TLS flag and arithmetic before using the library.
The retained [execution report](verification/2026-10-08-parallel-roots-execution.md)
records the actual dependency versions and verification for that setup.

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

On Windows, the handle allowlist restricts worker inheritance to protocol
stdin/stdout and the main process's stderr. On POSIX, the pool marks its parent
pipe ends `FD_CLOEXEC`; arbitrary descriptors inherited by the main process
without `FD_CLOEXEC` may also pass to workers.
Construction rollback and exceptional unwinding terminate/reap workers and close
resources. Focused Windows fault probes have checked job setup/assignment/resume
failure and allocation failure during pool construction. Malformed replies and
allocation failure during an already active region currently have code-inspection
coverage rather than repeated fault-injection evidence. The new degree-nine
endpoint-weight guard detects dropping the merged weight `edge`, and the
degree-319 guard detects one neighboring-root Newton-step accumulator error.
The original reported wrong-slot mutation was unavailable, and two other
examined wrong-slot variants survive these two cases. Refine-only composite
regions and broader rare endpoint/step variants therefore remain coverage gaps.

The retained [execution report](verification/2026-10-08-parallel-roots-execution.md)
records the completed 2026-10-08 Windows and local Ubuntu 22.04 verification,
source revisions, test counts, canonical audit hashes, calibration, full grid and
28 historical decisions. Its [October 9 follow-up](verification/2026-10-08-parallel-roots-execution.md#follow-up-verification--2026-10-09)
records new engagement/default/lifetime guards, representative mutation
evidence and fresh verification separately. The final review of `16e13b0..b385d20` approved the
original branch with all five findings addressed and no open Critical or
Important issue. macOS and other POSIX systems remain unverified. Optional Arb
comparison and the large `xcheck` were unavailable, so no fresh Arb agreement is
claimed. The earlier externally reported Ubuntu 24.04 pass and the completed
local October 9 Ubuntu 24.04 follow-up have separate attribution in the report.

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
The runner passes no `-j`, so the current binary uses its default worker count and
`symmetric_all` runs in parallel on a multi-core host, while the pre-feature
baseline is serial. For a serial-to-serial comparison, set the test-only
`JACOBI_PARALLEL=serial` for the runner (the baseline ignores it).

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

## Saved results of the release

The release evidence belongs to commit `5fb6e43`, whose `main.cpp`, `CMakeLists.txt` and `tests/` are
unchanged in tags v1.0.0 to v1.0.2. It is saved under `reproducibility/results/`; see
[reproducibility/README.md](../reproducibility/README.md) for the native matrix, the Arb reference checks, the
normalization sweep and the comparisons. The two reports for the commands above are those of the Windows
Release build (executable SHA-256 `8db53f0be6e29100ed0fa0cb80a5083eafba00d2619eebb13b59082ad1c59946`), from
2026-10-07:

| Saved Windows report | Result |
| --- | --- |
| [Regression](../reproducibility/results/2026-10-07-windows/ctest-5fb6e43.log) | The CTest target `jacobi_regression` ran 91 Python unittest cases, all passing; none was skipped (python-flint was installed, so `ArbComparison` ran) |
| [Independent numerics](../reproducibility/results/2026-10-07-windows/verify-adversarial-5fb6e43.json) | 248 runs (124 all-roots, 124 single-root), 708 roots, 62 reflection checks, 8 exact tie polynomials and 112 weight runs with 336 weights, of which 168 were also checked against Szegő's formula where `mu_0` is known exactly; no failures |

The Linux reproduction of tag v1.0.0 by the GitHub Actions workflow
([`results/2026-10-07-linux/`](../reproducibility/results/2026-10-07-linux/README.md); a different executable,
SHA-256 `5e72c5ac…`) passed CTest, and its verifier report has the same counts.

## Saved results of the parallel backends (`-j`)

These reports under `docs/verification/` belong to the later `-j` builds of 2026-10-08, not to the release build
above or to the pre-weights build below.

| Saved report (`-j` builds) | Result |
| --- | --- |
| [Adversarial, worker processes](verification/2026-10-07-parallel-process-adversarial.json) | Fresh 2026-10-08 final atomic-source Windows audit: forced processes at default `-j`; 248 root runs, 708 root checks, 62 reflections, 112 weight runs; zero failures |
| [Adversarial, threads](verification/2026-10-07-parallel-thread-adversarial.json) | Fresh 2026-10-08 final atomic-source TLS Windows audit: forced threads at default `-j`; same counts, zero failures |
| [Parallel execution and verification](verification/2026-10-08-parallel-roots-execution.md) | Original Windows/local Linux results, protocol/function map, calibration, build/test commands, accepted limits, all 28 historical decisions and completed grid (32 measured/4 capped cases) |

## Earlier snapshot (before the weights)

The 2026-10-06 reports under `docs/verification/` retain the Windows audit of an earlier build (executable SHA-256
`9314c2d2c6a65a393417bc1cd69ebb0d2345dd29ce286eda6baac2c7808a798c`), made before `-w` existed: its regression
suite had 41 tests, and its verifier report has no weight checks. They are kept as a historical record and as the
only saved runs of the symmetric comparison and the benchmark. The original Linux execution reported sanitizer
runs, 915 stdout comparisons, 193 file comparisons and about 42,000 numerical checks. Those historical counts are
distinct from the saved audit coverage.

| Saved Windows report (pre-weights build) | Result |
| --- | --- |
| [Regression](verification/2026-10-06-windows-regression.json) | Release/Debug builds, strict compile, 41 passing tests through CTest, Debug spot check |
| [Independent numerics](verification/2026-10-06-windows-adversarial.json) | 248 runs, 708 roots, 62 reflection checks, no failures; actual rows and summaries retained |
| [Symmetric comparisons](verification/2026-10-06-windows-symmetric.json) | All 18 current/pre-feature output records match |
| [Benchmarks](verification/2026-10-06-windows-benchmark.json) | Two runs per case: symmetric all 5.160 s (-1.55%), general all 3.085 s, symmetric single 2.755 s (-2.49%) |

Small timing differences are noisy. If a comparison approaches the 10% limit,
repeat with `--runs 4` before interpreting it as a regression.
