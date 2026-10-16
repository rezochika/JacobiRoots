# Review of the refined drafts (2026-10-16)

| | Document | Built | Pages |
|---|---|---|---|
| **OPM** | *Orthogonal-Polynomial Methods for Boundary-Value Problems and Secular Equations*, now a "companion report, evidence snapshot v1.0.1" | 2026-10-16 16:34 UTC | 35 |
| **JR** | *JacobiRoots: Certified Gauss–Jacobi Nodes and Weights for Rational Parameters* | 2026-10-16 16:34 UTC | 32 |

**How the review was done.**
- **Comparisons:** both drafts were compared with the 7 October originals and with the aligned rebuild ([CHANGES-v5.md](../articles/2026-10-16-aligned/CHANGES-v5.md), [CHANGES-designed.md](../articles/2026-10-16-aligned/CHANGES-designed.md)). They were also checked against `main.cpp` (pinned commit 5fb6e43) and the saved evidence.
- **Agents:** 11 reviewers covered edit porting, new changes, algorithm correctness, evidence numbers, open author decisions, cross-draft consistency and a page-by-page visual check. Each reviewer was followed by an adversarial verifier.
- **Results:** 123 findings, 1 refuted. Of the 122 kept, 12 are major, 41 minor and 69 editorial, with many duplicates across reviewers; they are merged below.
- **Full record:** every finding, with its evidence and exact fix, is in [the findings appendix](2026-10-16-refined-drafts-review-findings.md).

## Verdict

**The mathematics and the numbers are in good shape.**
- **Algorithm sections:** OPM §5 and JR §2–7 match the code in every formula, constant, precision rule, status and exit code checked (about 60 checked formulas and claims in OPM §5, plus a full read of JR §2–7).
- **Evidence:** every evidence number checked in both drafts traces to the saved records, about 160 statements in all. That covers every cell of both Table 5s, all of JR Table 8 including the 64 route-S cells, and OPM Table 6.
- **Authors' own changes:** almost all of them are correct. These include the companion-report framing, the four-sample medians, the `mpfr_lngamma` call counts, the displayed Bruns-gap formula, and the reworded abstract comparisons.

**What remains:**
- Four submission blockers that only the authors can resolve.
- 12 alignment fixes that were lost when the edits were carried over.
- A global typographic regression: en dashes printed as hyphens.
- A handful of small new slips.

| | OPM (58 alignment edits) | JR (89 alignment edits) |
|---|---|---|
| Ported verbatim | 36 | 66 |
| Ported with acceptable rewording | 9 | 8 |
| Ported with an error or loss | 7 | 8 (mostly layout) |
| Missing | 5 | 6 (mostly layout) |
| Route-S package (JR) | n/a | complete; all 64 numeric cells of the new Table 8 rows correct |

The suspected loss of small capitals for JacobiRoots in JR was refuted: the rendered pages still use small caps. Only the text extraction changed.

## 1. Submission blockers (authors' decisions)

1. **The overlap is now disclosed in one direction only.**
   - **OPM:** p.2 and [47] now state correctly that JR covers the same implementation and native evidence.
   - **JR §1.2 and its [30]:** these still say OPM is "boundary-value discretizations and Galerkin-pencil material" and that JR is "self-contained".
   - **JR §8.1:** a new paragraph cites "[30, Section 9.3]" for verification evidence, which contradicts §1.2. OPM also still claims the implementation as "this work" (Table 1, §1.3) on about 18 of its 35 pages.
   - **Fix (JR §1.2):** "A companion report by the same authors [30] develops the boundary-value discretizations and Galerkin pencils. It also describes the present implementation and reports the same 40 native runs, checker totals and normalization sweep from the earlier evidence snapshot v1.0.1, together with an exploratory selected-node timing session that is not used here. The present article is the standalone account of the software; its additional material is the load-gated route-S comparison of Section 10 (evidence tag v1.0.2)."
   - **Fix (JR [30] annotation):** "Companion report, evidence snapshot v1.0.1; boundary correction, Galerkin pencils, predecessor symmetric-root experiments, and the JacobiRoots algorithm and native evidence shared with this article."
   - **Cover letter:** disclose the companion manuscript to the editor.

2. **Supplement S1 still does not exist, and JR now depends on it.**
   - OPM still asserts S1 in its abstract, §9.3, Table 4, §9.7 and Declarations, now with firmer wording ("contains audit_formulation.py, …"). JR §8.1 newly relies on it through [30].
   - S1 is in no commit, tag, local folder or PDF.
   - **Fix:** produce S1 and archive it with a checksum manifest in a tagged release. Otherwise remove the S1 sentences from OPM (abstract, §9.3 and Table 4, §9.7, Declarations) and the S1 paragraph from JR §8.1.

3. **The cited repository is still private, and no licence or DOI is stated.**
   - Both drafts send readers to `github.com/rezochika/JacobiRoots`, which still returns 404 to the public; `gh` reports it as PRIVATE.
   - Neither draft names the MIT licence, and OPM's snapshot v1.0.1 has no LICENSE file.
   - OPM deleted its "Author completion required" reminder without resolving it.
   - **Fix:** make the repository public, or deposit the v1.0.1 and v1.0.2 snapshots on Zenodo or Software Heritage. Then state "released under the MIT licence; evidence snapshots archived as <DOI>" in JR §12, OPM Declarations and refs [7] and [3].

4. **Author information is missing.**
   - Neither draft has affiliations, a corresponding author, e-mail addresses, ORCIDs, a funding statement or a competing-interests statement.
   - OPM removed the placeholders that asked for them.
   - **Fix:** add them to both title blocks and declarations.

Smaller author-decision items still open:
- **Route-S provenance:** "no other benchmark running" (JR §10.2–10.3) is recorded only in commit `6b0b19d` and the README. Keep it only if you can attest it.
- **Route-S measurement status:** OPM §9.5 says a controlled route-S comparison "was not run", which contradicts JR. Use "A later rerun with a 10 % load gate is reported in [47]; it is not used here."
- **AI-use statements:** the two declarations describe Claude Code's role differently. Use one wording in both.

## 2. Alignment fixes lost in the port

These were corrected in the aligned rebuild and came back in the refined drafts.

**OPM**

| Where | Refined text | Restore |
|---|---|---|
| §5.5, Proposition 5 | "m = ⌊n/2⌋" (clashes with §2, which reserves m_G) | `m_G = ⌊n/2⌋` |
| §5.5, before (45) | "ξ_k = cos θ_{k+1}" (§2 reserves θ for the value of t) | `ξ_k = cos ϑ_{k+1}` |
| §2 notation | "θ for the numerical value of t" | "an unsubscripted θ …" (or rely on the ϑ fix above) |
| §4.4, (27) | "still requires ϱ(B⁻¹R) < 1" (ϱ never named) | "still requires the spectral-radius condition" |
| §5.2, before (31) | "vanishes and a_k = 0 and" (merge artifact) | "the diagonal in (30) vanishes and" |
| §5.5, after (44) | "doubled working precision" | "doubled working precision 2P" |
| §5.10 | "root line" | "root or weight line" |
| §9.4 Native results | "requests of 10⁴ digits occur in separate … cases" (only one such run) | "requests through 10⁴ digits" |
| §9.4 Normalization sweep | "seven with a negative sum" (25 pairs have α+β<0) | "seven with α+β+1 < 0" |
| §9.4 Independent check | "… MPFR log-gamma [33]"; DLMF Eq. 18.9.15 citation dropped | put the derivative-identity citation back; remove [33] after "MPFR log-gamma" |
| §9.4, after the 15 unclaimed weights | "No check failed." | "No checked claim failed." |
| Ref. [37] | place of publication dropped | "SIAM, Philadelphia, PA" |

**JR**

| Where | Refined text | Restore |
|---|---|---|
| §5.3, after Prop. 5.4 | "decided counts with the wrong indices fail immediately" (false when the other count is undetermined; `main.cpp:544–549` retries) | "If either ordinary count is undetermined, both are retried once at c ± 3ρ with twice the precision; otherwise decided counts with the wrong indices fail immediately." |
| §2.1 and the §2.2 listing | one space before `radius` | two spaces, as the program prints |
| Eq. (11) | ends with a period before "where" | comma |
| Table 5, n = 3000 | "33†" (text says 33.0 s) | "33.0†" |
| Table 8 k values | "k = 250000", "k = 5000000" | thin-space groups, as in Table 5 |
| §10.3 | "(Section 7)" | "(Section 7.1)" |
| §12 | dropped "(Section 8.3)" after the 139 tests | restore it |
| Ref. [27] Storck | volume/issue | "no. 4" |
| Tables 1, 4, 7 | justified cells with stretched spaces | ragged-right columns; Table 7 placed under Section 10 |
| §9.1 | period set in the code font after the SHA-256 | period in text font |

## 3. New issues in the authors' own changes

- **OPM §5.10 (exit codes):** "an unsuccessful status gives 1" ignores the exit-2 override. Fix: "otherwise the exit code is 1 unless one of the following conditions forces 2 …; a write failure can follow a successful or an unsuccessful certification." OPM also omits the 64-bit `std::length_error` abort that JR documents; add the one-sentence caveat.
- **OPM §9.5 (Python overhead):** "83–97 ms" understates the maximum (the data give 83.4–103.5 ms; JR says 83–104). Fix: "about 83–104 ms per L/G case on interpreter start-up, imports and teardown … a further 0.1–1.5 s of unattributed in-worker time".
- **OPM self-description:** OPM still calls itself "this article" in three places (abstract, §1, §11) after becoming a "companion report".
- **JR §6.1 (new log-gamma paragraph):** correct, but it ends by referring to "a proposed single-evaluation enclosure" that the paper never proposes. Rephrase or drop the last sentence.
- **JR §9.2 (new medians sentence):** "the four original samples" should read "the four samples per case". There are six cases, each with four samples.
- **JR layout:** Table 8 breaks inside the (1/3, −1/4) G panel without repeating the panel label. Three `\texttt` status names break at an underscore (pp. 8, 11, 17).
- **References:** OPM [47] and JR [30] have stray punctuation ("comparison., 2026", a repeated year) and no publication status.
- **OPM bibliography restyle:** it introduced inconsistent name forms, with the same author as "Revaz" in [1]/[3] and "Rezo" in [2], plus split DOIs.

## 4. Typography: en dashes became hyphens (both drafts)

| | Before | Refined |
|---|---|---|
| OPM en dashes | 110 | 26 |
| JR en dashes | 74 | 22 |

The few en dashes left are almost all inside bibliography and citation ranges. Every "Gauss–Jacobi" and "Gauss–Legendre" now prints "Gauss-Jacobi", including JR's title. Ranges print "2.2-3.7" and "Sections 5-6", and name pairs print "Cauchy-Schwarz" and "Faddeev-LeVerrier". OPM's title line uses a spaced hyphen ("Companion report - evidence snapshot"). A few straight typewriter apostrophes also appeared (JR "library's", OPM "MPFR's").

This points to a source-processing step that replaced `–`/`--` with `-`.

**Fix:** restore `--` (LaTeX) or `–` in the sources for:
- name pairs (Gauss--Jacobi, Cauchy--Schwarz);
- numeric and section ranges;
- the title separator (an en or em dash).

## 5. Verified correct

- **OPM §5 and JR §2–7:** every checked formula, constant and rule matches `main.cpp`. That includes (30)–(33), the χ/g and P rules, the exact-tie gate (n ≤ 15,694 at d = 100, ≤ 1,673 at d = 1000), the 2^(−B−1) grid floor, the gap search, the 64/128/256 ladder, and the statuses and exit codes. Fourteen behavioral reruns matched.
- **Evidence:** all numbers check out: 40 runs, 20,383/19,368, 20,369/39,726 (39,711 claimed)/39,751, 87/526, the 33,505-bit attribution, the sweep (105/101/4, 451 runs, 2,017 weights), Linux (139 tests, 3 skips, 80/80 identical outputs), and every route-S figure. JR Table 8 regenerates exactly with the v1.0.2 formatter.
- **Cross-draft consistency:** about 90 shared facts agree, including 401/401 Table 5 tokens and 24/24 L/G timing pairs.

A full list per area is at the end of the findings appendix.
