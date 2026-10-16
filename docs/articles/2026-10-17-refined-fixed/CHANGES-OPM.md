# OPM: fixes to the refined draft

"Orthogonal-Polynomial Methods for Boundary-Value Problems and Secular Equations" (companion report)

*2026-10-17. These edits apply the 2026-10-16 review of the refined drafts ([docs/audits/2026-10-16-refined-drafts-review.md](../../audits/2026-10-16-refined-drafts-review.md)) and the authors' decisions to the LaTeX source rebuilt from the refined PDF. Port them into the real article source; the exact text changes are in `fixes.patch` and in the word diff at the end.*

## Decisions applied

1. **Dashes.** Every dash is a plain hyphen: name pairs (Gauss-Jacobi), numeric, section and page ranges, citation ranges and the title separator. The PDF text has 0 en dashes and 0 em dashes; the only U+2212 characters are math minus signs.
2. **Supplement S1** now exists (`reproducibility/formulation_audit/`) and is described as built: 48 cases, 216 residual enclosures at B = 256 around reference brackets of width at most 10^-200, 432 endpoint counts, 216 enclosures per weight path, 216 roundings at d = 30, 432 moment inclusions, 0 failures, largest rho 3.07e-76; Python 3.14.0, SymPy 1.14.0, mpmath 1.3.0; SHA-256 manifest. It is supplied with the article as supplementary material.
3. **Licence and access.** "The software is released under the MIT licence. The source-and-evidence snapshots are available to reviewers on request; a public archive with a DOI will accompany publication."
4. **Author information.** Marked placeholders for affiliations, addresses, e-mail, ORCIDs, corresponding author, funding and competing interests.
5. **Route S.** OPM keeps its S* rows as exploratory and points to the later load-gated rerun in [47].
6. **Consistency with the other draft.** Matching overlap disclosures, word-for-word identical AI-use statements, consistent route-S status statements, and "this report" instead of "this article".

## Verification

- Compiles with Tectonic (XeTeX) without errors; 36 pages (refined baseline: 35).
- Numbering unchanged: all 198 section, equation, table, result, algorithm and citation labels have the same numbers as the refined baseline (aux-file comparison, 0 differences).
- Dashes: 0 en dashes (U+2013), 0 em dashes (U+2014) and no other U+2010-2015 characters in the PDF text.
- Each of the 68 edits is grounded in `main.cpp`, the saved evidence or the decisions above, and was checked by an independent reviewer, who corrected 7 of them. An assembler checked the whole draft and a final cross-check compared it with the other draft.

## Changes by section

### Title block, abstract, Section 1, Table 1 (`v01.tex`)

1. **Title block, below the author names** (OI-5, NOPM-2, USER DECISION 4)
   - New text: `{\large Tamaz Vashakmadze\hspace{40pt}Revaz Chikashua\par} \vspace{4pt} {\small [Affiliations, addresses, e-mail addresses and ORCIDs to be added]\par} {\small Corresponding author: [to be added]\par} \vspace{10.5pt}`
   - Basis: User decision 4 asks for clearly marked placeholders for affiliations, the corresponding author with e-mail, and ORCIDs. The refined p1 shows names only (OI-5 evidence).
2. **Abstract, first sentence** (NOPM-9, VO-6, USER DECISION 6)
   - New text: `This report connects orthogonal-polynomial boundary-value discretization ...`
   - Basis: Per user decision 6 the document refers to itself as a report, matching the title line 'Companion report' and the p2 overlap paragraph.
3. **Abstract, comparison sentence** (cross-3)
   - New text: `and an author-written selected-node route`
   - Basis: Route S is the authors' own code: reproducibility/compare_arb.py, which calls arb_reference's ref.locate, ref.side and ref.weight at lines 1380-1421. JR already says 'author-written'.
4. **Abstract, last sentence** (OI-2, NOPM-1)
   - New text: `The contribution is a reproducible formulation and independently checked implementation, shared with the standalone article \cite{r47} and connected to the earlier variational and secular-equation constructions.`
   - Basis: The OPM p2 paragraph and ref [47] already say that [47] covers the same implementation and native evidence. JR reports the same 40 runs and 20,383/19,368 counts (OI-2 evidence). This adds 6 words, a compact form of the OI-2 corrected abstract addition.
5. **Section 1, third paragraph** (NOPM-9, VO-6, USER DECISION 6)
   - New text: `The report has four connected components.`
   - Basis: User decision 6 ('this article' -> 'this report' where OPM refers to itself).
6. **Section 1, overlap paragraph (last paragraph before 1.1)** (OI-2, OI-10, OI-7, NOPM-1, USER DECISION 6)
   - New text: `... and reports a later load-gated selected-node comparison session. The algorithm description and native correctness evidence in Sections~\ref{sec:5} and \ref{sec:9.3}-\ref{sec:9.5} are shared with \cite{r47}; they are not independent confirmations. This report uses evidence snapshot v1.0.1 (\texttt{7522b27}); \cite{r47} uses v1.0.2, which has the same C++ source and native records.`
   - Basis: `git rev-list -n1 v1.0.1` = 7522b27 and `v1.0.2` = 16e13b0. `git diff --quiet v1.0.1 v1.0.2 -- main.cpp` shows no difference. `git diff --stat v1.0.1 v1.0.2 -- reproducibility/results` shows insertions only: the -compare-single-quiet route-S session and a unit-tests log. The README states that the quiet session used a '10 % gate before each run'. The replacement drops the revision-history word 'remains' (OI-10) and follows the OI-2 corrected text without the 'primary publication' clause (see not ...
7. **Table 1, route S row, Method cell** (cross-3)
   - New text: `Author-written Arb route S (Section~\ref{sec:9.5})`
   - Basis: Same as the abstract change: compare_arb.py is the authors' code and reuses arb_reference.
8. **Table 1, route S row, Decimal output cell** (cross-4)
   - New text: `User rounding loop; exact node-tie test only for $n\le 2000$; no weight-tie resolver`
   - Basis: compare_arb.py docstring lines 70-71: 'a weight on a rounding boundary is never decided, and a node on one only for n <= 2000'. Code lines 1394-1397 hold the s == 0 node-tie branch, and lines 1427-1428 raise _Undecided for a weight. arb_reference.py:67 sets EXACT_N_MAX = 2000.
9. **Table 1, JacobiRoots row, Method cell** (OI-2)
   - New text: `\JR{} \cite{r3}, \cite{r47}`
   - Basis: OI-2 corrected text: change the Table 1 row label to 'JacobiRoots [3], [47]', because the implementation is shared with [47].
10. **Section 1.3, second paragraph after Table 1** (cross-3)
   - New text: `The author-written Arb route in Section~\ref{sec:9.5} shows ...`
   - Basis: Same as the abstract change (compare_arb.py, the authors' code).
11. **Section 1.3, last paragraph** (OI-7, USER DECISION 6)
   - New text: `Selected-node timing samples are reported as exploratory because of concurrent load; a later load-gated session is reported in \cite{r47}.`
   - Basis: The repository README row for results/2026-10-07-windows-compare-single-quiet/ records the 10 % gate before each run, and that session supplies JR Table 8's route-S rows. This matches the OI-7 OPM wording 'A later load-gated rerun ... is reported in [47]; it is not used here'.

### Sections 2-3 (`v02.tex`)

1. **Section 2 (sec:2), notation paragraph, line 3 (refined p.4)** (port-opm-2, NOPM-6 (a), port-opm-1 (Section 2 side))
   - New text: `$\lambda$ for a Gegenbauer parameter, and an unsubscripted $\theta$ for the numerical value of the formal parameter $t$.`
   - Basis: The Section 5.5 Bruns sentence uses the subscripted angle theta_{k+1} (xi_k = cos theta_{k+1}), while Sections 7 and 9.6 use unsubscripted theta as the value of t (theta = P_m(1/3)). The aligned change v02-2 (CHANGES-v5.md) added the qualifier 'an unsubscripted'. With it, the Section 2 declaration holds whether or not the v04/v05 chunk renames the angle to \vartheta_{k+1} (port-opm-1). The test wrapper compiles cleanly (build/v02-fix/v02_test.pdf). Page breaks are identical to the baseline: 3 te ...

### Section 4 (`v03.tex`)

1. **Section 4.4, last paragraph, sentence introducing eq. (27) (chunk line 93)** (port-opm-10, NOPM-6 (part b))
   - New text: `For any proposed stationary split $\mathcal{K} = \mathcal{B} + \mathcal{R}$, convergence from every initial vector still requires the spectral-radius condition`
   - Basis: Restores the aligned v03-1 wording (CHANGES-v5.md word diff 'still requires {+the spectral-radius condition+}'; review section 2 OPM table row '§4.4, (27)'). It names the symbol \varrho, which is otherwise undefined and distinct from the residual radius rho of Section 5. The statement is the standard convergence criterion for stationary iterations, and no new equation is introduced. Hyphenated with a plain '-' per the dash policy. Compiled tests/v03_test.tex with Tectonic to articles/v5/build/v0 ...

### Sections 5.1-5.6 (`v04.tex`)

1. **Section 5.2, sentence introducing eq. (31) (line 35)** (algo-opm-3, NOPM-12, port-opm-11)
   - New text: `When $\alpha=\beta=a$, the diagonal in \eqref{eq:30} vanishes and`
   - Basis: Aligned source da83ad2 v04.tex has exactly this wording. With alpha=beta, a_0=(beta-alpha)/(s+2)=0 and a_k=(beta^2-alpha^2)/...=0 by eq. (30), so 'the diagonal vanishes' states a_k=0 already. Removes the duplicate and the double 'and' plus the a/a_k clash.
2. **Section 5.5, Proposition 5, second sentence** (algo-opm-1, NOPM-5, port-opm-3)
   - New text: `it is sufficient that $m_G=\lfloor n/2\rfloor$ residual intervals`
   - Basis: Section 2 of OPM reserves m for the Legendre degree and names floor(n/2) m_G; Section 8 and Appendix A use m_G; aligned source da83ad2 v04.tex had m_G. Mathematics unchanged.
3. **Section 5.5, sentence after eq. (44)** (port-opm-8)
   - New text: `retried once at $c\pm 3\rho$ with doubled working precision $2P$. Decided counts`
   - Basis: main.cpp sturm_isolates (comment line 538 'retry: 3 rho, 2P'; code: P = sturm_prec(n,rho) << attempt with w = (2+attempt) rho, attempt 0..1). Restores the link to P defined two sentences earlier and to 'P,2P,4P,8P' in Section 5.6.
4. **Section 5.5, sentence before eq. (45)** (port-opm-1, NOPM-6)
   - New text: `With the zero-based convention $\xi_k=\cos\vartheta_{k+1}$, it reads`
   - Basis: Section 2 declares theta as the numerical value of the formal parameter t (used as theta=P_m(1/3) in Sections 7 and 9.6); the Bruns angle appears only in this sentence, so renaming it (as in aligned change v04-16 / da83ad2 v04.tex) removes the clash without touching Section 2. Rendered as 'cos ϑ_{k+1}'.
5. **Section 5.1, p. 9: 'The implementation parses ... exact rational numbers.' / 'Each integer field ...'** (port-opm-14, VO-7)
   - New text: `...into exact rational numbers. Each integer field, including a denominator, ...`
   - Basis: Single paragraph in v5 and aligned source da83ad2 v04.tex; the refined port introduced the break (flagged on p. 9). Text unchanged.
6. **Section 5.3, p. 11: paragraph after eq. (35)** (port-opm-14)
   - New text: `...without using that heuristic tolerance as a certificate. A Newton correction of at most a quarter ...`
   - Basis: One paragraph in aligned source da83ad2 v04.tex; port-opm-14 lists p. 11 Section 5.3. The authors' refined wording of the sentence ('approximate counts ... place the candidate within the updated bracket. These unverified counts do not establish the final root index.') is kept verbatim.
7. **Section 5.4, p. 12, after eq. (40): three one-sentence paragraphs** (port-opm-14, VO-7)
   - New text: `...rational floor and ceiling operations. Write $\isqrt(z)=...$ ... $L_i=\isqrt(z_i)$. Since ...`
   - Basis: Single paragraph in v5 and aligned v04.tex:119 (da83ad2). Text unchanged (the authors' 'with equality in the lower bound' kept).
8. **Section 5.6, p. 14: 'For a larger estimate ...' / 'For Legendre ties near 1/2 ...' / 'An interval that crosses two or more midpoints ...'** (port-opm-14, VO-7)
   - New text: `...accepted as a rounding decision. For Legendre ties ... with~\eqref{eq:46}. An interval that crosses ...`
   - Basis: Single paragraph in v5 and aligned v04.tex:171 (da83ad2). Text unchanged.
9. **Section 5.6, p. 14, after eq. (48)** (port-opm-14)
   - New text: `...however narrow the internal enclosure. If the endpoints round differently ...`
   - Basis: One paragraph in aligned source da83ad2 v04.tex; port-opm-14 asks to remove every port-introduced break on p. 14 'as in alignment.patch'. Text unchanged.

### Sections 5.7-5.11 (`v05.tex`)

1. **Section 5.10, paragraph 'Failure to prove an index ...' (v05.tex line ~113), exit-code sentences** (algo-opm-4)
   - New text: `Only a successful status gives exit code 0; otherwise the exit code is 1, unless one of the following forces 2. Exit code 2 reports invalid input, an output file that cannot be written, a failed write to it or to standard output, memory exhaustion, or the refusal of Section~\ref{sec:5.7}; a failed write to standard output gives 2 whatever the status, and a failed write to the output file can follow only a successful certification.`
   - Basis: main.cpp:1560 'int rc = ok ? 0 : 1;'; the -o file is opened/written only inside 'if (outfile && ok)' and sets rc = 2 on failure (main.cpp:1604-1616); main.cpp:1678 'if (fflush(stdout) != 0 || ferror(stdout)) { ... rc = 2; }' runs for every status. An unwritable output file is also checked before computation (main.cpp:1243-1249), consistent with 'an output file that cannot be written'.
2. **Section 5.10, end of the same paragraph (appended two sentences)** (cross-9)
   - New text: `The degree bound is $\lfloor\texttt{LONG\_MAX}/4\rfloor$, which is 536,870,911 with a 32-bit \texttt{long}. With a 64-bit \texttt{long} it exceeds the C++ vector size limit of about $1.15\cdot10^{18}$; a larger degree that reaches the binary64 start arrays aborts through an uncaught \texttt{std::length\_error} instead of returning exit code 2.`
   - Basis: main.cpp:1212 'const long N_MAX = LONG_MAX / 4' and 1219 '-n' validated against N_MAX; (2^31-1)/4 = 536,870,911. StartValues allocates std::vector<double> nu(co.n + 2), dg(co.n + 2) (main.cpp:178); libstdc++ vector<double>::max_size = PTRDIFF_MAX/8 ~ 1.15e18 < LONG_MAX/4 ~ 2.3e18 on LP64. start() catches only std::bad_alloc (main.cpp:1688), so length_error is uncaught. Matches JR d07.tex:74 wording.
3. **Section 5.10, paragraph 'If nodes are certified but a weight is not', last sentence** (port-opm-9, algo-opm-5, NOPM-8 (part a))
   - New text: `The status is attached to the whole run, not to each root or weight line;`
   - Basis: main.cpp:1551-1559 compute one run status (including WEIGHTS_NOT_CERTIFIED); weight_out (main.cpp:1566-1572) prints 'weight[i] = undecided' or 'weight[i] = ... radius <= ...' with no per-line status.
4. **Section 5.10, after eq. (60)** (VO-7 (p17 instance), port-opm-14 (p17 instance))
   - New text: `It is rounded upward for display, to three significant digits. The summary reports the maximum ...`
   - Basis: Paragraphing of the aligned v05.tex:100 (one paragraph); layout only, no content change.
5. **Section 5.7, paragraph 'The supported binary exponents ...'** (NOPM-12 (MPFR part), VO-5 (MPFR part), algo-opm-2 (apostrophe part))
   - New text: `MPFR's convention`
   - Basis: Typography: every other possessive in the report is a typographic apostrophe; verified in the built PDF that the glyph is now U+2019 ('MPFR’s').
6. **Section 5.11 heading (label sec:5.11 unchanged)** (USER DECISION 6 (OPM 'this article' -> 'this report' where OPM refers to itself))
   - New text: `\subsection{Arithmetic cost and relation to the other report components}`
   - Basis: OPM is a companion report (v01.tex:30, v10.tex:47 'this companion report'); the heading refers to OPM's own four components listed in Section 1 (v01.tex:26).

Reviewer corrections:
- The new degree-bound sentence wrote 'about $1.15\cdot10^{18}$'. OPM writes a mantissa times a power of ten as \times10 everywhere (v07/v08/v10, and the S1 '3.07\times10^{-76}'), so it now reads 'about $1.15\times10^{18}$'. This is a notation change only; the value is the same.

### Sections 6-8 (`v06.tex`)

1. **v06.tex, Section 6.3, proof of Theorem 9 (res:9), around display (69) eq:69** (VO-9 (p19 part: stranded proof lead-in))
   - New text: `\begin{proof} \predisplaypenalty=10000 % layout only: keep the one-word lead-in with display (69) Expand \begin{equation}\label{eq:69} ... \end{equation} \predisplaypenalty=0 % restore the document setting Its leading coefficient ...`
   - Basis: Layout-only change; wording unchanged. The preamble sets \predisplaypenalty=0 globally (preamble.tex:92, so that the breaks before displays on pp. 11-13 match the original). That setting let 'Proof. Expand' strand at the foot of refined p19 with (69) on p20 (refined page image opm-p19.png). The local penalty is reset to 0 straight after (69), so only this display is affected. Stress test in scratch (agents/fix/v06/stress.py) pushes Section 6.3 down by 450-490 pt. The baseline chunk reproduces th ...

### Sections 9.1-9.3, Table 4 (`v07.tex`)

1. **Table 2 (tab:2), all six data rows, columns Maximum grid error, Quadrature L^2 error, Residual** (VO-8)
   - New text: `$1.85978\times10^{-3}$ & $1.73014\times10^{-3}$ & $2.80\times10^{-17}$ (and likewise in rows N=5..13)`
   - Basis: Typesetting only; the values are unchanged. Every other table and the running text use the multiplication sign (e.g. the 2.3\times10^{-14} in the same section). The render shows all cells fit their columns, with no overfull boxes.
2. **Section 9.3 (sec:9.3), first paragraph** (OI-3, EV-2, User decision 2)
   - New text: `Independent exact polynomial root isolation then supplies rational reference brackets of width at most $10^{-200}$, each confirmed by exact Sturm counts at both endpoints.`
   - Basis: S1 README item 2: the audit uses eps = 10^-200, and the largest bracket width is 9.9991e-201. The witness max_bracket_width is about 1/1.0001e200. README item 3 describes the exact Sturm counts at both bracket endpoints, and the witness counts give reference_endpoint_counts = 432. The added clause introduces the 432 reference-endpoint counts that the replay paragraph already mentions.
3. **Table 4 caption (tab:4)** (OI-3, EV-2, User decision 2)
   - New text: `The audit uses Python 3.14.0, SymPy 1.14.0 \cite{r44}, and mpmath 1.3.0 \cite{r45}.`
   - Basis: The environment field of formulation_witnesses.json.gz reads python 3.14.0, sympy 1.14.0 and mpmath 1.3.0. The S1 README Versions section agrees. The Table 4 counts (48/216/216/216/216/432) match the witness counts exactly, so they are unchanged.
4. **Section 9.3, replay paragraph** (OI-3, EV-2, User decision 2)
   - New text: `... and all 432 moment inclusions. This replay uses neither SymPy nor mpmath and reproduces every count; neither run reports a failure.`
   - Basis: S1 README: "The audit and the replay report identical counts. The replay found 0 stored-data mismatches", and Failures is 0. The witness counts.failures is 0. The replay uses only the Python standard library.
5. **Section 9.3, final paragraph (file list)** (OI-3, EV-2, User decision 2)
   - New text: `Supplement S1, supplied with this report as supplementary material, contains \texttt{audit\_formulation.py}, \texttt{replay\_formulation\_witnesses.py}, \texttt{formulation\_witnesses.json.gz}, and the checksum manifest \texttt{SHA256SUMS}.`
   - Basis: reproducibility/formulation_audit/ holds these four files, and SHA256SUMS lists the other three. Under user decision 2, S1 is supplied with each submission as supplementary material, and no repository path is cited. The text uses "this report" per the user's naming decision.

Reviewer corrections:
- I changed one sentence in the Section 9.3 replay paragraph. The editor wrote 'This replay uses neither SymPy nor mpmath and reproduces every count; neither run reports a failure.' In that sentence 'neither run' had no clear referent, because the paragraph never calls the audit and the replay 'runs'. It now reads 'This replay uses neither SymPy nor mpmath. It reproduces every count, and neither the audit nor the replay reports a failure.' This is grounded in the S1 README ('The audit and the replay report identical counts. The replay found 0 stored-data mismatches', Failures 0) and in the witne ...

### Section 9.4, Table 5 (`v08.tex`)

1. **§9.4 'Build and regression tests' (refined p.24)** (VO-7, port-opm-14)
   - New text: `...112 weight runs without failure. Of the 336 weights in these runs, ... (one paragraph)`
   - Basis: Layout only. The aligned v08.tex:10-16 keeps this as one paragraph; the refined source had a stray paragraph break (+17.6 pt gap measured by VO-7). No wording change.
2. **§9.4 'Build and regression tests', 'Szegő's formula' (refined p.24)** (NOPM-12, VO-5)
   - New text: `Szeg\H{o}'s formula`
   - Basis: Typography only. \textquotesingle printed a straight typewriter apostrophe from a fallback font. Every other possessive, including 'Szegő’s formula' on p.27, uses the typographic ’ given by LaTeX's '.
3. **§9.4 'Build and regression tests', SHA-256 sentence (refined p.24, pre-existing loose lines)** (VO-9)
   - New text: `The executable SHA-256 is \[\texttt{8db53f0b...c59946}.\] Runs are single-threaded.`
   - Basis: Layout only, with the hash unchanged (64 hex digits, same value). The unbreakable inline hash forced four very loose justified lines. VO-9's first suggested fix is to set it on its own displayed line, and the render confirms normal spacing now (agents/fix/v08/q-p24.png).
4. **§9.4 'Native results' paragraph and the 'Windows matrix' sentence (refined p.25, inside the rotated Table 5 page)** (VO-2, port-opm-14)
   - New text: `\textbf{Native results.} ... apart from timers. The Windows matrix was recorded ... ran all 40 together. \providecommand{\afterpage}[1]{#1}% layout only ... \afterpage{\begin{landscape}\footnotesize ... \end{landscape}}`
   - Basis: Layout only, no wording change. Both paragraphs leave the landscape page and are merged into one portrait paragraph, as in aligned v08.tex:18-25. The refined-only \enlargethispage line is removed; it only served text set inside the landscape page. Moving the paragraph out leaves a nearly empty portrait page (full-document build: p.25 ends at y=205 of ~786), because the landscape environment starts a new page. The table is therefore wrapped in \afterpage. If the preamble loads the afterpage packa ...
5. **§9.4 'Native results' (refined p.25)** (EV-4, port-opm-4, NOPM-8)
   - New text: `requests through $10^4$ digits occur in separate smaller-order cases`
   - Basis: In reproducibility/results/2026-10-07-windows/native-results.json, only gen-50-k0-d10000 uses -d 10000. The other high-precision runs use d=1000 (three) and d=5000 (one). The abstract already says 'requests through 10^4 digits', and aligned v08.tex:20 has 'through'.
6. **Table 5 caption** (cross-7)
   - New text: `...with ranges in the text. Native runs were not load-gated. Memory is peak working set.`
   - Basis: reproducibility/native_results.py has no load wait; only compare_arb.py implements a --load-threshold gate. The native JSON records system_cpu_busy_fraction_max per case but gates nothing. JR §9.1 states the same fact. The L/G in-run load range belongs to §9.5 (v09) and is not applied here.
7. **Table 5 caption (meaning of '-' cells)** (EV-13)
   - New text: `A hyphen marks runs that print no weights; the NC, SF and BSF runs print an infinite summary weight bound.`
   - Basis: The two root-only runs (gen-1000-d100-nw, gen-1e6-k500000-d30-nw) run without -w. The saved stdout of fail-complete-B1 (NC), fail-index-k-B1 (SF), windows-extra fail-bruns-k-B1 (BSF) and natural-fail-huge-alpha (NC) prints 'weights=0 max_weight_relradius<=inf'. All six rows show '-' in Table 5.
8. **§9.4 'Independent reference check', sentence after the Szegő display (refined p.27)** (NOPM-3, EV-9, port-opm-6)
   - New text: `The derivative is evaluated through the $(\alpha+1,\beta+1)$ family \cite{r5}, Eq.~18.9.15, and gamma values through Arb, rather than through node products, eigenvector bounds, or MPFR log-gamma.`
   - Basis: r5 is the DLMF. DLMF 18.9.15 is d/dx P_n^(α,β) = ½(n+α+β+1)P_{n-1}^(α+1,β+1), the identity the checker uses. [33] (Szegő) does not support MPFR log-gamma and is already cited at the display. Text taken from aligned v08.tex:111-112 / CHANGES-v5 v08-5.
9. **§9.4 'Independent reference check', the 'When the program names only the first five...' paragraph** (VO-7, port-opm-14)
   - New text: `...their statuses assert. When the program names only the first five undecided entries ... (same paragraph)`
   - Basis: Layout only. The aligned v08.tex:114-120 keeps this sentence group in one paragraph.
10. **§9.4 'Across Table 5...' paragraph (refined p.27)** (VO-7)
   - New text: `...39,751 radius containments. The checker confirmed all 39,711 ... (one paragraph)`
   - Basis: Layout only. The aligned source had a single paragraph here, and the measured +17.5 pt gap shows a spurious break. The authors' rewording is kept.
11. **§9.4 'Across Table 5...' paragraph (refined p.27)** (port-opm-7)
   - New text: `No checked claim failed.`
   - Basis: The preceding sentence reports five DNC weights differing from the correctly rounded value. They are permitted by the DIGITS_NOT_CERTIFIED status (fail-digits-B70 in native-results.json), so 'checked claim' avoids an apparent contradiction. Aligned wording (CHANGES-v5 v08-7).
12. **§9.4 'Normalization sweep', first paragraph (refined p.27)** (EV-11, cross-5)
   - New text: `2,017 weights and 1,965 moment inclusions through degree 4 in 393 complete-rule runs.`
   - Basis: From results/2026-10-07-windows-sweep/normalization-sweep.json: summary.total.sum_rules_verified = 393. A recount of moment_orders_verified gives [0,1,2,3,4] in 393 runs and [] in 38, a total of 1,965 inclusions. This matches JR §9.3 wording and OPM's own per-moment usage of 'moment inclusions'.
13. **§9.4 'Normalization sweep', second paragraph (refined p.27)** (EV-5, port-opm-5, NOPM-4)
   - New text: `seven with $\alpha+\beta+1<0$,`
   - Basis: Per the verified finding, the 105 sweep pairs in normalization-sweep.json have α+β<0 for 25, α+β+1<0 for 7 and α+β+1=0 for 7 (summary.lngamma_features 's+1<0' = 7). Aligned v08.tex:140 wording.
14. **§9.4 'Linux reproduction' (refined p.28)** (cross-13)
   - New text: `Python 3.12.15, and python-flint 0.9.0`
   - Basis: results/2026-10-07-linux/README.md line 7: 'Python 3.12.15'. JR §9.4 gives the same version.

Reviewer corrections:
- Review verdict: all 13 of the editor's changes are correct, minimal and in OPM's own voice. I checked each fact against the saved evidence. (a) 'requests through 10^4 digits': only gen-50-k0-d10000 uses -d 10000. (b) 'Native runs were not load-gated': native_results.py has no load wait or threshold and only records system_cpu_busy_fraction; only compare_arb.py has --load-threshold. JR d08.tex:17 says the same. (c) The Table 5 hyphen note matches the data. The six '-' rows are the two runs without -w plus fail-complete-B1, fail-index-k-B1, windows-extra fail-bruns-k-B1 and natural-fail-huge-alp ...
- Reviewer fix (typography, pre-existing): in 'Cost and resource behavior', the unit 's;' was stranded at the start of a line after '0.5-0.65'. Changed 'approximately 0.5-0.65 [newline] s; the' to 'approximately 0.5-0.65~s; [newline] the' (tie only, no wording change). Verified in the full-build render: agents/fix/v08-review/g-p28.png.

### Sections 9.5-11, Tables 6-7 (`v09.tex`)

1. **Section 9.5, first paragraph (route S description) plus merged following paragraph** (cross-3, port-opm-14)
   - New text: `Route \textbf{S} is an author-written selected-node method: it brackets from $[-1,1]$ using Sturm counts, refines by Newton, proves the index with exact dyadic endpoint counts, and encloses the weight without using \JR{} output. It was written by the authors on python-flint and reuses the counting, locating and weight code of the reference checker of Section~\ref{sec:9.4}. All three routes ran under Python 3.14.0 ...`
   - Basis: reproducibility/compare_arb.py docstring lines 43-46 (route S 'written as Python user code on python-flint ... with its machinery (arb_reference.py ...) imported, not copied') and lines 1380, 1389, 1406, 1421 (ref.locate, ref.side, ref.weight). The paragraph break before 'All three routes' was removed, as in the aligned source (docs/articles/2026-10-16-aligned/v5/chunks/v09.tex line 4).
2. **Section 9.5, 'What is timed', paragraph on overhead and load** (cross-2, EV-6, cross-7)
   - New text: `The trivial \JR{} process took 12.6 ms (13.0 ms in the S* session). Outside the timed in-process work, the Python worker spent about 83-104 ms per L/G case on interpreter start-up, imports, route G's FLINT interface loading and teardown; exact rounding checks took at most 0.14 s per case; for route S at $n\ge 10^6$, a further 0.1-1.5 s of in-worker time fell outside the timed phases. ... this gate did not control load during execution. In the L/G session the recorded load during runs, including the measured process, was 0.0-81.2\%.`
   - Basis: Recomputed from results/2026-10-07-windows-compare/compare-arb.json: median alt_wall - alt_compute - alt_exact_checks over the 24 L/G cases = 0.08338-0.10348 s (max G 1/2,-1/3 n=400); max alt_exact_checks 0.1389 s; run_busy over all samples 0.0-81.2 (max G 1/3,-1/4 n=20); baselines.jacobiroots_trivial median 0.01263 s (L/G) and 0.01302 s in 2026-10-07-windows-compare-single (S*). other_in_worker medians at n>=10^6 in the S* session 0.128/0.134/1.482 s; compare_arb.py process_breakdown (lines 171 ...
3. **Table 6 caption** (cross-3, cross-6)
   - New text: `S*: author-written selected-node Arb route. Process columns include each executable's setup, normalization and requested rounding; the kernel column excludes exact rounding decisions. The standalone article \cite{r47} reports for the same L and G runs an in-process time that also includes the exact rounding decisions.`
   - Basis: compare-arb.json medians: L n=100 d=100 alt_compute 2.76 ms vs compute+exact 4.44 ms (JR Table 8); L n=1000 d=1000 0.646 s vs 0.785 s; JR's S rows come from the quiet session, hence 'L and G runs'. Table still fits on one landscape page.
4. **Section 9.5, 'Selected-node route' second paragraph** (OI-7)
   - New text: `A later rerun with a 10\% load gate, made after snapshot \texttt{v1.0.1}, is reported in \cite{r47}; it is not used here. A compiled implementation of route S was not run.`
   - Basis: results/2026-10-07-windows-compare-single-quiet/compare-arb.json: generated 2026-10-07 22:06:23 UTC, settings.load_threshold 10.0; tag v1.0.1 commit 7522b27 dated 2026-10-07 20:14 +0400 (16:14 UTC) and its tree has no -quiet results directory. Wording follows review section 1 ('A later rerun with a 10 % load gate is reported in [47]; it is not used here') and the OI-7 corrected text.
5. **Section 9.5, 'Ties and comparison scope'** (EV-7, cross-4)
   - New text: `In a harness tie test, route G can return the exact singleton ball $[1/4, 1/4]$ and then decide 0.3; whether it does depends on the isolation path, and a ball of positive width cannot decide the tie. Route L has no exact midpoint resolver; route S resolves exact node ties only for $n\le 2000$ and has no weight-tie resolver.`
   - Basis: test_compare_arb.py lines 489-505 accept either outcome (exact ball or 'isolation did not decide every node'); the 2176-bit figure exists only in comments (compare_arb.py 39-41) and no saved record shows the run; python-flint is not installed locally, so it could not be rerun. compare_arb.py docstring lines 70-71 (node tie only for n<=2000 via arb_reference, weight tie never), lines 1394-1399 and 1426, arb_reference.py:67 EXACT_N_MAX = 2000; route L docstring lines 6-10 (precision doubling only) ...
6. **Section 9.7, last paragraph** (OI-3, EV-2, EV-3, OI-4)
   - New text: `The independent formulation audit, its exact witnesses, a standard-library replay checker and a SHA-256 checksum manifest are supplied with this report as Supplement S1. The software is released under the MIT licence; the licence file was added in release \texttt{v1.0.2}, whose C++ source is unchanged. The source-and-evidence snapshots are available to reviewers on request; a public archive with a DOI will accompany publication. Output values with radii ...`
   - Basis: User decisions 2 and 3; reproducibility/formulation_audit/README.md (files audit_formulation.py, replay_formulation_witnesses.py using only the Python standard library, formulation_witnesses.json.gz, SHA256SUMS). git show v1.0.2:LICENSE = MIT License; v1.0.1 has no LICENSE (EV-3 evidence); git diff v1.0.1 v1.0.2 -- '*.cpp' '*.h' is empty and main.cpp is the only C++ file. No untagged repository path is cited.
7. **Section 11, last paragraph** (NOPM-9, VO-6)
   - New text: `The report connects the thesis and secular-equation work ...`
   - Basis: User decision 6 (OPM refers to itself as 'this report'); OPM elsewhere calls itself the companion report and [47] the standalone article.
8. **tests/v09_test.tex (test only)** ((test wrapper support))
   - New text: `added \newlabel{sec:9.4}{{9.4}{25}{}{subsection.9.4}{}} and \@namedef{b@r47}{47}`
   - Basis: Stand-ins for the new \ref{sec:9.4} (label defined in chunks/v08.tex line 3) and \cite{r47} (bibitem in chunks/v10.tex line 100) so the chunk test compiles without undefined references.

Reviewer corrections:
- Section 9.5 route S description: the editor's added sentence 'It was written by the authors on python-flint and reuses ...' repeated 'author-written' from the sentence before it. Changed it to 'It runs on python-flint and reuses the counting, locating and weight code of the reference checker of Section 9.4.' The claim of shared code is unchanged and grounded in compare_arb.py: the docstring says arb_reference machinery is 'imported, not copied', and the code calls ref.locate, ref.side and ref.weight.

### Appendices, Declarations, references (`v10.tex`)

1. **Declarations, 'Use of AI-assisted tools'** (OI-8, cross-10)
   - New text: `Claude Code (Anthropic) assisted the general-rational software extension, the certified weights, the regression and verification suites, the Arb reference checker, the measurement tooling, the code-to-manuscript audit and proposed manuscript revisions, under the second author's direction. ChatGPT (OpenAI) assisted mathematical drafting and review, source analysis, formulation-audit and verification-code preparation, manuscript integration and editing. Jenni AI assisted academic editing and review comments. The authors retain responsibility for the mathematics, software, evidence, citations and ...`
   - Basis: User decision 6: both AI-use statements identical, using the OI-8 text verbatim. The OI-8 evidence is that refined OPM contains Claude-Code-drafted aligned text (CHANGES-v5.md).
2. **Declarations, new paragraphs after the AI-use statement** (OI-5, NOPM-2)
   - New text: `\textbf{Funding.} [To be added.] \textbf{Competing interests.} [To be added.]`
   - Basis: User decision 4: clearly marked Funding and Competing-interests placeholders in the OPM Declarations.
3. **Declarations, 'Data and code identification': licence and access** (EV-3, OI-4, OI-9, NOPM-2)
   - New text: `... 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9. The software is released under the MIT licence. ... Access to the recorded source-and-evidence snapshot is required to replay the native experiments. The source-and-evidence snapshots are available to reviewers on request; a public archive with a DOI will accompany publication. Predecessor ...`
   - Basis: User decision 3. `git show v1.0.2:LICENSE` begins 'MIT License / Copyright (c) 2026 Revaz Chikashua'. `git diff --stat v1.0.1 v1.0.2 -- main.cpp` is empty, so the licensed v1.0.2 source is the same C++ source as v1.0.1. The repository, tag and commit identification is kept.
4. **Declarations, 'Data and code identification': S1 sentence** (OI-3, EV-2)
   - New text: `The independent small-order formulation audit, its exact witnesses and their checksum manifest form Supplement S1, which is supplied with this report as supplementary material.`
   - Basis: User decision 2. S1 exists: reproducibility/formulation_audit/README.md lists audit_formulation.py, replay_formulation_witnesses.py, formulation_witnesses.json.gz and the SHA256SUMS checksum manifest. No untagged repository path is cited. The file name SHA256SUMS was first written into the sentence, but it caused a 23 pt overfull line, so the sentence says 'checksum manifest'.
5. **Declarations, 'Data and code identification': predecessor records** (EV-8, OI-11)
   - New text: `Predecessor records are distinct from this native release and are not part of Supplement S1; [identification of the v3 report to be added].`
   - Basis: S1 now exists, and its README file list and checks hold only formulation-audit material, so the claim that a 'supplementary record' identifies the predecessor records is false. No v3 report or record exists in the repository (`git log --all`; docs/articles holds only the 2026-10-16-aligned folder), so the reference can only be a marked placeholder for the authors, in the style of decision 4.
6. **Ref [1]** (NOPM-11, VO-4)
   - New text: `Supervisor: Tamaz Vashakmadze; author-supplied thesis.`
   - Basis: The year 2009 already appears before 'Supervisor', so the second one is a duplicate. This is a format fix only.
7. **Ref [3]** (EV-3, OI-4, OI-9, VO-4, port-opm-14)
   - New text: `... version 1.0.1, 2026. Evidence release v1.0.1, commit 7522b27d9b113e0a357036d866b3becbc8208d37; C++ source identical to 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9. Released under the MIT licence; available to reviewers on request. URL \url{https://github.com/rezochika/JacobiRoots/tree/v1.0.1}.`
   - Basis: User decision 3 applied to ref [3]: MIT LICENSE in v1.0.2, with main.cpp identical to v1.0.1. Moving the evidence note ahead of the URL (fix proposed in VO-4/port-opm-14) also removed the baseline's underfull, stretched [3] (badness 10000 warning gone; render checked).
8. **Ref [4]** (NOPM-11, VO-4)
   - New text: `Efficient spectral-Galerkin method I. Direct solvers`
   - Basis: The published title has 'Direct' capitalized, and v5 printed 'I. Direct solvers' (VO-4 evidence).
9. **Ref [13]** (NOPM-11, VO-4)
   - New text: `characteristic polynomial. Preprint arXiv:2011.12573, 2020. \vtendoi{10.48550/arXiv.2011.12573}.`
   - Basis: VO-4/NOPM-11: label the arXiv entry and give the DOI in the same form as the other entries (v5 printed 'doi: 10.48550/arXiv.2011.12573'). 'Preprint' was added because without it the first line was stretched (underfull, badness 7869).
10. **Ref [37]** (port-opm-12, NOPM-11)
   - New text: `Society for Industrial and Applied Mathematics, Philadelphia, PA, 1998.`
   - Basis: CHANGES-v5.md v10-5 intended text 'Philadelphia, PA: Society for Industrial and Applied Mathematics, 1998'. Every other book in the list gives its city.
11. **Ref [47]** (cross-12, EV-13, VO-3, OI-12, NOPM-11)
   - New text: `Standalone mathematical-software manuscript, 2026. Evidence snapshot v1.0.2; shares the native correctness evidence with this companion report and reports the later selected-node comparison.`
   - Basis: Removes the stray '., 2026' and puts the year after the status, using the wording proposed in NOPM-11. No 'submitted to' status is added, because nothing records a submission (VO-3 verifier).
12. **Whole chunk: bibliography page ranges** (VO-1, NOPM-10, port-opm-13, OI-12 (dash part))
   - New text: `All 26 written with a plain hyphen, e.g. 1558:1164-1166, 15(6):1489-1505, 35(2):A652-A674, pages 303-310`
   - Basis: User decision 1 (plain hyphen for every dash, including page ranges). A check of the source finds 0 '--', 0 U+2013/U+2014 and 0 \textendash/\textemdash. The compiled PDF text has 0 U+2013 and 0 U+2014. Name pairs (Gauss-Jacobi, Leverrier-Faddeev, Faddeev-LeVerrier) and [7] '27(1-3)' were already hyphens.

Reviewer corrections:
- Declarations, S1 sentence: 'its exact witnesses and their checksum manifest' was inaccurate. Per reproducibility/formulation_audit/README.md and SHA256SUMS, the manifest covers all three S1 files (audit_formulation.py, replay_formulation_witnesses.py and formulation_witnesses.json.gz), not only the witnesses. It now reads 'its exact witnesses and a checksum manifest form Supplement S1'.
- Declarations, licence sentence: the Declarations identify v1.0.1, and `git ls-tree v1.0.1` lists no LICENSE file (the MIT LICENSE first appears in v1.0.2, with main.cpp unchanged: `git diff --stat v1.0.1 v1.0.2 -- main.cpp` is empty). A bare 'The software is released under the MIT licence.' therefore invites the NOPM-2 objection. The sentence now carries the clarification already printed in OPM Section 9.7 (chunk v09): 'The software is released under the MIT licence; the licence file was added in release \texttt{v1.0.2}, whose C++ source is unchanged.' A first scripted insert of this clause pr ...

### Whole-draft assembly and cross-check

- preamble.tex: added \usepackage{afterpage}, as the v08 editor asked. Without it the 'Native results' paragraph sat alone on a nearly empty page before the landscape Table 5. Now p.25 fills and Table 5 is on pp.26-27.
- chunks/v09.tex: wrapped the landscape Table 6 block in \afterpage{...}, with the same \providecommand fallback as v08 (layout only, as the v08 editor suggested). Before this, p.29 held only ~6 lines of Section 9.5 (bottom y=146) ahead of Table 6. Now p.29 is filled by the rest of Section 9.5 and 9.6, Table 6 is on p.30, and Table 7 stays at the top of p.31 after the existing \newpage. Text order and wording are unchanged.
- chunks/v10.tex Declarations: merged the duplicated access sentences, as the v09 editor asked ('replace Access to the recorded ... snapshot is required'). It now reads: 'The source-and-evidence snapshots, which are required to replay the native experiments, are available to reviewers on request; a public archive with a DOI will accompany publication.' The decision-3 wording is kept and the paragraph is one line shorter.
- OPM Table 5 and Section 9.4 (v5/chunks/v08.tex): the n = 3000 minimum was printed '33' (table cell 33$^\dagger$ and text range '33-38.9 s'), while JR Table 5 and JR Section 9.2 print '33.0'. The saved record (2026-10-07-windows-repeats, wall_min_s 33.03, formatter output 33.0) supports 33.0, so OPM now prints '33.0$^\dagger$' and '33.0-38.9~s'. The tie keeps the unit on the same line as its range. Line breaks match the earlier build, and only pages 26 and 28 changed. All 40 Table 5 rows now agree token for token between the drafts.

### Final consistency edits

Made after the review rounds; where one overlaps an entry above, it amends that entry.

- **Reference [47] annotation.** Now says that [47] shares the native correctness evidence and the L and G comparison runs with this report, and reports the later load-gated selected-node comparison (OPM Table 6 caption already states that [47] reports the same L and G runs).
- **Reference [3].** Adds "a public archive with a DOI will accompany publication", matching JR [7] and the Declarations.
- **Declarations, Use of AI-assisted tools.** Claude Code is now also credited with "the formulation audit of Supplement S1" (the S1 scripts were written with Claude Code on 2026-10-16). The text stays word-for-word identical to JR.
- **Section 9.3, the n = 2, (0,6) example.** S1 confirms the nodes 13/15 and 1/3 by exact evaluation and Sturm counts and obtains only the weights 100/7 and 4 by integrating the cardinal polynomials against (1+x)^6 (mu0 = 128/7); the text now says so (S1 verification of 2026-10-17).
- **Declarations, data and code identification.** The list of S1 contents now includes the standard-library replay checker, as Sections 9.3 and 9.7 already did.

## Not changed: needs the authors

- Real affiliations, addresses, e-mail addresses, ORCIDs, corresponding author, funding and competing interests (placeholders are marked with square brackets).
- Repository visibility: `github.com/rezochika/JacobiRoots` is still private, so the URLs in the references return 404 to the public. The text now says access is on request and a DOI archive will accompany publication; create that archive (Zenodo or Software Heritage) before publication and cite its DOI.
- AI-use statement: it still credits ChatGPT with "formulation-audit and verification-code preparation". Supplement S1 as now supplied was written with Claude Code; keep the ChatGPT clause only if it describes earlier work.
- Cover letter: disclose the companion manuscript to the editor.
- Issue date on the title line.
- Whether to call [47] the "primary publication" (a priority decision; the disclosure was applied without that clause).
- A bibliography entry for the predecessor report v3 (the Declarations carry the placeholder "[identification of the v3 report to be added]").
- Name forms in the references ("Revaz" in [1] and [3], "Rezo" in [2]) need the published bylines.
- Layout: page 36 holds only references [45]-[47]; page 22 ends early because Table 2 does not fit below Section 9.1. Both are layout only and will change with the real affiliations.

Findings that recommended restoring en dashes were overridden by decision 1. Findings listed under one chunk but located in another were applied in the chunk that holds the text.

## Word diff: refined draft to fixed draft

Generated from the two PDFs (`tools/textdiff.py`); running headers that moved between pages also show up as insert/delete pairs.

```text
original tokens 27338, rebuilt tokens 28095, similarity 0.9227

[insert] ...Jacobi nodes and weights Tamaz Vashakmadze Revaz Chikashua
   ORIG: 
   NEW : [ Affiliations , addresses , e - mail addresses and ORCIDs to be added ] Corresponding author : [ to be added ]
   then: Companion report - evidence snapshot v1 . 0

[replace] ...snapshot v1 . 0 . 1 Abstract This
   ORIG: article
   NEW : report
   then: connects orthogonal - polynomial boundary - value discretization

[replace] ..., generic complete - rule isolation , and
   ORIG: a user
   NEW : an author
   then: - written selected - node route , with

[insert] ...a reproducible formulation and independently checked implementation ,
   ORIG: 
   NEW : shared with the standalone article [ 47 ] and
   then: connected to the earlier variational and secular -

[replace] ...a fixed commit [ 3 ] . The
   ORIG: article
   NEW : report
   then: has four connected components . First , an

[insert] ...coefficient and adjugate recurrences have checked exact divisions
   ORIG: 
   NEW : Orthogonal - polynomial methods
   then: and a parity symmetry . Third , the

[delete] ...nodes alone do not certify accurate weights .
   ORIG: Orthogonal - polynomial methods
   NEW : 
   then: The classical ingredients are identified as such :

[insert] ...native correctness evidence , and reports a later
   ORIG: 
   NEW : load - gated
   then: selected - node comparison session . The overlapping

[replace] ...later selected - node comparison session . The
   ORIG: overlapping software descriptions
   NEW : algorithm description
   then: and results are not separate experimental contributions .

[replace] ...comparison session . The overlapping software descriptions and
   ORIG: results
   NEW : native correctness evidence in Sections 5 and 9 . 3 - 9 . 5 are shared with [ 47 ] ; they
   then: are not separate experimental contributions . The evidence

[replace] ...The overlapping software descriptions and results are not
   ORIG: separate experimental contributions
   NEW : independent confirmations
   then: . The evidence snapshot used here remains v1

[replace] ...and results are not separate experimental contributions .
   ORIG: The
   NEW : This report uses
   then: evidence snapshot used here remains v1 . 0

[delete] ...not separate experimental contributions . The evidence snapshot
   ORIG: used here remains
   NEW : 
   then: v1 . 0 . 1 . 1 .

[insert] ...used here remains v1 . 0 . 1
   ORIG: 
   NEW : ( 7522b27 ) ; [ 47 ] uses v1 . 0 . 2 , which has the same C + + source and native records
   then: . 1 . 1 . Relationship to the

[replace] ...arithmetic The measured route first isolates all roots
   ORIG: User
   NEW : Author
   then: - written Arb route S ( Section 9

[insert] ...A posteriori Sturm counts User rounding loop ;
   ORIG: 
   NEW : exact node - tie test only for n ≤ 2000 ;
   then: no general tie resolver in timed route Yes

[replace] ...posteriori Sturm counts User rounding loop ; no
   ORIG: general
   NEW : weight -
   then: tie resolver in timed route Yes ; 12

[delete] ...User rounding loop ; no general tie resolver
   ORIG: in timed route
   NEW : 
   then: Yes ; 12 - 19 passes in measured

[replace] ...- input interface is not established here JacobiRoots
   ORIG: ( this work )
   NEW : [ 3 ] , [ 47 ]
   then: Exact rational α , β > - 1

[replace] ...is claimed as new in isolation . The
   ORIG: user
   NEW : author
   then: - written Arb route in Section 9 .

[insert] ...are reported as exploratory because of concurrent load
   ORIG: 
   NEW : ; a later load - gated session is reported in [ 47 ]
   then: . The evidence does not establish a uniformly

[replace] ...) , λfor a Gegenbauer parameter , and
   ORIG: θ for
   NEW : an unsubscripted θfor
   then: the numerical value of the formal parameter t

[replace] ...t . The symbol Lwithout subscript denotes the
   ORIG: denominatorclearing
   NEW : denominator - clearing
   then: multiplier ; N ( t ) is a

[insert] ..., convergence from every initial vector still requires
   ORIG: 
   NEW : the spectral - radius condition
   then: ρ ( B - 1R ) < 1

[delete] ..., the diagonal in ( 30 ) vanishes
   ORIG: and ak = 0
   NEW : 
   then: and b2 1 = 2a + 3 ,

[replace] ...equal - parameter case it is sufficient that
   ORIG: m
   NEW : mG
   then: = ⌊ n / 2 ⌋ residual intervals

[insert] ...once at c ± 3ρwith doubled working precision
   ORIG: 
   NEW : 2P
   then: . Decided counts that violate ( 44 )

[delete] ...[ 39 ] , [ 40 ] .
   ORIG: Orthogonal - polynomial methods
   NEW : 
   then: The supported binary exponents of μ0 , K

[insert] ...x | < 2224 . When weights are
   ORIG: 
   NEW : Orthogonal - polynomial methods
   then: requested , an out - of - range

[delete] ...D - j # . ( 55 )
   ORIG: Orthogonal - polynomial methods
   NEW : 
   then: Proof . The true node factors belong to

[insert] ...the result but cannot invalidate inclusion . □
   ORIG: 
   NEW : Orthogonal - polynomial methods
   then: Algorithm 4 ( complete - rule weights )

[insert] ...γj ( uj ) 0 ≤ σ .
   ORIG: 
   NEW : Consequently
   then: Orthogonal - polynomial methods Consequently η - σ

[delete] ...0 ≤ σ . Orthogonal - polynomial methods
   ORIG: Consequently
   NEW : 
   then: η - σ ≤ | ( uk )

[replace] ...a successful status gives exit code 0 ;
   ORIG: an unsuccessful status gives
   NEW : otherwise the exit code is
   then: 1 . Exit code 2 reports invalid input

[insert] ...code 0 ; an unsuccessful status gives 1
   ORIG: 
   NEW : , unless one of the following forces 2
   then: . Exit code 2 reports invalid input ,

[insert] ...refusal of Section 5 . 7 ; a
   ORIG: 
   NEW : failed
   then: write failure can follow a successful certification .

[replace] ...of Section 5 . 7 ; a write
   ORIG: failure
   NEW : to standard output gives 2 whatever the status , and a failed write to the output file
   then: can follow a successful certification . Orthogonal -

[insert] .... 7 ; a write failure can follow
   ORIG: 
   NEW : only
   then: a successful certification . Orthogonal - polynomial methods

[insert] ...write failure can follow a successful certification .
   ORIG: 
   NEW : The degree bound is ⌊ LONG_MAX / 4 ⌋ , which is 536 , 870 , 911 with a 32 - bit long . With a 64 - bit long it exceeds the C + + vector size limit of about 1 . 15 × 1018 ; a larger degree that reaches the binary64 start arrays aborts through an uncaught
   then: Orthogonal - polynomial methods If nodes are certified

[insert] ...a successful certification . Orthogonal - polynomial methods
   ORIG: 
   NEW : std : : length_error instead of returning exit code 2 .
   then: If nodes are certified but a weight is

[insert] ...the whole run , not to each root
   ORIG: 
   NEW : or weight
   then: line ; diagnostics identify a limited number of

[replace] .... Arithmetic cost and relation to the other
   ORIG: article
   NEW : report
   then: components At fixed arithmetic precision , a Newton

[insert] ...with E = In , within the standard
   ORIG: 
   NEW : Orthogonal - polynomial methods
   then: adjugate framework [ 10 ] , [ 12

[delete] ...[ 10 ] , [ 12 ] .
   ORIG: Orthogonal - polynomial methods
   NEW : 
   then: 6 . 2 . From the variational equation

[insert] ...every entrywise division by dis exact coefficientwise .
   ORIG: 
   NEW : Orthogonal - polynomial methods
   then: Proof . Expand adj ( zE - F

[delete] ...- 1 - k . ( 69 )
   ORIG: Orthogonal - polynomial methods
   NEW : 
   then: Its leading coefficient is bS0 = J .

[insert] ...spectral parameter by an ordinary monic determinant .
   ORIG: 
   NEW : Orthogonal - polynomial methods
   then: 7 . Certified parameter and coefficient evaluation 7

[delete] ...ηθ , the mean - value theorem gives
   ORIG: Orthogonal - polynomial methods
   NEW : 
   then: | c ( θ ) - c (

[insert] ...1 and zero - extended coefficients , define
   ORIG: 
   NEW : Orthogonal - polynomial methods
   then: g ( z2 ) = ( - 1

[delete] ..., r ) k after rGraeffe steps .
   ORIG: Orthogonal - polynomial methods
   NEW : 
   then: The roots of gare the squares of the

[insert] ...and NumPy 2 . 4 . 4 .
   ORIG: 
   NEW : Orthogonal - polynomial methods
   then: Table 2 . Retained Poisson experiment . DoF

[insert] ...Quadrature L2 error Residual κ2 1 . 85978
   ORIG: 
   NEW : ×
   then: 10 - 3 1 . 73014 10 -

[insert] .... 85978 10 - 3 1 . 73014
   ORIG: 
   NEW : ×
   then: 10 - 3 2 . 80 10 -

[insert] .... 73014 10 - 3 2 . 80
   ORIG: 
   NEW : ×
   then: 10 - 17 10 . 347806 1 .

[insert] ...- 17 10 . 347806 1 . 55318
   ORIG: 
   NEW : ×
   then: 10 - 5 1 . 43325 10 -

[insert] .... 55318 10 - 5 1 . 43325
   ORIG: 
   NEW : ×
   then: 10 - 5 4 . 45 10 -

[insert] .... 43325 10 - 5 4 . 45
   ORIG: 
   NEW : ×
   then: 10 - 16 35 . 559355 6 .

[insert] ...- 16 35 . 559355 6 . 93146
   ORIG: 
   NEW : ×
   then: 10 - 8 6 . 37140 10 -

[insert] .... 93146 10 - 8 6 . 37140
   ORIG: 
   NEW : ×
   then: 10 - 8 1 . 08 10 -

[insert] .... 37140 10 - 8 1 . 08
   ORIG: 
   NEW : ×
   then: 10 - 19 89 . 049475 1 .

[insert] ...- 19 89 . 049475 1 . 92274
   ORIG: 
   NEW : ×
   then: 10 - 10 1 . 76466 10 -

[insert] .... 92274 10 - 10 1 . 76466
   ORIG: 
   NEW : ×
   then: 10 - 10 5 . 72 10 -

[insert] .... 76466 10 - 10 5 . 72
   ORIG: 
   NEW : ×
   then: 10 - 17 187 . 706548 3 .

[insert] ...- 17 187 . 706548 3 . 64153
   ORIG: 
   NEW : ×
   then: 10 - 13 3 . 33567 10 -

[insert] .... 64153 10 - 13 3 . 33567
   ORIG: 
   NEW : ×
   then: 10 - 13 2 . 22 10 -

[insert] .... 33567 10 - 13 2 . 22
   ORIG: 
   NEW : ×
   then: 10 - 16 352 . 308899 7 .

[insert] ...- 16 352 . 308899 7 . 5
   ORIG: 
   NEW : ×
   then: 10 - 15 7 . 0 10 -

[insert] .... 5 10 - 15 7 . 0
   ORIG: 
   NEW : ×
   then: 10 - 15 2 . 23 10 -

[insert] .... 0 10 - 15 2 . 23
   ORIG: 
   NEW : ×
   then: 10 - 16 607 . 524315 The v3

[replace] ...× 10 - 14 in the corresponding solution
   ORIG: coef - Orthogonal - polynomial methods ficient
   NEW : coefficient
   then: , and 3 × 10 - 14 in

[replace] ...reference brackets of width at most 10 -
   ORIG: 90
   NEW : 200 , each confirmed by exact Sturm counts at both endpoints
   then: . Untrusted vectors are generated at 100 decimal

[insert] ...parameter sums , reflection , proximity to the
   ORIG: 
   NEW : Orthogonal - polynomial methods
   then: admissibility boundary , and an asymmetric larger parameter

[delete] ...log - gamma normalization using unnormalized weights .
   ORIG: Orthogonal - polynomial methods
   NEW : 
   then: Table 4 . Independent formulation checks . The

[replace] ...checks . The audit uses Python 3 .
   ORIG: 13
   NEW : 14
   then: . 5 , SymPy 1 . 14 .

[replace] ...The audit uses Python 3 . 13 .
   ORIG: 5
   NEW : 0
   then: , SymPy 1 . 14 . 0 [

[insert] ...) = ( 0 , 6 ) ,
   ORIG: 
   NEW : exact evaluation and Sturm counts confirm the indexed zeros , and
   then: direct integration gives ( ξ0 , ξ1 )

[insert] ...( 0 , 6 ) , direct integration
   ORIG: 
   NEW : of the cardinal polynomials against ( 1 + x ) 6
   then: gives ( ξ0 , ξ1 ) = (

[insert] ...0 , 6 ) , direct integration gives
   ORIG: 
   NEW : the weights :
   then: ( ξ0 , ξ1 ) = ( 13

[replace] ...( 100 / 7 , 4 ) ,
   ORIG: checking
   NEW : with μ0 = 128 / 7 ; both pairs lie inside the audited reference intervals . This checks
   then: both the asymmetric node convention and the unnormalized

[insert] ...This replay uses neither SymPy nor mpmath .
   ORIG: 
   NEW : It reproduces every count , and neither the audit nor the replay reports a failure .
   then: In the repository ' s own test suite

[insert] ...in Section 9 . 4 . Supplement S1
   ORIG: 
   NEW : , supplied with this report as supplementary material ,
   then: contains audit_formulation . py , replay_formulation_witnesses . py

[delete] ...audit_formulation . py , replay_formulation_witnesses . py ,
   ORIG: and
   NEW : 
   then: formulation_witnesses . json . gz , with its

[replace] ..., and formulation_witnesses . json . gz ,
   ORIG: with its
   NEW : and the
   then: checksum manifest . The predecessor symmetric - root

[insert] ...json . gz , with its checksum manifest
   ORIG: 
   NEW : SHA256SUMS
   then: . The predecessor symmetric - root results are

[insert] ...The executable SHA - 256 is 8db53f0be6e29100ed0fa0cb80a5083eafba00d2619eebb13b59082ad1c59946 .
   ORIG: 
   NEW : Orthogonal - polynomial methods
   then: Runs are singlethreaded . CTest ' s single

[replace] ...SHA - 256 is 8db53f0be6e29100ed0fa0cb80a5083eafba00d2619eebb13b59082ad1c59946 . Runs are
   ORIG: singlethreaded
   NEW : single - threaded
   then: . CTest ' s single regression target passed

[delete] ...The evidence tooling has 139 unit tests .
   ORIG: Orthogonal - polynomial methods
   NEW : 
   then: Native results . Table 5 records 40 runs

[replace] ...selected pairs reach n = 107 ; requests
   ORIG: of
   NEW : through
   then: 104 digits occur in separate smaller - order

[insert] ...Linux reproduction below ran all 40 together .
   ORIG: 
   NEW : Independent reference check . A separate Arb - based program shares no source code with JacobiRoots and differs in its polynomial normalization , arithmetic model , weight formula , and gamma implementation ; on Windows it ran under Python 3 . 14 . 0 with python - flint 0 . 9 . 0 ( FLINT 3 . 6 . 0 ) . It evaluates the standardnormalization recurrence [ 5 ] , Eq . 18 . 9 . 2 as a ratio recurrence in Arb [ 24 ] , [ 25 ] , rather than the monic Jacobi matrix in the program ' s integer and directed - rounding arithmetic . Both stacks ultimately use GMP , and FLINT links MPFR . Sturm sign counts at exact dyadic points x ∗ ± εprove the index independently . Szegő ' s formula [ 33 ] , Eq . ( 15 . 3 . 1 ) , gives the unnormalized weight : wj = 2α + β + 1Γ ( n + α + 1 ) Γ ( n + β + 1 ) Γ ( n + α + β + 1 ) n ! ( 1 - ξ2 j ) [ P ( α , β ) ′ n ( ξj ) ] 2 . The derivative is evaluated through the ( α + 1 , β + 1 ) family [ 5 ] , Eq . 18 . 9 . 15 , and gamma values through Arb , rather than through node products , eigenvector bounds , or MPFR log - gamma . Exact comparisons check every printed radius and every decimal that carries a rounding claim , together with output format , indices , summary maxima , status , and exit code . Failure cases are checked only for the weaker statements their statuses assert . When the program names only the first five undecided entries of a kind and reports the rest only by their number K , the unnamed entries cannot be attributed individually , and the checker only bounds their misroundings by K ; in Table 5 this affects only the DNC run , where all 15 unnamed entries are weights without a rounding claim . Complete rules are also checked for moment inclusions μ0 , . . . , μ4 , or through μ3 when n = 2 ; this native check is distinct from the through - 2n - 1 small - order audit . Across Table 5 , the checker verified 20 , 383 printed nodes and 19 , 368 printed unnormalized weights , comprising 20 , 369 index proofs , 39 , 726 rounding decisions , and 39 , 751 radius containments . The checker confirmed all 39 , 711 decimal outputs carrying a rounding claim . The other 15 rounding decisions examined unclaimed weights from the DNC run ; five differed from the correctly rounded value , consistently with that status . Of the containments , 14 in four weak - status runs establish only that the interval contains some zero . There were 526 additional comparisons with Arb ' s dedicated Gauss - Legendre routine [ 23 ] , at no more than 432 bits ; the checker ' s highest working precision , 33 , 505 bits , occurred in the d = 104 case . No checked claim failed . The signed ties 1 / 4 ↦ → 0 . 3 and - 1 / 4 ↦ → - 0 . 3 were confirmed in complete - rule and selected - node modes . These are counts of checked printed entries ; symmetry supplies reflected rule entries without new printed lines . Mutation tests of the checker alter digits , radii , indices , normalization , status , exit codes , and summary fields and require the corruptions to be rejected . Normalization sweep . Of the 34 Table 5 runs printing weights , 25 use the general MPFR log - gamma path ; these account for 16 , 837 checked weights . A separate sweep covers 105 distinct parameter pairs , 36 on closed forms and 69 on log - gamma , in 451 runs with n ∈ { 3 , 8 } and d ∈ { 30 , 100 } , including both modes . The 101 in - range pairs produced independently checked weights : 2 , 017 weights and 1 , 965 moment inclusions through degree 4 in 393 complete - rule runs . Four deliberately out - of - range pairs produced 20 predicted refusals . Thus 431 runs passed their certification checks , 20 were correctly refused , and none failed its expected outcome . Orthogonal - polynomial methods
   then: Table 5 . Native results of the pinned

[insert] ...runs , with ranges in the text .
   ORIG: 
   NEW : Native runs were not load - gated .
   then: Memory is peak working set . n +

[insert] ...the text . Memory is peak working set
   ORIG: 
   NEW : . A hyphen marks runs that print no weights ; the NC , SF and BSF runs print an infinite summary weight bound
   then: . n + w denotes nodes and unnormalized

[insert] ...4 . 91 × 10 - 100 33
   ORIG: 
   NEW : . 0
   then: † 9 . 3 all 3000 n +

[delete] ...3 † 1536 . 2 n + w
   ORIG: Orthogonal - polynomial methods n α β d Mode Status Node radius Weight rel . radius Time ( s ) Memory ( MiB ) Independent check
   NEW : 
   then: - 99 / 100 k = 0 IS

[insert] .... 0145 5 . 2 n + w
   ORIG: 
   NEW : Orthogonal - polynomial methods n α β d Mode Status Node radius Weight rel . radius Time ( s ) Memory ( MiB ) Independent check
   then: - 1 / 2 k = 1 IS

[delete] .... 3 5 intervals Orthogonal - polynomial methods
   ORIG: Independent reference check . A separate Arb - based program shares no source code with JacobiRoots and differs in its polynomial normalization , arithmetic model , weight formula , and gamma implementation ; on Windows it ran under Python 3 . 14 . 0 with python - flint 0 . 9 . 0 ( FLINT 3 . 6 . 0 ) . It evaluates the standardnormalization recurrence [ 5 ] , Eq . 18 . 9 . 2 as a ratio recurrence in Arb [ 24 ] , [ 25 ] , rather than the monic Jacobi matrix in the program ' s integer and directed - rounding arithmetic . Both stacks ultimately use GMP , and FLINT links MPFR . Sturm sign counts at exact dyadic points x ∗ ± εprove the index independently . Szegő ' s formula [ 33 ] , Eq . ( 15 . 3 . 1 ) , gives the unnormalized weight : wj = 2α + β + 1Γ ( n + α + 1 ) Γ ( n + β + 1 ) Γ ( n + α + β + 1 ) n ! ( 1 - ξ2 j ) [ P ( α , β ) ′ n ( ξj ) ] 2 . The derivative is evaluated through the ( α + 1 , β + 1 ) family and gamma values through Arb , rather than through node products , eigenvector bounds , or MPFR log - gamma [ 33 ] . Exact comparisons check every printed radius and every decimal that carries a rounding claim , together with output format , indices , summary maxima , status , and exit code . Failure cases are checked only for the weaker statements their statuses assert . When the program names only the first five undecided entries of a kind and reports the rest only by their number K , the unnamed entries cannot be attributed individually , and the checker only bounds their misroundings by K ; in Table 5 this affects only the DNC run , where all 15 unnamed entries are weights without a rounding claim . Complete rules are also checked for moment inclusions μ0 , . . . , μ4 , or through μ3 when n = 2 ; this native check is distinct from the through - 2n - 1 small - order audit . Across Table 5 , the checker verified 20 , 383 printed nodes and 19 , 368 printed unnormalized weights , comprising 20 , 369 index proofs , 39 , 726 rounding decisions , and 39 , 751 radius containments . The checker confirmed all 39 , 711 decimal outputs carrying a rounding claim . The other 15 rounding decisions examined unclaimed weights from the DNC run ; five differed from the correctly rounded value , consistently with that status . Of the containments , 14 in four weak - status runs establish only that the interval contains some zero . There were 526 additional comparisons with Arb ' s dedicated Gauss - Legendre routine [ 23 ] , at no more than 432 bits ; the checker ' s highest working precision , 33 , 505 bits , occurred in the d = 104 case . No check failed . The signed ties 1 / 4 ↦ → 0 . 3 and - 1 / 4 ↦ → - 0 . 3 were confirmed in complete - rule and selected - node modes . These are counts of checked printed entries ; symmetry supplies reflected rule entries without new printed lines . Mutation tests of the checker alter digits , radii , indices , normalization , status , exit codes , and summary fields and require the corruptions to be rejected . Normalization sweep . Of the 34 Table 5 runs printing weights , 25 use the general MPFR log - gamma path ; these account for 16 , 837 checked weights . A separate sweep covers 105 distinct parameter pairs , 36 on closed forms and 69 on log - gamma , in 451 runs with n ∈ { 3 , 8 } and d ∈ { 30 , 100 } , including both modes . The 101 in - range pairs produced independently checked weights : 2 , 017 weights and 393 moment sum rules . Four deliberately out - of - range pairs produced 20 predicted refusals . Thus 431 runs passed their certification checks , 20 were correctly refused , and none failed its expected outcome .
   NEW : 
   then: The sweep includes seven pairs with α +

[replace] ...using log - gamma ) , seven with
   ORIG: a negative sum
   NEW : α + β + 1 < 0
   then: , integers and half - integers above 216

[delete] ...09 s ) was within sample variation .
   ORIG: Orthogonal - polynomial methods
   NEW : 
   then: The program ' s internal newton and certificate

[insert] ...1000 , d = 1000 ) , 33
   ORIG: 
   NEW : . 0
   then: - 38 . 9 s ( n =

[insert] ...2 . 1 , Python 3 . 12
   ORIG: 
   NEW : . 15
   then: , and python - flint 0 . 9

[replace] ..., [ 26 ] . Route S is
   ORIG: a user
   NEW : an author
   then: - written selected - node method : it

[insert] ...and encloses the weight without using JacobiRoots output
   ORIG: 
   NEW : . It runs on python - flint and reuses the counting , locating and weight code of the reference checker of Section 9 . 4
   then: . All three routes ran under Python 3

[insert] ...process column does not isolate algorithmic speedup .
   ORIG: 
   NEW : Orthogonal - polynomial methods
   then: The trivial JacobiRoots process took 12 . 6

[insert] ...trivial JacobiRoots process took 12 . 6 ms
   ORIG: 
   NEW : ( 13
   then: . The Python worker added approximately 83 -

[replace] ...JacobiRoots process took 12 . 6 ms .
   ORIG: The
   NEW : 0 ms in the S * session ) . Outside the timed in - process work , the
   then: Python worker added approximately 83 - 97 ms

[replace] ...12 . 6 ms . The Python worker
   ORIG: added approximately
   NEW : spent about
   then: 83 - 97 ms for interpreter setup ,

[replace] .... The Python worker added approximately 83 -
   ORIG: 97
   NEW : 104
   then: ms for interpreter setup , imports and teardown

[replace] ...Python worker added approximately 83 - 97 ms
   ORIG: for
   NEW : per L / G case on
   then: interpreter setup , imports and teardown , plus

[replace] ...added approximately 83 - 97 ms for interpreter
   ORIG: setup
   NEW : start - up
   then: , imports and teardown , plus exact rounding

[insert] ...- 97 ms for interpreter setup , imports
   ORIG: 
   NEW : , route G ' s FLINT interface loading
   then: and teardown , plus exact rounding checks (

[replace] ...ms for interpreter setup , imports and teardown
   ORIG: , plus
   NEW : ;
   then: exact rounding checks ( at most 0 .

[replace] ...imports and teardown , plus exact rounding checks
   ORIG: (
   NEW : took
   then: at most 0 . 14 s per case

[replace] ...at most 0 . 14 s per case
   ORIG: ) and ,
   NEW : ;
   then: for route S at n ≥ 106 ,

[insert] ...for route S at n ≥ 106 ,
   ORIG: 
   NEW : a further
   then: 0 . 1 - 1 . 5 s

[insert] .... 1 - 1 . 5 s of
   ORIG: 
   NEW : in -
   then: worker setup . The source measurements use medians

[replace] ...1 - 1 . 5 s of worker
   ORIG: setup
   NEW : time fell outside the timed phases
   then: . The source measurements use medians of five

[insert] ...gate did not control load during execution .
   ORIG: 
   NEW : In the L / G session the recorded load during runs , including the measured process , was 0 . 0 - 81 . 2 % . Dedicated Legendre route . Arb ' s kernel times are consistently smaller in the measured Legendre cases . At n = 106 , d = 50 , they were 0 . 524 ms for an interior pair and 15 . 1 ms at the endpoint ; JacobiRoots process times were 2 . 66 and 2 . 68 s . At smaller orders interpreter startup can reverse the end - to - end process ranking . The result supports distinguishing a fast dedicated numerical kernel from a ready command - line service with explicit index , rounding , and status output , rather than claiming general superiority for JacobiRoots . General parameters , complete rules . For the two tested pairs ( 1 / 2 , - 1 / 3 ) and ( 1 / 3 , - 1 / 4 ) at d = 50 , JacobiRoots process times ranged from 40 . 4 - 41 . 8 ms at n = 100 to 444 - 450 ms at n = 400 ; route G process times were 158 - 161 ms and 4 . 49 - 4 . 82 s . At n = 100 , d = 200 , the alternative kernel alone was approximately equal to JacobiRoots ' whole - process time , while the Python process remained slower . The observed crossover depends on the timing boundary , precision and tested parameters . The measurements at n = 200 , 400 are consistent with different growth rates for these particular implementations , but are not asymptotic complexity estimates and do not establish a uniform crossover for arbitrary rational parameters . Selected - node route : exploratory timings . Route S needs no other zeros . Its search uses Sturm counts , cuts guided by the arcsine distribution , and bisection otherwise , followed by Newton , an index proof , and a Szegő - weight enclosure . It required 12 - 13 O ( n ) passes at d ≤ 100 , 16 at d = 1000 , and 19 at d = 104 . These experiments establish that the selected certified node - weight capability is also achievable as user code on Arb . The saved S timings overlapped another benchmark . Reported load reached 59 % , and briefly 98 % for d = 104 . Alternating the methods does not control their different responses to CPU and memory contention ; the S rows are therefore exploratory observations , not controlled speedup estimates . At d = 104 , n = 50 , the recorded times were 47 s for JacobiRoots and 0 . 355 s for the alternative process ( 0 . 236 s kernel ) . The profiling account identifies MPFR log - gamma setup as the main JacobiRoots cost . A later rerun with a 10 % load gate , made after snapshot v1 . 0 . 1 , is reported in [ 47 ] ; it is not used here . A compiled implementation of route S was not run . No precise selected - node speedup is claimed in the abstract or contribution statement . Ties and comparison scope . Correct rounding by narrowing a ball can remain undecided at an exact decimal midpoint . In a harness tie test , route G can return the exact singleton ball [ 1 / 4 , 1 / 4 ] and then decide 0 . 3 ; whether it does depends on the isolation path , and a ball of positive width cannot decide the tie . Route L has no exact midpoint resolver ; route S resolves exact node ties only for n ≤ 2000 and has no weight - tie resolver . The independent reference checker does handle the exact node ties in Table 5 . MPSolve and the Gil - Segura - Temme codes were not timed [ 22 ] , [ 27 ] . Their different output guarantees and published timings on other hardware are not treated as matched performance results . The comparison is confined to the named release versions , routes and parameter grid . 9 . 6 . Retained parameter - to - pencil interface test The v3 specialization experiment uses θ = Pm ( 1 / 3 ) for m = 128 , 512 , 1000 as the coordinate parameter , an illustrative input rule rather than a prescribed boundary - value application . The pencil dimension remains six . Its denominator - clearing multiplier is L = 45045 ; Theorem 9 constructs its coefficient polynomials once , and interval Horner evaluation followed by division by L6 returns coefficients of Δ6 ( z , θ ) . The recorded interval recurrence uses B = 4 ( 1210 ) + 2m + 64 fractional bits . The independent integer sum ( 76 ) is inside each parameter enclosure , and each coefficient enclosure was checked against exact rational evaluation at that reference value .
   then: Orthogonal - polynomial methods Table 6 . Recorded

[replace] ...isolation plus Arb weights ; S * :
   ORIG: user
   NEW : author
   then: - written selected - node Arb route .

[insert] ...and requested rounding ; the kernel column excludes
   ORIG: 
   NEW : exact rounding decisions . The standalone article [ 47 ] reports for the same L and G runs an in - process time that also includes the
   then: exact rounding decisions . All times are formatted

[delete] ...ms 236 ms yes Orthogonal - polynomial methods
   ORIG: Dedicated Legendre route . Arb ' s kernel times are consistently smaller in the measured Legendre cases . At n = 106 , d = 50 , they were 0 . 524 ms for an interior pair and 15 . 1 ms at the endpoint ; JacobiRoots process times were 2 . 66 and 2 . 68 s . At smaller orders interpreter startup can reverse the end - to - end process ranking . The result supports distinguishing a fast dedicated numerical kernel from a ready command - line service with explicit index , rounding , and status output , rather than claiming general superiority for JacobiRoots . General parameters , complete rules . For the two tested pairs ( 1 / 2 , - 1 / 3 ) and ( 1 / 3 , - 1 / 4 ) at d = 50 , JacobiRoots process times ranged from 40 . 4 - 41 . 8 ms at n = 100 to 444 - 450 ms at n = 400 ; route G process times were 158 - 161 ms and 4 . 49 - 4 . 82 s . At n = 100 , d = 200 , the alternative kernel alone was approximately equal to JacobiRoots ' whole - process time , while the Python process remained slower . The observed crossover depends on the timing boundary , precision and tested parameters . The measurements at n = 200 , 400 are consistent with different growth rates for these particular implementations , but are not asymptotic complexity estimates and do not establish a uniform crossover for arbitrary rational parameters . Selected - node route : exploratory timings . Route S needs no other zeros . Its search uses Sturm counts , cuts guided by the arcsine distribution , and bisection otherwise , followed by Newton , an index proof , and a Szegő - weight enclosure . It required 12 - 13 O ( n ) passes at d ≤ 100 , 16 at d = 1000 , and 19 at d = 104 . These experiments establish that the selected certified node - weight capability is also achievable as user code on Arb . The saved S timings overlapped another benchmark . Reported load reached 59 % , and briefly 98 % for d = 104 . Alternating the methods does not control their different responses to CPU and memory contention ; the S rows are therefore exploratory observations , not controlled speedup estimates . At d = 104 , n = 50 , the recorded times were 47 s for JacobiRoots and 0 . 355 s for the alternative process ( 0 . 236 s kernel ) . The profiling account identifies MPFR log - gamma setup as the main JacobiRoots cost . A controlled comparison or a compiled implementation of route S was not run . No precise selected - node speedup is claimed in the abstract or contribution statement . Ties and comparison scope . Correct rounding by narrowing a ball can remain undecided at an exact decimal midpoint . In a harness tie test , route G returned the exact singleton ball [ 1 / 4 , 1 / 4 ] at 2 , 176 bits ; that special outcome allowed rounding to 0 . 3 . The timed L and S routes do not implement a general exact midpoint resolver . The independent reference checker does handle the exact node ties in Table 5 . MPSolve and the Gil - Segura - Temme codes were not timed [ 22 ] , [ 27 ] . Their different output guarantees and published timings on other hardware are not treated as matched performance results . The comparison is confined to the named release versions , routes and parameter grid . 9 . 6 . Retained parameter - to - pencil interface test The v3 specialization experiment uses θ = Pm ( 1 / 3 ) for m = 128 , 512 , 1000 as the coordinate parameter , an illustrative input rule rather than a prescribed boundary - value application . The pencil dimension remains six . Its denominator - clearing multiplier is L = 45045 ; Theorem 9 constructs its coefficient polynomials once , and interval Horner evaluation followed by division by L6 returns coefficients of Δ6 ( z , θ ) . The recorded interval recurrence uses B = 4 ( 1210 ) + 2m + 64 fractional bits . The independent integer sum ( 76 ) is inside each parameter enclosure , and each coefficient enclosure was checked against exact rational evaluation at that reference value . Orthogonal - polynomial methods
   NEW : 
   then: Table 7 . Retained nonspecial - argument interface

[replace] ...0 . 1 . The independent formulation audit
   ORIG: and
   NEW : ,
   then: its exact witnesses are included as Supplement S1

[insert] ...The independent formulation audit and its exact witnesses
   ORIG: 
   NEW : , a standard - library replay checker and a SHA - 256 checksum manifest
   then: are included as Supplement S1 . Output values

[replace] ...independent formulation audit and its exact witnesses are
   ORIG: included
   NEW : supplied with this report
   then: as Supplement S1 . Output values with radii

[insert] ...its exact witnesses are included as Supplement S1
   ORIG: 
   NEW : . The software is released under the MIT licence ; the licence file was added in release v1 . 0 . 2 , whose C + + source is unchanged . The source - andevidence snapshots are available to reviewers on request ; a public archive with a DOI will accompany publication
   then: . Output values with radii are not a

[insert] ...budgets , and bounded retries do not guarantee
   ORIG: 
   NEW : Orthogonal - polynomial methods
   then: successful termination for every parameter and requested digit

[delete] ...× 107 , whereas root - only runs
   ORIG: Orthogonal - polynomial methods
   NEW : 
   then: have no such cap . For α =

[replace] ...alternatives without claiming universal speed superiority . The
   ORIG: article
   NEW : report
   then: connects the thesis and secular - equation work

[insert] ...1 ) . ( A . 2 )
   ORIG: 
   NEW : Orthogonal - polynomial methods
   then: This is a pairwise separation estimate , not

[delete] ...- magnitude growth separately [ 43 ] .
   ORIG: Orthogonal - polynomial methods
   NEW : 
   then: Appendix B . Predecessor symmetric - root evidence

[insert] .... Claude Code ( Anthropic ) assisted the
   ORIG: 
   NEW : general - rational software
   then: extension from equal to general rational Jacobi parameters

[delete] ...Claude Code ( Anthropic ) assisted the extension
   ORIG: from equal to general rational Jacobi parameters
   NEW : 
   then: , certified weights , regression and verification suites

[insert] ...from equal to general rational Jacobi parameters ,
   ORIG: 
   NEW : the
   then: certified weights , regression and verification suites ,

[insert] ...general rational Jacobi parameters , certified weights ,
   ORIG: 
   NEW : the
   then: regression and verification suites , the Arb reference

[insert] ...verification suites , the Arb reference checker ,
   ORIG: 
   NEW : the
   then: measurement tooling , and the code - to

[replace] ...the Arb reference checker , measurement tooling ,
   ORIG: and
   NEW : the formulation audit of Supplement S1 ,
   then: the code - to - manuscript audit under

[insert] ...and the code - to - manuscript audit
   ORIG: 
   NEW : and proposed manuscript revisions ,
   then: under the second author ' s direction .

[insert] .... ChatGPT ( OpenAI ) assisted mathematical drafting
   ORIG: 
   NEW : and review
   then: , source analysis , formulation and verification -

[insert] ...assisted mathematical drafting , source analysis , formulation
   ORIG: 
   NEW : - audit
   then: and verification - code preparation , manuscript integration

[delete] ...and verification - code preparation , manuscript integration
   ORIG: ,
   NEW : 
   then: and editorial review . Jenni AI assisted academic

[replace] ...- code preparation , manuscript integration , and
   ORIG: editorial review
   NEW : editing
   then: . Jenni AI assisted academic editing and comments

[insert] ...review . Jenni AI assisted academic editing and
   ORIG: 
   NEW : review
   then: comments . The authors retain responsibility for the

[insert] .... No AI tool is an author .
   ORIG: 
   NEW : Funding . [ To be added . ] Competing interests . [ To be added . ]
   then: Data and code identification . The native implementation

[insert] ...+ + source identical to 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9 . The
   ORIG: 
   NEW : software is released under the MIT licence ; the licence file was added in release v1 . 0 . 2 , whose C + + source is unchanged . The
   then: independent smallorder formulation audit and exact witnesses form

[replace] ...+ source identical to 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9 . The independent
   ORIG: smallorder
   NEW : small - order
   then: formulation audit and exact witnesses form Supplement S1

[replace] ...to 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9 . The independent smallorder formulation audit
   ORIG: and
   NEW : , its
   then: exact witnesses form Supplement S1 . Access to

[insert] ...The independent smallorder formulation audit and exact witnesses
   ORIG: 
   NEW : , a standard - library replay checker and a SHA - 256 checksum manifest
   then: form Supplement S1 . Access to the recorded

[insert] ...formulation audit and exact witnesses form Supplement S1
   ORIG: 
   NEW : , which is supplied with this report as supplementary material
   then: . Access to the recorded source - and

[replace] ...audit and exact witnesses form Supplement S1 .
   ORIG: Access to the recorded
   NEW : The
   then: source - and - evidence snapshot is required

[replace] ...to the recorded source - and - evidence
   ORIG: snapshot is
   NEW : snapshots , which are
   then: required to replay the native experiments . Predecessor

[insert] ...snapshot is required to replay the native experiments
   ORIG: 
   NEW : , are available to reviewers on request ; a public archive with a DOI will accompany publication
   then: . Predecessor records are distinct from this native

[replace] ...are distinct from this native release and are
   ORIG: identified in
   NEW : not part of Supplement S1 ; [ identification of
   then: the supplementary record . The exploratory selected -

[replace] ...this native release and are identified in the
   ORIG: supplementary record
   NEW : v3 report to be added ]
   then: . The exploratory selected - node timings in

[delete] ...: Tamaz Vashakmadze ; author - supplied thesis
   ORIG: , 2009
   NEW : 
   then: . [ 2 ] Tamaz S . Vashakmadze

[insert] ...; author - supplied thesis , 2009 .
   ORIG: 
   NEW : Orthogonal - polynomial methods
   then: [ 2 ] Tamaz S . Vashakmadze ,

[insert] ...1 . 0 . 1 , 2026 .
   ORIG: 
   NEW : Evidence release v1 . 0 . 1 , commit 7522b27d9b113e0a357036d866b3becbc8208d37 ; C + + source identical to 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9 . Released under the MIT licence ; available to reviewers on request ; a public archive with a DOI will accompany publication .
   then: URL https : / / github . com

[delete] ...tree / v1 . 0 . 1 .
   ORIG: Evidence release v1 . 0 . 1 , commit 7522b27d9b113e0a357036d866b3becbc8208d37 ; C + + source identical to 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9 .
   NEW : 
   then: [ 4 ] Jie Shen . Efficient spectral

[replace] .... Efficient spectral - Galerkin method I .
   ORIG: direct
   NEW : Direct
   then: solvers of second - and fourth - order

[delete] ...gov / . Accessed 7 October 2026 .
   ORIG: Orthogonal - polynomial methods
   NEW : 
   then: [ 6 ] Gene H . Golub and

[replace] ...- free algorithm for the characteristic polynomial .
   ORIG: https
   NEW : Preprint arXiv
   then: : / / doi . org / 10

[replace] ...algorithm for the characteristic polynomial . https :
   ORIG: / /
   NEW : 2011 . 12573 , 2020 .
   then: doi . org / 10 . 48550 /

[replace] ...characteristic polynomial . https : / / doi
   ORIG: . org /
   NEW : :
   then: 10 . 48550 / arXiv . 2011 .

[delete] .... 48550 / arXiv . 2011 . 12573
   ORIG: , 2020
   NEW : 
   then: . [ 14 ] Javier Hernández and Francisco

[insert] ...doi : 10 . 1137 / 25M1755448 .
   ORIG: 
   NEW : Orthogonal - polynomial methods
   then: [ 23 ] Fredrik Johansson and Marc Mezzarobba

[delete] ...) : 114 - 124 , 1993 .
   ORIG: Orthogonal - polynomial methods
   NEW : 
   then: [ 29 ] Matthieu Cadiot , Jonathan Jaquette

[insert] .... Society for Industrial and Applied Mathematics ,
   ORIG: 
   NEW : Philadelphia , PA ,
   then: 1998 . doi : 10 . 1137 /

[insert] ...7717 / peerj - cs . 103 .
   ORIG: 
   NEW : Orthogonal - polynomial methods
   then: [ 45 ] The mpmath Development Team .

[replace] ...rational parameters . Standalone mathematical - software manuscript
   ORIG: ; evidence
   NEW : , 2026 . Evidence
   then: snapshot v1 . 0 . 2 . Shares

[replace] ...; evidence snapshot v1 . 0 . 2
   ORIG: . Shares
   NEW : ; shares
   then: the native correctness evidence with this companion report

[insert] .... 2 . Shares the native correctness evidence
   ORIG: 
   NEW : and the L and G comparison runs
   then: with this companion report and reports the later

[insert] ...with this companion report and reports the later
   ORIG: 
   NEW : load - gated
   then: selected - node comparison . , 2026 .

[delete] ...reports the later selected - node comparison .
   ORIG: , 2026 .
   NEW : 
   then:
```
