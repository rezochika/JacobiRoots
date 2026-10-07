# JacobiRoots native results

| Case | n | alpha | beta | d | Mode | Status | max node radius | max weight rel. radius | Wall time (s, median) | Peak memory (MB) | Independent check |
|---|---:|---|---|---:|---|---|---|---|---:|---:|---|
| **Complete rule (all roots), with weights** | | | | | | | | | | | |
| leg-1000-d100 | 1000 | 0 | 0 | 100 | all | COMPLETE_ENCLOSURE | 5.00e-101 | 4.69e-100 | 1.47 | 5.9 | all 1000 nodes+weights (500 printed, symmetric); moments 0-4 + Arb Legendre |
| cheb1-1000-d100 | 1000 | -1/2 | -1/2 | 100 | all | COMPLETE_ENCLOSURE | 5.00e-101 | 5.69e-102 | 1.24 | 5.8 | all 1000 nodes+weights (500 printed, symmetric); moments 0-4 |
| geg-1001-d60 | 1001 | 3/2 | 3/2 | 60 | all | COMPLETE_ENCLOSURE | 5.00e-61 | 4.32e-60 | 1.16 | 5.6 | all 1001 nodes+weights (501 printed, symmetric); moments 0-4 |
| int-1000-d100 | 1000 | 3 | 1 | 100 | all | COMPLETE_ENCLOSURE | 5.00e-101 | 4.16e-100 | 3.51 | 6.5 | all 1000 nodes+weights; moments 0-4 |
| gen-1000-d100 | 1000 | 1/3 | -1/4 | 100 | all | COMPLETE_ENCLOSURE | 5.00e-101 | 4.69e-100 | 3.55 | 6.5 | all 1000 nodes+weights; moments 0-4 |
| gen-100-d1000 | 100 | 1/3 | -1/4 | 1000 | all | COMPLETE_ENCLOSURE | 4.99e-1001 | 4.10e-1000 | 0.32 | 6.6 | all 100 nodes+weights; moments 0-4 |
| gen-1000-d1000 | 1000 | 1/3 | -1/4 | 1000 | all | COMPLETE_ENCLOSURE | 5.00e-1001 | 4.49e-1000 | 28.9 | 12.6 | all 1000 nodes+weights; moments 0-4 |
| endpoint-500-d100 | 500 | -99/100 | 1/2 | 100 | all | COMPLETE_ENCLOSURE | 5.00e-101 | 4.57e-100 | 0.85 | 5.9 | all 500 nodes+weights; moments 0-4 |
| sym-endpoint-1000-d50 | 1000 | -999/1000 | -999/1000 | 50 | all | COMPLETE_ENCLOSURE | 5.00e-51 | 4.35e-50 | 1.06 | 5.7 | all 1000 nodes+weights (500 printed, symmetric); moments 0-4 |
| large-alpha-500-d50 | 500 | 50 | 1/7 | 50 | all | COMPLETE_ENCLOSURE | 5.00e-51 | 4.83e-50 | 0.71 | 5.8 | all 500 nodes+weights; moments 0-4 |
| decimal-200-d60 | 200 | 0.7 | -0.5 | 60 | all | COMPLETE_ENCLOSURE | 5.00e-61 | 3.94e-60 | 0.13 | 5.4 | all 200 nodes+weights; moments 0-4 |
| gen-3000-d100 | 3000 | 1/3 | -1/4 | 100 | all | COMPLETE_ENCLOSURE | 5.00e-101 | 4.91e-100 | 38.9 | 9.3 | all 3000 nodes+weights; moments 0-4 |
| gen-10000-d20 | 10000 | 1/3 | -1/4 | 20 | all | COMPLETE_ENCLOSURE | 5.00e-21 | 4.87e-20 | 258 | 13.9 | all 10000 nodes+weights; moments 0-4 |
| tie-n2-d1 | 2 | 7/10 | -1/2 | 1 | all | COMPLETE_ENCLOSURE | 5.01e-02 | 1.98e-01 | 0.016 | 5.2 | all 2 nodes+weights; moments 0-3 |
| tie-n2-d1-refl | 2 | -1/2 | 7/10 | 1 | all | COMPLETE_ENCLOSURE | 5.01e-02 | 1.98e-01 | 0.014 | 5.2 | all 2 nodes+weights; moments 0-3 |
| exact-n2-d10 | 2 | 0 | 6 | 10 | all | COMPLETE_ENCLOSURE | 3.34e-11 | 3.01e-10 | 0.012 | 5.2 | all 2 nodes+weights; moments 0-3 |
| **Selected node and weight (-k), with weights** | | | | | | | | | | | |
| leg-1e6-k250000-d50 | 1000000 | 0 | 0 | 50 | k=250000 | ISOLATED_BY_BRUNS | 6.75e-52 | 8.71e-51 | 3.21 | 104.4 | node+weight + Arb Legendre |
| gen-1e5-k0-d50 | 100000 | 1/3 | -1/4 | 50 | k=0 | ISOLATED_BY_STURM | 6.94e-53 | 4.87e-52 | 0.65 | 23.4 | node+weight |
| gen-1e5-k50000-d50 | 100000 | 1/3 | -1/4 | 50 | k=50000 | ISOLATED_BY_STURM | 3.40e-51 | 5.18e-51 | 0.62 | 23.4 | node+weight |
| gen-1e5-k99999-d50 | 100000 | 1/3 | -1/4 | 50 | k=99999 | ISOLATED_BY_STURM | 2.67e-51 | 1.31e-50 | 0.54 | 23.4 | node+weight |
| gen-1e6-k500000-d30 | 1000000 | 1/3 | -1/4 | 30 | k=500000 | ISOLATED_BY_STURM | 5.99e-32 | 2.23e-31 | 5.13 | 158.2 | node+weight |
| gen-1e6-k0-d100 | 1000000 | 1/3 | -1/4 | 100 | k=0 | ISOLATED_BY_STURM | 1.10e-102 | 1.22e-100 | 6.06 | 219.3 | node+weight |
| gen-1e7-k5000000-d20 | 10000000 | 1/3 | -1/4 | 20 | k=5000000 | ISOLATED_BY_STURM | 1.96e-21 | 4.71e-21 | 55.9 | 1536.2 | node+weight |
| endpoint-1e5-k0-d50 | 100000 | -99/100 | 1/2 | 50 | k=0 | ISOLATED_BY_STURM | 1.41e-51 | 9.16e-51 | 0.52 | 23.4 | node+weight |
| large-alpha-1e4-k0-d30 | 10000 | 50 | 1/7 | 30 | k=0 | ISOLATED_BY_STURM | 4.23e-31 | 6.65e-31 | 0.12 | 7.5 | node+weight |
| int-1e5-k12345-d100 | 100000 | 3 | 1 | 100 | k=12345 | ISOLATED_BY_STURM | 6.10e-102 | 4.15e-101 | 0.60 | 26.4 | node+weight |
| gen-1000-k10-d1000 | 1000 | 1/3 | -1/4 | 1000 | k=10 | ISOLATED_BY_STURM | 2.77e-1001 | 5.96e-1001 | 0.076 | 6.7 | node+weight |
| gen-100-k0-d5000 | 100 | 1/3 | -1/4 | 5000 | k=0 | ISOLATED_BY_STURM | 3.68e-5001 | 5.36e-5001 | 3.27 | 17.2 | node+weight |
| gen-50-k0-d10000 | 50 | 1/3 | -1/4 | 10000 | k=0 | ISOLATED_BY_STURM | 9.56e-10002 | 1.83e-10001 | 43.6 | 48.4 | node+weight |
| tie-n2-k0-d1 | 2 | 7/10 | -1/2 | 1 | k=0 | ISOLATED_BY_STURM | 5.01e-02 | 4.05e-02 | 0.015 | 5.2 | node+weight |
| **Cost of weights: the same inputs without -w** | | | | | | | | | | | |
| gen-1000-d100-nw | 1000 | 1/3 | -1/4 | 100 | all | COMPLETE_ENCLOSURE | 5.00e-101 | - | 3.08 | 5.8 | all 1000 nodes |
| gen-1e6-k500000-d30-nw | 1000000 | 1/3 | -1/4 | 30 | k=500000 | ISOLATED_BY_STURM | 5.99e-32 | - | 5.09 | 158.1 | node |
| **Explicit failure semantics (fixed -B, no automatic retries)** | | | | | | | | | | | |
| fail-digits-B70 | 20 | 1/3 | -1/4 | 20 | all | DIGITS_NOT_CERTIFIED | 2.03e-20 | 7.60e-18 | 0.016 | 5.2 | all 20 nodes+weights; moments 0-4 (weaker claims) |
| fail-weights-B115 | 50 | 0 | 0 | 30 | all | WEIGHTS_NOT_CERTIFIED | 4.97e-31 | 4.88e-30 | 0.015 | 5.2 | all 50 nodes+weights (25 printed, symmetric); moments 0-4 + Arb Legendre (weaker claims) |
| fail-complete-B1 | 13 | -1/2 | -1/2 | 5 | all | NOT_CERTIFIED | 3.01e-01 | - | 0.015 | 5.2 | all 7 intervals contain a zero |
| fail-index-k-B1 | 6 | 1/3 | -1/4 | 5 | k=2 | STURM_FAILED | 6.43e-01 | - | 0.014 | 5.2 | interval contains a zero |

Machine: 11th Gen Intel(R) Core(TM) i9-11900K @ 3.50GHz, 16 logical cores, 31.8 GB RAM; Windows-11-10.0.26300-SP0. Executable C:\Users\rezoc\CLionProjects\JacobiRoots-5fb6e43\build-release\JacobiRoots.exe (SHA-256 8db53f0be6e29100ed0fa0cb80a5083eafba00d2619eebb13b59082ad1c59946), compiler strings: GCC: (GNU) 15.2.0; GCC: (xPack MinGW-w64 GCC x86_64) 15.2.0; main.cpp and CMakeLists.txt in the worktree (commit 5fb6e439a5d1) are identical (git diff --quiet; byte-identical once the CRLF line endings of the checkout are converted to LF) to commit 5fb6e43. Python 3.14.0, python-flint 0.9.0 (FLINT 3.6.0). Wall time: median of 1 or 3 runs per case (3 if the first run took under 20 s, else 1), measured end to end around process creation and exit with perf_counter; peak memory: peak working set (psapi GetProcessMemoryInfo after exit), the maximum over the runs (1 MB = 2^20 bytes). Generated 2026-10-07T11:11:38+00:00.

Data: `native-results.json` (raw values; each row's formatted cells are under `cases[].table`).
