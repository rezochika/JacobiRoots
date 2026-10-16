# JacobiRoots

Certified, correctly rounded zeros of Jacobi polynomials $P_n^{(\alpha,\beta)}$ for rational $\alpha,\beta>-1$, and
the corresponding Gauss–Jacobi quadrature weights.

A run that exits with status 0 proves, for every printed value:

- that an enclosure contains a zero of $P_n^{(\alpha,\beta)}$, and which zero it is (index 0 is the largest);
- that the printed node is the zero correctly rounded to the requested number of decimal places (half away from
  zero), including zeros that lie exactly on a rounding midpoint;
- with `-w`, that the printed weight is the Gauss–Jacobi weight correctly rounded to the requested number of
  significant digits;
- that each printed radius bounds the distance between the printed decimal and the exact value.

Candidates come from floating-point and MPFR Newton iteration; acceptance comes from separate a posteriori
certificates in exact integer and outward-rounded arithmetic (an exact dyadic residual bound for the symmetric Jacobi
matrix, Sturm counts or Bruns' bounds for the index, exact decimal-rounding decisions, and, for weights, a product
formula over the certified nodes or an eigenvector bound with a proved spectral gap). When a proof cannot be completed
the program says so: it prints a weaker status and exits with status 1. The method is described in
[docs/certified-jacobi-roots.md](docs/certified-jacobi-roots.md).

## Build

Requirements: a C++20 compiler, CMake 3.20+, GMP and MPFR.

```sh
# Debian/Ubuntu: sudo apt install build-essential cmake libgmp-dev libmpfr-dev
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

On Windows, use a MinGW toolchain with matching GMP and MPFR libraries; see
[docs/verification.md](docs/verification.md) for an explicit command line.

A plain POSIX build also works:
`g++ -O2 -std=c++20 -pthread -o JacobiRoots main.cpp -lmpfr -lgmp`.

## Usage

```
JacobiRoots [-n N] [-a P/Q] [-b P/Q] [-d DIGITS] [-B BITS] [-k INDEX] [-j N] [-q] [-w] [-o FILE]
```

| Option | Meaning |
|---|---|
| `-n` | polynomial order $n\ge2$ (default 100) |
| `-a`, `-b` | $\alpha,\beta>-1$: integer, fraction `P/Q` or finite decimal, taken exactly (default $\alpha=0$, $\beta=\alpha$) |
| `-d` | decimal places for nodes and significant digits for weights (default 100) |
| `-k` | certify only the zero with this index (0 = largest) |
| `-j` | workers for all-roots mode, 1 through 1024 (default hardware concurrency, or 1 if unknown); `-j 1` and `-k` run serially |
| `-w` | also the Gauss–Jacobi weights |
| `-B` | fixed certificate precision in bits (disables the automatic refinements) |
| `-q` | print only the summary line |
| `-o` | also write the values with five extra digits to a file (certified runs only) |

With $\alpha=\beta$ only the positive zeros are printed (their negatives are zeros by symmetry); in all-roots mode
with `-w` and odd $n$ the exact zero 0 and its weight are printed as well.

```
$ JacobiRoots -n 2 -a 0 -b 6 -d 10 -w
root[0] = 0.8666666667  radius <= 3.34e-11
weight[0] = 1.428571429e+01  radius <= 4.29e-09
root[1] = 0.3333333333  radius <= 3.34e-11
weight[1] = 4.000000000e+00  radius <= 4.64e-21
n=2 a=0 b=6 digits=10 bits=71 B=135 roots=2 max_newton_steps=2 max_radius<=3.34e-11 newton=0.00s certificate=0.00s weights=2 max_weight_relradius<=3.01e-10 COMPLETE_ENCLOSURE
```

Exit status: 0 certified; 1 not certified (statuses `DIGITS_NOT_CERTIFIED`, `WEIGHTS_NOT_CERTIFIED`, `NOT_CERTIFIED`,
`STURM_FAILED`, `BRUNS_AND_STURM_FAILED`); 2 invalid arguments, parameters outside the supported range, output error,
out of memory or a `-j` worker that cannot be started or fails. The meaning of each status is documented in the header comment of [main.cpp](main.cpp).

## Verification and reproducibility

- Regression suite: `ctest --test-dir build --output-on-failure` (Python 3.9+; optional python-flint for the Arb
  comparison). See [docs/verification.md](docs/verification.md).
- Independent exact verifier: `python -m tests.verify_adversarial`.
- Native results, independent Arb reference checks of nodes and unnormalized weights, and comparisons with Arb/FLINT,
  as reported in the accompanying article: see [reproducibility/README.md](reproducibility/README.md).

## Related documents

- [docs/certified-jacobi-roots.md](docs/certified-jacobi-roots.md) — the certified method.
- [docs/related-work.md](docs/related-work.md) — comparison with Arb/FLINT, MPSolve and Gil–Segura–Temme.

## Citing

See [CITATION.cff](CITATION.cff).

## License

MIT; see [LICENSE](LICENSE). The program links GMP and MPFR, which are distributed under the GNU LGPL.
