# Audit of the two JacobiRoots draft articles

*2026-10-16. The two drafts are compared with the JacobiRoots repository (code, method documents and saved evidence) and their mathematics is checked independently.*

| | Document | Built | Pages |
|---|---|---|---|
| **v5** | *Orthogonal-Polynomial Methods for Boundary-Value Problems and Secular Equations*, Version 5 | PDF 2026-10-07 17:05 UTC | 34 |
| **designed** | *JacobiRoots: Certified Gauss–Jacobi Nodes and Weights for Rational Parameters* (ACM TOMS style) | PDF 2026-10-07 21:36 UTC | 29 |
| **repository** | `master` = tag v1.0.2 (`16e13b0`). `main.cpp`, `CMakeLists.txt` and `tests/` are byte-identical to the pinned commit `5fb6e43` that both drafts describe | | |

The full per-finding record, with the evidence and the verifier's reasoning for each item, is in
[2026-10-16-draft-articles-audit-findings.md](2026-10-16-draft-articles-audit-findings.md) (machine-readable:
[…-findings.json](2026-10-16-draft-articles-audit-findings.json)).

## Verdict

**The algorithm the drafts describe is the algorithm in `main.cpp`.** Every formula, constant, threshold, precision schedule, status and exit code in v5 §5 and designed §2–7 was compared with the code. Most were also tested, either by running the program or by exact recomputation. Neither draft contains a mathematical error, and neither makes a certification claim that the program does not deliver. The mathematics in v5 that is not implemented in the program also checks out symbolically: §2–4 (Legendre–Galerkin and the endpoint repair), §6–8 (the pencil, Theorem 9, Graeffe) and Appendix A. An independent rerun of the §9.1 Poisson experiment reproduces Table 2 to the printed digits.

What must change before submission is **provenance and packaging, not mathematics**:

1. The repository cited as the source of the code and data is **private**: anonymous access returns HTTP 404.
2. The designed draft and the release tagged for it (v1.0.2, "Release for the ACM TOMS article") **disagree about Table 8 and about which tag reproduces the article**.
3. The two manuscripts **publish the same algorithm and the same evidence**, and the designed draft describes v5 as if it did not.
4. A few evidence statements are **worded more strongly than the data supports**: 39,726 "correct-rounding decisions", 33,505 bits, and the missing Supplement S1.

| | Count |
|---|---|
| Audit areas (each followed by an adversarial verifier) | 15 + 6 follow-ups requested by a completeness critic (43 agents) |
| Raw findings → refuted by verifiers | 185 → 7 |
| Kept: critical / major / minor / editorial | **0 / 10 / 92 / 76**. The 10 "major" items are 3 distinct issues, each reported by several areas |
| Items explicitly verified consistent | 384 |

## 1. Fix before submission

### 1.1 The cited code and data are not publicly reachable

*Found during synthesis; not part of the agents' findings.* Both drafts send readers to `https://github.com/rezochika/JacobiRoots/tree/v1.0.1`: v5 ref [3] and its Data and code availability statement, designed §12 and ref [7]. `gh repo view` reports the repository as **PRIVATE**, and an anonymous request returns **404**. Tags v1.0.0–v1.0.2 are pushed. Referees who follow the availability statements cannot reach anything.

**Fix:** make the repository public, or deposit a release archive with a DOI (for example on Zenodo) and cite that. If neither is possible, arrange reviewer access and say so in both availability statements.

### 1.2 Designed Table 8 contradicts the v1.0.2 "Release for the ACM TOMS article" (route S)

- **The paper:** Table 8 has only L and G rows. §10.3 says *"a completed controlled rerun is not supplied with this manuscript. No quantitative route-S speed ranking is consequently asserted here."* §11 keeps route S *"outside the quantitative conclusions"*.
- **The repository:** commit `6b0b19d` (22:33 UTC, 57 minutes after the PDF was built) adds `reproducibility/results/2026-10-07-windows-compare-single-quiet/` (generated 22:06 UTC). `reproducibility/README.md:89` calls this directory *"the route S rows of the article's Table 8"*, and the v1.0.2 tag message says *"route S re-measured on the idle machine"*.
  - HEAD's `paper_tables compare` turns it into 8 S rows, and all 8 cross-checks pass.
  - Under the primary boundary (J_b vs A_i), JacobiRoots is faster by **2.2, 2.4, 2.2, 2.6, 2.5 and 3.7×** for n = 10⁴…10⁷ at d ≤ 100. Route S is faster by **5.3×** at n = 100, d = 1000 and by **161×** at n = 50, d = 10⁴ (110× on whole processes; at d = 1000 the whole-process ranking reverses).
  - The rerun used a 10 % load gate and an 11.9 ms trivial-run baseline. The draft states 15 % and 12.6 ms for all rows.

The draft was accurate when it was built. Now the release claims Table 8 content that no draft contains.

**Fix (choose one):**
- (a) Add the eight S rows to Table 8, each with its own baseline, gate and idle-start protocol, and rewrite §10.3, §11 and the abstract.
- (b) Reword the v1.0.2 README so it does not claim S rows in the article's Table 8.

**v5:** the S\* rows in Table 6 come from the loaded run `-compare-single`, which the repository now marks *superseded*. For identical commands they are 8–44 % slower than v5's own Table 5 and up to 37 % slower than the idle rerun. v5 labels them exploratory and is consistent with v1.0.1, but it is out of date relative to v1.0.2. v5 also uses a different primary timing boundary from the designed draft for the same measurements: JacobiRoots process time against the alternative's compute time.

### 1.3 The designed draft pins v1.0.1, and v1.0.1 cannot reproduce it

Designed §7 and §12 and ref [7] identify the evidence records and the reproduction scripts by tag v1.0.1 (`7522b27`). Three things about v1.0.1 contradict that:

- **The table formatter.** v1.0.1's `paper_tables.py` prints `jr_wall / alt_compute / alt_wall`. Run on the byte-identical compare JSON, it reproduces **v5 Table 6, not designed Table 8**. Table 8's J_b/A_i columns and its "s.d." markers come from `delivery()`, which was added in `c999741` and exists only in v1.0.2.
- **The README.** v1.0.1's `reproducibility/README.md` names v5 as *"the accompanying article"*, together with v5's "Tables 5 and 6".
- **The test log.** The Windows log of the 139 tool tests exists only from `c999741` onward (v1.0.2).

**Fix:** cite v1.0.2 (`16e13b0`) or a later tag in designed §7, §12 and [7]. v5 is consistent with v1.0.1, which it cites.

### 1.4 The two manuscripts overlap without disclosure, and designed [30] misdescribes v5

- **What designed says:** §1.2 states that the boundary-value and pencil material is *"documented separately [30]"*. Ref [30] describes v5 as an *"Author-supplied manuscript on boundary correction, Galerkin pencils and predecessor symmetric-root experiments."*
- **What v5 actually contains:** v5 §5 is the same certified general-Jacobi algorithm, with the same coefficients, residual bound, index tests, rounding and both weight paths.
  - v5 Table 5 has the same numeric cells as designed Table 5; only layout and designed's missing check column differ.
  - Both drafts report the same 40 runs, the same 20,383 / 19,368 checked lines, the same 105 / 101 / 4 sweep and the same L/G comparisons.
- **Citations:** v5 does not cite the designed article. The v1.0.1 README names v5 as the article for this evidence.

Editors treat undisclosed overlap between two submissions as a substantive problem.

**Fix (choose one):**
- Reduce v5 §5 and §9.3–9.5 to a summary that cites the TOMS paper.
- Disclose the overlap in both manuscripts and in the cover letters.

Either way, describe [30] accurately.

### 1.5 Supplement S1 is missing (v5)

Several parts of v5 rest on "Supplement S1":
- the abstract's *"An independent small-order reimplementation checks the certificate formulas"*;
- §9.3 and Table 4 (48 / 216 / 432 checks, Python 3.13.5, SymPy 1.14.0);
- the audit of the selected-weight enclosures (58);
- the Data availability statement.

S1 is not in any commit, tag or branch, and the audit did not find it on this machine. The v5 declarations still say *"Author completion required"*.

**Fix:** attach S1 (and preferably add it to the repository), or drop the claims that depend on it. The designed draft does not use S1.

### 1.6 Evidence statements stronger than the data

- **The 39,726 rounding decisions** (both drafts):
  - **What the drafts say:** v5 p.26 has *"39,726 correct-rounding decisions … No check failed"*; designed p.20 has *"39,726 rounding decisions … No checked claim failed."*
  - **What the data shows:** 15 of these decisions concern weights in `fail-digits-B70`, a `DIGITS_NOT_CERTIFIED` run, and those weights carry no rounding claim. Its stderr names `weight[0..4]` and then `... and 15 more`, so none of its 20 weights claims a rounding. Even so, `reproducibility/arb_reference.py:989–1008` counts the 15 unnamed weights as "tail" decisions, and five of them (weights 5, 6, 7, 10, 19) are **not** correctly rounded. I confirmed this from the saved stderr and the JSON.
  - **Why it matters:** the run's status is honest, but the statistic is mislabelled.
  - **Fix:** report **39,711** decisions on claimed decimals, all of them confirmed. v5 should also say that 14 of the 39,751 radius containments only prove that the interval holds *some* zero.
- **33,505 bits** (v5 p.26): v5 attributes the checker's maximum precision of 33,505 bits to the 526 Arb Gauss–Legendre comparisons. Those comparisons used at most **432 bits**. The 33,505-bit figure comes from a non-Legendre case.

## 2. Should fix: substantive minor issues

### Description differs from the code

- **Complete-rule weight ladder** (designed §6.5, Table 3): *"three ladder rounds adding 64, 128 and 256 bits"* is exact only in `-k` mode, where the increments are cumulative (`main.cpp:1536`). For complete rules, round r tightens the accuracy margin by 64·2^r bits, raises each node by its *measured deficit* rounded up to a multiple of 64 bits, and evaluates the products at p_w + 64·2^r (`main.cpp:1487–1511`). The endpoint-bound branch of the tier raise is not described either. `docs/certified-jacobi-roots.md:332` and the `main.cpp` header comment repeat the same simplification.
- **Exit code 2 and statuses** (designed Table 1, §1):
  - Table 1 maps "output error" to *no status, exit 2*. A late `-o` or stdout write error instead prints the normal status, even `COMPLETE_ENCLOSURE`, and then exits 2 (`main.cpp:1604–1617, 1678`; reproduced). §7.3 admits this.
  - §1 also says every unsuccessful run reports a status, but refusals exit 2 with no status.
- **Undecided weights** (v5 §5.10): the stdout line is only `weight[k] = undecided`. The reason appears on stderr, and only for the first five such weights. A wide-but-enclosed weight line looks identical to a certified one, so only the status and stderr tell them apart.
- **max_weight_relradius** (designed §6.4): the text omits that the field is `inf` (with `weights=0`) when the indices are unproved. Table 5 prints "–" where the program prints `inf`.
- **Algorithm 4 order** (v5): Algorithm 4 encloses μ₀ and K after completeness. The code, and v5's own §5.7, do this before any node is computed, and the code also refuses an out-of-range K′.
- **Lower bound in §5.8** (v5): *"Disjointness makes the lower bound positive"* holds for exact radii. The code uses radii rounded upward to 64 bits, re-checks the bound and declines the weight if it is not positive. Say so.
- **Gap from ordinary index counts** (designed §6.3, after Lemma 6.4): the text says ordinary index success gives no proved gap. Under Lemma 6.4 those counts do prove δ ≥ 2ρ; the release simply does not use that gap, and with such a small gap bound (35) could never decide a digit anyway. Reword.
- **Third log-gamma branch** (v5 §5.7): v5 says this branch is the one *"whose argument interval contains x₀"*. The code selects it by comparison with two binary64 constants.

### Parameters a reader needs in order to reimplement

- **Cluster allowance χ:** never given as a formula, although designed calls Table 3 *"the precise schedule"*.
- **Λ in designed Table 3:** undefined. The caption says Λ bounds the log-term magnitudes, but in the code Λ is a bit length, and 2^Λ is the bound.
- **v5's missing definitions:**
  - P, the count precision, is never defined. The code uses P = max(e_ρ, 0) + 64 + 4·bitlen(n).
  - B is used before it is defined.
  - The gap-search parameters are omitted: seeds ≥ 64ρ, a floor of 4ρ, at most four halvings, counts at P/2P/4P.
  - The precision and rounding of recurrence (38) are not given.
  - The 2^(−B−1) resolution floor is not mentioned, although it explains the natural failure at α = 10⁴⁰⁰.
- **Not stated in either draft:**
  - the Bruns gap formula used for Legendre selected weights;
  - B for the weight-driven recertifications;
  - the exact gate of the exact tie fallback (n·per ≤ 2²⁴). "About 2²⁴ bits" cannot be reproduced, and the largest exact tie that fits on a command line reaches only about 3.9 % of the gate.

### Scope and limitations

- **Weights for "all rational α, β > −1":** both abstracts and the designed title claim this without qualification. With `-w`, μ₀ (and K′ in all-roots mode) must lie within 2^(±2²⁴), or the run exits 2. For example, `-n 10 -a 20000000 -b 0 -w` is refused while the same command without `-w` certifies (confirmed on the scratch build). For β = 0 the refusal starts near α ≈ 1.68·10⁷. The bodies state the cap, but neither gives a threshold in parameter terms, and neither says that the refusal happens only with `-w`.
- **Unnamed natural failure regimes:** the limitations sections do not name reproducible natural failures.
  - β within about 10^(−d) of −1 gives `DIGITS_NOT_CERTIFIED` for the extreme node. The allowance χ deliberately excludes b₁ (`main.cpp:211–214`). Example: `-n 10 -a 0 -b -(10^300-1)/10^300 -d 200`.
  - Clustered zeros at low d give `NOT_CERTIFIED` or `STURM_FAILED`.
  - Designed §4.4 also drops v5's correct restriction of the allowance to k ≥ 2, n ≥ 3.
- **Degree limit** (designed Table 2): the limit is given as n ≤ ⌊LONG_MAX/4⌋ with no values. That is 536,870,911 on Windows (LLP64) and about 2.3·10¹⁸ on Linux. On LP64 builds, n between about 1.15·10¹⁸ and that limit ends in an uncaught `std::length_error` (an abort) rather than exit 2, because `main()` catches only `std::bad_alloc` (`main.cpp:1688`). This was established by static analysis; the Windows build cannot reach that range.

### Comparisons and citations

- **Legendre speed claim** (designed abstract): *"Arb's dedicated routine is faster for Legendre parameters"* is unqualified. Under the draft's own whole-process columns, JacobiRoots is faster in 2 of the 8 Legendre cases (3.3× at n = 100; 1.9× at n = 10⁴, k = 2500). §10.3 states this correctly.
- **Load control of L/G rows:** these rows are presented as controlled, but their recorded load during the runs reached 43.6 % (81 % in one 15 ms case). Only the S rows are flagged.
- **Route G citation** (v5 Table 1 and §9.5): route G is attributed to Kobel–Rouillier–Sagraloff (ANewDsc) [26]. FLINT 3.6.0's `arb_fmpz_poly_real_roots` actually calls Delecroix's VCA/Descartes isolation, according to the FLINT source fetched by the agent.
- **MPSolve:** its inclusion discs are called "certified" without the caveats recorded in `docs/related-work.md`.
- **Route-G exact tie:** the claim ([1/4, 1/4] at 2,176 bits) rests on a code comment. The test accepts either outcome, and no result is archived.
- **Versions in v5:** v5 never names the FLINT, python-flint or Python versions, although it says the comparison is *"confined to the named release versions"*. The repository README records python-flint 0.9.0, FLINT 3.6.0 and Python 3.14.0.
- **Designed citations:** Brzeziński's first name is wrong in [4]. Schneider is cited for the integer-sum case, which needs Lindemann (transcendence of π).
- **v5 citations:**
  - The "v3" report that supplies the retained data has no bibliography entry, and there is no archived source for the §6–8 computations or for Tables 3 and 7.
  - v5 says the full commit hash is given in ref [3], but [3] gives only the tag URL.
  - v5 says no license is asserted, but MIT has applied since `f9aa184` (in v1.0.2, not in v1.0.1).

### Evidence wording

- **Linux skips:** the "three Windows-only skips" on Linux are tests that need the pinned executable, not Windows-only tests.
- **"Seven with a negative sum"** (v5): 25 sweep pairs have α + β < 0; the seven have α + β + 1 < 0.
- **DNC/WNC claims:** these runs are said to keep *"only their weaker inclusion claims"*, but they also keep index claims and node-rounding claims.
- **Build provenance:** GCC 15.2.0 `-O3` with static GMP 6.3.0 / MPFR 4.2.2 appears only in README prose, not in any evidence record. The checker version that produced the Windows totals is not recorded either.

## 3. Repository issues found along the way (not in the drafts)

- **Huge n on LP64:** `main.cpp:1688` catches only `std::bad_alloc`, which causes the abort described in §2.
- **Mixed C runtimes:** `weight[k] = undecided` is written with `printf`, while every other line uses `mpfr_printf`. When MPFR is a DLL on a different C runtime, lines can appear out of order and a stdout write failure can go undetected (exit 0). The audit's own scratch build is such a configuration (MinGW + Anaconda MPFR). The static release build is not affected, but the plain `g++ … -lmpfr -lgmp` build recommended in designed §7.3 can produce this setup.
- **Usage text:** `README.md` and the usage line show `-n` as mandatory; it defaults to 100.
- **Header comment:** `main.cpp:7–9` says the start-value search always converges to root l. Both drafts correctly say it guarantees nothing.
- **Stale method documents:**
  - `docs/verification.md` lists only the pre-weights snapshot of 2026-10-06 (41 tests, a different executable hash).
  - `docs/certified-jacobi-roots.md` links `main.cpp` at the pre-weights commit `6d76823` and gives older timing and memory figures. It says the `-k` weight precision is "raised once", but there is a 64/128/256 ladder. It omits the narrow near-zero-cluster failure that designed Remark 5.2 analyses.
- **`reproducibility/README.md`:**
  - Control characters stand in place of `\alpha` and `\beta` (lines 23, 84 and 86, in both tags).
  - It says *"Tables 5 and 8 (LaTeX files table5.tex, table6.tex)"*.
  - At v1.0.1 it overstates the checker's independence.
- **Checkers:**
  - Because of the `... and K more` tail allowance, a wrong *claimed* decimal in an unnamed tail line could pass. The saved evidence is unaffected.
  - The exact adversarial verifier checks the values of only 168 of its 336 weights.
- **`docs/related-work.md`:** it reports an older, separate measurement campaign whose ratios differ from the article tables, and its note that only a summary of Storck (1993) could be checked is stale.

## 4. Editorial (selection; 76 items in the appendix)

- **v5:**
  - The Table 6 caption lost its `S*` marker: the Markdown asterisk became emphasis and half the caption is italic.
  - Layout: large white space (pp. 2, 3, 21, 23), a Table 5 continuation without a caption, rotated running heads on landscape pages, underfull lines.
  - Notation clashes: β is both the Jacobi parameter and the §4.3 endpoint exponent; "a" is both the equal parameter and the diagonal entries a_k in (31); m, ρ, η and L are reused; isqrt is undefined.
  - References: Parlett [37] has a garbled publisher, and [3], [5], [17], [25], [33], [42], [45] and [46] have formatting defects.
- **designed:**
  - The §2.1–2.2 listing shows one space before `radius`; the program prints two, and the summary line is omitted.
  - Table 7 floats above the §10 heading.
  - In Storck [27] the issue number renders as a volume.
  - "Revaz" vs "Rezo Chikashua" ([31]).
  - Several entries depart from the ACM reference format.
  - Table 5 prints "33†" where the text says 33.0 s.
  - Algorithm 1 uses T in step 2 before step 3 determines it.
  - g, D, f, e, N and L are overloaded, and D_t in (28) clashes with D.
  - There are no affiliations, declarations or license statement, and the AI-use disclosure differs from v5's.
- **Both:**
  - Number formatting is inconsistent.
  - Several floats and numbered results are never referenced.
  - Moment checks are counted in different units (87 inclusions vs 393 runs).
  - "Mostly n ∈ {3, 8} and d ∈ {30, 100}" should be "all"; every sweep run uses these values.
  - "10⁴-digit cases" should be singular; only one run requests 10⁴ digits.

## 5. What was verified correct

- **Interface:**
  - The coefficient formulas v5 (30)–(33) and designed (4)–(8), (11), (12) were checked symbolically against the monic Jacobi recurrence, and the integer numerator/denominator construction in `Coeffs` was checked line by line.
  - The removable cases s = 0 and s = −1, decimal input, and parameters near −1 and at α = 1000 were run against mpmath.
  - All range limits, defaults, the eight statuses with their precedence and exit codes, and symmetric mode match. Both worked examples (designed §2.2 and the README) reproduce digit for digit.
- **Candidates:** the shift and scale, the Gershgorin interval, pivot recurrence (34), the 10⁻¹³ tolerance, cosine start (35), the target T, the 64 + χ start with doubling, the 40-step cap, the stopping rules, the Chebyshev closed forms (only α = β = ±½) and every row of Table 3 match the code. A Python replica of χ and T predicted `bits=` exactly for 21 inputs.
- **Residual certificate:**
  - An instrumented copy of the code was compared with an independent Fraction-based re-derivation over about 400 certificates (n ≤ 60). Every M, V₀, row interval, S_r, S_v and ρ matched exactly, and an exact zero always lay within ρ (largest dist/ρ = 0.997).
  - Lemma 4 / Lemma 5.1 are correct.
- **Indexing:**
  - Prop. 5 / 5.3, Prop. 5.4 and Lemma 6.4 are correct, including the strict and non-strict hypotheses. The pivot convention showed no mismatch in 1200 exact checks. Bruns (45) held for every Legendre zero tested, up to n = 2000.
  - In 143 runs, every proven index matched the independently computed zero.
- **Rounding:**
  - R_d, the midpoint test, the counts at P/2P/4P/8P and the exact recurrence with zero detection match the code. Example (47) was confirmed algebraically and on the program.
  - 492 constructed exact midpoint ties (d = 1, 2, 5; both signs; all-roots and `-k`) were all rounded correctly with valid radii.
- **Normalization:**
  - The μ₀ formula, the closed-form domain (≤ 2¹⁶) and its factor rule (1 / π / √2) are correct.
  - The lnΓ enclosure is valid: monotone on each side of x₀ = 1.461632144968363, and on [1, 2] it uses convexity together with |ψ| ≤ γ < 0.58.
  - The 2¹⁶ / 2¹⁶ + 1 boundaries and the refusals were exercised on the program.
- **Product weights:** (51)/(30), (52), the K′ = 4ⁿ⁻¹K scaling and the endpoint bounds (54)/(31) were verified at 80 digits on 19 parameter sets. In about 75 `-w` runs, every decided weight was correctly rounded and every radius contained the true weight.
- **Selected weight:** Prop. 7 / 6.3 was re-derived and the code computes exactly that bound with outward rounding. In about 520 `-k -w` runs compared against mpmath, every decided weight was correctly rounded and every enclosure contained the true weight. The saved n = 200000, α = 1000 result was confirmed.
- **Fault paths:** 24 fault-injected builds forced every rare path: undetermined pivots; WT_EDGE, WT_WIDE and WT_RANGE; σ ≥ η⁻; a failed Bruns gap; a lowered exact-count gate; output failures. No forced fault ever produced an unproven claim.
- **v5 mathematics outside the program:**
  - §2–4: every formula, sign and index in (1)–(27), Prop. 1–2 and Lemma 3 is correct.
  - §6–8: Theorem 9 was implemented exactly as printed and tested on 116 random integer pencils; every division is exact. Prop. 8 was checked for N = 1…7, and the Graeffe convolution (77) and Appendix A also check out.
  - Retained numbers: L = 45045, det H₆ = 1024/32175, the §8 roots and the Table 7 values.
- **Evidence:**
  - Every Table 5 cell in both drafts, all Table 6 / sweep counts and the checker totals were recounted from the saved JSON. All 31 fast native cases and all 451 sweep runs were re-run, and their stdout was byte-identical to the saved Windows and Linux evidence apart from timer fields.
  - All 32 rows of v5 Table 6 and all 24 L/G rows of designed Table 8 match the saved comparison reports.
- **Citations:** every DOI, volume, page range and DLMF / Szegő / Gautschi locator that could be looked up publicly is correct, apart from the items in §2.

## 6. How the audit was done

- Text was extracted with PyMuPDF. Formulas and table cells were checked against rendered pages, and some verifiers fell back to the text layer when page rendering was unavailable.
- **Scratch build** (outside the repository): MinGW g++ `-O2` from CLion 2026.1, linked against Anaconda GMP 6 / MPFR 4.2.1. The regression suite passes on it (91 OK, 1 skipped because python-flint is absent). Its timings were never compared with the papers.
- **Structure:** 15 audit areas, then 6 follow-up audits requested by a completeness critic. Every finding was re-checked by a verifier instructed to refute it, and 7 were refuted:
  - E overloading;
  - the DIGITS_NOT_CERTIFIED parenthetical;
  - the "monic convention";
  - the Windows test log;
  - the K′ branch of the sweep;
  - the software title;
  - a duplicate of the disjointness item.
- **Limits:**
  - python-flint is not installed, so Arb checks were not re-run; the saved results were recounted instead.
  - The LP64 behaviour was established by static analysis.
  - The 2013 proceedings article and the 2009 thesis were not available.
  - Timings were not re-measured.
- The repository was used read-only. The only file it gained during the audit is `grep.exe.stackdump`, left by a crashed `grep`, and that was removed. This report and its appendix are new, uncommitted files.
