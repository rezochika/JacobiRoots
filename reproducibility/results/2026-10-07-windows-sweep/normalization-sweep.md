# Normalization sweep: mu_0 over 105 distinct (alpha, beta)

Generated 2026-10-07T13:22:17+00:00 with `C:\Users\rezoc\CLionProjects\JacobiRoots-5fb6e43\build-release\JacobiRoots.exe` (SHA-256 `8db53f0be6e29100`), python-flint 0.9.0.  Every run is checked by `reproducibility.arb_reference.check_run` (every node and unnormalized weight, the rounding, the radii, and for complete rules the moment sum rule mu_0..mu_4, which pins mu_0).  The branch is derived from the parameters with main.cpp's rule (the program does not print it).  Refused runs of the cases meant to be refused (exit 2: mu_0 beyond 2^(+-2^24)) are counted separately, not as failures; a refusal of any other case, or such a case not refused, is a failure.

**451 runs: 431 passed (431 certified), 20 refused, 0 failed.**  2017 weights and 2017 nodes checked; 393 sum rules verified.

## By normalization branch

| Branch (main.cpp rule) | distinct (alpha, beta) | of them verified | runs (all-roots + -k) | weights checked | sum rules verified | passed | certified | refused | failed | closed form = Arb mu_0 | max program wall (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| closed form R (two integers <= 2^16) | 16 | 16 | 70 (64 + 6) | 318 | 64 | 70 | 70 | 0 | 0 | 16/16 | 0.043 |
| closed form R*pi (two half-integers <= 2^16) | 12 | 12 | 52 (48 + 4) | 228 | 48 | 52 | 52 | 0 | 0 | 12/12 | 0.090 |
| closed form R*sqrt(2) (integer and half-integer <= 2^16) | 8 | 8 | 36 (32 + 4) | 180 | 32 | 36 | 36 | 0 | 0 | 8/8 | 0.103 |
| MPFR lnGamma (alpha or beta not an integer/half-integer) | 55 | 54 | 235 (217 + 18) | 1107 | 213 | 231 | 231 | 4 | 0 | - | 0.414 |
| MPFR lnGamma (integers/half-integers, one above 2^16) | 14 | 11 | 58 (48 + 10) | 184 | 36 | 42 | 42 | 16 | 0 | - | 0.260 |
| **all** | 105 | 101 | 451 (409 + 42) | 2017 | 393 | 431 | 431 | 20 | 0 | - | 0.414 |

## lnGamma path: features

| Feature (lnGamma cases only) | distinct (alpha, beta) | of them verified | runs | weights checked | passed | refused | failed |
|---|---:|---:|---:|---:|---:|---:|---:|
| s + 1 > 0 | 56 | 52 | 237 | 1031 | 217 | 20 | 0 |
| s + 1 = 0 (the (s+1) ln 2 term vanishes, lnGamma(s+2) = lnGamma(1) = 0) | 6 | 6 | 26 | 134 | 26 | 0 | 0 |
| s + 1 < 0 (negative (s+1) ln 2 term, s + 2 in (0, 1)) | 7 | 7 | 30 | 126 | 30 | 0 | 0 |
| a lnGamma argument strictly between the double bounds of x0 (third branch of lngamma_enclose) | 4 | 4 | 20 | 82 | 20 | 0 | 0 |
| a lnGamma argument exactly at a double bound of x0 | 2 | 2 | 8 | 44 | 8 | 0 | 0 |
| alpha or beta within 10^-6 of -1 | 5 | 5 | 22 | 102 | 22 | 0 | 0 |
| max(alpha, beta) >= 1000 | 22 | 18 | 91 | 313 | 71 | 20 | 0 |
| a denominator above 1000 | 25 | 25 | 108 | 518 | 108 | 0 | 0 |
| decimal or non-canonical input text | 29 | 29 | 128 | 620 | 128 | 0 | 0 |
| alpha = beta | 10 | 10 | 44 | 124 | 44 | 0 | 0 |

## Expected refusals (exit 2, "-w: the weights are out of range")

- rf-16777241-0 (alpha = 16777241, beta = 0): 6 of 6 runs refused (n3-d30, n3-d100, n8-d30, n8-d100, n8-d30-k0, n8-d100-k7); estimated log2 mu_0 = 16777218.0, the cap is 2^24 = 16777216
- rf-16777300-0 (alpha = 16777300, beta = 0): 6 of 6 runs refused (n3-d30, n3-d100, n8-d30, n8-d100, n8-d30-k0, n8-d100-k7); estimated log2 mu_0 = 16777277.0, the cap is 2^24 = 16777216
- rf-1e8-0 (alpha = 100000000, beta = 0): 4 of 4 runs refused (n3-d30, n3-d100, n8-d30, n8-d100); estimated log2 mu_0 = 99999974.4, the cap is 2^24 = 16777216
- rf-2e7+1third-1third (alpha = 60000001/3, beta = 1/3): 4 of 4 runs refused (n3-d30, n3-d100, n8-d30, n8-d100); estimated log2 mu_0 = 19999969.2, the cap is 2^24 = 16777216

## Failures

None.

## Cases

| Case | alpha | beta | branch | s+1 | lnGamma regions (alpha+1, beta+1, s+2) | runs | passed | refused | failed | log2 mu_0 (est.) |
|---|---|---|---|---|---|---:|---:|---:|---:|---:|
| cr-legendre | `0` | `(= alpha)` | closed-rational | >0 | - | 6 | 6 | 0 | 0 | 1 |
| cr-1-sym | `1` | `(= alpha)` | closed-rational | >0 | - | 4 | 4 | 0 | 0 | 0.415037 |
| cr-0-1 | `0` | `1` | closed-rational | >0 | - | 4 | 4 | 0 | 0 | 1 |
| cr-3-1 | `3` | `1` | closed-rational | >0 | - | 6 | 6 | 0 | 0 | 0.678072 |
| cr-1-3 | `1` | `3` | closed-rational | >0 | - | 4 | 4 | 0 | 0 | 0.678072 |
| cr-0-6 | `0` | `6` | closed-rational | >0 | - | 4 | 4 | 0 | 0 | 4.19265 |
| cr-2-5 | `2` | `5` | closed-rational | >0 | - | 4 | 4 | 0 | 0 | 0.607683 |
| cr-10-0 | `10` | `0` | closed-rational | >0 | - | 4 | 4 | 0 | 0 | 7.54057 |
| cr-100-7 | `100` | `7` | closed-rational | >0 | - | 4 | 4 | 0 | 0 | 66.6431 |
| cr-1000-sym | `1000` | `(= alpha)` | closed-rational | >0 | - | 4 | 4 | 0 | 0 | -4.15768 |
| cr-decimal-2-3 | `2.0` | `3.` | closed-rational | >0 | - | 4 | 4 | 0 | 0 | 0.0931094 |
| cr-fraction-8over4-0 | `8/4` | `0` | closed-rational | >0 | - | 4 | 4 | 0 | 0 | 1.41504 |
| cr-65536-0 | `65536` | `0` | closed-rational | >0 | - | 6 | 6 | 0 | 0 | 65521 |
| cr-0-65536 | `0` | `65536` | closed-rational | >0 | - | 4 | 4 | 0 | 0 | 65521 |
| cr-65535-65536 | `65535` | `65536` | closed-rational | >0 | - | 4 | 4 | 0 | 0 | -7.17425 |
| cr-65536-sym | `65536` | `(= alpha)` | closed-rational | >0 | - | 4 | 4 | 0 | 0 | -7.17426 |
| cp-cheb-t | `-1/2` | `(= alpha)` | closed-pi | =0 | - | 6 | 6 | 0 | 0 | 1.6515 |
| cp-cheb-u | `1/2` | `(= alpha)` | closed-pi | >0 | - | 4 | 4 | 0 | 0 | 0.651496 |
| cp-cheb-v | `-1/2` | `1/2` | closed-pi | >0 | - | 4 | 4 | 0 | 0 | 1.6515 |
| cp-cheb-w | `1/2` | `-1/2` | closed-pi | >0 | - | 4 | 4 | 0 | 0 | 1.6515 |
| cp-geg-3h | `3/2` | `(= alpha)` | closed-pi | >0 | - | 4 | 4 | 0 | 0 | 0.236459 |
| cp-5h-m1h | `5/2` | `-1/2` | closed-pi | >0 | - | 4 | 4 | 0 | 0 | 2.97342 |
| cp-signed-fraction | `-3/-2` | `-1/2` | closed-pi | >0 | - | 4 | 4 | 0 | 0 | 2.23646 |
| cp-decimal-0.5-7h | `0.5` | `7/2` | closed-pi | >0 | - | 4 | 4 | 0 | 0 | 1.45885 |
| cp-decimal-2.50-1.5 | `2.50` | `1.5` | closed-pi | >0 | - | 4 | 4 | 0 | 0 | 0.236459 |
| cp-199h-201h | `199/2` | `201/2` | closed-pi | >0 | - | 4 | 4 | 0 | 0 | -2.49798 |
| cp-131071h-sym | `131071/2` | `(= alpha)` | closed-pi | >0 | - | 6 | 6 | 0 | 0 | -7.17425 |
| cp-131071h-m1h | `131071/2` | `-1/2` | closed-pi | >0 | - | 4 | 4 | 0 | 0 | 65528.8 |
| cs-m1h-0 | `-1/2` | `0` | closed-sqrt2 | >0 | - | 6 | 6 | 0 | 0 | 1.5 |
| cs-0-m1h | `0` | `-1/2` | closed-sqrt2 | >0 | - | 4 | 4 | 0 | 0 | 1.5 |
| cs-1h-3 | `1/2` | `3` | closed-sqrt2 | >0 | - | 4 | 4 | 0 | 0 | 1.20079 |
| cs-7-m1h | `7` | `-1/2` | closed-sqrt2 | >0 | - | 4 | 4 | 0 | 0 | 6.84828 |
| cs-decimal-1.5-4 | `1.5` | `4` | closed-sqrt2 | >0 | - | 4 | 4 | 0 | 0 | 0.625883 |
| cs-65536-1h | `65536` | `1/2` | closed-sqrt2 | >0 | - | 6 | 6 | 0 | 0 | 65513.3 |
| cs-131071h-65536 | `131071/2` | `65536` | closed-sqrt2 | >0 | - | 4 | 4 | 0 | 0 | -7.17426 |
| cs-m1h-65535 | `-1/2` | `65535` | closed-sqrt2 | >0 | - | 4 | 4 | 0 | 0 | 65528.3 |
| lr-1third-m1q | `1/3` | `-1/4` | lngamma-rational | >0 | dec, dec, inc | 6 | 6 | 0 | 0 | 1.1593 |
| lr-1third-sym | `1/3` | `(= alpha)` | lngamma-rational | >0 | dec, dec, inc | 4 | 4 | 0 | 0 | 0.750708 |
| lr-m1q-1third | `-1/4` | `1/3` | lngamma-rational | >0 | dec, dec, inc | 4 | 4 | 0 | 0 | 1.1593 |
| lr-2thirds-1sev | `2/3` | `1/7` | lngamma-rational | >0 | inc, dec, inc | 4 | 4 | 0 | 0 | 0.808606 |
| lr-7tenths-m1h | `7/10` | `-1/2` | lngamma-rational | >0 | inc, dec, inc | 4 | 4 | 0 | 0 | 1.74766 |
| lr-1third-2 | `1/3` | `2` | lngamma-rational | >0 | dec, inc, inc | 4 | 4 | 0 | 0 | 0.958938 |
| lr-m1third-0 | `-1/3` | `0` | lngamma-rational | >0 | dec, dec, inc | 4 | 4 | 0 | 0 | 1.25163 |
| lr-decimal-0.7-0.25 | `0.7` | `0.25` | lngamma-rational | >0 | inc, dec, inc | 4 | 4 | 0 | 0 | 0.73585 |
| lr-decimal-m0.25-3.75 | `-0.25` | `3.75` | lngamma-rational | >0 | dec, inc, inc | 4 | 4 | 0 | 0 | 3.13527 |
| lr-1thousandth-sym | `1/1000` | `(= alpha)` | lngamma-rational | >0 | dec, dec, inc | 4 | 4 | 0 | 0 | 0.999115 |
| lr-5q-9q | `5/4` | `9/4` | lngamma-rational | >0 | inc, inc, inc | 4 | 4 | 0 | 0 | 0.32031 |
| lr-decimal-0.1-0.2 | `0.1` | `0.2` | lngamma-rational | >0 | dec, dec, inc | 4 | 4 | 0 | 0 | 0.882432 |
| lr-50-1sev | `50` | `1/7` | lngamma-rational | >0 | inc, dec, inc | 4 | 4 | 0 | 0 | 44.5615 |
| lr-65536+1third-0 | `196609/3` | `0` | lngamma-rational | >0 | inc, dec, inc | 4 | 4 | 0 | 0 | 65521.3 |
| lh-12345o6789-m99999o100000 | `12345/6789` | `-99999/100000` | lngamma-rational | >0 | inc, dec, inc | 6 | 6 | 0 | 0 | 18.428 |
| lh-m99999o100000-sym | `-99999/100000` | `(= alpha)` | lngamma-rational | <0 | dec, dec, dec | 4 | 4 | 0 | 0 | 16.6097 |
| lh-123456789o987654321-3sev | `123456789/987654321` | `3/7` | lngamma-rational | >0 | dec, dec, inc | 4 | 4 | 0 | 0 | 0.826417 |
| lh-near-integer | `1000000000000000000001/1000000000000000000000` | `0` | lngamma-rational | >0 | inc, dec, inc | 4 | 4 | 0 | 0 | 1 |
| lh-near-half | `50000000000000000001/100000000000000000000` | `-1/2` | lngamma-rational | >0 | inc, dec, inc | 4 | 4 | 0 | 0 | 1.6515 |
| lh-near-half-sym | `-49999999999999999999/100000000000000000000` | `(= alpha)` | lngamma-rational | >0 | dec, dec, dec | 4 | 4 | 0 | 0 | 1.6515 |
| lh-pi-e | `314159265358979/100000000000000` | `271828182845905/100000000000000` | lngamma-rational | >0 | inc, inc, inc | 4 | 4 | 0 | 0 | -0.097014 |
| lh-decimal-long | `0.12345678901234567890123456789` | `-0.987654321` | lngamma-rational | >0 | dec, dec, dec | 4 | 4 | 0 | 0 | 6.47236 |
| ab-65537-0 | `65537` | `0` | lngamma-large | >0 | inc, dec, inc | 6 | 6 | 0 | 0 | 65522 |
| ab-0-65537 | `0` | `65537` | lngamma-large | >0 | dec, inc, inc | 4 | 4 | 0 | 0 | 65522 |
| ab-65537-sym | `65537` | `(= alpha)` | lngamma-large | >0 | inc, inc, inc | 4 | 4 | 0 | 0 | -7.17427 |
| ab-131073h-sym | `131073/2` | `(= alpha)` | lngamma-large | >0 | inc, inc, inc | 6 | 6 | 0 | 0 | -7.17427 |
| ab-131073h-m1h | `131073/2` | `-1/2` | lngamma-large | >0 | inc, dec, inc | 4 | 4 | 0 | 0 | 65529.8 |
| ab-65536-65537 | `65536` | `65537` | lngamma-large | >0 | inc, inc, inc | 4 | 4 | 0 | 0 | -7.17426 |
| ab-decimal-65536.5-0 | `65536.5` | `0` | lngamma-large | >0 | inc, dec, inc | 4 | 4 | 0 | 0 | 65521.5 |
| ab-100000-1h | `100000` | `1/2` | lngamma-large | >0 | inc, inc, inc | 4 | 4 | 0 | 0 | 99976.4 |
| ab-1000000-3 | `1000000` | `3` | lngamma-large | >0 | inc, inc, inc | 4 | 4 | 0 | 0 | 999927 |
| sz-m1third-m2thirds | `-1/3` | `-2/3` | lngamma-rational | =0 | dec, dec, dec | 6 | 6 | 0 | 0 | 1.85901 |
| sz-decimal-m0.25-m0.75 | `-0.25` | `-0.75` | lngamma-rational | =0 | dec, dec, dec | 4 | 4 | 0 | 0 | 2.1515 |
| sz-m1sev-m6sev | `-1/7` | `-6/7` | lngamma-rational | =0 | dec, dec, dec | 4 | 4 | 0 | 0 | 2.85612 |
| sz-decimal-m0.3-m0.7 | `-0.3` | `-0.7` | lngamma-rational | =0 | dec, dec, dec | 4 | 4 | 0 | 0 | 1.95725 |
| sz-decimal-m0.4-m0.6 | `-0.4` | `-0.6` | lngamma-rational | =0 | dec, dec, dec | 4 | 4 | 0 | 0 | 1.72389 |
| sz-m99999o100000-m1o100000 | `-99999/100000` | `-1/100000` | lngamma-rational | =0 | dec, dec, dec | 4 | 4 | 0 | 0 | 16.6096 |
| sn-m0.6-sym | `-0.6` | `(= alpha)` | lngamma-rational | <0 | dec, dec, dec | 6 | 6 | 0 | 0 | 1.87935 |
| sn-m0.9-m0.2 | `-0.9` | `-0.2` | lngamma-rational | <0 | dec, dec, dec | 4 | 4 | 0 | 0 | 3.27359 |
| sn-m0.999999-sym | `-0.999999` | `(= alpha)` | lngamma-rational | <0 | dec, dec, dec | 4 | 4 | 0 | 0 | 19.9316 |
| sn-m0.75-m0.3 | `-0.75` | `-0.3` | lngamma-rational | <0 | dec, dec, dec | 4 | 4 | 0 | 0 | 2.1399 |
| sn-m1h-m2thirds | `-1/2` | `-2/3` | lngamma-rational | <0 | dec, dec, dec | 4 | 4 | 0 | 0 | 1.90597 |
| st-neg | `-1/3` | `-0.666667` | lngamma-rational | <0 | dec, dec, dec | 4 | 4 | 0 | 0 | 1.85902 |
| st-pos | `-1/3` | `-0.666666` | lngamma-rational | >0 | dec, dec, dec | 4 | 4 | 0 | 0 | 1.85901 |
| st-pos-decimal | `-0.5` | `-0.4999999` | lngamma-rational | >0 | dec, dec, dec | 4 | 4 | 0 | 0 | 1.6515 |
| nm-m0.999999-0 | `-0.999999` | `0` | lngamma-rational | >0 | dec, dec, dec | 6 | 6 | 0 | 0 | 19.9316 |
| nm-5h-m0.999999 | `5/2` | `-0.999999` | lngamma-rational | >0 | inc, dec, inc | 4 | 4 | 0 | 0 | 22.4316 |
| nm-m1+1e-9-1third | `-999999999/1000000000` | `1/3` | lngamma-rational | >0 | dec, dec, dec | 4 | 4 | 0 | 0 | 30.2307 |
| nm-m1+1e-30-0 | `-0.999999999999999999999999999999` | `0` | lngamma-rational | >0 | dec, dec, dec | 4 | 4 | 0 | 0 | 99.6578 |
| lg-decimal-1000.3-0 | `1000.3` | `0` | lngamma-rational | >0 | inc, dec, inc | 6 | 6 | 0 | 0 | 991.332 |
| lg-1e4+1third-sym | `30001/3` | `(= alpha)` | lngamma-rational | >0 | inc, inc, inc | 4 | 4 | 0 | 0 | -5.81819 |
| lg-1e4+1third-1sev | `30001/3` | `1/7` | lngamma-rational | >0 | inc, dec, inc | 4 | 4 | 0 | 0 | 9986.19 |
| lg-1e6+1third-1sev | `3000001/3` | `1/7` | lngamma-rational | >0 | inc, dec, inc | 6 | 6 | 0 | 0 | 999979 |
| lg-decimal-100000.25-m0.5 | `100000.25` | `-0.5` | lngamma-rational | >0 | inc, dec, inc | 4 | 4 | 0 | 0 | 99993.3 |
| lg-1e7+1third-0 | `30000001/3` | `0` | lngamma-rational | >0 | inc, dec, inc | 1 | 1 | 0 | 0 | 9.99998e+06 |
| lg-16777200-0-cap | `16777200` | `0` | lngamma-large | >0 | inc, dec, inc | 1 | 1 | 0 | 0 | 1.67772e+07 |
| lg-16777237-0-cap | `16777237` | `0` | lngamma-large | >0 | inc, dec, inc | 1 | 1 | 0 | 0 | 1.67772e+07 |
| rf-16777241-0 | `16777241` | `0` | lngamma-large | >0 | inc, dec, inc | 6 | 0 | 6 | 0 | 1.67772e+07 |
| rf-16777300-0 | `16777300` | `0` | lngamma-large | >0 | inc, dec, inc | 6 | 0 | 6 | 0 | 1.67773e+07 |
| rf-1e8-0 | `100000000` | `0` | lngamma-large | >0 | inc, dec, inc | 4 | 0 | 4 | 0 | 1e+08 |
| rf-2e7+1third-1third | `60000001/3` | `1/3` | lngamma-rational | >0 | inc, dec, inc | 4 | 0 | 4 | 0 | 2e+07 |
| x0-straddle-alpha | `0.4616321449683625` | `0` | lngamma-rational | >0 | x0, dec, inc | 6 | 6 | 0 | 0 | 0.914052 |
| x0-straddle-beta | `3` | `0.4616321449683625` | lngamma-rational | >0 | inc, x0, inc | 4 | 4 | 0 | 0 | 1.25038 |
| x0-straddle-s2 | `-0.25` | `-0.2883678550316375` | lngamma-rational | >0 | dec, dec, x0 | 6 | 6 | 0 | 0 | 1.28632 |
| x0-straddle-sym | `0.4616321449683625` | `(= alpha)` | lngamma-rational | >0 | x0, x0, inc | 4 | 4 | 0 | 0 | 0.673192 |
| x0-at-lower-bound | `1039503178030879/2251799813685248` | `0` | lngamma-rational | >0 | dec, dec, inc | 4 | 4 | 0 | 0 | 0.914052 |
| x0-at-upper-bound | `1039503178030881/2251799813685248` | `0` | lngamma-rational | >0 | inc, dec, inc | 4 | 4 | 0 | 0 | 0.914052 |
| x0-below | `0.461632144968362` | `0` | lngamma-rational | >0 | dec, dec, inc | 4 | 4 | 0 | 0 | 0.914052 |
| x0-above | `0.461632144968363` | `0` | lngamma-rational | >0 | inc, dec, inc | 4 | 4 | 0 | 0 | 0.914052 |
