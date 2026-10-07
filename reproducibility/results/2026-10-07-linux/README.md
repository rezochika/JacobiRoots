# Linux reproduction of release v1.0.0 (2026-10-07)

GitHub Actions workflow `reproduce` (`.github/workflows/reproduce.yml`), run 37643705397, dispatched on tag `v1.0.0`
(commit 19177d7) with `matrix=full`: https://github.com/rezochika/JacobiRoots/actions/runs/37643705397

Environment: Ubuntu 24.04 runner image (20261004.327), GCC 13.3.0, GMP 6.3.0 (2:6.3.0+dfsg-2ubuntu6.1), MPFR 4.2.1
(4.2.1-1build1.1), CMake/Ninja, Python 3.12.15, python-flint 0.9.0. Executable SHA-256
`5e72c5acf4db54cf3bc5fc683e6fb41c641fcfc65f89f6ef3a93f30b7f058612` (a different build from the Windows one).

| File | Contents | Result |
|---|---|---|
| `workflow-run.log` | the complete step log (build, CTest, verifier, unit tests, native matrix, sweep) | every step passed; CTest 100%; 139 unit tests OK (3 Windows-only skipped) |
| `adversarial.json` | `python -m tests.verify_adversarial` | 248 runs, 708 root checks, 62 reflection checks, 112 weight runs, 0 failures |
| `native/` | `python -m reproducibility.native_results --full-limit 20000 --strict` | 40/40 cases passed, every printed line checked |
| `sweep/` | `python -m reproducibility.normalization_sweep` | 105 pairs (101 verified), 451 runs: 431 passed, 20 refused as predicted, 0 failed |

Timings in these reports come from a shared virtual machine and are not used in the article; the article's timings are
those of `2026-10-07-windows*`.
