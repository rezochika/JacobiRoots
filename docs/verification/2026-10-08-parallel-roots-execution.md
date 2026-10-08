# Parallel roots execution and verification — 2026-10-08

This retained report records implementation and verification of `-j` on branch `parallel-roots`, from baseline `16e13b0` through atomic Windows startup correction `b6ad6a939579e0c711de5c06888398e95c22d346`, whose scoped review is approved. Earlier verification tables retain their **prior-core** attribution (`abd9f20` and POSIX-fixed `40af980`); the current atomic-source Windows suites, post-comment stresses/CTest/adversarial checks and fresh calibration are below. Linux evidence remains at `40af980` for its unchanged guarded source branch, with no additional Linux runtime pass claimed. All 28 chronological rulings and superseded measurement decisions remain execution history. The entirely fresh 36-row grid completed: 32 measured cases and four capped cases, with the actual table in [Measurements](../related-work.md#measurements). Source scoped gates are approved; documentation-task and final whole-branch verdict are performed after this documentation commit and recorded in the controller handoff.

## Delivered behavior and file/function map

All-roots candidates, certificates, root refinements, weight passes, and grouped weight precision raises use the same numerical functions across serial, thread and process backends. Workers compute only. The main process assesses completeness, root indices, rounding and exact ties; chooses all refinements; prepares weight constants; merges by index; and prints. Every numerical value, radius, status, diagnostic and output file follows the existing output contract; only timing fields vary. `-k` remains serial.

| File / functions | Responsibility |
| --- | --- |
| `main.cpp`: header, `usage`, `parse_long` / `get_long`, `run` | Accept `-j 1..1024`; default hardware concurrency or 1; route all-roots regions and retain main-only decisions/output |
| `Problem`, `wide_exponent_range` | Exact common setup (`Coeffs`, parameters, starts) and extended MPFR range for weights |
| `root_task` | Candidate sets steps; explicit-start refinement accumulates steps; optional certificate updates center, radius and bits |
| `WeightCtx`, `weight_task` | Exact shared weight context and existing `weight_product` call |
| `run_threads`, `out_of_memory` | Atomic task scheduling, distinct result slots, worker exponent range/local MPFR cache cleanup; capture exceptions and join before rethrow; allocation hooks use worker-local flag and `_Exit(2)` |
| `hex_z`, `hex_q`, `enc_f`, `Fields`, `read_line`, `read_batch` | Exact line protocol encoding and checked decoding/batch boundaries |
| `workers_untied`, `worker_main` | Test-only containment bypass; serve hidden worker requests; retain only the latest Newton table; reject invalid protocol/parent |
| `ProcPool::Pipe`, `ProcPool`, `spawn`, `self_path`, `send`, `fail`, `kill`, `wait`, `finish` | Raw OS pipes, executable discovery, synchronous worker launch, restricted inheritance, containment, checked I/O and cleanup/rollback; POSIX cleanup restores initially closed stdio by closing only its own temporary placeholders |
| `ProcPool::roots` / `weights` | Round-robin batches, exact response validation, task-ID checks and deterministic indexed merge |
| `Parallel::roots_region` / `weights_region`, `workers`, `roots_by_processes` / `weights_by_processes`, `finish` | Region selection; lazy reusable process pool; end pool before output and restore POSIX SIGPIPE disposition |
| `start` | Dispatch hidden worker mode; catch allocation and other standard exceptions as exit 2 |
| `CMakeLists.txt`, `.gitignore` | Link `Threads::Threads`; explicit MPFR prefix selection/cache transitions; ignore TLS build directory |
| `tests/harness.py`, `tests/test_harness.py`, `tests/make_golden.py`, `tests/test_cli.py` | Absolute executable selection, environment injection, record forwarding and usage expectation |
| `tests/test_parallel.py` | Anchored determinism, default thresholds, CLI/failure paths, worker counts, containment/inheritance and closed stdout |
| `tests/windows_startup_probe.cpp`, `tests/verify_windows_startup.py` | Manual real-CreateProcess fixture and event-synchronized observer proving parent-kill containment at the creation pause; outside default test discovery |
| `tests/benchmark_parallel.py`: `crossover` | Fresh quiet timing samples; normal serial denominator; equal-work grouped crossover; calibration and grid with separate TLS serial column |
| `docs/certified-jacobi-roots.md`, `docs/verification.md`, `docs/related-work.md` | Output contract, reproducible verification/build setup, historical comparisons and current measurements |
| Two saved adversarial JSON reports | Exact numerical audit of each forced backend |

Candidates use `roots_region(all,true,T,0)` and initial certificates `roots_region(all,false,0,B)`. Root refinement rounds use refine-only then certificate-only regions. Weight passes use `weights_region`, followed by sequential `decide_weight`; each weight precision group uses fused `roots_region(group,false,P,P+64)`. Candidate/refine timing belongs to `newton=`; certificates and weight work belong to `certificate=`, including the fused raises.

## Exact worker protocol

LF ends every line; exactly one space separates fields. Header integers, IDs, indices, flags, precisions, steps and exponents are decimal. Exact integers are signed hexadecimal; canonical fractions are hexadecimal numerator/denominator. MPFR numbers use `<prec>:<mantissa hex>:<binary exponent>` from `mpfr_get_z_2exp`, reconstructed exactly at that precision; zero is `<prec>:0:0`, specials `<prec>:inf`, `<prec>:-inf`, `<prec>:nan`. `-` means absent.

```text
main -> worker:
JACOBI 1 <n> <alpha> <beta> <cheb> <wide>
R <from_candidate> <P> <B>
<id> <l> <x|->
... more root tasks ...
.
W <n> <pd> <pw> <Kl> <Kh> <Lp> <Lm>
<zc> <zr>
... exactly n center/radius lines ...
<id> <p>
... more weight tasks ...
.

worker -> main, root batch:
<id> <steps> <x> <c|-> <rho|->
... in that worker's batch order ...
.

worker -> main, weight batch:
<id> <why> <edge> <S> <wl|-> <wh|->
... in that worker's batch order ...
.
```

Greeting is once per worker; `cheb=-1|0|1`, `wide=0|1`. Candidates have absent x; certificate output c/rho is present only for B>0. Weight endpoints appear when why=0; S has 64-bit precision and edge is 0|1. Each worker buffers a batch's results before writing. IDs count only tasks sent to workers, from 0 across regions; serial/one-task regions consume none. Worker w receives region positions w,w+K,w+2K,..., and responses merge into the corresponding original indices.

Windows uses hidden `--worker`; POSIX spawn uses `--worker <expected-parent-pid>`. Bare POSIX `--worker` captures its current parent for manual probes. This launch refinement does not change protocol version or line syntax. `JACOBI_WORKER_FAIL_AT=<id>` exits 3 at that process task; the main process reports failure, cleans up and exits 2.

## Thresholds and complete fresh atomic-startup calibration

`PAR_MIN_WORK_THREADS=5e5`, `PAR_MIN_WORK_PROCESSES=3e7`. Work estimates task count × degree × working bits. `-k`, `-j 1` and fewer than two tasks remain serial. Above threshold the linked MPFR TLS capability selects threads, otherwise processes; K is bounded by requested workers and tasks. Test-only `JACOBI_PARALLEL=serial|thread|process` bypasses the threshold, with nonTLS forced-thread rejection.

Calibration ran on Windows 11 Pro 10.0.26200, Ryzen 9 7950X (16 cores, 32 logical processors), 63.15 GiB visible RAM, CLion 2026.1 MinGW GCC 13.1.0, CMake 4.2.2, Ninja 1.13.2, Python 3.14.0, static MPFR 4.2.2 / matching static GMP 6.1.0. The process build is nonTLS; the thread build is TLS with MinGW emulated TLS. Default worker request on this host is 32; calibration explicitly uses 16. Samples are minima of five fresh quiet processes. No other heavy verification overlapped; otherwise-idle host was not guaranteed. Every speedup uses normal nonTLS serial time, not TLS serial time.

Command: `python -m tests.benchmark_parallel --calibrate --thread-exe cmake-build-ts/JacobiRoots.exe --runs 5`.

| n | d | parameters | work | serial | process -j 16 (speedup) | thread -j 16 (speedup) |
|---|---|---|---|---|---|---|
| 20 | 16 | Legendre | 1.72e+04 | 0.0100 s | 0.0538 s (0.19x) | 0.0097 s (1.03x) |
| 20 | 16 | a=1/2 b=-1/3 | 3.44e+04 | 0.0096 s | 0.0726 s (0.13x) | 0.0110 s (0.87x) |
| 50 | 30 | Legendre | 1.65e+05 | 0.0110 s | 0.0754 s (0.15x) | 0.0112 s (0.98x) |
| 50 | 30 | a=1/2 b=-1/3 | 3.3e+05 | 0.0145 s | 0.0741 s (0.20x) | 0.0128 s (1.14x) |
| 100 | 50 | Legendre | 9.95e+05 | 0.0176 s | 0.0751 s (0.23x) | 0.0121 s (1.46x) |
| 100 | 100 | Legendre | 1.82e+06 | 0.0198 s | 0.0787 s (0.25x) | 0.0127 s (1.57x) |
| 100 | 50 | a=1/2 b=-1/3 | 1.99e+06 | 0.0300 s | 0.0779 s (0.39x) | 0.0136 s (2.20x) |
| 100 | 100 | a=1/2 b=-1/3 | 3.65e+06 | 0.0342 s | 0.0753 s (0.45x) | 0.0133 s (2.56x) |
| 200 | 100 | Legendre | 7.3e+06 | 0.0469 s | 0.0768 s (0.61x) | 0.0165 s (2.84x) |
| 200 | 100 | a=1/2 b=-1/3 | 1.46e+07 | 0.1048 s | 0.0869 s (1.21x) | 0.0226 s (4.64x) |
| 300 | 100 | Legendre | 1.64e+07 | 0.0929 s | 0.0873 s (1.06x) | 0.0230 s (4.04x) |
| 200 | 300 | Legendre | 2.06e+07 | 0.1035 s | 0.0940 s (1.10x) | 0.0243 s (4.26x) |
| 400 | 100 | Legendre | 2.92e+07 | 0.1603 s | 0.0917 s (1.75x) | 0.0299 s (5.37x) |
| 300 | 100 | a=1/2 b=-1/3 | 3.28e+07 | 0.2194 s | 0.0977 s (2.25x) | 0.0370 s (5.93x) |
| 200 | 300 | a=1/2 b=-1/3 | 4.12e+07 | 0.2321 s | 0.1022 s (2.27x) | 0.0366 s (6.35x) |
| 400 | 100 | a=1/2 b=-1/3 | 5.84e+07 | 0.3900 s | 0.1166 s (3.35x) | 0.0593 s (6.57x) |
| 400 | 300 | Legendre | 8.23e+07 | 0.3820 s | 0.1204 s (3.17x) | 0.0540 s (7.07x) |
| 400 | 300 | a=1/2 b=-1/3 | 1.65e+08 | 0.8899 s | 0.1588 s (5.60x) | 0.1111 s (8.01x) |
| 600 | 300 | Legendre | 1.85e+08 | 0.8339 s | 0.1518 s (5.49x) | 0.0999 s (8.35x) |
| 600 | 300 | a=1/2 b=-1/3 | 3.7e+08 | 1.9756 s | 0.2714 s (7.28x) | 0.2246 s (8.80x) |
process: crossover at work 2.92e+07 (160 ms of serial work); suggested PAR_MIN_WORK = 6e+07 (twice, rounded up)
thread: crossover at work 3.3e+05 (15 ms of serial work); suggested PAR_MIN_WORK = 7e+05 (twice, rounded up)

The crossover requires every sample at or above the proposed work to gain at least 10%, including equal-work groups. Fresh atomic-startup calibration completed in 43.696 s: process crossover 2.92e7 / 160 ms, suggested doubled/rounded threshold 6e7; thread crossover 3.3e5 / 15 ms, suggestion 7e5. The plan changes a constant only for a suggestion **more than** a factor of two away. Therefore process 3e7 is retained at the exact ratio 2 boundary, and thread 5e5 is retained at ratio 1.4. Neither retained constant is an exact fresh doubling. The source agent updates the comment only; thresholds do not change.

The previous calibration (process crossover 1.46e7 / 105 ms, thread 3.3e5 / 13 ms, suggestions 3e7/7e5) remains archived prior-spawn history, superseded by this current 20-row table. Its old partial grid also remains historical only; the entire final grid must use the corrected Windows startup. Timing success does not establish every timing-grid output's byte identity.

## Windows verification snapshot before final fixes

All eleven commands exited 0 and ran sequentially, with no heavy overlap. Build checks reported no work to do, exit 0 (0.114/0.108 s wrapper wall times). Fresh suite times below are test-reported times.

| Check | Result |
| --- | --- |
| Normal full suite | 106 methods, 104 pass, 2 skip, 34.205 s |
| TLS full suite | 106 methods, 105 pass, 1 skip, 39.509 s |
| Normal parallel suite with MAX_J=1 | 14 methods, 13 pass, 1 TLS skip, 62.127 s |
| TLS parallel suite with MAX_J=1 | 14 methods, all pass, 70.355 s |
| Thread stress, reps20/concurrency4 | 1 method, 2,220 parallel comparisons + 37 anchored serial references, 10.917 s, pass |
| Process stress, reps5/concurrency4 | 1 method, 555 parallel comparisons + 37 anchored serial references, 7.987 s, pass |
| Normal CTest | 1/1 pass, 34.06 s |
| Forced process adversarial | 248 root runs, 708 root checks, 62 reflections, 112 weight runs, zero failures; 11.696 s wrapper wall |
| Forced thread adversarial | Same counts, zero failures; 6.557 s wrapper wall |

Stress counts derive from 37 actual cases × three worker counts (2,3,16) × repetitions; unittest counts methods, not executable invocations. Serial references are checked against unchanged goldens or case-specific baseline expectations. NonTLS skips unsupported thread determinism; both builds skip optional python-flint/Arb.

Both MAX_J suites exercised actual 300- and 1024-worker cases. A live normal MAX_J snapshot observed 1,025 processes and aggregate working set 3,652,726,784 bytes; this is a sample, not a measured peak or unique physical memory. The earlier standalone 1024-worker launch/run took 45.043 s. Historical plan estimates of roughly 5 GB/6 s are not current measured results. Final inventory at 2026-10-08T06:31:01.8935763Z contained zero JacobiRoots processes.

Historical first adversarial snapshot, generated on October 8 with plan-prescribed October 7 filenames (subsequently replaced by the current atomic-source JSON described below):

- Process snapshot: passed=true, measured predecessor executable SHA-256 `6234da21acf2a58999b86a4edf338b92f5699839315565f91d832d1cca7ef0c5`.
- Thread snapshot: passed=true, measured predecessor executable SHA-256 `22760c685933b7ce157bcc20b22d8e3a7e3e46b4debb0514c7748ffddabd6f61`.

These hashes describe the original checks, not the newly generated current files. The interim `40af980` rebuild differed only in four PE header bytes; its exact predecessor proof remains historical below. Atomic startup subsequently changed Windows code and required fresh reports.

## Linux verification snapshot before final fixes

A disposable local Ubuntu 22.04.5 x86_64 container (`cascada-build:22.04`, named `jr-parallel-verify-20261008`) read the worktree at /work and built in /scratch. GCC/G++ 11.4.0, CMake 3.22.1, Python 3.10.12, MPFR 4.1.0 TLS=1, GMP 6.2.1. Limits: 4 GiB RAM, 8 CPUs, soft FD limit 1,048,576, pids.max=max. No remote push/CI or host package installation occurred.

| Check | Result |
| --- | --- |
| Fresh Release configure/build | Exit 0, rebuilt and linked; about 3.6 s including wrapper/log output |
| CTest / full Python suite | 1/1 CTest pass in 18.50 s; 106 Python methods, one optional Arb skip, 18.228 s |
| MAX_J parallel suite | 14 methods all pass, includes 300 and 1024 workers, 13.043 s |
| Forced process adversarial | 248 root runs / 708 checks / 62 reflections / 112 weight runs / zero failures, passed=true, 3.011969 s |
| Forced thread adversarial | Same counts, passed=true, 2.590906 s |
| Expected-parent probes | 3/3 pass: correct parent accepted; impossible parent rejected exit2; NO_JOB permits test-only bypass |

Each Linux adversarial matrix had 124 all-roots plus 124 single-root runs, 584+124 root checks, 62/62 reflections, 112/112 weight runs, 336 returned weights and 168 weights decided by the exact verifier. Binary SHA-256: `cafff531b17514115ee10656e959141dff3624b4f12c7afcc9926f055c0dbae8`. Final inventory had no JacobiRoots workers or zombies. Container observed peak 892,596,224 bytes (851.2 MiB); memory.events max/oom/oom_kill all zero.

Initial direct-file process-verifier invocation failed with `ModuleNotFoundError: tests`; the correct `python3 -m tests.verify_adversarial` package invocation passed without source changes. This setup error was retained in scratch evidence and does not count as a numerical/backend failure. Linux JSON/log evidence was copied to host scratch and inspected, not added as extra tracked reports. The disposable container was then stopped and removed after evidence retention. A later fixed-core Linux run therefore requires a new disposable verification environment. This environment differs from the original Ubuntu24.04 remote workflow. macOS and other POSIX platforms remain unverified.

## Fixed-core verification and review corrections

Commit `40af980cda1d9599c092c468056aa4fd067f3591` changes POSIX descriptor restoration, test portability and two reproduction commands; arithmetic, protocol, scheduling, thresholds and Windows production code remain unchanged.

1. POSIX `ProcPool` temporarily filled closed fd 0/1/2 with `/dev/null` but left those descriptors open after shutdown, turning a closed stdout into writable output and suppressing the serial output-error exit. It now records only placeholders it created and closes them in idempotent cleanup after worker shutdown, including construction exceptions/startup failures. It checks failed/unexpected `open` results and closes unexpected valid descriptors. Initially open stdio remains untouched.
2. A new POSIX-only regression covers all seven nonempty combinations of closed fd 0/1/2 before exec. It compares serial `-j 1` and forced process `-j 2` against independent statuses/diagnostics and anchored successful serial output. The unchanged prior-core binary gave four process subtest failures, precisely the four combinations containing stdout; all passed after the fix. Existing broken-reader/SIGPIPE coverage remains.
3. Default-worker verification now observes actual multi-process engagement instead of assuming more than one CPU. It retains output comparison and separately proves explicit `-j 2` engagement. A scratch application with actual default hardware concurrency forced to 1 and nonTLS selection gave two expected assertion failures under the old test, then passed the corrected test on the same application. This is modeled single-processor evidence, not a real single-CPU host run; fallback from a reported zero uses the same serial-default path.
4. The direct GNU compiler command now includes `-pthread`; historical serial reproduction explicitly uses `-j 1`.

| Fixed-core check | Result |
| --- | --- |
| Windows normal/TLS rebuilds | Both exit 0, compile/link without diagnostics |
| Windows normal full suite | 107 methods, 104 pass, 3 skip, 33.794 s |
| Windows TLS full suite | 107 methods, 105 pass, 2 skip, 40.127 s |
| Linux full suite through CTest | 107 methods, 106 pass, 1 skip, 20.242 s; CTest 1/1 pass, 20.52 s |
| Linux parallel/MAX_J suite | 15 methods, all pass, 15.035 s; includes actual 300 and 1024 workers |
| Closed-descriptor/broken-reader focused GREEN | 2 methods, no failures/errors/skips, 0.179 s |
| Four cleanup fault probes | RED all four fail; GREEN all four pass with retained descriptors 1→1, stdio closed and children gone |
| Single-processor scratch test | RED two expected failures, 10.095 s; GREEN passes, 10.120 s |

Normal Windows skips unsupported thread determinism, optional Arb and the POSIX-only new method; TLS skips Arb and that method. Linux skips only Arb. Full determinism matrices each use 37 anchored references plus 111 parallel comparisons (one repetition, concurrency 1). Earlier Windows stress/MAX suites are retained predecessor evidence, not rerun counts; payload identity below supports their continued relevance. Linux numeric/MAX checks ran in Ubuntu22.04.5/GCC11.4/CMake3.22.1/Python3.10.12/MPFR4.1.0/GMP6.2.1, with read-only source and 1 GiB executable scratch tmpfs, 4 GiB memory/8 CPUs. The fixed binary SHA-256 is `d7f4b2488c7a9923cc492dd28aefdf07bbc5ccb1496f67c6ee15e9415ff9a8c7`; observed container peak was 773,001,216 bytes (737.2 MiB), OOM counters zero. Windows inventory had zero JacobiRoots processes.

Cleanup probes include normal destruction, allocation failure after the first child, failure of the second placeholder open and an unexpected valid placeholder descriptor. They include the real production source and OS workers; scratch-only wrappers force paths. All children were gone after each GREEN cleanup. Successful real descriptor probes produced 3,324 stdout bytes and normalized SHA `f915c8f89ffde4d5897e29260a264fc157549532bf439bda5f2db2bfedc33df1`; stdout-closed combinations retain serial exit 2 (with `error writing standard output` only when stderr is available), while other combinations exit 0 with anchored output.

The first closed-descriptor RED test driver had an accumulator IndexError after a failing subtest; the complete usable RED removed that driver error before production editing. The initial single-worker scratch build included MPFR before cstdarg and failed, then an attempted test could not find the executable; corrected include order established the actual behavioral RED/GREEN. These preserved setup failures are not numerical/backend RED evidence.

The fix fixture used `sleep infinity` as PID 1 without Docker `--init`. Its final inventory had **16 defunct adopted children and no live workers**, eight from each full/MAX suite's killed-parent cases. EOF/lifetime checks passed; the fixture's idle PID 1 did not reap already dead orphans. This is disclosed as a fixture limitation, not a production containment defect. The separate init-enabled renewal below passed actual killed-main checks and established no live workers or zombies. The earlier zero-zombie snapshot retains its own prior-core attribution.

## Renewed fixed-core Linux evidence and cleanup

A fresh init-enabled container rebuilt committed source `40af980cda1d9599c092c468056aa4fd067f3591` with read-only `/work`; host HEAD matched before and after checks. Configure/build exited 0 without warning/error diagnostics (about 3.92 s wrapper time), producing SHA-256 `d7f4b2488c7a9923cc492dd28aefdf07bbc5ccb1496f67c6ee15e9415ff9a8c7`, exactly matching the preceding fixed-core GREEN executable. This renewal deliberately did not repeat full/MAX suites: the 107/15 method counts above remain prior-wave fixed-core results.

| Renewed check | Result |
| --- | --- |
| Forced process adversarial | 248 runs, 708 root checks, 62 reflections, 112 weight runs, zero failures, passed=true; 3.074613 s |
| Forced thread adversarial | Same exact counts, passed=true; 2.727035 s |
| Actual killed-main containment and untied-handle lifetime tests | 2/2 pass, 3.190 s |
| Expected-parent worker probes | 3/3 pass: actual parent accepted, impossible parent rejected, test-only NO_JOB bypass accepted |
| Final inventory/resources | No live JacobiRoots workers and no zombie of any process; memory.events max/oom/oom_kill all 0; observed peak 280,989,696 bytes (268.0 MiB) |

Environment: `jr-parallel-final-20261008` with Docker `--init` (`docker-init` PID 1), Ubuntu22.04.5/GCC11.4/CMake3.22.1/Python3.10.12/GMP6.2.1/MPFR4.1 TLS, 4 GiB RAM/8 CPUs/nofile1,048,576, read-only source and 1 GiB executable scratch tmpfs. An isolated image `jr-parallel-final-env:20261008-tooling-01` snapshotted the existing fix environment's packages; no host package setup was added. Copied adversarial JSON counts, passed flags and hashes were reread on the host. These renewed Linux JSON reports remain scratch evidence; current tracked Windows JSON was freshly regenerated for atomic startup.

The prior no-init fixture's 16 dead adopted children were independently inventoried again before cleanup; no production change was made for that limitation. After all evidence was copied and checked, both `jr-parallel-fix-20261008` and `jr-parallel-final-20261008` were stopped and removed, and the unique image was removed. Every cleanup operation returned 0; independent listings confirmed both exact container names and the image tag absent. Unrelated containers/images were preserved. The initial verification container had already been cleaned after its evidence retention.

## Windows PE payload identity after rebuilding

Raw executable SHA-256 changed at the fresh link. No pre-rebuild binary copy existed. In-memory reconstruction changed only COFF timestamp and PE checksum fields within the narrow recorded predecessor build window, recovering each exact known predecessor SHA-256; no file on disk was modified. The controller independently checked current and reconstructed hashes and identical differing offsets.

| Build | Measured predecessor SHA-256 | Rebuilt SHA-256 |
| --- | --- | --- |
| Normal | `6234da21acf2a58999b86a4edf338b92f5699839315565f91d832d1cca7ef0c5` | `09fcbce3b829169f9518f9f07f05f21304e8803f1e0a6c8c159e25b9ce7120d3` |
| TLS | `22760c685933b7ce157bcc20b22d8e3a7e3e46b4debb0514c7748ffddabd6f61` | `0dd7537e75a760851b4a18a51de6303d4575466435550e57a751f4df20805443` |

| Build / bytes | Original UTC timestamp / checksum | Rebuilt UTC timestamp / checksum | Differing byte offsets |
| --- | --- | --- | --- |
| Normal / 1,373,437 | 2026-10-08 06:18:55 / 1,412,377 | 2026-10-08 07:09:18 / 1,415,400 | 136, 137, 216, 217 |
| TLS / 1,380,706 | 2026-10-08 06:19:04 / 1,409,496 | 2026-10-08 07:09:23 / 1,412,515 | 136, 137, 216, 217 |

The four-byte timestamp field starts at offset136; the four-byte checksum field at216. Exactly four bytes differ in each executable. Recovering the known entire-file SHA by replacing only those fields proves all other bytes identical, including each of the 11 sections, imports, resources, relocations and trailing contents. Thus the historical audit hashes remain their true measured predecessor hashes; compiled execution payload at `40af980` was unchanged from the measured Windows predecessor. This justified reuse after the POSIX-only correction. The later Windows startup correction changes executable payload and **supersedes that retention ruling for final calibration/grid**; these rows and proofs remain revision history. Prior stress/MAX/adversarial attribution is preserved, while validation of the startup revision uses the fresh checks recorded below. Detailed section offsets, sizes and hashes follow from the earlier PE evidence.

| Build | Section | Raw offset | Bytes | Identical section SHA-256 |
| --- | --- | ---: | ---: | --- |
| Normal | `.text` | 1024 | 677888 | `b5b90acd67aa3861b95f26d0cd2002563c985b7182dd7b06a9dc7fa0c0dd350b` |
| Normal | `.data` | 678912 | 1024 | `2474358dd0fabb035013b908fcaaf3cec2228194464852f98e02f38acdc04c4a` |
| Normal | `.rdata` | 679936 | 88576 | `eafbce010520b2884b22ef59a0af3d0241abc0487458e3bac9b083bc6863b41c` |
| Normal | `.pdata` | 768512 | 22016 | `db12bb861cf42730e8238cd2ffb8a8961e889ac69ac9b340c4dbeea4e1c32259` |
| Normal | `.xdata` | 790528 | 29184 | `84f959b250bdc1eb116e2cc945770394588a1fd71348bf5a4a8b6f1a1ac68dbd` |
| Normal | `.bss` | 0 | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| Normal | `.idata` | 819712 | 5120 | `07f78304ff6be4edc59a5168a8979fa96f5fb6d01d9008ef7cef20d996aab77d` |
| Normal | `.CRT` | 824832 | 512 | `475fad322c6c3c4c2e57de8f2e3a4d3220055a9f8f8d1a23426dcd34c6117cbd` |
| Normal | `.tls` | 825344 | 512 | `076a27c79e5ace2a3d47f9dd2e83e4ff6ea8872b3c2218f66c92b89b55f36560` |
| Normal | `.rsrc` | 825856 | 1536 | `4c118003f8c264e972342d93976a1208e7682e5ddc7d7297318dffbff118bcf0` |
| Normal | `.reloc` | 827392 | 1536 | `c7c3f9636e0dc0ec7a4efaffc97017965a9a16f6000ae61af5b1c4c9e83a6c4f` |
| TLS | `.text` | 1024 | 682496 | `135ed04a69398bac96f640e0d369ee337ec3d19d1cd7952c12916839752ff2e0` |
| TLS | `.data` | 683520 | 1536 | `c7adc7d5d09c706f146f52fab753e74a04e952aa74959b8d448fa594187e16fd` |
| TLS | `.rdata` | 685056 | 88576 | `3104ecc803e55267e5f8b5f836562df08717d72dfbca366f615c78a51d8321b6` |
| TLS | `.pdata` | 773632 | 22016 | `f74792d337cb62fc15b80ed2aa47268baf51b71eabc7ee9b415bfed4bdedef26` |
| TLS | `.xdata` | 795648 | 29696 | `7948634c2978512eecd1436eaadc8e2e177d140cfa127cbfb40305b757e96a54` |
| TLS | `.bss` | 0 | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| TLS | `.idata` | 825344 | 5120 | `14e590d1f7ddda2bf8dfa8ba646d2a7efdd366fa92cfb37c30ca7a9bcdaf38ae` |
| TLS | `.CRT` | 830464 | 512 | `c4c854f99a9b1f06c30fc04cfbd7686d17bc475cfa12b8f06e2394315c515d8b` |
| TLS | `.tls` | 830976 | 512 | `076a27c79e5ace2a3d47f9dd2e83e4ff6ea8872b3c2218f66c92b89b55f36560` |
| TLS | `.rsrc` | 831488 | 1536 | `7dc8e89a0566a02aa9c58360a4bf4e01cc4062db1f29f71a419e9218e103f79b` |
| TLS | `.reloc` | 833024 | 2048 | `4ae99c47b6d00ebbb84231ce32c7bce4144fcc17b8dfca6442b614b104ccc67b` |

## Current atomic-startup Windows final checks

Scoped review approved `b6ad6a9`. Full/MAX suites above tested the atomic correction before the final comment-only edit: normal executable SHA `38ae8b98369f61a55f9c0401925c169c9a6c49adc793a9915b800a011a19dfc9`, TLS `6c6abf240c3b6c3691395f9342ee370ca199d58ba58fae3bd3245e9d5455ef0a`. Constants remained unchanged. The controller rebuilt the final comment and then ran fresh sequential checks, each direct exit 0, with full metadata/logs retained under the `task7-atomic-*` prefix. These are current final-build evidence, not reuse of old stress/JSON results.

| Current post-comment check | Result |
| --- | --- |
| Thread stress, repetitions 20/concurrency 4 | 2,220 parallel comparisons + 37 anchored references, one method passes, 10.717 s |
| Process stress, repetitions 5/concurrency 4 | 555 parallel comparisons + 37 anchored references, one method passes, 8.336 s |
| Normal CTest | 1/1 passes, 32.81 s |
| Forced process adversarial | 248 root runs / 708 checks / 62 reflections / 112 weight runs / zero failures, passed=true, verifier wall 10.7664605 s |
| Forced thread adversarial | Same counts, passed=true, verifier wall 7.4843708 s |

Both current JSONs identify 124 all-roots plus 124 single-root runs, 584+124 root checks, 62/62 reflections and 112/112 weight runs, with 336 returned weights and 168 decided here. Their schema/counts/passed flags and file hashes were independently reread during documentation preparation. Verifier wall time is the JSON's timing; outer metadata wall times are 11.0274623 s and 7.7442329 s respectively.

| Current report | Executable SHA-256 | JSON file SHA-256 |
| --- | --- | --- |
| [Process adversarial](2026-10-07-parallel-process-adversarial.json) | `17ec18a1921b754163a947b63457af4b100078efab72db3e3f3ff53bbf2df559` | `61076021bf5c1396af3b0030bbb966eff225a55b5692d0c59ba9624e40754159` |
| [Thread adversarial](2026-10-07-parallel-thread-adversarial.json) | `a2aa2df55cd6c8eb4dc4692164baef5424a275a8e345111d4fdab440fa8bf617` | `954e131901e6327e6a668433d173d4717b15bbae6662b79ca86dfa993110542c` |

The plan-prescribed October 7 filenames now contain fresh October 8 atomic-source audits. Earlier predecessor hashes/counts above are history only. The entirely fresh grid completed at approximately 18:58 local / 14:58 UTC on 2026-10-08 with direct exit 0, using `--grid --thread-exe cmake-build-ts/JacobiRoots.exe --runs 2 --max-seconds 300`. The controller verified all 36 ordered unique keys against the planned grid: 32 measured rows, all 14 cells formatted and successful, plus four actual `not measured (over 300 s)` rows at n=10000,d=1000 (general/Legendre, each roots/weights). No Traceback, RuntimeError or FAILED was present and no JacobiRoots process remained. The exact 36-row table is in [Measurements](../related-work.md#measurements).

Times are minima of two fresh quiet samples; all speed-ups use normal nonTLS serial time, with separate TLS serial time/ratio. The 300 s sample cap applies to normal serial screening; a capped row has no parallel measurements. No other heavy jobs overlapped, but the host was not guaranteed otherwise idle. None of the old 24 partial rows is reused. Maximum displayed rounded j16 speed-ups are 12.0× processes / 11.7× threads. Raw final output `jr-parallel-grid-final.txt` was copied to canonical scratch `jr-parallel-grid.txt`; SHA-256 `177ec530fdb062be42e90e406a8d84512d2408ed70125dc4ab1a7d18dbc0da9b`. `task7-final-grid.metadata.json` records direct exit 0, 36/32/4, skipped keys and current JSON/executable hashes. Those hashes remain identical to the current audit table above. Source scoped gates are approved; documentation-task and whole-branch verdict follow this documentation commit and are recorded in the controller handoff.

## Build and test commands

These commands describe the verified setup; they do not install missing dependencies. Official MPFR4.2.2 source/signature was newly downloaded and verified with user authorization. TLS/nonTLS archives contain 257 objects, built using generated Makefile DEFS (not nonexistent config.h), with only the libtool LT_OBJDIR token removed and five included fragments excluded. Matching GMP6.1 headers/archive were staged from the existing MinGW prefix, without modifying public upstream headers. See [MPFR setup](../verification.md#selecting-and-building-mpfr) for the direct-build recipe and root cache semantics.

Git Bash, from the worktree, after clearing inherited test overrides:

```bash
export PATH="/c/Program Files/JetBrains/CLion 2026.1/bin/mingw/bin:/c/Program Files/JetBrains/CLion 2026.1/bin/cmake/win/x64/bin:/c/Program Files/JetBrains/CLion 2026.1/bin/ninja/win/x64:$PATH"
cmake -S . -B cmake-build-release -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER="C:/Program Files/JetBrains/CLion 2026.1/bin/mingw/bin/g++.exe" -DJACOBI_MPFR_ROOT=C:/Users/rezoc/AppData/Local/Temp/jr-mpfr-serial/install -DGMP_INCLUDE_DIR=C:/Users/rezoc/AppData/Local/Temp/jr-mpfr-gmp-static/include -DGMP_LIBRARY=C:/Users/rezoc/AppData/Local/Temp/jr-mpfr-gmp-static/lib/libgmp.a
cmake --build cmake-build-release
python -m unittest discover -s tests -t . -v
cmake -S . -B cmake-build-ts -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER="C:/Program Files/JetBrains/CLion 2026.1/bin/mingw/bin/g++.exe" -DJACOBI_MPFR_ROOT=C:/Users/rezoc/AppData/Local/Temp/jr-mpfr-ts/install -DGMP_INCLUDE_DIR=C:/Users/rezoc/AppData/Local/Temp/jr-mpfr-gmp-static/include -DGMP_LIBRARY=C:/Users/rezoc/AppData/Local/Temp/jr-mpfr-gmp-static/lib/libgmp.a
cmake --build cmake-build-ts
JACOBI_EXE=cmake-build-ts/JacobiRoots.exe python -m unittest discover -s tests -t . -v
JACOBI_PARALLEL=thread cmake-build-ts/JacobiRoots.exe -n 4 -j 2
JACOBI_PARALLEL=thread cmake-build-release/JacobiRoots.exe -n 4 -j 2
JACOBI_PARALLEL_MAX_J=1 python -m unittest tests.test_parallel -v
JACOBI_PARALLEL_MAX_J=1 JACOBI_EXE=cmake-build-ts/JacobiRoots.exe python -m unittest tests.test_parallel -v
JACOBI_PARALLEL_REPS=20 JACOBI_PARALLEL_CONCURRENCY=4 JACOBI_EXE=cmake-build-ts/JacobiRoots.exe python -m unittest tests.test_parallel.Determinism.test_thread_backend -v
JACOBI_PARALLEL_REPS=5 JACOBI_PARALLEL_CONCURRENCY=4 python -m unittest tests.test_parallel.Determinism.test_process_backend -v
ctest --test-dir cmake-build-release --output-on-failure
JACOBI_PARALLEL=process python -m tests.verify_adversarial --output docs/verification/2026-10-07-parallel-process-adversarial.json
JACOBI_EXE=cmake-build-ts/JacobiRoots.exe JACOBI_PARALLEL=thread python -m tests.verify_adversarial --output docs/verification/2026-10-07-parallel-thread-adversarial.json
```

The normal forced-thread command intentionally exits 2 with the non-thread-safe diagnostic; the TLS probe exits 0. Keep matching GMP caches and MinGW runtime DLL availability. Windows final suites/builds were invoked through explicit Git Bash; PowerShell can launch `C:/Program Files/Git/bin/bash.exe`.

Linux patterns (source mounted read-only, scratch writable):

```text
docker exec -e PYTHONDONTWRITEBYTECODE=1 jr-parallel-verify-20261008 sh -c 'cmake -S /work -B /scratch/build -DCMAKE_BUILD_TYPE=Release && cmake --build /scratch/build --parallel 8'
docker exec -e PYTHONDONTWRITEBYTECODE=1 jr-parallel-verify-20261008 ctest --test-dir /scratch/build --output-on-failure
docker exec -w /work -e PYTHONDONTWRITEBYTECODE=1 -e JACOBI_EXE=/scratch/build/JacobiRoots -e JACOBI_PARALLEL_MAX_J=1 jr-parallel-verify-20261008 python3 -m unittest tests.test_parallel -v
docker exec -w /work -e PYTHONDONTWRITEBYTECODE=1 -e JACOBI_EXE=/scratch/build/JacobiRoots -e JACOBI_PARALLEL=process jr-parallel-verify-20261008 python3 -m tests.verify_adversarial --output /scratch/task7-linux-process-adversarial.json
docker exec -w /work -e PYTHONDONTWRITEBYTECODE=1 -e JACOBI_EXE=/scratch/build/JacobiRoots -e JACOBI_PARALLEL=thread jr-parallel-verify-20261008 python3 -m tests.verify_adversarial --output /scratch/task7-linux-thread-adversarial.json
```

## Spec refinements, limits and final review handoff

Workers launch one after another through synchronous OS calls; the old spec's concurrent-launch/startup cost was an estimate. The pool ends before output, releasing memory and restoring POSIX SIGPIPE before printing. Windows required jobs fail closed with children suspended until contained; Linux uses required parent-death signaling and pre/post expected-parent checks; other POSIX compares parent between tasks. Inheritance is limited to protocol stdin/stdout and shared stderr. Construction allocations precede raw resources where possible; rollback kills/reaps earlier children. Thread creation failure joins started threads; worker exceptions are captured/rethrown after joins.

Fault probes checked Windows job creation/configuration/assignment/resume failure and construction bad_alloc with real workers and warmed handle baselines. They do not exhaust all OS failures. Malformed worker replies and allocation failure during an active region currently rely on code inspection. No known input reaches the refine-only region: its pieces are exercised separately through candidate/certificate/weight-raise regions, but that composite region remains construction-only. The merged weight edge field is transported, but no known finite-S endpoint case proves a mutation would be caught. No arithmetic case hunting or scope expansion was performed.

Optional large Arb xcheck was skipped: both `Temp/jr-weights/impl-review/xcheck.py` and `Temp/jr-flint/Scripts/python.exe` were confirmed absent. python-flint is also unavailable for suite ArbComparison. No new Arb agreement is claimed. The old i9 article measurements retain historical host/toolchain/counts.

The initial timing-grid invocation was `python -u -m tests.benchmark_parallel --grid --thread-exe cmake-build-ts/JacobiRoots.exe --runs 2 --max-seconds 300`. It was intentionally stopped after the POSIX finding with 14 complete rows retained and the current partial row discarded. After the POSIX fix and its section-identity proof, `resume-grid.py` validated those prefixes and resumed alone. A later Windows startup finding stopped this run at **24 complete rows** (14 initial plus 10 resumed); partial row25 was discarded. Scratch `jr-parallel-grid-part1.txt` and `jr-parallel-grid-prior-spawn-part2.txt` preserve these as prior-spawn historical evidence, **not a final current table**. The atomic Windows startup correction changes launch code: fresh five-sample calibration above is complete, and the entirely fresh two-sample grid completed after approved correction, with the 300 s normal-serial sample cap. The previous PE-only retention rule no longer applies to final timings. Timing output does not compare root bytes. Source scoped gates are approved. Documentation-task review and the same whole-branch reviewer's final verdict follow this documentation commit and are recorded in the controller handoff.

### Late Windows startup finding and bounded correction

Read-only focused review of `40af980` confirmed an Important/P2 lifetime defect: `CreateProcessW(CREATE_SUSPENDED)` creates a child before `AssignProcessToJobObject` associates it with the kill-on-close job. Killing the main process in that interval can leave an unassigned suspended child alive indefinitely, retaining inherited stderr and preventing EOF. Existing established-worker lifetime tests and alive-parent startup-failure cleanup do not cover that interruption window. This is a previously missed original Windows implementation defect, not a consequence of the POSIX correction; no numerical corruption was inferred.

The narrow fix uses atomic creation-time association through `PROC_THREAD_ATTRIBUTE_JOB_LIST` alongside the handle allowlist, with no inherited job handles and no racy fallback. Tied process support requires Windows10+/Server2016; unsupported job-list or required setup/creation operations fail closed. An event-synchronized probe of the actual main process produced deterministic RED: killing the old parent at the pause immediately after successful child creation left the suspended child and captured stderr alive for 5 s, then the exact child was cleaned. At the same pause the atomic GREEN child terminated and stderr reached EOF after parent termination. The NO_JOB negative control correctly remained alive and was explicitly cleaned. Seven API/rollback probes showed handles 62→62, no remaining children and no child resumes on startup failure.

Fresh atomic-source Windows full suites passed 107 methods: nonTLS three skips in 33.507 s, TLS two skips in 39.466 s. Maximum-worker suites passed 15 methods: nonTLS two skips in 72.002 s, TLS one skip in 74.947 s, including actual 300/1024 workers. The complete startup-fix report identifies commit b6ad6a9, and its named-race scoped review is approved. Fresh post-comment stress/CTest/adversarial checks above passed; fresh calibration is complete. The entirely fresh full grid has completed with 32 measured and four capped cases. Windows-only guards and source projection equivalence establish the Linux branch unchanged, so the `40af980` full/MAX/renewed Linux evidence remains applicable to that unchanged code, with **no new Linux run claimed**. Earlier Windows suites/JSON/PE proofs retain their specific revision attribution; the atomic revision must not be labelled identical to its predecessor.

## Chronological rulings retained from the execution ledger

The following entries preserve every explicit Ruling from the scratch ledger in its recorded order, including costs if wrong. Earlier provisional dependency choices were superseded by the authorized static rebuild; they remain here as execution history.

1. Use the exact sibling worktree and branch required by the approved plan, via git worktree — the app-managed worktree tool cannot choose the requested absolute destination — cost if wrong: app does not manage this manually created worktree; it remains recoverable through Git.

2. Start from current master 16e13b0 rather than the stale Task 0 expected newest commits — the plan and spec are present with later documentation commits — cost if wrong: later document edit anchors may need adjustment.

3. Invoke Git Bash explicitly through PowerShell — exec_command shell=bash resolved the broken default WSL surface — cost if wrong: command quoting needs inspection.

4. Use installed CLion 2026.1 tools instead of nonexistent 2026.2.3 — intended compiler family remains MinGW — cost if wrong: measurements/toolchain versions differ and must be documented.

5. Use existing MPFR4.2.1/GMP6.3.0 instead of missing temporary MPFR4.2.2 assets — the baseline is green, TLS is available, and both backends can be forced on this build without a download — cost if wrong: performance is not comparable with the original plan machine, normal-build rejection must use a separate nonTLS dependency if available.

6. Use CMAKE_PREFIX_PATH=C:/Users/rezoc/anaconda3/Library for the release build and JACOBI_MPFR_ROOT for the TLS build; put its DLL directory on PATH during verification — matches existing CMake dependency injection, no production packaging changes — cost if wrong: runtime DLL setup must be included in handoff commands.

7. Stress counts are computed from the actual 37 determinism cases — thread stress is 2,220 parallel runs and process stress 555, plus 37 serial reference runs each — cost if wrong: future case-list changes require recounting.

8. Preserve the plan's initial lifetime tests, treating their sleeps as host assumptions; fix any observed false failure without weakening the handle/lifetime contract — cost if wrong: a faster/slower host may require readiness observation and adjusted workload.

9. Task 2's process failures are intentionally pending until Task 4; both current builds support TLS so thread tests must run rather than skip — cost if wrong: intermediate expected failure counts differ from the old nonTLS machine.

10. Task 3 must make a supplied/changed MPFR prefix take precedence over stale MPFR cache entries and reject a missing explicit prefix — its public configuration option must not silently select another library — cost if wrong: prefix validation semantics need documentation and a focused reconfigure test.

11. Task 4 must fail closed if required Windows job creation/configuration/assignment fails; never resume an uncontained worker, terminate a suspended child on assignment/resume failure — advertised worker lifetime is contractual — cost if wrong: restricted hosts cannot use the process backend and receive a clear startup failure.

12. Task 4 should perform throwing allocations before acquiring raw process/pipe resources, and ensure construction rollback where needed — avoids transient unmanaged handles without changing arithmetic or scheduling — cost if wrong: additional cleanup code requires focused checks.

13. Task 4 POSIX spawning will pass the expected parent PID in the hidden worker arguments, so Linux can check it before and after installing PDEATHSIG and other POSIX workers can compare it between tasks — eliminates adoption before worker initialization — cost if wrong: the hidden worker invocation becomes --worker <parent-pid> on POSIX; line protocol remains unchanged.

14. Keep worker exception capture/rethrow; add a main catch for unexpected std exceptions with exit 2 and an appropriate diagnostic if implementation review confirms a reachable gap — no new numeric behavior — cost if wrong: unspecified exceptional paths differ from old std::terminate behavior.

15. Benchmark timing output proves timings/exit success, not equality of every grid output; documentation must attribute byte-identity evidence only to actual determinism/golden checks — do not broaden the benchmark into another verifier — cost if wrong: grid-sized outputs remain an explicit verification gap.

16. Task 6 drafts static docs; Task 7 inserts the actual grid and links only generated reports. Update host/version/date/statistic claims to observed facts — no future results or inherited measurements are claimed as current — cost if wrong: documentation spans two commits as planned.

17. Never push this branch or start remote CI without explicit user authorization. A disposable local Linux container may verify POSIX without changing remotes or installing host packages — routine isolated test environment is within execution scope — cost if wrong: Linux environment differs from the optional Ubuntu24.04 workflow and will be reported.

18. Strengthen determinism serial references against unchanged goldens and expected valid varied-case exit/status output; assert the maximum-worker serial reference succeeds. A comparison that can pass identical errors is not usable determinism evidence. Cost if wrong: additional initial RED failures versus the stale plan's expected count.

19. Include catch-all cleanup for a thread-construction bad_alloc after earlier workers started: joining before rethrow prevents vector destruction from terminating the process. Add a generic main exit-2 catch for non-allocation worker exceptions without changing numerical tasks. Cost if wrong: the exceptional-path diagnostic must match the existing out-of-memory exit 2.

20. Use existing unmodified static GMP 6.1 (MPFR's official minimum is GMP 5) for clean TLS/nonTLS libraries rather than altering upstream public headers; no extra dependency download. Cost if wrong: GMP differs from the original plan, so actual linked version and timings must be reported; golden/adversarial checks remain required.

21. Crossover must group equal work values before applying the all-samples 10% gain rule. Naive reverse sorting can return work 100 for [(100,1000,100),(100,500,500)] despite a failure at that same work; grouped result None is mathematically correct. Cost if wrong: the helper differs from the literal plan, requiring focused RED/GREEN proof (recorded in the Task 5 script report). Calibration/grid semantics otherwise match the brief: timing only, with no all-run output equality claim.

22. Permit provisional calibration against fixed Task 4 source while its review is read-only and no heavy tests/builds overlap. This measurement is independent of review, but any backend fix invalidates it and requires rerunning; it saves wall time without merging/committing before the gate. Cost if wrong: calibration work may need repetition. Main constants remain unchanged until Task 4 approval.

23. Begin the one whole-branch reviewer code pass while the frozen-core timing grid runs, then resume that same reviewer for the final documentation range after the Task 7 gate. Read-only analysis cannot contaminate timings and may catch a backend defect before more measurement time is spent. Cost if wrong: any core correction invalidates calibration/grid and requires rerunning affected measurements; the final verdict must wait for all Task 7 artifacts and review.

24. On the review's declined-to-judge items, keep prior mathematics outside this scheduling/transport change; disclose unverified macOS/other POSIX and unavailable optional Arb; preserve construction-only/fault-injection gaps after source inspection; require the finished grid before the final verdict. These match authorized scope and available evidence, not proof of absent defects. Cost if wrong: undiscovered numerical/platform/error-path defects or larger-case output differences remain possible and require targeted follow-up.

25. Retain the 20-row Windows calibration and 14 completed grid rows after exact predecessor SHA reconstruction proves only COFF timestamp/PE checksum bytes changed (offsets 136/137 and 216/217; all 11 sections identical). Strictly POSIX code changes cannot change the measured Windows execution payload. Cost if wrong: header metadata could affect cold-start timing, already subject to minimum-sample/host noise; all numerical/compiled bytes are identical, and remaining rows use rebuilt binaries. Report both raw hashes and recovered original header values.

26. Use an init-enabled disposable container for final orphan-reaping checks. The fix fixture used sleep as PID 1 and retained 16 dead adopted zombies after killed-parent tests, with no live workers. Normal OS init reaps dead orphan children, while production containment already terminates them. Cost if wrong: fixture-only reaping could mask an orphan-lifetime defect, so renewed actual killed-main checks and no-live/no-zombie inventory are required and original evidence remains disclosed.

27. Perform one additional bounded fix/re-review despite the skill's one-wave cap because a newly confirmed load-bearing lifetime defect leaves authorized work unfinished and higher-level persistence requires resolving it. Require creation-time Windows job association, deterministic interrupted-startup RED/GREEN, and disclosure of platform/API cost. Cost if wrong: additional verification effort, and the Windows process backend needs Windows10/Server2016 job-list support; no fallback may permit uncontained tied workers. Final Windows calibration/grid must be rerun because startup code changes, superseding the earlier PE-only retention ruling for current final timings. No additional broad review waves: this named race only.

28. Redo affected Task5 calibration/comment and apply the existing factor-of-two retention rule before committing the atomic fix, because changed Windows startup invalidates the previous calibration input. Cost if wrong: host timing noise may move automatic thresholds; any value change requires focused default-above/below tests after rebuilding, and the final grid must use the final build. The fresh suggestions 6e7/7e5 retain process3e7 at the exact ratio2 boundary and thread5e5 at ratio1.4, so only the source comment changes.
