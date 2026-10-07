# JacobiRoots native results

| Case | n | alpha | beta | d | Mode | Status | max node radius | max weight rel. radius | Wall time (s, median) | Peak memory (MB) | Independent check |
|---|---:|---|---|---:|---|---|---|---|---:|---:|---|
| **Complete rule (all roots), with weights** | | | | | | | | | | | |
| gen-1000-d1000 | 1000 | 1/3 | -1/4 | 1000 | all | COMPLETE_ENCLOSURE | 5.00e-1001 | 4.49e-1000 | 28.7 | 12.6 | not run (--no-check) |
| gen-3000-d100 | 3000 | 1/3 | -1/4 | 100 | all | COMPLETE_ENCLOSURE | 5.00e-101 | 4.91e-100 | 33.0 | 9.3 | not run (--no-check) |
| gen-10000-d20 | 10000 | 1/3 | -1/4 | 20 | all | COMPLETE_ENCLOSURE | 5.00e-21 | 4.87e-20 | 233 | 13.9 | not run (--no-check) |
| **Selected node and weight (-k), with weights** | | | | | | | | | | | |
| gen-1e7-k5000000-d20 | 10000000 | 1/3 | -1/4 | 20 | k=5000000 | ISOLATED_BY_STURM | 1.96e-21 | 4.71e-21 | 69.9 | 1536.2 | not run (--no-check) |
| gen-50-k0-d10000 | 50 | 1/3 | -1/4 | 10000 | k=0 | ISOLATED_BY_STURM | 9.56e-10002 | 1.83e-10001 | 45.5 | 48.4 | not run (--no-check) |

Machine: 11th Gen Intel(R) Core(TM) i9-11900K @ 3.50GHz, 16 logical cores, 31.8 GB RAM; Windows-11-10.0.26300-SP0. Executable C:\Users\rezoc\CLionProjects\JacobiRoots-5fb6e43\build-release\JacobiRoots.exe (SHA-256 8db53f0be6e29100ed0fa0cb80a5083eafba00d2619eebb13b59082ad1c59946), compiler strings: GCC: (GNU) 15.2.0; GCC: (xPack MinGW-w64 GCC x86_64) 15.2.0; main.cpp and CMakeLists.txt in the worktree (commit 5fb6e439a5d1) are identical (git diff --quiet; byte-identical once the CRLF line endings of the checkout are converted to LF) to commit 5fb6e43. Python 3.14.0, python-flint 0.9.0 (FLINT 3.6.0). Wall time: median of 3 runs per case (--repeat 3), measured end to end around process creation and exit with perf_counter; peak memory: peak working set (psapi GetProcessMemoryInfo after exit), the maximum over the runs (1 MB = 2^20 bytes). Generated 2026-10-07T13:01:55+00:00.

Notes:

- No independent check was run (not run (--no-check)): the Independent check column certifies nothing.

Data: `native-results.json` (raw values; each row's formatted cells are under `cases[].table`).
