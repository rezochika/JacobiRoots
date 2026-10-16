# Appendix: all confirmed findings of the review of the refined drafts (2026-10-16)

Companion to [2026-10-16-refined-drafts-review.md](2026-10-16-refined-drafts-review.md). "OPM" is *Orthogonal-Polynomial Methods for Boundary-Value Problems and Secular Equations* (refined, 35 pp.); "JR" is *JacobiRoots: Certified Gauss–Jacobi Nodes and Weights for Rational Parameters* (refined, 32 pp.). Each finding was re-checked by an adversarial verifier; severity is the verifier's. Several reviewers reported the same issue independently; duplicates are kept here and merged in the main document.


## Major (12)


### cross-1 (JR): JR does not disclose that its companion report [30] contains the same algorithm and the identical 40-run native evidence; JR also contradicts itself on what [30] is

*Location:* JR p.2 §1.2 'Origin and scope'; JR p.32 reference [30]; JR p.20 §8.1 last paragraph; OPM p.1 subtitle, p.2 §1 para 3, p.35 ref [47] · *Area:* cross · *Verifier:* confirmed

- **Refined text:** JR §1.2: "The boundary-value discretizations and Galerkin-pencil material are documented separately [30]. ... the present paper is self-contained and does not reproduce the boundary-value experiments." JR [30]: "Orthogonal-polynomial methods for boundary-value problems and secular equations. (2026). Author-supplied manuscript on boundary correction, Galerkin pencils and predecessor symmetric-root experiments." JR §8.1: "The companion report [30, Section 9.3] supplies an additional small-order formulation audit as Supplement S1."
- **Problem:** The disclosure runs one way only. OPM states the overlap: its subtitle is "Boundary correction, exact Galerkin pencils, and certified general Jacobi nodes and weights"; p.2 says "The standalone article [47] focuses on the same JacobiRoots implementation and shared native correctness evidence ... The overlapping software descriptions and results are not separate experimental contributions"; and [47] says it "Shares the native correctness evidence with this companion report". JR's §1.2 and [30] annotation describe OPM as boundary-value, pencil and predecessor material only. Yet OPM §5 (pp.9-18) restates the full JacobiRoots acceptance procedure, and OPM §9.4 Table 5 reprints the same 40 native runs, with all 401 numeric tokens identical to JR Table 5, and the same checker totals. JR also never says that [30] is tied to the older evidence snapshot v1.0.1. Within JR, §8.1 calls [30] "the companion report" and relies on its certificate-formula audit, which contradicts the §1.2 description. A TOMS submission that does not disclose a concurrent manuscript reporting the same results is a submission blocker.
- **Evidence:** OPM text lines 6, 58-61, 3182-3184 (p.1, p.2, p.35); JR text lines 82-86, 1351-1356, 2660-2662. A token diff of Table 5 between the drafts differs only in formatting (10^4 vs 10000, page numbers). The tag commits were checked: v1.0.1 = 7522b27, v1.0.2 = 16e13b0, and main.cpp is identical in both to 5fb6e43.
- **Fix:** (1) Replace the JR §1.2 sentence with: "A companion report by the same authors [30] develops the boundary-value discretizations and Galerkin pencils. It also describes the present implementation and reports the same 40 native runs, checker totals and normalization sweep from the earlier evidence snapshot v1.0.1, together with an exploratory selected-node timing session that is not used here. The present article is the standalone account of the software; its additional material is the load-gated route-S comparison of Section 10 (evidence tag v1.0.2)." (2) Change the [30] annotation to: "Companion report, evidence snapshot v1.0.1; boundary correction, Galerkin pencils, predecessor symmetric-root experiments, and the JacobiRoots algorithm and native evidence shared with this article." (3) Disclose the companion manuscript in the TOMS cover letter.
- **Verifier's correction:** Drop "contradicts itself". JR's description of [30] is incomplete: §1.2 and the [30] annotation present it as boundary-value and pencil material only, while §8.1 relies on it as "the companion report". The fix stands as proposed: rewrite §1.2 and the [30] annotation to disclose that [30] describes the same implementation and reports the same 40 native runs, checker totals and normalization sweep (evidence snapshot v1.0.1) plus exploratory route-S timings, and disclose the companion manuscript in the cover letter.

### EV-1 (JR): JR still describes the companion report [30] as boundary-value/pencil material only, while OPM now discloses the shared implementation and evidence and JR itself cites [30] for verification

*Location:* JR p.2 §1.2 'Origin and scope'; p.32 reference [30]; p.20 §8.1 last paragraph · *Area:* evidence · *Verifier:* confirmed

- **Refined text:** §1.2: "The boundary-value discretizations and Galerkin-pencil material are documented separately [30]." Ref [30]: "Author-supplied manuscript on boundary correction, Galerkin pencils and predecessor symmetric-root experiments." §8.1: "The companion report [30, Section 9.3] supplies an additional small-order formulation audit as Supplement S1."
- **Problem:** The overlap is now disclosed in only one direction. OPM (p.2 §1) says that [47] 'focuses on the same JacobiRoots implementation and shared native correctness evidence' and that 'the overlapping software descriptions and results are not separate experimental contributions'. OPM's abstract, §5 and §9.4–9.5 publish the same algorithm, the same 40 native runs, the same 20,383/19,368 checks, the same sweep and the same L/G comparisons. JR's description of [30] hides all of this, although JR §8.1 relies on [30] for an evidence layer. This is the earlier cross_doc-3 / gap-headline-1 finding (graded major). It is still unresolved, and the refined JR does not reciprocate the disclosure that OPM now makes. Editors treat undisclosed overlap between two submissions as a submission blocker.
- **Evidence:** OPM refined p.1 abstract ('Native execution of the pinned C++ implementation comprises 40 runs ... 20,383 printed node values and 19,368 unnormalized weights ... 105-pair normalization sweep'), p.2 §1 (overlap disclosure, [47]) and p.35 ref [47] ('Shares the native correctness evidence with this companion report'). OPM Table 5 (pp.25–26) and JR Table 5 (pp.23–24) contain the same 40 rows; both match the release formatter output (paper_tables native, regenerated in scratch table5.tex). docs/audits/2026-10-16-draft-articles-audit-findings.md cross_doc-3.
- **Fix:** §1.2: replace the sentence with: "A companion report [30] develops the boundary-value discretizations and Galerkin pencils. It also describes this JacobiRoots implementation and reports the same 40 native runs, normalization sweep and L/G comparisons from evidence snapshot v1.0.1, with route-S timings from an earlier loaded session that Table 8 does not use. The overlapping software description and native evidence are not separate contributions of the two manuscripts." Ref [30]: replace the annotation with "Companion report on boundary correction, Galerkin pencils and secular equations; also documents the JacobiRoots implementation and shares the native correctness evidence of this article (evidence snapshot v1.0.1)."

### NJR-1 (JR): New §8.1 paragraph rests on Supplement S1 of an unpublished companion manuscript; §1.2 and reference [30] contradict this use

*Location:* p.20, §8.1 last paragraph; also p.2 §1.2 and p.32 reference [30]; §12 p.30 · *Area:* new-jr · *Verifier:* confirmed

- **Refined text:** "The companion report [30, Section 9.3] supplies an additional small-order formulation audit as Supplement S1. Its exact cardinal-polynomial integrals check normalized weights, and its archived rational witnesses can be replayed with the Python standard library. The 48 parameter-order cases cover 216 residual enclosures and 216 enclosures from each weight path." (p.20). Also §1.2 (p.2): "The boundary-value discretizations and Galerkin-pencil material are documented separately [30]. ... the present paper is self-contained". Reference [30] (p.32): "Author-supplied manuscript on boundary correction, Galerkin pencils and predecessor symmetric-root experiments."
- **Problem:** The numbers agree with the OPM. OPM §9.3 (p.23-24) has 4 orders × 12 pairs = 48 cases, 2+3+5+8 = 18 nodes × 12 = 216 enclosures, Table 4 rows of 216 product and 216 selected weight enclosures, and a standard-library replay. The problem is the evidence chain:
(1) S1 is not part of this article's identified evidence. §12 names only tag v1.0.2, and `git ls-tree -r v1.0.2` (and the working tree) contains no audit_formulation.py, replay_formulation_witnesses.py or formulation_witnesses.json.gz. S1 exists only as a supplement of the OPM companion report, which is itself an unpublished author-supplied manuscript tied to v1.0.1.
(2) §1.2 still presents [30] as boundary-value/pencil material and the paper as self-contained.
(3) The [30] bibliography entry does not mention the certificate-formula audit or S1. It also does not call [30] a companion report, although the refined OPM now presents itself as one and cites JR as [47].
A TOMS referee cannot inspect the cited verification layer, and the three descriptions of [30] are mutually inconsistent.
- **Evidence:** Refined OPM text p.23-24 §9.3 and the Data statement ("The independent small-order formulation audit and exact witnesses form Supplement S1"). `git ls-tree -r --name-only v1.0.2 | grep -i 'formul|witness'` gives no output. JR §12 (p.30) lists only v1.0.2 contents: "adds the route-S comparison session of Table 8, the Windows log of the 139 verification-tool tests, and the revised table formatter". Our CHANGES-designed.md:465 listed 'the missing Supplement S1' and 'the description of reference [30]' as items left for the authors.
- **Fix:** Choose one of two options.
(a) Make S1 part of this article's record: ship S1, with its checksum manifest, as JR supplementary material or in the evidence release cited in §12, and add to §12: "The small-order formulation audit and its exact witnesses are provided as Supplement S1 (identical to the companion report's S1)." Then change §1.2 to: "The boundary-value discretizations, Galerkin-pencil material and an additional small-order formulation audit are documented in a companion report [30]; the general-rational implementation ... described here are 2026 implementation work." Change [30] to: "Tamaz Vashakmadze and Revaz Chikashua. 2026. Orthogonal-polynomial methods for boundary-value problems and secular equations. Companion report, evidence snapshot v1.0.1; boundary correction, Galerkin pencils, predecessor symmetric-root experiments and the formulation audit of Supplement S1."
(b) Delete the paragraph. Nothing else in the article depends on it.

### OI-1 (JR): JR still misdescribes the companion report [30]: the overlap is disclosed in one direction only

*Location:* JR p.2 §1.2 Origin and scope; JR p.32 ref [30]; JR p.20 §8 · *Area:* open-items · *Verifier:* confirmed

- **Refined text:** §1.2: "The boundary-value discretizations and Galerkin-pencil material are documented separately [30]. The general-rational implementation, acceptance tests, certified weights and verification tooling described here are 2026 implementation work; the present paper is self-contained and does not reproduce the boundary-value experiments." Ref [30]: "Tamaz Vashakmadze and Revaz Chikashua. 2026. Orthogonal-polynomial methods for boundary-value problems and secular equations. (2026). Author-supplied manuscript on boundary correction, Galerkin pencils and predecessor symmetric-root experiments."
- **Problem:** The refined OPM now says the two documents share the implementation description and the native correctness evidence. JR still presents [30] as if it held only boundary-value, pencil and predecessor material. A TOMS editor or referee who reads [30] will find the same algorithm and the same 40-run evidence, undisclosed on the JR side.

JR is also internally inconsistent. Its §8 (p.20) calls [30] "the companion report" and relies on its §9.3, while the reference entry calls it an "Author-supplied manuscript" on other topics. This is audit item 1.4 ("Either way, describe [30] accurately"), still open.
- **Evidence:** OPM refined p.2: "The standalone article [47] focuses on the same JacobiRoots implementation and shared native correctness evidence, and reports a later selected-node comparison session. The overlapping software descriptions and results are not separate experimental contributions." OPM [47] (p.35): "Shares the native correctness evidence with this companion report".

The shared content in OPM:
- §5 "Certified general Jacobi nodes and Gauss-Jacobi weights" (pp.9-18) is the same algorithm as JR §3-6.
- The OPM abstract (p.1) and §9.4 (pp.24-28) report the same 40 runs, 20,383 / 19,368 checked lines and the 105/101/4 sweep.
- OPM Table 6 (p.29) carries the same L/G comparisons.

In jr_vs_aligned.txt the §1.2 and [30] text is unchanged from the aligned rebuild. The aligned README lists this item under "Not changed, because they need the authors' decision".
- **Fix:** Replace the third and fourth sentences of JR §1.2 with: "A companion report by the same authors [30] develops the boundary-value discretizations and Galerkin pencils. It also describes the present JacobiRoots algorithm and reports the same native correctness evidence (the 40 runs of Table 5, the normalization sweep and the L/G comparisons) for evidence snapshot v1.0.1. The present article is the primary description of the software. It adds the route-S session of Table 8 and does not reproduce the boundary-value experiments."

Replace ref [30] with: "Tamaz Vashakmadze and Revaz Chikashua. 2026. Orthogonal-polynomial methods for boundary-value problems and secular equations: boundary correction, exact Galerkin pencils, and certified general Jacobi nodes and weights. Companion report, evidence snapshot v1.0.1. [status / arXiv identifier or 'submitted to <journal>']." Delete the duplicated "(2026)." and the "Author-supplied manuscript ..." note.

Declare the overlap in the TOMS cover letter as well.
- **Verifier's correction:** Replace the third and fourth sentences of JR §1.2 with: "A companion report by the same authors [30] develops the boundary-value discretizations and Galerkin pencils. It also describes the present JacobiRoots algorithm and reports the same native correctness evidence (the 40 runs of Table 5 and the normalization sweep) and the same L/G measurement session, tabulated with different timing boundaries, for evidence snapshot v1.0.1. The present article is the primary description of the software. It adds the route-S session of Table 8 and does not reproduce the boundary-value experiments."

Replace ref [30] with: "Tamaz Vashakmadze and Revaz Chikashua. 2026. Orthogonal-polynomial methods for boundary-value problems and secular equations: boundary correction, exact Galerkin pencils, and certified general Jacobi nodes and weights. Companion report, evidence snapshot v1.0.1. [status/identifier]." Delete the duplicate "(2026)." and the "Author-supplied manuscript ..." note. Declare the overlap in the TOMS cover letter.

### VJR-2 (JR): Ref [30] and §1.2 hide the overlap that §8.1 and the OPM now disclose; [30] repeats its year

*Location:* p2 §1.2; p20 §8.1 last paragraph; p32 ref [30] · *Area:* visual-jr · *Verifier:* confirmed

- **Refined text:** §1.2: "The boundary-value discretizations and Galerkin-pencil material are documented separately [30]. ... the present paper is self-contained and does not reproduce the boundary-value experiments." §8.1: "The companion report [30, Section 9.3] supplies an additional small-order formulation audit as Supplement S1." [30]: "Tamaz Vashakmadze and Revaz Chikashua. 2026. Orthogonal-polynomial methods for boundary-value problems and secular equations. (2026). Author-supplied manuscript on boundary correction, Galerkin pencils and predecessor symmetric-root experiments."
- **Problem:** The new §8.1 sentence uses [30] as a source of certificate-formula verification, so [30] covers more than boundary-value/pencil material. The refined OPM states the overlap openly in its §1 and its [47]. JR's §1.2 and the [30] annotation still give the old, narrower description, and nothing in JR says that [30] reports the same JacobiRoots implementation and the same 40-run native evidence. This is the undisclosed-overlap problem from the earlier audit (graded major). It is fixed on the OPM side but not here. Formatting: the year appears twice ("2026. ... (2026)."), and the entry gives no status or availability.
- **Evidence:** refined OPM text (opm_mu.txt lines 58–61): "This companion report retains the broader boundary-value and pencil development. The standalone article [47] focuses on the same JacobiRoots implementation and shared native correctness evidence ... The overlapping software descriptions and results are not separate experimental contributions. The evidence snapshot used here remains v1.0.1." OPM §9.3 (line 1784) is "Independent reimplementation of the certificate formulas", Supplement S1. Audit findings file: undisclosed overlap between [30] and the TOMS draft, verifier confirmed, graded major. The aligned d10.tex bibitem r30 has the same duplicated "(2026)" (inherited, not fixed).
- **Fix:** §1.2: replace "The boundary-value discretizations and Galerkin-pencil material are documented separately [30]." with "A companion report [30] develops the boundary-value discretizations and Galerkin pencils; it describes the same JacobiRoots implementation and reuses the native correctness evidence of Section 9 (snapshot v1.0.1), so those results are not independent contributions of either manuscript."

Ref [30]: "Tamaz Vashakmadze and Revaz Chikashua. 2026. Orthogonal-polynomial methods for boundary-value problems and secular equations. Companion report (manuscript). Shares the JacobiRoots implementation and native correctness evidence with the present article; includes the formulation audit Supplement S1." Delete the second "(2026)".

Also disclose the overlap in the cover letter.

### VJR-3 (JR): Repository URL in ref [7] and §12 points to a private GitHub repository; [7] lacks a period after the URL

*Location:* p17 §7; p30 §12 ¶1; p31 ref [7] · *Area:* visual-jr · *Verifier:* confirmed

- **Refined text:** §12: "The repository location is https://github.com/rezochika/JacobiRoots; access to the recorded snapshot is required to replay the native experiments." [7]: "... Version-controlled source and evidence repository.      https://github.com/rezochika/JacobiRoots/tree/v1.0.2 Evidence tag v1.0.2, commit 16e13b01..."
- **Problem:** The cited repository is private, so referees cannot open the source/evidence link the article depends on (§7, §9.4, §12, Table 8 provenance). This blocks submission. Typesetting: [7] has no period after the URL, so it runs into "Evidence tag". The justified line before the unbreakable URL also leaves a large gap after "repository.".
- **Evidence:** `gh repo view rezochika/JacobiRoots --json visibility,isPrivate` → {"isPrivate":true,"visibility":"PRIVATE"} (2026-10-16). Zoom ref7.png (p31, 300 dpi) shows "tree/v1.0.2 Evidence tag" with no punctuation and the wide inter-word gap on the preceding line.
- **Fix:** Before submission, do one of the following:
- Make the repository (or tag v1.0.2) public.
- Deposit the v1.0.2 snapshot in an archive with a DOI (e.g. Zenodo) and cite that DOI in [7] and §12.
- State in §12 how referees obtain access.

In [7], add "." after the URL. To remove the gap, put the URL on its own \newblock, or use \raggedright for the bibliography.
- **Verifier's correction:** The stretched gap is on the URL's own line, between 'repository.' and the \mbox'd URL, not on the preceding line. The rest of the finding and the fix stand.

### NOPM-2 (OPM): Declarations rewritten without the author items they flagged; no access route, licence, affiliations, funding or competing interests

*Location:* p33, Declarations ("Data and code identification"); title page p1; ref [3] p33 · *Area:* new-opm · *Verifier:* confirmed

- **Refined text:** "Data and code identification. The native implementation and execution evidence used in this companion report are identified as JacobiRoots v1.0.1 [3] ... Access to the recorded source-and-evidence snapshot is required to replay the native experiments." Ref [3]: "URL https://github.com/rezochika/JacobiRoots/tree/v1.0.1." The "Affiliations and corresponding author" and "Funding and competing interests" items of the aligned version are deleted with no replacement.
- **Problem:** The refined version deletes the placeholders that marked unresolved submission items: affiliations and corresponding author, funding and competing interests, and the instruction to make the release accessible, choose a licence and supply an archival identifier and reviewer access route. None of these items was actually supplied. Readers cannot follow the only access pointer: the cited GitHub repository is private (checked today), and the statement gives no route to obtain access. The identified snapshot v1.0.1 contains no LICENSE file. The MIT licence was added later (commit f9aa184) and first appears in v1.0.2. The title page now has no affiliations, contact or date.
- **Evidence:** `git ls-tree --name-only v1.0.1` lists .github, .gitignore, CITATION.cff, CMakeLists.txt, README.md, docs, main.cpp, reproducibility and tests, with no LICENSE. `git ls-tree v1.0.2` contains LICENSE. The original v5 Declarations (v5_mu.txt lines 2893-2896) contained the two "Author confirmation required" items now removed. The task context states the repository is still private.
- **Fix:** Restore author-supplied statements before any circulation: "Affiliations: ...; corresponding author: ... (e-mail)" and "Funding: ... Competing interests: none/...". Replace the access sentence with "The v1.0.1 snapshot is archived at <DOI> under the MIT licence (or: is available to reviewers at <access route>; a public archive with DOI will accompany publication)." Either make the repository public, or say in [3] that the URL requires access. Add a date to the title line, for example "Companion report, evidence snapshot v1.0.1, 16 October 2026".
- **Verifier's correction:** Supply affiliations, a corresponding author with e-mail, and funding and competing-interest statements, or at minimum affiliations and contact on the title page. Replace the access sentence with the actual route, for example 'The v1.0.1 snapshot is available to reviewers at <route>; a public archive with DOI and licence will accompany publication.' Alternatively, make the repository public, archive it and state the licence. Note in [3] if the URL requires access.

### EV-3 (both): The cited software and evidence repository is private; neither draft states a license or archival identifier, and v1.0.1 has no LICENSE file

*Location:* JR p.30 §12 and p.31 ref [7]; OPM p.31 §9.7, p.33 Declarations and ref [3] · *Area:* evidence · *Verifier:* confirmed

- **Refined text:** JR §12: "The repository location is https://github.com/rezochika/JacobiRoots; access to the recorded snapshot is required to replay the native experiments." JR [7]: "https://github.com/rezochika/JacobiRoots/tree/v1.0.2". OPM [3]: "JacobiRoots: Certified general Jacobi roots and Gauss-Jacobi weights, version 1.0.1, 2026. URL https://github.com/rezochika/JacobiRoots/tree/v1.0.1." OPM Declarations: "Access to the recorded source-and-evidence snapshot is required to replay the native experiments."
- **Problem:** Both drafts depend on the repository for all native, sweep and comparison evidence. The repository rezochika/JacobiRoots is private (checked 2026-10-16), so neither URL resolves for reviewers. Neither draft states a license or DOI. OPM pins v1.0.1, which has no LICENSE file, and whose CITATION.cff says version "1.0.0" with no release date; OPM [3] says 'version 1.0.1'. A software paper whose code and data cannot be reached cannot be refereed for reproducibility.
- **Evidence:** `git show v1.0.1:LICENSE`: 'path LICENSE exists on disk, but not in v1.0.1'. `git show v1.0.1:CITATION.cff`: version "1.0.0", date-released commented out. v1.0.2 has an MIT LICENSE and CITATION version "1.0.2" with the DOI line commented out ('TODO(authors)'). Repository privacy is given in the task context. Neither draft text contains the words 'license' or 'DOI' for the software.
- **Fix:** Before submission, make the repository public or deposit the v1.0.1 and v1.0.2 snapshots (source, reproducibility/ and results/) on Zenodo or Software Heritage. Then add to JR §12 and OPM Declarations: "The software is released under the MIT license; the evidence snapshots are archived as <DOI v1.0.2> and <DOI v1.0.1>." Cite those DOIs in [7]/[3]. For OPM, either cite v1.0.2's license explicitly ('the MIT license added in v1.0.2 applies to the unchanged source of v1.0.1') or retag.

### NOPM-1 (both): Overlap disclosure is one-sided: JR still presents the companion as boundary-value/pencil material only

*Location:* OPM p2 §1 (new overlap paragraph) and ref [47] p35; JR p2 §1.2 and ref [30] · *Area:* new-opm · *Verifier:* confirmed

- **Refined text:** OPM p2: "This companion report retains the broader boundary-value and pencil development. The standalone article [47] focuses on the same JacobiRoots implementation and shared native correctness evidence, and reports a later selected-node comparison session. The overlapping software descriptions and results are not separate experimental contributions." JR p2 §1.2: "The boundary-value discretizations and Galerkin-pencil material are documented separately [30]. ... the present paper is self-contained and does not reproduce the boundary-value experiments." JR [30]: "Author-supplied manuscript on boundary correction, Galerkin pencils and predecessor symmetric-root experiments."
- **Problem:** The new OPM paragraph correctly discloses the overlap, but the JR draft, which would be the journal submission, describes the companion as containing only boundary-value, pencil and predecessor material. In fact the companion contains the full root/weight algorithm (§5), the same 40-run native matrix (Table 5 with the same 20,383/19,368 checked counts), the normalization sweep, the Linux reproduction, a comparison table and the same four-sample medians. An editor or referee reading JR would not learn that its native results also appear in another document. The two descriptions of the same relationship disagree.
- **Evidence:** The refined OPM text has §5 (pp. 9-18), Table 5 (pp. 25-26) and the same medians "28.8, 33.1, 234, 62.9, 45.3, and 59.0 s" (p28). The refined JR text, line 2000, gives the same six medians, and JR line 73 gives the same 40 runs and 20,383/19,368 lines. JR lines 82-86 and the [30] annotation (jr_mu.txt lines 2660-2662) mention only boundary correction, Galerkin pencils and predecessor experiments.
- **Fix:** In JR §1.2 replace "The boundary-value discretizations and Galerkin-pencil material are documented separately [30]." with "A companion report [30] develops the boundary-value discretizations and Galerkin pencils; it also describes the same JacobiRoots implementation and reports the same native correctness evidence (evidence snapshot v1.0.1). The overlapping descriptions and results are not separate contributions. The route-S comparison of Table 8 is a later session reported only here." Change the JR [30] annotation to "Companion report; evidence snapshot v1.0.1; shares the native correctness evidence reported here." Optionally add to the OPM abstract the sentence "This companion report shares its native correctness evidence with the standalone article [47]."
- **Verifier's correction:** Fix as proposed. In JR §1.2: 'A companion report [30] develops the boundary-value discretizations and Galerkin pencils; it also describes the same JacobiRoots implementation and reports the same native correctness evidence (evidence snapshot v1.0.1). The overlapping descriptions and results are not separate contributions; the route-S comparison of Table 8 is a later session reported only here.' JR [30] annotation: 'Companion report; evidence snapshot v1.0.1; shares the native correctness evidence reported here.'

### OI-3 (both): Supplement S1 is still asserted as existing but does not exist, and JR now depends on it

*Location:* OPM p.1 abstract; p.23 §9.3 and Table 4; p.24; p.31 §9.7; p.33 Declarations. JR p.20 §8 (new paragraph) · *Area:* open-items · *Verifier:* partially_confirmed

- **Refined text:** OPM p.24: "Supplement S1 contains audit_formulation.py, replay_formulation_witnesses.py, and formulation_witnesses.json.gz, with its checksum manifest." OPM §9.7: "The independent formulation audit and its exact witnesses are included as Supplement S1." OPM Declarations: "The independent small-order formulation audit and exact witnesses form Supplement S1." JR §8: "The companion report [30, Section 9.3] supplies an additional small-order formulation audit as Supplement S1. Its exact cardinal-polynomial integrals check normalized weights, and its archived rational witnesses can be replayed with the Python standard library."
- **Problem:** Audit item 1.5 is not resolved. The wording got more definite: v5 said the files "accompany this manuscript as Supplement S1", refined OPM says they "are included" and "form" S1. No such files exist.

JR (in a paragraph that was not in the aligned rebuild) now relies on that missing supplement of an unpublished, privately held companion manuscript. TOMS referees would have no way to check it.
- **Evidence:** `git log --all -- '*formulation*'` in the repository returns nothing; no commit, tag or branch holds audit_formulation.py, replay_formulation_witnesses.py or formulation_witnesses.json.gz. A find over C:/Users/rezoc/Downloads, CLionProjects and Documents (depth 6) finds none of them. Neither refined PDF contains /EmbeddedFile or /FileAttachment objects. jr_vs_aligned.txt marks the JR §8 S1 paragraph as NEW. The aligned README lists S1 under "Not changed".
- **Fix:** Either:
- produce S1, add it to the repository (for example under reproducibility/formulation-audit/, with SHA-256 manifest) in a new tag, and attach it to both submissions; or
- remove the claims.

If S1 is attached, change JR §8 to: "An additional small-order formulation audit (supplementary material S1 of this article, also described in [30, Section 9.3]) ..." so TOMS referees receive it directly.

If S1 cannot be supplied, take these out of OPM:
- the abstract sentence "An independent small-order reimplementation checks the certificate formulas.";
- §9.3 and Table 4 (or keep them with explicit wording that the files are not provided);
- the S1 sentences in §9.7 and in Declarations.

In that case also delete the S1 paragraph in JR §8.
- **Verifier's correction:** Change the problem text to: "Audit item 1.5 is not resolved. The S1 claims are unchanged from v5 (§9.7 already said 'are included as Supplement S1'), but the 'Author completion required' flag next to the Declarations sentence was deleted and 'accompany' became 'form', so the missing supplement is no longer flagged. The three named files are in no commit, tag or branch, are not on this machine and are not embedded in either PDF. JR §8 (new since the aligned rebuild) now relies on this supplement of an unpublished companion manuscript."

The fix is unchanged: produce S1, archive it with a checksum manifest and attach it to both submissions (in JR as its own supplementary material); otherwise delete the S1 sentences from OPM's abstract, §9.3/Table 4, §9.7 and Declarations, and delete the S1 paragraph in JR §8.

### OI-4 (both): Cited repository is still private, with no DOI, and OPM deleted the reminder instead of resolving it

*Location:* OPM p.33 Declarations 'Data and code identification', p.31 §9.7, ref [3]; JR p.30 §12, ref [7] · *Area:* open-items · *Verifier:* confirmed

- **Refined text:** OPM: "Access to the recorded source-and-evidence snapshot is required to replay the native experiments." OPM [3]: "URL https://github.com/rezochika/JacobiRoots/tree/v1.0.1". JR §12: "The repository location is https://github.com/rezochika/JacobiRoots; access to the recorded snapshot is required to replay the native experiments." JR [7]: "https://github.com/rezochika/JacobiRoots/tree/v1.0.2".
- **Problem:** Both availability statements send readers to a private repository and give no way to get access and no archival identifier. "Access ... is required" is circular: it does not say how to obtain access.

The aligned v5 had an explicit placeholder: "Author completion required before submission: make the reviewed software/evidence release accessible, select its license, and supply the archival identifier and reviewer access route. No public license or DOI is asserted in this draft." The refined OPM removed it and kept the problem, so the blocker is now silent. For TOMS, inaccessible software blocks review.
- **Evidence:** `gh repo view rezochika/JacobiRoots` returns {"isPrivate":true,"visibility":"PRIVATE"} (run today). An anonymous `curl https://github.com/rezochika/JacobiRoots/tree/v1.0.2` returns HTTP 404. CITATION.cff still has `# doi: "10.5281/zenodo.???????" # TODO(authors)`. opm_vs_aligned.txt shows the placeholder replaced by "Access to the recorded source-and-evidence snapshot is required to replay the native experiments".
- **Fix:** Make the repository public, or deposit tags v1.0.1 and v1.0.2 on Zenodo, which gives both a DOI; then cite them.

OPM Declarations: "The snapshot is archived at https://doi.org/10.5281/zenodo.NNNNNNN (v1.0.1) and mirrored at https://github.com/rezochika/JacobiRoots/tree/v1.0.1."

JR §12: "The evidence tag v1.0.2 is archived at https://doi.org/10.5281/zenodo.MMMMMMM; the repository is public at https://github.com/rezochika/JacobiRoots."

Add the DOIs to OPM [3], JR [7] and CITATION.cff. If public release must wait until acceptance, write: "During review the repository is available to editors and referees on request from the corresponding author; it will be made public and archived with a DOI on acceptance."

### OI-5 (both): Affiliations, corresponding author, funding and competing-interest statements are missing; OPM removed the placeholders

*Location:* OPM p.1 title block and p.33 Declarations; JR p.1 author block and p.31 (only 'Use of AI-assisted tools') · *Area:* open-items · *Verifier:* confirmed

- **Refined text:** OPM title block: "Tamaz Vashakmadze   Revaz Chikashua   Companion report - evidence snapshot v1.0.1". OPM Declarations has only "Use of AI-assisted tools" and "Data and code identification". JR p.1: "Tamaz Vashakmadze and Revaz Chikashua", with no affiliation or e-mail.
- **Problem:** The aligned v5 had two "Author confirmation required" items: "current affiliations, postal addresses, correspondence e-mail, and any ORCID identifiers have not been supplied" and "the current funding and competing-interest statements must be supplied". The refined OPM deleted both without supplying anything.

JR has no affiliation, e-mail, funding, competing-interest or acknowledgement section. ACM's acmart format requires an affiliation and e-mail for each author, and most journals require funding and competing-interest statements. This blocks submission.
- **Evidence:** opm_vs_aligned.txt [delete] at "Declarations" removes the text "Affiliations and corresponding author. Author confirmation required: ... Funding and competing interests. Author confirmation required: ...". This matches aligned v5/chunks/v10.tex. Page images opm-p01.png and jr-p01.png show names only. A grep of jr_mu.txt for funding, competing, affiliation, ORCID or e-mail finds nothing; the only university mention is the thesis reference.
- **Fix:** Add each author's affiliation, postal address, e-mail and ORCID, and mark the corresponding author: in OPM's title block, and in JR via \affiliation and \email. Add to both: "Funding: [grant or 'This work received no specific funding']. Competing interests: The authors declare no competing interests." The ORCID can also go into CITATION.cff.

## Minor (41)


### algo-jr-1 (JR): §5.3 retry rule reworded so it no longer matches sturm_isolates

*Location:* p. 11, §5.3, paragraph after the proof of Proposition 5.4 · *Area:* algo-jr · *Verifier:* confirmed

- **Refined text:** Undetermined ordinary counts are retried once at c ± 3ρ with twice the precision; decided counts with the wrong indices fail immediately. Counts still undetermined after the retry also fail.
- **Problem:** The code accepts or rejects only when BOTH counts are decided (main.cpp:548, `if (above[0] >= 0 && above[1] >= 0) { ok = ...; break; }`). Otherwise it recomputes both counts at c ± 3ρ with precision 2P (main.cpp:544-547). Two consequences follow. First, a decided wrong count paired with an undetermined one does not fail immediately; it is retried. Second, the retry re-evaluates both points, not only the undetermined one. The refined wording says each undetermined count is retried on its own and any decided wrong count fails at once, which is not what the code does.
- **Evidence:** main.cpp:540-552 (sturm_isolates). Our aligned source docs/articles/2026-10-16-aligned/designed/chunks/d05.tex:108 had the exact rule: "If either ordinary count is undetermined, both are retried once at $c\pm3\rho$ with twice the precision; otherwise decided counts with the wrong indices fail immediately." Diff jr_vs_aligned.txt entries at '...counts at c ± 2ρ . If either / Undetermined'.
- **Fix:** Restore the aligned sentence: "If either ordinary count is undetermined, both are retried once at $c\pm3\rho$ with twice the precision; otherwise decided counts with the wrong indices fail immediately. Counts still undetermined after the retry also fail."
- **Verifier's correction:** Replace on p. 11, §5.3: "If either ordinary count is undetermined, both are retried once at $c\pm3\rho$ with twice the precision; otherwise decided counts with the wrong indices fail immediately. Counts still undetermined after the retry also fail."

### algo-jr-4 (JR): New §8.1 reliance on [30] contradicts §1.2 and reference [30] (outside §§2–7)

*Location:* p. 20, §8.1, last paragraph; p. 2, §1.2; reference [30] · *Area:* algo-jr · *Verifier:* partially_confirmed

- **Refined text:** §8.1: "The companion report [30, Section 9.3] supplies an additional small-order formulation audit as Supplement S1. ..." §1.2: "The boundary-value discretizations and Galerkin-pencil material are documented separately [30]. ... the present paper is self-contained and does not reproduce the boundary-value experiments." Ref [30]: "Author-supplied manuscript on boundary correction, Galerkin pencils and predecessor symmetric-root experiments."
- **Problem:** The refinement adds a verification dependency on [30]: its §9.3 and Supplement S1. Yet §1.2 and the [30] annotation still present [30] as boundary-value/pencil material only, and §1.2 still calls the paper self-contained. The OPM refined text does have '9.3. Independent reimplementation of the certificate formulas' with Supplement S1 (opm_mu.txt:1784-1785), so the citation resolves. The description of [30] is what is stale.
- **Evidence:** jr_mu.txt:84 (§1.2), 2660-2662 (ref [30]); jr_vs_aligned.txt insert '[insert] ...comes from the other layers . NEW : The companion report [ 30 , Section 9 . 3 ] ...'.
- **Fix:** In §1.2, after "... documented separately [30]", add: "; that report also contains an independent small-order audit of the certificate formulas (its Section 9.3, Supplement S1), used in Section 8.1". Extend the [30] annotation: "... boundary correction, Galerkin pencils, predecessor symmetric-root experiments and an independent formula audit (Supplement S1)."
- **Verifier's correction:** In §1.2 (p. 2), after 'are documented separately [30]', add: '; that report also contains an independent small-order audit of the certificate formulas (its Section 9.3 and Supplement S1), summarized in Section 8.1 as additional evidence'. Extend the [30] annotation to: '... boundary correction, Galerkin pencils, predecessor symmetric-root experiments and an independent formula audit (Supplement S1).' Keep 'self-contained', because the audit is supplementary.

### cross-8 (JR): JR mentions the earlier overlapped route-S session but does not cite where it is published, and its account of the long-run spreads differs from OPM's

*Location:* JR p.28 §10.3 para 1; JR p.25 §9.2 last paragraph; OPM p.29 Table 6 S* rows, p.28 §9.4, p.33 Declarations · *Area:* cross · *Verifier:* partially_confirmed

- **Refined text:** JR §10.3: "An earlier session that overlapped another benchmark is not used; it gave the same ranking in all eight cases under both boundaries." JR §9.2: "... all rerun times ... lay below the native minima, which suggests that machine load contributed to the native spreads." OPM §9.4: "The cause of the larger spreads was not identified."
- **Problem:** The 'earlier session' is published as OPM Table 6 rows S*, with different absolute times: for example, n=10^7 is 73.3 s / 283 s in OPM versus 47.8 s / 179 s in JR. JR does not point readers to it. The claim of the same ranking is correct (checked). The drafts also give different explanations for the same long-run spreads: JR suggests load, OPM says the cause was not identified. This is explainable, because OPM's v1.0.1 snapshot predates the quiet rerun, but neither draft says so.
- **Evidence:** compare-single medians agree with the OPM S* rows. Under both boundaries the S rankings match the quiet session: JacobiRoots is faster for d ≤ 100; route S is faster baseline-adjusted at d=1000 and faster on both boundaries at d=10^4.
- **Fix:** In JR §10.3, write: "An earlier session that overlapped another benchmark, published as exploratory rows in [30, Table 6], is not used; it gave the same ranking ...". Optionally add to OPM §9.4: "A later load-gated rerun reported in [47] suggests that machine load contributed."
- **Verifier's correction:** JR §10.3: "An earlier session that overlapped another benchmark, published as exploratory rows in [30, Table 6], is not used; it gave the same ranking in all eight cases under both boundaries." The OPM addition about load is optional.

### NJR-2 (JR): §5.3 retry rule reverted: a wrong decided count is again said to fail immediately, but the code retries when the other count is undetermined

*Location:* p.11, §5.3, paragraph after Proposition 5.4 · *Area:* new-jr · *Verifier:* confirmed

- **Refined text:** "Undetermined ordinary counts are retried once at 𝑐 ± 3𝜌 with twice the precision; decided counts with the wrong indices fail immediately. Counts still undetermined after the retry also fail."
- **Problem:** Only the last sentence of our indexing-3 edit was ported. The first clause reverts to the original designed wording, which our audit had corrected. In the code a count pair is decided only when both counts are decided. If one count is decided wrong and the other is undetermined, both counts are recomputed at c±3ρ with precision 2P; the wrong count does not 'fail immediately'. 'Undetermined counts are retried' also suggests that only the undetermined count is recomputed, but both are. The outcome is equivalent, because such a retry cannot succeed (audit finding indexing-3). So this is a misdescription of control flow, not a certification error. It is still a regression of an edit we had made.
- **Evidence:** main.cpp:544-549: `for (int attempt = 0; attempt < 2; attempt++) { ... mpq_set_ui(w, 2 + attempt, 1) ... sturm_counts(co, {s_hi, s_lo}, P<<attempt, above); if (above[0] >= 0 && above[1] >= 0) { ok = (above[0] == l && above[1] == l + 1); break; } }`. sturm_counts sets out[j] = -1 independently per point (main.cpp:512). Aligned d05.tex:108 / CHANGES-designed.md:92: "If either ordinary count is undetermined, both are retried once at c±3ρ with twice the precision; otherwise decided counts with the wrong indices fail immediately." Original designed p.11 had the refined wording minus the last sentence.
- **Fix:** Replace the first sentence with: "If either ordinary count is undetermined, both are recomputed once at 𝑐 ± 3𝜌 with twice the precision; otherwise decided counts with the wrong indices fail immediately." Keep "Counts still undetermined after the retry also fail."

### OI-6 (JR): Route-S provenance "no other benchmark active/running" is still not backed by the saved data

*Location:* JR p.27 §10.2; p.28 §10.3 · *Area:* open-items · *Verifier:* confirmed

- **Refined text:** §10.2: "The route-S session ran with no other benchmark active and gated each run at 10%; its recorded load was 6.2-25.0%." §10.3: "Its rows in Table 8 come from a session with no other benchmark running and a 10% load gate before each run (Section 10.2)."
- **Problem:** The 10% gate and the 6.2-25.0% load are in the JSON. The absence of other benchmarks is not: it is recorded only in commit 6b0b19d's message and in reproducibility/README.md. The audit asked the authors to keep it only if they can attest it. The refined text keeps it twice without saying where it is recorded.

The fact that the earlier session "overlapped another benchmark" (JR p.28, OPM p.30) is supported by the data (load up to 97.6%).
- **Evidence:** compare-arb.json in 2026-10-07-windows-compare-single-quiet has settings.load_threshold = 10.0, per-sample load.pre_busy between 2.7 and 10.0, and run_busy between 6.2 and 25.0. It has no field recording other processes or benchmarks. The "five minutes below 8%" start condition is also only in the commit message. Commit 6b0b19d says: "The rerun started after five minutes below 8 % load with no other benchmark running". README line 89 says: "started after five minutes below 8 % load with no other benchmark". The earlier session's run_busy goes from 10.6 to 97.6, which supports "overlapped another benchmark".
- **Fix:** If the authors attest it, name the record. In §10.2: "The route-S session was started after five minutes below 8% load with no other benchmark running, as recorded in the repository's reproduction guide. Each run was gated at 10%; recorded load was 6.2-25.0%." If they cannot attest it, use only measured facts. In §10.2: "The route-S session gated each run at 10%; its recorded load was 6.2-25.0%." In §10.3: "Its rows in Table 8 come from a later session with a 10% load gate before each run (Section 10.2)."

### port-jr-2 (JR): §5.3 retry sentence not corrected; 'decided counts with the wrong indices fail immediately' is false when the other count is undetermined (d05-2 partly ported)

*Location:* p.11, §5.3, paragraph after Proposition 5.4 · *Area:* port-jr · *Verifier:* confirmed

- **Refined text:** Undetermined ordinary counts are retried once at c ± 3ρ with twice the precision; decided counts with the wrong indices fail immediately. Counts still undetermined after the retry also fail.
- **Problem:** Only the last sentence of change d05-2 was ported. The refined text keeps the original first sentence, which implies that only the undetermined count is retried and that a wrong decided count always fails at once. In the code, if either count is undetermined, both counts are recomputed at c±3ρ and 2P, and a wrong decided count paired with an undetermined one is not failed immediately. Change d05-2 (indexing-3) fixed exactly this.
- **Evidence:** main.cpp:544-549 (sturm_isolates): `for attempt<2 { … sturm_counts(co,{s_hi,s_lo},P,above); if (above[0]>=0 && above[1]>=0) { ok = (above[0]==l && above[1]==l+1); break; } }`. The decision is taken only when both counts are decided; otherwise both are recomputed. Aligned text: 'If either ordinary count is undetermined, both are retried once at $c\pm3\rho$ with twice the precision; otherwise decided counts with the wrong indices fail immediately.'
- **Fix:** Replace the first sentence with: "If either ordinary count is undetermined, both are retried once at $c\pm3\rho$ with twice the precision; otherwise decided counts with the wrong indices fail immediately." Keep "Counts still undetermined after the retry also fail."

### port-jr-3 (JR): Output format still shows one space before 'radius' (d02-2 missing, d02-3 only partly ported)

*Location:* p.3, §2.1 'A node line has the form …' and §2.2 verbatim listing · *Area:* port-jr · *Verifier:* confirmed

- **Refined text:** A node line has the form root[k] = X radius <= r; a weight line has the form weight[k] = W radius <= r … root[0] = 0.3 radius <= 5.01e-02 / weight[0] = 9e-01 radius <= 3.51e-02 / root[1] = -0.8 radius <= 2.15e-02 / weight[1] = 2e+00 radius <= 4.94e-01
- **Problem:** The listing is presented as verbatim program output, but the program prints two spaces before 'radius'. Changes d02-2 and d02-3 corrected the format line and the listing. Only the follow-on sentence of d02-3 ('and then a summary line ending with the status COMPLETE_ENCLOSURE') was ported.
- **Evidence:** main.cpp:1572/1587/1599 format '%s  radius <= %.2RUe' (two spaces); reproducibility/results/2026-10-07-windows/runs/tie-n2-d1.stdout.txt shows two spaces. Glyph positions in the refined PDF, p.3 (PyMuPDF rawdict): every listing line has exactly 1 space before 'radius' (dx = 8.87 pt = 2 × 4.43 pt monospace advance), identical to the original designed PDF. The aligned PDF has 'radius' as a separate span after a double space.
- **Fix:** In §2.1 write `\texttt{root[k] = X\ \ radius <= r}` and `\texttt{weight[k] = W\ \ radius <= r}`. In the §2.2 codeblock, put two spaces before 'radius' on all four lines, as in alignment.patch d02.

### port-jr-15 (JR): New §8.1 Supplement S1 paragraph cites [30, Section 9.3], but §1.2 and reference [30] still describe [30] as boundary-value material only (not a port item, observed while checking)

*Location:* p.20, §8.1 last paragraph; p.2, §1.2; p.32, reference [30] · *Area:* port-jr · *Verifier:* confirmed

- **Refined text:** The companion report [30, Section 9.3] supplies an additional small-order formulation audit as Supplement S1. … / §1.2: The boundary-value discretizations and Galerkin-pencil material are documented separately [30]. / [30] … Author-supplied manuscript on boundary correction, Galerkin pencils and predecessor symmetric-root experiments.
- **Problem:** This paragraph is new in the refined JR (it is in neither the original designed draft nor the aligned rebuild). It relies on [30] for a certificate-formula audit and on Supplement S1, while §1.2 and the [30] entry still say that [30] contains only boundary-value, pencil and predecessor material. A referee reading §1.2 and the reference list would not expect [30] to hold verification evidence for this paper. Supplement S1 is also not part of this submission.
- **Evidence:** The original designed text (text/designed_mu.txt) contains no 'Supplement' and no 'companion report'. The refined OPM text has '9.3. Independent reimplementation of the certificate formulas … An independent Python audit (Supplement S1)'. The refined JR §1.2 and [30] text is unchanged from the original.
- **Fix:** Make §1.2 and reference [30] state that [30] is the companion report that also contains the Supplement S1 formulation audit, for example by appending to §1.2 '…; its Section 9.3 and Supplement S1 contain an additional small-order formulation audit (Section 8.1)'. Change the [30] note to 'Companion report (v1.0.1): boundary correction, Galerkin pencils, predecessor symmetric-root experiments and the Supplement S1 formulation audit'. Alternatively, drop the §8.1 paragraph if S1 is not submitted with this article.

### VJR-1 (JR): En dashes systematically replaced by hyphens (title, abstract, keywords, metadata, ranges, name pairs, Table 5 placeholder)

*Location:* Throughout: p1 (title, abstract, keywords, §1), p2 (§1.1, §2), p5 (§3.1), p6 (§3.4), p7 (§4.1), p9 (Alg. 1), p12 (Alg. 2), p13 (§6.1), p14 (§6.2), p18 (§7.2), p20 (§8.1), p22 (§9.2), p24–p25 (§9.2, Table 5), p26–p30 (Table 7, §10.2, §10.3, Table 8 caption, §11), p31–p32 (reference titles); PDF metadata · *Area:* visual-jr · *Verifier:* confirmed

- **Refined text:** Title "Certified Gauss-Jacobi Nodes and Weights"; abstract "selected node-weight pairs", "2.2-3.7 times faster"; p2 "(Sections 5-6)", "(Sections 9-10)"; p5 "[22, Eqs. (3.5.33_1)-(3.5.33_2)]"; p6 "the Golub-Welsch identity"; p7 "mantissa-exponent conversion"; p9 "(6)-(8)"; p12 "(22)-(26)"; p13 "[22, Sections 5.4-5.5]"; p14 "The Christoffel-Darboux formula"; p20 "degree-2-8 grids", "Arb Gauss-Legendre"; p24 "0.52-0.65 seconds ... 3.2-6.1 seconds"; p25 "28.5-29.1, 33.0-38.9, 229-258 ...", "47.7-47.8 and 37.8-37.9"; p27 "83-104 milliseconds", "0.0-81.2%", "6.2-25.0%", "2.2-2.3 ... 3.8-4.1 ... 10-11"; p28 "2.2-3.7 ... 2.4-3.7 ... 0.95-1.26 ... 0.60-0.88"; Table 5 caption "a hyphen marks runs without printed weights", where the cells show "-"; refs [2],[4],[7],[9],[12],[13],[18],[20],[24] "Gauss-Legendre/Gauss-Jacobi".
- **Problem:** Every en dash written as "--" in the source now renders as a hyphen. This affects name pairs (Gauss–Jacobi, Gauss–Legendre, Golub–Welsch, Christoffel–Darboux), the node–weight compound, all numeric and cross-reference ranges, and the missing-value mark in Table 5. Only en dashes generated by BibTeX/natbib survive: bibliography page ranges such as 276–292 and compressed citations such as [12–15]. The result is inconsistent within the same page (p1: "2.2-3.7" next to "[12–15]"). It is a regression from the designed draft and the aligned rebuild. The title and the PDF /Title metadata are affected too.
- **Evidence:** Zoomed at 300 dpi (agents/refined-review/visual-jr/title.png, p24.png, p24tab.png): the title shows a hyphen, and the Table 5 R_w cells and the p24 ranges show short hyphens. Text counts: designed_mu.txt has 66 U+2013; jr_mu.txt has 22, all inside reference page ranges or \cite ranges. Designed p1 renders "Gauss–Jacobi" (designed-p01.png); designed p22 renders "–" in the Table 5 R_w cells. Aligned source uses "--", e.g. d01.tex:18 "Gauss--Jacobi", "node--weight", "2.2--3.7"; d08.tex:34 "-- marks runs without printed weights"; d10.tex:16 "Gauss--Legendre". PDF metadata: title 'JacobiRoots: Certified Gauss-Jacobi Nodes and Weights for Rational Parameters'.
- **Fix:** Restore "--" in the source wherever an en dash is meant:
- Name pairs: Gauss--Jacobi, Gauss--Legendre, Golub--Welsch, Christoffel--Darboux; also node--weight and mantissa--exponent.
- Numeric ranges: 2.2--3.7, 0.52--0.65, 28.5--29.1 and the rest.
- Cross-reference ranges: Sections~\ref{..}--\ref{..}, (\ref{eq6})--(\ref{eq8}), (22)--(26), Eqs.~(3.5.33\_1)--(3.5.33\_2), Sections 5.4--5.5, degree-2--8.
- Bibliography titles.
- Table 5: write "--" in the R_w cells and change the caption to "-- marks runs without printed weights".
- pdftitle: use a Unicode en dash, e.g. pdftitle={JacobiRoots: Certified Gauss–Jacobi Nodes ...}.
If a preprocessing step or a ligature/`--` filter caused the replacement, disable it rather than editing by hand.
- **Verifier's correction:** Evidence: designed_mu.txt has 74 U+2013 (not 66). Fix unchanged: restore -- for name pairs, compounds and numeric/cross-reference ranges; give the pdftitle a Unicode en dash. For Table 5, use -- in the R_w cells and change the caption to '-- marks runs without printed weights' (the refined caption reads 'a hyphen marks ...').

### VJR-4 (JR): Table 8 breaks two rows into the (1/3,−1/4) panel; k values lost their thin-space grouping

*Location:* pp. 28–29, Table 8 (and caption p28) · *Area:* visual-jr · *Verifier:* confirmed

- **Refined text:** p28 ends the table after "G 10 50 all ..." and "G 20 50 all ..." under "General parameters (α, β) = (1/3, −1/4)", followed by "Continued on the next page". p29 "Table 8. Completed comparisons (continued)." Rows: "L 10^6 50 k = 250000", "S 10^5 50 k = 50000", "S 10^6 30 k = 500000", "S 10^7 20 k = 5000000". Caption line 1 ends "L: Arb Gauss-Legendre; G:" with "author-written FLINT ..." on the next line.
- **Problem:** Our aligned rebuild set Table 8 on a single page (designed-aligned.pdf p28). The refined layout starts the longtable low on p28, so the second G panel splits after two rows. A reader comparing the two G panels must turn the page in mid-panel. The edit package and the aligned rebuild wrote grouped indices to match Table 5 (k = 250 000) and the v1.0.2 formatter output. The refined Table 8 prints k = 250000, 50000, 500000 and 5000000, while Table 5 prints 250 000, 500 000 and 5 000 000, so the two tables disagree. In the caption, "G:" is separated from its definition by a line break.
- **Evidence:** refined jr-p28.png/jr-p29.png. Aligned: designed-aligned.pdf p28 (rendered al-p28.png) shows the whole table on one page with "k = 250 000", "k = 50 000" and "k = 5 000 000". Route-S edit package §1.1: "Index format: the index is grouped with thin spaces, as in Table 5 and the v1.0.2 formatter. Write the existing L row as k = 250 000 to match" and "Consider [p] placement". CHANGES-designed.md line 302–303: the formatter wrote 'k=250\,000'. Table 5 (p23–24) shows "k = 250 000", "k = 500 000", "k = 5 000 000". The S-row values themselves match the package exactly.
- **Fix:** Set Table 8 as a one-page float. Either:
- \begin{table}[p] with a tabular instead of longtable, or
- \clearpage before it.
If a longtable must stay, put \nopagebreak inside each panel and \pagebreak[3] only before panel headers.

Use $k=250\,000$, $k=50\,000$, $k=500\,000$ and $k=5\,000\,000$; this is the paper_tables v1.0.2 output.

In the caption write "G:~author-written".

### VJR-5 (JR): Ragged-right fixes for Tables 1, 4 and 7 not carried over; stretched inter-word spacing returns

*Location:* p4 Table 1; p21 Table 4; p26 Table 7 · *Area:* visual-jr · *Verifier:* confirmed

- **Refined text:** Table 1 last row: "Invalid   input,   unavailable   output   file, normalization-range   refusal   with   -w,   or memory exhaustion." Table 4: "Boundary  count,  then  exact  standard", "Szegő  derivative  formula  using  the". Table 7: "Generic                    exact-" / "polynomial/verified", "User-written        counts        and", "One  pair  supported;  user  preci-".
- **Problem:** Narrow p-columns are fully justified, which opens wide rivers and forces word splits ("certi-fied", "re-currence", "di-rected", "ev-ery", "exam-ples"). Our aligned rebuild had fixed exactly this in Tables 1, 4 and 7 with >{\raggedright\arraybackslash}p{..}, in response to audit finding cross_doc-16. The fix was not ported.
- **Evidence:** refined jr-p04.png, jr-p21.png, jr-p26.png. CHANGES-designed.md line 42 (Table 1: >{\raggedright\arraybackslash}p{7.3cm}), lines 213–214 (Table 4: 'The baseline render shows stretched justification, e.g. Szegő derivative formula using the'), line 287 and diff line 943 (Table 7 ragged columns). Aligned render al-p26.png shows Table 7 evenly spaced: "Generic exact-polynomial/verified eigenvalue routes" on clean lines.
- **Fix:** Apply the aligned column specs:
- Table 1: \begin{tabular}{@{}l l >{\raggedright\arraybackslash}p{7.3cm} r@{}}
- Table 4: \begin{tabular}{@{}>{\raggedright\arraybackslash}p{74pt}>{\raggedright\arraybackslash}p{171pt}>{\raggedright\arraybackslash}p{182pt}@{}}
- Table 7: \begin{tabular}{>{\raggedright\arraybackslash}p{4.27cm} >{\raggedright\arraybackslash}p{5.15cm} >{\raggedright\arraybackslash}p{5.98cm}}

### VJR-15 (JR): Title block has no affiliations, e-mail addresses or ORCIDs

*Location:* p1 title block · *Area:* visual-jr · *Verifier:* confirmed

- **Refined text:** "Tamaz Vashakmadze and Revaz Chikashua"
- **Problem:** A TOMS-style submission needs each author's affiliation and a corresponding-author e-mail (acmart \affiliation and \email). Neither appears on the title page or in the footer. The omission is inherited from the designed draft.
- **Evidence:** jr-p01.png; designed-p01.png identical.
- **Fix:** Add \affiliation{\institution{Ivane Javakhishvili Tbilisi State University}\city{Tbilisi}\country{Georgia}} (or the correct institutions), an \email for the corresponding author, and ORCIDs if available.

### algo-opm-1 (OPM): Prop. 5 reverts m_G to m, contradicting the paper's own notation convention

*Location:* p. 13, §5.5, Proposition 5 (second sentence) · *Area:* algo-opm · *Verifier:* confirmed

- **Refined text:** In the equal-parameter case it is sufficient that m = ⌊n/2⌋ residual intervals be strictly positive, ordered, and pairwise disjoint;
- **Problem:** §2 of the same refined draft (p. 4) reserves m: "The Legendre degree m is local to (1), (2), the derivation of (8), (76), and Section 9.6; the parity factorization instead uses m_G = ⌊n/2⌋." Proposition 5 now uses a bare m for ⌊n/2⌋, which is outside that list, so the convention is broken. This regresses aligned fix cross_doc-6. The aligned source v5/chunks/v04.tex:135 reads $m_G=\lfloor n/2\rfloor$, and CHANGES-v5.md:88-89 records the reason. §8 (q_n = x^ε G_{m_G}(x^2)) and Appendix A in the refined draft still use m_G, so §5.5 is the only inconsistent place. The mathematics is unaffected.
- **Evidence:** refined opm_mu.txt line 976 (p. 13): 'sufficient that 𝑚= ⌊𝑛/2⌋'; line 222-223 (p. 4): 'the parity factorization instead uses 𝑚𝐺= ⌊𝑛/2⌋'; opm_vs_aligned.txt diff entry '[replace] ...parameter case it is sufficient that ORIG: mG NEW: m'; page image opm-p13.png shows 'm = ⌊n/2⌋'.
- **Fix:** In Proposition 5 write "it is sufficient that $m_G=\lfloor n/2\rfloor$ residual intervals be strictly positive, ordered, and pairwise disjoint". If the authors prefer no symbol at all, use "the ⌊n/2⌋ positive residual intervals be strictly positive, ordered, and pairwise disjoint" instead.
- **Verifier's correction:** Title: 'Prop. 5 uses m for ⌊n/2⌋; the ported §2 convention reserves m_G (aligned fix cross_doc-6 not ported)'. Fix as proposed: 'it is sufficient that $m_G=\lfloor n/2\rfloor$ residual intervals be strictly positive, ordered, and pairwise disjoint'.

### algo-opm-4 (OPM): Exit-code sentence: 'an unsuccessful status gives 1' ignores the exit-2 override

*Location:* p. 17, §5.10, last paragraph · *Area:* algo-opm · *Verifier:* partially_confirmed

- **Refined text:** Only a successful status gives exit code 0; an unsuccessful status gives 1. Exit code 2 reports invalid input, an output file that cannot be written, a failed write to it or to standard output, memory exhaustion, or the refusal of Section 5.7; a write failure can follow a successful certification.
- **Problem:** In the code the status-derived code is overridden by any later output failure, whatever the status. A failed write to standard output after an unsuccessful run therefore exits with 2, not 1. The sentence as written implies that an unsuccessful status always gives 1, and that a write failure (exit 2) can only follow a success.
- **Evidence:** main.cpp:1560 'int rc = ok ? 0 : 1;'; main.cpp:1606 and 1615 set rc = 2 on -o open/write failure (the file is written only when ok); main.cpp:1678 'if (fflush(stdout) != 0 || ferror(stdout)) { ... rc = 2; }' runs for every status.
- **Fix:** Replace with: "Only a successful status gives exit code 0; otherwise the exit code is 1 unless one of the following conditions forces 2. Exit code 2 reports invalid input, an output file that cannot be written, a failed write to it or to standard output, memory exhaustion, or the refusal of Section 5.7; a write failure can follow a successful or an unsuccessful certification."
- **Verifier's correction:** Replace with: 'Only a successful status gives exit code 0; otherwise the exit code is 1, unless one of the following forces 2. Exit code 2 reports invalid input, an output file that cannot be written, a failed write to it or to standard output, memory exhaustion, or the refusal of Section 5.7; a failed write to standard output gives 2 whatever the status, and a failed write to the output file can follow only a successful certification.' Apply the same change to the aligned v05.tex:104.

### cross-2 (OPM): Same L/G Python-overhead quantity given as 83-97 ms (OPM) and 83-104 ms (JR); data gives 83.4-103.5 ms

*Location:* OPM p.28 §9.5 'What is timed', para 2; JR p.27 §10.2 para 2 · *Area:* cross · *Verifier:* confirmed

- **Refined text:** OPM: "The Python worker added approximately 83-97 ms for interpreter setup, imports and teardown, plus exact rounding checks (at most 0.14 s per case) and, for route S at n≥10^6, 0.1-1.5 s of worker setup." JR: "for routes L and G their whole-process time exceeded it by 83-104 milliseconds per case."
- **Problem:** Both drafts describe the same 24-case L/G session (results/2026-10-07-windows-compare) but give different ranges. OPM's upper bound is too low. OPM's "0.1-1.5 s of worker setup" is also mislabelled: it is unattributed in-worker time after the computation (audit finding comparisons-8). The aligned v5 rebuild did not fix this, so the error is inherited rather than newly introduced.
- **Evidence:** From compare-arb.json medians, alt_wall − alt_compute − alt_exact_checks over the 24 L/G cases is 0.08338-0.10348 s; the maximum is G (1/2,−1/3) at n=400, d=50. The maximum alt_exact_checks is 0.1389 s, which matches "0.14 s". For S at n≥10^6 in the -single session, the excess is 0.231/0.241/1.589 s, which matches 0.1-1.5 s after subtracting about 0.1 s. Audit findings line 205-210 (comparisons-8) and CHANGES-designed line 341 ("83.4-103.5 ms").
- **Fix:** In OPM §9.5, write: "Outside the timed in-process work, the Python worker spent about 83-104 ms per L/G case on interpreter start-up, imports and teardown. The exact rounding checks took at most 0.14 s per case. For route S at n≥10^6, a further 0.1-1.5 s of unattributed in-worker time followed the computation."
- **Verifier's correction:** In OPM §9.5, write: "Outside the timed in-process work, the Python worker spent about 83-104 ms per L/G case on interpreter start-up, imports, route G's FLINT interface loading and teardown; exact rounding checks took at most 0.14 s per case; for route S at n≥10^6 a further 0.1-1.5 s of unattributed in-worker time followed the computation."

### cross-3 (OPM): Route S is called 'user-written' in OPM but 'author-written ... with the machinery of the reference checker' in JR

*Location:* OPM p.1 abstract; p.3 Table 1 row 'User-written Arb route S'; p.4 §1.3; p.28 §9.5; p.29 Table 6 caption; JR p.1 abstract; p.27 §10.2 · *Area:* cross · *Verifier:* partially_confirmed

- **Refined text:** OPM abstract: "... and a user-written selected-node route ..."; Table 6 caption: "S*: user-written selected-node Arb route". JR §10.2: "Route S, written by the authors in Python on python-flint with the machinery of the reference checker (Section 8.2) ..."; JR abstract: "an author-written Python route on Arb".
- **Problem:** The two drafts describe the same comparator differently. JR's wording is accurate: route S is the authors' own code and reuses the checker's Reference machinery (compare_arb.py calls ref.locate and ref.side from arb_reference). OPM's "user-written" suggests a third-party or neutral user implementation and hides that the comparator shares code with the independent checker.
- **Evidence:** reproducibility/compare_arb.py lines 1375-1430 (route S calls ref.locate, ref.side and ref.weight from arb_reference); JR text line 2124-2125.
- **Fix:** In OPM, replace "user-written" with "author-written" throughout (abstract, Table 1, §1.3, §9.5, Table 6 caption). Add to §9.5: "Route S was written by the authors on python-flint and reuses the reference checker's counting and weight code."
- **Verifier's correction:** Use "author-written" in both drafts, including JR Table 7 and the OPM abstract, Table 1, §1.3, §9.5 and the Table 6 caption. Add to OPM §9.5: "Route S was written by the authors on python-flint and reuses the reference checker's counting, locating and weight code."

### cross-7 (OPM): Uneven load disclosure: OPM calls only the S rows exploratory and never says the L/G and native runs saw comparable load

*Location:* OPM p.28 §9.5 'What is timed'; p.30 'Selected-node route: exploratory timings'; p.25 Table 5 caption; JR p.22 §9.1, p.27 §10.2 · *Area:* cross · *Verifier:* partially_confirmed

- **Refined text:** OPM: "The saved S timings overlapped another benchmark. Reported load reached 59%, and briefly 98% for d=10^4 ... the S rows are therefore exploratory" and "Runs started after measured system load fell below 15% of 16 logical CPUs; this gate did not control load during execution." JR: "their recorded load during the runs was 0.0-81.2%" (L/G) and "Native runs were not load-gated".
- **Problem:** JR discloses two facts that OPM omits. The L/G session recorded in-run load up to 81.2%, higher than the 59% that OPM cites to classify the S rows as exploratory. The native Table 5 runs were not load-gated at all. OPM's standard for calling a session exploratory is therefore not applied consistently across the two drafts.
- **Evidence:** compare-arb.json run_busy_range over the 24 L/G cases is [0.0, 81.2]; the maximum is in G (1/3,−1/4) n=20, and G n=100, d=16 reaches 43.6. In compare-single, S has max 59.3 at n=10^7 and 97.6 at d=10^4.
- **Fix:** Add to OPM §9.5: "In the L/G session the recorded load during runs was 0.0-81.2%. The S session additionally overlapped another benchmark." Add to the OPM Table 5 caption or §9.4: "Native runs were not load-gated."
- **Verifier's correction:** OPM omits two load facts that JR reports. Add to OPM §9.5: "In the L/G session the recorded load during runs, including the measured process, was 0.0-81.2%; the S session additionally overlapped another benchmark." Add to the Table 5 caption or §9.4: "Native runs were not load-gated."

### cross-9 (OPM): OPM's exit-code list omits the uncaught std::length_error abort that JR documents

*Location:* OPM p.17 §5.10 last paragraph; JR p.19-20 §7.3 · *Area:* cross · *Verifier:* confirmed

- **Refined text:** OPM: "Exit code 2 reports invalid input, an output file that cannot be written, a failed write to it or to standard output, memory exhaustion, or the refusal of Section 5.7". JR: "With a 64-bit long, however, the degree bound exceeds the C++ library's vector size limit of about 1.15·10^18; a larger degree that reaches the binary64 start arrays aborts through an uncaught std::length_error."
- **Problem:** The two drafts describe the same binary differently. OPM implies that every resource failure ends with exit code 2. JR correctly notes an abort path outside the exit-code contract.
- **Evidence:** main.cpp line 1212: N_MAX = LONG_MAX/4. main.cpp line 1688 catches only std::bad_alloc, so std::length_error is not caught.
- **Fix:** Append to OPM §5.10: "With a 64-bit long, a degree above the C++ vector size limit (about 1.15·10^18) aborts through an uncaught std::length_error instead of returning exit code 2."
- **Verifier's correction:** Append to OPM §5.10: "With a 64-bit long, the degree bound ⌊LONG_MAX/4⌋ exceeds the C++ vector size limit of about 1.15·10^18; a larger degree that reaches the binary64 start arrays aborts through an uncaught std::length_error instead of returning exit code 2." Also state the platform-dependent degree bound (536,870,911 with a 32-bit long).

### EV-4 (OPM): OPM §9.4 again speaks of '10^4-digit cases' in the plural; only one native run requests 10^4 digits (regression of an aligned edit)

*Location:* OPM p.25 §9.4 'Native results', first paragraph · *Area:* evidence · *Verifier:* partially_confirmed

- **Refined text:** "The complete-rule maximum is n = 10^4; selected pairs reach n = 10^7; requests of 10^4 digits occur in separate smaller-order cases."
- **Problem:** Only gen-50-k0-d10000 uses -d 10000. The other high-precision runs use d=1000 (three runs) and d=5000 (one run). The aligned rebuild fixed this (empirical-9) by writing 'requests through 10^4 digits'; the refined OPM restored the original 'of'.
- **Evidence:** windows/native-results.json args: only '-n 50 -a 1/3 -b -1/4 -k 0 -d 10000 -w'. The opm_vs_aligned.txt word diff shows '[replace] ... requests ORIG: through NEW: of'.
- **Fix:** Replace with: "requests through 10^4 digits occur in separate smaller-order cases" (or "the single 10^4-digit request uses n = 50").
- **Verifier's correction:** OPM §9.4 (p.25) keeps v5's "requests of 10^4 digits occur in separate smaller-order cases" (aligned edit not ported). Only one run (n=50) requests 10^4 digits, and the abstract already says 'through'. Fix: "requests through 10^4 digits occur in separate smaller-order cases".

### EV-5 (OPM): OPM's sweep description says 'seven with a negative sum'; 25 sweep pairs have α+β<0, and the seven are those with α+β+1<0 (regression of an aligned edit)

*Location:* OPM p.27 §9.4 'Normalization sweep', second paragraph · *Area:* evidence · *Verifier:* partially_confirmed

- **Refined text:** "The sweep includes seven pairs with α + β + 1 = 0 (six using log-gamma), seven with a negative sum, integers and half-integers above 2^16, ..."
- **Problem:** The count is wrong for 'negative sum': 25 of the 105 pairs have α+β<0. The figure 7 is the count with α+β+1<0, the 's+1<0' log-gamma branch. The aligned rebuild had 'seven with α+β+1<0'; the refined text reverted it.
- **Evidence:** windows-sweep/normalization-sweep.json, recomputed from cases[].alpha/beta: s<0 for 25 pairs, s+1<0 for 7, s+1=0 for 7. summary.lngamma_features 's+1<0' cases = 7. The opm_vs_aligned.txt diff shows 'ORIG: α + β + 1 < 0  NEW: a negative sum'.
- **Fix:** Replace "seven with a negative sum" with "seven with α + β + 1 < 0".
- **Verifier's correction:** OPM §9.4 (p.27) keeps v5's "seven with a negative sum". 25 sweep pairs have α+β<0, and the seven are those with α+β+1<0. Fix: "seven with α + β + 1 < 0".

### EV-6 (OPM): OPM's worker-overhead figures are inexact: '83–97 ms' understates the maximum, '0.1–1.5 s of worker setup' is not setup, and 12.6 ms is the L/G-session baseline only

*Location:* OPM p.28 §9.5 'What is timed', last paragraph · *Area:* evidence · *Verifier:* partially_confirmed

- **Refined text:** "The trivial JacobiRoots process took 12.6 ms. The Python worker added approximately 83-97 ms for interpreter setup, imports and teardown, plus exact rounding checks (at most 0.14 s per case) and, for route S at n≥10^6, 0.1-1.5 s of worker setup."
- **Problem:** Summing the median interpreter start, harness import, import flint, ctypes and teardown gives 83.0–99.7 ms over the L/G cases and 86.5–95.9 ms for S*. Process − compute − exact gives 83.4–103.5 ms for L/G. The 0.128/0.134/1.48 s for S* at n≥10^6 is other_in_worker, measured after the route function returns (most likely freeing the coefficient cache), not setup. The S* rows come from a session whose trivial JacobiRoots baseline was 13.0 ms, not 12.6 ms. This is earlier finding comparisons-8, still unfixed.
- **Evidence:** windows-compare/compare-arb.json medians.alt_breakdown: maximum component sum 99.7 ms (G-a1/2-b-1/3-n400-d50). windows-compare-single/compare-arb.json: other_in_worker 127.5, 133.7 and 1482.3 ms for the n=10^6, 10^6 and 10^7 cases; baselines.jacobiroots_trivial.median 0.01302 s (L/G session 0.01263 s). Exact checks reach at most 0.139 s (L n=1000, d=1000), so 'at most 0.14 s' is correct.
- **Fix:** Replace with: "The trivial JacobiRoots process took 12.6 ms in the L/G session and 13.0 ms in the S* session. The Python worker added about 83–100 ms for interpreter start-up, imports and teardown, plus exact rounding checks (at most 0.14 s per case); for route S at n ≥ 10^6 a further 0.1–1.5 s of unattributed in-worker time followed the computation, most likely the release of the coefficient cache."
- **Verifier's correction:** Replace with: "The trivial JacobiRoots process took 12.6 ms (13.0 ms in the S* session). The Python worker added about 83–100 ms for interpreter start-up, imports and teardown, plus exact rounding checks (at most 0.14 s per case); for route S at n ≥ 10^6, a further 0.1–1.5 s of in-worker time fell outside the timed phases."

### EV-8 (OPM): OPM's retained predecessor data (Appendix B, Tables 2, 3 and 7) come from a 'v3' report that has no bibliographic entry

*Location:* OPM p.2 §1.2; §6–8 (Tables 2, 3); p.30–31 §9.6 and Table 7; p.33 Appendix B and Table B.1; Declarations · *Area:* evidence · *Verifier:* confirmed

- **Refined text:** §1.2: "The Poisson and algebraic checks, the Graeffe and parameter-to-pencil experiments, and the symmetric-root and million-degree Legendre data in Appendix B are predecessor results from the authors' earlier report, v3." Declarations: "Predecessor records are distinct from this native release and are identified in the supplementary record."
- **Problem:** The 'retained' labels are present and correct. However, the source of every number in Appendix B and Tables 2, 3 and 7 is not cited, and no 'supplementary record' identifying v3 exists in the references, the repository or Supplement S1's file list. Examples are Table B.1 (8/8 cases, timings 1.4/8.4 s), the residual radius 5.4×10^-999, the Arb radius 1.4×10^-1011 and the 1205-decimal Table 7 bounds. This is earlier finding gap-citations-6 / math_pencil-3.
- **Evidence:** OPM references [1]–[47] contain no v3 entry. `git log --all` contains no v3 report or Table B.1/Table 7 data.
- **Fix:** Add a reference, e.g. "[48] T. Vashakmadze and R. Chikashua, Orthogonal-polynomial methods ..., report version 3, <date>, archived as <identifier>". Cite it at each 'v3' mention (§1.2, §6–8, §9.6, Appendix B), and change the Declarations sentence to "Predecessor records are identified in [48]."

### NOPM-3 (OPM): Wrong citation [33] attached to MPFR log-gamma; DLMF Eq. 18.9.15 citation dropped

*Location:* p27, §9.4 "Independent reference check" · *Area:* new-opm · *Verifier:* partially_confirmed

- **Refined text:** "The derivative is evaluated through the (α + 1, β + 1) family and gamma values through Arb, rather than through node products, eigenvector bounds, or MPFR log-gamma [33]."
- **Problem:** Reference [33] is Szegő, Orthogonal Polynomials, which is not a source for MPFR log-gamma. As placed, the citation attributes the MPFR routine to Szegő. At the same time the aligned citation for the derivative identity, [5], Eq. 18.9.15 (DLMF, d/dx P_n^(α,β) = ½(n+α+β+1)P_{n-1}^(α+1,β+1)), was removed. This regresses an alignment fix and introduces a misattributed reference.
- **Evidence:** Refined reference list p35: "[33] Gábor Szegő. Orthogonal Polynomials ...". MPFR is [38], [39]. The aligned text (CHANGES-v5.md line 181) reads "The derivative is evaluated through the $(\alpha+1,\beta+1)$ family \cite{r5}, Eq.~18.9.15, and gamma values through Arb, rather than through node products, eigenvector bounds, or MPFR log-gamma." The page-image clip of p27 confirms "MPFR log-gamma [33]".
- **Fix:** Replace the sentence with "The derivative is evaluated through the (α+1, β+1) family [5], Eq. 18.9.15, and gamma values through Arb, rather than through node products, eigenvector bounds, or MPFR log-gamma [38], [39]."
- **Verifier's correction:** Unported alignment fix: the original v5 citation [33] still sits after 'MPFR log-gamma', and the DLMF pointer for the derivative identity is missing. Fix: 'The derivative is evaluated through the (α+1, β+1) family [5], Eq. 18.9.15, and gamma values through Arb, rather than through node products, eigenvector bounds, or MPFR log-gamma.' Add '[38], [39]' after MPFR log-gamma, or drop the citation there.

### NOPM-4 (OPM): "seven with a negative sum" contradicts the sweep data (25 pairs have α+β<0)

*Location:* p27, §9.4 "Normalization sweep" · *Area:* new-opm · *Verifier:* partially_confirmed

- **Refined text:** "The sweep includes seven pairs with α + β + 1 = 0 (six using log-gamma), seven with a negative sum, integers and half-integers above 2^16, ..."
- **Problem:** The refined version reverts the aligned wording "α+β+1<0" to "a negative sum". Read naturally, "negative sum" means α+β<0, and 25 sweep pairs satisfy that, not seven. Seven is the count of pairs with α+β+1<0. This regresses a fix of a data mismatch.
- **Evidence:** reproducibility/results/2026-10-07-windows-sweep/normalization-sweep.json has 105 distinct pairs: α+β+1=0 in 7, α+β+1<0 in 7, α+β<0 in 25 (computed with fractions from the alpha/beta fields). Aligned text (CHANGES-v5.md line 644): "seven with $\alpha+\beta+1<0$".
- **Fix:** Write "seven with α + β + 1 < 0".
- **Verifier's correction:** Write 'seven with α + β + 1 < 0' (ambiguous wording carried over from v5; the aligned fix was not ported).

### NOPM-5 (OPM): Proposition 5 uses m for ⌊n/2⌋, contradicting the §2 notation (m_G)

*Location:* p13, §5.5 Proposition 5; cf. p4 §2 · *Area:* new-opm · *Verifier:* confirmed

- **Refined text:** p13: "In the equal-parameter case it is sufficient that m = ⌊n/2⌋ residual intervals be strictly positive, ordered, and pairwise disjoint"; p4: "The Legendre degree m is local to (1), (2), the derivation of (8), (76), and Section 9.6; the parity factorization instead uses m_G = ⌊n/2⌋."
- **Problem:** §2 reserves m for the Legendre degree in listed places and names ⌊n/2⌋ m_G. Proposition 5 is not among the listed places, yet it uses m for ⌊n/2⌋. The aligned fix (m_G) was reverted, so the §2 notation statement is now false.
- **Evidence:** CHANGES-v5.md line 88 (aligned edit): "it is sufficient that $m_G=\lfloor n/2\rfloor$ residual intervals be strictly positive". Refined §8 (78) and Appendix A use m_G (opm_mu.txt lines 1683-1687, 2974).
- **Fix:** In Proposition 5 write "it is sufficient that m_G = ⌊n/2⌋ residual intervals be strictly positive, ordered, and pairwise disjoint".
- **Verifier's correction:** Write 'it is sufficient that m_G = ⌊n/2⌋ residual intervals be strictly positive, ordered, and pairwise disjoint'.

### OI-11 (OPM): Predecessor report v3 and the "supplementary record" are uncited and unavailable

*Location:* OPM p.2 §1.2; p.33 Appendix B and Declarations · *Area:* open-items · *Verifier:* confirmed

- **Refined text:** §1.2: "... are predecessor results from the authors' earlier report, v3." Declarations: "Predecessor records are distinct from this native release and are identified in the supplementary record."
- **Problem:** Tables 2, 3, 7 and B.1 rest on "v3", which has no reference entry. The "supplementary record" that supposedly identifies the predecessor records is not defined anywhere and does not exist: no S1 exists, and the repository holds no v3 records. A reader or editor cannot locate the source of the retained results, and an editor may ask whether v3 was itself published.
- **Evidence:** A grep of opm_mu.txt for v3 finds only in-text mentions (lines 85, 1663, 1693, 1747, 1753, 3004-3009) and no bibliography entry. A repository search finds no v3 report or supplementary record.
- **Fix:** Add a reference, for example: "[48] T. Vashakmadze and R. Chikashua. Orthogonal-polynomial methods ..., version 3 (unpublished report, <date>), available as supplementary material." Cite it in §1.2 and Appendix B. Then either include v3 and its records in the supplement or state "available from the authors on request". Replace "identified in the supplementary record" with the actual location.

### port-opm-1 (OPM): Bruns angle not renamed: theta_{k+1} still clashes with the Section 2 theta declaration (change v04-16 missing)

*Location:* p.13, Section 5.5, sentence before eq. (45); also Section 2 notation paragraph, p.4 · *Area:* port-opm · *Verifier:* partially_confirmed

- **Refined text:** "With the zero-based convention ξ_k = cos θ_{k+1}, it reads" (p.13). Section 2 (p.4): "... λ for a Gegenbauer parameter, and θ for the numerical value of the formal parameter t."
- **Problem:** Change v04-16 renamed the Bruns angle to vartheta_{k+1} because Section 2 reserves theta for the numerical value of the formal parameter t, which Sections 7 and 9.6 use as theta = P_m(1/3). The refined draft keeps theta_{k+1}. It also dropped the Section 2 qualifier that would have covered this case (see port-opm-2). Section 2 therefore makes a notation claim that Section 5.5 breaks. The aligned build fixed this, so the issue has come back.
- **Evidence:** CHANGES-v5.md v04-16, intended text: "With the zero-based convention $\xi_k=\cos\vartheta_{k+1}$, it reads". In the refined text (opm_mu.txt line 1001) the glyph is U+1D703 (math italic theta), not U+1D717 (vartheta). The rendered page opm-p13.png shows an ordinary θ. Theta is used as the parameter value at lines 1559-1573 and 2861-2892 (Section 7 and Section 9.6).
- **Fix:** In Section 5.5, replace "$\xi_k=\cos\theta_{k+1}$" with "$\xi_k=\cos\vartheta_{k+1}$". The angle is used only in that sentence, so nothing else changes.
- **Verifier's correction:** Minor, not ported (not a regression; the refined text is identical to v5). In Section 5.5, p.13, change "$\xi_k=\cos\theta_{k+1}$" to "$\xi_k=\cos\vartheta_{k+1}$". This makes the Section 2 declaration of θ (the numerical value of t) hold without exception.

### port-opm-3 (OPM): Proposition 5 reverted to m = floor(n/2), contradicting Section 2's m_G (change v04-13 missing)

*Location:* p.13, Section 5.5, Proposition 5 · *Area:* port-opm · *Verifier:* partially_confirmed

- **Refined text:** "In the equal-parameter case it is sufficient that m = ⌊n/2⌋ residual intervals be strictly positive, ordered, and pairwise disjoint;"
- **Problem:** Section 2 of the refined draft (p.4) says: "The Legendre degree m is local to (1), (2), the derivation of (8), (76), and Section 9.6; the parity factorization instead uses m_G = ⌊n/2⌋." Eq. (78) and Appendix A use m_G. Proposition 5 still writes m = ⌊n/2⌋, which contradicts that declaration. The aligned build had fixed this, so the issue has come back.
- **Evidence:** CHANGES-v5.md v04-13, intended text: "it is sufficient that $m_G=\lfloor n/2\rfloor$ residual intervals be strictly positive". opm_vs_aligned.txt: "[replace] ...parameter case it is sufficient that ORIG: mG NEW: m". The rendered page opm-p13.png shows "m = ⌊n/2⌋". Refined Section 2 at opm_mu.txt lines 222-223, and eq. (78) on p.22 uses m_G.
- **Fix:** In Proposition 5, replace "$m=\lfloor n/2\rfloor$" with "$m_G=\lfloor n/2\rfloor$".
- **Verifier's correction:** Minor, not ported. In Proposition 5 (p.13), replace "$m=\lfloor n/2\rfloor$" with "$m_G=\lfloor n/2\rfloor$".

### port-opm-4 (OPM): "requests of 10^4 digits" not changed to "through" (change v08-2 missing)

*Location:* p.25, Section 9.4 'Native results', first paragraph · *Area:* port-opm · *Verifier:* confirmed

- **Refined text:** "The complete-rule maximum is n = 10^4; selected pairs reach n = 10^7; requests of 10^4 digits occur in separate smaller-order cases."
- **Problem:** The plural "requests of 10^4 digits ... cases" suggests several runs at d = 10^4. Only one run (gen-50-k0-d10000) uses d = 10000; the others use d = 1000 (three cases) or d = 5000 (one case). The aligned edit and the refined abstract both say "through".
- **Evidence:** CHANGES-v5.md v08-2: "requests [-of-]{+through+} $10^4$ digits". The grounding is windows/native-results.json. opm_vs_aligned.txt: "[replace] ...reach n = 107 ; requests ORIG: through NEW: of". The refined abstract (p.1) says "in separate cases, requests through 10^4 digits".
- **Fix:** Replace "requests of $10^4$ digits occur in separate smaller-order cases" with "requests through $10^4$ digits occur in separate smaller-order cases".
- **Verifier's correction:** Replace "requests of $10^4$ digits" with "requests through $10^4$ digits".

### port-opm-5 (OPM): Normalization sweep still says "a negative sum" (change v08-8 missing)

*Location:* p.27, Section 9.4 'Normalization sweep', second paragraph · *Area:* port-opm · *Verifier:* confirmed

- **Refined text:** "The sweep includes seven pairs with α + β + 1 = 0 (six using log-gamma), seven with a negative sum, integers and half-integers above 2^16, ..."
- **Problem:** "a negative sum" is ambiguous. If it means s = α+β < 0, the count would include the seven pairs with α+β+1 = 0 and other pairs with −1 < s < 0, so it would not be seven. The saved evidence counts seven cases with s+1 < 0, which is the aligned wording.
- **Evidence:** CHANGES-v5.md v08-8: "seven with [-a negative sum,-]{+$\alpha+\beta+1<0$,+}". The grounding is results/2026-10-07-windows-sweep/normalization-sweep.json summary.lngamma_features: 's+1<0' 7 cases, 's+1=0' 6 cases plus 1 closed-form. opm_vs_aligned.txt: "[replace] ...seven with ORIG: α + β + 1 < 0 NEW: a negative sum".
- **Fix:** Replace "seven with a negative sum," with "seven with $\alpha+\beta+1<0$,".
- **Verifier's correction:** Replace "seven with a negative sum," with "seven with $\alpha+\beta+1<0$,".

### port-opm-9 (OPM): Status sentence lost "or weight" (change v05-11 partly ported)

*Location:* p.18, Section 5.10, paragraph 'If nodes are certified but a weight is not' · *Area:* port-opm · *Verifier:* confirmed

- **Refined text:** "No weights are computed before the node indices are proved. The status is attached to the whole run, not to each root line; diagnostics identify a limited number of failed nodes and summarize further failures."
- **Problem:** The rest of v05-11 was ported verbatim (radius form, undecided, the first five undecided weights named on stderr). The final clause dropped "or weight". Weight lines carry no status either: a WEIGHTS_NOT_CERTIFIED status applies to the whole run, and a wide weight is printed in the same form as a certified one. As printed, the text implies only root lines lack a status.
- **Evidence:** CHANGES-v5.md v05-11: "not to each root {+or weight+} line". The code prints weight lines at main.cpp:1569-1572 without a per-line status, and sets the status at 1550-1559. opm_vs_aligned.txt: "[delete] ...run , not to each root ORIG: or weight".
- **Fix:** Replace "not to each root line;" with "not to each root or weight line;".
- **Verifier's correction:** Replace "not to each root line;" with "not to each root or weight line;".

### port-opm-10 (OPM): varrho in eq. (27) ported without naming it ("the spectral-radius condition" dropped; change v03-1 partly ported)

*Location:* p.9, Section 4.4, last paragraph, eq. (27) · *Area:* port-opm · *Verifier:* confirmed

- **Refined text:** "For any proposed stationary split K = B + R, convergence from every initial vector still requires ϱ(B^{-1}R) < 1. (27)"
- **Problem:** The symbol change ρ → ϱ was ported, as the rendered page confirms. The words "the spectral-radius condition" that define the new symbol were dropped. ϱ is now undefined both here and in the Section 2 notation paragraph. That definition was the reason for the change, since ρ is the residual radius in Section 5.
- **Evidence:** CHANGES-v5.md v03-1 and word diff: "still requires {+the spectral-radius condition+}". opm_vs_aligned.txt: "[delete] ...from every initial vector still requires ORIG: the spectral - radius condition". The rendered page opm-p09.png shows ϱ with no definition.
- **Fix:** Replace "convergence from every initial vector still requires" with "convergence from every initial vector still requires the spectral-radius condition".
- **Verifier's correction:** Replace "convergence from every initial vector still requires" with "convergence from every initial vector still requires the spectral-radius condition".

### VO-1 (OPM): En dashes systematically replaced by hyphens (name pairs, ranges, title separator)

*Location:* Throughout: p1 (abstract, keywords), p2 §1.1–1.2, p3 Table 1, p4 §1.3, p6 §3.2, p8 §4.2–4.3, p9 §5 heading, p10 §5.2, p11 §5.3, p14–p20, p22 §8/§9.1, p24 Table 4, p25, p27–p31, p33 · *Area:* visual-opm · *Verifier:* confirmed

- **Refined text:** p9 heading: "5. Certified general Jacobi nodes and Gauss-Jacobi weights"; p1: "selected node-weight pairs", "Gauss-Legendre routines", "Keywords: Legendre-Galerkin method; ... Gauss-Jacobi quadrature"; p2: "reported in Sections 9.4-9.5"; p3 Table 1: "Yes; 12-19 passes in measured cases"; p6: "odd-odd, odd-even, even-odd, and even-even"; p8: "matrix-vector", "reaction-diffusion", "Weighted Cauchy-Schwarz gives"; p10: "Eqs. 3.5.33_1-3.5.33_2"; p11: "Sections 5.4-5.6"; p14: "Golub-Welsch identity"; p15: "Christoffel-Darboux" (x2); p17: "form (57)-(58)"; p18: "Sections 3-4", "Faddeev-LeVerrier"; p19: "The entries in (7)-(8)"; p20: "determinant-adjugate", "Preparata-Sarwate"; p22: "Dandelin-Lobachevsky-Graeffe", "(Sections 1.1-1.2)", "(14)-(15): 96-point Gauss-Legendre"; p24 Table 4: "Parameter-order cases"; p27: "0.5-0.65 s"; p28: "28.5-29.1 s ..., 33-38.9 s ..., 229-258 s ..., 54.3-71.5 s ..., 43.6-50.5 s ..., 49.3-64.5 s", "83-97 ms", "0.1-1.5 s"; p30: "40.4-41.8 ms ... 444-450 ms ... 158-161 ms and 4.49-4.82 s", "12-13 O(n) passes", "Gil-Segura-Temme"; p31: "Tables 5-6"
- **Problem:** Every en dash that v5 used for joint names, ranges of numbers/sections/equations, and the Table 4 parameter–order label is now a hyphen. This mixes up compound-adjective hyphens with ranges, and it is a typographic regression from v5 and from the aligned rebuild.
- **Evidence:** PyMuPDF text and 300-dpi crops (scratch z9-p09-clip.png shows 'Gauss-Jacobi' in the §5 heading; z28-p28-clip.png shows '28.5-29.1 s', '33-38.9 s', '43.6-50.5 s', '49.3-64.5 s') confirm U+002D hyphens. The v5 text has en dashes at the same places: 'node–weight', 'Gauss–Legendre', 'Legendre–Galerkin', 'odd–odd', 'Faddeev–LeVerrier', 'determinant–adjugate', '(57)–(58)', '(14)–(15)', 'Dandelin–Lobachevsky–Graeffe', '12–19 passes', 'Parameter–order'. The aligned chunks (docs/articles/2026-10-16-aligned/v5/chunks/*.tex) use '--'. A scripted scan of the refined text found 63 such hyphens in body pages 1–31. The only hyphen there that should stay is the compound 'Gauss-rule' on p4. Page ranges in the bibliography still use en dashes, which points to a source/conversion step (the pandoc pipeline) that turned '--'/'–' into '-' in the body.
- **Fix:** Restore U+2013 (or LaTeX '--') at every listed place: Gauss–Jacobi, Gauss–Legendre, Legendre–Galerkin, Golub–Welsch, Christoffel–Darboux, Cauchy–Schwarz, Faddeev–LeVerrier, Leverrier–Faddeev, Preparata–Sarwate, Dandelin–Lobachevsky–Graeffe, Gil–Segura–Temme, node–weight, odd–odd/odd–even/even–odd/even–even, matrix–vector, reaction–diffusion, determinant–adjugate, Parameter–order. Also restore it in every range: 9.4–9.5, 5.4–5.6, 1.1–1.2, 3–4, 5–6, (7)–(8), (14)–(15), (57)–(58), 3.5.33_1–3.5.33_2, 12–19, 12–13, 0.5–0.65, 28.5–29.1, 33–38.9, 229–258, 54.3–71.5, 43.6–50.5, 49.3–64.5, 83–97, 0.1–1.5, 40.4–41.8, 444–450, 158–161, 4.49–4.82. Keep 'Gauss-rule' (p4) and 'MinGW-w64' hyphenated. Then rerun the dash scan to confirm zero hits.
- **Verifier's correction:** In the refined OPM, every en dash in body pages 1-32 has become a hyphen (U+002D, measured glyph width about 0.33 em against 0.5 em for the true en dashes on p34). This covers joint names (Gauss-Jacobi, Gauss-Legendre, Legendre-Galerkin, Golub-Welsch, Christoffel-Darboux, Cauchy-Schwarz, Faddeev-LeVerrier, Preparata-Sarwate, Dandelin-Lobachevsky-Graeffe, Gil-Segura-Temme), paired terms (node-weight, odd-odd/odd-even/even-odd/even-even, matrix-vector, reaction-diffusion, determinant-adjugate, Parameter-order), and every numeric, section, equation and table range (9.4-9.5, 5.4-5.6, 1.1-1.2, 3-4, 5-6, (7)-(8), (14)-(15), (57)-(58), 3.5.33_1-3.5.33_2, 12-19, 12-13, 0.5-0.65, 28.5-29.1, 33-38.9, 229-258, 54.3-71.5, 43.6-50.5, 49.3-64.5, 83-97, 0.1-1.5, 40.4-41.8, 444-450, 158-161, 4.49-4.82). The same loss hit the empty-cell placeholders in Table 5 (p26, '-' where v5 had '–') and the bibliography titles ([10], [12], [14], [15], [19], [21], [23], [30], [31], [32], [47]: Leverrier–Faddeev, Faddeev–LeVerrier, Gauss–Legendre, Gauss–Jacobi). Only the numeric page ranges in the references kept U+2013. Fix: restore '--'/U+2013 at all of these, including the table placeholders and the bib titles (protect them in BibTeX as {Gauss--Jacobi}). Keep 'Gauss-rule' (p4), 'MinGW-w64', and true compounds such as 'complete-rule' and 'selected-node' as hyphens. Then rerun the dash scan.

### VO-2 (OPM): Body paragraphs set inside the rotated Table 5 page

*Location:* p25 (landscape, /Rotate 90), §9.4 'Native results.'; p26 continuation of Table 5 · *Area:* visual-opm · *Verifier:* partially_confirmed

- **Refined text:** "Native results. Table 5 records 40 runs: 16 complete rules with weights, 16 selected node-weight pairs, ... Repeated output was identical apart from timers." and "The Windows matrix was recorded in two checked runs of the same executable, 36 cases and four added after review; the Linux reproduction below ran all 40 together." (both printed above the Table 5 caption on the rotated page)
- **Problem:** Two running-text paragraphs are now inside the landscape float. The reader has to turn the page to read body text, set at roughly 717 pt lines (about 130 characters per line). They also push the 'Selected node and weight' block so that it splits across p25/p26. The continuation page p26 repeats the column header but has no 'Table 5 (continued)' label.
- **Evidence:** Page image opm-p25.png shows both paragraphs rotated with the table. In v5 the 'Native results.' paragraph sits at the foot of portrait page 23 (v5-p23.png), and v5 page 24 holds only the Table 5 caption and table. The PDF's rotated pages are 3, 25, 26 and 29.
- **Fix:** Move both paragraphs out of the landscape/sidewaystable environment, back to the end of the portrait text on p24 after the '...The evidence tooling has 139 unit tests.' paragraph. Add a continuation label on the second landscape page, e.g. "Table 5 (continued)." through longtable \endhead or a manual caption.
- **Verifier's correction:** Move the two paragraphs ('Native results. Table 5 records 40 runs … apart from timers.' and 'The Windows matrix was recorded … ran all 40 together.') out of the landscape environment, back into the portrait text immediately before \begin{landscape}, merged into one paragraph as in aligned v08.tex:18-24. They will flow after the p24 text, and the table then starts on a fresh landscape page with its caption first. Adding a 'Table 5 (continued)' label on the second landscape page (longtable \endhead) is optional; v5 lacked it too.

### EV-2 (both): Supplement S1 (formulation audit, Table 4) is archived nowhere, yet OPM's abstract and JR §8.1 cite its counts

*Location:* OPM p.1 abstract; p.2 §1.2; pp.23–24 §9.3 and Table 4; p.31 §9.7; p.33 Declarations. JR p.20 §8.1 last paragraph (new in the refined version) · *Area:* evidence · *Verifier:* partially_confirmed

- **Refined text:** OPM abstract: "An independent small-order reimplementation checks the certificate formulas." OPM Table 4: "Parameter-order cases / monic identities 48 ... Indexed dyadic residual root enclosures 216 ... Normalized moments through 2n−1 432"; "Supplement S1 contains audit_formulation.py, replay_formulation_witnesses.py, and formulation_witnesses.json.gz". JR §8.1: "Its exact cardinal-polynomial integrals check normalized weights, and its archived rational witnesses can be replayed with the Python standard library. The 48 parameter-order cases cover 216 residual enclosures and 216 enclosures from each weight path."
- **Problem:** No commit, tag or local file contains S1, so the 48/216/216/216/216/432 counts, the 3.07×10^-76 maximum radius and the Python 3.13.5/SymPy 1.14.0 environment cannot be traced. The refined JR now adds a dependence on this unarchived supplement of another manuscript and calls the witnesses 'archived'. JR §12 lists the identified data, and S1 is not among them.
- **Evidence:** `git log --all -- '*formulation*'` returns nothing. A find over C:/Users/rezoc/CLionProjects and Downloads (depth 4) for *formulation* and *witness* returns nothing. The only small-order exact layer in the repository is tests/verify_adversarial.py: 248 runs, 708 root checks and 112 weight runs in verify-adversarial-5fb6e43.json. It has no equal-parameter pair and no cardinal-integral weights. Earlier findings evidence-1 and gap-recheck-4.
- **Fix:** Deposit S1 (the three files, a checksum manifest and an environment record) in a tagged release, e.g. reproducibility/formulation/ in v1.0.3 or a Zenodo deposit, and cite its identifier in OPM §9.3/§9.7/Declarations and JR §12. Until then: delete the JR §8.1 paragraph beginning 'The companion report [30, Section 9.3] supplies' (or replace 'its archived rational witnesses' with 'its rational witnesses, supplied with [30],'), and remove the OPM abstract sentence or mark Table 4 as author-supplied and unarchived.
- **Verifier's correction:** Supplement S1 is in no commit and was not found locally, so OPM Table 4 and the abstract sentence cannot be checked from the available material. OPM presents S1 as a manuscript supplement, so this is an availability gap, not a mismatch. The refined JR §8.1 newly calls S1's witnesses "archived" and relies on them, although JR §12 identifies no archive for them. Fix: deposit S1 with checksums and an identifier and cite it in both drafts. Otherwise, in JR replace "its archived rational witnesses" with "its rational witnesses, supplied with [30]," or drop the paragraph.

### EV-7 (both): The route-G exact-tie result ([1/4, 1/4] at 2,176 bits) rests on a code comment; no saved record shows it

*Location:* OPM p.30 §9.5 'Ties and comparison scope'; JR p.29 §10.3, paragraph after Table 8 · *Area:* evidence · *Verifier:* partially_confirmed

- **Refined text:** OPM: "In a harness tie test, route G returned the exact singleton ball [1/4, 1/4] at 2,176 bits; that special outcome allowed rounding to 0.3." JR: "In a separate harness test, route G eventually obtained the exact ball [1/4, 1/4] and decided the one-place result 0.3."
- **Problem:** The only sources for this outcome are comments in compare_arb.py and test_compare_arb.py. The test passes whether or not the exact ball is returned. The saved unit-test log shows only 'ok', which cannot tell which branch ran. docs/related-work.md:140 says of the same zero that 'The real-root route returned an inexact ball containing 1/4.' The statement is untraceable and may contradict the repository's own notes. This is earlier finding comparisons-9, still unfixed in both drafts.
- **Evidence:** reproducibility/compare_arb.py:39-41 ('FLINT 3.6.0 does at 2176 bits, the 7th attempt'). test_compare_arb.py:489-505 accepts either 'if out['ok']' or the 'isolation did not decide every node' branch. results/2026-10-07-windows/unit-tests.log line 71: 'test_generic_route_decimal_tie ... ok'.
- **Fix:** Archive the worker output of the tie run (attempt precisions and the returned ball), or make the test assert the exact-ball branch under FLINT 3.6.0. Otherwise soften both drafts to: "In a harness tie test, route G can return the exact ball [1/4, 1/4] and then decide 0.3; whether it does depends on the isolation path, and a positive-width ball cannot decide the tie." and drop '2,176 bits'.
- **Verifier's correction:** Both drafts report that route G returned the exact ball [1/4,1/4] (OPM adds 'at 2,176 bits'). This rests only on code comments: the unit test passes on either branch and no saved record shows the outcome. Fix: archive the tie run's worker output, or assert the exact-ball branch under FLINT 3.6.0. Otherwise write "route G can return the exact ball [1/4, 1/4] and then decide 0.3" and drop '2,176 bits'.

### OI-2 (both): Dual publication: OPM still claims the shared implementation and evidence as its own contribution

*Location:* OPM p.1 abstract; p.2 overlap paragraph; p.3 Table 1 row and §1.3; §5 (pp.9-18); §9.3-9.5 (pp.23-30) · *Area:* open-items · *Verifier:* partially_confirmed

- **Refined text:** Abstract: "Native execution of the pinned C++ implementation comprises 40 runs ... An Arb-based reference checker confirms 20,383 printed node values and 19,368 unnormalized weights ... The contribution is a reproducible formulation and independently checked implementation, connected to the earlier variational and secular-equation constructions." Table 1: "JacobiRoots (this work)". §1.3: "The contribution is the implemented combination, its stated acceptance procedure, and a reproducible account of its useful regimes and limitations." p.2: "The overlapping software descriptions and results are not separate experimental contributions. The evidence snapshot used here remains v1.0.1."
- **Problem:** The disclosure appears only in one paragraph of §1. The abstract, Table 1 and §1.3 still claim the JacobiRoots implementation and its evidence as this paper's contribution. JR claims the same in its abstract and §1.1.

About 18 of OPM's 35 pages (§5 and §9.3-9.5) duplicate JR's algorithm and evidence. If OPM is submitted to any journal, an editor seeing two submissions with the same results, both claiming them, will treat it as duplicate publication, disclosure paragraph or not.

"Not separate experimental contributions" is vague: it does not say which document is primary. "remains v1.0.1" is revision-history language a first-time reader cannot interpret.
- **Evidence:** Page map from opm_mu.txt: §5 runs from p.9 to p.18; §9.3 starts on p.23, §9.4 on p.24 and §9.5 on p.28. JR abstract (p.1) and §1.1 (p.2) report the same 40 runs and the same 20,383 / 19,368 lines. Audit report §1.4 found the numeric cells of v5 Table 5 identical to designed Table 5.
- **Fix:** The authors must decide how OPM is published and say so in both drafts.

(a) If OPM is a non-journal companion report (arXiv or technical report), state that in its header, for example "Companion technical report (not submitted for journal publication) - evidence snapshot v1.0.1". Then change three places in OPM:
- Abstract, last sentence: "The implementation and its native evidence are also the subject of a companion software article by the same authors. This report contributes the boundary-value and pencil constructions and their connection to that implementation."
- Table 1 row label: "JacobiRoots [3], [47]".
- §1.3 last sentence: begin it with "As in [47], ...".

(b) If OPM goes to a journal, reduce §5 and §9.3-9.5 to a two-page summary citing [47], and remove the native-evidence sentences from the abstract.

In either case, replace the last two sentences of the p.2 paragraph with: "The algorithm description and native correctness evidence in Sections 5 and 9.3-9.5 are shared with [47], which is their primary publication; they are not independent confirmations. This report uses evidence snapshot v1.0.1." Disclose the overlap in both cover letters.
- **Verifier's correction:** Title: "OPM's abstract, Table 1 and §1.3 present the shared JacobiRoots implementation and evidence without reference to [47]". Severity: minor while OPM stays a non-journal companion report; major if it is submitted to a journal.

State the intended venue in the OPM header. Add to the end of the abstract: "The implementation and its native evidence are also the subject of a companion software article by the same authors [47]." Change the Table 1 row label to "JacobiRoots [3], [47]".

Replace the last two sentences of the p.2 paragraph with: "The algorithm description and native correctness evidence in Sections 5 and 9.3-9.5 are shared with [47], which is their primary publication; they are not independent confirmations. This report uses evidence snapshot v1.0.1."

If OPM goes to a journal, condense §5 and §9.4-9.5 to a summary citing [47].

### OI-7 (both): The two drafts describe route-S measurement status inconsistently

*Location:* OPM p.30 §9.5 'Selected-node route: exploratory timings'; JR p.28 §10.3 · *Area:* open-items · *Verifier:* confirmed

- **Refined text:** OPM: "A controlled comparison or a compiled implementation of route S was not run. No precise selected-node speedup is claimed in the abstract or contribution statement." JR: "An earlier session that overlapped another benchmark is not used; it gave the same ranking in all eight cases under both boundaries. For 10^4 ≤ n ≤ 10^7 and 20 ≤ d ≤ 100, JacobiRoots delivered the pair 2.2-3.7 times faster ..."
- **Problem:** Read side by side, OPM says no controlled route-S comparison was run. JR reports a later load-gated rerun with quantitative ratios, and the repository holds it, made the same night, 7 Oct, 22:06 UTC.

JR's "earlier session ... is not used" does not say that this earlier session is published as OPM Table 6 (S* rows). Neither reader is told that the two documents report different sessions of the same benchmark. OPM's declaration covers only half of this: "they are not the later route-S measurements reported in ... [47]".
- **Evidence:** Quiet session: compare-arb.json, generated 2026-10-07 22:06:23 UTC. Loaded session: the JSON that OPM quotes ("47 s for JacobiRoots and 0.355 s for the alternative process (0.236 s kernel)"), which matches jr_wall 46.98 and alt_wall 0.3548 for S-n50-d10000. The v1.0.2 README line 88 marks that loaded session "superseded by the quiet rerun". I recomputed the rankings: they agree between the sessions in all 8 cases, so JR's "same ranking" sentence is correct.
- **Fix:** In OPM §9.5, replace "A controlled comparison or a compiled implementation of route S was not run." with "A later rerun on the idle machine with a 10% load gate is reported in [47]; it is not used here. A compiled implementation of route S was not run."

In JR §10.3, change the sentence to "An earlier session that overlapped another benchmark, reported as exploratory in [30, Table 6], is not used; ...".
- **Verifier's correction:** Problem wording: "OPM §9.5 says a controlled route-S comparison was not run, while OPM p.2 and Declarations say [47] reports a later route-S session, and that load-gated rerun exists in the repository (22:06 UTC on 7 Oct, after the v1.0.1 tag). JR does not say that the earlier loaded session it discards is published as OPM Table 6."

OPM fix: "A later load-gated rerun, made after snapshot v1.0.1, is reported in [47]; it is not used here. A compiled implementation of route S was not run."

JR fix: "An earlier session that overlapped another benchmark, reported as exploratory in [30, Table 6], is not used; ..."

### OI-8 (both): The two AI-use statements disagree on Claude Code's role in drafting

*Location:* OPM p.33 Declarations 'Use of AI-assisted tools'; JR p.31 'Use of AI-assisted tools' · *Area:* open-items · *Verifier:* confirmed

- **Refined text:** OPM: "Claude Code (Anthropic) assisted the extension from equal to general rational Jacobi parameters, certified weights, regression and verification suites, the Arb reference checker, measurement tooling, and the code-to-manuscript audit under the second author's direction. ChatGPT (OpenAI) assisted mathematical drafting, source analysis, formulation and verification-code preparation, manuscript integration, and editorial review." JR: "Claude Code (Anthropic) assisted the general-rational software extension, weight implementation, verification tooling, measurement scripts, drafting and code-to-manuscript audit under the second author's direction. ChatGPT (OpenAI) assisted mathematical drafting and review, source analysis, verification-code preparation, manuscript integration and editing."
- **Problem:** The two manuscripts share text and were revised from the same Claude Code alignment edits, yet only JR discloses Claude Code "drafting". OPM's statement understates Claude Code's role, since OPM contains manuscript text written by Claude Code. OPM credits ChatGPT with "formulation" code preparation (the S1 audit); JR omits it, although JR now cites S1. The two disclosures should describe the same tool use for the shared material.
- **Evidence:** The aligned rebuild's CHANGES-v5.md lists 58 Claude Code edits to be ported into OPM. Refined OPM contains ported sentences, for example p.26: "The checker confirmed all 39,711 decimal outputs carrying a rounding claim" (v5 had "39,726 correct-rounding decisions"). opm_vs_aligned.txt shows that the only change to the AI paragraph was dropping "draft for author approval" and "human".
- **Fix:** Use one wording in both drafts, for example: "Claude Code (Anthropic) assisted the general-rational software extension, the certified weights, the regression and verification suites, the Arb reference checker, the measurement tooling, the code-to-manuscript audit and proposed manuscript revisions, under the second author's direction. ChatGPT (OpenAI) assisted mathematical drafting and review, source analysis, formulation-audit and verification-code preparation, manuscript integration and editing. Jenni AI assisted academic editing and review comments. The authors retain responsibility for the mathematics, software, evidence, citations and final text. No AI tool is an author."

### OI-9 (both): Neither draft states the software licence

*Location:* OPM p.33 'Data and code identification' and ref [3]; JR p.30 §12 and ref [7] · *Area:* open-items · *Verifier:* confirmed

- **Refined text:** OPM: "The native implementation and execution evidence used in this companion report are identified as JacobiRoots v1.0.1 [3] ..." JR §12: "The implementation is identified by source commit 5fb6e43 ... The repository location is https://github.com/rezochika/JacobiRoots; ..."
- **Problem:** The aligned v5 explicitly flagged "select its license". The refined drafts dropped the flag and still give no licence. TOMS and most journals require software licensing to be stated.
- **Evidence:** The repository LICENSE begins "MIT License / Copyright (c) 2026 Revaz Chikashua". CITATION.cff has `license: MIT`. A grep of both refined texts for licen, MIT or copyright finds nothing.
- **Fix:** Add to OPM Data and code identification and to JR §12: "JacobiRoots is distributed under the MIT License." Also add "MIT License" to OPM [3] and JR [7].

### OI-10 (both): Version framing is clear in OPM but not mirrored in JR or the repository

*Location:* OPM p.1 header, p.2 §1 last paragraph; JR p.30 §12 and ref [30]; repository reproducibility/README.md · *Area:* open-items · *Verifier:* confirmed

- **Refined text:** OPM: "Companion report - evidence snapshot v1.0.1"; "The evidence snapshot used here remains v1.0.1." JR §12: "The native, sweep and Linux run records are unchanged from v1.0.1; v1.0.2 adds the route-S comparison session of Table 8, the Windows log of the 139 verification-tool tests, and the revised table formatter ..."
- **Problem:** OPM states its snapshot (v1.0.1) and that [47] uses v1.0.2. JR never says that [30] uses v1.0.1, so a JR reader cannot connect [30]'s tables to a tag.

The repository README, at both tags, speaks of a single "accompanying article". At v1.0.2 it maps "the article's Tables 5 and 8" and marks the loaded route-S directory "superseded". A reader of OPM who opens the current repository therefore finds OPM's Table 6 S* data labelled superseded, with no mention of OPM.

"remains" is revision-history language.
- **Evidence:** git show v1.0.1:reproducibility/README.md: "reported in the accompanying article" and "Formats the article's compact Tables 5 and 6". v1.0.2 README line 27: "Tables 5 and 8"; line 88: "superseded by the quiet rerun below". Tag messages: v1.0.0 says "The release accompanying the article by T. Vashakmadze and R. Chikashua"; v1.0.2 says "Release for the ACM TOMS article". Both drafts name the same source commit, 5fb6e43, which matches the tags.
- **Fix:** OPM p.2: "This report uses evidence snapshot v1.0.1 (7522b27). The JR article [47] uses v1.0.2 (16e13b0), which has the same C++ source and native records and adds a later route-S session."

JR: put "evidence snapshot v1.0.1" in [30] (see OI-1).

Repository README: replace "the accompanying article" with a two-line table: the companion report, tag v1.0.1, Tables 5-6 (route-S rows from -compare-single); the TOMS article, tag v1.0.2, Tables 5 and 8 (route-S rows from -compare-single-quiet). Change "superseded" to "superseded for the TOMS article; reported as exploratory in the companion report".

## Editorial (69)


### algo-jr-2 (JR): Eq. (11) ends in a period before a 'where' clause

*Location:* p. 6, §3.2, eq. (11) and the next line · *Area:* algo-jr · *Verifier:* confirmed

- **Refined text:** (J_n − xI)y(x) = −q_n(x)/(b_1···b_{n−1}) e_{n−1}.   (11)  where e_{n−1} is the last column of the n × n identity matrix, ...
- **Problem:** The display ends with a period, but the sentence continues with a lowercase 'where'. This was introduced in the refinement: our aligned source has a comma.
- **Evidence:** Rendered page jr-p06.png shows 'e_{n−1}.' then 'where'. Aligned d03.tex:51 ends the display with 'e_{n-1},'. Diff jr_vs_aligned.txt: '[replace] ... bn-1 en-1  ORIG: ,  NEW : .'
- **Fix:** Change the final '.' of eq. (11) to ','.
- **Verifier's correction:** Change the final period of eq. (11) on p. 6 to a comma: '... e_{n-1},  (11) where e_{n-1} is ...'.

### algo-jr-3 (JR): En dashes replaced by hyphens, plus other refinement typography regressions

*Location:* pp. 2–20: §2 p. 2; §3.1 p. 5; §3.4 p. 6; Algorithm 1 p. 9; Algorithm 2 p. 12; §6.1 p. 13; §6.2 p. 14; §7.3 pp. 19–20 · *Area:* algo-jr · *Verifier:* confirmed

- **Refined text:** "exact Gauss-Jacobi rule" (p. 2); "[22, Eqs. (3.5.33_1)-(3.5.33_2)]" (p. 5); "Golub-Welsch identity" (p. 6); "coefficients (6)-(8)" (p. 9); "by (22)-(26)" (p. 12); "[22, Sections 5.4-5.5]" (p. 13); "Christoffel-Darboux formula" (p. 14); "the C++ library's vector size limit" (p. 20); status names broken at underscores: "DIGITS_NOT_/CERTIFIED" (p. 8), "ISOLATED_BY_/STURM" (p. 11), "WEIGHTS_/NOT_CERTIFIED" (p. 17)
- **Problem:** Number ranges and two-person compound names should take en dashes. A 400-dpi zoom confirms short hyphens: the p. 2 crop shows 'Gauss-Jacobi' and the p. 13 crop shows '5.4-5.5'. 'library's' on p. 20 uses a straight ASCII apostrophe, while every other possessive, e.g. 'executable’s' on p. 19, is typographic. Long status identifiers are broken across lines at underscores with no visual cue. The scouting claim that JacobiRoots lost its small capitals is refuted: the p. 2 crop shows 'JacobiRoots [7]' in small caps.
- **Evidence:** Crops in C:/Users/rezoc/AppData/Local/Temp/claude/C--Users-rezoc--claude-spares-spare-4ft5JV/4e90926b-61b0-45db-a1ab-986fcc0bccec/scratchpad/agents/refined-review/algo-jr/ (gj2-p02-clip.png, dash13-p13-clip.png, sc2-p02-clip.png). Text extraction line 1305 of jr_mu.txt contains the ASCII apostrophe in "library's".
- **Fix:** Use en dashes: Gauss–Jacobi, Golub–Welsch, Christoffel–Darboux, (3.5.33_1)–(3.5.33_2), (6)–(8), (22)–(26), 5.4–5.5. Use a typographic apostrophe in 'library’s'. Keep status names unbroken: allow the line to break before the identifier, or use \path/\url-style breaking with a visible marker.
- **Verifier's correction:** Use en dashes throughout: Gauss–Jacobi (title, abstract, keywords, §§1, 2, 9 and reference titles [4], [7], [12], [13], [18]), Gauss–Legendre in [18], Golub–Welsch (p. 6), Christoffel–Darboux (p. 14), (3.5.33_1)–(3.5.33_2) (p. 5), (6)–(8) (p. 9), (22)–(26) (p. 12), Sections 5.4–5.5 (p. 13). Write 'library’s' on p. 20. Keep DIGITS_NOT_CERTIFIED (p. 8), ISOLATED_BY_STURM (p. 11) and WEIGHTS_NOT_CERTIFIED (p. 17) unbroken: rephrase or allow the break before the identifier, e.g. wrap it in \mbox{...}.

### EV-10 (JR): JR Table 5 prints '33†' but the text says 33.0 s and the release formatter prints 33.0†; Table 8 writes k = 250000 where Table 5 and the formatter use 250 000

*Location:* JR p.23 Table 5 row n=3000; p.24 text after Table 5 and p.25 §9.2; p.28–29 Table 8 k entries · *Area:* evidence · *Verifier:* confirmed

- **Refined text:** Table 5: "3000 1/3 −1/4 100 all CE 5.00·10^−101 4.91·10^−100 33† 9.3". Text: "... to 33.0 seconds at n = 3000"; "... 28.5-29.1, 33.0-38.9, ...". Table 8: "k = 250000", "k = 50000", "k = 500000", "k = 5000000".
- **Problem:** The table, the text and the cited formatter disagree on the precision of the same entry. The aligned designed rebuild had 33.0†; the refined version reverted to 33† (earlier finding evidence-13). Table 8 drops the thin-space digit grouping that Table 5 and the formatter both use.
- **Evidence:** `python -m reproducibility.paper_tables native ...` (v1.0.2) outputs '33.0$^\dagger$' and '$k=250\,000$'; `paper_tables compare` outputs '$k=250\,000$', '$k=5\,000\,000$'. The minimum of the four samples is 33.030 s (windows-repeats). The jr_vs_aligned.txt diff shows '[delete] ... 33 ORIG: . 0' and 'ORIG: 250 000 NEW: 250000'.
- **Fix:** Set the Table 5 cell to '33.0†' (OPM may keep its own '33†'/'33 s', which are internally consistent). In Table 8, write k = 250 000, 50 000, 500 000 and 5 000 000 with thin spaces, as in Table 5.

### NJR-3 (JR): New §6.1 log-gamma paragraph is accurate but ends with a dangling reference to an unstated 'proposed single-evaluation enclosure'

*Location:* p.13, §6.1, paragraph after "This setup can dominate high-precision runs." · *Area:* new-jr · *Verifier:* partially_confirmed

- **Refined text:** "The two monotonic branches call mpfr_lngamma once in each rounding direction, even when a dyadic argument makes the input endpoints coincide. For (𝛼, 𝛽) = (1/3, −1/4) the three arguments are 4/3, 3/4 and 25/12, giving six calls in these branches; 3/4 is dyadic. The branch near the gamma minimum instead uses four calls. These counts describe the recorded implementation, not a measured speedup from a proposed single-evaluation enclosure."
- **Problem:** The counts are correct. 4/3 and 3/4 lie below 1.461632144968362, so they take the decreasing branch with 2 calls each. 25/12 = 1+(s+1) with s = 1/12 lies above 1.461632144968363, so it takes the increasing branch with 2 calls: six in total. The crossing branch makes 4 calls. For 3/4, mpfr_set_q rounds both ways to the same value but is still evaluated twice. However, no 'single-evaluation enclosure' is proposed anywhere in the JR. The only related text is §11's 'less expensive rigorous normalization at very high precision'. The reader cannot tell what is being disclaimed. Without a link to the measured cost, the paragraph also reads as a stray implementation note.
- **Evidence:** main.cpp:707-717 (lngamma_enclose: lines 711/712 make two mpfr_lngamma calls in each monotone branch; lines 714 and 716 make four calls in the crossing branch). main.cpp:750-756 (arguments 1+α, 1+β, 1+s1 with s1 = s+1). grep of the refined JR for 'single-evaluation' finds only this sentence.
- **Fix:** Replace the last sentence with: "Evaluating a dyadic argument once would remove one of these calls; we did not implement or measure this, and the cost remark in Section 11 refers to the recorded implementation." Alternatively, delete the whole paragraph. It carries no claim that the article needs.
- **Verifier's correction:** Severity editorial. Replace the last sentence with: "Evaluating a dyadic argument only once would save one of these calls; this was not implemented or measured." Or delete the paragraph.

### NJR-4 (JR): New medians sentence says "four original samples" for six cases of four samples each

*Location:* p.25, §9.2, paragraph beginning "The six long-run ranges" · *Area:* new-jr · *Verifier:* partially_confirmed

- **Refined text:** "The medians of the four original samples are, in the same order, 28.8, 33.1, 234, 62.9, 45.3, and 59.0 seconds. These summaries combine each original run with its three recorded repeats; they are not new measurements, and Table 5 retains its marked minima."
- **Problem:** The six medians are correct. Each is the median of the original run plus three repeats. For example, gen-3000-d100 has {38.926, 33.030, 33.044, 33.058}, whose median is 33.051, printed as 33.1. But 'the four original samples' says there were four original samples, and six values follow. Only one of the four samples per case is an original run, so the next sentence contradicts the phrase.
- **Evidence:** reproducibility/results/2026-10-07-windows{,-extra}/native-results.json together with 2026-10-07-windows-repeats{,-hard}/native-results.json, recomputed: medians 28.84, 33.05, 234.36, 62.88, 45.30, 59.02. Minima 28.49, 33.03, 229.31, 54.32, 43.64, 49.29 match the six ranges and the † cells.
- **Fix:** Replace with: "The corresponding medians of the four samples per case are, in the same order, 28.8, 33.1, 234, 62.9, 45.3 and 59.0 seconds. Each combines the original run with its three recorded repeats; they are not new measurements, and Table 5 retains its marked minima."
- **Verifier's correction:** Severity editorial. Fix: "The corresponding medians of the four samples per case are, in the same order, 28.8, 33.1, 234, 62.9, 45.3 and 59.0 seconds. Each combines the original run with its three recorded repeats; ..."

### NJR-5 (JR): En dashes systematically replaced by hyphens (title, abstract, compounds, number and section ranges)

*Location:* Throughout: title and abstract p.1, keywords p.1, §1.1 p.2, §6.1 p.13, §9.2 p.24-25, §10 p.27-28, §11 p.30 · *Area:* new-jr · *Verifier:* confirmed

- **Refined text:** Title "Certified Gauss-Jacobi Nodes and Weights". Abstract "JacobiRoots was 2.2-3.7 times faster". "(Sections 5-6)", "(Sections 9-10)", "[22, Sections 5.4-5.5]", "by (22)-(26)", "0.52-0.65 seconds", "28.5-29.1, 33.0-38.9, 229-258", "0.0-81.2%", "6.2-25.0%", "Christoffel-Darboux", "selected node-weight pairs".
- **Problem:** This confirms the scouting report. The refined text has 22 en dashes against 74 in the designed predecessor, and almost all that remain are bibliography page ranges and natbib citation ranges such as [12–15]. All 20 'Gauss–Jacobi/Gauss–Legendre' compounds are now hyphenated, and 43 digit-hyphen-digit ranges appear against 12 before. A hyphen between numbers can be misread as a minus sign, as in "0.0-81.2%" and "6.2-25.0%". ACM/TOMS style requires en dashes for ranges and two-name compounds. The suspected loss of small capitals is refuted: the rendered pages (e.g. p.1 abstract, p.26 Table 7, p.29 §11) still set JacobiRoots in small capitals, and only the text extraction differs.
- **Evidence:** Counts from refined/text/jr_mu.txt against text/designed_mu.txt: en dash 22/74, 'Gauss-(Jacobi|Legendre)' 20/0, 'Gauss–' 0/20, \d-\d 43/12. Zoomed render of p.1 shows "Certified Gauss-Jacobi" and "2.2-3.7" with short hyphens, while the aligned render shows "2.2–3.7" and "10⁴–10⁷".
- **Fix:** Restore `--` in the LaTeX source for all numeric, section and equation ranges and for the two-name compounds: Gauss--Jacobi, Gauss--Legendre, Christoffel--Darboux, node--weight. That means the title, the keywords and every in-text range listed above. Also fix the reference [47] title in the OPM ("Gauss-Jacobi").

### NJR-6 (JR): Table 7 floats back above the §9.4 heading, ahead of Section 10, and its cells are justified again

*Location:* p.26, Table 7 (between §9.3 and §9.4) · *Area:* new-jr · *Verifier:* partially_confirmed

- **Refined text:** Table 7 ("Scope and output guarantees of the principal alternatives") appears at the top of p.26, followed by "9.4 Linux reproduction". Its cells show justified spacing such as "Generic          exact-" and "User-written     counts    and".
- **Problem:** Our aligned edit (comparisons-17 / cross_doc-16) moved the Table 7 float into §10.1, after the paragraph that first cites it, with placement [htbp] and ragged-right p-columns. The refined draft has the old placement, so the table now sits inside §9, before §9.4 and the §10 heading. The cells are justified again, which produces visible word gaps.
- **Evidence:** Page image refined/pages/jr/jr-p26.png. CHANGES-designed.md:286-288 ("moved to just after the first paragraph of Section 10.1 ... Each column is now >{\raggedright\arraybackslash}p{...}").
- **Fix:** Move the table environment to just after the first paragraph of §10.1 ("Table 7 separates accuracy ..."), use [htbp], and set each column as >{\raggedright\arraybackslash}p{<same width>}, as in aligned d09.tex.
- **Verifier's correction:** Table 7 is set at the top of p.26, above the §9.4 and §10 headings, on the page of its first citation (§10.1). The aligned build placed it after the §10 heading. Its p-columns are justified again, which leaves visible word gaps. Fix: use >{\raggedright\arraybackslash}p{...} columns as in aligned d09.tex, and move the float after the first §10.1 paragraph with [htbp] (or [b]) so it falls below the §10 heading.

### NJR-7 (JR): Table 8 breaks inside the (1/3,-1/4) G panel and the continuation omits the panel label

*Location:* p.28-29, Table 8 · *Area:* new-jr · *Verifier:* confirmed

- **Refined text:** p.28 ends with "General parameters (𝛼, 𝛽) = (1/3, −1/4) / G 10 50 all s.d. ... / G 20 50 all s.d. ...". p.29 starts "Table 8. Completed comparisons (continued)." and then rows "G 50 50 all s.d. 0.0108 0.0208 0.104" through "G 100 200 all ..." with no panel label.
- **Problem:** The page break now falls two rows into the second G panel. A reader of p.29 sees six G rows with no parameter label, and the last label visible on that page is the Route S panel below them. Our rebuild did not break here; the jr_vs_aligned diff shows the inserted "Continued on the next page" at this point.
- **Evidence:** refined/pages/jr/jr-p29.png. jr_vs_aligned.txt: [insert] "Continued on the next page Table 8. Completed comparisons (continued)" after the row "... 0.0155 0.101".
- **Fix:** Force the break before the "General parameters (𝛼, 𝛽) = (1/3, −1/4)" panel row (e.g. \pagebreak / \newpage in the longtable before that \multicolumn row). Alternatively, repeat the panel row "General parameters (𝛼, 𝛽) = (1/3, −1/4) (continued)" at the top of the continuation.

### NJR-8 (JR): Status identifiers broken across lines at an underscore

*Location:* p.8 §4.4; p.11 §5.3; p.17 §6.4 · *Area:* new-jr · *Verifier:* confirmed

- **Refined text:** p.11: "Success is reported as ISOLATED_BY_BRUNS or ISOLATED_BY_ / STURM." p.8: "at 𝑑= 200 ends DIGITS_NOT_ / CERTIFIED after all three". p.17: "distinguished in the weight lines under WEIGHTS_ / NOT_CERTIFIED".
- **Problem:** These are new line breaks: our rebuild and the designed original kept each name on one line. The program prints these exact strings, and splitting them without a marker invites copy errors and looks like two tokens.
- **Evidence:** Zoomed render agents/refined-review/new-jr/brk-p11-clip.png. PyMuPDF search places 'ISOLATED_BY_' at the right margin of p.11 (x 469-525), 'DIGITS_NOT_' at the right margin of p.8 and 'WEIGHTS_' at the right margin of p.17. designed_mu.txt has no such breaks.
- **Fix:** Wrap each status name in \mbox{\texttt{...}} (or a \status macro that does so), or rephrase locally so the line breaks before the identifier.

### NJR-9 (JR): Cross-reference for the internal timers weakened from Section 7.1 to Section 7

*Location:* p.28, §10.3, paragraph beginning "At high precision and low degree" · *Area:* new-jr · *Verifier:* confirmed

- **Refined text:** "In both runs JacobiRoots’s Newton and certificate timers, which start after normalization (Section 7), recorded almost none of its time"
- **Problem:** The statement that the newton= and certificate= timers start after normalization is in §7.1 (p.17: "The summary timers newton= and certificate= start after normalization."). Our aligned text used \ref{sec:7.1}. The refined text points to the whole section.
- **Evidence:** Aligned d09.tex:102 "(Section~\ref{sec:7.1})". Zoomed render agents/refined-review/new-jr/p28-p28-clip.png shows "(Section 7)".
- **Fix:** Change to "(Section 7.1)".

### NJR-10 (JR): Table 8 large selection indices lost the thin-space grouping used in Table 5

*Location:* p.28-29, Table 8 rows L k=250000 and S k=50000, 500000, 5000000 · *Area:* new-jr · *Verifier:* confirmed

- **Refined text:** "L 10^6 50 𝑘= 250000", "S 10^5 50 𝑘= 50000", "S 10^6 30 𝑘= 500000", "S 10^7 20 𝑘= 5000000"
- **Problem:** Table 5 in the same refined article prints "𝑘= 250 000" with a thin space, and our aligned Table 8 used $k=250\,000$, $5\,000\,000$ and so on. The refined Table 8 prints the seven-digit index "5000000" ungrouped, which is hard to read and inconsistent with Table 5.
- **Evidence:** refined jr_mu.txt line 1673 "𝑘= 250 000" (Table 5) and line 2265 "𝑘= 250000" (Table 8). Aligned d09.tex:62 "$k=250\,000$". Rendered p.29 shows "k = 5000000".
- **Fix:** Use $k=250\,000$, $50\,000$, $500\,000$ and $5\,000\,000$ in Table 8.

### NJR-11 (JR): Small aligned edits not carried into the refined JR

*Location:* p.24 Table 5 (n=3000 row); p.32 reference [27]; p.30 §12 · *Area:* new-jr · *Verifier:* confirmed

- **Refined text:** Table 5: "33†" (n=3000, (1/3,−1/4), d=100). [27]: "Interval Computations 4 (1993), 114–124." §12: "the Windows log of the 139 verification-tool tests, and the revised table formatter"
- **Problem:** These are porting gaps, not new changes. They are listed because they appear in jr_vs_aligned.
(1) The daggered cell "33†" is the only Table 5 time with two significant digits. The text gives "33.0 seconds", the minimum is 33.030 s, and the v1.0.2 formatter prints 33.0.
(2) In Storck's reference, 4 is an issue number within 1993, not a volume.
(3) The §12 pointer "(Section 8.3)" to the tests was dropped. This is harmless but was part of our edit.
- **Evidence:** CHANGES-designed.md:259-260 (33.0†, 'v1.0.2 paper_tables.py sig3() prints 33.0') and :355-357 (no.~4; docs/related-work.md:473 'Interval Computations 1993(4)'). The refined OPM's own [28] prints "Interval Computations, (4):114–124, 1993".
- **Fix:** Table 5: "33.0†". [27]: "Interval Computations, no. 4 (1993), 114–124." Optionally restore "(Section 8.3)" after "139 verification-tool tests" in §12.
- **Verifier's correction:** Location: p.23 Table 5 (n=3000 row), p.32 reference [27], p.30 §12. Fixes unchanged: '33.0†'; 'Interval Computations, no. 4 (1993), 114–124.'; optionally restore '(Section 8.3)'.

### port-jr-1 (JR): Table 5 n=3000 time cell reverted to 33† (change d08-8 not ported)

*Location:* p.23, Table 5, complete-rule row n=3000, (1/3,-1/4), d=100; cf. p.24 §9.2 text · *Area:* port-jr · *Verifier:* confirmed

- **Refined text:** 3000 | 1/3, −1/4 | 100 | all | CE | 5.00·10^−101 | 4.91·10^−100 | 33† | 9.3  (and on p.24: "…increased from 3.55 seconds at n = 1000 to 33.0 seconds at n = 3000")
- **Problem:** Change d08-8 set the cell to $33.0^{\dagger}$. The refined table still prints 33†. This contradicts the paper's own text ("33.0 seconds") and the three-significant-digit convention of the other daggered cells (28.5†, 54.3†, 43.6†, 49.3†).
- **Evidence:** CHANGES-designed.md d08 #8: the minimum of the windows-repeats runs is 33.0305 s, and the v1.0.2 paper_tables.py sig3() ('%#.3g') prints 33.0. I recomputed it from results/2026-10-07-windows-repeats/native-results.json: gen-3000-d100 runs are 33.03/33.04/33.06, the original is 38.93, min 33.0. Refined PDF text, p.23: '33†'.
- **Fix:** In Table 5, replace `$33^{\dagger}$` with `$33.0^{\dagger}$`, or regenerate Table 5 with the v1.0.2 formatter.
- **Verifier's correction:** Table 5 prints the n=3000 time as '33†', while the formatter and the §9.2 text give 33.0 and every other cell uses three significant digits. Fix: `$33.0^{\dagger}$`.

### port-jr-4 (JR): Eq. (11) still ends with a period before the new 'where' clause (d03-1 ported with punctuation error)

*Location:* p.6, §3.2, eq. (11) · *Area:* port-jr · *Verifier:* confirmed

- **Refined text:** (J_n − xI)y(x) = − q_n(x)/(b_1 ··· b_{n−1}) e_{n−1}.   (11)
where e_{n−1} is the last column of the n × n identity matrix, with components indexed from zero as in y(x).
- **Problem:** The added 'where …' clause was ported, but the period closing (11) was not changed to a comma. The display ends a sentence that then continues with a lowercase 'where'.
- **Evidence:** alignment.patch d03: `b_{n-1}}e_{n-1}.` → `b_{n-1}}e_{n-1},`. The refined render (p.6 crop at 200 dpi) shows 'e_{n−1}.' followed by 'where'.
- **Fix:** In eq. (11) change the final `e_{n-1}.` to `e_{n-1},`.

### port-jr-5 (JR): Table 1 column not set ragged-right; last row still has stretched spacing (d02-5 column specification missing)

*Location:* p.4, Table 1, 'Established property' column, rows 'No status', 'Index proved by …' · *Area:* port-jr · *Verifier:* confirmed

- **Refined text:** No status | any | Invalid   input,   unavailable   output   file, normalization-range   refusal   with   -w,   or memory exhaustion. | 2
- **Problem:** The row content of d02-5 was ported (the new 'Any of the above … 2' row, and 'refusal with -w, or memory exhaustion'). The column specification change to `>{\raggedright\arraybackslash}p{7.3cm}` was not, so the narrow justified column still shows wide word gaps and mid-word breaks ('certi-fied', 're-quested', 'con-tains').
- **Evidence:** Refined render, p.4: the 'No status' cell is visibly stretched. alignment.patch d02: `p{7.3cm}` → `>{\raggedright\arraybackslash}p{7.3cm}` (finding cross_doc-16).
- **Fix:** Change the Table 1 tabular to `\begin{tabular}{@{}l l >{\raggedright\arraybackslash}p{7.3cm} r@{}}`.

### port-jr-6 (JR): Table 4 still justified (d07-15 missing)

*Location:* p.21, Table 4 · *Area:* port-jr · *Verifier:* confirmed

- **Refined text:** Szegő   derivative   formula   using   the shifted-parameter family; Boundary   count,   then   exact   standard polynomial for n ≤ 2000; Residual enclosure; completeness, di-rected pivot counts …
- **Problem:** The ragged-right column setting of d07-15 was not ported. The narrow justified cells keep the stretched spacing and hyphenation that the change removed.
- **Evidence:** Refined render, p.21. alignment.patch d07: `\begin{tabular}{@{}p{74pt}p{171pt}p{182pt}@{}}` → `>{\raggedright\arraybackslash}` on each column (finding cross_doc-16; baseline showed 'Szegő   derivative   formula   using   the').
- **Fix:** Use `\begin{tabular}{@{}>{\raggedright\arraybackslash}p{74pt}>{\raggedright\arraybackslash}p{171pt}>{\raggedright\arraybackslash}p{182pt}@{}}` for Table 4.

### port-jr-7 (JR): Table 7 still floats ahead of the Section 10 heading and keeps justified columns (d09-1 only partly effective)

*Location:* p.26, Table 7 (above §9.4 'Linux reproduction' and the Section 10 heading) · *Area:* port-jr · *Verifier:* confirmed

- **Refined text:** Generic          exact- polynomial/verified eigenvalue routes | … | User-written      counts      and derivative-weight enclosures … | One pair supported;  user  preci-sion/rounding loop for a decimal string.
- **Problem:** The text reordering of d09-1 was ported: the Section 10 intro and §10.1 now precede 'The individual ingredients …'. However, the table still appears at the top of p.26, inside Section 9 and before the Section 10 heading, ahead of its first citation in §10.1. Its columns are still justified, so the cells have large word gaps and hyphenation ('in-dexed', 'preci-sion'). d09-1 asked for the float after the first §10.1 paragraph, placement [htbp], and ragged-right columns.
- **Evidence:** Refined render, p.26: Table 7 sits above '9.4 Linux reproduction' and '10 Comparison with existing software'; its first citation ('Table 7 separates …') comes below, on the same page. alignment.patch d09: `\begin{table}[htbp]` placed after §10.1 paragraph 1; `p{4.27cm} p{5.15cm} p{5.98cm}` → `>{\raggedright\arraybackslash}p{…}` (findings cross_doc-16, comparisons-17).
- **Fix:** Place the Table 7 float after the first §10.1 paragraph with `[htbp]`, adding `\FloatBarrier` or [!htbp] if needed so it does not precede the Section 10 heading. Set its columns to `>{\raggedright\arraybackslash}p{4.27cm} >{\raggedright\arraybackslash}p{5.15cm} >{\raggedright\arraybackslash}p{5.98cm}`.

### port-jr-8 (JR): Table 5 stacked α/β cells still top-aligned and visually attached to the previous row (d08-6 missing)

*Location:* pp.23-24, Table 5, every row (α, β column) · *Area:* port-jr · *Verifier:* partially_confirmed

- **Refined text:** e.g. row '1000 | 0 / 0 | 100 | all | CE …': the α value '0' sits on a line above the row's other cells, against the bottom of the preceding row band
- **Problem:** The \deightab macro change of d08-6, which centres the stacked α/β pair in its row band, was not ported. As before, α appears to belong to the previous row.
- **Evidence:** Refined render, p.23: in each row, α is printed level with the gap above the row while n, d, mode and the other cells align with β. alignment.patch d08: `\providecommand{\deightab}[2]{\shortstack[l]{$#1$\\$#2$}}` → `{$\vcenter{\baselineskip=10.5pt\lineskiplimit=0pt\vskip2.5pt\hbox{$#1$}\hbox{$#2$}\vskip2.5pt}$}`.
- **Fix:** Replace the \deightab definition with the aligned `\vcenter` version from alignment.patch d08, or with an equivalent vertically centred stack.
- **Verifier's correction:** Table 5 stacked α/β cells are still top-aligned: α sits on a line above the row's other cells, which align with β. d08-6's vertically centred \deightab was not ported. Fix: use the \vcenter definition from alignment.patch d08.

### port-jr-9 (JR): SHA-256 sentence period still set in the code font (d08-2 missing)

*Location:* p.22, §9.1, SHA-256 display · *Area:* port-jr · *Verifier:* confirmed

- **Refined text:** 8db53f0be6e29100ed0fa0cb80a5083eafba00d2619eebb13b59082ad1c59946.
- **Problem:** The period is set in the monospace font and reads as part of the 64-hex-digit hash. d08-2 moved it outside \texttt.
- **Evidence:** PyMuPDF spans: the refined p.22 has a single Inconsolatazi4-Regular span ending '82ad1c59946.'. The aligned PDF has '…082ad1c59946' in Inconsolatazi4 followed by '.' in TeXGyrePagellaX. The original designed has the same defect as the refined draft.
- **Fix:** Write `\footnotesize\texttt{8db53f0be6e29100ed0fa0cb80a5083eafba00d2619eebb13b59082ad1c59946}.`

### port-jr-10 (JR): Table 8 k indices lost their digit-group thin spaces (d09-6 index format not ported)

*Location:* pp.28-29, Table 8: L row 10^6/50, S rows 10^5/50, 10^6/30, 10^7/20 · *Area:* port-jr · *Verifier:* confirmed

- **Refined text:** L 10^6 50 k = 250000 …; S 10^5 50 k = 50000 …; S 10^6 30 k = 500000 …; S 10^7 20 k = 5000000 …
- **Problem:** d09-6 and the route-S package write these indices as $k=250\,000$, $50\,000$, $500\,000$ and $5\,000\,000$, matching the v1.0.2 formatter (index_k()) and Table 5, which prints k = 250 000, 50 000, 500 000, 5 000 000. The refined Table 8 prints them ungrouped, so the same cases are formatted differently in Tables 5 and 8. All numeric timing cells are correct (see verified_ok).
- **Evidence:** docs/audits/2026-10-16-designed-table8-route-s.tex: '$k=50\,000$', '$k=500\,000$', '$k=5\,000\,000$', and the note 'also write the existing L row's index as $k=250\,000$'. Refined render, p.28: 'k = 250000'; p.29: 'k = 50000', 'k = 500000', 'k = 5000000'. Refined p.23-24 (Table 5): 'k = 250 000', 'k = 500 000', 'k = 5 000 000'.
- **Fix:** In Table 8 write `$k=250\,000$`, `$k=50\,000$`, `$k=500\,000$` and `$k=5\,000\,000$`, or regenerate Table 8 with `python -m reproducibility.paper_tables compare …` from v1.0.2.

### port-jr-11 (JR): §10.3 timer pointer shortened from Section 7.1 to Section 7 (d09-8 ported with loss of precision)

*Location:* p.28, §10.3, paragraph 'At high precision and low degree …' · *Area:* port-jr · *Verifier:* confirmed

- **Refined text:** In both runs JacobiRoots's Newton and certificate timers, which start after normalization (Section 7), recorded almost none of its time
- **Problem:** The timer definition ("The summary timers newton= and certificate= start after normalization") is in §7.1. The ported text points to the whole of Section 7 instead of \ref{sec:7.1}.
- **Evidence:** alignment.patch d09: '(Section~\ref{sec:7.1})'. Refined p.18 §7.1: 'The summary timers newton= and certificate= start after normalization.'
- **Fix:** Change '(Section 7)' to '(Section~\ref{sec:7.1})'.

### port-jr-12 (JR): §12 dropped the '(Section 8.3)' pointer for the 139 verification-tool tests (d09-15 ported with small loss)

*Location:* p.30, §12, first paragraph · *Area:* port-jr · *Verifier:* confirmed

- **Refined text:** v1.0.2 adds the route-S comparison session of Table 8, the Windows log of the 139 verification-tool tests, and the revised table formatter …
- **Problem:** The aligned sentence linked the 139 tests to §8.3, the only place they are described ('The release's 139 verification-tool tests …'). The pointer was dropped. The content is otherwise verbatim and correct.
- **Evidence:** alignment.patch d09 §12: '…the Windows log of the 139 verification-tool tests (Section~\ref{sec:8.3}), and the revised table formatter…'. Refined p.22 §8.3 contains the 139-test statement.
- **Fix:** Restore '(Section~\ref{sec:8.3})' after 'verification-tool tests'.

### port-jr-13 (JR): Reference [27] still lacks the issue marker 'no.' (d10-4 missing)

*Location:* p.32, References, [27] Storck 1993 · *Area:* port-jr · *Verifier:* confirmed

- **Refined text:** [27] Ulrike Storck. 1993. Verified calculation of the nodes and weights for Gaussian quadrature formulas. Interval Computations 4 (1993), 114–124.
- **Problem:** In the 1993 volume of Interval Computations, 4 is an issue number, not a volume. d10-4 changed this to 'no. 4', consistent with docs/related-work.md and v5. The refined entry keeps the original form.
- **Evidence:** alignment.patch d10: `\emph{Interval Computations} 4 (1993)` → `\emph{Interval Computations}, no.~4 (1993), 114--124.` (finding comparisons-17); docs/related-work.md:473 'Interval Computations 1993(4) 114–124'.
- **Fix:** Set the journal line to `\emph{Interval Computations}, no.~4 (1993), 114--124.`

### port-jr-14 (JR): En dashes replaced by hyphens throughout, including the ported ranges; one straight apostrophe

*Location:* Whole document, e.g. title (p.1), abstract (p.1), §1.1 (p.2), §10.2-§11 (pp.27-30), §7.3 (p.20) · *Area:* port-jr · *Verifier:* confirmed

- **Refined text:** Certified Gauss-Jacobi Nodes and Weights …; JacobiRoots was 2.2-3.7 times faster …; by 83-104 milliseconds per case; load … was 0.0-81.2% … 6.2-25.0%; 0.95-1.26 microseconds … 0.60-0.88 microseconds; 47.7-47.8 and 37.8-37.9 seconds; (Sections 5-6); (6)-(8); (22)-(26); Christoffel-Darboux; Golub-Welsch; … the C++ library's vector size limit …
- **Problem:** Every `--` in running text (number ranges, equation and section ranges, two-name compounds such as Gauss–Jacobi) now renders as a hyphen. This includes the ranges in the ported route-S text and the title. En dashes survive only in citation ranges and the bibliography. The aligned and original drafts used en dashes. In the ported §7.3 sentence, 'library's' also has a straight ASCII apostrophe where the rest of the text has typographic ones.
- **Evidence:** Glyph counts (PyMuPDF): refined en dash 22 (all in citation ranges [12–15], [3, 12–14] and reference page ranges), 'Gauss-Jacobi' with U+002D 11 times, 'Gauss–Jacobi' 0. The aligned PDF has 88 en dashes and 'Gauss–Jacobi' 11 times; the original designed PDF has 74 and 11. The 300-dpi crop of p.28 shows '2.2-3.7' with a short hyphen; the aligned p.1 title shows 'Gauss–Jacobi' with an en dash. The regex `\w'\w` matches 'library's' only in the refined PDF.
- **Fix:** Restore `--` (en dash) for all numeric, equation and section ranges and for the paired-name compounds Gauss--Jacobi, Gauss--Legendre, Christoffel--Darboux and Golub--Welsch, as in alignment.patch. Replace the straight apostrophe in 'library's' with a typographic one (plain `'` in LaTeX source).

### VJR-6 (JR): Abstract grew to 266 words and fills most of page 1

*Location:* p1 abstract · *Area:* visual-jr · *Verifier:* partially_confirmed

- **Refined text:** "... For selected pairs at degrees 10^4 to 10^7 with d ≤ 100, JacobiRoots was 2.2-3.7 times faster than an author-written Python route on Arb under the baseline-adjusted boundary. The ranking reverses under that boundary at degrees 100 and 50 with d = 1000 and 10^4, respectively. These ratios compare the specified implementations, not pure algorithmic cost. ..."
- **Problem:** The abstract is now 266 words, against 200 in the designed draft and about 235 expected from the route-S package (+35 words). The shaded box takes about 60% of page 1. TOMS-style abstracts are normally kept to about 200–250 words; this one has three sentences of timing detail and a caveat that §10 already gives.
- **Evidence:** Word counts from the text between ABSTRACT and CCS Concepts: designed 200, refined 266. Route-S edit package §5: "the abstract grows by about 35 words. If the venue's limit is tight, drop the clause ...". jr-p01.png vs designed-p01.png: the box ends at y≈1075 vs y≈970.
- **Fix:** Shorten the route-S part to one sentence, e.g.: "For one selected pair at degrees 10^4–10^7 and d ≤ 100, JacobiRoots was 2.2–3.7 times faster than an author-written Python route on Arb; at d = 1000 and 10^4 that route was faster once start-up is excluded." Drop "These ratios compare the specified implementations, not pure algorithmic cost." (it is stated in §10.3 and §11).
- **Verifier's correction:** Optional tightening: "For selected pairs at degrees 10^4–10^7 with d ≤ 100, JacobiRoots was 2.2–3.7 times faster than an author-written Python route on Arb under the baseline-adjusted boundary; that route was faster at n = 100, d = 1000 under that boundary and at n = 50, d = 10^4 under both boundaries." Drop the sentence 'These ratios compare the specified implementations, not pure algorithmic cost.', which §10.3 and §11 already state.

### VJR-7 (JR): Table 7 floats ahead of §9.4 and the §10 heading

*Location:* p26 Table 7 · *Area:* visual-jr · *Verifier:* confirmed

- **Refined text:** Page 26 opens with "Table 7. Scope and output guarantees of the principal alternatives.", followed by "9.4 Linux reproduction" and then "10 Comparison with existing software"; the first citation is in §10.1 at the bottom of p26.
- **Problem:** The table belongs to §10.1 but appears above the end of §9, before its section heading. The aligned rebuild had moved the float after the first paragraph of §10.1, so that it sits after the §10 heading.
- **Evidence:** jr-p26.png. CHANGES-designed.md line 287: "The Table 7 float ... moved to just after the first paragraph of Section 10.1, where it is first cited, with placement [htbp] ... now sits on p.26 after the Section 10 heading". al-p26.png shows it below the §10 material.
- **Fix:** Move the Table 7 environment to after the first paragraph of §10.1, use [tbp], and add \FloatBarrier (placeins) before \section{Comparison with existing software} if needed.

### VJR-8 (JR): Eq. (11) ends with a period although a 'where' clause follows

*Location:* p6 §3.2, eq. (11) · *Area:* visual-jr · *Verifier:* confirmed

- **Refined text:** "(J_n − xI)y(x) = −q_n(x)/(b_1···b_{n−1}) e_{n−1}.  (11)  where e_{n−1} is the last column of the n × n identity matrix ..."
- **Problem:** The sentence continues with a lowercase "where" clause after the display, so the display must end with a comma. The aligned edit that added the clause also changed the period to a comma. The refined draft kept the clause but not the comma.
- **Evidence:** Zoom eq11.png (300 dpi) shows the period. Aligned d03.tex:51 ends "e_{n-1},". CHANGES-designed.md line 57: "Eq. (11): the closing period became a comma, and a clause was added". The jr_vs_aligned diff confirms ORIG ',' → NEW '.'.
- **Fix:** End the display with "e_{n-1},".

### VJR-9 (JR): Status identifiers split across lines at underscores

*Location:* p8 §4.4 last paragraph; p11 §5.3; p17 §6.5 · *Area:* visual-jr · *Verifier:* confirmed

- **Refined text:** p8 "... ends DIGITS_NOT_ / CERTIFIED after all three."; p11 "Success is reported as ISOLATED_BY_BRUNS or ISOLATED_BY_ / STURM."; p17 "under WEIGHTS_ / NOT_CERTIFIED, subject to the precedence in Table 1."
- **Problem:** The monospace status names that readers grep for in program output break across lines without a hyphen. They look like two tokens, and they cannot be copied from the PDF in one piece. The aligned build kept them whole (jr_vs_aligned diff: ORIG 'DIGITS_NOT_CERTIFIED' → NEW 'DIGITS_NOT_ CERTIFIED'; same for ISOLATED_BY_STURM).
- **Evidence:** jr-p08.png line 1495, jr-p11.png line 1252, jr-p17.png line 1245 (y-pixel); refined diff jr_vs_aligned.txt entries for DIGITS_NOT_CERTIFIED and ISOLATED_BY_STURM.
- **Fix:** Wrap each name in \mbox{\texttt{...}}, or redefine the status macro to \mbox. If an overfull line results, reword locally (e.g. "ends with status \mbox{\texttt{DIGITS\_NOT\_CERTIFIED}}").
- **Verifier's correction:** The names break at underscores because \texttt{..\_..} allows a line break there. The aligned source used the same markup and avoided the break only by chance of line breaking. Wrap the names in \mbox (or a status macro that uses \mbox) to prevent it.

### VJR-10 (JR): SHA-256 sentence period set in the code font

*Location:* p22 §9.1 · *Area:* visual-jr · *Verifier:* confirmed

- **Refined text:** "8db53f0be6e29100ed0fa0cb80a5083eafba00d2619eebb13b59082ad1c59946."
- **Problem:** The final period sits inside the monospace hash, so a reader copying the checksum picks up a trailing '.'. The aligned edit moved it outside the code font; it was not ported.
- **Evidence:** PyMuPDF span on p22: the text '8db53f...c59946.' is in font Inconsolatazi4-Regular (the period is part of the mono span). CHANGES-designed.md line 242: "The hash is 64 hex digits without a period ... The sentence period now sits outside the code font."
- **Fix:** Write \texttt{8db53f0b...ad1c59946}. with the period after the closing brace, or drop the period after the displayed hash.

### VJR-11 (JR): Straight typewriter apostrophe in 'library's'

*Location:* p20 §7.3, first line · *Area:* visual-jr · *Verifier:* confirmed

- **Refined text:** "the degree bound exceeds the C++ library's vector size limit of about 1.15 · 10^18"
- **Problem:** This is the only straight ASCII apostrophe in the article. Every other possessive ("program’s", "executable’s") uses the curly right quote of the body font.
- **Evidence:** Zoom lib2.png (300 dpi) shows a vertical tick; grep of jr_mu.txt finds a single U+0027 (line 1308).
- **Fix:** Use a proper apostrophe in the source: replace a literal Unicode/verbatim ' with the standard TeX ' (or ’), outside any \texttt or \verb context.

### VJR-12 (JR): Bar spacing in Table 3 caption: '| log Γ(a)|'

*Location:* p19 Table 3 caption · *Area:* visual-jr · *Verifier:* confirmed

- **Refined text:** "where the integer L(a), obtained from bit lengths, satisfies | log Γ(a)| < 2^{L(a)} and a < 2^{L(a)}."
- **Problem:** A plain '|' followed by the \log operator gets operator spacing, so a gap opens after the opening bar and the two bars do not match. The defect comes from our aligned source and was inherited.
- **Evidence:** Zoom t3cap.png (300 dpi); aligned d07.tex:28 '$|\log\Gamma(a)|<2^{L(a)}$'.
- **Fix:** Write $\lvert\log\Gamma(a)\rvert<2^{L(a)}$.

### VJR-13 (JR): Continuation captions of Tables 5 and 8 sit on a stray shaded box; panel rows are narrower than data rows

*Location:* p24 'Table 5. Native runs (continued).'; p29 'Table 8. Completed comparisons (continued).'; panel rows on pp. 23–24, 28–29 · *Area:* visual-jr · *Verifier:* confirmed

- **Refined text:** "Table 5. Native runs (continued)." / "Table 8. Completed comparisons (continued)." printed over a light-grey rectangle spanning the table width; the shading of 'Complete rules', 'Inputs without weights', 'Failure outcomes' and the Table 8 panel rows ends about 12 px short of the data-row shading.
- **Problem:** The longtable \endhead row colour bleeds behind the continuation caption. The group-row \rowcolor spans one column fewer, or uses a different width, than the data rows, which leaves a ragged right edge. This is inherited from the designed layout (designed-p22.png) but is visible on every continuation page.
- **Evidence:** jr-p24.png top (grey box from x≈190 to x≈1048 behind the caption); jr-p29.png top; p24tab.png zoom shows panel shading ending at x≈1823 vs 1845 for data rows (300 dpi).
- **Fix:** Put the continuation caption in \endhead before the \rowcolor'd header line, or reset with \rowcolor{white} or \hiderowcolors around it. Make the panel macro span all columns: \multicolumn{9}{@{}l@{}}{...} for Table 5 and \multicolumn{8}{...} for Table 8, with the same \rowcolor.

### VJR-14 (JR): Reference-list formatting defects ([6], [18], [21], [22])

*Location:* pp. 31–32 References · *Area:* visual-jr · *Verifier:* partially_confirmed

- **Refined text:** [6] "... Master’s thesis. Ivane Javakhishvili Tbilisi State University. Master’s thesis completed in 2009. Supervisor: Tamaz Vashakmadze."; [21] "Computing real roots of real polynomials . . . and now for real!. In Proceedings ..."; [22] "F. W. J. Olver, A. B. Olde Daalhuis, ... and M. A. McClain. 2026. NIST Digital Library of Mathematical Functions. https://dlmf.nist.gov/. F. W. J. Olver et al., editors. Release 1.2.8 of 2026-09-15."; [18] "doi:10.1137/ / 120889873" broken at the slash.
- **Problem:** [6] repeats "Master’s thesis" and the year. [21] has double terminal punctuation "!.". [22] repeats the editors after listing them as authors. [18] splits the DOI across lines. All of these are inherited from the designed draft.
- **Evidence:** jr-p31.png, jr-p32.png; same strings in designed_mu.txt lines 2333–2334, 2369, 2373.
- **Fix:** [6]: "... Master’s thesis, Ivane Javakhishvili Tbilisi State University. Supervisor: Tamaz Vashakmadze."
[21]: "... and now for real! In Proceedings ..." (suppress the added period).
[22]: drop "F. W. J. Olver et al., editors."
[18]: let \url/\doi break, or accept the break, but keep the same style for all DOIs.
- **Verifier's correction:** Keep the fixes for [6], [21] and [22]. Drop the [18] DOI line break as a defect: breaking after '/' is standard URL breaking.

### algo-opm-2 (OPM): En dashes replaced by hyphens throughout §5–6, and a straight apostrophe in MPFR's

*Location:* pp. 9–18: §5 heading (p. 9), §5.2 (p. 10), Algorithm 2 (p. 11), §5.7 (p. 14), §5.7/§5.8 (p. 15), Prop. 7 proof (p. 16), Algorithm 5 (p. 17), §5.11 and §6.1 (p. 18) · *Area:* algo-opm · *Verifier:* confirmed

- **Refined text:** "5. Certified general Jacobi nodes and Gauss-Jacobi weights"; "Eqs. 3.5.33_1-3.5.33_2"; "the tests in Sections 5.4-5.6 decide acceptance"; "The Golub-Welsch identity"; "Christoffel-Darboux" (twice); "the Cauchy-Schwarz inequality"; "form (57)-(58)"; "trial spaces of Sections 3-4"; "Faddeev-LeVerrier recurrence"; "in MPFR's convention"
- **Problem:** The scouting suspicion is confirmed visually. Two-name compounds and number ranges that v5 set with en dashes (Gauss–Jacobi, Golub–Welsch, Christoffel–Darboux, Cauchy–Schwarz, ranges such as 5.4–5.6 and (57)–(58)) are now set with hyphens. The text layer of pp. 9–18 contains 0 U+2013 characters, against 13 on the corresponding v5 pages, and the whole document has 26, against 110 in v5. The aligned source uses `--` (e.g. v04.tex:2 'Gauss--Jacobi weights'). In addition, 'MPFR's' on p. 15 renders with a straight typewriter apostrophe, while v5 has a typographic one.
- **Evidence:** 400-dpi crops: refined p. 9 heading 'Gauss-Jacobi' shows a short hyphen, while v5 p. 9 shows an en dash 'Gauss–Jacobi'; refined p. 11 '5.4-5.6' is a hyphen; refined p. 15 'MPFR's' has a straight apostrophe. PyMuPDF counts: refined 'Gauss-Jacobi' 8, 'Gauss–Jacobi' 0; v5 'Gauss–Jacobi' 7, 'Gauss-Jacobi' 0; refined contains "MPFR's" (straight) once.
- **Fix:** Restore en dashes: Gauss–Jacobi, Golub–Welsch, Christoffel–Darboux, Cauchy–Schwarz, Faddeev–LeVerrier, and the ranges 3.5.33_1–3.5.33_2, 5.4–5.6, (57)–(58), 3–4 (also 9.4–9.5 elsewhere). In LaTeX use `--`, and make sure the build pipeline does not normalize U+2013 to '-'. Typeset the apostrophe as MPFR’s, i.e. a plain LaTeX ' outside verbatim/upquote.
- **Verifier's correction:** Restore en dashes throughout, not only in §5-6 (e.g. p. 2 'Faddeev–LeVerrier' and 'Sections 9.4–9.5'): Gauss–Jacobi, Golub–Welsch, Christoffel–Darboux, Cauchy–Schwarz, Faddeev–LeVerrier, and the ranges 3.5.33_1–3.5.33_2, 5.4–5.6, (57)–(58), 3–4, 9.4–9.5. Use `--` in LaTeX, and stop the pipeline normalizing U+2013. Set MPFR’s on p. 15 with a typographic apostrophe.

### algo-opm-3 (OPM): Merge artifact: "vanishes and a_k = 0 and"

*Location:* p. 10, §5.2, sentence introducing (31) · *Area:* algo-opm · *Verifier:* confirmed

- **Refined text:** When α = β = a, the diagonal in (30) vanishes and a_k = 0 and
- **Problem:** The authors kept v5's 'a_k = 0 and' and also inserted the aligned wording 'the diagonal in (30) vanishes and'. The result says the same thing twice and runs two 'and's together before the display. The aligned source v04.tex:33 reads 'When $\alpha=\beta=a$, the diagonal in \eqref{eq:30} vanishes and', followed directly by (31).
- **Evidence:** opm_vs_aligned.txt: '[insert] ...diagonal in ( 30 ) vanishes ORIG: (empty) NEW: and ak = 0'; page image opm-p10.png.
- **Fix:** Write "When α = β = a, every a_k in (30) vanishes and" (or keep the aligned wording "the diagonal in (30) vanishes and"), followed by (31).
- **Verifier's correction:** Write 'When α = β = a, the diagonal in (30) vanishes and' (aligned wording), or 'When α = β = a, (30) reduces to a_k = 0 and', followed by (31).

### algo-opm-5 (OPM): Aligned edit 'root or weight line' not ported

*Location:* p. 18, §5.10, first paragraph · *Area:* algo-opm · *Verifier:* confirmed

- **Refined text:** The status is attached to the whole run, not to each root line; diagnostics identify a limited number of failed nodes and summarize further failures.
- **Problem:** The aligned rebuild (v5/chunks/v05.tex:106) reads 'not to each root or weight line'. With -w the summary status (e.g. WEIGHTS_NOT_CERTIFIED) also is not attached to individual weight lines: an undecided weight line is printed in the same form as a certified one (main.cpp:1569-1572). The refined draft keeps v5's narrower wording, so the reader is not told that weight lines carry no per-line status either.
- **Evidence:** opm_vs_aligned.txt: '[delete] ...run , not to each root ORIG: or weight NEW: (empty)'; main.cpp:1572 prints 'weight[%ld] = %s  radius <= ...' with no status for both decided and undecided enclosures.
- **Fix:** Write "The status is attached to the whole run, not to each root or weight line;".
- **Verifier's correction:** Write 'The status is attached to the whole run, not to each root or weight line;'.

### cross-5 (OPM): Sweep moment count: OPM's '393 moment sum rules' vs JR's '1,965 moment inclusions ... in 393 complete-rule runs'

*Location:* OPM p.27 §9.4 'Normalization sweep'; JR p.25 §9.3 and Table 6 · *Area:* cross · *Verifier:* partially_confirmed

- **Refined text:** OPM: "The 101 in-range pairs produced independently checked weights: 2,017 weights and 393 moment sum rules." JR: "with 2,017 printed weights checked and 1,965 moment inclusions through degree 4 in 393 complete-rule runs".
- **Problem:** In the tooling, 393 is the number of complete-rule runs whose moment checks through degree 4 all passed (sum_rule_verified per run). Each such run checks five moments, so there are 1,965 inclusions. OPM's phrase reads as 393 individual moment checks, which conflicts with JR. It also conflicts with OPM's own §9.4 usage, where a moment inclusion means one μ_j check.
- **Evidence:** normalization-sweep.json summary: sum_rules_verified = 393, and each run record lists moment_orders_verified [0,1,2,3,4]. 393 × 5 = 1,965. normalization_sweep.py lines 473 and 583-584 count one 'sum_rule' per run.
- **Fix:** In OPM, change the phrase to "2,017 weights, and moment inclusions μ0,…,μ4 (1,965 in total) in 393 complete-rule runs".
- **Verifier's correction:** OPM: "2,017 weights, and moment inclusions μ0,…,μ4 in 393 complete-rule runs (1,965 in total)".

### cross-12 (OPM): OPM reference [47] and the title block have punctuation defects

*Location:* OPM p.35 ref [47]; OPM p.1 title block · *Area:* cross · *Verifier:* confirmed

- **Refined text:** [47]: "... and reports the later selected-node comparison., 2026." Title block: "Companion report - evidence snapshot v1.0.1"
- **Problem:** The [47] annotation ends with a stray ".," before the year. The title-block line uses a spaced hyphen where a dash is meant. Both are confirmed visually.
- **Evidence:** Crops opm-p35-clip.png and opm-p01-clip.png in agents/refined-review/cross/.
- **Fix:** For [47], write: "... Shares the native correctness evidence with this companion report and reports the later selected-node comparison. 2026." In BibTeX, move the annotation to 'note' without a trailing period. For the title block, write "Companion report --- evidence snapshot v1.0.1" (or an en dash).
- **Verifier's correction:** [47]: "... Shares the native correctness evidence with this companion report and reports the later selected-node comparison. 2026." Put the annotation in BibTeX 'note' without a trailing period, and write Gauss--Jacobi in the title. Title block: "Companion report --- evidence snapshot v1.0.1" (or a spaced en dash).

### cross-13 (OPM): Linux Python version: OPM says '3.12', JR says '3.12.15'

*Location:* OPM p.28 §9.4 'Linux reproduction'; JR p.26 §9.4 · *Area:* cross · *Verifier:* confirmed

- **Refined text:** OPM: "... Ubuntu 24.04 with GCC 13.3.0, GMP 6.3.0, MPFR 4.2.1, Python 3.12, and python-flint 0.9.0." JR: "... Python 3.12.15 and python-flint 0.9.0."
- **Problem:** The drafts give the same environment with different precision.
- **Evidence:** reproducibility/results/2026-10-07-linux/README.md: 'Python 3.12.15'. workflow-run.log: 'Python/3.12.15'.
- **Fix:** Write "Python 3.12.15" in OPM.
- **Verifier's correction:** OPM §9.4: "... MPFR 4.2.1, Python 3.12.15, and python-flint 0.9.0."

### EV-9 (OPM): OPM's independent-checker paragraph lost the derivative-identity citation, and [33] now follows 'MPFR log-gamma' (regression of an aligned edit)

*Location:* OPM p.27 §9.4 'Independent reference check', sentence after the Szegő formula · *Area:* evidence · *Verifier:* partially_confirmed

- **Refined text:** "The derivative is evaluated through the (α + 1, β + 1) family and gamma values through Arb, rather than through node products, eigenvector bounds, or MPFR log-gamma [33]."
- **Problem:** The aligned rebuild cited the identity P_n^(α,β)' = ½(n+α+β+1)P_{n−1}^(α+1,β+1) as [5], Eq. 18.9.15 (DLMF). It also kept [33] (Szegő) on the formula only. The refined text deletes the DLMF locator and attaches Szegő to 'MPFR log-gamma', which Szegő does not cover. This is earlier finding gap-citations-11, fixed in the aligned rebuild and lost in the refined version.
- **Evidence:** The opm_vs_aligned.txt diff shows '[delete] ..., β + 1 ) family ORIG: [ 5 ] , Eq . 18 . 9 . 15 ,' and '[insert] ... MPFR log - gamma NEW: [ 33 ]'. DLMF 18.9.15 is the derivative identity; JR p.21 §8.2 states the same identity.
- **Fix:** Write: "The derivative is evaluated through the (α + 1, β + 1) family [5, Eq. 18.9.15] and gamma values through Arb, rather than through node products, eigenvector bounds, or MPFR log-gamma."
- **Verifier's correction:** Move the citation to the identity and give a locator: "The derivative is evaluated through the (α + 1, β + 1) family [5, Eq. 18.9.15] and gamma values through Arb, rather than through node products, eigenvector bounds, or MPFR log-gamma."

### EV-11 (OPM): OPM counts the sweep's moment checks as '393 moment sum rules'; these are 393 runs with 1,965 inclusions μ0..μ4, as JR states

*Location:* OPM p.27 §9.4 'Normalization sweep', first paragraph · *Area:* evidence · *Verifier:* partially_confirmed

- **Refined text:** "The 101 in-range pairs produced independently checked weights: 2,017 weights and 393 moment sum rules."
- **Problem:** The 393 counts complete-rule runs, each verified for μ0..μ4. In the native paragraph OPM counts single moment inclusions, and JR §9.3 writes '1,965 moment inclusions through degree 4 in 393 complete-rule runs'. The two drafts therefore report the same records in different units.
- **Evidence:** normalization-sweep.json summary.total: sum_rules_verified 393, all_roots_runs 409, of which 16 were refused. Each run checks 5 moments (n ∈ {3,8}), so 393 × 5 = 1,965.
- **Fix:** Replace with: "2,017 weights and 1,965 moment inclusions through degree 4 in 393 complete-rule runs."
- **Verifier's correction:** Optional, for consistency with JR: "2,017 weights and 1,965 moment inclusions through degree 4 in 393 complete-rule runs." The current wording is correct in the sweep tool's own unit (one μ0..μ4 sum rule per run).

### EV-13 (OPM): OPM Table 5 shows '-' for the NC/SF/BSF weight bound without explanation; reference [47] ends with '.,'

*Location:* OPM p.26 Table 5 failure rows; p.35 reference [47] · *Area:* evidence · *Verifier:* partially_confirmed

- **Refined text:** Table 5: "13 −1/2 −1/2 5 all NC 3.01×10^−1 - 0.0146 ...". [47]: "... and reports the later selected-node comparison., 2026."
- **Problem:** The program prints max_weight_relradius<=inf for these runs. JR's caption explains this ('The NC, SF and BSF outcomes report an infinite summary weight bound'), but OPM's caption does not. Reference [47] has double punctuation.
- **Evidence:** windows/native-results.json summary.raw for fail-complete-B1, fail-index-k-B1 and fail-bruns-k-B1: Rw=inf. Rendered OPM p.35 (opm-p35-clip.png).
- **Fix:** Add to the OPM Table 5 caption: "A hyphen marks runs without printed weights; NC, SF and BSF print an infinite summary weight bound." In [47], delete the period before ', 2026'.
- **Verifier's correction:** Add to the OPM Table 5 caption: "A hyphen marks runs without printed weights or with an infinite summary weight bound (NC, SF, BSF)." In [47], delete the period before ', 2026'.

### NOPM-6 (OPM): Notation regressions: θ declared without qualifier although θ_{k+1} is the Bruns angle; ϱ in (27) undefined

*Location:* p4 §2 notation paragraph; p13 §5.5 (45); p8 §4.4 (27) · *Area:* new-opm · *Verifier:* partially_confirmed

- **Refined text:** p4: "λ for a Gegenbauer parameter, and θ for the numerical value of the formal parameter t." p13: "With the zero-based convention ξ_k = cos θ_{k+1}, it reads". p8: "For any proposed stationary split K = B + R, convergence from every initial vector still requires ϱ(B^{-1}R) < 1. (27)"
- **Problem:** (a) The aligned edit "an unsubscripted θ" was removed, but §5.5 still uses θ_{k+1} for the Bruns zero angle. As written, §2's declaration of θ conflicts with that use. (b) The aligned words "the spectral-radius condition" were removed, and ϱ is not defined anywhere else; it is distinct from the residual radius ρ of (42) and (74). Both edits had been made to close audit findings.
- **Evidence:** CHANGES-v5.md line 347 (aligned: "and {+an unsubscripted+} $\theta$") and line 359 ("still requires {+the spectral-radius condition+}"). Refined opm_mu.txt lines 662-663 and the §5.5 text on p13.
- **Fix:** p4: "... and an unsubscripted θ for the numerical value of the formal parameter t." p8: "... convergence from every initial vector still requires the spectral-radius condition ϱ(B^{-1}R) < 1."
- **Verifier's correction:** Optional clarity edits: p4 'and an unsubscripted θ for the numerical value of the formal parameter t'; p8 'still requires the spectral-radius condition ϱ(B^{-1}R) < 1'.

### NOPM-8 (OPM): Two reverted evidence-wording fixes: "root line" omits weight lines; "requests of 10^4 digits ... cases" (only one such run)

*Location:* p18 §5.10 (status paragraph); p25 §9.4 "Native results" · *Area:* new-opm · *Verifier:* partially_confirmed

- **Refined text:** p18: "The status is attached to the whole run, not to each root line; diagnostics identify a limited number of failed nodes ..."; p25: "The complete-rule maximum is n = 10^4; selected pairs reach n = 10^7; requests of 10^4 digits occur in separate smaller-order cases."
- **Problem:** (a) Runs with -w print weight lines, and the run status also governs them, as the preceding sentences on weight lines say. The aligned "root or weight line" was reverted. (b) Only one Table 5 run requests 10^4 digits, so "requests of 10^4 digits ... cases" is wrong in number. The aligned "requests through 10^4 digits" (d = 1000, 5000 and 10^4 in several runs) matched both the data and the abstract (p1: "requests through 10^4 digits").
- **Evidence:** The native case list (2026-10-07-windows/native-results.json) has a single d=10000 case, gen-50-k0-d10000; gen-100-k0-d5000, gen-1000-k10-d1000, gen-100-d1000 and gen-1000-d1000 are the other high-precision requests. CHANGES-v5.md line 149 holds the aligned "not to each root {+or weight+} line".
- **Fix:** p18: "... not to each root or weight line; ...". p25: "... requests through 10^4 digits occur in separate smaller-order cases."
- **Verifier's correction:** p18: 'not to each root or weight line'. p25: 'requests through 10^4 digits occur in separate smaller-order cases'.

### NOPM-9 (OPM): Self-description still says "article" after the switch to "companion report"

*Location:* p1 Abstract; p1 §1; p31 §11 · *Area:* new-opm · *Verifier:* partially_confirmed

- **Refined text:** p1: "This article connects orthogonal-polynomial boundary-value discretization with certified characteristic computation."; p1: "The article has four connected components."; p31: "The article connects the thesis and secular-equation work to a specified general nodes-and-weights implementation"
- **Problem:** The new title line and the §1 and Declarations text call the document a companion report and call [47] "the standalone article". The three remaining uses of "article" for this document make the reader unsure which document is meant. The abstract also does not mention the companion relationship.
- **Evidence:** The only self-references are opm_mu.txt lines 11, 40 and 2970. The new uses "companion report" are at lines 9, 58, 3053 and 3184.
- **Fix:** Replace with "This companion report connects ...", "The report has four connected components." and "The report connects the thesis ...". Add to the abstract: "It is a companion to the standalone JacobiRoots article [47], with which it shares the native correctness evidence."
- **Verifier's correction:** 'This companion report connects ...', 'The report has four connected components.', 'The report connects the thesis ...'. Optionally add the companion relationship to the abstract (see NOPM-1).

### NOPM-10 (OPM): En dashes replaced by hyphens throughout; spaced hyphen in the title line

*Location:* Whole document; e.g. p1 title line, Abstract, Keywords; p2 §1.2; p27-28 §9.4; reference titles pp. 33-35 · *Area:* new-opm · *Verifier:* confirmed

- **Refined text:** p1: "Companion report - evidence snapshot v1.0.1"; "selected node-weight pairs", "Gauss-Legendre routines", "Keywords: Legendre-Galerkin method; ... Gauss-Jacobi quadrature"; p2: "Sections 9.4-9.5", "Faddeev-LeVerrier", "determinant-adjugate"; p28: "28.5-29.1 s ..., 33-38.9 s"; p10: "Eqs. 3.5.33_1-3.5.33_2"; refs: "[10] ... Leverrier-Faddeev ...", "[7] ... 27(1-3)"
- **Problem:** The aligned PDF has 111 en dashes; the refined PDF has 26, and all 26 are page ranges in the references. Every en dash in body text and in reference titles became a hyphen: name pairs (Gauss–Jacobi, Christoffel–Darboux, Golub–Welsch, Cauchy–Schwarz, Faddeev–LeVerrier, Dandelin–Lobachevsky–Graeffe, Gil–Segura–Temme), number and section ranges, and node–weight. The ranges now read like minus signs or hyphenated compounds ("33-38.9 s"). The title line uses a spaced hyphen as a dash. The refined PDF metadata says "LaTeX via pandoc", which probably explains the loss.
- **Evidence:** pdftotext counts of the en dash: v5-aligned.pdf 111, opm_refined.pdf 26 (all on lines 2344-2481, reference page ranges). Page images p1, p2 and p27 show hyphens. The 'Gauss-' count is 21 in the refined text and 1 in the aligned text.
- **Fix:** Restore en dashes (-- in LaTeX, or enable pandoc smart typography and write -- in the source) for name pairs, ranges and node–weight, including in reference titles. Set the title line as "Companion report — evidence snapshot v1.0.1" (em dash) or "Companion report; evidence snapshot v1.0.1".

### NOPM-11 (OPM): Restyled bibliography: inconsistent name forms, same author as Revaz/Rezo, stray punctuation, split DOIs

*Location:* References pp. 33-35 · *Area:* new-opm · *Verifier:* confirmed

- **Refined text:** "[1] Revaz Chikashua. ... 2009. Supervisor: Tamaz Vashakmadze; author-supplied thesis, 2009."; "[2] Tamaz S. Vashakmadze, Rezo Chikashua, and Gela Manelidze. ... doi: 10.1063/1.48 25715."; "[3] ... URL h t t p s : / / g i t h u b . c o m ..."; "[4] Jie Shen. Efficient spectral-Galerkin method I. direct solvers ..."; "[8] J. H. Wilkinson."; "[17] T. S. Vashakmadze."; "[28] U. Storck."; "[41] D. K. Faddeev and V. N. Faddeeva."; "[23] ... doi: 10.1137/18 M1170133."; "[37] ... Society for Industrial and Applied Mathematics, 1998."; "[47] ... reports the later selected-node comparison., 2026."
- **Problem:** The new author-year-style list expands most initials to full given names but leaves others as initials ([8], [17], [28], [41]). The same co-author appears as "Revaz Chikashua" in [1], [3] and [47] and as "Rezo Chikashua" in [2]. The same first author appears as "Tamaz S.", "Tamaz" and "T. S.". Given names absent from the earlier records (for example Gela Manelidze, Bo Yu, Takuya Kitamoto) need checking against the published bylines. Other faults: the year is duplicated in [1]; [4] has the lowercased "direct" after "I."; [47] ends with the stray "comparison., 2026."; [3]'s URL is letter-spaced; the DOIs in [2] and [23] break at a visible space; [37] lacks a place of publication while other books have one; and [13] has an unlabelled arXiv entry.
- **Evidence:** The page-image clip of p33 shows [1]-[5]. The p35 clip shows [45]-[47]. opm_mu.txt lines 3062-3185. JR's refined [31] also uses "Rezo Chikashua" (jr_mu.txt line 2663), so the as-published name must be checked once and used deliberately.
- **Fix:** Use one name convention for all entries: either initials everywhere, or full names checked against each source. Give a deliberate form for the co-author and, if AIP prints "Rezo", keep it only in [2]. [1]: "... Master's thesis, Ivane Javakhishvili Tbilisi State University, 2009. Supervisor: Tamaz Vashakmadze." [4]: "... method I. Direct solvers ..." (protect the capital in BibTeX). [47]: "... Standalone mathematical-software manuscript, 2026; evidence snapshot v1.0.2; shares the native correctness evidence with this companion report and reports the later selected-node comparison." Typeset URLs and DOIs with \url/\doi so they break without spaces. Add "Philadelphia, PA" to [37]. Write [13] as "arXiv:2011.12573, 2020. doi: 10.48550/arXiv.2011.12573".

### NOPM-12 (OPM): Small new wording and typesetting slips

*Location:* p10 §5.2; p15 §5.7; p24 §9.4 · *Area:* new-opm · *Verifier:* confirmed

- **Refined text:** p10: "When α = β = a, the diagonal in (30) vanishes and a_k = 0 and b_1^2 = 1/(2a+3), ..."; p15: "±2^24 in MPFR's convention"; p24: "decided exactly through Szegő's formula"
- **Problem:** The added "and a_k = 0" duplicates "the diagonal ... vanishes" with a double "and". The pages use two straight typewriter apostrophes (MPFR's, Szegő's) where the rest of the document has typographic ones (Szegő’s on p27).
- **Evidence:** opm_mu.txt line 736 and lines 1111/1883. The p24 page-image clip shows the straight apostrophe in "Szegő's".
- **Fix:** p10: "When α = β = a, the diagonal in (30) vanishes (a_k = 0), and b_1^2 = ...". Use ’ (or `` / '' in LaTeX) in "MPFR’s" and "Szegő’s".

### port-opm-2 (OPM): Section 2 qualifier "an unsubscripted" theta dropped (change v02-2 missing)

*Location:* p.4, Section 2, notation paragraph · *Area:* port-opm · *Verifier:* confirmed

- **Refined text:** "λ for a Gegenbauer parameter, and θ for the numerical value of the formal parameter t."
- **Problem:** The aligned text reads "and an unsubscripted θ for the numerical value of the formal parameter t". The qualifier was added so the declaration stays true whether or not Section 5.5 renames the Bruns angle θ_{k+1}. The refined draft rewrote this paragraph (adding the b^(w), η_θ, ρ_c and (G) sentences) but dropped the qualifier, and it also did not rename θ_{k+1} (port-opm-1). The declaration is therefore false as printed.
- **Evidence:** CHANGES-v5.md v02-2 and word diff: "{+an unsubscripted+} $\theta$ for the numerical value". opm_vs_aligned.txt: "[delete] ...λ for a Gegenbauer parameter, and ORIG: an unsubscripted". Refined opm_mu.txt line 219.
- **Fix:** Either restore "and an unsubscripted $\theta$ for the numerical value of the formal parameter $t$", or apply port-opm-1 (vartheta_{k+1}). Applying port-opm-1 alone makes the current wording correct.
- **Verifier's correction:** Count this together with port-opm-1. Either restore "and an unsubscripted $\theta$ for the numerical value of the formal parameter $t$", or apply the \vartheta_{k+1} rename (preferred, after which the current wording is correct).

### port-opm-6 (OPM): DLMF 18.9.15 citation dropped and Szegő [33] put back after "MPFR log-gamma" (change v08-5 partly ported)

*Location:* p.27, Section 9.4 'Independent reference check', sentence after the Szegő display · *Area:* port-opm · *Verifier:* partially_confirmed

- **Refined text:** "The derivative is evaluated through the (α+1, β+1) family and gamma values through Arb, rather than through node products, eigenvector bounds, or MPFR log-gamma [33]."
- **Problem:** The first half of v08-5 was ported ("Szegő's formula [33], Eq. (15.3.1), gives the unnormalized weight"). The second half was not. The derivative identity d/dx P_n^(α,β) = ½(n+α+β+1)P_{n−1}^(α+1,β+1) has lost its source, DLMF Eq. 18.9.15. The trailing "[33]" now reads as if Szegő were a reference for MPFR log-gamma, and it repeats the [33] already given at the display.
- **Evidence:** CHANGES-v5.md v08-5, intended text: "The derivative is evaluated through the $(\alpha+1,\beta+1)$ family \cite{r5}, Eq.~18.9.15, and gamma values through Arb, rather than through node products, eigenvector bounds, or MPFR log-gamma." opm_vs_aligned.txt: "[delete] ..., β + 1 ) family ORIG: [ 5 ] , Eq . 18 . 9 . 15 ," and "[insert] ..., or MPFR log - gamma NEW: [ 33 ]".
- **Fix:** Change the sentence to: "The derivative is evaluated through the $(\alpha+1,\beta+1)$ family \cite{r5}, Eq.~18.9.15, and gamma values through Arb, rather than through node products, eigenvector bounds, or MPFR log-gamma."
- **Verifier's correction:** Editorial, partly ported. Change the sentence to: "The derivative is evaluated through the $(\alpha+1,\beta+1)$ family \cite{r5}, Eq.~18.9.15, and gamma values through Arb, rather than through node products, eigenvector bounds, or MPFR log-gamma." This removes the trailing [33].

### port-opm-7 (OPM): "No checked claim failed" went back to "No check failed" right after reporting five misrounded weights (change v08-7 partly ported)

*Location:* p.27, Section 9.4, paragraph 'Across Table 5 ...' · *Area:* port-opm · *Verifier:* partially_confirmed

- **Refined text:** "The other 15 rounding decisions examined unclaimed weights from the DNC run; five differed from the correctly rounded value, consistently with that status. ... No check failed."
- **Problem:** The rest of v08-7 was ported with acceptable rewording: the 39,711 claimed decimals, the 15 unnamed DNC weights, the 14 weak containments, and the "no more than 432 bits / 33,505 bits" sentence. The final sentence, however, is the original "No check failed." Read straight after "five differed from the correctly rounded value", it seems to contradict the preceding sentence. The aligned wording "No checked claim failed" was chosen to avoid exactly this, because the five misroundings are permitted by the DNC status and are not failures.
- **Evidence:** CHANGES-v5.md word diff (v08 hunk): "No [-check-]{+checked claim+} failed." opm_vs_aligned.txt: "[replace] ...d = 104 case . No ORIG: checked claim NEW: check". The grounding for the five DNC weights is fail-digits-B70 in native-results.json.
- **Fix:** Replace "No check failed." with "No checked claim failed."
- **Verifier's correction:** Editorial, optional: replace "No check failed." with "No checked claim failed." so the five permitted DNC misroundings are not read as failures.

### port-opm-8 (OPM): Retry precision "2P" dropped after "doubled working precision" (change v04-15 partly ported)

*Location:* p.13, Section 5.5, sentence after eq. (44) · *Area:* port-opm · *Verifier:* partially_confirmed

- **Refined text:** "If either pivot count at c ± 2ρ is undetermined, both are retried once at c ± 3ρ with doubled working precision."
- **Problem:** The P definition ("at P = max(e_ρ,0)+64+4 bitlen(n) bits, where e_ρ ...") was ported verbatim. The closing "precision $2P$" was dropped. That symbol links P to its first use and to the later uses "P, 2P, 4P, 8P" (Section 5.6) and "P ... 2P and 4P" (Section 5.9). The meaning survives, but the cross-link is lost.
- **Evidence:** CHANGES-v5.md v04-15: "both are retried once at $c\pm 3\rho$ with doubled working [-precision.-]{+precision $2P$.+}". The code is main.cpp:545-547 (P<<attempt). opm_vs_aligned.txt: "[delete] ...c ± 3ρ with doubled working precision ORIG: 2P". The rendered page opm-p13.png confirms.
- **Fix:** Replace "with doubled working precision." with "with doubled working precision $2P$."
- **Verifier's correction:** Editorial: replace "with doubled working precision." with "with doubled working precision $2P$."

### port-opm-11 (OPM): Section 5.2 equal-parameter sentence puts back "a_k = 0" and is ungrammatical (change v04-2 ported with error)

*Location:* p.10, Section 5.2, sentence introducing eq. (31) · *Area:* port-opm · *Verifier:* confirmed

- **Refined text:** "When α = β = a, the diagonal in (30) vanishes and a_k = 0 and"
- **Problem:** Change v04-2 replaced "(30) reduces to a_k = 0" with "the diagonal in (30) vanishes" to remove the clash between the parameter a and the entries a_k in one sentence. The refined text keeps the new wording but appends "and a_k = 0". This puts the a/a_k pairing back, says the same thing twice, and creates the double "and ... and".
- **Evidence:** CHANGES-v5.md v04-2: "When $\alpha=\beta=a$, {+the diagonal in+} \eqref{eq:30} [-reduces to $a_k=0$-]{+vanishes+} and". opm_vs_aligned.txt: "[insert] ...diagonal in ( 30 ) vanishes NEW: and ak = 0". The rendered page opm-p10.png confirms.
- **Fix:** Delete "and $a_k=0$" so the sentence reads "When $\alpha=\beta=a$, the diagonal in \eqref{eq:30} vanishes and".
- **Verifier's correction:** Delete "and $a_k=0$" so that the sentence reads "When $\alpha=\beta=a$, the diagonal in \eqref{eq:30} vanishes and".

### port-opm-12 (OPM): Parlett reference lost its place of publication (change v10-5 partly ported)

*Location:* p.35, References, [37] · *Area:* port-opm · *Verifier:* confirmed

- **Refined text:** "[37] Beresford N. Parlett. The Symmetric Eigenvalue Problem. Society for Industrial and Applied Mathematics, 1998. doi: 10.1137/1.9781611971163. Chapter 4: eigenvalue residual bounds."
- **Problem:** The publisher was fixed (the "Industrial;" BibTeX artifact is gone), but "Philadelphia, PA" was not ported. Every other book in the refined bibliography gives a city ([8] Oxford, [9] Baltimore, MD, [17] Tbilisi, [33] Providence, RI, [41] San Francisco, CA), so [37] is inconsistent.
- **Evidence:** CHANGES-v5.md v10-5, intended text: "B. N. Parlett, \emph{The symmetric eigenvalue problem}. Philadelphia, PA: Society for Industrial and Applied Mathematics, 1998." The refined bibliography is at opm_mu.txt lines 3161-3162.
- **Fix:** Change to "... The Symmetric Eigenvalue Problem. Society for Industrial and Applied Mathematics, Philadelphia, PA, 1998. doi: ...", in the refined style used by [8], [9] and [33].
- **Verifier's correction:** Change to "... The Symmetric Eigenvalue Problem. Society for Industrial and Applied Mathematics, Philadelphia, PA, 1998. doi: 10.1137/1.9781611971163. ..."

### port-opm-13 (OPM): En dashes in the ported text became hyphens (Cauchy–Schwarz, Gauss–Jacobi in [3])

*Location:* p.16, proof of Proposition 7; p.33, ref. [3]; also p.11 "Sections 5.4-5.6" and p.22 "Sections 1.1-1.2" · *Area:* port-opm · *Verifier:* confirmed

- **Refined text:** "so the Cauchy-Schwarz inequality bounds the off-target contribution" (p.16); "[3] Revaz Chikashua. JacobiRoots: Certified general Jacobi roots and Gauss-Jacobi weights, version 1.0.1" (p.33)
- **Problem:** The ported text specified en dashes: "Cauchy--Schwarz" in v05-7 and "Gauss--Jacobi" in v10-1. The refined PDF uses hyphens. This is part of a document-wide change: the refined OPM has 26 en dashes against 110 in v5, and 20 "Gauss-J/L" hyphenations against 0. Name pairs and number ranges need en dashes.
- **Evidence:** PyMuPDF counts. Refined: endash 26, 'Gauss-' 20, 'Gauss–' 0, Cauchy-Schwarz. v5: endash 110, 'Gauss–' 19, Cauchy–Schwarz. The rendered page opm-p16.png shows a hyphen.
- **Fix:** In the source, restore "--" (en dash) in the name pairs (Gauss--Jacobi, Gauss--Legendre, Cauchy--Schwarz, Christoffel--Darboux, Golub--Welsch, Faddeev--LeVerrier, Dandelin--Lobachevsky--Graeffe) and in the numeric and section ranges (5.4--5.6, 1.1--1.2, 12--19). Check the bibliography style's dash handling for the titles, e.g. [3] and [19].
- **Verifier's correction:** Restore en dashes ('--') in name pairs (Gauss--Jacobi, Gauss--Legendre, Cauchy--Schwarz, Christoffel--Darboux, Golub--Welsch, Leverrier--Faddeev, and the others) and in section and number ranges (5.4--5.6, 1.1--1.2, and the others), including the bibliography titles [3] and [10].

### port-opm-14 (OPM): Inserted sentences set as separate paragraphs; ref. [3] badly stretched

*Location:* p.9 Section 5.1; p.11 Section 5.3; p.12 Section 5.4; p.14 Section 5.6; p.17 Section 5.10; p.25 and p.28 Section 9.4/9.5; p.33 ref. [3] · *Area:* port-opm · *Verifier:* confirmed

- **Refined text:** p.12: "The diagonal bounds are rational floor and ceiling operations." / "Write isqrt(z) = ⌊√z⌋. For b_i^2 = ..." / "Since ⌊√⌊y⌋⌋ = ⌊√y⌋ ..." are set as three paragraphs. p.9: "Each integer field, including a denominator, may carry a sign ..." starts a new paragraph. p.14: "For Legendre ties near 1/2 ..." and "An interval that crosses two or more midpoints ..." are separate paragraphs. p.17: "It is rounded upward for display, to three significant digits." stands alone. p.33: "[3] Revaz Chikashua.    JacobiRoots:    Certified general Jacobi roots and Gauss-Jacobi weights, ver- sion 1.0.1, 2026. URL h t t p s : / / g i t h u b ..."
- **Problem:** The aligned source added these sentences inside existing paragraphs. In the refined draft almost every insertion begins a new paragraph, which breaks the flow. For example, Section 5.4's two-sentence diagonal-bounds explanation is spread over three one-line paragraphs, and Section 5.6 now has "The positive tie is rounded upward..." attached to the Legendre-reach sentence. Ref. [3] is set with very wide interword spaces, a letter-spaced URL, and "ver-sion"/"Evi-dence" hyphenation.
- **Evidence:** Rendered pages opm-p09.png, opm-p12.png, opm-p17.png and the crops agents/refined-review/port-opm/opm-p14-clip.png and opm-p33-clip.png. The aligned PDF pdf/v5-aligned.pdf sets these sentences inside their paragraphs.
- **Fix:** Remove the blank lines before the inserted sentences in the source so each joins the paragraph it belongs to, as in alignment.patch. For [3], put the URL in \url{} (or allow breaks with xurl) and let the line break naturally, or move the evidence note before the URL.
- **Verifier's correction:** Remove the blank lines (paragraph breaks) before the inserted sentences on pp.9, 11-12, 14, 17, 25 and 28 so each joins its paragraph, as in alignment.patch. In [3], set the URL with \url{} and allow URL breaks (xurl), or reorder so that the evidence note precedes the URL, which avoids the stretched line.

### VO-3 (OPM): Reference [47]: double punctuation and no publication status

*Location:* p35, References [47] · *Area:* visual-opm · *Verifier:* partially_confirmed

- **Refined text:** "[47] Tamaz Vashakmadze and Revaz Chikashua. JacobiRoots: Certified Gauss-Jacobi nodes and weights for rational parameters. Standalone mathematical-software manuscript; evidence snapshot v1.0.2. Shares the native correctness evidence with this companion report and reports the later selected-node comparison., 2026."
- **Problem:** The note field ends with a period and the style then adds ', 2026.', giving 'comparison., 2026.'. The title also has 'Gauss-Jacobi' with a hyphen (see VO-1). The entry gives no status ('submitted to …' / 'in preparation') and no locator, although p2 and p33 point readers to it for the later route-S measurements.
- **Evidence:** Text extraction line 'reports the later selected-node comparison., 2026.' and page image opm-p35.png. Other @misc entries in the same list ([25], [45]) put the year before the note.
- **Fix:** Remove the final period from the note (BibTeX note = {... reports the later selected-node comparison}). Better still, give the entry a status and year, e.g. "Tamaz Vashakmadze and Revaz Chikashua. JacobiRoots: Certified Gauss–Jacobi nodes and weights for rational parameters. Manuscript submitted to ACM TOMS, 2026. Evidence snapshot v1.0.2; shares the native correctness evidence with this report."
- **Verifier's correction:** Remove the trailing period inside the howpublished/note field of [47] so that the entry ends '…reports the later selected-node comparison, 2026.' Protect the en dash in the title ({Gauss--Jacobi}). Optionally tighten it to: 'Tamaz Vashakmadze and Revaz Chikashua. JacobiRoots: Certified Gauss–Jacobi nodes and weights for rational parameters. Manuscript, evidence snapshot v1.0.2, 2026.' Add 'submitted to …' only once it is actually true.

### VO-4 (OPM): Bibliography-style switch introduced formatting defects in [1], [2], [3], [4], [7], [13], [23], [34]

*Location:* pp. 33–35, References · *Area:* visual-opm · *Verifier:* confirmed

- **Refined text:** [1] "...Tbilisi State University, 2009. Supervisor: Tamaz Vashakmadze; author-supplied thesis, 2009."; [2] "doi: 10.1063/1.48 / 25715" (DOI split across lines); [3] "Revaz Chikashua.   JacobiRoots:   Certified general Jacobi roots and Gauss-Jacobi weights, ver- sion 1.0.1, 2026.   URL h t t p s : / / g i t h u b . c o m / r e z o c h i k a / J a c o b i R o o t s / t r e e / v 1 . 0 . 1.   Evi- dence release ..."; [4] "Efficient spectral-Galerkin method I. direct solvers of second- and fourth-order equations"; [7] "Journal of Scientific Computing, 27(1-3):305–322"; [13] "https: //doi.org/10.48550/arXiv.2011.12573, 2020."; [23] "doi: 10.1137/18 / M1170133"; [34] "doi: 10.1016/j.matcom / .2025.10.001"
- **Problem:** v5 used an IEEE-style list; the refined version uses a full-name numbered style, and the change brought in several faults:
- [3]: the URL is letterspaced and the whole entry is badly underfull (very wide interword gaps). It is also the one reference whose link goes to the GitHub repository, which is still private.
- [4]: BibTeX lowercased 'Direct'.
- [7]: the issue range is a hyphen; v5 had 'no. 1–3'.
- [13]: the arXiv DOI is printed as a raw URL that breaks after 'https:'. v5 printed 'doi: 10.48550/arXiv.2011.12573'.
- [2], [23], [34]: DOIs break inside the identifier with no hyphen, which can be misread.
- [1]: the year appears twice.
- **Evidence:** Zoom crops z33-p33-clip.png ([3]) and z34-p34-clip.png ([13]), and page images opm-p33/34/35.png. The v5 reference text (scratch refs diff) has '[4] ... method I. Direct solvers', '[7] ... no. 1–3', '[13] ... 2020. doi: 10.48550/arXiv.2011.12573', and '[2] ... doi: 10.1063/1.4825715' with the DOI unbroken on its own line.
- **Fix:** - [4]: protect the capital: title = {Efficient spectral-{G}alerkin method {I}. {D}irect solvers ...}.
- [7]: use number = {1--3}.
- [13]: replace howpublished with doi = {10.48550/arXiv.2011.12573} (or eprint/archivePrefix).
- [3]: typeset the URL with \url in a breakable typewriter font, without the letterspacing stretch (e.g. drop xurl's \Urlmuskip stretch). Shorten the entry to 'Revaz Chikashua. JacobiRoots, version 1.0.1 (commit 7522b27…), 2026. https://github.com/rezochika/JacobiRoots/tree/v1.0.1', and make sure the repository is public before submission.
- DOIs: load the doi package or \urlstyle so that DOIs break only after '/' or '.'.
- [1]: drop the second '2009' (note = {Supervisor: Tamaz Vashakmadze; author-supplied copy}).

### VO-5 (OPM): Straight ASCII apostrophes in two newly ported sentences

*Location:* p15 §5.7 (first paragraph); p24 §9.4 (last paragraph) · *Area:* visual-opm · *Verifier:* confirmed

- **Refined text:** p15: "±2^24 in MPFR's convention x = m2^e"; p24: "decided exactly through Szegő's formula; the other 140 complete-rule weights"
- **Problem:** These two apostrophes are typewriter-style U+0027 glyphs, taken from a fallback font. Every other possessive in the report is a typographic ’, e.g. p27 "Szegő’s formula" and p13 "Sylvester’s law".
- **Evidence:** PyMuPDF reports the glyph as "'" in font TeXGyreTermes-Regular (not TeXGyreTermesX) on p15 and p24 only. The 300-dpi crops z15-p15-clip.png and z24-p24-clip.png show a vertical straight quote. Both sentences are newly ported text (aligned v05.tex line 16 / CHANGES-v5); the aligned build renders them with a curly apostrophe.
- **Fix:** In the source, replace the ASCII ' in "MPFR's" and "Szegő's" with ’ (or make sure the pandoc smart-quote extension is on for these blocks), giving "MPFR’s convention" and "Szegő’s formula".

### VO-6 (OPM): Title block: hyphen used as separator, date removed, 'article' vs 'companion report' wording

*Location:* p1 title block; p1 Abstract; p32 §11 · *Area:* visual-opm · *Verifier:* confirmed

- **Refined text:** "Companion report - evidence snapshot v1.0.1"; Abstract: "This article connects orthogonal-polynomial boundary-value discretization..."; §11: "The article connects the thesis and secular-equation work..."
- **Problem:** The version line separates its two parts with a spaced hyphen, where v5 had '·' and an en/em dash is expected. The date that v5 printed ('Version 5 · 7 October 2026') is gone, so the PDF no longer says when this snapshot was issued; the PDF creation date is 16 Oct 2026. The report now calls itself a companion report (p1, p2, p33) but still says 'This article' in the Abstract and 'The article' in the Conclusions.
- **Evidence:** z1-p01-clip.png shows a short hyphen between 'report' and 'evidence'. The v5 page 1 title block reads 'Version 5 · 7 October 2026'. Text on p2: 'This companion report retains the broader boundary-value and pencil development.'
- **Fix:** Set the line as "Companion report · evidence snapshot v1.0.1 · 16 October 2026" (or use an en dash with spaces), and use 'This report' in the Abstract and 'The report' in §11, matching p2 and p33.
- **Verifier's correction:** Set the line as 'Companion report · evidence snapshot v1.0.1 · 16 October 2026' (or use spaced en/em dashes). Replace 'This article' (Abstract), 'The article has four connected components' (p1) and 'The article connects' (§11, p32) with 'This report' / 'The report', to match pp. 2 and 33.

### VO-7 (OPM): Single paragraphs fragmented into one-sentence paragraphs

*Location:* p9 §5.1; p12 §5.4; p14 §5.6; p17 §5.10; p27 §9.4 · *Area:* visual-opm · *Verifier:* confirmed

- **Refined text:** p9: "The implementation parses integer, rational, and finite-decimal parameter strings into exact rational numbers." [paragraph break] "Each integer field, including a denominator, ..."; p12: "The diagonal bounds are rational floor and ceiling operations." [break] "Write isqrt(z) = ⌊√z⌋. ..." [break] "Since ⌊√⌊y⌋⌋ = ⌊√y⌋ ..."; p14: "For a larger estimate the tie remains undecided ..." [break] "For Legendre ties near 1/2 ..." [break] "An interval that crosses two or more midpoints ..."; p17: "It is rounded upward for display, to three significant digits." [break] "The summary reports the maximum ..."; p27: "Across Table 5, the checker verified ..." [break] "The checker confirmed all 39,711 ..."
- **Problem:** Text that is one paragraph in v5 and in the aligned sources now has paragraph skips (about 17.5 pt versus 13.6 pt line pitch) after single sentences. The result is choppy one-line paragraphs. On p9 the new break falls after a full justified line, so it looks like a layout error.
- **Evidence:** Baseline measurement on p9: 608.0 → 625.5 (+17.5, real paragraph) → 643.0 (+17.5, spurious) → 656.6 (+13.6). In aligned v04.tex line 19, 'The implementation parses ... Weights are optional.' is one paragraph. v04.tex:119 has 'The diagonal bounds ... Thus no rounded floating-point square root enters the coefficient enclosure.' as one paragraph, v04.tex:171 has 'For a larger estimate ... in accordance with (46).' as one, and v05.tex:100 has 'It is rounded upward ... The summary reports ...' as one. v5 page 12 likewise keeps 'The diagonal bounds ... For b_i^2 ...' in one paragraph.
- **Fix:** Remove the blank lines (paragraph breaks) the port introduced inside these paragraphs so they match the aligned v04.tex/v05.tex/v08.tex paragraphing.
- **Verifier's correction:** Remove the paragraph breaks the port added inside single paragraphs. Rejoin p9 'The implementation parses…/Each integer field…', p12 'The diagonal bounds…/Write isqrt…/Since…', p14 'For a larger estimate…/For Legendre ties…/An interval that…', p17 'It is rounded upward…/The summary reports…', and p24 'Build and regression tests…/Of the 336 weights…', following aligned v04.tex:19, v04.tex:119, v04.tex:171, v05.tex:100 and v08.tex:10-16. The p27 split 'Across Table 5…/The checker confirmed…' follows a reworded passage. Rejoin it as well unless the split was intended.

### VO-8 (OPM): Table 2 exponents printed without multiplication sign (pre-existing)

*Location:* p23 Table 2 · *Area:* visual-opm · *Verifier:* confirmed

- **Refined text:** "1.85978 10^−3   1.73014 10^−3   2.80 10^−17" (all mantissa/exponent entries)
- **Problem:** Table 2 shows mantissas and powers of ten side by side with no '×', so '1.85978 10^−3' can be misread. Every other table and the text use '×', e.g. Table 5 '5.00 × 10^−101' and p23 text '2.3 × 10^−14'.
- **Evidence:** Page image opm-p23.png. The same formatting is in v5 Table 2 (v5 text: '1.85978 10−3').
- **Fix:** Typeset the entries as 1.85978 × 10^{-3} (e.g. siunitx \num{1.85978e-3} with exponent-product = \times).

### VO-9 (OPM): Stranded proof lead-in and loose SHA-256 paragraph (pre-existing)

*Location:* p19 bottom (Theorem 9 proof); p24 §9.4 'Build and regression tests.' · *Area:* visual-opm · *Verifier:* partially_confirmed

- **Refined text:** p19: "Proof. Expand" (last line of page; display (69) begins p20); p24: "Build  and  regression  tests.    Implementation  commit  5fb6e439a5d1  was  built  in  Release ... The executable SHA-256 is 8db53f0be6e29100ed0fa0cb80a5083eafba00d2619eebb13b59082ad1c59946.     Runs are single-"
- **Problem:** The two-word proof lead-in is separated from its display by a page break, leaving about 60 pt of white space on p19. On p24 the unbreakable 64-character hash forces very wide interword spaces across four justified lines.
- **Evidence:** Page images opm-p19.png and opm-p24.png. Both defects are already in v5 (v5 page 18 ends with 'Proof. Expand'; v5 page 23 has the same loose paragraph).
- **Fix:** p19: use \needspace{5\baselineskip} before the proof, or reword to 'Proof. Expand the adjugate as' with the display kept together (\nopagebreak). p24: move the hash to a separate displayed line, or allow breaks in it (\texttt with \seqsplit or \allowbreak every 16 characters), or use \RaggedRight for that paragraph.
- **Verifier's correction:** p19: 'Proof. Expand' is stranded at the foot of the page with display (69) on p20. This is new in the refined version (v5 p18 and the aligned PDF keep the lead-in with the display). Keep them together, e.g. \needspace{6\baselineskip} before the proof, or rephrase as 'Proof. Expand the adjugate as' with \nopagebreak before the display. p24 (pre-existing, also in v5 p23): the unbreakable SHA-256 hash produces four very loose justified lines. Set the hash on its own displayed line, allow breaks inside it (\seqsplit or \allowbreak every 16 characters), or set that paragraph \RaggedRight.

### cross-4 (both): The drafts describe route S's exact-tie handling differently

*Location:* OPM p.3 Table 1 (route S, 'Decimal output'); OPM p.30 §9.5 'Ties and comparison scope'; JR p.26 Table 7 row 'Arb selected-node route S'; JR p.29 §10.3 · *Area:* cross · *Verifier:* partially_confirmed

- **Refined text:** OPM Table 1: "User rounding loop; no general tie resolver in timed route"; OPM §9.5: "The timed L and S routes do not implement a general exact midpoint resolver." JR Table 7: "One pair without all nodes; explicit rounding and bounded exact tie tests in user code." JR §10.3: "neither its weight path nor the described route S has an exact weight-tie resolver."
- **Problem:** Read together, the drafts say route S both has and lacks tie tests. The code does both in part. Route S resolves an exact decimal node tie by exact evaluation only for n≤2000, through arb_reference. It never decides a weight tie. OPM's "no general tie resolver" and JR's unqualified "bounded exact tie tests" each give half of this.
- **Evidence:** compare_arb.py docstring lines 70-71: "Exact decimal ties are out of scope: a weight on a rounding boundary is never decided, and a node on one only for n <= 2000, where arb_reference evaluates P_n exactly". Code lines 1388-1399 (node tie branch s == 0) and 1426 (weight undecided). compare_arb.py is unchanged between v1.0.1 and v1.0.2.
- **Fix:** Use one wording in both drafts. In JR Table 7, write: "explicit rounding in user code; exact node-tie test only for n≤2000; no weight-tie resolver". In OPM Table 1, write: "User rounding loop; exact node-tie test only for n≤2000, no weight-tie resolver". In OPM §9.5, write: "Route L has no exact midpoint resolver; route S resolves exact node ties only for n≤2000 and has no weight-tie resolver."
- **Verifier's correction:** Optional harmonization, editorial only. JR Table 7: "explicit rounding in user code; exact node-tie test only for n≤2000; no weight-tie resolver". OPM Table 1 and §9.5: "route S resolves exact node ties only for n≤2000 and has no weight-tie resolver; route L has no exact midpoint resolver."

### cross-6 (both): The same L/G measurements are reported with differently defined 'alternative time' columns

*Location:* OPM p.29 Table 6 'Alt. kernel' column and p.28 'What is timed'; JR p.28-29 Table 8 column A_i and p.27 §10.2 · *Area:* cross · *Verifier:* partially_confirmed

- **Refined text:** OPM: "A separate alternative kernel column retains the library computation times, excluding exact rounding decisions." JR: "The alternative's in-process time includes its library calls over all precision attempts and its exact rounding decisions."
- **Problem:** Both tables come from the same saved L/G session, but they report different alternative times for identical runs. For example, Legendre n=1000, d=1000 is 646 ms in OPM and 0.784 s in JR; n=100, d=100 is 2.76 ms in OPM and 4.44 ms in JR. Each draft defines its own column, but neither tells the reader that the other publishes a different number for the same run. Anyone comparing the companion documents will find apparently conflicting values.
- **Evidence:** compare-arb.json medians for L-all-n1000-d1000: alt_compute = 0.646 s and alt_exact_checks = 0.139 s, giving 0.785 s. JR §12 states that v1.0.2's revised paper_tables computes the in-process column.
- **Fix:** Add to the OPM Table 6 caption: "The standalone article [47] reports, for the same runs, an in-process time that also includes the exact rounding decisions (alt. kernel plus rounding checks)." Optionally add a matching clause in JR §10.2 citing [30, Table 6].
- **Verifier's correction:** Add to the OPM Table 6 caption: "The standalone article [47] reports for the same runs an in-process time that also includes the exact rounding decisions."

### cross-10 (both): The AI-use declarations differ, although the two drafts share text

*Location:* JR p.31 'Use of AI-assisted tools'; OPM p.33 Declarations · *Area:* cross · *Verifier:* confirmed

- **Refined text:** JR: "Claude Code (Anthropic) assisted the general-rational software extension, weight implementation, verification tooling, measurement scripts, drafting and code-to-manuscript audit ..." OPM: "Claude Code (Anthropic) assisted the extension from equal to general rational Jacobi parameters, certified weights, regression and verification suites, the Arb reference checker, measurement tooling, and the code-to-manuscript audit ..."
- **Problem:** JR credits Claude Code with drafting; OPM does not. Much of OPM §5 and §9.4 shares text and content with JR, so the declarations should agree on drafting assistance. The ChatGPT entries also differ slightly: JR has "review" and "editing", OPM has "formulation ... preparation" and "editorial review".
- **Evidence:** Text of both declarations (JR lines 2577-2582, OPM lines 3047-3052).
- **Fix:** Harmonize both statements. Either add "drafting" to OPM's Claude Code entry or remove it from JR, according to what actually happened, and use the same ChatGPT and Jenni AI wording in both.
- **Verifier's correction:** Harmonize the two statements. Add "drafting" (or "manuscript drafting and revision") to OPM's Claude Code entry, since OPM incorporates text drafted with it, and use the same ChatGPT and Jenni AI wording in both drafts.

### cross-11 (both): Both drafts replaced en dashes with hyphens (Gauss-Jacobi, number ranges); small caps were not lost

*Location:* JR title p.1 and throughout (e.g. '2.2-3.7', 'Sections 5-6'); OPM throughout (e.g. 'Gauss-Legendre', '83-97 ms', 'Sections 9.4-9.5') · *Area:* cross · *Verifier:* confirmed

- **Refined text:** JR title: "Certified Gauss-Jacobi Nodes and Weights"; JR abstract: "2.2-3.7 times faster"; OPM abstract: "dedicated Gauss-Legendre routines".
- **Problem:** The two drafts are consistent with each other, but both regress from their predecessors. The PDF text layer of JR has 11 'Gauss-Jacobi' and 9 'Gauss-Legendre' with U+002D, against 11 'Gauss–Jacobi' with U+2013 in the designed PDF. OPM has 8 'Gauss-Jacobi' and 12 'Gauss-Legendre' with hyphens, against v5's U+2013. Hyphenated ranges outnumber en-dash ranges 43:17 in JR and 35:23 in OPM; v5 had 13:45. The JR title crop confirms short hyphens visually. The scouting claim that JacobiRoots lost its small capitals in JR is refuted: the JR p.2 crop shows small capitals identical to the designed PDF.
- **Evidence:** PyMuPDF span scan (agents/refined-review/cross/fontcheck.py); crops jr-p01-clip.png, jr-p02-clip.png and des-p02-clip.png in the same folder.
- **Fix:** In both sources, restore '--' for compound names and ranges: Gauss--Jacobi, Gauss--Legendre, Christoffel--Darboux, Faddeev--LeVerrier, Golub--Welsch, Cauchy--Schwarz, and all numeric and section ranges (2.2--3.7, Sections 5--6, 83--104 ms, and so on).
- **Verifier's correction:** In both sources, restore en dashes (--) in compound names (Gauss--Jacobi, Gauss--Legendre, Christoffel--Darboux, Golub--Welsch, Cauchy--Schwarz, Faddeev--LeVerrier) and in numeric and section ranges, including the [47] title in OPM. JacobiRoots typesetting is unchanged and needs no fix.

### EV-12 (both): Number ranges in the evidence text are set with hyphens instead of en dashes in both drafts

*Location:* JR p.1 abstract; p.24–25 §9.2; p.27–28 §10.2–10.3; p.30 §11. OPM p.27–28 §9.4–9.5 · *Area:* evidence · *Verifier:* confirmed

- **Refined text:** JR: "2.2-3.7 times faster", "0.95-1.26 microseconds", "0.60-0.88 microseconds", "0.0-81.2%", "83-104 milliseconds", "28.5-29.1, 33.0-38.9, 229-258 ...". OPM: "approximately 0.5-0.65 s", "83-97 ms", "28.5-29.1 s".
- **Problem:** The page images show a short hyphen in numeric ranges. The predecessor PDFs used en dashes (designed text: 66 en dashes, refined JR: 22, almost all in references). In 'from 2% above to 17% below' style text a hyphen can read as a minus sign, e.g. '0.0-81.2%'.
- **Evidence:** Rendered JR p.1 and p.28 (jr-p01.png, jr-p28.png) show '2.2-3.7', '0.95-1.26', '0.60-0.88'. A grep of jr_mu.txt finds 0 en dashes in body ranges, while references keep '[12–15]' and '276–292'.
- **Fix:** Restore en dashes (LaTeX `--`) in every numeric range (2.2–3.7, 2.4–3.7, 0.95–1.26, 0.60–0.88, 0.0–81.2%, 6.2–25.0%, 83–104 ms, the long-run ranges, 0.52–0.65, 3.2–6.1, 47.7–47.8, 37.8–37.9) and in OPM's ranges. The JR title and keywords should likewise use 'Gauss–Jacobi'.

### OI-12 (both): Cross-reference entries: stray punctuation, no status, hyphen in the title

*Location:* OPM p.35 ref [47]; JR p.32 ref [30] · *Area:* open-items · *Verifier:* confirmed

- **Refined text:** OPM [47]: "Tamaz Vashakmadze and Revaz Chikashua. JacobiRoots: Certified Gauss-Jacobi nodes and weights for rational parameters. Standalone mathematical-software manuscript; evidence snapshot v1.0.2. Shares the native correctness evidence with this companion report and reports the later selected-node comparison., 2026." JR [30]: "... secular equations. (2026). Author-supplied manuscript ..."
- **Problem:** The issues, checked on the rendered pages:
- OPM [47] ends with "comparison., 2026." (a BibTeX note ending in a period followed by the year field).
- JR [30] repeats the year ("2026. ... (2026).").
- Neither entry gives a status or venue (submitted / arXiv).
- "Gauss-Jacobi" uses a hyphen. The designed PDF used an en dash (11 instances); both refined PDFs have 0 "Gauss–Jacobi", with 11 hyphenated forms in JR and 8 in OPM.
- **Evidence:** Page images opm-p35.png and jr-p32.png. A PyMuPDF count gives jr_refined: "Gauss–Jacobi" 0, "Gauss-Jacobi" 11; opm_refined: 0 and 8; JacobiRoots_designed: 11 and 0.
- **Fix:** OPM [47]: "Tamaz Vashakmadze and Revaz Chikashua. JacobiRoots: Certified Gauss--Jacobi nodes and weights for rational parameters. Submitted to ACM Trans. Math. Softw. [or arXiv:XXXX.XXXXX], 2026. Evidence snapshot v1.0.2; shares the native correctness evidence with this report and reports a later selected-node comparison." Remove the period before the year field. JR [30]: as in OI-1. Restore "Gauss--Jacobi" (en dash) in both titles and in the bodies.
- **Verifier's correction:** Fix: as proposed, and also restore the en dash in "Gauss--Legendre" (and any other two-name compounds) in both drafts, not only in "Gauss--Jacobi".

## Refuted

- **NOPM-7** New §5.3 wording of the binary64 stopping rule misstates the code's test: In main.cpp:276-279 the converged branch is entered only when t ≥ lo_ and t ≤ hi, so the candidate lies in the old bracket. The counts at t−tol and t+tol then update the bracket, and the code returns if lo_ ≥ t−tol and hi ≤ t+tol. Given t∈[lo,hi] and monotone counts, the following equivalences hold. If count(t−tol)>l and count(t+tol)≤l, then lo=max(lo,t−tol)≤t≤min(hi,t+tol)=hi, so t lies in the updated bracket, and the return test holds. If count(t−tol)≤l, then hi≤t−tol<t. If count(t+tol)>l, then lo≥t+tol>t. In both of those cases t is outside the updated bracket. So 'approximate counts one to

## Checked and correct, by area


### port-opm (49)

- v01-1 abstract weight sentence (binary exponents within ±2^24; other weight requests are refused): verbatim, p.1
- v01-2 Table 1 JacobiRoots row 'weights limited by normalization exponent caps ±2^24 (Section 5.7)': verbatim, p.3
- v02-1 Section 2 m declaration now lists (1), (2), the derivation of (8), (76), Section 9.6 and m_G: verbatim, p.4
- v02-3 'The symbol L without subscript denotes the denominator-clearing multiplier': verbatim, p.4
- v04-1 parse-syntax sentence (signs per field, decimals may omit digits, exponent notation and zero denominators rejected): text verbatim (but set as a new paragraph), p.9
- v04-3 tau = 2^{e_tau}, every entry of J_n - a_0 I below tau: verbatim, p.10
- v04-4 'For equal parameters g = 0, even when alpha = beta is close to -1 and b_2 is small ... Section 5.10': verbatim, p.10
- v04-5 Gershgorin H, H(1+1e-12)+2^-1022, brackets (0,H]/(-H,H], Newton 100 of 300 iterations, p_min replacement: verbatim, p.11 (checked against main.cpp:217-283)
- v04-6 quarter-tolerance stopping rule: acceptable rewording. 'approximate counts ... place the candidate within the updated bracket' is equivalent to main.cpp:276-279 (t lies in the updated bracket iff lo >= t-tol and hi <= t+tol after the two counts), and 'These unverified counts do not establish the final root index' was added, p.11
- v04-7 e(x), e_tau, g display and 'b_1 enters only through e_tau (Section 5.10)': verbatim, rendered page p.11
- v04-8 coefficient cache at max(T,B) with B the certificate scale of Section 5.4; T in the stopping rule is the raised pass precision: ported ('that precision' for 'this precision'), p.11
- v04-9 S = 2^B, B = T+64 for a pass at precision T unless the user fixes B: verbatim, p.12
- v04-10 recurrence in MPFR at candidate precision plus 64 bits, round to nearest: verbatim, p.12
- v04-11 isqrt definition and floor-sqrt identity: ported with clarifying 'equality in the lower bound', p.12
- v04-12 dyadic-grid radius floor paragraph (S_r >= S_v/4, rho > 2^{-B-1}, completeness consequence): verbatim, p.12
- v04-14 eq. (43) with '1 <= i <= n-1': verbatim, rendered page p.13
- v04-15 definition of P = max(e_rho,0)+64+4 bitlen(n) with e_rho: verbatim, p.13 (only the '2P' is missing, see finding)
- v04-17 exact-fallback gate n p <= 2^24 with the p cases display and ell_0 = 1, Legendre reach 15,694 / 1,673: verbatim, rendered pages p.13-14
- v04-18 tie rounding direction and 'two or more midpoints ... marked for recomputation (Algorithm 3)': verbatim, p.14
- v04-19 'printed decimal is z = R_d(c); it need not equal R_d(xi_k)': verbatim, p.14
- v05-1 log-gamma binary64 bracket [1.461632144968362, 1.461632144968363] wording: verbatim, p.14
- v05-2 MPFR exponent convention and refusal of mu_0 or, in all-root mode, K_n' (exit code 2): verbatim, p.15
- v05-3 product index i in (51), (52) text, (53) and [2(xi_j - xi_i)]^2: ported, with 0<=i<n, i!=j added under the product in (51), rendered page p.15
- v05-4 64-bit upward-rounded radii can make the lower bound nonpositive; Algorithm 4 refines or leaves the weight undecided: verbatim, p.15
- v05-5 Algorithm 4 'Before computing nodes, enclose mu_0 and K_n, refusing an out-of-range normalization': verbatim, p.16
- v05-6 Section 5.9 gap-search paragraph (g_u/g_d counts, 64 rho floor, c/2 and 63c/64 seeds, P then 2P and 4P while undetermined, five rounds so no half-width below 4 rho is proved, Bruns delta display, delta from the new center): verbatim, including the assembly-level sturm_gap wording, rendered page p.16
- v05-7 Prop. 7 proof (eta = (v/||v||)_0, Cauchy-Schwarz display, [37] residual/gap remark): verbatim apart from the hyphen, rendered pages p.16-17
- v05-8 'It is rounded upward for display, to three significant digits.': verbatim, p.17
- v05-9 B = T'+64 on recomputation, the b_1 / beta near -1 regime with the root-only qualifier (assembly fix), single-root B' ladder wording: verbatim, p.17
- v05-10 exit codes 0/1/2 with the full exit-2 list: verbatim, p.17
- v06-1 Graeffe coefficient clash: resolved by renaming to a_k^(G), b_k^(G) in (77) and the following text, the Section 2 note 'Graeffe coefficients carry the superscript (G)', and a^(G,r)_k in Appendix A, consistent throughout (p.4, p.22, Appendix A); acceptable and stronger than the aligned sentence
- v08-1 336 weights: 168 Szegő-decided / 140 moments only / 28 format and index: verbatim, p.24
- v08-3 Windows matrix recorded in two checked runs, 36 + 4; Linux ran all 40: verbatim, p.25
- v08-4 'on Windows it ran under Python 3.14.0 with python-flint 0.9.0 (FLINT 3.6.0)' (assembly fix): verbatim, p.27
- v08-5 first half: 'Szegő's formula [33], Eq. (15.3.1), gives the unnormalized weight': present, p.27
- v08-6 '... and K more' tail sentence ('this affects only the DNC run'): verbatim, p.27
- v08-7 counts 20,369 / 39,726 rounding decisions / 39,751 containments, 39,711 claimed decimals confirmed, the 15 unnamed DNC weights with five misrounded, 14 weak containments, 526 Arb comparisons at no more than 432 bits, 33,505 bits in the d=10^4 case: ported with acceptable rewording, p.27
- v08-9 natural-failure explanation (claims their statuses assert; rho > 2^{-B-1}, B=617, 9e-187, 2.47e-186): verbatim, p.28
- v08-10 'three skips, the tests that run the pinned executable from its default Windows build path': verbatim, p.28
- v08-11 tests/v08_test.tex stand-in label: test wrapper only, not applicable to the article; (42) resolves correctly in the refined PDF
- v09-1 'All three routes ran under Python 3.14.0 with python-flint 0.9.0, which bundles FLINT 3.6.0.': verbatim, p.28
- v09-2 Table 6 caption (S*, 'All times are formatted from the saved comparison reports by the release's paper_tables utility. S* rows ... exploratory.'): verbatim, p.29
- v09-3/4/5 Section 10: beta=0 alpha about 1.68e7 refusal with -w, the n=10 beta=-1+10^-300 root-only example (assembly fix, Section 5.10 pointer), alpha=10^400 failure certifying at d=100, endpoint printed as ±1: verbatim, p.32
- v10-1 ref [3]: both full hashes (evidence commit 7522b27d9b113e0a357036d866b3becbc8208d37, C++ source identical to 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9) present, in the new bibliography style ('Evidence release'), p.33
- v10-2 ref [25] FLINT 3.6.0 through python-flint 0.9.0: ported as a note, p.34
- v10-3 ref [40] GMP 6.3.0, 2023: ported as a note, p.35
- v10-4 ref [45] mpmath 1.3.0, 2023: ported as a note, p.35
- v10-5 ref [37] publisher 'Society for Industrial and Applied Mathematics' (BibTeX ';' artifact removed): ported, city missing (see finding)
- Equation (27) uses varrho in the rendered page (U+03F1 is normalized to rho by the text-diff tool, so the diff's 'ρ' was a false alarm)

### port-jr (21)

- Table 8 route-S panel: all 8 rows × 8 cells (Route, n, d, J_b, A_i, J_p, A_p) match docs/audits/2026-10-16-designed-table8-route-s.tex. I recomputed them from results/2026-10-07-windows-compare-single-quiet/compare-arb.json (baseline 0.0119415 s; J_b = jr_wall − baseline, A_i = alt_compute + alt_exact_checks, 3 s.f.): 0.0575/0.125/0.0694/0.230, 0.527/1.28/0.539/1.39, 0.556/1.24/0.568/1.35, 5.21/13.5/5.22/13.7, 6.18/15.3/6.20/15.6, 47.8/178/47.8/179, 0.0351/0.00660/0.0470/0.110, 37.8/0.235/37.8/0.343. The panel title '(α,β) = (1/3,−1/4)' and the alternating shading are correct.
- Table 8 caption (S definition, per-session baseline, 'Parameters for G and S') is verbatim (p.28).
- Abstract: the weight-cap clause ('normalization constants with binary exponents within ±2^24') is verbatim. The comparison sentences are acceptably reworded and remain true: A_i < J_b in all 8 L cases; S ratios 2.2–3.7 baseline-adjusted; reversal (J_b > A_i) at n=100/d=1000 and n=50/d=10^4; 'These ratios compare the specified implementations, not pure algorithmic cost' agrees with §10.3.
- §1 paragraph 3 exit-code sentence: verbatim.
- §2.1 parsing sentences, the '(Section 5.4)' pointer, the Table 1 'Any of the above … 2' row and the 'No status' row text, and the §2.3 -o file sentence: verbatim.
- §4.2 bracket-search sentences, §4.3 forward reference and pass-precision sentence, the §4.4 κ/χ/ν rule with 'trunc rounds toward zero', the b_1 caveat and the 10^-21 / 10^-300 examples (merged into one paragraph, acceptable), and Algorithm 1 steps 1–3: verbatim.
- §5.2 Σ notation; §5.4 ℓ,h decimal bounds, t = u/ζ in lowest terms, eq. (28) with Y_i and ζ, the size gate and the 15694/1673 reach; Algorithm 2 steps 4–5; the near −1 retry sentence: verbatim (p.11-12).
- §6.1 exponent-cap convention and the -w refusal sentence; the §6.2 DLMF 18.9.17 citation; eq. (33) with S; the Prop. 6.1 pointer; Lemma 6.4 with δ± and δ+ ≥ ρ; the 'never proves a half-width below 4ρ' sentence; the Bruns gap formula (now a display, acceptable); the 4.5-factor sentence; Schneider/Lindemann; weights=0; §6.5 tier raise, ladder, endpoint-node sentence and recertification B: verbatim or acceptably split (pp.13-17).
- §7 v1.0.2; Table 2 -n row (536 870 911 / 2.3·10^18) and -w row; the Table 3 caption with Λ and L(a), and the rows for cluster allowance, interval counts, node retries (T'), product weights (margin, endpoint exception, B = T'+64) and selected enclosure; §7.3 binary64/agreement sentence, mixed-CRT build sentence, §5.4 pointer, std::length_error sentence and late-output-error sentence; §8.1 168/140/28 weight split; §8.2 tail-gap paragraph: verbatim.
- §9.1 'load-gated protocols of Section 10.2'; §9.2 36+4 Windows split; the 34 runs printing weights; the 'A load-gated rerun … 2% above to 17% below' sentence and the 'two rerun pairs among the long runs' sentence; Table 6 caption 'Moments'; §9.3 'All runs use n ∈ {3,8} …' and 1,965 moment inclusions; §9.4 skip reason and v1.0.2: verbatim.
- §9.2 rounding-decision rewording ('All 39,711 decimal outputs carrying a rounding claim were confirmed. The other 15 decisions examined unclaimed weights from the DNC run; five differed …') is correct. Per-case rounding_checks sum to 39,726; fail-digits-B70 has 33 = 18 claimed nodes + 15 unnamed unclaimed weights; fail-weights-B115 has 46 = 50 − 4 named unclaimed weights; NC/SF/BSF runs have 0.
- Table 5 caption rewording ('a hyphen marks runs without printed weights. The NC, SF and BSF outcomes report an infinite summary weight bound') is acceptable and matches main.cpp:1566/1667-1668.
- New §9.2 medians sentence (28.8, 33.1, 234, 62.9, 45.3, 59.0 s) is correct: I recomputed the four-sample medians from windows/windows-extra originals plus windows-repeats and windows-repeats-hard.
- New §6.1 mpfr_lngamma call-count paragraph agrees with main.cpp:711-716 (2 calls per monotonic branch, 4 near the minimizer). For (1/3,−1/4), the arguments 4/3, 3/4 and 25/12 all lie off the minimizer bracket.
- §10.1 text order (intro and §10.1 before 'The individual ingredients…'), §10.2 route-S definition, the 8/8 agreement sentence, per-session baselines 12.6/11.9 ms, the A_i exclusions with the 83–104 ms L/G overhead (split into sentences, acceptable), 67.7/69.6 ms start-up, and the 15%/10% gates with 0.0–81.2% and 6.2–25.0% loads: ported.
- §10.3 route-G restriction to complete rules; route-S paragraphs (2.2–3.7 / 2.4–3.7, 0.95–1.26 µs, 0.60–0.88 µs at 141–1184 bits, 12/13/16/19 passes, 5.3×/2.3×, 161×/110×, 0.235/0.343 vs 37.8 s, 2% lower to 20% higher); 'The L, G and S timing cases contain no decimal tie': verbatim apart from the Section 7.1 pointer.
- §11 weight-refusal threshold (α ≈ 1.7·10^7 with β=0), the clustered-zeros and 10^-300 regimes, 'within ½·10^-d of ±1', the comparison conclusions (reworded as 'Under the baseline-adjusted/in-process timing boundary…', acceptable), and the 37.8-second normalization clause: ported.
- §12 v1.0.2 / 16e13b01d27676444d7e459a5ba61d215b9013ae, the 'unchanged from v1.0.1' sentence, and the Table 8 reproduction command block: verbatim.
- References: [4] Dariusz W. Brzeziński; [7] URL /tree/v1.0.2 and evidence tag v1.0.2, commit 16e13b0…, numerical source 5fb6e439…: verbatim.
- Assembly fixes: 'load-gated rerun' (§9.2), Table 3 product-weights T' notation, abstract 'with binary exponents within ±2^24', and §11 'within ½·10^-d' are present. Table 6 now follows the end of Table 5 (p.25), so the [hb] intent is met.
- Small capitals: refuted that JacobiRoots lost them. Renders of p.1 (abstract), p.21 (Table 4 header), p.26 (Table 7, §10.1), p.28 (§10.3, Table 8 caption) and p.29 (§10.3, §11) show the name in small caps; the plain 'JacobiRoots' in the extracted text is an artifact.

### new-opm (18)

- Title line "Companion report - evidence snapshot v1.0.1" (apart from the dash) and removal of "Version 5 · 7 October 2026": consistent with the new framing; v1.0.1 = 7522b27d9b113e0a357036d866b3becbc8208d37 and v1.0.2 = 16e13b01d27676444d7e459a5ba61d215b9013ae verified with git rev-parse.
- §1 overlap paragraph (p2) is accurate: JR uses the same 40 native runs (JR line 73) and the same medians, and JR's route-S session (2026-10-07-windows-compare-single-quiet, generated 22:06 UTC) is later than OPM's compare-single session (13:24 UTC); JR §12 says the native, sweep and Linux records are unchanged from v1.0.1.
- New Data-statement sentence, "exploratory selected-node timings in Table 6 belong to this report's recorded measurement session": OPM Table 6 S* values match 2026-10-07-windows-compare-single/compare-arb.md (e.g. n=50, d=10^4: 236 ms kernel / 355 ms process); v1.0.1 contains that session.
- §9.7 change to "Software identification and the separation of evidence snapshots are stated under Declarations" matches the new Declarations heading.
- New four-sample medians 28.8, 33.1, 234, 62.9, 45.3, 59.0 s (p28) recomputed from windows / windows-extra plus repeats / repeats-hard runs (28.84, 33.05, 234.36, 62.88, 45.30, 59.02); the claim that they summarize existing observations is correct and matches JR line 2000.
- Rewritten checker sentence (p27): 39,726 - 15 = 39,711 claimed decisions confirmed; the 15 unclaimed DNC weights, five not correctly rounded, are consistent with the fail-digits-B70 notes cited in the CHANGES-v5 grounding. "No check failed" is acceptable because the five misrounded weights carry no claim.
- New notation: b^(w) and gamma_w applied consistently in Proposition 2 (20) and its proof; eta_theta and rho_c applied consistently in (73)-(74); Graeffe superscript (G) applied in (77) and the pairing formula, and (G,r) in Appendix A (A.1); §2 notation paragraph updated to match. The algebra of (77) and of the pairing identity was rechecked.
- Removal of "locally" from the eta definition is harmless; §5.9 still defines eta = 1/||v||_2.
- Rename q_j -> l_j in the §4.3 density proof (p8) removes the clash with q_i(x) and q_i^(λ); hat l_j = l_j - ½∫l_j has zero integral, so p_j(±1) = 0 and the convergence argument holds.
- §5.4 (p12) new "with equality in the lower bound exactly when S b_i is an integer" is correct, since L_i = isqrt(floor(S^2 num/den)) = floor(S b_i).
- Index range 0 <= i < n, i != j added to the product in (51) (p15) is correct for zero-based nodes.
- Added "approximate" and "These unverified counts do not establish the final root index" in §5.3 are correct; only the bracket clause is wrong (NOPM-7).
- Removal of "2P" in §5.5 (p13): "doubled working precision" is unambiguous because P is defined two sentences earlier.
- Reference version notes are consistent with §9.4/§9.5 and the saved environments: [25] FLINT 3.6.0 via python-flint 0.9.0; [38] MPFR 4.2.2 (Windows build; Linux 4.2.1 is stated separately in the text); [40] GMP 6.3.0; [45] mpmath 1.3.0; [37] "Chapter 4" matches the in-text [37, Ch. 4].
- AI-tools declaration rewording ("The authors retain responsibility for the mathematics, software, evidence, citations and final text. No AI tool is an author.") is acceptable.
- Running head changed from "Orthogonal-polynomial methods · v5" to "Orthogonal-polynomial methods" (the 34 diff insertions are the head); the half-empty p2 before Table 1 already exists in the aligned PDF and is not new.
- The Table 5 header deletion in the diff is an extraction artifact: the refined Table 5 (landscape, p25) has its header and repeats it on the continuation page.
- JR cites the companion's Supplement S1 as "[30, Section 9.3]", which matches OPM §9.3 (p24).

### new-jr (18)

- Abstract p.1: 'Unsuccessful statuses distinguish unresolved indexing, decimal decisions and weight certification'. Dropping 'inclusion' is an improvement: every unsuccessful status (DNC, WNC, NC, SF, BSF in Table 1) still guarantees inclusion of some zero.
- Abstract p.1: 'Under the latter boundary, Arb's dedicated routine is faster for the tested Legendre workloads' holds: J_b > A_i in all 8 L rows of Table 8. 'competitive with ... FLINT route' holds: J_b < A_i for G at n≥100, and the n≤50 rows are s.d.
- Abstract p.1: 'For selected pairs at degrees 10^4 to 10^7 with d≤100, JacobiRoots was 2.2-3.7 times faster ... under the baseline-adjusted boundary' holds. The S rows have d in {20,30,50,100}, and A_i/J_b = 2.17, 2.43, 2.23, 2.59, 2.48, 3.72 from Table 8.
- Abstract p.1: 'The ranking reverses under that boundary at degrees 100 and 50 with d=1000 and 10^4' holds: J_b/A_i = 0.0351/0.0066 = 5.3 and 37.8/0.235 = 161. 'These ratios compare the specified implementations, not pure algorithmic cost' is consistent with §10.3 and §11.
- JacobiRoots is still set in small capitals in the refined JR body (p.1 abstract, p.26 Table 7, p.29 §11), so the scouting suspicion is refuted. The running head is 'JACOBIROOTS' in sans capitals, as before.
- §6.1 new paragraph: the mpfr_lngamma call counts are correct against main.cpp:707-717 and 750-756. 4/3 and 3/4 lie below x0 and 25/12 above it, giving six calls; the crossing branch makes four calls; 3/4 is dyadic and evaluated twice.
- §6.3 p.16: the displayed δ = min{c − cos((2k+3)π/(2n+1)), cos(2kπ/(2n+1)) − c} matches the neighbouring Bruns brackets of ξ_{k+1} and ξ_{k−1}. Display versus inline is only a typesetting change.
- §9.2 p.22: 'All 39,711 decimal outputs carrying a rounding claim were confirmed. The other 15 decisions examined unclaimed weights from the DNC run; five differed' agrees with native-results.json. rounding_checks total 39,726; fail-digits-B70 has 33 checks (18 claimed nodes + 15 unnamed weights) with notes on weights 5, 6, 7, 10 and 19 not correctly rounded; printed 39,751 − 40 unclaimed = 39,711.
- Table 5 note p.23: 'a hyphen marks runs without printed weights. The NC, SF and BSF outcomes report an infinite summary weight bound' holds. The saved summaries of fail-complete-B1, fail-index-k-B1, fail-bruns-k-B1 and natural-fail-huge-alpha print 'weights=0 max_weight_relradius<=inf', and the table cells are '-'.
- §9.2 p.25: the medians 28.8, 33.1, 234, 62.9, 45.3, 59.0 recompute exactly from the original run plus three repeats (28.84, 33.051, 234.36, 62.88, 45.30, 59.02). The ranges and the † minima agree.
- §8.1 p.20 S1 paragraph: 48 cases, 216 residual enclosures and 216 enclosures per weight path, cardinal-integral checks of normalized weights, standard-library replay, and 'normalization cancels' all agree with refined OPM §9.3 and its Table 4 (p.23-24). Only the citation and availability are a problem (NJR-1).
- §10.2 p.27: the restructured sentences ('For route S, it also includes the interpreted Python code ... It excludes Python start-up and imports, route G's loading and self-check ... for routes L and G their whole-process time exceeded it by 83-104 milliseconds') keep the meaning of the aligned edit. Deleting 'deliberately' is harmless.
- §11 p.30: 'Under the baseline-adjusted/in-process timing boundary, Arb's specialized routine is faster in every measured Legendre workload; as whole processes, JacobiRoots is faster only in the two shortest ones' holds: J_p < A_p only for 0.0265 vs 0.0878 and 0.0445 vs 0.0848.
- §10.3 p.28 route-S numbers (2.2-3.7 / 2.4-3.7, 5.3x, 2.3x, 161x, 110x, 12-13/16/19 passes, timers 0.00 and 0.02/0.03 s) are unchanged from our aligned text. §9.2 '2% above to 17% below' is the inverse of §10.3 '2% lower to 20% higher'.
- §9.4 p.26 refined text (tooling tests skipped because of the default Windows path; Linux records retained in v1.0.2) matches our aligned edit.
- Table 4 'JacobiRoots' column header and Table 7 'JacobiRoots' row label: the diff entries are extraction noise from small caps, and both are present in the aligned source (d07.tex:87, d09.tex Table 7).
- Moves of §2.3, §7.1/7.3 text, Table 5/8 continuation headers and the 'References' heading in the diff are layout relocations with unchanged wording, apart from NJR-7.
- Reference [31] DOI 10.1063/1.4825715 is present in both the original and the refined text; the diff entry is a line-break artifact.

### algo-opm (19)

- Read every page image p9–p18 of the refined OPM. The only text changes in §5 relative to the aligned rebuild are those listed in the findings plus the items below; all were checked.
- §5.1: the parser claims (signed numerator and denominator fields, '2/-3' accepted, '.5e1' rejected, '-.5' and '2.' accepted) match main.cpp:1176-1201 and runs of the scratch build. Node digits are counted after the decimal point and weight digits are significant digits. Exact halfway cases round away from zero. With α=β only ⌊n/2⌋ positive zeros are computed, and the central zero is printed only with -w. -k is limited to positive roots (main.cpp:1228/1242; run -n 7 -k 3 gives rc 2).
- (30), (31) and (32) agree with the monic Jacobi polynomial for 6 rational (α,β) pairs at n=7, checked with exact Fractions. Coeffs::diag/offdiag2 (main.cpp:114-155) implement (30) and (31) over the common denominator Q. (33) matches Newton::step (main.cpp:319-337).
- §5.3: τ=b_1 for equal parameters and τ=2^{e_τ} otherwise. e(x) bounds 2^{e-1}<|x|<2^{e+1} hold for the non-canonical integer form. The e_τ definition with trunc((e(b_i^2)+2)/2) and e(a_i−a_0)+1 over 1≤i≤n−1, and the g formula including e_min over 2≤i≤n−1 with omission for n=2, match main.cpp:193-214 (C++ integer division = truncation). Every entry of J_n−a_0I is below τ, as proved for both parities of e.
- H = max(|â_i|+b̂_i+b̂_{i+1}), the enlargement H(1+1e-12)+2^-1022, the doubling rule, the (0,H] versus (−H,H] brackets, the 100-of-300 Newton iterations, the p_min definition and replacement by −p_min, (34) and the 1/Σḋ_i/d_i correction all match main.cpp:218-285. The reworded stopping sentence ('place the candidate within the updated bracket') is equivalent to the code: t lies in the updated bracket if and only if both counts at t±tol are consistent.
- (35) matches main.cpp:370-371 and 1302. The T formula matches main.cpp:1285-1286: ⌈d log2 10⌉+32 versus 32+2bitlen(n), plus g (unequal, non-Chebyshev only), plus 2bitlen(n) for all-root weights. The precision ladder starting at 64+g bits, the 40-correction cap, the stopping rule |c|<2^-(⌊T/2⌋+bitlen(n)+4) (equivalent to the MPFR exponent test) and the exponent-decrease rule (<2) match main.cpp:342-356 and 372-381. Coefficients are cached at max(T,B) with one extra step in selected-weight mode (main.cpp:1296-1298). (36) Chebyshev starts are followed by one step (main.cpp:362-368).
- §5.4: B=T+64 unless -B is given. M=trunc(Sx), and the vector recurrence (38) is evaluated at the candidate precision +64 (main.cpp:409-439). V_0=S. The floor/ceiling diagonal enclosure, z_i, L_i=isqrt(z_i) and U_i rule match main.cpp:428-443. Row (41), E_i and ρ=(isqrt(S_r)+1)/(S isqrt(S_v)) match main.cpp:445-469. The bound chain ≤√S_r/(S√S_v)≤ρ was rechecked. The grid-floor argument E_i≥(|V_{i−1}|+|V_{i+1}|)/2 ⇒ S_r≥S_v/4 ⇒ ρ>2^{-B-1} and the completeness obstruction ξ_{j−1}−ξ_{j+1}<2^{-B} were proved independently.
- Lemma 4 and its proof are correct. Proposition 5 matches assess() (main.cpp:1335-1345): strict consecutive disjointness, and c−ρ>0 in the symmetric case.
- §5.5: (43) and the LDL^T/Sylvester count match sturm_counts (main.cpp:491-530). P=max(e_ρ,0)+64+4bitlen(n) matches sturm_prec (533-536). (44) and the single retry at c±3ρ with 2P match sturm_isolates (540-552). Bruns bounds (45) are inner-directed (479-486). The gap-count index route and the reuse-while-containing rule match main.cpp:1355-1374.
- §5.6: R_d matches round_scaled. Ties are detected as rounded endpoints differing by 1. Counts are tried at P, 2P, 4P, 8P, followed by the exact fallback, which skips zero signs and uses a terminal-zero test (main.cpp:554-589, 633-651). The rendered p-formula for α≠β includes the parentheses 7(max+bitlen+3), matching code line 565-567. The limits n≤15,694 (d=100) and n≤1,673 (d=1000) were recomputed exactly. Tie direction is correct for both signs, and a zero at t can only be ξ_l.
- (47) holds: P_2^{(7/10,−1/2)} = 3/200(4x−1)(28x+23) exactly. The scratch build prints 0.3 (radius 5.01e-02) and, with the parameters exchanged, −0.3, consistent with the claim of 'at least 0.05'. (48) r_node=ρ+|z−c| matches printed() (664-668). The fallback z=R_d(c) matches digits_certified.
- §5.7: (49) Golub–Welsch weights agree with (51) to 1e-57 for 6 parameter pairs (mpmath). The exact μ0 path (integers or half-integers ≤2^16; constant 1, π or √2) matches mu0_exact. The binary64 bracket [1.461632144968362, 1.461632144968363] contains x0=1.4616321449683623; ψ on [1,2] lies in [−γ, 1−γ], so |ψ|≤γ<0.58. The lngamma_enclose logic is correct. The cap 2^{-2^24-1}≤|x|<2^{2^24} matches exp_capped. Refusal exits with 2 for -w with α=1e8 in both all-root and -k mode.
- §5.8: K_n=(2n+s+1)μ0∏_{i=1}^n b_i^2 and (51) give quadrature exact for degree <2n (numerical). (52) holds to 1e-60 and follows from DLMF 18.9.17 via the monic normalization. (54) holds numerically and was derived from P_n'(1)/P_n(1)=n(n+s+1)/(2(α+1)). The rounding of 64-bit radii, the exact dyadic differences at Bmax+8 bits, (1−ξ)(1+ξ), K'=4^{n−1}K and the [2(ξ_j−ξ_i)]^2 scaling match weight_product/kprime_enclose. Prop. 6 is correct.
- §5.9: (56)–(59) and the proof of Prop. 7 (Cauchy–Schwarz on the off-target components; |γ_k|≥√(1−σ²)) are correct. (57) η^± matches weight_eigen (main.cpp:942-963). The seeds are half the neighbour distances, raised to 64ρ, with c/2 (odd n) and 63c/64 (even n) for the smallest positive root. Counts use P, 2P, 4P while undetermined, with up to four halvings and five rounds, so the floor is 4ρ (main.cpp:909-937, 1300-1313, 1360-1364). The Bruns δ formula has correct directed rounding (main.cpp:890-902). δ is measured from the new center on reuse.
- §5.10: weight rounding, the carry rule and endpoint agreement match round_sig/decide_weight. (60) and the 3-digit upward display match sig_text and %.2RUe. max_weight_relradius is r/w− rounded upward and is inf if unproved or if any weight lacks an enclosure (main.cpp:1566-1573, 1670). The 64/128/256 refinement and -B disabling all retries match main.cpp:1397-1412, 1466, 1487 and 1524. All-root raises recertify with B=T'+64; single-root raises refine at B'−64, step at B' and certify at B'. Status strings and precedence match main.cpp:1556-1559.
- Behavioral check of the §5.10 example on the scratch build: n=10, α=0, β=−1+10^−300 gives DIGITS_NOT_CERTIFIED at d=200 (root[9] undecided, rc=1) and COMPLETE_ENCLOSURE at d=100 (rc=0).
- §5.10 output semantics (undecided versus radius-bearing weight lines, the first five undecided weights on stderr, no weights before indices are proved, an -o file only for fully certified runs, d+5 places for centers and d+5 significant digits for weight midpoints) match main.cpp:1567-1660.
- §5.11: O(n) per pass and the O(nT) caches are consistent with the code. A (N+2)-node rule is exact to degree 2N+3, which covers basis degree N+1 (span (1−x²)P_{N−1}, Prop. 2), and w_λ=(1−x²)^{λ−1/2} gives α=β=λ−1/2.
- Pinned-commit statement: 5fb6e43 is an ancestor of v1.0.1 (7522b27) and v1.0.2, and main.cpp is unchanged between them, consistent with §1, §5.1 and §9.7 of the refined draft.

### algo-jr (29)

- main.cpp in the working tree equals 5fb6e43 and tag v1.0.2 (git diff --stat empty); §7's 'commit 5fb6e43, retained unchanged in v1.0.2' is correct
- §2.1 parsing rules (sign on numerator and denominator, '.5', '2.', rejections of exponents, blanks, zero denominators and α,β ≤ −1; defaults α=0, β=α; rational equality selects symmetric mode) match parse_rational and run() (main.cpp:1176-1201, 1228-1240)
- Eq. (2) R_d and eq. (3) R_d^sig, including the carry 10^d → (10^{d−1}, e+1), match round_scaled/round_sig (main.cpp:609-615, 967-984); radii printed with %.2RUe are 3 significant digits rounded up
- Definition 2.1 and the max_weight_relradius semantics (rad/w_lo rounded up bounds |W−w|/w; 'inf' with weights=0 when indices unproved or weights undecided) match main.cpp:1566-1573, 1667-1672
- §2.2 example re-run: output identical to the paper (0.3/5.01e-02, 9e-01/3.51e-02, -0.8/2.15e-02, 2e+00/4.94e-01, COMPLETE_ENCLOSURE). q_2 = x^2+4x/7−23/112, roots 1/4 and −23/28, w_0 = 17μ0/66 ≈ 0.86498, w_1 = 49μ0/66 ≈ 2.4932 (μ0 ≈ 3.35814) all re-derived
- Symmetric-mode rules: only m = ⌊n/2⌋ positive nodes; central zero printed only with -w in complete mode with radius 0; -k in [0,m) (main.cpp:1228-1242, 1417, 1596-1601)
- Table 1: all eight statuses, modes, established properties and exit codes match the status selection at main.cpp:1551-1560; precedence NC/SF/BSF > DNC > WNC; exit 2 for invalid input, unavailable -o, -w range refusal, memory exhaustion, and late output errors with the status still printed (main.cpp:1162-1164, 1253, 1264-1266, 1606-1616, 1678)
- §2.3: undecided nodes printed as R_d(c); undecided enclosed weights printed as rounded midpoint; 'undecided' line; five-entry stderr lists; -o written only on success, new file removed on write failure, existing file possibly left incomplete; interval counts still raise precision under -B
- §3: k_n, monic recurrence (5), coefficients (6)-(8) including the equal-parameter forms, removable 0/0 remarks, positivity for s > −2, y_i = q_i/(b_1…b_i), eq. (11), q̃_n = 4^n P_n / C(2n+s, n) with prefactor ~ 2^{−s}√(πn), (13)-(17), Szegő (15.3.1) weight formula, μ0 = 2, π/2, π special values
- §4.1-4.2: shift/scale Ĵ, κ from exact exponents, Gershgorin H with enlargement and doubling, pivot recurrence (18) with derivative, pivmin replacement, bracket invariant, 100 Newton iterations then bisection up to 300, tol = 1e−13 H, tol/4 convergence test, cosine seed (19) (main.cpp:163-285, 370-371)
- §4.3: W0 = 64+χ, one step per doubling below T, ≤40 corrections at T, stop rule (20) equals e ≤ −(T/2+bitlen(n)+4), and stopping when the exponent decreases by less than two (main.cpp:342-356, 369-383); Chebyshev closed forms and the single confirming step (main.cpp:362-368)
- §4.4 and Table 3: T = max(D+32, 32+2bitlen(n)) + χ (+2bitlen(n) for complete-rule weights), B = T+64, χ and κ formulas including trunc semantics and ν = bitlen|p| − bitlen(q) on unreduced quotients (main.cpp:193-216, 1285-1287)
- §4.4 examples re-run: n=10, α=β=−1+10^−21, d=20 gives bits=163 = T+64 (one retry), CE; n=10, α=0, β=−1+10^−300, d=200 gives bits=1145 = T+448, DIGITS_NOT_CERTIFIED
- §5.1: Lemma 5.1 and proof; M = trunc(Sx); vector recurrence (23) at candidate precision +64 bits; V_0 = S; coefficient enclosures (24) including the exact-integer test; scaled residual (25); E_i, S_r, S_v; ρ formula (26) (main.cpp:402-475)
- Remark 5.2: S_r ≥ S_v/4 and ρ > 2^{−B−1} re-derived. The natural failure n=5, α=10^400, β=α+1 has saved B=617 and NOT_CERTIFIED (reproducibility/results/2026-10-07-linux/native/runs/natural-fail-huge-alpha.stdout.txt); 2^−617 ≈ 1.8e−186
- Prop. 5.3 and the code's ordered-disjointness and positivity tests, with marking of both overlapping members (main.cpp:1335-1345)
- §5.3: pivots (27), outward interval Sturm counts, undetermined on a zero-containing pivot, P = max(e_ρ,0)+64+4bitlen(n), Prop. 5.4 with one-sided extremes, Bruns inner bounds with strict comparisons, order Bruns → gap counts → ordinary counts (main.cpp:477-552, 1347-1377)
- §5.4: Prop. 5.5 (t in the enclosure for both signs; half-away-from-zero rule = resolve_tie's `above > l || (zero && lo >= 0)`), counts at P, 2P, 4P, 8P, exact sequence (28) with g_0 = 1 and the induction Y_i = q_i ∏ζ e_j g_j re-derived, 2^24-bit size limit; limits n ≤ 15694 (d=100) and n ≤ 1673 (d=1000) recomputed from exact_count's estimate
- §5.5 and Algorithm 2: printed radius ρ+|X−c|; retries +64/+128/+256 to T+64, T+192, T+448 with B = T'+64, disabled by -B; retries continue Newton without a new bracket search (main.cpp:1395-1412)
- §6.1: closed form for integer/half-integer parameters ≤ 2^16 with C_μ ∈ {1, π, √2}; log-gamma enclosure (29) with sign-aware (s+1)log 2; x0 bracketing constants; |ψ| ≤ γ < 0.58 on [1,2]; six mpfr_lngamma calls for (1/3, −1/4) (arguments 4/3, 3/4, 25/12) and four near the minimum; exponent caps give 2^{−2^24−1} ≤ |x| < 2^{2^24}; refusal before node computation only with -w (main.cpp:682-805, 1258-1268)
- §6.2: Christoffel–Darboux, the identity (1−ξ²)q_n' = (2n+s+1)b_n² q_{n−1} re-derived from DLMF 18.9.17, (30) with K' = 4^{n−1}K, endpoint bounds (31) from P_n'(1)/P_n(1), Prop. 6.2 with 64-bit upward radii and raised extreme factors, WT_WIDE when rounded radii make Δ⁻ ≤ 0 (main.cpp:807-886)
- §6.3: (33) strict lower inequality; Prop. 6.3 and proof (Cauchy–Schwarz step, |γ_k| ≥ √(1−σ²)); WT_VECTOR when σ̄ ≥ η⁻; upper bound divided by 1−σ̄² rounded down (main.cpp:939-963)
- Lemma 6.4 and the gap search: seeds ≥ 64ρ, at most four halvings, two precision doublings, never below 4ρ, reuse of a proved interval, symmetric smallest-node lower proposal; Bruns gap formula; the 4.5 factor for σ̄ ≥ 1/3 re-derived (main.cpp:888-937, 1355-1374)
- §6.4: decide_weight endpoint test and midpoint printing; no weight-tie resolver; transcendence argument (Schneider for s ∉ ℤ, reflection for s ∈ ℤ) correct; r_w = max(|W−w⁻|, |w⁺−W|)
- §6.5 and Table 3: ε_d = 2^{−(D+8)}, p_w = D+8+2bitlen(n)+32, selected p_w+448, θ_j raise with +4 bits rounded to 64, endpoint deficit against ε_d L±, selected preliminary raise log2(2ρ‖v‖/(δε_d))+16, ladders with margin ε_d 2^{−64·2^r} over 2n and products at p_w+64·2^r, B rules for raised nodes, p_μ = D+8+448+bitlen(n)+Λ+64 (main.cpp:721-731, 1414-1547)
- Table 2: N_MAX = ⌊LONG_MAX/4⌋ (536,870,911 / ≈2.3e18), 1 ≤ d ≤ 10^8, 1 ≤ B ≤ 4·10^8, -k ranges, defaults (main.cpp:1210-1227)
- §7.1-7.2: timers start after normalization and certificate= includes weight work; -o line contents; Newton cache n−1 or 2n−1 coefficients (main.cpp:291-311, 1281, 1548, 1574-1592)
- §7.3: single-threaded and deterministic; CMake ≥ 3.20 and Python ≥ 3.9 (CMakeLists.txt); static GMP/MPFR preferred on MinGW; vector max_size ≈ 1.15e18 and uncaught std::length_error on LP64 (StartValues vectors, start() catches only bad_alloc); all 80 saved Linux and Windows native stdout/stderr files identical after removing timers and CRs
- Small capitals for JacobiRoots are retained in JR body text (p. 2 crop); the scouting suspicion is refuted

### evidence (22)

- JR abstract: 40 native runs on Windows and Linux; complete rules to n=10^4, selected pair at n=10^7, a separate 10^4-digit run; six unsuccessful-certification cases; 105-pair sweep; 2.2–3.7x at n=10^4..10^7, d≤100 (baseline-adjusted); reversal at n=100/d=1000 and n=50/d=10^4 (compare-single-quiet; Table 8 regenerated by paper_tables at v1.0.2: identical)
- JR §1.1/§9.2 and OPM §9.4: 20,383 nodes, 19,368 weights, 20,369 index proofs, 39,726 rounding decisions, 39,751 radius containments, 87 moment inclusions, 526 Arb-L comparisons; 39,711 claimed decimals confirmed; 15 unclaimed DNC weights, 5 misrounded; 14 weak-status node lines in 4 runs; max ratios 0.9999996/0.9999997 (summed over windows+windows-extra native-results.json; Linux totals identical)
- 33,505 bits is the checker's max_precision_bits in gen-50-k0-d10000; the Legendre comparisons ran at ≤432 bits (leg-1000 554, leg-1e6 526, WNC 305 recorded maxima, all below the doubling thresholds) — the OPM attribution is now correct
- CE 17 / IS 16 / IB 1 over 34 successful runs; 16+16+2+5+1 case mix; B = 70, 115, 1, 2, 1 for DNC/WNC/NC/SF/BSF; the WNC run has 4 of 25 weights undecided
- 25 of 34 weight-printing runs use log-gamma, 16,837 of 19,368 weights (recomputed per case)
- All 40 rows of JR Table 5 and OPM Table 5 (radii, Rw, median/min times, MiB, check column) match the native JSONs and the release formatter output
- Long-run ranges 28.5–29.1, 33.0–38.9, 229–258, 54.3–71.5, 43.6–50.5, 49.3–64.5 s and four-sample medians 28.8, 33.1, 234, 62.9, 45.3, 59.0 (windows + repeats + repeats-hard)
- Native text: 3.55 s → 33.0 s, 229 s, <14 MiB, 0.52–0.65 s at 10^5, 3.2–6.1 s at 10^6, 54.3 s and 1.5 GiB at 10^7; 3.08 vs 3.55 (15%); 5.09 vs 5.13; hard-alpha weight 2.5993950460202056302e-4896, 8,753 bits, 49.3 s, 463 MiB; d=10^4 timers 0.03+0.04 = 0.07 s of 43.6 s; d=5000 timers 0.03 s of 3.27 s
- Route S (quiet session): Jb/Ai/Jp/Ap for all 8 rows; 2.2–3.7x (baseline-adjusted) and 2.4–3.7x (whole process); 5.3x and 2.3x at d=1000; 161x and 110x at d=10^4 (0.235/0.343 vs 37.8 s); per step 0.949–1.26 us; one count 0.604–0.877 us at 141–1184 bits; passes 12/12/12/12/13/13, 16, 19; timers 0.00/0.00 (d=1000) and 0.02/0.03 (d=10^4); loads 6.2–25.0%, gate 10%; baselines 11.9 and 69.6 ms; rerun samples 47.70–47.80 and 37.79–37.95 s, below native minima 54.3 and 43.6
- Table 5 vs Jp: Table 5 times are 2.3% lower to 20.2% higher than Jp, and Jp is 2.3% above to 16.8% below Table 5 (six shared parameter sets, two of them † minima) — both JR phrasings correct
- The earlier loaded S session gives the same ranking in all 8 cases under both boundaries (compare-single)
- L/G: 5,013 nodes + 5,013 weights agreed; trivial baseline 12.6 ms; import 67.7 ms; process − (compute + exact) 83.4–103.5 ms (JR '83–104'); load 0.0–81.2%, gate 15%; G ratios 2.2–2.3, 3.8–4.1, 10–11; d=200 advantage 1.26–1.29; s.d. for n ≤ 50; JacobiRoots faster as a whole process only in the two shortest L cases
- OPM Table 6: all 32 rows (JR process, Alt process, Alt kernel = compute) match windows-compare and windows-compare-single; S* load reached 59.3% and 97.6% (d=10^4); 47 s vs 0.355 s (0.236 s kernel); 12–13/16/19 passes; exact checks ≤ 0.139 s
- Sweep: 105 pairs, 36 closed-form / 69 log-gamma, 101 verified, 4 refused pairs, 451 runs = 431 + 20, 2,017 weights, 393 runs × 5 = 1,965 inclusions, Table 6 per-branch rows (16/12/8/55/14, 70/52/36/235/58, 318/228/180/1107/184, 64/48/32/213/36); 5 pairs within 10^-6 of −1, closest 10^-30; 7 pairs with s+1=0 (6 log-gamma); identical on Linux
- Tests: CTest 1 target, 91 unittest cases, 19.31 s, Arb-GL test ran ok; 24 golden files; 91 = 18+8+8+4+2+11+10+30; exact verifier 248 runs, 708 root checks, 62 reflections, 8 tie polynomials, 112 weight runs, 336 weights, 168 value-checked; 139 tooling tests (Windows log at v1.0.2, Linux 'OK (skipped=3)' at v1.0.0); skips are pinned-executable tests
- Linux: run 37643705397 on v1.0.0 (19177d7), Ubuntu 24.04, GCC 13.3.0, GMP 6.3.0, MPFR 4.2.1, Python 3.12.15, python-flint 0.9.0; 40/40 passed; all 80 stdout/stderr files identical to Windows after removing timers and CRLF
- Versions and hashes: 5fb6e43 = 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9; v1.0.1 = 7522b27d9b113e0a357036d866b3becbc8208d37; v1.0.2 = 16e13b01d27676444d7e459a5ba61d215b9013ae; main.cpp/CMakeLists/tests unchanged 5fb6e43 → v1.0.1 → v1.0.2 and in the working tree; v1.0.1 contains compare-single and both Linux records; v1.0.2 adds only compare-single-quiet, unit-tests.log, paper_tables.py and README (JR §12 statement correct); exe SHA-256 8db53f0b…; C++20 and CMake ≥ 3.20 / Python ≥ 3.9
- JR §12 reproduction commands: all options exist (native_results --exe --full-limit --strict --outdir; normalization_sweep --exe --outdir; verify_adversarial --exe); paper_tables compare with the two JSONs writes 32 rows
- Scratch-build behavior: β = −1+10^-300, n=10: DIGITS_NOT_CERTIFIED at d=200, COMPLETE_ENCLOSURE at d=100 (OPM §10) and at d=30; α=10^400, β=α+1, n=5: NOT_CERTIFIED at d=20, COMPLETE_ENCLOSURE at d=100; -w refusal starts at α=16777240 with β=0 (≈1.68×10^7); n=50, d=10^4: 0.17 s without -w versus 148 s with -w on the scratch build, consistent with 'normalization accounts for nearly all of 37.8 s'
- JR §8.3 mutation example (20 weights, d=30, factor 1+10^-27, ≥15 radius failures plus a moment failure) matches test_arb_reference.py test_e_scaled_weights
- OPM §1.2/front matter: companion report tied to v1.0.1 with [47] and the overlap disclosed; Table 6 S* rows labelled exploratory and loaded; Declarations separate the S* session from [47]'s route-S data
- Typography: the scouting claim that JacobiRoots lost its small capitals in JR is refuted (small caps visible on jr-p01.png and jr-p28.png); the hyphen-for-en-dash claim is confirmed (EV-12)

### open-items (9)

- Overlap disclosure, OPM side (resolved). The p.2 paragraph and ref [47] accurately say JR covers the same implementation and shared native evidence, plus the later selected-node session. The Declarations separate OPM's route-S timings (Table 6) from JR's later ones.
- OPM [47] and JR's title match. Both say evidence snapshot v1.0.2, consistent with JR §12 and [7].
- JR §8's S1 description matches OPM §9.3 and Table 4: 48 parameter-order cases, 216 residual enclosures, 216 enclosures per weight path, replay with the standard library only. Only S1's existence is in question (OI-3).
- Version identifiers agree across the drafts and the repository. Both name source commit 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9. OPM cites v1.0.1 = 7522b27d9b113e0a357036d866b3becbc8208d37 and JR cites v1.0.2 = 16e13b01d27676444d7e459a5ba61d215b9013ae, matching the git tags. JR's list of what v1.0.2 adds (route-S quiet session, 139-test Windows log, revised formatter) matches audit §1.3. The v1.0.1 README's 'Tables 5 and 6' matches OPM's Tables 5 and 6.
- Route-S data quoted in JR match quiet-session compare-arb.json: load gate 10% (settings.load_threshold = 10.0), recorded load 6.2-25.0% (run_busy min/max), baseline 11.9 ms (jacobiroots_trivial median 0.01194 s). 'Same ranking in all eight cases under both boundaries' holds when I recompute from both sessions' medians.
- OPM's route-S statements match the loaded session JSON: 'Reported load reached 59%, and briefly 98% for d = 10^4' (run_busy max 59.3 for n = 10^7 and 97.6 for d = 10^4); '47 s ... 0.355 s ... (0.236 s kernel)' (jr_wall 46.98, alt_wall 0.3548, alt_compute 0.2360).
- Linux reproduction descriptions agree: run 37643705397 on tag v1.0.0, Ubuntu 24.04, GCC 13.3.0. JR's Python 3.12.15 is confirmed by the Linux records; OPM's 'Python 3.12' is less precise but consistent.
- The AI disclosures in both drafts name the same three tools, keep authors responsible and say no AI tool is an author. Only the wording differs (OI-8).
- Typography: JacobiRoots is still set in small caps in JR (visible in the abstract on jr-p01.png; the running heads use NimbusSanL-Bold 'JACOBIROOTS'). The 'no longer small caps' suggestion from text extraction is refuted. En dashes in 'Gauss–Jacobi' were replaced by hyphens in both refined PDFs (confirmed; OI-12).

### cross (18)

- Titles and authors agree. OPM [47] gives JR's exact title; JR [30] gives OPM's title (sentence case, without the subtitle). Both list Tamaz Vashakmadze and Revaz Chikashua. The 2013 proceedings appear as 'Rezo Chikashua' in both, as published, and the thesis citations agree.
- Software references agree: JR [7] and OPM [3] have the same title and author. The tags were checked in git: v1.0.1 = 7522b27d…, v1.0.2 = 16e13b01…, v1.0.0 = 19177d7. main.cpp is byte-identical to 5fb6e43 in both tags. v1.0.1→v1.0.2 changes no native, sweep or Linux record; it adds only the quiet route-S session, windows/unit-tests.log and paper_tables. This matches JR §12.
- The 40-run composition agrees in both drafts: 16 complete rules with weights, 16 selected pairs, 2 root-only runs, 5 fixed-scale runs, 1 natural failure, recorded on Windows as 36 + 4 runs.
- Table 5 is identical in both drafts. All 401 numeric and status tokens match: n, α, β, d, mode, status, r_x, R_w, time and memory.
- The checker totals agree: 20,383 nodes and 19,368 weights; 20,369 index proofs; 39,726 rounding decisions; 39,751 containments; 39,711 confirmed claims; 15 unclaimed DNC weights, 5 of them misrounded; 14 weak-status lines in 4 runs; 526 Arb Gauss-Legendre comparisons. The DNC stderr confirms 5 named and '15 more' undecided weights.
- The log-gamma path and sweep figures agree: 25 runs with 16,837 weights; 105 pairs, 101 verified, 4 refused; 451 runs (431 passed, 20 refused); 36 closed-form and 69 log-gamma pairs; 2,017 weights; n∈{3,8}, d∈{30,100}. All match normalization-sweep.json.
- The regression and verifier counts agree: 91 unittest cases, about 19 s; 248 runs, 708 root checks, 62 reflection checks, 112 weight runs, 336 weights split 168/140/28; 139 tooling tests, with 3 skipped on Linux (workflow-run.log line 339).
- The Linux reproduction details agree: run 37643705397 on v1.0.0, Ubuntu 24.04, GCC 13.3.0, GMP 6.3.0, MPFR 4.2.1, python-flint 0.9.0; Linux timings are not used.
- The Windows platform details agree: GCC 15.2.0 -O3, GMP 6.3.0, MPFR 4.2.2, i9-11900K, 32 GiB, the same SHA-256 8db53f0b…, Python 3.14.0, python-flint 0.9.0, FLINT 3.6.0.
- The long-run ranges are identical (28.5-29.1, 33-38.9, 229-258, 54.3-71.5, 43.6-50.5, 49.3-64.5 s), as are the four-sample medians (28.8, 33.1, 234, 62.9, 45.3, 59.0 s).
- The statuses, their precedence and exit codes 0/1/2 agree. Both drafts describe the refusal before nodes are computed, out-of-range weights printed as undecided, the -o file written only for certified runs with five extra digits, and weights never computed before indices are proved.
- The precision rules agree: T = max{D+32, 32+2 bitlen n} + χ, plus 2 bitlen n for complete-rule weights; the χ/g formulas are algebraically identical (κ − trunc((ν_min−1)/2) − 7 − bitlen n); B = T+64; P = max(e_ρ,0)+64+4 bitlen n; counts at c±2ρ, then c±3ρ at 2P; tie counts at P, 2P, 4P, 8P, then the integer sequence within 2^24 bits (n≤15694 at d=100, n≤1673 at d=1000); retries of 64/128/256 bits; 40 Newton corrections; the 100/300 bracket-search iterations. sturm_prec is at main.cpp line 533-535.
- The weight paths agree in both drafts: the product formula with K' = 4^{n−1}K and the endpoint bounds (31)/(54); the selected-weight bound (35)/(58) with η±; the gap search starting at 64ρ, halved at most four times, never below 4ρ, with counts at P/2P/4P; the Bruns-bracket gap; normalization branches at 2^16, the {1, π, √2} constants, the log-gamma minimizer bracket and the 0.58 bound; caps of ±2^24.
- The limitation statements agree. The β=0 refusal threshold is 1.68·10^7 in OPM and about 1.7·10^7 in JR. My scratch build ran the natural failure α=10^400, β=α+1, n=5: NOT_CERTIFIED at d=20 and COMPLETE_ENCLOSURE at d=100. It also ran α=0, β=−1+10^−300, n=10 at d=100: COMPLETE_ENCLOSURE. This matches OPM's explicit claims and JR's general statements.
- The comparison data agree. All 24 L/G process times (JR J_p/A_p and OPM JR-process/Alt-process) match. The baseline is 12.6 ms. 32 cases agree digit for digit (24 L/G + 8 S). Route S takes 12-13/16/19 passes. JR's claim that the earlier S session gave the same ranking was checked against compare-single and is correct. OPM's 0.14 s maximum for exact checks and its 0.1-1.5 s route-S excess match the data.
- JR §8.1's description of Supplement S1 (48 cases; 216 residual enclosures; 216 enclosures per weight path; standard-library replay) matches OPM §9.3 and Table 4.
- Repository availability is stated the same way in both drafts ('access to the recorded snapshot is required'). Note that rezochika/JacobiRoots is still private, so this is a shared submission concern, not a contradiction between the drafts.
- The JacobiRoots small capitals in JR are retained (visual check, p.2).

### visual-opm (14)

- All 35 pages read; no '??' references, no missing glyphs (no U+FFFD), all fonts embedded (Type1)
- No overfull lines on portrait pages (scan of every line bbox vs 62.0–532.9 pt text block; lines ending at about 534.8 pt are microtype punctuation protrusion)
- Lines that look narrower are microtype font expansion (sizes 10.8–11.02 pt), the same as in v5, not a font-size error
- Equation numbering is sequential (1)–(79) with (A.1)–(A.2) in Appendix A; no gaps, duplicates, or misordering
- Landscape pages 3, 25, 26, 29 carry /Rotate 90 and rotated running heads, matching the v5 practice (v5 pages 3, 24, 25, 28)
- Running head: 'Vashakmadze and Chikashua' / 'Orthogonal-polynomial methods' on every page after the title page, including landscape pages ('· v5' removed consistently)
- The v5 Table 6 caption problem is fixed: the S* caption and body are upright, with no italic run after the asterisk; table entries match v5
- Table 1 last row now states the weight exponent caps ±2^24 (Section 5.7); table layout intact
- All references [1]–[47] are cited in the text; [47] is cited on p2 and p33 as the standalone article
- Reference page ranges ('1164–1166', '221–230', etc.) keep en dashes; the v5 [37] 'Industrial; Applied' error is fixed to 'and'; the v5 [33] doubled 'vol. 23' is fixed; [5] 'september' is capitalized
- Float placement is improved over v5 (v5 had 352 pt and 371 pt blank page ends on p27/p34); remaining partial-page gaps on p28 (about 123 pt) and p30 (about 150 pt) are caused by the landscape Table 6 and Table 7 and are acceptable
- The '%' glyph is the normal TeX Gyre Termes percent sign, not a substitution
- The 'Gauss-rule computation' hyphen on p4 is a correct compound-adjective hyphen
- Hyperlinks: 125 link annotations; external URIs resolve to the printed URLs (dlmf, flintlib, gmplib, mpmath, mpfr, arXiv DOI, GitHub v1.0.1 tree)

### visual-jr (10)

- JacobiRoots is still set in small capitals in all prose and table occurrences: abstract (p1), §1 (p2), Table 4 header (p21), Table 7 (p26), §10.2–§10.3 (p27–p28), Table 8 caption (p28), §11 (p29), §12 (p30). The scouting claim of lost small caps is refuted. The title, the running head (all caps) and ref [7] use plain caps by design.
- No '??' or unresolved references: zero occurrences in jr_mu.txt, and none seen on any of the 32 page images.
- Equation numbers (1)–(35) are sequential, with no gaps or duplicates (pp. 2–15). Equation references used in the text (e.g. (16), (20), (26), (28), (31), (34), (35)) resolve to the right displays.
- No missing glyphs: no U+FFFD in the text, and none visible on the pages (Szegő, Pélissier, Lefèvre, Brzeziński, für, ≤, ±, † and π all render). Fonts are embedded: TeXGyrePagellaX, NewPX, Inconsolatazi4 and NimbusSans.
- Running heads appear on all pages after p1 (JACOBIROOTS / current section; 'References' on pp. 31–32), and the folios read 1/32 to 32/32. Page 17's head '7 Implementation' while the page opens in §6.4 is standard LaTeX last-mark behaviour, the same as in the designed draft.
- Route-S panel (Table 8, p29): all eight S rows (n, d, k, J_b, A_i, J_p, A_p) match the route-S edit package §1.1 exactly, there is no s.d. entry, and the caption carries the S definition and session baseline wording.
- Table 5 (pp. 23–24): the stacked α/β cells, † marks and thin-space-grouped k values (250 000, 500 000, 5 000 000) render correctly. All tables fit within the text width; no overfull table or code line (the §12 command blocks end well inside the margin).
- Bibliography page ranges and compressed citation ranges kept their en dashes (e.g. 276–292, [12–15], [12–14]).
- Section numbering 1–12, the subsection numbering, and Algorithms 1–4 headings are consistent. Definition 2.1, Lemma 5.1, Remark 5.2 and Propositions 5.3–6.3 display correctly in shaded boxes.
- The §8.1 citation '[30, Section 9.3]' points to the right place: the refined OPM §9.3 is 'Independent reimplementation of the certificate formulas' (Supplement S1).
