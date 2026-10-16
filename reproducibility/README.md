# Reproducing the article's native evidence

This directory reproduces the numerical evidence for JacobiRoots reported in the accompanying article
(T. Vashakmadze and R. Chikashua, *JacobiRoots: Certified Gauss–Jacobi Nodes and Weights for Rational Parameters*):
a native results table of the pinned build, independent Arb reference checks of printed nodes and printed
**unnormalized** Gauss–Jacobi weights, and timing comparisons with Arb/FLINT.

The article's saved results below describe the serial build from commit
`5fb6e439a5d1d2f905da6b1332611cdf3faa51b9`. The current checkout includes later parallel-execution changes to
`main.cpp` and `CMakeLists.txt`; its source and timings must not be attributed to that pinned build.
`native_results.py` records the selected executable's SHA-256 and compares the runner checkout's source files
with the pinned commit (Git objects, raw bytes, and bytes after CRLF-to-LF normalization). It also records source
provenance beside the executable when that checkout is discoverable. These are read-only provenance records,
not a requirement enforced by the runner. The original results remain historical evidence; fresh runs use
separate output directories.

## Requirements

- A Release-mode JacobiRoots executable (see the top-level [README](../README.md)). The current `compare_arb.py`
  requires a build accepting `-j 1`; use `--exe` explicitly. For the article's pinned build, use the historical
  harness described below.
- Python 3.9+ with [python-flint](https://pypi.org/project/python-flint/) 0.9.0 (`pip install python-flint==0.9.0`),
  which bundles FLINT 3.6.0 and its Arb ball arithmetic. Nothing else outside the standard library is needed.
- Run every command from the repository root.

## The scripts

| Script | What it does |
|---|---|
| `native_results.py` | Runs the 40-case matrix (complete rules, selected nodes up to $n=10^7$, up to $10^4$ digits, exact ties in both modes, a tiny endpoint weight at $\alpha=1000$, the cost of weights, all five failure statuses with a fixed `-B`, and one natural failure) on the native executable; records exit code, status, radii, wall time (median of 3 runs below 20 s), peak memory and determinism; calls the Arb checker once per case on the first run's saved output (subject to the selected check options); writes `native-results.json`, `native-table.md` and `native-table.tex`. |
| `arb_reference.py` | The independent reference checker (below). Also usable on its own. |
| `compare_arb.py` | Times the selected executable with explicit `-j 1` against Arb's certified Gauss–Legendre routine (Johansson–Mezzarobba) and, for general $\alpha,\beta$, against the closest certified generic routes: all zeros (route G: FLINT's real-root isolation of the exact polynomial plus Arb weights and correct rounding in user code) and one selected zero from scratch (route S: Sturm-count bracketing from $[-1,1]$, Newton with precision doubling, a Sturm proof, the Szegő weight and correct rounding, all with the machinery of `arb_reference.py`, no start value from JacobiRoots). Route S is Python user code on python-flint, in the same environment as the checker; its time per recurrence step is mostly interpreter and call overhead, so the report leads with its implementation-independent cost, the number of O(n) passes, and gives the time per step next to JacobiRoots' time per unit of $n$. Every compared value is cross-checked digit for digit. Writes `compare-arb.json` and `compare-arb.md`. |
| `normalization_sweep.py` | Checks the normalization $\mu_0$ over about 100 distinct $(\alpha,\beta)$ chosen to exercise every branch of `main.cpp`'s normalization code (closed forms $R$, $R\pi$, $R\sqrt2$; MPFR lnGamma, including $s+1\le0$, parameters near $-1$, every region of lnGamma around its minimum, large parameters up to 2 bits below the exponent cap $2^{2^{24}}$; the `-w` range check from 2 bits above it). Runs the executable in all-roots mode with `-w` ($n\in\{3,8\}$, $d\in\{30,100\}$) and, for about 20 pairs, with `-k`; calls the Arb checker on every run (every node and weight, and the moment sum rule $\mu_0,\dots,\mu_4$ for complete rules). The cases beyond the cap must be refused (exit 2) and are reported separately; any other refusal, or an out-of-range case that is accepted, is a failure. Writes `normalization-sweep.json`, `normalization-sweep.md` and the raw output of every run. |
| `paper_tables.py` | Formats the article's compact Tables 5 and 8 (LaTeX files `table5.tex`, `table8.tex`) from the saved JSON reports; no number is typed by hand. |
| `test_*.py` | Unit tests of the scripts (`python -m unittest discover -s reproducibility -t .`). |

## The independent reference checker

`arb_reference.py` shares no code with the program and differs from it in every layer below; its index proof
uses the same Sturm-sequence principle as the program's pivot counts, in an independent formulation, and its Arb
arithmetic (FLINT) ultimately builds on GMP and MPFR, as the program does:

| | JacobiRoots (`main.cpp`) | `arb_reference.py` |
|---|---|---|
| Polynomial | monic Jacobi matrix $J_n$ | DLMF 18.9.2 standard normalization, as a ratio recurrence |
| Arithmetic | GMP integers, MPFR with directed rounding | Arb ball arithmetic (python-flint) |
| Zero and index | dyadic residual bound; completeness or Sturm/Bruns | Sturm sign counts at exact dyadic points $x^*\pm\varepsilon$ around each zero |
| Weight | node products (all zeros) or eigenvector bound with a spectral gap (`-k`) | Szegő's formula $w=K_n/((1-x^2)P_n'(x)^2)$, $P_n'$ from the $(\alpha+1,\beta+1)$ family |
| Normalization $\mu_0$ | closed forms (integer/half-integer $\le2^{16}$) or MPFR lnGamma | Arb `lgamma` of exact rational arguments, inside $K_n$ |

For every checked line it proves the index, the containment of the true value in the printed interval, and the
correct rounding of the printed decimal (nodes: $d$ places; weights: $d$ significant digits; half away from zero; exact
node ties decided exactly). It also checks the summary maxima, the printed format, the exit code, and the claims of
each failure status. For complete rules it checks that balls built from every printed value and radius contain the
exact moments $\mu_0,\dots,\mu_4$, which tests the normalization of every weight at once. For Legendre it also compares
with Arb's dedicated `legendre_p_root`.

## Commands

```sh
python -m unittest discover -s reproducibility -t .
python -m reproducibility.native_results --exe build/JacobiRoots --outdir reproducibility/results/my-run --full-limit 20000 --strict
python -m reproducibility.compare_arb --exe build/JacobiRoots --outdir reproducibility/results/my-compare
python -m reproducibility.compare_arb --exe build/JacobiRoots --routes S --outdir reproducibility/results/my-compare-s
python -m reproducibility.normalization_sweep --outdir reproducibility/results/my-sweep
```

`--routes S` runs only the one-node cases of route S (`--cases S:A:B:N:K:D,...` selects others); `--s-bracket x`
replaces its default bracketing (cuts in the angle $\arccos x$ aimed by the counts) by plain bisection in $x$. Route S
caches the recurrence coefficients of $P_n$ as exact Arb numbers (3.7 GB at $n=10^7$); `--s-cache-steps 0` turns
this off (`arb_reference.py` alone regenerates them in every pass above $2^{15}$ steps, 2.2 to 2.5 times slower per
pass). `normalization_sweep --quick` (11 pairs, a few seconds) is its smoke test; `--list` lists the cases with their
branches.

`--exe PATH` selects the executable (on Windows use `build/JacobiRoots.exe`). The runners retain their historical
executable-discovery defaults, so select the current build explicitly when measuring it. Every JacobiRoots
invocation in the current comparison harness passes `-j 1`: the L/G/S timed cases, their untimed cross-checks,
and the timed startup baseline. This also applies to `-k` cases, which already execute serially and accept `-j 1`.
All three Arb workers set `flint.ctx.threads = 1`. The comparison therefore keeps its single-core contract even
when the executable's default all-roots worker count is automatic; it does not change the native matrix or the
normalization sweep's invocation or measurement policies.

`native_results --quick` is a one-minute smoke test. The native runner invokes the checker once per case, on the
first run's saved output, and compares subsequent runs for determinism. `--full-limit 20000` makes that check
verify every printed line in this matrix (otherwise complete rules above 1000 lines are sampled, except
`gen-3000-d100`, whose default limit is 3000; moment checks always cover all weights). `--no-check`, `--skip-check`,
or a program timeout can leave cases unchecked; `--strict` requires every selected case to be checked. One run
of the checker on its own:

```sh
python -m reproducibility.arb_reference --exe build/JacobiRoots -- -n 1000 -a 1/3 -b -1/4 -d 100 -w
```

Run the timing scripts on an otherwise idle machine. `compare_arb` waits for low system load before each sample and
records the load.

### Rebuilding the article's pinned serial program

The historical comparison harness at `6b0b19d9bf4a0fc044cbe8550e9d5e7f66be52ae` includes the quiet route S rerun
and uses `main.cpp` and `CMakeLists.txt` identical to the pinned program commit above. To reproduce that program
and its original comparison commands, use a separate checkout of that revision; the pinned executable predates
`-j` and needs this historical harness. From the current repository root:

```sh
git worktree add --detach ../JacobiRoots-article 6b0b19d9bf4a0fc044cbe8550e9d5e7f66be52ae
cd ../JacobiRoots-article
cmake -S . -B build-article -DCMAKE_BUILD_TYPE=Release
cmake --build build-article
python -m reproducibility.native_results --exe build-article/JacobiRoots --outdir reproducibility/results/my-article-run --full-limit 20000 --strict
python -m reproducibility.compare_arb --exe build-article/JacobiRoots --outdir reproducibility/results/my-article-compare
python -m reproducibility.compare_arb --exe build-article/JacobiRoots --routes S --outdir reproducibility/results/my-article-compare-s
```

On Windows add `.exe` to these executable paths. The saved results and table-generation commands below continue
to refer to the article's original runs; rebuilding on a different machine produces new measurements.

## Saved results

| Directory | Contents |
|---|---|
| `results/2026-10-07-windows/` | First 36 cases of the native matrix with full Arb checks (every printed line); CTest log and verifier report of the same executable |
| `results/2026-10-07-windows-extra/` | The 4 cases added after review (reflected tie in `-k` mode, $\alpha=1000$ single weight, `BRUNS_AND_STURM_FAILED`, a natural failure), with full checks |
| `results/2026-10-07-windows-repeats/`, `-repeats-hard/` | Three further timed runs (no checks) of each of the six native cases above 20 s; Table 5 shows the minimum of the four runs |
| `results/2026-10-07-windows-sweep/` | Normalization sweep: 105 distinct $(\alpha,\beta)$, 451 runs, all checked |
| `results/2026-10-07-windows-compare/` | Comparison with Arb/FLINT, routes L and G |
| `results/2026-10-07-windows-compare-single/` | Comparison with the from-scratch single-node Arb route S (measured while another benchmark ran on the machine; see the load columns); superseded by the quiet rerun below |
| `results/2026-10-07-windows-compare-single-quiet/` | Route S again, on the idle machine (started after five minutes below 8 % load with no other benchmark, 10 % gate before each run; recorded load during the runs 6–25 %, including the measured process); the route S rows of the article's Table 8 |
| `results/2026-10-07-linux/` | The Linux reproduction of tag `v1.0.0` by the GitHub Actions workflow (run 37643705397): verifier, native matrix with full checks, sweep, and the step log; all passed |

The article's Tables 5 and 8 are formatted with

```sh
python -m reproducibility.paper_tables native table5.tex reproducibility/results/2026-10-07-windows/native-results.json reproducibility/results/2026-10-07-windows-extra/native-results.json times=reproducibility/results/2026-10-07-windows-repeats/native-results.json times=reproducibility/results/2026-10-07-windows-repeats-hard/native-results.json
python -m reproducibility.paper_tables compare table8.tex reproducibility/results/2026-10-07-windows-compare/compare-arb.json reproducibility/results/2026-10-07-windows-compare-single-quiet/compare-arb.json
```


Machine: Intel Core i9-11900K (8 cores, 16 threads), 32 GB RAM, Windows 11 Pro 10.0.26300. Build: CLion 2026.2.3's
MinGW-w64 GCC 15.2.0, `-O3`, static GMP 6.3.0 and MPFR 4.2.2; executable SHA-256
`8db53f0be6e29100ed0fa0cb80a5083eafba00d2619eebb13b59082ad1c59946`. Python 3.14.0, python-flint 0.9.0 (FLINT 3.6.0).
The GitHub Actions workflow [`.github/workflows/reproduce.yml`](../.github/workflows/reproduce.yml) repeats the build,
the regression suite, the verifier, the native matrix and the sweep on Ubuntu when it is run (manually, or on a `v*`
tag).
