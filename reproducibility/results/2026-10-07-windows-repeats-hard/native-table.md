# JacobiRoots native results

| Case | n | alpha | beta | d | Mode | Status | max node radius | max weight rel. radius | Wall time (s, median) | Peak memory (MB) | Independent check |
|---|---:|---|---|---:|---|---|---|---|---:|---:|---|
| **Selected node and weight (-k), with weights** | | | | | | | | | | | |
| hard-alpha-2e5-k0-d20 | 200000 | 1000 | 0 | 20 | k=0 | ISOLATED_BY_STURM | 7.13e-23 | 1.71e-20 | 61.4 | 462.7 | not run (--no-check) |

Machine: 11th Gen Intel(R) Core(TM) i9-11900K @ 3.50GHz, 16 logical cores, 31.8 GB RAM; Windows-11-10.0.26300-SP0. Executable C:\Users\rezoc\CLionProjects\JacobiRoots-5fb6e43\build-release\JacobiRoots.exe (SHA-256 8db53f0be6e29100ed0fa0cb80a5083eafba00d2619eebb13b59082ad1c59946), compiler strings: GCC: (GNU) 15.2.0; GCC: (xPack MinGW-w64 GCC x86_64) 15.2.0; main.cpp and CMakeLists.txt in the worktree (commit 5fb6e439a5d1) are identical (git diff --quiet; byte-identical once the CRLF line endings of the checkout are converted to LF) to commit 5fb6e43. Python 3.14.0, python-flint 0.9.0 (FLINT 3.6.0). Wall time: median of 3 runs per case (--repeat 3), measured end to end around process creation and exit with perf_counter; peak memory: peak working set (psapi GetProcessMemoryInfo after exit), the maximum over the runs (1 MB = 2^20 bytes). Generated 2026-10-07T14:22:51+00:00.

Notes:

- No independent check was run (not run (--no-check)): the Independent check column certifies nothing.

Data: `native-results.json` (raw values; each row's formatted cells are under `cases[].table`).
