# Supplement S1: do the files support the drafts? (2026-10-17)

**Question.** Both fixed drafts describe Supplement S1 (`reproducibility/formulation_audit/`): reference brackets of width at most 10^-200, an environment of Python 3.14.0, SymPy 1.14.0 and mpmath 1.3.0, and counts of 48, 216 and 432, among others. Do the S1 files actually support these statements?

**Answer.** Yes. The audit, rerun from scratch, reproduces the shipped witness file byte for byte. An independent checker, written without looking at the S1 code, confirms every number. Of 50 atomic S1 statements in the two drafts, 42 are fully supported as written, and none is contradicted. Three needed sharper wording and the S1 README needed four corrections; all are applied (see "Changes").

## 1. Fresh rerun

| Item | Result |
|---|---|
| Interpreter | Python 3.14.0 (tags/v3.14.0:ebf955d, MSC v.1944, AMD64), the build recorded in the witness metadata |
| Libraries | SymPy 1.14.0 and mpmath 1.3.0 (pure-Python backend), as recorded |
| Command | `python -X utf8 -P audit_formulation.py OUTDIR`, run on a copy, with the output in a scratch folder |
| Outcome | exit 0, about 6.5 s, 48 cases, 0 failures |
| Witness file | **byte-identical** to the shipped `formulation_witnesses.json.gz` (SHA-256 `9d8b26ad...9122`), both as gzip and as JSON text; 0 differences in a field-by-field comparison of 7,462 values |
| Replay on the regenerated file | `RESULT: PASS`, 0 stored-data mismatches |

The file has no run-dependent fields: there are no timestamps, and the gzip mtime is 0. It does record the environment, so it is byte-identical only when regenerated in the recorded environment.

**Where 10^-200 comes from.** `audit_formulation.py` sets `EPS = 1/10^200` and uses it in exactly two places:
- SymPy's root isolation, `q.intervals(eps=EPS)`;
- a hard check that every bracket width w satisfies `0 <= w <= EPS` and `w <= 10^-90`.

The standard-library replay reads the bound from the witness metadata, which `SHA256SUMS` pins. It then checks every bracket width against it and against 10^-90, and recomputes the maximum width.

A control run with `EPS = 10^-90` fails exactly as the S1 README describes: 2 selected-weight containments fail, for (1/2,1/2) n = 5, nodes 1 and 3.

## 2. Independent checker

`check_s1_independent.py` (in this folder) uses only the standard library. It was written before its author read the S1 scripts. Usage:

```
python -X utf8 -I check_s1_independent.py ../../../reproducibility/formulation_audit/formulation_witnesses.json.gz
```

All 19 checks pass. The main ones:
- **Grid:** 48 cases, the orders {2,3,5,8} times the 12 listed parameter pairs, with 216 nodes.
- **Monic polynomials:** each P_n, rebuilt from the explicit generalized-binomial sum, equals the stored monic coefficients (48/48).
- **Bracket widths:** every bracket has width at most 10^-200 (216/216). The exact maximum is 9.9991e-201, at (20,0) n=3 k=0. 18 brackets are degenerate, at exact rational zeros.
- **Brackets hold the right zero:** an independent Sturm sequence shows that each bracket holds exactly the k-th largest zero (216/216).
- **Residual intervals:** each reference bracket lies inside [c - rho, c + rho], with c = M/2^256 (216/216). The intervals are disjoint and ordered (48/48). Each stored rho bounds the residual (216/216).
- **Largest rho:** 3.0698e-76, at (-99/100,1/2) n=8 k=0, which matches the drafts' "approximately 3.07e-76".
- **Rounding:** node rounding at 30 decimal places agrees with every stored decision, all decided by the bracket endpoints (216/216).
- **Moments:** they agree with two independent methods, the Beta ratio and the Pearson recurrence (432/432). The moment rule encloses each moment (432/432).
- **Weight containments:** the reference weights lie inside both the product enclosure and the selected-eigenvector enclosure (216 + 216). An independent Christoffel-function enclosure lies inside both as well.
- **Exact examples:** 1/4 rounds to 0.3 and -1/4 to -0.3 at one place. For (0,6) n=2 the zeros are 13/15 and 1/3, the weights 100/7 and 4, and mu0 = 128/7.

The smallest containment margins are about 3.0e-155 (residual intervals), 1.8e-154 (product enclosures) and 1.0e-154 (selected enclosures). Brackets of width at most 10^-200 therefore sit far inside every enclosure tested.

## 3. Claim map (both drafts)

Every S1 statement was split into atomic claims. Each was matched to a code line, a witness field or a README line, and every mismatch was then checked by an adversarial verifier.

| Status | Claims |
|---|---|
| Supported as written | 42, including every count, B = 256, 100 digits, width at most 10^-200, Python 3.14.0 / SymPy 1.14.0 / mpmath 1.3.0, 3.07e-76, "uses neither SymPy nor mpmath", the file names |
| Confirmed imprecise, now reworded | 3 (below) |
| Raised, then judged acceptable as written | 4 |
| Not decidable from the files | 1: the AI-use statement's "formulation-audit ... code preparation" for ChatGPT, which is the authors' declaration |

## Changes

**Drafts** (in `docs/articles/2026-10-17-refined-fixed/`; numbering unchanged, still no en or em dashes):
- **OPM Section 9.3, the n = 2, (0,6) example.** S1 confirms the nodes 13/15 and 1/3 by exact evaluation and Sturm counts, and obtains only the weights by integration. The text now says so and gives mu0 = 128/7.
- **OPM Declarations.** The list of S1 contents now includes the standard-library replay checker, as Sections 9.3 and 9.7 already did.
- **JR Section 8.1.** The cardinal-polynomial integrals are interval enclosures in exact rational arithmetic, not exact values. The text now says that they check both normalized-weight enclosures.

**S1 README** (`reproducibility/formulation_audit/README.md`; the scripts and witnesses are unchanged, so `SHA256SUMS` still verifies):
- **Numbering source.** The README now says its equation and section numbers are those of the companion report, not of "the article".
- **Tested formulas.** (33) is listed as used only to polish the untrusted candidates, not as a tested formula.
- **Selected enclosure width.** The "Why eps = 10^-200" section now states the width correctly: about 2.2e-78, with an upper margin of about 1.0e-154. It also gives the smallest containment margins.
- **Run instructions.** These now pass an output folder, warn that the audit replaces the shipped witness file without one, and note that byte-identity holds in the recorded environment.

The Supplement zip in `docs/articles/2026-10-17-refined-fixed/` was rebuilt with the corrected README. It passes `sha256sum -c SHA256SUMS` and the replay (`RESULT: PASS`).
