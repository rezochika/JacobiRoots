# Parallel all-roots computation (`-j`): design

Date: 2026-10-07. Branch: from `master` (5fb6e43).

## Goal

Speed up all-roots runs, with and without `-w`, by spreading the per-root work over several cores. Every printed value, radius, status, diagnostic and `-o` file must stay byte-identical for any number of workers and any backend. Only the time fields may differ.

## Decisions (agreed with the user)

- **Scope: all-roots mode only.** `-k` runs are unchanged. Inside one zero, the Newton step and the certificate are sequential O(n) recurrences, and splitting them (2×2 transfer matrices) would gain only about threads/3.
- **`-j N`.** 1 ≤ N ≤ 1024. The default is `std::thread::hardware_concurrency()`, or 1 if that is unknown. `-j 1` runs today's serial code path.
- **Output unchanged.** No `threads=` field is added. `newton=` and `certificate=` stay wall-clock times per phase. Only the usage line gains `[-j N]`.
- **Both backends.**
  - **Threads** when the linked MPFR is thread-safe (`mpfr_buildopt_tls_p()`).
  - **Worker processes** otherwise.
  - **Serial** for `-j 1` and for jobs below a size threshold.

## Background

- **Independence.** In all-roots mode each zero's work is independent of the others: its candidate (double start, Newton at increasing precision), its residual certificate, and its O(n) weight product. The shared inputs are only read during that work: `Coeffs`, `StartValues` and the `Newton` coefficient table. `Newton::step`, `refine` and `candidate` use only local temporaries.
- **MPFR is not thread-safe here.** CLion's bundled MPFR (MinGW, MPFR 4.2.2) is built without thread safety:
  - `__gmpfr_flags` is in `.bss`;
  - `__gmpfr_emax` and the π cache `__gmpfr_cache_const_pi` are in `.data`;
  - there are no TLS sections and no emulated-TLS symbols.

  Almost every MPFR operation writes the flags word. So concurrent MPFR calls from threads are a data race, and they also contend on one cache line. MSYS2's MPFR recipe does not request thread safety either. Linux distributions usually ship a thread-safe MPFR.
- **Legendre benchmark (2026-10-07).** Arb's dedicated routine computes all Legendre zeros and weights 17–86× faster than JacobiRoots on one core. Even a perfect 8-fold speedup would not close that gap. The value of parallelism is therefore mainly for general α, β, where no other tool certifies these values and large runs take minutes. Two examples: n = 3000, d = 1000 takes 102 s, and 111 s with `-w`.

## Architecture

**The tasks.**

- **Root task.** Input: root index l; a start (either "candidate" or an exact x); a refine precision P (or none); certificate bits B (or none). Output: the exact x, the Newton step count, the certificate's center M/2^B and ρ.
- **Weight task.** Input: position p, plus a context shared by the whole pass:
  - all n exact dyadic centers zc (precision pd) and radii zr (64 bits);
  - K′ as [Kl, Kh];
  - L₊ and L₋;
  - pd and pw.

  Output: why, [wl, wh] (exact, at pw), S, edge.

Each task runs the same function that the serial code runs today, so its result is a pure function of its exact inputs.

**Parallel regions, in `run()`, all-roots mode:**

| Region | Today's code | Time field |
|---|---|---|
| Candidates | the `N.candidate` loop | `newton=` |
| Initial certificates | the `certify_root` loop | `certificate=` |
| Existing refinement ladder, per round | refine the bad roots at T_used (`newton=`); certify them at B_used (`certificate=`) | as today |
| Weight pass (`-w`) | each call of `weight_pass` | `certificate=` (inside the weights stage, as today) |
| `-w` tiers and weight ladder | `raise()`: refine at the group precision, then certify at P + 64, fused per task | `certificate=` (as today) |

**What stays sequential, in the main process:**
- `assess()`: completeness and overlaps, digit decisions, the rare exact tie resolution;
- every refinement decision;
- `-w` setup (μ₀, K′, L±);
- all output.

**Determinism.**
- Workers only compute results; the main process makes every decision from the merged results, in index order.
- The order in which tasks finish never affects anything.
- Backends exchange exact values only.

**Backend selection, per run.**
- Serial if any of these holds:
  - `-k` is given;
  - `-j 1`;
  - fewer than 2 tasks;
  - the estimated work, about cnt · n · T, is below a threshold calibrated by measurement and fixed in the code.
- Otherwise threads if `mpfr_buildopt_tls_p()`, else processes.
- K = min(`-j`, tasks).

**A test-only override.** The environment variable `JACOBI_PARALLEL=serial|thread|process` forces a backend and disables the threshold. This lets small cases exercise pipes and threads. It is documented in `docs/verification.md`, not in the usage text. Forcing `thread` with a non-thread-safe MPFR exits 2 with a message.

## Thread backend

- **Workers.** Each parallel region starts K `std::thread` workers. Each takes the next task index from an `std::atomic<size_t>`; this dynamic scheduling keeps costly zeros near ±1 from stalling the region.
- **Writes.** Each task writes only its own slot: `roots[j]`, `steps[j]`, `raised[j]`, `tie_done[j]`, the weight arrays. These are `std::vector<char>` and `std::vector<int>` elements, distinct objects, so there is no data race.
- **Per-thread MPFR state** (thread-safe builds only):
  - With `-w`, each worker sets `mpfr_set_emax(mpfr_get_emax_max())` and `mpfr_set_emin(mpfr_get_emin_min())`, as the main thread does.
  - The flags are per-thread. `weight_product` already clears and checks them in the calling thread.
  - Before the thread ends, the worker calls `mpfr_free_cache2(MPFR_FREE_LOCAL_CACHE)`.
- **Exceptions.** A `std::bad_alloc` (or any other exception) in a worker is caught in the worker, recorded, and rethrown on the main thread after the join. It then reaches the existing handler: "out of memory", exit 2.
- **GMP or MPFR out of memory inside a worker thread.** `xmalloc`/`xrealloc` → `out_of_memory()` cannot unwind. A `thread_local` flag makes `out_of_memory()` print the message and call `_Exit(2)` on worker threads. On the main thread it stays `exit(2)`.

## Process backend

- **Launch.** Workers are started at the first parallel region that the threshold admits. Each is the same executable, started with the hidden first argument `--worker`:
  - Windows: `GetModuleFileNameW`, then `CreateProcessW` with inheritable anonymous pipes for stdin and stdout only;
  - POSIX: `/proc/self/exe` (or `argv[0]`), then `posix_spawn` with pipes.

  The worker's stderr is inherited. Workers live until the main process closes their stdin at the end of the run, and the main process waits for them.
- **Worker mode.** It reads a versioned header: protocol version, n, α and β as exact fractions, the Chebyshev flag, and whether the extended exponent range is used. From these it builds `Coeffs` and `StartValues` with the same code. It caches `Newton` objects by precision; only the most recent is kept, which bounds the memory. It then serves commands until end of input.
  - It never writes anything but protocol data to stdout.
  - On Windows, stdin and stdout are in binary mode.
- **Commands.**
  - A root batch: task id, l, the start (candidate, or an exact x), the refine precision, the certificate bits.
  - A weight pass: the context, sent once per pass, followed by positions.

  Each batch ends with an end marker. Workers buffer all results of a batch and write them only after the whole batch is done, so a full pipe never blocks the computation.
- **Exact encoding.**
  - MPFR values: precision plus `mpfr_get_str` in base 16 with all digits (exact), read back with `mpfr_set_str` at that precision.
  - Integers and fractions: hexadecimal.

  The plan fixes the line syntax and a protocol version line.
- **Distribution.** Tasks are dealt out interleaved: worker w gets tasks w, w + K, w + 2K, …. The main process writes every worker's batch, then reads every worker's results and merges them by task id.
- **Failures.** A worker exiting early, EOF or malformed output: the main process terminates the remaining workers and exits 2. Any message the worker itself printed (for example "out of memory") has already appeared on the shared stderr. If the worker printed none, the main process prints `parallel worker failed`.
- **Costs.**
  - About 10–30 ms to start the workers, concurrently.
  - Each worker repeats the O(n) setup.
  - Each worker holds its own Newton table, about n · T bits, e.g. about 2 MB at n = 10⁴, T = 400.
  - A weight pass sends n exact centers to each worker.

## Command line and contract

- **`-j N`.** Parsed like the other integer options: `-j expects an integer in [1, 1024], got 'x'`, exit 2. It is accepted with `-k`, where it has no effect.
- **Usage line.** `usage: %s -n N [-a P/Q] [-b P/Q] [-d DIGITS] [-B BITS] [-k INDEX] [-j N] [-q] [-w] [-o FILE]`.
- **Header comment.** It documents `-j`, the backends, and that results do not depend on `-j`.
- **Unchanged without `-j`.** No other output changes. With the default `-j`, outputs are byte-identical to `-j 1`, so all existing golden records stay valid.

## Testing and verification

**A thread-safe MPFR for local tests.**
- **Build.** Build MPFR 4.2.2 from the official source tarball (`mpfr-4.2.2.tar.xz`, mpfr.org, about 1.5 MB). The download needs the user's approval. Use CLion's MinGW gcc, Git Bash and `mingw32-make`, with `./configure --enable-thread-safe --disable-shared --with-gmp=<CLion MinGW prefix>`. Install it outside the repository.
- **CMake.** A new option `-DJACOBI_MPFR_ROOT=<dir>` makes CMake search that prefix first. Without the option, the build is unchanged.
- **Proof.** A test checks that the thread-safe build really is thread-safe. It runs `JACOBI_PARALLEL=thread JacobiRoots -n 4 -j 2`: a thread-safe build exits 0, a non-thread-safe build exits 2 with its message. This uses the override's own check of `mpfr_buildopt_tls_p()`, so no extra executable or option is needed.

**`tests/test_parallel.py` (standard library only).**
- **Determinism.** The cases are every baseline and `-w` golden command, plus a varied set:
  - α near −1, large α, α ≠ β;
  - odd and even n;
  - ties at small d;
  - uncertified fixed `-B` runs;
  - `-w` runs that need tiers and ladder rounds;
  - `-o` files.

  For each, stdout (timings normalized), stderr and the `-o` file must equal those of `-j 1`, for `-j 2`, `3` and `16`. This runs under `JACOBI_PARALLEL=process` with the normal build, and under `JACOBI_PARALLEL=thread` when the executable's MPFR is thread-safe; otherwise those tests are skipped with a reason.
- **Failure paths.**
  - A worker failure, forced by the hidden test-only environment variable `JACOBI_WORKER_FAIL_AT=<task id>` (the worker exits with code 3 when it reaches that task), gives exit 2 with a message.
  - An invalid `-j` gives its message.
  - `-j` with `-k` is accepted and gives the same output.
  - Forcing `thread` on a non-thread-safe MPFR exits 2.
- **The usage line** contains `[-j N]` (`tests/test_cli.py`).

**Rigour and regression.**
- The full existing suite passes, at the default `-j`.
- `verify_adversarial` passes under both backends.
- A large sample of the Arb cross-check (`xcheck`) runs at `-j 16` under both backends. It must agree byte for byte with `-j 1` and with Arb.

**Measurement.**
- Speedup tables for all-roots mode, with and without `-w`:
  - n = 1000, 3000, 10⁴;
  - d = 16, 100, 1000;
  - α, β = (1/2, −1/3) and Legendre;
  - `-j` 1, 2, 4, 8, 16;
  - both backends: threads on the thread-safe build, processes on the normal build.
- These tables calibrate the threshold.
- They go into `docs/related-work.md`, replacing the "Parallel roots" direction item, which was rewritten by the 2026-10-07 benchmark.

**Docs.**
- The `main.cpp` header and usage text.
- `docs/certified-jacobi-roots.md`, under cost and guarantees: the results do not depend on `-j`.
- `docs/verification.md`: the backend override, the thread-safe MPFR build, `tests/test_parallel.py`.

## Non-goals

- No parallelism in `-k` mode, and none inside one zero (transfer matrices, splitting the residual).
- No change to `Newton` or the certificate arithmetic. The `-k` memory issue documented on 2026-10-07 stays as documented.
- No output or format change; no `threads=` field.
- No OpenMP and no external thread-pool library. Threads use the standard library; processes use the OS API directly.
- No parallel exact tie resolution; ties are rare.
