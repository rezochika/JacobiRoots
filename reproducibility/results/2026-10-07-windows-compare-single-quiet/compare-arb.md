# JacobiRoots compared with Arb/FLINT: certified, correctly rounded nodes and weights

Generated 2026-10-07 22:06:23 UTC by `reproducibility/compare_arb.py`.

**Environment.** 11th Gen Intel(R) Core(TM) i9-11900K @ 3.50GHz, 16 logical CPUs, 32 GB RAM; Windows-11-10.0.26300-SP0. Python 3.14.0, python-flint 0.9.0 (FLINT 3.6.0). JacobiRoots: `C:\Users\rezoc\CLionProjects\JacobiRoots-5fb6e43\build-release\JacobiRoots.exe` (SHA-256 `8db53f0be6e29100...`, pinned build of commit 5fb6e43). Workers run on `C:\Python314\python.exe`.

**Process start-up baselines (context; never subtracted from a timing).** JacobiRoots, trivial run `-n 2 -d 1 -w -q`: 11.9 ms. Worker interpreter, empty: 31 ms; with `import flint`: 69.6 ms. This script's interpreter with `import flint`: 87 ms (medians of 5 runs). **[s]** marks a median below 2 times its side's baseline (JacobiRoots: the trivial run; Arb: the worker interpreter with `import flint`): such a time is mostly process start-up, not computation.

**Method.** Both sides deliver every node correctly rounded to D decimal places and every weight to D significant digits (half away from zero), certified. *JacobiRoots*: whole process with `-w -q` (`-q` prints only the summary line but computes every rounded value). *Arb compute*: in a fresh worker process, the library calls of all precision attempts (route L: `arb.legendre_p_root(n, k, weight=True)`; route G: exact polynomial construction, FLINT `arb_fmpz_poly_real_roots` on the full polynomial, and Szego weights in Arb ball arithmetic (for a = b on the half-degree polynomial in x^2) with a starting precision covering the Horner cancellation bound, root balls refined (newton) only when they limit a weight; route S, one node and its weight from scratch, Python user code on python-flint with the machinery of `arb_reference.py`: the recurrence coefficients cached as exact Arb numbers, the zero bracketed from [-1, 1] by Sturm counts of the ratio recurrence in Arb ball arithmetic (cuts in the angle arccos(x) aimed by the counts, with halving as a safeguard), Newton with precision doubling, the index proved by Sturm counts at exact dyadics around the Newton point, the Szego weight with Arb `lgamma`; see its cost model below). *Arb process*: the whole worker process as seen by the parent: interpreter start-up, importing the harness module, `import flint` (route G: also loading libflint through ctypes and its layout self-check), compute, the exact rounding decisions, and teardown (split in the last table). Times are medians of 5 (3 if a run takes >= 10 s) fresh processes per side; load wait: before each timed run, system-wide CPU busy below 10.0% of all 16 logical CPUs (about 1.6 CPUs) over 1 s; a run that started only after giving up (600.0 s) is replaced (up to twice the repeats in all) and left out of the medians unless no run of that side reached the threshold. **Faster** columns: the faster side and by what factor, from the ratio JacobiRoots time / Arb time (vs compute, vs process); *JR net vs compute* uses (JacobiRoots - its trivial-run baseline) / Arb compute and is given only for rows where JacobiRoots is not start-up dominated. *Digits agree*: an untimed JacobiRoots run without `-q` printed every node and weight string identical to the value rounded from the Arb/FLINT balls (count nodes+weights; a different spelling of the same value would fail), with a certified status, exit 0, and enclosures meeting the Arb balls. Every timed Arb run produced the same SHA-256 of its rounded product; every timed JacobiRoots run was certified, exited 0 and printed the same summary line (apart from timers) as the cross-checked run.

| Route | a | b | n | k | D | JacobiRoots | Arb compute / process | Faster: vs compute / vs process | Faster: JR net vs compute | Digits agree |
|---|---|---|---|---|---|---|---|---|---|---|
| S (Sturm + Newton + Szego) | 1/3 | -1/4 | 10000 | 5000 | 50 | 69.4 ms | 125 ms / 230 ms | JR 1.8x / JR 3.3x | JR 2.2x | yes (1+1) |
| S (Sturm + Newton + Szego) | 1/3 | -1/4 | 100000 | 0 | 50 | 539 ms | 1.28 s / 1.39 s | JR 2.4x / JR 2.6x | JR 2.4x | yes (1+1) |
| S (Sturm + Newton + Szego) | 1/3 | -1/4 | 100000 | 50000 | 50 | 568 ms | 1.24 s / 1.35 s | JR 2.2x / JR 2.4x | JR 2.2x | yes (1+1) |
| S (Sturm + Newton + Szego) | 1/3 | -1/4 | 1000000 | 500000 | 30 | 5.22 s | 13.5 s / 13.7 s | JR 2.6x / JR 2.6x | JR 2.6x | yes (1+1) |
| S (Sturm + Newton + Szego) | 1/3 | -1/4 | 1000000 | 0 | 100 | 6.2 s | 15.3 s / 15.6 s | JR 2.5x / JR 2.5x | JR 2.5x | yes (1+1) |
| S (Sturm + Newton + Szego) | 1/3 | -1/4 | 10000000 | 5000000 | 20 | 47.8 s | 178 s / 179 s | JR 3.7x / JR 3.7x | JR 3.7x | yes (1+1) |
| S (Sturm + Newton + Szego) | 1/3 | -1/4 | 100 | 0 | 1000 | 47 ms | 6.45 ms / 110 ms [s] | Arb 7.3x / JR 2.3x | Arb 5.4x | yes (1+1) |
| S (Sturm + Newton + Szego) | 1/3 | -1/4 | 50 | 0 | 10000 | 37.8 s | 225 ms / 343 ms | Arb 168x / Arb 110x | Arb 168x | yes (1+1) |

**Per-case details.** Load: system-wide CPU busy % during the timed runs (min-max over both sides; it includes the measured process itself, about 6.2% for one busy CPU). CPU/wall: median process CPU time / wall time, only over runs of at least 0.5 s (Windows process CPU time has a 15.6 ms granularity); about 1 means one busy core.

| Case | Arb/FLINT precision | Load % (min-max) | Samples used JR / Arb (taken) | CPU/wall JR / Arb | Peak memory JR / Arb |
|---|---|---|---|---|---|
| S-a1/3-b-1/4-n10000-k5000-d50 | counts 141 bits (angle); proof 2^-267, up to 404 bits | 6.2-21.1 | 5 / 5 (5 / 5) | - / - | 7 MB / 36 MB |
| S-a1/3-b-1/4-n100000-k0-d50 | counts 152 bits (angle); proof 2^-270, up to 424 bits | 7.9-14.3 | 5 / 5 (5 / 5) | 0.99 / 0.99 | 23 MB / 68 MB |
| S-a1/3-b-1/4-n100000-k50000-d50 | counts 152 bits (angle); proof 2^-270, up to 424 bits | 8.9-14.8 | 5 / 5 (5 / 5) | 0.99 / 0.99 | 23 MB / 68 MB |
| S-a1/3-b-1/4-n1000000-k500000-d30 | counts 212 bits (angle); proof 2^-240, up to 460 bits | 11.1-12.3 | 5 / 3 (5 / 3) | 1.00 / 1.00 | 158 MB / 394 MB |
| S-a1/3-b-1/4-n1000000-k0-d100 | counts 212 bits (angle); proof 2^-473, up to 693 bits | 11.0-13.7 | 5 / 3 (5 / 3) | 1.00 / 1.00 | 219 MB / 394 MB |
| S-a1/3-b-1/4-n10000000-k5000000-d20 | counts 760 bits (angle); proof 2^-488, up to 1264 bits | 11.5-12.5 | 3 / 3 (3 / 3) | 1.00 / 1.00 | 1536 MB / 3774 MB |
| S-a1/3-b-1/4-n100-k0-d1000 | counts 127 bits (angle); proof 2^-3430, up to 3539 bits | 8.3-25.0 | 5 / 5 (5 / 5) | - / - | 6 MB / 27 MB |
| S-a1/3-b-1/4-n50-k0-d10000 | counts 125 bits (angle); proof 2^-33400, up to 33505 bits | 10.0-17.1 | 3 / 5 (3 / 5) | 1.00 / - | 48 MB / 33 MB |

**Route S: cost model.** Route S is Python user code on python-flint, in the same environment as the independent checker; each step of a pass is about four python-flint calls from the interpreter. Its implementation-independent cost is the number of passes: a pass is one run of the ratio recurrence over the n steps (a Sturm count, a Newton step (log-derivative), or the ratio product of P_{n-1}^(a+1,b+1) for the weight). *Compute per step* = (compute - coefficient cache) / (passes x n). *One count per step*: an untimed calibration in the cross-check run, one Sturm count at the bracketing precision and at the proof precision. The time per step depends little on the precision: it is mostly interpreter and call overhead, not arithmetic, so route S's times measure this implementation (a compiled implementation of the same passes would plausibly be several times faster), and the pass counts are the comparison that does not depend on it. The coefficients of P_n are cached once as exact Arb numbers for n - 1 <= 16777216 (inside compute; the peak memory is in the per-case table).

| a | b | n | k | D | passes: counts / Newton / weight | compute per step | one count per step: bracketing / proof precision | JacobiRoots time / n |
|---|---|---|---|---|---|---|---|---|
| 1/3 | -1/4 | 10000 | 5000 | 50 | 6 / 5 / 1 | 0.954 us | 0.604 us (141 bits) / 0.649 us (344 bits) | 6.94 us |
| 1/3 | -1/4 | 100000 | 0 | 50 | 5 / 6 / 1 | 0.978 us | 0.615 us (152 bits) / 0.651 us (358 bits) | 5.39 us |
| 1/3 | -1/4 | 100000 | 50000 | 50 | 6 / 5 / 1 | 0.949 us | 0.633 us (152 bits) / 0.673 us (358 bits) | 5.68 us |
| 1/3 | -1/4 | 1000000 | 500000 | 30 | 6 / 5 / 1 | 1.01 us | 0.714 us (212 bits) / 0.716 us (388 bits) | 5.22 us |
| 1/3 | -1/4 | 1000000 | 0 | 100 | 5 / 7 / 1 | 1.08 us | 0.683 us (212 bits) / 0.772 us (621 bits) | 6.2 us |
| 1/3 | -1/4 | 10000000 | 5000000 | 20 | 6 / 6 / 1 | 1.26 us | 0.779 us (760 bits) / 0.877 us (1184 bits) | 4.78 us |
| 1/3 | -1/4 | 100 | 0 | 1000 | 5 / 10 / 1 | 3.82 us | 0.52 us (127 bits) / 1.86 us (3493 bits) | 470 us |
| 1/3 | -1/4 | 50 | 0 | 10000 | 5 / 13 / 1 | 237 us | 0.688 us (125 bits) / 69.3 us (33461 bits) | 7.57e+05 us |

**Route S phases** (medians; the bracketing counts run at low precision, everything else at the precision of its step):

| a | b | n | k | D | coefficient cache | bracketing | Newton | proof | weight | compute total | exact checks | process |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1/3 | -1/4 | 10000 | 5000 | 50 | 10.7 ms | 24.7 ms | 42.9 ms | 26.1 ms | 20 ms | 125 ms | 0.0689 ms | 230 ms |
| 1/3 | -1/4 | 100000 | 0 | 50 | 104 ms | 198 ms | 533 ms | 256 ms | 188 ms | 1.28 s | 0.0674 ms | 1.39 s |
| 1/3 | -1/4 | 100000 | 50000 | 50 | 104 ms | 250 ms | 435 ms | 261 ms | 193 ms | 1.24 s | 0.0671 ms | 1.35 s |
| 1/3 | -1/4 | 1000000 | 500000 | 30 | 1.32 s | 2.61 s | 4.58 s | 2.68 s | 2.29 s | 13.5 s | 0.0744 ms | 13.7 s |
| 1/3 | -1/4 | 1000000 | 0 | 100 | 1.32 s | 2.11 s | 6.68 s | 2.88 s | 2.36 s | 15.3 s | 0.0892 ms | 15.6 s |
| 1/3 | -1/4 | 10000000 | 5000000 | 20 | 14.1 s | 29.7 s | 72.7 s | 35.2 s | 25.7 s | 178 s | 0.0746 ms | 179 s |
| 1/3 | -1/4 | 100 | 0 | 1000 | 0.34 ms | 0.442 ms | 1.34 ms | 0.928 ms | 3.28 ms | 6.45 ms | 0.147 ms | 110 ms |
| 1/3 | -1/4 | 50 | 0 | 10000 | 0.0655 ms | 0.542 ms | 5.71 ms | 14.7 ms | 204 ms | 225 ms | 9.6 ms | 343 ms |

**Where the Arb/FLINT worker process time goes** (medians of each part; they need not add up exactly to the median process time):

| Case | process | interpreter start | harness import | import flint | ctypes + self-check | compute | exact checks | other in worker | teardown |
|---|---|---|---|---|---|---|---|---|---|
| S-a1/3-b-1/4-n10000-k5000-d50 | 230 ms | 27.1 ms | 22.8 ms | 28 ms | - | 125 ms | 0.0689 ms | 1.85 ms | 10.6 ms |
| S-a1/3-b-1/4-n100000-k0-d50 | 1.39 s | 26.1 ms | 22.9 ms | 27.9 ms | - | 1.28 s | 0.0674 ms | 8.69 ms | 10.7 ms |
| S-a1/3-b-1/4-n100000-k50000-d50 | 1.35 s | 26.1 ms | 23.5 ms | 28.6 ms | - | 1.24 s | 0.0671 ms | 8.54 ms | 10.6 ms |
| S-a1/3-b-1/4-n1000000-k500000-d30 | 13.7 s | 26.4 ms | 23.7 ms | 29.6 ms | - | 13.5 s | 0.0744 ms | 93.8 ms | 10.2 ms |
| S-a1/3-b-1/4-n1000000-k0-d100 | 15.6 s | 27.1 ms | 24.2 ms | 30.1 ms | - | 15.3 s | 0.0892 ms | 97.5 ms | 11.4 ms |
| S-a1/3-b-1/4-n10000000-k5000000-d20 | 179 s | 27.6 ms | 23.7 ms | 29.9 ms | - | 178 s | 0.0746 ms | 1.07 s | 13.1 ms |
| S-a1/3-b-1/4-n100-k0-d1000 | 110 ms | 27 ms | 24 ms | 28 ms | - | 6.45 ms | 0.147 ms | 0.389 ms | 9.93 ms |
| S-a1/3-b-1/4-n50-k0-d10000 | 343 ms | 26.9 ms | 23.2 ms | 28.6 ms | - | 225 ms | 9.6 ms | 6.8 ms | 10.8 ms |

All cases passed the cross-check and every timed run was certified.
