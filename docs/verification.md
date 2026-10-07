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
$clionDir = 'C:/Program Files/JetBrains/CLion 2026.2.3'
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

Small timing differences are noisy. If a comparison approaches the 10% limit,
repeat with `--runs 4` before interpreting it as a regression.
