# JR: fixes to the refined draft

"JacobiRoots: Certified Gauss-Jacobi Nodes and Weights for Rational Parameters"

*2026-10-17. These edits apply the 2026-10-16 review of the refined drafts ([docs/audits/2026-10-16-refined-drafts-review.md](../../audits/2026-10-16-refined-drafts-review.md)) and the authors' decisions to the LaTeX source rebuilt from the refined PDF. Port them into the real article source; the exact text changes are in `fixes.patch` and in the word diff at the end.*

## Decisions applied

1. **Dashes.** Every dash is a plain hyphen: name pairs (Gauss-Jacobi), numeric, section and page ranges, citation ranges and the title separator. The PDF text has 0 en dashes and 0 em dashes; the only U+2212 characters are math minus signs. natbib is patched so that compressed citation ranges print "12-15".
2. **Supplement S1** now exists (`reproducibility/formulation_audit/`) and is described as built: 48 cases, 216 residual enclosures at B = 256 around reference brackets of width at most 10^-200, 432 endpoint counts, 216 enclosures per weight path, 216 roundings at d = 30, 432 moment inclusions, 0 failures, largest rho 3.07e-76; Python 3.14.0, SymPy 1.14.0, mpmath 1.3.0; SHA-256 manifest. It is supplied with the article as supplementary material.
3. **Licence and access.** "The software is released under the MIT licence. The source-and-evidence snapshots are available to reviewers on request; a public archive with a DOI will accompany publication."
4. **Author information.** Marked placeholders for affiliations, addresses, e-mail, ORCIDs, corresponding author, funding and competing interests.
5. **Route S.** The unattested clause that no other benchmark was running was removed; the 10% load gate stays.
6. **Consistency with the other draft.** Matching overlap disclosures, word-for-word identical AI-use statements, consistent route-S status statements.

## Verification

- Compiles with Tectonic (XeTeX) without errors; 33 pages (refined baseline: 32).
- Numbering unchanged: all 138 section, equation, table, result, algorithm and citation labels have the same numbers as the refined baseline (aux-file comparison, 0 differences).
- Dashes: 0 en dashes (U+2013), 0 em dashes (U+2014) and no other U+2010-2015 characters in the PDF text.
- Each of the 42 edits is grounded in `main.cpp`, the saved evidence or the decisions above, and was checked by an independent reviewer, who corrected 1 of them. An assembler checked the whole draft and a final cross-check compared it with the other draft.

## Changes by section

### Title block, abstract, Section 1 (`d01.tex`)

1. **JR section 1.2 'Origin and scope', third sentence (d01.tex line ~49)** (cross-1, EV-1, OI-1, VJR-2, NOPM-1, NJR-1, algo-jr-4, port-jr-15)
   - New text: `A companion report by the same authors \cite{r30} develops the boundary-value discretizations and Galerkin pencils. It also describes the present implementation and reports the same 40 native runs, checker totals and normalization sweep from the earlier evidence snapshot v1.0.1, together with an exploratory selected-node timing session that is not used here. The present article is the standalone account of the software; its additional material is the load-gated route-S comparison of Section~\ref{sec:10} (evidence tag v1.0.2). The general-rational implementation, ... (rest unchanged, including ...`
   - Basis: User decision 6 mandates review section 1 item 1 text (docs/audits/2026-10-16-refined-drafts-review.md line 43), used verbatim with plain hyphens. Facts: OPM v01.tex line 30 states the shared implementation and native evidence; review section 5 confirms 401/401 identical Table 5 tokens, same checker totals and sweep (105/101/4); OPM is tied to snapshot v1.0.1; OPM Table 6 S* rows are the earlier loaded route-S session that JR does not use (finding OI-7, consistent with 'exploratory ... not used ...
2. **JR title block, below the author line (d01.tex lines 11-17)** (OI-5, VJR-15)
   - New text: `{\sffamily...Tamaz Vashakmadze\ \ and\ \ Revaz Chikashua\par} \vspace{3pt} {\sffamily\fontsize{8.6}{11}\selectfont\color{d01meta}Tamaz Vashakmadze: [Affiliation, address, e-mail and ORCID to be added]\\ Revaz Chikashua: [Affiliation, address, e-mail and ORCID to be added]\\ Corresponding author: [to be added]\par} \end{flushleft} \vspace{16pt}`
   - Basis: User decision 4 (clearly marked placeholders for affiliations, corresponding author with e-mail, ORCIDs in the title block). No factual content added; the gap before the rule was reduced from 27pt to 16pt to absorb most of the three added lines. Rendered: page 1 shows the placeholders in the grey meta color under the author names; Section 1 still starts on page 1.

### Section 2, Table 1 (`d02.tex`)

1. **JR §2.1, output-format sentence (line 24)** (port-jr-3)
   - New text: `A node line has the form \texttt{root[k] = \mbox{X\ \ radius} <= r}; a weight line has the form \texttt{weight[k] = \mbox{W\ \ radius} <= r}`
   - Basis: main.cpp:1572, 1587 and 1599 print '%s radius <= %.2RUe' with two spaces before 'radius'. The \mbox keeps exactly two monospace advances, so justification cannot stretch the gap. Measured in the rebuilt PDF: X to r gap = 13.95 pt = 3 x 4.65 pt, i.e. the character plus two spaces.
2. **JR §2.2, codeblock listing of 'JacobiRoots -n 2 -a 7/10 -b -1/2 -d 1 -w' (lines 36-39)** (port-jr-3)
   - New text: `root[0] = 0.3 radius <= 5.01e-02 / weight[0] = 9e-01 radius <= 3.51e-02 / root[1] = -0.8 radius <= 2.15e-02 / weight[1] = 2e+00 radius <= 4.94e-01 (two spaces before 'radius' on all four lines)`
   - Basis: cat -A of reproducibility/results/2026-10-07-windows/runs/tie-n2-d1.stdout.txt shows 'root[0] = 0.3 radius <= 5.01e-02' etc. with two spaces; main.cpp:1572/1587/1599. Rebuilt PDF glyph origins confirm 3 advances (12.75 pt = 3 x 4.25 pt) between the last value character and 'r'.
3. **JR Table 1 (Run statuses), tabular column specification (line 50)** (port-jr-5, VJR-5 (Table 1 part only))
   - New text: `\begin{tabular}{@{}l l >{\raggedright\arraybackslash}p{7.3cm} r@{}}`
   - Basis: Typography fix ported from the aligned rebuild (alignment.patch d02, finding cross_doc-16). Re-render (agents/fix/d02/d02-p02.png) shows ragged-right cells with no stretched gaps and no hyphenation such as 'certi-fied', 'con-tains'; the array package is loaded in preamble.tex:31. No content change.

### Section 3 (`d03.tex`)

1. **Section 3.2, eq. (11) (d03.tex line 51)** (algo-jr-2, port-jr-4, VJR-8)
   - New text: `(J_n-xI)y(x)=-\frac{q_n(x)}{b_1\cdots b_{n-1}}e_{n-1},`
   - Basis: The sentence continues after the display with a lowercase 'where e_{n-1} is the last column ...' clause, so the display has to end with a comma. The aligned source d03.tex:51 and CHANGES-designed.md line 57 both record the comma. Compiled tests/d03_test.tex to build/d03-fix/d03_test.pdf and rendered the spot at 200 dpi (agents/fix/d03/eq11-p02-clip.png): the display now ends 'e_{n-1},' and is followed by 'where'.

### Section 4 (`d04.tex`)

1. **d04.tex line 109, Section 4.4, last paragraph (refined p. 8)** (NJR-8, VJR-9, algo-jr-3 (status-name part, p. 8 only))
   - New text: `at $d=200$ ends \mbox{\texttt{DIGITS\_NOT\_CERTIFIED}} after all three.`
   - Basis: DIGITS_NOT_CERTIFIED is a single status string printed by the program (it appears in C:/Users/rezoc/CLionProjects/JacobiRoots/main.cpp). \texttt allows breaks at \_, and the refined p. 8 split it as 'DIGITS_NOT_ / CERTIFIED'. The \mbox keeps it on one line. Compiled tests/d04_test.tex to build/d04-fix/d04_test.pdf with no errors and no overfull or underfull boxes in the log. In the render (agents/fix/d04/d04-p02-clip.png), DIGITS_NOT_CERTIFIED sits whole at the start of a line. The text is uncha ...

### Section 5 (`d05.tex`)

1. **Section 5.3 (sec:5.3), paragraph after the proof of Proposition 5.4 (chunk line 108)** (algo-jr-1, NJR-2, port-jr-2)
   - New text: `If either ordinary count is undetermined, both are retried once at $c\pm3\rho$ with twice the precision; otherwise decided counts with the wrong indices fail immediately. Counts still undetermined after the retry also fail.`
   - Basis: main.cpp:540-552 sturm_isolates: each attempt computes both counts via sturm_counts(co,{s_hi,s_lo},P<<attempt,above) with w=(2+attempt)rho; the decision ok=(above[0]==l && above[1]==l+1) is taken only when both counts are >=0, otherwise both points are recomputed at 3rho with 2P; after the second attempt ok stays false. sturm_counts marks each point -1 independently (main.cpp:512). Text restored to the aligned d05.tex:108 wording.
2. **Section 5.3 (chunk line 108): status identifiers** (NJR-8, VJR-9, algo-jr-3 (status-name part only))
   - New text: `Success is reported as \mbox{\texttt{ISOLATED\_BY\_BRUNS}} or \mbox{\texttt{ISOLATED\_BY\_STURM}}.`
   - Basis: Typographic: \texttt with \_ allows a break at underscores (refined p.11 broke 'ISOLATED_BY_ / STURM'); \mbox keeps the printed status string whole. Rendered agents/fix/d05/retry-p03-clip.png: both names whole on one line; only an underfull hbox (badness 1454) in the test wrapper, no overfull line.
3. **Remark 5.2 (thm:5.2), chunk line 63** (NJR-8, VJR-9)
   - New text: `The reported \mbox{\texttt{NOT\_CERTIFIED}} outcome`
   - Basis: Same preventive protection of a program status string against a break at its underscore (consistency with the other status names); rendered agents/fix/d05/nc-p02-clip.png shows it whole at line end.

### Section 6 (`d06.tex`)

1. **Section 6.1, paragraph after 'This setup can dominate high-precision runs.' (refined p.13; test PDF p.1), last sentence** (NJR-3)
   - New text: `Evaluating a dyadic argument only once would save one of these calls; this was not implemented or measured.`
   - Basis: main.cpp lngamma_enclose (lines 707-719 of the pinned main.cpp): mpfr_set_q(al,a,RNDD) and mpfr_set_q(ah,a,RNDU), then each monotonic branch calls mpfr_lngamma twice (lo and hi) even when al==ah (dyadic argument such as 3/4); the crossing branch calls it four times. No single-evaluation path exists in the code, so the new sentence states only the possible saving and that it was not implemented or measured (the finding's corrected text).
2. **Section 6.5, last sentence (refined p.17; test PDF p.5)** (NJR-8, VJR-9, algo-jr-3)
   - New text: `These outcomes are distinguished in the weight lines under \mbox{\texttt{WEIGHTS\_NOT\_CERTIFIED}}, subject to the precedence in Table~\ref{tab:1}.`
   - Basis: The program prints the status string WEIGHTS_NOT_CERTIFIED as one token; \mbox prevents the line break at an underscore. Rendered check (agents/fix/d06/d06b-p05-clip.png): the name now sits whole at the start of a line, no overfull box in the log.

### Sections 7-8, Tables 2-4 (`d07.tex`)

1. **Section 8.1, last paragraph (refined p.20)** (OI-3, NJR-1, EV-2, cross-1, EV-1, OI-1, VJR-2, algo-jr-4, port-jr-15)
   - New text: `Supplementary material S1, supplied with this article and also described in \cite[Section~9.3]{r30}, contains an additional small-order formulation audit. Its exact cardinal-polynomial integrals check normalized weights, and its exact rational witnesses, with a SHA-256 checksum manifest, can be replayed with the Python standard library alone. The 48 parameter-order cases cover 216 residual enclosures at $B=256$, 216 enclosures from each weight path, 216 node-rounding decisions at $d=30$ and 432 moment inclusions; no check fails. This audit ... (rest unchanged)`
   - Basis: User decision 2 (S1 supplied with this article, also described in [30, Section 9.3]; no untagged repository path cited). Facts from reproducibility/formulation_audit/README.md and from re-running replay_formulation_witnesses.py today (stdlib only): cases 48, residual_enclosures 216 (B = 256 per README), product/selected weight enclosures 216/216, rounding_decisions_d30 216, moment_inclusions 432, failures 0, SHA256SUMS ok, RESULT: PASS. 'archived' (EV-2) replaced by 'exact ... with a SHA-256 che ...
2. **Table 4 column specification** (port-jr-6, VJR-5)
   - New text: `\begin{tabular}{@{}>{\raggedright\arraybackslash}p{81.9pt}>{\raggedright\arraybackslash}p{168.4pt}>{\raggedright\arraybackslash}p{177.5pt}@{}}`
   - Basis: Restores the aligned-rebuild ragged-right fix (CHANGES-designed d07-15, audit cross_doc-16). Column widths kept as in the refined layout. The rendered Table 4 now has even spacing and no word breaks ('Szegő derivative formula using the', 'Boundary count, then exact standard').
3. **Table 3 caption** (VJR-12)
   - New text: `satisfies $\lvert\log\Gamma(a)\rvert<2^{L(a)}$`
   - Basis: Typography only: \lvert is an Open atom, so the thin space before \log goes away. Checked in a 300 dpi crop: the bars now match. The math is unchanged.
4. **Section 7.3, last paragraph** (VJR-11, algo-jr-3 (apostrophe part), port-jr-14 (apostrophe part))
   - New text: `the C++ library's vector size limit`
   - Basis: \textquotesingle produced the straight typewriter tick; a plain TeX ' gives the body-font apostrophe used elsewhere. The render now shows a typographic apostrophe in 'library’s'.

### Section 9, Tables 5-6 (`d08.tex`)

1. **Table 5, complete-rule row n=3000, (1/3,-1/4), d=100, time cell (chunk line 60)** (EV-10, NJR-11 (1), port-jr-1)
   - New text: `3000 & \deightab{1/3}{-1/4} & 100 & all & CE & $5.00\cdot10^{-101}$ & $4.91\cdot10^{-100}$ & $33.0^{\dagger}$ & 9.3\\`
   - Basis: reproducibility/results/2026-10-07-windows-repeats/native-results.json, gen-3000-d100: wall_s 33.0305, 33.0439, 33.0582 (wall_min_s 33.0305); the original run in 2026-10-07-windows is 38.926. The minimum at three significant digits is 33.0, which matches the text ('33.0 seconds at n=3000', '33.0-38.9') and the other daggered cells (28.5, 54.3, 43.6, 49.3). Rendered output shows '33.0†'.
2. **Section 9.2, paragraph 'The six long-run ranges ...', second and third sentences** (NJR-4)
   - New text: `The corresponding medians of the four samples per case are, in the same order, 28.8, 33.1, 234, 62.9, 45.3, and 59.0 seconds. Each combines the original run with its three recorded repeats; these medians are not new measurements, and Table~\ref{tab:5} retains its marked minima.`
   - Basis: Wording-only fix; the numbers are unchanged. Recomputed: gen-1000-d1000 samples {28.943 (original), 28.728, 29.133, 28.486} give median 28.84 and min 28.49; gen-3000-d100 samples {38.926, 33.030, 33.044, 33.058} give median 33.05 (printed 33.1) and min 33.03 (windows and windows-repeats native-results.json). The finding's verifier recomputed all six (28.84, 33.05, 234.36, 62.88, 45.30, 59.02). Only one of the four samples per case is an original run, which the new wording now says.
3. **Group-row macro \deightgrp (chunk line 3), used for the Table 5 panel rows** (VJR-13)
   - New text: `\providecommand{\deightgrp}[1]{\rowcolor{jrhead}\multicolumn{9}{@{}l@{}}{\itshape #1}\\}`
   - Basis: Layout fix measured at 300 dpi on the test build. Before, the panel-row shading ended at x=2084 px against x=2109 px for the shaded data rows ('Inputs without weights', 'Failure outcomes' vs the '219.3' and '462.7' rows). After, all rows end at 2109 px and all start at 371 px. No text changed.
4. **Table 5 longtable \endhead, continuation caption** (VJR-13)
   - New text: `\endfirsthead \hiderowcolors\caption[]{Native runs (continued).}\\ \showrowcolors \toprule`
   - Basis: Before, \rowcolors painted the continuation-caption row: the pixel right of 'Native runs (continued)' was (246,248,248), a grey box across the table width. After it is (255,255,255). The header row keeps its explicit \rowcolor{jrhead}, the alternation of the data rows is unchanged, and pagination is identical (5 pages, same page starts).

### Sections 10-12, Tables 7-8, Declarations (`d09.tex`)

1. **§10.1, Table 7 tabular column specification** (VJR-5, NJR-6, port-jr-7, VJR-7)
   - New text: `\hspace*{-\tabcolsep}\begin{tabular}{>{\raggedright\arraybackslash}p{4.27cm} >{\raggedright\arraybackslash}p{5.15cm} >{\raggedright\arraybackslash}p{5.98cm}}`
   - Basis: Restores the aligned rebuild's ragged-right columns (CHANGES-designed.md:287; aligned d09.tex:20). Render check: the stretched gaps ('Generic exact-', 'User-written counts') and the splits 'in-dexed'/'preci-sion' are gone. The float already sits after the first §10.1 paragraph with [htbp], so it was not moved. In a full build of main.tex today, Table 7 lands on p.26 below the §10 heading and the §10.1 paragraph, no longer above §9.4.
2. **§10.1, Table 7, row 'Arb selected-node route S', third cell** (cross-4)
   - New text: `One pair without all nodes; explicit rounding in user code; exact node-tie test only for $n\le 2000$; no weight-tie resolver.`
   - Basis: compare_arb.py (v1.0.2) docstring: 'a weight on a rounding boundary is never decided, and a node on one only for n <= 2000, where arb_reference evaluates P_n exactly'. arb_reference.py:67 sets EXACT_N_MAX = 2000, and line 1336 runs the exact tie test only when n <= EXACT_N_MAX. The new cell agrees with §10.3 ('neither ... route S has an exact weight-tie resolver').
3. **§10.2, second-boundary paragraph** (OI-6)
   - New text: `The route-S session gated each run at 10\%; its recorded load was 6.2-25.0\%.`
   - Basis: USER DECISION 5. In results/2026-10-07-windows-compare-single-quiet/compare-arb.json, settings.load_threshold = 10.0 and run_busy over 78 samples spans 6.2 to 25.0 (re-checked). No field in the saved data records the absence of other benchmarks.
4. **§10.3, route-S paragraph, sentences 2-3** (OI-6, OI-7, cross-8)
   - New text: `Its rows in Table~\ref{tab:8} come from a later session with a 10\% load gate before each run (Section~\ref{sec:10.2}). An earlier session that overlapped another benchmark, reported as exploratory in \cite[Table~6]{r30}, is not used;`
   - Basis: USER DECISION 5 drops the 'no other benchmark' clause. The pointer to [30, Table 6] (OI-7/cross-8, decision 6) is grounded in OPM v09.tex: the Table 6 caption says 'S* rows were collected under concurrent load and are exploratory'. The loaded session (compare-single) predates the quiet session (generated 2026-10-07 22:06 UTC), so 'later' holds. The verifiers recomputed 'same ranking in all eight cases'. Renders as '[30, Table 6]'.
5. **§10.3, paragraph 'At high precision and low degree'** (NJR-9, port-jr-11)
   - New text: `which start after normalization (Section~\ref{sec:7.1})`
   - Basis: The statement 'The summary timers newton= and certificate= start after normalization' is in §7.1 (d07.tex \label{sec:7.1}). Aligned d09.tex:102 used sec:7.1.
6. **Table 8 caption** (VJR-4)
   - New text: `L: Arb Gauss-Legendre; G:~author-written FLINT isolation plus Arb weights;`
   - Basis: Typesetting only: a tie keeps 'G:' with its definition. Render check: line 2 of the caption now begins 'G: author-written'.
7. **Table 8 rows L 10^6/50 and S 10^5/50, 10^6/30, 10^7/20** (VJR-4, EV-10, NJR-10, port-jr-10)
   - New text: `$k=250\,000$ ... $k=50\,000$ ... $k=500\,000$ ... $k=5\,000\,000$`
   - Basis: The v1.0.2 paper_tables index_k() groups indices above 9999 with \, (EV-10 regenerated this), and Table 5 prints k = 250 000 etc. The values are unchanged. k=5000 and k=2500 stay ungrouped, as the formatter prints them.
8. **Table 8 longtable body (all data rows except the last row of each panel)** (VJR-4, NJR-7)
   - New text: `data rows inside a panel end with \\* (28 rows). Only the last row of each panel keeps \\, so longtable can break only before a panel header.`
   - Basis: Layout only: no content change. Chunk test and full main.tex build both show the break before the 'Route S' panel, with no panel split and no unlabeled continuation rows (full build p.28/29).
9. **Paragraph after Table 8 ('Exact ties require additional care')** (EV-7)
   - New text: `In a separate harness test, route G can obtain the exact ball $[1/4,1/4]$ and then decide the one-place result 0.3; whether it does depends on its isolation path.`
   - Basis: The only source for the outcome is the comment at compare_arb.py:39-41 ('only if real_roots happens to return the exact dyadic ball (FLINT 3.6.0 does at 2176 bits ...)'). test_compare_arb.py accepts either branch, and unit-tests.log:71 shows only 'ok'. python-flint is not installed locally, so the run could not be repeated. The softened wording matches what the code guarantees.
10. **§12, paragraph 1** (port-jr-12, NJR-11)
   - New text: `the Windows log of the 139 verification-tool tests (Section~\ref{sec:8.3}), and the revised table formatter`
   - Basis: The 139 tests are described in §8.3 (d07.tex \label{sec:8.3}). Restores the aligned d09.tex pointer.
11. **§12, paragraph 1, end** (VJR-3, EV-3, OI-4, OI-9)
   - New text: `The repository location is {\urlstyle{same}\url{https://github.com/rezochika/JacobiRoots}}; access to the recorded snapshot is required to replay the native experiments. The software is released under the MIT licence. The source-and-evidence snapshots are available to reviewers on request; a public archive with a DOI will accompany publication.`
   - Basis: USER DECISION 3 (verbatim text). `git show v1.0.2:LICENSE` begins 'MIT License / Copyright (c) 2026 Revaz Chikashua'. The repository, tag and commit identification is kept. The wording matches OPM v10.tex Data and code identification and JR [7] (d10.tex).
12. **§12, paragraph 2, end** (NJR-1)
   - New text: `This identifies the tested snapshot rather than implying that every later script or release has undergone the same run. The small-order formulation audit cited in Section~\ref{sec:8.1}, with its exact witnesses and their SHA256SUMS checksum manifest, is supplied with this article as supplementary material S1; it is not part of the evidence tag.`
   - Basis: USER DECISION 2 and NJR-1 option (a). reproducibility/formulation_audit/README.md lists audit_formulation.py, replay_formulation_witnesses.py, formulation_witnesses.json.gz and SHA256SUMS (manifest present, 3 entries). The NJR-1 verifier found that `git ls-tree v1.0.2` has no formulation/witness files, so 'not part of the evidence tag' holds. No untagged repository path is cited.
13. **Use of AI-assisted tools** (OI-8, cross-10)
   - New text: `Claude Code (Anthropic) assisted the general-rational software extension, the certified weights, the regression and verification suites, the Arb reference checker, the measurement tooling, the code-to-manuscript audit and proposed manuscript revisions, under the second author's direction. ChatGPT (OpenAI) assisted mathematical drafting and review, source analysis, formulation-audit and verification-code preparation, manuscript integration and editing.`
   - Basis: USER DECISION 6 calls for the OI-8 text, used here. The full paragraph is now word-for-word identical to the OPM statement in v5/chunks/v10.tex:45 (checked). The Jenni AI, responsibility and authorship sentences are unchanged.
14. **End of chunk, after 'Use of AI-assisted tools'** (OI-5)
   - New text: `\subsection*{Funding} [To be added.] \subsection*{Competing interests} [To be added.]`
   - Basis: USER DECISION 4: clearly marked placeholders next to 'Use of AI-assisted tools'. The headings follow the JR \subsection* style, and the bracketed text matches the OPM v10.tex placeholders '[To be added.]'.
15. **tests/d09_test.tex (test wrapper only)** ()
   - New text: `added \dninefakelabel{sec:7.1}{7.1}\dninefakelabel{sec:8.1}{8.1}\dninefakelabel{sec:8.3}{8.3}\dninefakecite{r30}{30}`
   - Basis: Needed so the new cross-references and citation resolve in the standalone chunk test. The test compiles with no undefined references (output build/d09-fix/d09_test.pdf, 6 pages).

Reviewer corrections:
- Section 12, S1 identification sentence: the editor wrote 'with its exact witnesses and their SHA256SUMS checksum manifest'. That says the manifest covers only the witnesses, but SHA256SUMS (reproducibility/formulation_audit/SHA256SUMS) lists all three files: audit_formulation.py, replay_formulation_witnesses.py and formulation_witnesses.json.gz. The sentence also said 'cited in Section 8.1', but d07 Section 8.1 describes the audit rather than citing it. I changed it to 'The small-order formulation audit described in Section~\ref{sec:8.1}, with its scripts, exact witnesses and SHA-256 checksum ...

### References (`d10.tex`)

1. **d10.tex, all bibliography page ranges: refs [1],[2],[3],[4],[8],[9],[12],[13],[14],[15],[16],[18],[19],[20],[21],[24],[25],[26],[27],[31] (20 lines)** (VJR-1 (adapted to user decision 1: hyphens, not en dashes), OI-12 (dash part, adapted))
   - New text: `276-292, A1008-A1026, 2019-2051, 297-306, 116-149, 150-160, A668-A693, 1391-1419, B289-B316, 1420-1438, 221-230, A652-A674, 1281-1292, C726-C747, 303-310, 253-267, 287-449, 110-128, 114-124, 1164-1166`
   - Basis: User decision 1 (plain hyphen-minus for every dash, including bibliography page ranges). Name pairs in titles (Gauss-Jacobi, Gauss-Legendre) were already hyphens and are left as is. PyMuPDF count on the rebuilt PDF: 0 U+2013, 0 U+2014; grep finds no '--', '---', en/em dash or \textendash/\textemdash in the chunk.
2. **Ref [6] Chikashua 2009 (d10.tex lines 41-42)** (VJR-14 ([6]))
   - New text: `\newblock Master's thesis, Ivane Javakhishvili Tbilisi State University. \newblock Supervisor: Tamaz Vashakmadze.`
   - Basis: Duplicated 'Master's thesis' and year (2009 already stated after the author); verified on jr-p31 and in the source. Fix text from VJR-14.
3. **Ref [7] JacobiRoots repository (d10.tex lines 44-50)** (VJR-3, EV-3, user decision 3)
   - New text: `{\raggedright Revaz Chikashua. 2026. ... \newblock \mbox{\url{https://github.com/rezochika/JacobiRoots/tree/v1.0.2}}. \newblock Evidence tag v1.0.2, commit 16e13b01d27676444d7e459a5ba61d215b9013ae; numerical source commit 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9. \newblock Released under the MIT licence. The source-and-evidence snapshots are available to reviewers on request; a public archive with a DOI will accompany publication.\par}`
   - Basis: User decision 3 (MIT licence, access on request, keep repository/tag/commit identification). `git show v1.0.2:LICENSE` in the JacobiRoots repo is the MIT License; `git rev-parse v1.0.2^{commit}` = 16e13b01d27676444d7e459a5ba61d215b9013ae and 5fb6e43 = 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9, matching the entry. Added the missing period after the URL (VJR-3). The item is set ragged-right inside a local group so the unbreakable URL and the long commit hashes no longer produce the stretched inter- ...
4. **Ref [21] Kobel, Rouillier, Sagraloff 2016** (VJR-14 ([21]))
   - New text: `Computing real roots of real polynomials .~.~.\ and now for real!`
   - Basis: Title ends in '!', so the added period gave double terminal punctuation '!.' (verified in source and on jr-p32). Rendered: 'and now for real! In Proceedings ...'.
5. **Ref [22] NIST DLMF** (VJR-14 ([22]))
   - New text: `\newblock Release 1.2.8 of 2026-09-15.`
   - Basis: The editors are already listed in full as the entry's authors; the repeated 'F. W. J. Olver et al., editors.' is redundant (VJR-14 fix). Release/date unchanged.
6. **Ref [27] Storck 1993** (NJR-11 (2), port-jr-13)
   - New text: `\newblock \emph{Interval Computations}, no.~4 (1993), 114-124.`
   - Basis: 4 is the issue number in the 1993 volume: docs/related-work.md:473 'Interval Computations 1993(4) 114-124'; aligned d10.tex had 'no.~4'; refined OPM [28] prints issue (4). Range set with a hyphen per user decision 1.
7. **Ref [30] Vashakmadze and Chikashua 2026 (companion report)** (cross-1, EV-1, OI-1, VJR-2, NJR-1, port-jr-15, OI-12 (repeated year), user decision 6)
   - New text: `\newblock Companion report, evidence snapshot v1.0.1; boundary correction, Galerkin pencils, predecessor symmetric-root experiments, and the JacobiRoots algorithm and native evidence shared with this article.`
   - Basis: User decision 6: the [30] annotation uses the review section 1 item 1 text (already hyphen-only). OPM refined p.2 and its [47] disclose that the two manuscripts share the JacobiRoots implementation and native correctness evidence; OPM's evidence snapshot is v1.0.1 (OPM p.2, title block). The duplicated '(2026).' after the year 2026 is removed (OI-12, VJR-2). Rendered and checked on p-p02.png.

### Whole-draft assembly and cross-check

- Preamble (designed/preamble.tex): after natbib, added etoolbox and the patch \patchcmd{\NAT@citexnum}{--\NAT@penalty}{-\NAT@penalty}{}{\PackageError{...}}. The patch succeeds (no error raised), and compressed citation ranges now print '12-15' and '12-14'. The baseline PDF had 22 U+2013; the fixed PDF has 0 U+2013, 0 U+2014 and 0 U+2012/U+2015 (PyMuPDF text). No source contains an en dash, em dash, '--' ligature in text, \textendash or \textemdash. The only '--' are math (eta^--sigma) and the verbatim command-line flags in the code blocks. The bibliography is a hand-written thebibliography, and ...
- JR section 8.1 (chunks/d07.tex): completed the S1 facts per user decision 2. The sentence now reads '216 residual enclosures at B=256 of reference brackets of width at most 10^{-200}, 432 reference-endpoint counts, 216 enclosures from each weight path, 216 node-rounding decisions at d=30 and 432 moment inclusions; no check fails'. All counts are grounded in reproducibility/formulation_audit/README.md. The d07 test wrapper compiles to build/d07-fix/d07_test.pdf.

### Final consistency edits

Made after the review rounds; where one overlaps an entry above, it amends that entry.

- **Section 1.2, overlap disclosure.** Now also names the shared route L and G comparison runs (Section 10) and calls the unused material "exploratory route-S timings". OPM Table 6 reports the same L and G runs as JR Table 8, so the earlier wording "an exploratory selected-node timing session that is not used here" was incomplete.
- **Reference [30] annotation.** Adds "route L and G comparison runs" to the material shared with this article.
- **Section 12, Use of AI-assisted tools.** Claude Code is now also credited with "the formulation audit of Supplement S1". The text stays word-for-word identical to OPM.
- **Section 8.1, S1 paragraph.** The cardinal-polynomial integrals are evaluated in exact rational interval arithmetic and give reference intervals, not exact values; the text now says that they check both normalized-weight enclosures (S1 verification of 2026-10-17).

## Not changed: needs the authors

- Real affiliations, addresses, e-mail addresses, ORCIDs, corresponding author, funding and competing interests (placeholders are marked with square brackets).
- Repository visibility: `github.com/rezochika/JacobiRoots` is still private, so the URLs in the references return 404 to the public. The text now says access is on request and a DOI archive will accompany publication; create that archive (Zenodo or Software Heritage) before publication and cite its DOI.
- AI-use statement: it still credits ChatGPT with "formulation-audit and verification-code preparation". Supplement S1 as now supplied was written with Claude Code; keep the ChatGPT clause only if it describes earlier work.
- Cover letter: disclose the companion manuscript to the editor.
- Layout: the three placeholder lines push Section 2 to page 3 and the PDF to 33 pages; Table 8 now breaks after the Legendre panel. Recheck once the real affiliations replace the placeholders.
- Optional: Section 12 could list the four S1 file names as OPM Section 9.7 does.

Findings that recommended restoring en dashes were overridden by decision 1. Findings listed under one chunk but located in another were applied in the chunk that holds the text.

## Word diff: refined draft to fixed draft

Generated from the two PDFs (`tools/textdiff.py`); running headers that moved between pages also show up as insert/delete pairs.

```text
original tokens 22885, rebuilt tokens 23303, similarity 0.9589

[insert] ...for Rational Parameters Tamaz Vashakmadze and Revaz Chikashua
   ORIG: 
   NEW : Tamaz Vashakmadze : [ Affiliation , address , e - mail and ORCID to be added ] Revaz Chikashua : [ Affiliation , address , e - mail and ORCID to be added ] Corresponding author : [ to be added ]
   then: ABSTRACT Certified Gauss - Jacobi nodes and weights

[replace] ...evaluated through special functions [ 31 ] .
   ORIG: The
   NEW : A companion report by the same authors [ 30 ] develops the
   then: boundary - value discretizations and Galerkin - pencil

[insert] .... The boundary - value discretizations and Galerkin
   ORIG: 
   NEW : pencils . It also describes the present implementation and reports the same 40 native runs , checker totals , normalization sweep and route L and G comparison runs ( Section 10 ) from the earlier evidence snapshot v1 . 0 . 1 , together with exploratory route
   then: - pencil material are documented separately [ 30

[replace] ...The boundary - value discretizations and Galerkin -
   ORIG: pencil
   NEW : S timings that are not used here . The present article is the standalone account of the software ; its additional
   then: material are documented separately [ 30 ] .

[replace] ...- value discretizations and Galerkin - pencil material
   ORIG: are documented separately [ 30 ]
   NEW : is the load - gated route - S comparison of Section 10 ( evidence tag v1 . 0 . 2 )
   then: . The general - rational implementation , acceptance

[delete] ...not reproduce the boundary - value experiments .
   ORIG: 2 Problem statement and output contract
   NEW : 
   then: Let α , β ∈ Q , α

[delete] ...= ( 49 / 66 ) μ0 ≈
   ORIG: 2 . 4932 . The exact tie 1 / 4 rounds to 0 . 3 at one decimal place ; even an arbitrarily narrow internal enclosure needs a displayed - value radius at least 0 . 05 . For α = β , parity gives ξn - 1 - k = - ξkand wn - 1 - k = wk . Only the m = ⌊ n / 2 ⌋ positive nodes are computed and printed . For odd n , the central node ξm = 0 and its weight are additionally printed in complete - rule mode with - w ; the central node has radius zero . In symmetric selected - node mode only 0 ≤ k < mis selectable . Reflection supplies the negative - node lines with the same radii , since Rdis odd . For unequal parameters all nodes are printed and any 0 ≤ k < nis selectable .
   NEW : 
   then: Table 1 . Run statuses . CE ,

[insert] ...w , or memory exhaustion . 2 .
   ORIG: 
   NEW : 4932 . The exact tie 1 / 4 rounds to 0 . 3 at one decimal place ; even an arbitrarily narrow internal enclosure needs a displayed - value radius at least 0 . 05 . For α = β , parity gives ξn - 1 - k = - ξkand wn - 1 - k = wk . Only the m = ⌊ n / 2 ⌋ positive nodes are computed and printed . For odd n , the central node ξm = 0 and its weight are additionally printed in complete - rule mode with - w ; the central node has radius zero . In symmetric selected - node mode only 0 ≤ k < mis selectable . Reflection supplies the negative - node lines with the same radii , since Rdis odd . For unequal parameters all nodes are printed and any 0 ≤ k < nis selectable . 2 .
   then: 3 Statuses and weaker guarantees Table 1 specifies

[insert] ...replace , these mathematical and implementation obligations .
   ORIG: 
   NEW : 3 Mathematical background
   then: We use the normalizations of the DLMF [

[replace] ...· · bn - 1 en - 1
   ORIG: .
   NEW : ,
   then: ( 11 ) where en - 1 is

[insert] ...weights do not establish the unnormalized result .
   ORIG: 
   NEW : 4 Candidate generation
   then: Candidates are produced by approximate pivot - count

[replace] ...ordinary index counts at c ± 2ρ .
   ORIG: Undetermined
   NEW : If either
   then: ordinary counts are retried once at c ±

[replace] ...counts at c ± 2ρ . Undetermined ordinary
   ORIG: counts
   NEW : count is undetermined , both
   then: are retried once at c ± 3ρwith twice

[insert] ...at c ± 3ρwith twice the precision ;
   ORIG: 
   NEW : otherwise
   then: decided counts with the wrong indices fail immediately

[insert] ...retries ( Section 4 . 4 ) .
   ORIG: 
   NEW : 6 Certified weights
   then: Weights are computed only after the node indices

[replace] ...the gamma minimum instead uses four calls .
   ORIG: These counts describe the recorded implementation ,
   NEW : Evaluating a dyadic argument only once would save one of these calls ; this was
   then: not a measured speedup from a proposed single

[replace] ...These counts describe the recorded implementation , not
   ORIG: a
   NEW : implemented or
   then: measured speedup from a proposed single - evaluation

[delete] ...describe the recorded implementation , not a measured
   ORIG: speedup from a proposed single - evaluation enclosure
   NEW : 
   then: . To limit the size of conversions to

[delete] ...GMP integer / rational arithmetic [ 17 ]
   ORIG: and MPFR floating - point arithmetic with prescribed rounding [ 10 ] . It is a command - line tool rather than a library ; its numerical interface is the printed output specified in Section 2 . 7 . 1 Structure and interface The source separates exact coefficients , binary64 starts , MPFR Newton refinement , dyadic residuals , index and rounding tests , weight enclosures , and the platform / driver layer . Exact coefficient
   NEW : 
   then: Table 2 . Command - line options .

[insert] ..., written only for a certified run .
   ORIG: 
   NEW : and MPFR floating - point arithmetic with prescribed rounding [ 10 ] . It is a command - line tool rather than a library ; its numerical interface is the printed output specified in Section 2 . 7 . 1 Structure and interface The source separates exact coefficients , binary64 starts , MPFR Newton refinement , dyadic residuals , index and rounding tests , weight enclosures , and the platform / driver layer . Exact coefficient
   then: quotients are recomputed on demand ; rounded Newton

[delete] ...even though only one pair is requested .
   ORIG: 7 . 3 Portability , determinism and limits The program is single - threaded and uses no randomness or timing - dependent decisions . Correctly rounded successful decimal outputs are platform - independent ; candidates , radii and whether a finite retry schedule succeeds can depend on floating - point start generation and on the binary64 library functions used in precision choices . In the saved Windows / Linux experiments all recorded outputs , radii included , agreed apart from timers and line endings ( Section 9 . 4 ) , so they contain no instance of such a difference . The common numerical code is C + + 20 . A small platform layer handles Windows arguments
   NEW : 
   then: Table 3 . Working precisions and bounded retries

[insert] ...and recertifies with B = B ′ .
   ORIG: 
   NEW : 7 . 3 Portability , determinism and limits The program is single - threaded and uses no randomness or timing - dependent decisions . Correctly rounded successful decimal outputs are platform - independent ; candidates , radii and whether a finite retry schedule succeeds can depend on floating - point start generation and on the binary64 library functions used in precision choices . In the saved Windows / Linux experiments all recorded outputs , radii included , agreed apart from timers and line endings ( Section 9 . 4 ) , so they contain no instance of such a difference . The common numerical code is C + + 20 . A small platform layer handles Windows arguments
   then: and paths and POSIX equivalents . CMake 3

[insert] ...status unchanged but sets exit code 2 .
   ORIG: 
   NEW : 8 Verification
   then: Verification has three layers with different shared assumptions

[replace] ...symmetric coverage comes from the other layers .
   ORIG: The companion report
   NEW : Supplementary material S1 , supplied with this article and also described in
   then: [ 30 , Section 9 . 3 ]

[replace] ...[ 30 , Section 9 . 3 ]
   ORIG: supplies
   NEW : , contains
   then: an additional small - order formulation audit as

[delete] ...supplies an additional small - order formulation audit
   ORIG: as Supplement S1
   NEW : 
   then: . Its exact cardinal - polynomial integrals check

[delete] ...order formulation audit as Supplement S1 . Its
   ORIG: exact
   NEW : 
   then: cardinal - polynomial integrals check normalized weights ,

[insert] ...S1 . Its exact cardinal - polynomial integrals
   ORIG: 
   NEW : , evaluated in exact rational interval arithmetic against exact normalized moments ,
   then: check normalized weights , and its archived rational

[replace] .... Its exact cardinal - polynomial integrals check
   ORIG: normalized weights
   NEW : both normalizedweight enclosures
   then: , and its archived rational witnesses can be

[replace] ...polynomial integrals check normalized weights , and its
   ORIG: archived
   NEW : exact
   then: rational witnesses can be replayed with the Python

[insert] ...normalized weights , and its archived rational witnesses
   ORIG: 
   NEW : , with a SHA - 256 checksum manifest ,
   then: can be replayed with the Python standard library

[insert] ...can be replayed with the Python standard library
   ORIG: 
   NEW : alone
   then: . The 48 parameter - order cases cover

[replace] ...parameter - order cases cover 216 residual enclosures
   ORIG: and
   NEW : at B = 256 of reference brackets of width at most 10 - 200 , 432 reference - endpoint counts ,
   then: 216 enclosures from each weight path . This

[insert] ...enclosures and 216 enclosures from each weight path
   ORIG: 
   NEW : , 216 node - rounding decisions at d = 30 and 432 moment inclusions ; no check fails
   then: . This audit checks the formulas independently of

[insert] ...duplicate the unnormalized - weight validation below .
   ORIG: 
   NEW : Table 4 . Different formulations used by the solver and independent reference checker . Component Arb reference checker Polynomials Monic Jacobi - matrix coefficients Standard Jacobi normalization ; ratio recurrence Arithmetic Exact GMP integers / rationals ; directed MPFR Arb balls and exact rational comparisons Inclusion / index Residual enclosure ; completeness , directed pivot counts or Bruns bounds Counts at exact dyadic endpoints for every indexed node Node ties Directed count , then size - limited exact integer sequence Boundary count , then exact standard polynomial for n ≤ 2000 Weights Product over all nodes or residual / gap eigenvector bound Szegő derivative formula using the shifted - parameter family Normalization Exact closed forms or directed MPFR log - gamma Arb log - gamma in weights ; Arb gamma in moment checks
   then: 8 . 2 Independent Arb reference checker The

[delete] ...could pass . In the saved evidence the
   ORIG: Table 4 . Different formulations used by the solver and independent reference checker . Component Arb reference checker Polynomials Monic Jacobi - matrix coefficients Standard Jacobi normalization ; ratio recurrence Arithmetic Exact GMP integers / rationals ; directed MPFR Arb balls and exact rational comparisons Inclusion / index Residual enclosure ; completeness , directed pivot counts or Bruns bounds Counts at exact dyadic endpoints for every indexed node Node ties Directed count , then size - limited exact integer sequence Boundary count , then exact standard polynomial for n ≤ 2000 Weights Product over all nodes or residual / gap eigenvector bound Szegő derivative formula using the shifted - parameter family Normalization Exact closed forms or directed MPFR log - gamma Arb log - gamma in weights ; Arb gamma in moment checks
   NEW : 
   then: one such tail under a partial status consists

[insert] ...4 . 91 · 10 - 100 33
   ORIG: 
   NEW : . 0
   then: † 9 . 3 - 1 / 4

[insert] ...- 50 0 . 543 23 . 4
   ORIG: 
   NEW : Continued on the next page Table 5 . Native runs ( continued ) . n α , β d mode status rx Rw s MiB
   then: - 1 / 4 k = 500 000

[delete] ...- 51 0 . 523 23 . 4
   ORIG: Continued on the next page Table 5 . Native runs ( continued ) . n α , β d mode status rx Rw s MiB
   NEW : 
   then: k = 0 IS 4 . 23 ·

[insert] ...= 0 , d = 20 , the
   ORIG: 
   NEW : Table 6 . Normalization sweep . " Verified " counts parameter pairs whose in - range runs certified and passed checking ; refusals are predicted exponent - range refusals , not failed checks . " Moments " counts complete - rule runs whose moment inclusions through degree 4 were verified . Branch Pairs Verified Runs Refused Weights Moments G : integer pairs Gπ : half - integer pairs G √ 2 : mixed pairs Log - gamma : other rationals Log - gamma : above 216 Total
   then: weight is approximately 2 . 5993950460202056302 · 10

[insert] ...3 - 64 . 5 seconds . The
   ORIG: 
   NEW : corresponding
   then: medians of the four original samples are ,

[delete] ...5 seconds . The medians of the four
   ORIG: original
   NEW : 
   then: samples are , in the same order ,

[insert] .... The medians of the four original samples
   ORIG: 
   NEW : per case
   then: are , in the same order , 28

[delete] ...8 , 33 . 1 , 234 ,
   ORIG: Table 6 . Normalization sweep . " Verified " counts parameter pairs whose in - range runs certified and passed checking ; refusals are predicted exponent - range refusals , not failed checks . " Moments " counts complete - rule runs whose moment inclusions through degree 4 were verified . Branch Pairs Verified Runs Refused Weights Moments G : integer pairs Gπ : half - integer pairs G √ 2 : mixed pairs Log - gamma : other rationals Log - gamma : above 216 Total
   NEW : 
   then: 62 . 9 , 45 . 3 ,

[replace] ...3 , and 59 . 0 seconds .
   ORIG: These summaries combine each
   NEW : Each combines the
   then: original run with its three recorded repeats ;

[replace] ...original run with its three recorded repeats ;
   ORIG: they
   NEW : these medians
   then: are not new measurements , and Table 5

[insert] ...evidence release v1 . 0 . 2 .
   ORIG: 
   NEW : 10 Comparison with existing software
   then: The comparisons distinguish output guarantees from measured cost

[replace] ...rounding loop for a decimal string . Generic
   ORIG: exactpolynomial
   NEW : exact - polynomial
   then: / verified eigenvalue routes Rational Jacobi data can

[delete] ...One pair without all nodes ; explicit rounding
   ORIG: and bounded exact tie tests
   NEW : 
   then: in user code . Cadiot et al .

[insert] ...and bounded exact tie tests in user code
   ORIG: 
   NEW : ; exact node - tie test only for n ≤ 2000 ; no weight - tie resolver
   then: . Cadiot et al . [ 5 ]

[replace] ...; explicit index , rounding , radii and
   ORIG: unsuccessfulstatus
   NEW : unsuccessful - status
   then: contract . The individual ingredients of JACOBIROOTS are

[delete] ...2 % . The route - S session
   ORIG: ran with no other benchmark active and
   NEW : 
   then: gated each run at 10 % ; its

[insert] ...Its rows in Table 8 come from a
   ORIG: 
   NEW : later
   then: session with no other benchmark running and a

[delete] ...in Table 8 come from a session with
   ORIG: no other benchmark running and
   NEW : 
   then: a 10 % load gate before each run

[insert] .... An earlier session that overlapped another benchmark
   ORIG: 
   NEW : , reported as exploratory in [ 30 , Table 6 ] ,
   then: is not used ; it gave the same

[replace] ...- 3 . 7 times faster under the
   ORIG: baselineadjusted
   NEW : baseline - adjusted
   then: boundary and 2 . 4 - 3 .

[insert] ..., which start after normalization ( Section 7
   ORIG: 
   NEW : . 1
   then: ) , recorded almost none of its time

[replace] .... 68 0 . 0992 L k =
   ORIG: 250000
   NEW : 250 000
   then: 2 . 65 0 . 000670 2 .

[insert] .... 000670 2 . 66 0 . 0860
   ORIG: 
   NEW : Continued on the next page Table 8 . Completed comparisons ( continued ) . Route n d node ( s ) Jb Ai Jp Ap
   then: General parameters ( α , β ) =

[replace] .... 539 1 . 39 S k =
   ORIG: 50000
   NEW : 50 000
   then: 0 . 556 1 . 24 0 .

[delete] .... 24 0 . 568 1 . 35
   ORIG: Continued on the next page Table 8 . Completed comparisons ( continued ) . Route n d node ( s ) Jb Ai Jp Ap
   NEW : 
   then: S k = 500000 5 . 21 13

[replace] ...) Jb Ai Jp Ap S k =
   ORIG: 500000
   NEW : 500 000
   then: 5 . 21 13 . 5 5 .

[replace] .... 20 15 . 6 S k =
   ORIG: 5000000
   NEW : 5 000 000
   then: 47 . 8 47 . 8 S k

[replace] ...In a separate harness test , route G
   ORIG: eventually obtained
   NEW : can obtain
   then: the exact ball [ 1 / 4 ,

[replace] .../ 4 , 1 / 4 ] and
   ORIG: decided
   NEW : then decide
   then: the one - place result 0 . 3

[insert] ...the one - place result 0 . 3
   ORIG: 
   NEW : ; whether it does depends on its isolation path
   then: . A positive - width interval straddling a

[insert] ...log of the 139 verification - tool tests
   ORIG: 
   NEW : ( Section 8 . 3 )
   then: , and the revised table formatter that computes

[replace] ...Table 8 ' s baseline - adjusted and
   ORIG: in - process
   NEW : inprocess
   then: columns . The repository location is https :

[insert] ...snapshot is required to replay the native experiments
   ORIG: 
   NEW : . The software is released under the MIT licence . The source - and - evidence snapshots are available to reviewers on request ; a public archive with a DOI will accompany publication
   then: . The reproducibility / directory contains the reference

[insert] ...script or release has undergone the same run
   ORIG: 
   NEW : . The small - order formulation audit described in Section 8 . 1 , with its scripts , exact witnesses and SHA - 256 checksum manifest , is supplied with this article as supplementary material S1 ; it is not part of the evidence References tag
   then: . From a checkout of the recorded evidence

[replace] ...assisted the general - rational software extension ,
   ORIG: weight implementation
   NEW : the certified weights
   then: , verification tooling , measurement scripts , drafting

[insert] ...- rational software extension , weight implementation ,
   ORIG: 
   NEW : the regression and
   then: verification tooling , measurement scripts , drafting and

[insert] ...rational software extension , weight implementation , verification
   ORIG: 
   NEW : suites , the Arb reference checker , the measurement
   then: tooling , measurement scripts , drafting and code

[replace] ...extension , weight implementation , verification tooling ,
   ORIG: measurement scripts
   NEW : the formulation audit of Supplement S1
   then: , drafting and code - to - manuscript

[replace] ...implementation , verification tooling , measurement scripts ,
   ORIG: drafting and
   NEW : the
   then: code - to - manuscript audit under the

[insert] ...drafting and code - to - manuscript audit
   ORIG: 
   NEW : and proposed manuscript revisions ,
   then: under the second References author ' s direction

[delete] ...- to - manuscript audit under the second
   ORIG: References
   NEW : 
   then: author ' s direction . ChatGPT ( OpenAI

[insert] ...mathematical drafting and review , source analysis ,
   ORIG: 
   NEW : formulation - audit and
   then: verification - code preparation , manuscript integration and

[insert] .... No AI tool is an author .
   ORIG: 
   NEW : Funding [ To be added . ] Competing interests [ To be added . ]
   then: References [ 1 ] Dario A . Bini

[insert] ...Information Systems ( FedCSIS ) ( Annals of
   ORIG: 
   NEW : References
   then: Computer Science and Information Systems , Vol .

[replace] ...precision root computation . Master ' s thesis
   ORIG: .
   NEW : ,
   then: Ivane Javakhishvili Tbilisi State University . Master '

[delete] ...s thesis . Ivane Javakhishvili Tbilisi State University
   ORIG: . Master ' s thesis completed in 2009
   NEW : 
   then: . Supervisor : Tamaz Vashakmadze . [ 7

[replace] ...Jacobi roots and Gauss - Jacobi weights .
   ORIG: Versioncontrolled
   NEW : Version - controlled
   then: source and evidence repository . https : /

[insert] .../ tree / v1 . 0 . 2
   ORIG: 
   NEW : .
   then: Evidence tag v1 . 0 . 2 ,

[insert] ..., commit 16e13b01d27676444d7e459a5ba61d215b9013ae ; numerical source commit 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9
   ORIG: 
   NEW : . Released under the MIT licence . The source - and - evidence snapshots are available to reviewers on request ; a public archive with a DOI will accompany publication
   then: . [ 8 ] James Demmel , Inderjit

[insert] ...A674 . doi : 10 . 1137 /
   ORIG: 
   NEW : 120889873
   then: [ 19 ] Fredrik Johansson . 2017 .

[delete] ...roots of real polynomials . . . and
   ORIG: References
   NEW : 
   then: now for real ! . In Proceedings of

[delete] .... . and References now for real !
   ORIG: .
   NEW : 
   then: In Proceedings of the ACM International Symposium on

[delete] .../ / dlmf . nist . gov /
   ORIG: . F . W . J . Olver et al . , editors
   NEW : 
   then: . Release 1 . 2 . 8 of

[insert] ...weights for Gaussian quadrature formulas . Interval Computations
   ORIG: 
   NEW : , no .
   then: 4 ( 1993 ) , 114 - 124

[insert] ...American Mathematical Society , Providence , RI .
   ORIG: 
   NEW : References
   then: [ 29 ] The FLINT team . 2026

[replace] ...boundary - value problems and secular equations .
   ORIG: ( 2026 )
   NEW : Companion report , evidence snapshot v1
   then: . Author - supplied manuscript on boundary correction

[replace] ...and secular equations . ( 2026 ) .
   ORIG: Author - supplied manuscript on
   NEW : 0 . 1 ;
   then: boundary correction , Galerkin pencils and predecessor symmetric

[replace] ...supplied manuscript on boundary correction , Galerkin pencils
   ORIG: and
   NEW : ,
   then: predecessor symmetric - root experiments . [ 31

[insert] ...Galerkin pencils and predecessor symmetric - root experiments
   ORIG: 
   NEW : , and the JacobiRoots algorithm , native evidence and route L and G comparison runs shared with this article
   then: . [ 31 ] Tamaz S . Vashakmadze
```
