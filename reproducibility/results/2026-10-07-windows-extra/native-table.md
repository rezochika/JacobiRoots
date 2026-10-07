# JacobiRoots native results

| Case | n | alpha | beta | d | Mode | Status | max node radius | max weight rel. radius | Wall time (s, median) | Peak memory (MB) | Independent check |
|---|---:|---|---|---:|---|---|---|---|---:|---:|---|
| **Selected node and weight (-k), with weights** | | | | | | | | | | | |
| tie-n2-k1-d1-refl | 2 | -1/2 | 7/10 | 1 | k=1 | ISOLATED_BY_STURM | 5.01e-02 | 4.05e-02 | 0.013 | 5.2 | node+weight |
| hard-alpha-2e5-k0-d20 | 200000 | 1000 | 0 | 20 | k=0 | ISOLATED_BY_STURM | 7.13e-23 | 1.71e-20 | 49.3 | 462.7 | node+weight |
| **Explicit failure semantics (fixed -B, no automatic retries; one natural failure)** | | | | | | | | | | | |
| fail-bruns-k-B1 | 4 | 0 | 0 | 5 | k=0 | BRUNS_AND_STURM_FAILED | 8.34e-01 | - | 0.013 | 5.2 | interval contains a zero |
| natural-fail-huge-alpha | 5 | 10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000 | 10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001 | 20 | all | NOT_CERTIFIED | 2.47e-186 | - | 0.015 | 5.3 | all 5 intervals contain a zero |

Machine: 11th Gen Intel(R) Core(TM) i9-11900K @ 3.50GHz, 16 logical cores, 31.8 GB RAM; Windows-11-10.0.26300-SP0. Executable C:\Users\rezoc\CLionProjects\JacobiRoots-5fb6e43\build-release\JacobiRoots.exe (SHA-256 8db53f0be6e29100ed0fa0cb80a5083eafba00d2619eebb13b59082ad1c59946), compiler strings: GCC: (GNU) 15.2.0; GCC: (xPack MinGW-w64 GCC x86_64) 15.2.0; main.cpp and CMakeLists.txt in the worktree (commit 5fb6e439a5d1) are identical (git diff --quiet; byte-identical once the CRLF line endings of the checkout are converted to LF) to commit 5fb6e43. Python 3.14.0, python-flint 0.9.0 (FLINT 3.6.0). Wall time: median of 1 or 3 runs per case (3 if the first run took under 20 s, else 1), measured end to end around process creation and exit with perf_counter; peak memory: peak working set (psapi GetProcessMemoryInfo after exit), the maximum over the runs (1 MB = 2^20 bytes). Generated 2026-10-07T13:01:02+00:00.

Data: `native-results.json` (raw values; each row's formatted cells are under `cases[].table`).
