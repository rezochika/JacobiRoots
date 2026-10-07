# JacobiRoots native results

| Case | n | alpha | beta | d | Mode | Status | max node radius | max weight rel. radius | Wall time (s, median) | Peak memory (MB) | Independent check |
|---|---:|---|---|---:|---|---|---|---|---:|---:|---|
| **Complete rule (all roots), with weights** | | | | | | | | | | | |
| leg-1000-d100 | 1000 | 0 | 0 | 100 | all | COMPLETE_ENCLOSURE | 5.00e-101 | 4.69e-100 | 1.96 | 31.3 | all 1000 nodes+weights (500 printed, symmetric); moments 0-4 + Arb Legendre |
| cheb1-1000-d100 | 1000 | -1/2 | -1/2 | 100 | all | COMPLETE_ENCLOSURE | 5.00e-101 | 5.69e-102 | 1.56 | 32.4 | all 1000 nodes+weights (500 printed, symmetric); moments 0-4 |
| geg-1001-d60 | 1001 | 3/2 | 3/2 | 60 | all | COMPLETE_ENCLOSURE | 5.00e-61 | 4.32e-60 | 1.54 | 32.6 | all 1001 nodes+weights (501 printed, symmetric); moments 0-4 |
| int-1000-d100 | 1000 | 3 | 1 | 100 | all | COMPLETE_ENCLOSURE | 5.00e-101 | 4.16e-100 | 4.54 | 33.6 | all 1000 nodes+weights; moments 0-4 |
| gen-1000-d100 | 1000 | 1/3 | -1/4 | 100 | all | COMPLETE_ENCLOSURE | 5.00e-101 | 4.69e-100 | 4.76 | 33.7 | all 1000 nodes+weights; moments 0-4 |
| gen-100-d1000 | 100 | 1/3 | -1/4 | 1000 | all | COMPLETE_ENCLOSURE | 4.99e-1001 | 4.10e-1000 | 0.45 | 33.8 | all 100 nodes+weights; moments 0-4 |
| gen-1000-d1000 | 1000 | 1/3 | -1/4 | 1000 | all | COMPLETE_ENCLOSURE | 5.00e-1001 | 4.49e-1000 | 38.6 | 33.8 | all 1000 nodes+weights; moments 0-4 |
| endpoint-500-d100 | 500 | -99/100 | 1/2 | 100 | all | COMPLETE_ENCLOSURE | 5.00e-101 | 4.57e-100 | 1.11 | 40.6 | all 500 nodes+weights; moments 0-4 |
| sym-endpoint-1000-d50 | 1000 | -999/1000 | -999/1000 | 50 | all | COMPLETE_ENCLOSURE | 5.00e-51 | 4.35e-50 | 1.38 | 40.6 | all 1000 nodes+weights (500 printed, symmetric); moments 0-4 |
| large-alpha-500-d50 | 500 | 50 | 1/7 | 50 | all | COMPLETE_ENCLOSURE | 5.00e-51 | 4.83e-50 | 0.91 | 40.6 | all 500 nodes+weights; moments 0-4 |
| decimal-200-d60 | 200 | 0.7 | -0.5 | 60 | all | COMPLETE_ENCLOSURE | 5.00e-61 | 3.94e-60 | 0.16 | 40.6 | all 200 nodes+weights; moments 0-4 |
| gen-3000-d100 | 3000 | 1/3 | -1/4 | 100 | all | COMPLETE_ENCLOSURE | 5.00e-101 | 4.91e-100 | 42.2 | 40.6 | all 3000 nodes+weights; moments 0-4 |
| gen-10000-d20 | 10000 | 1/3 | -1/4 | 20 | all | COMPLETE_ENCLOSURE | 5.00e-21 | 4.87e-20 | 300 | 40.6 | all 10000 nodes+weights; moments 0-4 |
| tie-n2-d1 | 2 | 7/10 | -1/2 | 1 | all | COMPLETE_ENCLOSURE | 5.01e-02 | 1.98e-01 | 0.0032 | 40.6 | all 2 nodes+weights; moments 0-3 |
| tie-n2-d1-refl | 2 | -1/2 | 7/10 | 1 | all | COMPLETE_ENCLOSURE | 5.01e-02 | 1.98e-01 | 0.0031 | 40.6 | all 2 nodes+weights; moments 0-3 |
| exact-n2-d10 | 2 | 0 | 6 | 10 | all | COMPLETE_ENCLOSURE | 3.34e-11 | 3.01e-10 | 0.0018 | 40.6 | all 2 nodes+weights; moments 0-3 |
| **Selected node and weight (-k), with weights** | | | | | | | | | | | |
| leg-1e6-k250000-d50 | 1000000 | 0 | 0 | 50 | k=250000 | ISOLATED_BY_BRUNS | 6.75e-52 | 8.71e-51 | 3.31 | 111.3 | node+weight + Arb Legendre |
| gen-1e5-k0-d50 | 100000 | 1/3 | -1/4 | 50 | k=0 | ISOLATED_BY_STURM | 6.94e-53 | 4.87e-52 | 0.63 | 40.6 | node+weight |
| gen-1e5-k50000-d50 | 100000 | 1/3 | -1/4 | 50 | k=50000 | ISOLATED_BY_STURM | 3.40e-51 | 5.18e-51 | 0.66 | 40.6 | node+weight |
| gen-1e5-k99999-d50 | 100000 | 1/3 | -1/4 | 50 | k=99999 | ISOLATED_BY_STURM | 2.67e-51 | 1.31e-50 | 0.63 | 40.6 | node+weight |
| gen-1e6-k500000-d30 | 1000000 | 1/3 | -1/4 | 30 | k=500000 | ISOLATED_BY_STURM | 5.99e-32 | 2.23e-31 | 6.16 | 172.5 | node+weight |
| gen-1e6-k0-d100 | 1000000 | 1/3 | -1/4 | 100 | k=0 | ISOLATED_BY_STURM | 1.10e-102 | 1.22e-100 | 7.44 | 233.4 | node+weight |
| gen-1e7-k5000000-d20 | 10000000 | 1/3 | -1/4 | 20 | k=5000000 | ISOLATED_BY_STURM | 1.96e-21 | 4.71e-21 | 55.5 | 1683.0 | node+weight |
| endpoint-1e5-k0-d50 | 100000 | -99/100 | 1/2 | 50 | k=0 | ISOLATED_BY_STURM | 1.41e-51 | 9.16e-51 | 0.64 | 40.8 | node+weight |
| large-alpha-1e4-k0-d30 | 10000 | 50 | 1/7 | 30 | k=0 | ISOLATED_BY_STURM | 4.23e-31 | 6.65e-31 | 0.12 | 40.8 | node+weight |
| int-1e5-k12345-d100 | 100000 | 3 | 1 | 100 | k=12345 | ISOLATED_BY_STURM | 6.10e-102 | 4.15e-101 | 0.74 | 40.9 | node+weight |
| gen-1000-k10-d1000 | 1000 | 1/3 | -1/4 | 1000 | k=10 | ISOLATED_BY_STURM | 2.77e-1001 | 5.96e-1001 | 0.093 | 40.9 | node+weight |
| gen-100-k0-d5000 | 100 | 1/3 | -1/4 | 5000 | k=0 | ISOLATED_BY_STURM | 3.68e-5001 | 5.36e-5001 | 4.67 | 40.9 | node+weight |
| gen-50-k0-d10000 | 50 | 1/3 | -1/4 | 10000 | k=0 | ISOLATED_BY_STURM | 9.56e-10002 | 1.83e-10001 | 52.4 | 44.3 | node+weight |
| tie-n2-k0-d1 | 2 | 7/10 | -1/2 | 1 | k=0 | ISOLATED_BY_STURM | 5.01e-02 | 4.05e-02 | 0.0030 | 41.0 | node+weight |
| tie-n2-k1-d1-refl | 2 | -1/2 | 7/10 | 1 | k=1 | ISOLATED_BY_STURM | 5.01e-02 | 4.05e-02 | 0.0031 | 41.0 | node+weight |
| hard-alpha-2e5-k0-d20 | 200000 | 1000 | 0 | 20 | k=0 | ISOLATED_BY_STURM | 7.13e-23 | 1.71e-20 | 62.2 | 444.3 | node+weight |
| **Cost of weights: the same inputs without -w** | | | | | | | | | | | |
| gen-1000-d100-nw | 1000 | 1/3 | -1/4 | 100 | all | COMPLETE_ENCLOSURE | 5.00e-101 | - | 4.02 | 41.0 | all 1000 nodes |
| gen-1e6-k500000-d30-nw | 1000000 | 1/3 | -1/4 | 30 | k=500000 | ISOLATED_BY_STURM | 5.99e-32 | - | 5.58 | 172.2 | node |
| **Explicit failure semantics (fixed -B, no automatic retries; one natural failure)** | | | | | | | | | | | |
| fail-digits-B70 | 20 | 1/3 | -1/4 | 20 | all | DIGITS_NOT_CERTIFIED | 2.03e-20 | 7.60e-18 | 0.0054 | 41.2 | all 20 nodes+weights; moments 0-4 (weaker claims) |
| fail-weights-B115 | 50 | 0 | 0 | 30 | all | WEIGHTS_NOT_CERTIFIED | 4.97e-31 | 4.88e-30 | 0.0051 | 41.3 | all 50 nodes+weights (25 printed, symmetric); moments 0-4 + Arb Legendre (weaker claims) |
| fail-complete-B1 | 13 | -1/2 | -1/2 | 5 | all | NOT_CERTIFIED | 3.01e-01 | - | 0.0020 | 41.3 | all 7 intervals contain a zero |
| fail-index-k-B1 | 6 | 1/3 | -1/4 | 5 | k=2 | STURM_FAILED | 6.43e-01 | - | 0.0028 | 41.4 | interval contains a zero |
| fail-bruns-k-B1 | 4 | 0 | 0 | 5 | k=0 | BRUNS_AND_STURM_FAILED | 8.34e-01 | - | 0.0018 | 41.4 | interval contains a zero |
| natural-fail-huge-alpha | 5 | 10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000 | 10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001 | 20 | all | NOT_CERTIFIED | 2.47e-186 | - | 0.0039 | 41.4 | all 5 intervals contain a zero |

Machine: AMD EPYC 7763 64-Core Processor, 2 logical cores, 7.8 GB RAM; Linux-6.17.0-1022-azure-x86_64-with-glibc2.39. Executable /home/runner/work/JacobiRoots/JacobiRoots/build/JacobiRoots (SHA-256 5e72c5acf4db54cf3bc5fc683e6fb41c641fcfc65f89f6ef3a93f30b7f058612), compiler strings: GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0; main.cpp and CMakeLists.txt in the worktree (commit 19177d7aa468) are not compared with commit 5fb6e43. Python 3.12.15, python-flint 0.9.0 (FLINT 3.6.0). Wall time: median of 1 or 3 runs per case (3 if the first run took under 20 s, else 1), measured end to end around process creation and exit with perf_counter; peak memory: peak resident set (wait4 ru_maxrss), the maximum over the runs (1 MB = 2^20 bytes). Generated 2026-10-07T15:25:43+00:00.

Data: `native-results.json` (raw values; each row's formatted cells are under `cases[].table`).
