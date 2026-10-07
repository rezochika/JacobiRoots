# JacobiRoots compared with Arb/FLINT: certified, correctly rounded nodes and weights

Generated 2026-10-07 13:24:14 UTC by `reproducibility/compare_arb.py`.

**Environment.** 11th Gen Intel(R) Core(TM) i9-11900K @ 3.50GHz, 16 logical CPUs, 32 GB RAM; Windows-11-10.0.26300-SP0. Python 3.14.0, python-flint 0.9.0 (FLINT 3.6.0). JacobiRoots: `C:\Users\rezoc\CLionProjects\JacobiRoots-5fb6e43\build-release\JacobiRoots.exe` (SHA-256 `8db53f0be6e29100...`, pinned build of commit 5fb6e43). Workers run on `C:\Python314\python.exe`.

**Process start-up baselines (context; never subtracted from a timing).** JacobiRoots, trivial run `-n 2 -d 1 -w -q`: 13 ms. Worker interpreter, empty: 31.1 ms; with `import flint`: 68 ms. This script's interpreter with `import flint`: 84 ms (medians of 5 runs). **[s]** marks a median below 2 times its side's baseline (JacobiRoots: the trivial run; Arb: the worker interpreter with `import flint`): such a time is mostly process start-up, not computation.

**Method.** Both sides deliver every node correctly rounded to D decimal places and every weight to D significant digits (half away from zero), certified. *JacobiRoots*: whole process with `-w -q` (`-q` prints only the summary line but computes every rounded value). *Arb compute*: in a fresh worker process, the library calls of all precision attempts (route L: `arb.legendre_p_root(n, k, weight=True)`; route G: exact polynomial construction, FLINT `arb_fmpz_poly_real_roots` on the full polynomial, and Szego weights in Arb ball arithmetic (for a = b on the half-degree polynomial in x^2) with a starting precision covering the Horner cancellation bound, root balls refined (newton) only when they limit a weight; route S, one node and its weight from scratch, Python user code on python-flint with the machinery of `arb_reference.py`: the recurrence coefficients cached as exact Arb numbers, the zero bracketed from [-1, 1] by Sturm counts of the ratio recurrence in Arb ball arithmetic (cuts in the angle arccos(x) aimed by the counts, with halving as a safeguard), Newton with precision doubling, the index proved by Sturm counts at exact dyadics around the Newton point, the Szego weight with Arb `lgamma`; see its cost model below). *Arb process*: the whole worker process as seen by the parent: interpreter start-up, importing the harness module, `import flint` (route G: also loading libflint through ctypes and its layout self-check), compute, the exact rounding decisions, and teardown (split in the last table). Times are medians of 5 (3 if a run takes >= 10 s) fresh processes per side; load wait: before each timed run, system-wide CPU busy below 15.0% of all 16 logical CPUs (about 2.4 CPUs) over 1 s; a run that started only after giving up (600.0 s) is replaced (up to twice the repeats in all) and left out of the medians unless no run of that side reached the threshold. **Faster** columns: the faster side and by what factor, from the ratio JacobiRoots time / Arb time (vs compute, vs process); *JR net vs compute* uses (JacobiRoots - its trivial-run baseline) / Arb compute and is given only for rows where JacobiRoots is not start-up dominated. *Digits agree*: an untimed JacobiRoots run without `-q` printed every node and weight string identical to the value rounded from the Arb/FLINT balls (count nodes+weights; a different spelling of the same value would fail), with a certified status, exit 0, and enclosures meeting the Arb balls. Every timed Arb run produced the same SHA-256 of its rounded product; every timed JacobiRoots run was certified, exited 0 and printed the same summary line (apart from timers) as the cross-checked run.

| Route | a | b | n | k | D | JacobiRoots | Arb compute / process | Faster: vs compute / vs process | Faster: JR net vs compute | Digits agree |
|---|---|---|---|---|---|---|---|---|---|---|
| S (Sturm + Newton + Szego) | 1/3 | -1/4 | 10000 | 5000 | 50 | 80 ms | 136 ms / 236 ms | JR 1.7x / JR 3x | JR 2x | yes (1+1) |
| S (Sturm + Newton + Szego) | 1/3 | -1/4 | 100000 | 0 | 50 | 595 ms | 1.51 s / 1.62 s | JR 2.5x / JR 2.7x | JR 2.6x | yes (1+1) |
| S (Sturm + Newton + Szego) | 1/3 | -1/4 | 100000 | 50000 | 50 | 615 ms | 1.42 s / 1.53 s | JR 2.3x / JR 2.5x | JR 2.4x | yes (1+1) |
| S (Sturm + Newton + Szego) | 1/3 | -1/4 | 1000000 | 500000 | 30 | 7.37 s | 22.1 s / 22.4 s | JR 3x / JR 3x | JR 3x | yes (1+1) |
| S (Sturm + Newton + Szego) | 1/3 | -1/4 | 1000000 | 0 | 100 | 8.34 s | 26.3 s / 26.6 s | JR 3.2x / JR 3.2x | JR 3.2x | yes (1+1) |
| S (Sturm + Newton + Szego) | 1/3 | -1/4 | 10000000 | 5000000 | 20 | 73.3 s | 282 s / 283 s | JR 3.8x / JR 3.9x | JR 3.8x | yes (1+1) |
| S (Sturm + Newton + Szego) | 1/3 | -1/4 | 100 | 0 | 1000 | 46.3 ms | 6.06 ms / 105 ms [s] | Arb 7.6x / JR 2.3x | Arb 5.5x | yes (1+1) |
| S (Sturm + Newton + Szego) | 1/3 | -1/4 | 50 | 0 | 10000 | 47 s | 236 ms / 355 ms | Arb 199x / Arb 132x | Arb 199x | yes (1+1) |

**Per-case details.** Load: system-wide CPU busy % during the timed runs (min-max over both sides; it includes the measured process itself, about 6.2% for one busy CPU). CPU/wall: median process CPU time / wall time, only over runs of at least 0.5 s (Windows process CPU time has a 15.6 ms granularity); about 1 means one busy core.

| Case | Arb/FLINT precision | Load % (min-max) | Samples used JR / Arb (taken) | CPU/wall JR / Arb | Peak memory JR / Arb |
|---|---|---|---|---|---|
| S-a1/3-b-1/4-n10000-k5000-d50 | counts 141 bits (angle); proof 2^-267, up to 404 bits | 14.9-26.0 | 5 / 5 (5 / 5) | - / - | 7 MB / 36 MB |
| S-a1/3-b-1/4-n100000-k0-d50 | counts 152 bits (angle); proof 2^-270, up to 424 bits | 15.3-22.7 | 5 / 5 (5 / 5) | 1.00 / 0.98 | 23 MB / 68 MB |
| S-a1/3-b-1/4-n100000-k50000-d50 | counts 152 bits (angle); proof 2^-270, up to 424 bits | 15.0-17.9 | 5 / 5 (5 / 5) | 0.99 / 0.99 | 23 MB / 68 MB |
| S-a1/3-b-1/4-n1000000-k500000-d30 | counts 212 bits (angle); proof 2^-240, up to 460 bits | 16.7-23.0 | 5 / 3 (5 / 3) | 1.00 / 1.00 | 158 MB / 394 MB |
| S-a1/3-b-1/4-n1000000-k0-d100 | counts 212 bits (angle); proof 2^-473, up to 693 bits | 16.2-27.3 | 5 / 3 (5 / 3) | 0.99 / 1.00 | 219 MB / 394 MB |
| S-a1/3-b-1/4-n10000000-k5000000-d20 | counts 760 bits (angle); proof 2^-488, up to 1264 bits | 22.0-59.3 | 3 / 3 (3 / 3) | 1.00 / 0.96 | 1536 MB / 3771 MB |
| S-a1/3-b-1/4-n100-k0-d1000 | counts 127 bits (angle); proof 2^-3430, up to 3539 bits | 10.6-19.6 | 5 / 5 (5 / 5) | - / - | 6 MB / 27 MB |
| S-a1/3-b-1/4-n50-k0-d10000 | counts 125 bits (angle); proof 2^-33400, up to 33505 bits | 12.8-97.6 | 3 / 5 (3 / 5) | 1.00 / 0.49 | 48 MB / 32 MB |

**Route S: cost model.** Route S is Python user code on python-flint, in the same environment as the independent checker; each step of a pass is about four python-flint calls from the interpreter. Its implementation-independent cost is the number of passes: a pass is one run of the ratio recurrence over the n steps (a Sturm count, a Newton step (log-derivative), or the ratio product of P_{n-1}^(a+1,b+1) for the weight). *Compute per step* = (compute - coefficient cache) / (passes x n). *One count per step*: an untimed calibration in the cross-check run, one Sturm count at the bracketing precision and at the proof precision. The time per step depends little on the precision: it is mostly interpreter and call overhead, not arithmetic, so route S's times measure this implementation (a compiled implementation of the same passes would plausibly be several times faster), and the pass counts are the comparison that does not depend on it. The coefficients of P_n are cached once as exact Arb numbers for n - 1 <= 16777216 (inside compute; the peak memory is in the per-case table).

| a | b | n | k | D | passes: counts / Newton / weight | compute per step | one count per step: bracketing / proof precision | JacobiRoots time / n |
|---|---|---|---|---|---|---|---|---|
| 1/3 | -1/4 | 10000 | 5000 | 50 | 6 / 5 / 1 | 1.04 us | 0.591 us (141 bits) / 0.65 us (344 bits) | 8 us |
| 1/3 | -1/4 | 100000 | 0 | 50 | 5 / 6 / 1 | 1.17 us | 0.58 us (152 bits) / 0.755 us (358 bits) | 5.95 us |
| 1/3 | -1/4 | 100000 | 50000 | 50 | 6 / 5 / 1 | 1.09 us | 0.728 us (152 bits) / 0.741 us (358 bits) | 6.15 us |
| 1/3 | -1/4 | 1000000 | 500000 | 30 | 6 / 5 / 1 | 1.71 us | 1.27 us (212 bits) / 1.29 us (388 bits) | 7.37 us |
| 1/3 | -1/4 | 1000000 | 0 | 100 | 5 / 7 / 1 | 1.91 us | 1.1 us (212 bits) / 1.34 us (621 bits) | 8.34 us |
| 1/3 | -1/4 | 10000000 | 5000000 | 20 | 6 / 6 / 1 | 1.99 us | 1.03 us (760 bits) / 1.28 us (1184 bits) | 7.33 us |
| 1/3 | -1/4 | 100 | 0 | 1000 | 5 / 10 / 1 | 3.61 us | 0.515 us (127 bits) / 2.35 us (3493 bits) | 463 us |
| 1/3 | -1/4 | 50 | 0 | 10000 | 5 / 13 / 1 | 248 us | 0.6 us (125 bits) / 59.8 us (33461 bits) | 9.4e+05 us |

**Route S phases** (medians; the bracketing counts run at low precision, everything else at the precision of its step):

| a | b | n | k | D | coefficient cache | bracketing | Newton | proof | weight | compute total | exact checks | process |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1/3 | -1/4 | 10000 | 5000 | 50 | 10.3 ms | 23.9 ms | 43.8 ms | 29.5 ms | 24.1 ms | 136 ms | 0.0591 ms | 236 ms |
| 1/3 | -1/4 | 100000 | 0 | 50 | 112 ms | 241 ms | 622 ms | 295 ms | 221 ms | 1.51 s | 0.0708 ms | 1.62 s |
| 1/3 | -1/4 | 100000 | 50000 | 50 | 108 ms | 268 ms | 530 ms | 301 ms | 211 ms | 1.42 s | 0.0613 ms | 1.53 s |
| 1/3 | -1/4 | 1000000 | 500000 | 30 | 1.57 s | 3.93 s | 8.13 s | 4.63 s | 3.84 s | 22.1 s | 0.075 ms | 22.4 s |
| 1/3 | -1/4 | 1000000 | 0 | 100 | 1.56 s | 3.12 s | 12.3 s | 5.13 s | 4.1 s | 26.3 s | 0.092 ms | 26.6 s |
| 1/3 | -1/4 | 10000000 | 5000000 | 20 | 22.6 s | 61.6 s | 105 s | 53.7 s | 40.5 s | 282 s | 0.106 ms | 283 s |
| 1/3 | -1/4 | 100 | 0 | 1000 | 0.281 ms | 0.429 ms | 1.29 ms | 0.909 ms | 3.1 ms | 6.06 ms | 0.139 ms | 105 ms |
| 1/3 | -1/4 | 50 | 0 | 10000 | 0.0655 ms | 0.589 ms | 5.61 ms | 15 ms | 215 ms | 236 ms | 9.14 ms | 355 ms |

**Where the Arb/FLINT worker process time goes** (medians of each part; they need not add up exactly to the median process time):

| Case | process | interpreter start | harness import | import flint | ctypes + self-check | compute | exact checks | other in worker | teardown |
|---|---|---|---|---|---|---|---|---|---|
| S-a1/3-b-1/4-n10000-k5000-d50 | 236 ms | 28.7 ms | 22.1 ms | 27.4 ms | - | 136 ms | 0.0591 ms | 1.79 ms | 9.89 ms |
| S-a1/3-b-1/4-n100000-k0-d50 | 1.62 s | 26.2 ms | 22.5 ms | 27.9 ms | - | 1.51 s | 0.0708 ms | 8.2 ms | 11 ms |
| S-a1/3-b-1/4-n100000-k50000-d50 | 1.53 s | 27.6 ms | 22.2 ms | 28.4 ms | - | 1.42 s | 0.0613 ms | 8.11 ms | 9.99 ms |
| S-a1/3-b-1/4-n1000000-k500000-d30 | 22.4 s | 26.1 ms | 23.1 ms | 29 ms | - | 22.1 s | 0.075 ms | 128 ms | 13.3 ms |
| S-a1/3-b-1/4-n1000000-k0-d100 | 26.6 s | 27.7 ms | 22.2 ms | 29.2 ms | - | 26.3 s | 0.092 ms | 134 ms | 11.8 ms |
| S-a1/3-b-1/4-n10000000-k5000000-d20 | 283 s | 27.1 ms | 22.8 ms | 29.9 ms | - | 282 s | 0.106 ms | 1.48 s | 16 ms |
| S-a1/3-b-1/4-n100-k0-d1000 | 105 ms | 26.7 ms | 22.5 ms | 27.9 ms | - | 6.06 ms | 0.139 ms | 0.414 ms | 9.41 ms |
| S-a1/3-b-1/4-n50-k0-d10000 | 355 ms | 27.3 ms | 24.2 ms | 30.3 ms | - | 236 ms | 9.14 ms | 6.61 ms | 10.5 ms |

All cases passed the cross-check and every timed run was certified.
