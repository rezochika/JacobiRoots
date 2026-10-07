# JacobiRoots compared with Arb/FLINT: certified, correctly rounded nodes and weights

Generated 2026-10-07 11:38:09 UTC by `reproducibility/compare_arb.py`.

**Environment.** 11th Gen Intel(R) Core(TM) i9-11900K @ 3.50GHz, 16 logical CPUs, 32 GB RAM; Windows-11-10.0.26300-SP0. Python 3.14.0, python-flint 0.9.0 (FLINT 3.6.0). JacobiRoots: `C:\Users\rezoc\CLionProjects\JacobiRoots-5fb6e43\build-release\JacobiRoots.exe` (SHA-256 `8db53f0be6e29100...`, pinned build of commit 5fb6e43). Workers run on `C:\Python314\python.exe`.

**Process start-up baselines (context; never subtracted from a timing).** JacobiRoots, trivial run `-n 2 -d 1 -w -q`: 12.6 ms. Worker interpreter, empty: 29.9 ms; with `import flint`: 67.7 ms. This script's interpreter with `import flint`: 82.9 ms (medians of 5 runs). **[s]** marks a median below 2 times its side's baseline (JacobiRoots: the trivial run; Arb: the worker interpreter with `import flint`): such a time is mostly process start-up, not computation.

**Method.** Both sides deliver every node correctly rounded to D decimal places and every weight to D significant digits (half away from zero), certified. *JacobiRoots*: whole process with `-w -q` (`-q` prints only the summary line but computes every rounded value). *Arb compute*: in a fresh worker process, the library calls of all precision attempts (route L: `arb.legendre_p_root(n, k, weight=True)`; route G: exact polynomial construction, FLINT `arb_fmpz_poly_real_roots` on the full polynomial, and Szego weights in Arb ball arithmetic (for a = b on the half-degree polynomial in x^2) with a starting precision covering the Horner cancellation bound, root balls refined (newton) only when they limit a weight). *Arb process*: the whole worker process as seen by the parent: interpreter start-up, importing the harness module, `import flint` (route G: also loading libflint through ctypes and its layout self-check), compute, the exact rounding decisions, and teardown (split in the last table). Times are medians of 5 (3 if a run takes >= 10 s) fresh processes per side; load wait: before each timed run, system-wide CPU busy below 15.0% of all 16 logical CPUs (about 2.4 CPUs) over 1 s; a run that started only after giving up (600.0 s) is replaced (up to twice the repeats in all) and left out of the medians unless no run of that side reached the threshold. **Faster** columns: the faster side and by what factor, from the ratio JacobiRoots time / Arb time (vs compute, vs process); *JR net vs compute* uses (JacobiRoots - its trivial-run baseline) / Arb compute and is given only for rows where JacobiRoots is not start-up dominated. *Digits agree*: an untimed JacobiRoots run without `-q` printed every node and weight string identical to the value rounded from the Arb/FLINT balls (count nodes+weights; a different spelling of the same value would fail), with a certified status, exit 0, and enclosures meeting the Arb balls. Every timed Arb run produced the same SHA-256 of its rounded product; every timed JacobiRoots run was certified, exited 0 and printed the same summary line (apart from timers) as the cross-checked run.

| Route | a | b | n | k | D | JacobiRoots | Arb compute / process | Faster: vs compute / vs process | Faster: JR net vs compute | Digits agree |
|---|---|---|---|---|---|---|---|---|---|---|
| L (legendre_p_root) | 0 | 0 | 100 | all | 100 | 26.5 ms | 2.76 ms / 87.8 ms [s] | Arb 9.6x / JR 3.3x | Arb 5x | yes (50+50) |
| L (legendre_p_root) | 0 | 0 | 1000 | all | 16 | 769 ms | 25.1 ms / 119 ms [s] | Arb 31x / Arb 6.5x | Arb 30x | yes (500+500) |
| L (legendre_p_root) | 0 | 0 | 1000 | all | 100 | 1.42 s | 77.3 ms / 177 ms | Arb 18x / Arb 8x | Arb 18x | yes (500+500) |
| L (legendre_p_root) | 0 | 0 | 1000 | all | 1000 | 11.8 s | 646 ms / 871 ms | Arb 18x / Arb 14x | Arb 18x | yes (500+500) |
| L (legendre_p_root) | 0 | 0 | 3000 | all | 100 | 13.2 s | 238 ms / 370 ms | Arb 56x / Arb 36x | Arb 56x | yes (1500+1500) |
| L (legendre_p_root) | 0 | 0 | 10000 | 2500 | 100 | 44.5 ms | 0.628 ms / 84.8 ms [s] | Arb 71x / JR 1.9x | Arb 51x | yes (1+1) |
| L (legendre_p_root) | 0 | 0 | 1000000 | 0 | 50 | 2.68 s | 15.1 ms / 99.2 ms [s] | Arb 178x / Arb 27x | Arb 177x | yes (1+1) |
| L (legendre_p_root) | 0 | 0 | 1000000 | 250000 | 50 | 2.66 s | 0.524 ms / 86 ms [s] | Arb 5,080x / Arb 31x | Arb 5,056x | yes (1+1) |
| G (real_roots + Szego) | 1/2 | -1/3 | 10 | all | 50 | 14.5 ms [s] | 0.859 ms / 98.1 ms [s] | Arb 17x / JR 6.8x | start-up dominated | yes (10+10) |
| G (real_roots + Szego) | 1/2 | -1/3 | 20 | all | 50 | 15.2 ms [s] | 1.81 ms / 100 ms [s] | Arb 8.4x / JR 6.6x | start-up dominated | yes (20+20) |
| G (real_roots + Szego) | 1/2 | -1/3 | 50 | all | 50 | 20.5 ms [s] | 9.57 ms / 107 ms [s] | Arb 2.1x / JR 5.2x | start-up dominated | yes (50+50) |
| G (real_roots + Szego) | 1/2 | -1/3 | 100 | all | 50 | 41.8 ms | 62.2 ms / 161 ms | JR 1.5x / JR 3.8x | JR 2.1x | yes (100+100) |
| G (real_roots + Szego) | 1/2 | -1/3 | 200 | all | 50 | 123 ms | 417 ms / 520 ms | JR 3.4x / JR 4.2x | JR 3.8x | yes (200+200) |
| G (real_roots + Szego) | 1/2 | -1/3 | 400 | all | 50 | 450 ms | 4.36 s / 4.49 s | JR 9.7x / JR 10x | JR 10x | yes (400+400) |
| G (real_roots + Szego) | 1/2 | -1/3 | 100 | all | 16 | 34.2 ms | 48.2 ms / 143 ms | JR 1.4x / JR 4.2x | JR 2.2x | yes (100+100) |
| G (real_roots + Szego) | 1/2 | -1/3 | 100 | all | 200 | 67.2 ms | 62.2 ms / 164 ms | Arb 1.1x / JR 2.4x | JR 1.1x | yes (100+100) |
| G (real_roots + Szego) | 1/3 | -1/4 | 10 | all | 50 | 14.1 ms [s] | 0.914 ms / 95 ms [s] | Arb 15x / JR 6.7x | start-up dominated | yes (10+10) |
| G (real_roots + Szego) | 1/3 | -1/4 | 20 | all | 50 | 15.5 ms [s] | 1.87 ms / 101 ms [s] | Arb 8.3x / JR 6.5x | start-up dominated | yes (20+20) |
| G (real_roots + Szego) | 1/3 | -1/4 | 50 | all | 50 | 20.8 ms [s] | 9.18 ms / 104 ms [s] | Arb 2.3x / JR 5x | start-up dominated | yes (50+50) |
| G (real_roots + Szego) | 1/3 | -1/4 | 100 | all | 50 | 40.4 ms | 61.6 ms / 158 ms | JR 1.5x / JR 3.9x | JR 2.2x | yes (100+100) |
| G (real_roots + Szego) | 1/3 | -1/4 | 200 | all | 50 | 120 ms | 433 ms / 533 ms | JR 3.6x / JR 4.5x | JR 4.1x | yes (200+200) |
| G (real_roots + Szego) | 1/3 | -1/4 | 400 | all | 50 | 444 ms | 4.7 s / 4.82 s | JR 11x / JR 11x | JR 11x | yes (400+400) |
| G (real_roots + Szego) | 1/3 | -1/4 | 100 | all | 16 | 35.2 ms | 50.5 ms / 150 ms | JR 1.4x / JR 4.3x | JR 2.2x | yes (100+100) |
| G (real_roots + Szego) | 1/3 | -1/4 | 100 | all | 200 | 68.7 ms | 65.7 ms / 170 ms | Arb 1x / JR 2.5x | JR 1.2x | yes (100+100) |

**Per-case details.** Load: system-wide CPU busy % during the timed runs (min-max over both sides; it includes the measured process itself, about 6.2% for one busy CPU). CPU/wall: median process CPU time / wall time, only over runs of at least 0.5 s (Windows process CPU time has a 15.6 ms granularity); about 1 means one busy core.

| Case | Arb/FLINT precision | Load % (min-max) | Samples used JR / Arb (taken) | CPU/wall JR / Arb | Peak memory JR / Arb |
|---|---|---|---|---|---|
| L-all-n100-d100 | 363 bits, no raise | 3.7-25.0 | 5 / 5 (5 / 5) | - / - | 5 MB / 24 MB |
| L-all-n1000-d16 | 84 bits, no raise | 8.5-14.9 | 5 / 5 (5 / 5) | 0.99 / - | 6 MB / 25 MB |
| L-all-n1000-d100 | 363 bits, no raise | 8.3-14.6 | 5 / 5 (5 / 5) | 0.99 / - | 6 MB / 25 MB |
| L-all-n1000-d1000 | 3352 bits, no raise | 8.7-14.1 | 3 / 5 (3 / 5) | 1.00 / 0.99 | 9 MB / 29 MB |
| L-all-n3000-d100 | 363 bits, no raise | 9.8-17.3 | 3 / 5 (3 / 5) | 1.00 / - | 7 MB / 27 MB |
| L-k-n10000-k2500-d100 | 363 bits, no raise | 7.7-18.8 | 5 / 5 (5 / 5) | - / - | 6 MB / 24 MB |
| L-k-n1000000-k0-d50 | 197 bits, no raise | 9.9-13.9 | 5 / 5 (5 / 5) | 1.00 / - | 104 MB / 24 MB |
| L-k-n1000000-k250000-d50 | 197 bits, no raise | 10.8-20.4 | 5 / 5 (5 / 5) | 1.00 / - | 104 MB / 24 MB |
| G-a1/2-b-1/3-n10-d50 | nodes 197 bits; weights 216 bits | 0.0-40.0 | 5 / 5 (5 / 5) | - / - | 5 MB / 26 MB |
| G-a1/2-b-1/3-n20-d50 | nodes 197 bits; weights 230 bits | 8.0-27.0 | 5 / 5 (5 / 5) | - / - | 5 MB / 26 MB |
| G-a1/2-b-1/3-n50-d50 | nodes 197 bits; weights 270 bits | 12.5-32.1 | 5 / 5 (5 / 5) | - / - | 5 MB / 26 MB |
| G-a1/2-b-1/3-n100-d50 | nodes 197 bits; weights 335 bits | 7.8-22.4 | 5 / 5 (5 / 5) | - / - | 5 MB / 26 MB |
| G-a1/2-b-1/3-n200-d50 | nodes 197 bits; weights 464 bits | 11.6-20.3 | 5 / 5 (5 / 5) | - / 0.98 | 5 MB / 27 MB |
| G-a1/2-b-1/3-n400-d50 | nodes 197 bits; weights 719 bits, 2 attempts up to 1438 bits, 193 root balls refined | 14.9-21.2 | 5 / 5 (5 / 5) | - / 0.99 | 6 MB / 30 MB |
| G-a1/2-b-1/3-n100-d16 | nodes 84 bits; weights 222 bits | 6.2-21.9 | 5 / 5 (5 / 5) | - / - | 5 MB / 26 MB |
| G-a1/2-b-1/3-n100-d200 | nodes 695 bits; weights 833 bits | 7.5-12.5 | 5 / 5 (5 / 5) | - / - | 5 MB / 27 MB |
| G-a1/3-b-1/4-n10-d50 | nodes 197 bits; weights 216 bits | 0.0-17.6 | 5 / 5 (5 / 5) | - / - | 5 MB / 26 MB |
| G-a1/3-b-1/4-n20-d50 | nodes 197 bits; weights 230 bits | 5.3-81.2 | 5 / 5 (5 / 5) | - / - | 5 MB / 26 MB |
| G-a1/3-b-1/4-n50-d50 | nodes 197 bits; weights 269 bits | 4.5-18.8 | 5 / 5 (5 / 5) | - / - | 5 MB / 26 MB |
| G-a1/3-b-1/4-n100-d50 | nodes 197 bits; weights 335 bits | 5.9-27.1 | 5 / 5 (5 / 5) | - / - | 5 MB / 26 MB |
| G-a1/3-b-1/4-n200-d50 | nodes 197 bits; weights 464 bits | 7.9-31.2 | 5 / 5 (5 / 5) | - / 1.01 | 5 MB / 27 MB |
| G-a1/3-b-1/4-n400-d50 | nodes 197 bits; weights 719 bits, 2 attempts up to 1438 bits, 191 root balls refined | 12.5-17.9 | 5 / 5 (5 / 5) | - / 0.99 | 6 MB / 30 MB |
| G-a1/3-b-1/4-n100-d16 | nodes 84 bits; weights 222 bits | 10.5-43.6 | 5 / 5 (5 / 5) | - / - | 5 MB / 26 MB |
| G-a1/3-b-1/4-n100-d200 | nodes 695 bits; weights 833 bits | 12.0-19.8 | 5 / 5 (5 / 5) | - / - | 5 MB / 27 MB |

**Route G phases** (medians; the weights phase includes choosing its precision and the root-ball refinement, also shown on its own):

| a | b | n | D | construction | isolation | weights | of which refinement | compute total | exact checks | process |
|---|---|---|---|---|---|---|---|---|---|---|
| 1/2 | -1/3 | 10 | 50 | 0.344 ms | 0.262 ms | 0.256 ms | 0 ms | 0.859 ms | 0.408 ms | 98.1 ms |
| 1/2 | -1/3 | 20 | 50 | 0.522 ms | 0.915 ms | 0.365 ms | 0 ms | 1.81 ms | 0.777 ms | 100 ms |
| 1/2 | -1/3 | 50 | 50 | 0.96 ms | 7.73 ms | 0.908 ms | 0 ms | 9.57 ms | 1.61 ms | 107 ms |
| 1/2 | -1/3 | 100 | 50 | 2.07 ms | 57.8 ms | 2.36 ms | 0 ms | 62.2 ms | 3.42 ms | 161 ms |
| 1/2 | -1/3 | 200 | 50 | 6.87 ms | 402 ms | 8.84 ms | 0 ms | 417 ms | 6.65 ms | 520 ms |
| 1/2 | -1/3 | 400 | 50 | 35.4 ms | 3.95 s | 389 ms | 245 ms | 4.36 s | 24.9 ms | 4.49 s |
| 1/2 | -1/3 | 100 | 16 | 2.05 ms | 44.2 ms | 2.02 ms | 0 ms | 48.2 ms | 2.65 ms | 143 ms |
| 1/2 | -1/3 | 100 | 200 | 2.07 ms | 56.1 ms | 4 ms | 0 ms | 62.2 ms | 6.6 ms | 164 ms |
| 1/3 | -1/4 | 10 | 50 | 0.346 ms | 0.253 ms | 0.285 ms | 0 ms | 0.914 ms | 0.384 ms | 95 ms |
| 1/3 | -1/4 | 20 | 50 | 0.505 ms | 0.969 ms | 0.413 ms | 0 ms | 1.87 ms | 0.773 ms | 101 ms |
| 1/3 | -1/4 | 50 | 50 | 0.932 ms | 7.39 ms | 0.864 ms | 0 ms | 9.18 ms | 1.58 ms | 104 ms |
| 1/3 | -1/4 | 100 | 50 | 2.09 ms | 57.1 ms | 2.5 ms | 0 ms | 61.6 ms | 3.24 ms | 158 ms |
| 1/3 | -1/4 | 200 | 50 | 7.59 ms | 417 ms | 8.88 ms | 0 ms | 433 ms | 6.34 ms | 533 ms |
| 1/3 | -1/4 | 400 | 50 | 40.3 ms | 4.33 s | 374 ms | 233 ms | 4.7 s | 25.1 ms | 4.82 s |
| 1/3 | -1/4 | 100 | 16 | 2.2 ms | 46 ms | 2.16 ms | 0 ms | 50.5 ms | 2.67 ms | 150 ms |
| 1/3 | -1/4 | 100 | 200 | 2.13 ms | 59.2 ms | 4.36 ms | 0 ms | 65.7 ms | 6.65 ms | 170 ms |

**Where the Arb/FLINT worker process time goes** (medians of each part; they need not add up exactly to the median process time):

| Case | process | interpreter start | harness import | import flint | ctypes + self-check | compute | exact checks | other in worker | teardown |
|---|---|---|---|---|---|---|---|---|---|
| L-all-n100-d100 | 87.8 ms | 25.3 ms | 22.1 ms | 27.9 ms | - | 2.76 ms | 1.68 ms | 0.0642 ms | 8.34 ms |
| L-all-n1000-d16 | 119 ms | 25.3 ms | 21.8 ms | 28.1 ms | - | 25.1 ms | 8.31 ms | 0.181 ms | 8.12 ms |
| L-all-n1000-d100 | 177 ms | 25.8 ms | 22.3 ms | 28.4 ms | - | 77.3 ms | 13.7 ms | 0.19 ms | 8.34 ms |
| L-all-n1000-d1000 | 871 ms | 25.1 ms | 22 ms | 29.2 ms | - | 646 ms | 139 ms | 0.651 ms | 8.52 ms |
| L-all-n3000-d100 | 370 ms | 28.5 ms | 22 ms | 27.1 ms | - | 238 ms | 43.2 ms | 0.632 ms | 8.7 ms |
| L-k-n10000-k2500-d100 | 84.8 ms | 25.2 ms | 21.9 ms | 27.8 ms | - | 0.628 ms | 0.146 ms | 0.0357 ms | 8.16 ms |
| L-k-n1000000-k0-d50 | 99.2 ms | 25.5 ms | 21.9 ms | 27.9 ms | - | 15.1 ms | 0.153 ms | 0.0394 ms | 8.34 ms |
| L-k-n1000000-k250000-d50 | 86 ms | 27.2 ms | 22.5 ms | 28.3 ms | - | 0.524 ms | 0.146 ms | 0.0383 ms | 8.26 ms |
| G-a1/2-b-1/3-n10-d50 | 98.1 ms | 26.8 ms | 22.3 ms | 29 ms | 8.64 ms | 0.859 ms | 0.408 ms | 0.112 ms | 9.4 ms |
| G-a1/2-b-1/3-n20-d50 | 100 ms | 28.3 ms | 22.1 ms | 28.5 ms | 8.37 ms | 1.81 ms | 0.777 ms | 0.127 ms | 9.24 ms |
| G-a1/2-b-1/3-n50-d50 | 107 ms | 27.6 ms | 22.9 ms | 28.6 ms | 8.42 ms | 9.57 ms | 1.61 ms | 0.188 ms | 9.3 ms |
| G-a1/2-b-1/3-n100-d50 | 161 ms | 27.5 ms | 22.5 ms | 27.7 ms | 7.97 ms | 62.2 ms | 3.42 ms | 0.293 ms | 9.12 ms |
| G-a1/2-b-1/3-n200-d50 | 520 ms | 27.1 ms | 22.8 ms | 28 ms | 8.05 ms | 417 ms | 6.65 ms | 0.743 ms | 9.49 ms |
| G-a1/2-b-1/3-n400-d50 | 4.49 s | 28 ms | 22.8 ms | 29.5 ms | 8.23 ms | 4.36 s | 24.9 ms | 2.81 ms | 11.2 ms |
| G-a1/2-b-1/3-n100-d16 | 143 ms | 25.1 ms | 21.9 ms | 28.4 ms | 8.16 ms | 48.2 ms | 2.65 ms | 0.304 ms | 9.09 ms |
| G-a1/2-b-1/3-n100-d200 | 164 ms | 25.2 ms | 23 ms | 27.6 ms | 7.9 ms | 62.2 ms | 6.6 ms | 0.295 ms | 9.21 ms |
| G-a1/3-b-1/4-n10-d50 | 95 ms | 25.9 ms | 22.6 ms | 28.1 ms | 7.91 ms | 0.914 ms | 0.384 ms | 0.117 ms | 9.09 ms |
| G-a1/3-b-1/4-n20-d50 | 101 ms | 28 ms | 22.5 ms | 29.9 ms | 8.35 ms | 1.87 ms | 0.773 ms | 0.132 ms | 9.35 ms |
| G-a1/3-b-1/4-n50-d50 | 104 ms | 25.3 ms | 21.6 ms | 27.9 ms | 8.12 ms | 9.18 ms | 1.58 ms | 0.169 ms | 9.18 ms |
| G-a1/3-b-1/4-n100-d50 | 158 ms | 25 ms | 22.3 ms | 28 ms | 7.96 ms | 61.6 ms | 3.24 ms | 0.288 ms | 9.06 ms |
| G-a1/3-b-1/4-n200-d50 | 533 ms | 25.3 ms | 22.7 ms | 28.1 ms | 8.17 ms | 433 ms | 6.34 ms | 0.733 ms | 9.33 ms |
| G-a1/3-b-1/4-n400-d50 | 4.82 s | 25.9 ms | 22.1 ms | 27.1 ms | 8.24 ms | 4.7 s | 25.1 ms | 2.65 ms | 11 ms |
| G-a1/3-b-1/4-n100-d16 | 150 ms | 26.6 ms | 21.9 ms | 29.1 ms | 8.38 ms | 50.5 ms | 2.67 ms | 0.287 ms | 9.44 ms |
| G-a1/3-b-1/4-n100-d200 | 170 ms | 26.6 ms | 22.9 ms | 28.7 ms | 8.36 ms | 65.7 ms | 6.65 ms | 0.328 ms | 9.42 ms |

All cases passed the cross-check and every timed run was certified.
