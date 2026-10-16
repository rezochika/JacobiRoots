# Changes aligning the designed — "JacobiRoots: Certified Gauss–Jacobi Nodes and Weights for Rational Parameters" with the JacobiRoots code

*2026-10-16. The edits are applied to the LaTeX source rebuilt from the PDF (rebuild verified against the original: identical numbering, text similarity 0.969). Every changed statement was checked against `main.cpp` (pinned commit 5fb6e43) or the saved evidence by its editor and again by an independent reviewer. Port these edits into the real article sources; the exact text changes are in the word diff below and in `alignment.patch`.*

- Changes: **89** (in 10 sections), plus assembly and cross-draft consistency fixes listed below.
- Numbering: None. I compared main.aux from a fresh baseline build (git archive ced35d9, built in agents/align/assemble-designed/base) with the edited build using agents/align/assemble-designed/labels.py. All 106 labels match with the same numbers: sections, equations (1)-(35), Tables 1-8, Propositions, Lemmas 5.1/6.4, Remark 5.2, Definition 2.1, Algorithms 1-4 and LastPage. Nothing is missing, nothing is new,
- Rebuilt PDF: `pdf/designed-aligned.pdf` (32 pages); unedited rebuild for comparison: `pdf/designed-rebuilt-baseline.pdf`.

## Changes by section

### d01 — Title, abstract, §1

1. **Abstract, 4th sentence** — findings gap-headline-3
   - Editor's text (final wording: see the word diff): Complete rules and selected node--weight pairs are supported; weights require normalization constants within $2^{\pm 2^{24}}$.
   - Grounding: main.cpp:682-686 (W_EXP_MAX = 1<<24; exp_capped) and main.cpp:1255-1270 (with -w, mu_0 and, in all-roots mode, K' must be in range, otherwise '-w: the weights are out of range for these parameters', return 2). Re-checked on the scratch build: `-n 5 -a 20000000 -b 0 -d 10 -w -q` exits 2 with that message, and the same run without -w gives COMPLETE_ENCLOSURE with exit 0. The notation follows the body's own wording in §6.1 (d06.tex:35: 'binary-exponent caps ±2^24 on the normalization').
2. **Abstract, comparison sentence** — findings comparisons-13, route-S package §5
   - Editor's text (final wording: see the word diff): Comparisons separate whole-process, baseline-adjusted and in-process timings. Once process start-up is excluded, Arb's dedicated routine is faster for Legendre parameters, and \JR\ is competitive with an author-written generic FLINT route for complete rules at the tested rational parameters. For one selected node and weight, \JR\ was 2.2--3.7 times faster than an author-written Python route on Arb at degrees $10^4$--$10^7$ with $d \le 100$, but slower once start-up is excluded at degrees 100 and 50 with $d = 1000$ and $10^4$.
   - Grounding: I recomputed the values from the saved JSON. reproducibility/results/2026-10-07-windows-compare/compare-arb.json (baseline 12.6 ms): all 8 L cases have A_i < J_b, while J_p < A_p for L n=100 (0.0265 vs 0.0878) and L n=10^4, k=2500 (0.0445 vs 0.0848), so the Legendre claim holds only once start-up is excluded. reproducibility/results/2026-10-07-windows-compare-single-quiet/compare-arb.json (baseline 11.9 ms): A_i/J_b = 2.18, 2.43, 2.23, 2.59, 2.48, 3.72 and A_p/J_p = 3.31, 2.57, 2.38, 2.62, 2.51, 3.74 for n = 10^4..10^7, d = 20..100. For n=100, d=1000: J_b/A_i = 0.0351/0.0066 = 5.3 (route S fas…
3. **§1 Introduction, paragraph 3 ('\JR\ \cite{r7} supplies ...'), 3rd sentence** — findings gap-headline-6
   - Editor's text (final wording: see the word diff): A successful run certifies the requested printed values; a run that cannot complete its proof prints an explicit status identifying the remaining guarantee, and invalid or out-of-range requests are refused with exit code 2.
   - Grounding: main.cpp:1555-1560 (a weaker status NOT_CERTIFIED/STURM_FAILED/BRUNS_AND_STURM_FAILED/DIGITS_NOT_CERTIFIED/WEIGHTS_NOT_CERTIFIED is printed, rc = ok ? 0 : 1). main.cpp:1253 (output-file refusal, return 2) and main.cpp:1266-1269 (-w range refusal, return 2, stderr message only). main.cpp:1686-1688 (handled out-of-memory). Scratch run `-n 5 -a 20000000 -b 0 -d 10 -w -q`: no status line, exit 2. Consistent with the draft's own Table 1 caption and §7.3 ('exit code 2 is not a certification status').

   Reviewer adjustments:
   - Abstract comparison sentence replaced with the route-S package §5 text, condensed (comparisons-13 + route-S package): I recomputed every number from the saved JSON and all hold. Route S, idle-machine session, baseline 11.94 ms: A_i/J_b = 2.18-3.72 and A_p/J_p = 2.38-3.74 for n = 10^4..10^7, d <= 100, so '2.2--3.7' holds under both boundaries. For n=100, d=1000: J_b = 0.0351 > A_i = 0.0065, but A_p/J_p = 2.34. For n=50, d=10^4: J_b = 37.8 against A_i = 0.225. So 'slower once start-up is excluded' is true for both. → I restored the package and original wording 'Comparisons separate whole-process measurements from baseline-adjusted and in-process timings.' (+2 words) and appended ', respectively' after '$d = 1000$ and $10^4$'. Dropping the optional '161 times' clause and the log-gamma clause is acceptable.
   - §1 para 3: 'a run that cannot complete its proof prints an explicit status identifying the remaining guarantee, and invalid or out-of-range requests are refused with exit code 2.' (gap-headline-6): The text still overclaims. A run that hits a handled allocation failure also 'cannot complete its proof', yet it prints no status: main.cpp:1162 out_of_memory() calls exit(2), reached through main.cpp:1163-1164 and 1688. Output-file errors also return 2 (main.cpp:1253, plus the stdout flush error that sets rc=2). The finding lists both, and §7.3 (d07:69) names 'Invalid arguments, range refusals, o → Changed the sentence to: 'a run that finishes without completing its proof prints an explicit status identifying the remaining guarantee, while invalid or out-of-range requests and handled output or allocation failures return exit code 2.' This matches main.cpp:1555-1560 (weaker status, rc=1) and §7.3's list.

### d02 — §2, Table 1

1. **§2.1 Exact inputs and decimal outputs, paragraph 1** — findings interface-6
   - Editor's text (final wording: see the word diff): Integer, fraction and finite-decimal parameter strings are parsed as reduced rational numbers without binary rounding: \texttt{0.1} means $1/10$ exactly. A sign may precede the numerator and the denominator of a fraction (\texttt{1/-2} means $-1/2$), and a decimal may omit its integer or fractional part (\texttt{.5}, \texttt{2.}). Exponent notation, blanks, zero denominators and parameters at most $-1$ are rejected.
   - Grounding: main.cpp:1175-1201 parse_rational: the integer lambda accepts one optional +/- sign and then digits only (1177-1181), and it is applied separately to numerator and denominator (1185); in the decimal branch the integer part may be empty/'+'/'-' and the fraction part may be empty, but not both (1188-1191). Scratch build: '-a 1/-2' -> a=-1/2, '-a 1/+2' -> 1/2, '+.5' and '.5' -> 1/2, '-.5' -> -1/2, '2.' -> 2; ' 1', '1/2/3', '.', '1e-3' -> 'cannot read'.
2. **§2.1 paragraph 'A node line has the form ...'** — findings cross_doc-17, empirical-5, interface-4
   - Editor's text (final wording: see the word diff): \texttt{root[k] = X\ \ radius <= r}; ... \texttt{weight[k] = W\ \ radius <= r} (two spaces before 'radius' in the rendered form)
   - Grounding: main.cpp:1572 and 1587 (also 1599): format '%s  radius <= %.2RUe' with two spaces; reproducibility/results/2026-10-07-windows/runs/tie-n2-d1.stdout.txt shows the two spaces.
3. **§2.2 Example and symmetry, verbatim listing and the sentence after it** — findings cross_doc-17, empirical-5, interface-4
   - Editor's text (final wording: see the word diff): The same four lines with two spaces before 'radius' (verbatim program output), followed by 'and then a summary line ending with the status \texttt{COMPLETE\_ENCLOSURE}.'
   - Grounding: reproducibility/results/2026-10-07-windows/runs/tie-n2-d1.stdout.txt (and the linux/native copy): the four lines with two spaces, then the summary line 'n=2 a=7/10 b=-1/2 digits=1 bits=40 B=104 ... max_weight_relradius<=1.98e-01 COMPLETE_ENCLOSURE'; summary printed at main.cpp:1673-1677 with the status as its last field. The summary line is too long for the column, so it is described rather than reproduced.
4. **§2.1 paragraph after Definition 2.1, last sentence** — findings rounding-2
   - Editor's text (final wording: see the word diff): Exact node ties are handled within an integer-size limit (Section~\ref{sec:5.4}); weights have no separate exact-tie resolver.
   - Grounding: main.cpp:559-569 (exact-tie size estimate n*per refused above 2^24); the gate is described in §5.4 (label sec:5.4 in chunks/d05.tex:110), where the d05 edit for rounding-2 belongs. Only a pointer is added here.
5. **Table 1 (Run statuses): column specification, last row, and one row added before it** — findings empirical-2, gap-faultpaths-2, interface-1, normalization-4, cross_doc-16
   - Editor's text (final wording: see the word diff): \begin{tabular}{@{}l l >{\raggedright\arraybackslash}p{7.3cm} r@{}} ... Any of the above & any & Output error after the computation (\texttt{-o} file or standard output); the printed status still applies to the lines produced. & 2 \\ No status & any & Invalid input, unavailable output file, normalization-range refusal with \texttt{-w}, or memory exhaustion. & 2
   - Grounding: Status and rc fixed before output at main.cpp:1551-1560; late -o open/write failure sets rc=2 (main.cpp:1604-1617), stdout failure sets rc=2 (1678), and the summary line with the status is still printed (1673-1677); header comment main.cpp:26-27 ('a certified status ... even if an output error makes the exit code 2'). Pre-computation failures print no status: argument errors 1215-1238, unusable -o file 1241-1251, -w range refusal 1256-1269 (only inside 'if (want_w)'; scratch build: '-n 3 -a 16777241 -b 0 -d 30 -q' rc=0 COMPLETE_ENCLOSURE, with -w rc=2 '-w: the weights are out of range'), out o…
6. **§2.3 Statuses and weaker guarantees, paragraph 2, sentence on the -o file** — findings gap-faultpaths-2, empirical-2
   - Editor's text (final wording: see the word diff): The optional \texttt{-o} file is written only after a successful run; if writing it fails, the exit code is 2, a new file is removed and an existing one can be left incomplete. Its five additional digits have error radii but no separate correct-rounding claim.
   - Grounding: main.cpp:1604-1617: on a write/close error 'left = !out_special && (out_existed || remove_utf8(outfile) != 0)', so a new file is removed and an existing one is kept with the stderr note '(the file may be incomplete)', rc = 2; open failure also gives rc = 2 (1606). Verifier reruns (gap-faultpaths-2): new file absent; existing file left at 0 bytes.

### d03 — §3

1. **§3.2 'The Jacobi matrix and a recurrence vector', eq. (11) and the sentence after it** — findings cross_doc-7
   - Editor's text (final wording: see the word diff): (J_n-xI)y(x)=-\frac{q_n(x)}{b_1\cdots b_{n-1}}e_{n-1},
\end{equation}
where $e_{n-1}$ is the last column of the $n\times n$ identity matrix, with components indexed from zero as in $y(x)$. Consequently $y(\xi_k)$ is an eigenvector with first component one.
   - Grounding: This is pure mathematics, checked by hand. With y_i = q_i/(b_1...b_i), rows 0..n-2 of (J_n - xI)y vanish by (10). Row n-1 equals b_{n-1}y_{n-2} + (a_{n-1}-x)y_{n-1} = -[(x-a_{n-1})q_{n-1} - b_{n-1}^2 q_{n-2}]/(b_1...b_{n-1}) = -q_n/(b_1...b_{n-1}) by (5). So the vector in (11) is the last standard unit vector, using the 0-based indexing of y(x) (y_0..y_{n-1}). The draft never defined e_{n-1}, and cross_doc-7 lists it as one of the meanings of the overloaded symbol e (alongside e = floor(log10 x) in (3), the denominators e_i in (28), and e_rho in §5.3). The finding's suggested fix does not rena…

   Reviewer adjustments:
   - Eq. (11): the closing period became a comma, and a clause was added: 'where $e_{n-1}$ is the last column of the $n\times n$ identity matrix, with components indexed from zero as in $y(x)$.' (cross_doc: None. (a) I re-derived the mathematics. With y_i = q_i/(b_1...b_i), rows 0..n-2 of (J_n - xI)y vanish by (10). Row n-1 is b_{n-1}y_{n-2} + (a_{n-1}-x)y_{n-1} = [b_{n-1}^2 q_{n-2} - (x-a_{n-1})q_{n-1}]/(b_1...b_{n-1}) = -q_n/(b_1...b_{n-1}) by (5). So the vector is the last standard unit vector under the draft's 0-based indexing (y_0..y_{n-1}, (u_k)_0, sum over k=0..n-1). (b) In scope: it defines a → none needed

### d04 — §4

1. **§4.2 Bracket search, paragraph 'For index k ...', last three sentences** — findings candidates-9, candidates-8 (partial: the Newton point t is now defined)
   - Editor's text (final wording: see the word diff): With $\mathrm{tol}=10^{-13}H$, a correction of magnitude at most $\mathrm{tol}/4$ whose Newton point $t$ lies in $[\ell,h]$ prompts, during those first 100 iterations, extra counts at $t\pm\mathrm{tol}$. The point is returned if the updated interval lies inside these limits. Otherwise the search continues, ending at its midpoint when its length is at most $2\mathrm{tol}$ or after 300 iterations.
   - Grounding: main.cpp:270 (tol = 1e-13*H), 272 (loop while hi-lo > 2*tol, so it stops at length <= 2tol, or at 300 iterations), 275 (t = s - c), 276 (test it < 100 && t in [lo,hi] && |c| <= 0.25*tol), 277-279 (counts at t-tol and t+tol; returns t if the bracket lies inside), 284 (returns the midpoint).
2. **§4.3 MPFR refinement, first sentence** — findings cross_doc-7 (part in this chunk: T and chi used in §4.3 before §4.4 defines them)
   - Editor's text (final wording: see the word diff): The search result is mapped back in MPFR at $W_0=64+\chi$ bits, with the allowance $\chi$ and the target $T$ of Section~\ref{sec:4.4}. The recurrence
   - Grounding: Forward reference only. chi and T are defined in §4.4 of this chunk. W0 = 64 + extra is at main.cpp:376.
3. **§4.3, sentence after eq. (20)** — findings candidates-5 (part in this chunk: eq. (20))
   - Editor's text (final wording: see the word diff): or if successive correction exponents cease to decrease by at least two. Here $T$ is the precision of the current pass; later recomputations at raised precision apply the same rule with that precision. This is a termination heuristic
   - Grounding: main.cpp:345 sets e_stop from Newton::T, the precision of the pass. The node retries build Newton at Tused = T+64, T+192, T+448 (main.cpp:1396-1403). The weight raises use Newton N(co,P) (main.cpp:1424-1428). The -k ladder uses Newton(co, Bn-64, Bn) (main.cpp:1538-1540). Each of these calls refine() with its own T.
4. **§4.4 Precision selection, paragraph 'For unequal parameters ...' (now two paragraphs)** — findings candidates-1 (part in this chunk: the exact chi and kappa rule, and 'precise schedule'), candidates-2, rounding-4 (part in §4.4)
   - Editor's text (final wording: see the word diff): ... with an additional allowance when small off-diagonal entries $b_k$, $k\ge2$, make the certificate-vector recurrence demanding. The shift may be near an endpoint or near zero; ... analyzed in Remark~\ref{thm:5.2}.

The release computes $\kappa$ and $\chi$ from bit lengths. For a quotient $x=p/q\ne0$ as formed by the program (unreduced, $q>0$), let $\nu(x)=\operatorname{bitlen}|p|-\operatorname{bitlen}(q)$, so that $2^{\nu(x)-1}<|x|<2^{\nu(x)+1}$. Then $\kappa$ is the largest of the integers $\nu(a_i-a_0)+1$ (for $a_i\ne a_0$) and $\operatorname{trunc}((\nu(b_i^2)+2)/2)$, $1\le i\le n-1$, and
\[ \chi=\max\bigl\{0,\ \nu(a_0)+1-\kappa,\ \kappa-\operatorname{trunc}((\nu_{\min}-1)/2)-7-\operat…
   - Grounding: main.cpp:157-160: mant() returns e = en - ed from mpz_get_d_2exp, which is bitlen|num| - bitlen(den) of the unreduced quotient, with the ratio in (2^(e-1), 2^(e+1)). main.cpp:195-202: E = max over i=2..n of (eb+2)/2 (C truncating division) and ea+1 (only when a_{i-1}-a_0 != 0, formed as (num*e0 - c0*den)/(den*e0)). main.cpp:207-208: extra = max(0, ec+1-E). main.cpp:211-214: ebmin over b_k^2 for k=2..n-1, and for n >= 3 extra = max(extra, E - (ebmin-1)/2 + 1 - (8+bitlen(n))), i.e. -7-bitlen(n). The comment there says b_1 is excluded. main.cpp:181-192: the symmetric branch leaves extra = 0. n >=…
5. **Algorithm 1, steps 1-3** — findings candidates-7
   - Editor's text (final wording: see the word diff): 1. ... choose the requested indices. Except for a Chebyshev pair, form the scaled matrix and search interval. Determine $\chi$ ($\chi=0$ for equal parameters) and $T$.
2. For a Chebyshev pair, evaluate its closed form at $T$ bits and take one Newton step.
3. Otherwise run the bracket search independently for every requested index.
   - Grounding: main.cpp:1281 constructs StartValues (scaled matrix, H and interval, extra) for non-Chebyshev input. main.cpp:1284-1285 then computes T for every input, with extra = 0 when sv is null (Chebyshev). Newton::candidate (main.cpp:359-368) uses T for the Chebyshev closed form, and main.cpp:370-382 uses it for the search-based start. The step count (5) and the labels are unchanged.

   Reviewer adjustments:
   - §4.2 bracket search: threshold tol/4, Newton point t in [l,h], first 100 iterations, stop at length 'at most 2tol' or 300 iterations (candidates-9, candidates-8 part): The content is correct against main.cpp:270 (tol=1e-13*H), 272 (loop while hi-lo>2tol and it<300), 275 (t=s-c), 276 (it<100, t in the updated [lo,hi], |c|<=0.25 tol), 277-279 (counts at t-/+tol, return t when the bracket lies inside), 284 (midpoint). One problem was style: the clause 'prompts, during those first 100 iterations, extra counts' was split awkwardly mid-sentence. → Reordered to 'a correction of magnitude at most tol/4 in those iterations whose Newton point t lies in [l,h] prompts extra counts at t±tol'. The meaning is unchanged.
   - §4.4 new paragraph: exact kappa/chi rule via nu(x)=bitlen|p|-bitlen(q), the b_1/equal-parameter caveat, two retry/DNC examples, 'Table 3 summarizes' (candidates-1, candidates-2, rounding-4): Formula verified against main.cpp:157-160 (mant: e=en-ed, so 2^(nu-1)<|x|<2^(nu+1) holds exactly). The kappa terms are at 195-202: (eb+2)/2 over b_{i-1}^2 and ea+1 when a_{i-1}-a_0 != 0, for i-1=1..n-1. The chi terms are at 207-214: ec+1-E, and for n>=3 E-(ebmin-1)/2+1-(8+bitlen(n)) = kappa-trunc((nu_min-1)/2)-7-bitlen(n), with ebmin over b_2..b_{n-1}. The symmetric branch has extra=0. q>0 holds b → Added 'where trunc rounds toward zero'. Rephrased to 'The off-diagonal term omits b_1 and is absent for equal parameters, although b_2^2 is also small when alpha=beta is near -1.'

### d05 — §5

1. **§5.2, proof of Proposition 5.3** — findings cross_doc-7
   - Editor's text (final wording: see the word diff): In the symmetric case, $\Sigma J_n\Sigma=-J_n$ for $\Sigma=\operatorname{diag}((-1)^i)$, so the spectrum ...
   - Grounding: Notation only. D already means ⌈d log2 10⌉ (§4.4, Table 3). I checked that \Sigma is used nowhere else in the designed chunks (grep -F).
2. **§5.3, paragraph after Proposition 5.4** — findings indexing-3
   - Editor's text (final wording: see the word diff): If either ordinary count is undetermined, both are retried once at $c\pm3\rho$ with twice the precision; otherwise decided counts with the wrong indices fail immediately. Counts still undetermined after the retry also fail.
   - Grounding: main.cpp:541-551 (sturm_isolates). Attempt 0 runs at c±2ρ with P and attempt 1 at c±3ρ with P<<1. The result is decided only when both counts are ≥0 (line 547). Otherwise ok stays false, including when P exceeds MPFR_PREC_MAX.
3. **§5.4, definition before Proposition 5.5, Proposition 5.5 items 1-2, and the last sentence of the §5.4 paragraph** — findings cross_doc-7
   - Editor's text (final wording: see the word diff): \ell=10^d R_d(c-ρ), h=10^d R_d(c+ρ); 'If $\ell=h$ ... 10^{-d}\ell'; 'If $h=\ell+1$, put $t=(2\ell+1)/(2\cdot10^d)$ ... $10^{-d}(\ell+1)$ ... $\ell\ge0$ ... $10^{-d}\ell$'; 'If $h\ge\ell+2$'
   - Grounding: Notation only. This removes the clash with the Bruns bounds L_k,U_k in Proposition 5.4 (same chunk) and with L_± in (31) (d06). The code names are lo and X (main.cpp:618-627). I kept u for the numerator of t, so the decimal upper bound is h, as in the lower/upper pair [ℓ,h] of §4.2.
4. **§5.4, sentence before (28), eq. (28), and the following paragraph** — findings cross_doc-7, rounding-6
   - Editor's text (final wording: see the word diff): Write $t=u/\zeta$ in lowest terms, ...; Y_0=1, Y_1=ue_0-ã_0ζ, Y_i=(ue_{i-1}-ã_{i-1}ζ)g_{i-1}Y_{i-1}-f_{i-1}ζ^2e_{i-1}e_{i-2}g_{i-2}Y_{i-2}; 'Induction gives $Y_i=q_i(t)\prod\zeta e_jg_j$'; '$Y_n=0$ decides an exact tie'
   - Grounding: main.cpp:556-589 (exact_count). The recurrence is unchanged term by term (v in the code is ζ here). resolve_tie canonicalizes t before the call (main.cpp:632-634, mpq_canonicalize), which supports 'in lowest terms'. ζ and Y_ appear nowhere else in the designed chunks. ν and κ are already taken in d04, θ in d06, and M (22) and z_i (24) in this chunk. The g_0=1 part of rounding-6 needs no change; see not_applied.
5. **§5.4, paragraph after (28)** — findings rounding-2
   - Editor's text (final wording: see the word diff): The integer calculation is used only when its estimated size, $n$ times a per-step bound linear in the bit lengths of $u$, $\zeta$, $n$ and the parameter integers $\widehat{\alpha},\widehat{\beta},Q$, is within $2^{24}$ bits; otherwise the rounding remains undecided. For Legendre parameters and a midpoint near $1/2$, this admits $n\le15694$ at $d=100$ and $n\le1673$ at $d=1000$.
   - Grounding: main.cpp:561-569: per = bu + 2bv + 2(bits A + bits Q) + 4 bitlen(n) + 8 (symmetric), or per = bu + 2bv + 7L with L = max(bits A,B,Q) + bitlen(n) + 3. The call is refused when n·per > 16777216. A, B and Q are the integers that d03 writes as α̂, β̂, Q (Coeffs, main.cpp:105-110). My own script (agents/align/d05/reach.py) uses A=0, Q=1 and t=(10^d+3)/(2·10^d), and gives the largest admitted n as 15694 (d=100) and 1673 (d=1000). This matches the verifier's 'refused from 15695 / 1674'.
6. **Algorithm 2, step 4** — findings candidates-5
   - Editor's text (final wording: see the word diff): Unless \texttt{-B} is fixed, make at most three retries, raising the working precision by 64, 128 and 256 bits, to $T+64$, $T+192$ and $T+448$, setting $B$ to that precision plus 64, refining marked candidates, and retesting the set.
   - Grounding: main.cpp:1396-1403: Tused += 64<<r, so Tused is T+64, T+192 and T+448; Bused = Tused+64; marked roots are refined at Tused. The evidence run n=5, α=10^400, β=α+1 printed bits=553 B=617 = (105+448, 553+64). Remark 5.2 still matches this.
7. **Algorithm 2, step 5** — findings residual-2
   - Editor's text (final wording: see the word diff): Weight-driven refinement additionally repeats these acceptance tests, with the certificate scales of Section~\ref{sec:6.5}.
   - Grounding: main.cpp:1432 (complete rule: certify_root at P+64) and 1535-1542 (selected weight: refine at B'-64, extra_step raises x to B', certify at B=B'; extra_step main.cpp:391-396 raises the precision to P). The full statement has already been added in d06 §6.5 ('a complete-rule node with B equal to its new precision plus 64, a selected node with B=B''). I added only a pointer here, to avoid duplicating it.
8. **Paragraph after Algorithm 2** — findings rounding-4
   - Editor's text (final wording: see the word diff): ... increased precision is not an unconditional recovery mechanism. Parameters extremely close to $-1$ can also exhaust the three retries (Section~\ref{sec:4.4}).
   - Grounding: main.cpp:211-214: the small-b allowance uses b_k with k≥2 and n≥3 only, and the code comment says 'b_1 does not'. Scratch build: '-n 10 -a 0 -b -(10^300-1)/10^300 -d 200' gives bits=1145 (=697+448) B=1209 DIGITS_NOT_CERTIFIED with exit 1, and 'root[9] ... radius 2.40e-195 ... does not fix decimal 200'. The same parameters at d=100 give COMPLETE_ENCLOSURE. With α near −1 (β=0), root[0] fails the same way. d04 §4.4 now carries this exact example, so here I only point to it. -B 2000 does not help (radius 2.22e-149), so I make no '-B' remedy claim.

   Reviewer adjustments:
   - rounding-2: the gate described as 'n times a per-step bound ... in the bit lengths of u, ζ, n and the parameter integers α̂, β̂, Q, within 2^24 bits', plus 'For Legendre parameters and a midpoint near: The numbers are correct. My own recomputation (agents/align/d05-review/reach.py, using main.cpp:561-569 with A=0 so sizeinbase=1, Q=1, and t=(10^d±1)/(2·10^d) or (10^d+3)/(2·10^d) after canonicalization) gives 15694 and 1673. They agree with the verifier's 'refused from 15695/1674' and with d07's 'about 15,700 / 1,670'. α̂, β̂, Q is d03's notation for A, B, Q (Coeffs, main.cpp:103-110). One wordin → Changed 'a per-step bound linear in the bit lengths' to 'a per-step bound formed from the bit lengths'.

### d06 — §6

1. **§6.1, last paragraph (exponent caps)** — findings normalization-3
   - Editor's text (final wording: see the word diff): the program imposes binary-exponent caps $\pm 2^{24}$ on the normalization and weight endpoints, in MPFR's convention $x=m2^e$ with $1/2\le|m|<1$; thus $2^{-2^{24}-1}\le|x|<2^{2^{24}}$.
   - Grounding: main.cpp:683-686 exp_capped() checks mpfr_get_exp(x) in [-2^24, 2^24] (MPFR exponent, 1/2<=|m|<1). Scratch build: -n 3 -a 16777240 -b 0 -d 30 -w gives rc=2 '-w: the weights are out of range'. log2 mu0 is about 2^24+0.99999 there, so the MPFR exponent is 2^24+1.
2. **§6.1, last paragraph (refusal sentence)** — findings normalization-4
   - Editor's text (final wording: see the word diff): With \texttt{-w}, a normalization or complete-rule product constant outside this range refuses the request before any node is computed, with exit code 2; without \texttt{-w} these constants are not formed.
   - Grounding: main.cpp:1255-1268: mu0_exact/mu0_enclose/kprime_enclose run only inside if (want_w), and the refusal returns 2 there. Scratch build: the same -a 16777240 run without -w gives rc=0 COMPLETE_ENCLOSURE.
3. **§6.2, sentence before the unnumbered derivative-identity display** — findings product_weights-3
   - Editor's text (final wording: see the word diff): At a zero, the Jacobi derivative identity \cite[Eq.~(18.9.17)]{r22} implies
   - Grounding: r22 is the DLMF (d10.tex:133). The verifier derived the identity from DLMF 18.9.17 together with b_n^2 in (7). The display stays unnumbered, because numbering it would renumber (30)-(35) (rule 3).
4. **§6.3, eq. (33)** — findings selected_weight-6
   - Editor's text (final wording: see the word diff): \eta^-:=\frac{S}{\isqrt(S_v)+1}<\eta\le\eta^+:=\frac{S}{\isqrt(S_v)}\le 1.
   - Grounding: d05.tex eq.(22) defines S=2^B, and (26) uses S. main.cpp:942-951 weight_eigen uses [2^B/(isqrt(S_v)+1), 2^B/isqrt(S_v)]. The value is unchanged; only the notation is made consistent.
5. **§6.3, proof of Proposition 6.3, last sentence** — findings selected_weight-6
   - Editor's text (final wording: see the word diff): Squaring and multiplying by the enclosing interval for $\mu_0$ from Proposition~\ref{thm:6.1} in~\eqref{eq:14} proves~\eqref{eq:35}.
   - Grounding: The mu0 enclosure is Proposition 6.1 (same chunk). (14) is the Golub-Welsch identity w_k = mu0 (u_k)_0^2 that the step uses. main.cpp:1514-1517 passes wc[0], wc[1] (the Prop 6.1 enclosure) to weight_eigen.
6. **§6.3, Lemma 6.4 statement and proof** — findings indexing-4, selected_weight-6, cross_doc-7
   - Editor's text (final wording: see the word diff): Let $(c,v,\rho)$ be a residual certificate, $\delta_+\ge\rho$ and $\delta_->\rho$. Suppose $N(c+\delta_+)=k$ and $N(c-\delta_-)=k+1$, ... Then the interval $(c-\delta_-,c+\delta_+]$ contains only $\xi_k$, ... [proof] The counts put the preceding zeros above $c+\delta_+$ and the following zeros at or below $c-\delta_-$.
   - Grounding: main.cpp:904-907 (sturm_gap comment): N(c+gu)=k and N(c-gd)=k+1 leave exactly the k-th eigenvalue in (c-gd, c+gu]. The reuse test at main.cpp:1356 accepts c'-rho'>kiv_lo and c'+rho'<=kiv_hi, which is an effective upper half-width >= rho. That needs the weakened hypothesis delta_+ >= rho. The math still holds: [c-rho,c+rho] lies in (c-delta_-, c+delta_+], and zeros strictly above c+delta_+ are more than delta_+ away. The gap half-widths are renamed from g_pm to delta_pm, because g^pm already denotes the 1+c_k factor interval in Prop 6.2 one page earlier (cross_doc-7). h was not used because h_{…
7. **§6.3, paragraph after Lemma 6.4** — findings gap-faultpaths-4
   - Editor's text (final wording: see the word diff): The search fails after the fifth count round, so a proved half-width is never below $4\rho$.
   - Grounding: main.cpp:910-937 sturm_gap: the seeds are floored at 64 rho (914-916), the loop runs for h=0..4 and returns false after the fifth round, and at most four halvings precede the last count, so the '< 4 rho' break (919) cannot fire.
8. **§6.3, paragraph 'For Legendre parameters ...'** — findings indexing-1, selected_weight-2
   - Editor's text (final wording: see the word diff): For Legendre parameters, the neighboring Bruns brackets supply a gap when the Bruns index test succeeds: $\delta=\min\{c-\cos((2k+3)\pi/(2n+1)),\ \cos(2k\pi/(2n+1))-c\}$, with directed rounding and the second term only for $k\ge1$. No gap counts are then attempted. Otherwise
   - Grounding: main.cpp:886-902 bruns_gap: the first cosine has its angle rounded down and is rounded up; the second (k>=1 only) has its angle rounded up and is rounded down; the minimum is taken. main.cpp:1350-1353: kgap comes only from bruns_gap after a Bruns success, and the gap-count block runs only if !index_ok. Scratch run -n 10 -k 4 -d 20 -w gives ISOLATED_BY_BRUNS with weight[4]=2.9552422471475287017e-01.
9. **§6.3, same paragraph, last sentence** — findings selected_weight-1
   - Editor's text (final wording: see the word diff): The ordinary counts at $c\pm2\rho$ (or $c\pm3\rho$) fit Lemma~\ref{thm:6.4} only with $\delta=2\rho$ ($3\rho$). The release does not use that gap: with $\bar\sigma\ge1/3$ the endpoints of~\eqref{eq:35} differ by a factor of at least $4.5$, too wide to decide a significant digit. Ordinary index success therefore provides no selected-weight enclosure.
   - Grounding: main.cpp:538-552 sturm_isolates counts at c +- 2 rho, retried at 3 rho and 2P. main.cpp:1376 sets index_ok without kgap, so kpass returns WT_GAP (1516). Scratch run -n 8 -a 1/2 -b 1/3 -k 0 -d 1 -B 5 -w gives 'weight[0]: no enclosure (no gap to the other zeros proven)'. Math: the ratio (eta+sigma)^2/((1-sigma^2)(eta-sigma)^2) with eta<=1 is at least 4.5 for sigma=1/3 and 12 for sigma=1/2, while a one-significant-digit rounding cell has ratio at most 1.5/0.95 < 1.6 (verifier's computation, re-checked).
10. **§6.4, second paragraph (weight ties, transcendence argument)** — findings gap-citations-4, normalization-7
   - Editor's text (final wording: see the word diff): whereas the beta normalization is transcendental. For $s\notin\mathbb{Z}$ this is Schneider's result \cite{r26}; for $s\in\mathbb{Z}$, reflection \cite[Eq.~(5.5.3)]{r22} makes $\mu_0$ a rational multiple of $\pi/\sin(\pi\alpha)$, which is transcendental because $\pi$ is (Lindemann) and $\sin(\pi\alpha)$ is a nonzero algebraic number.
   - Grounding: Mathematics: Schneider (1941) covers B(a,b) for non-integer rational a, b with a+b not an integer (a=alpha+1, b=beta+1, a+b=s+2). For s an integer, Gamma(a)Gamma(m-a) = (1-a)_{m-1} pi/sin(pi a) via DLMF 5.5.3, and 2^{s+1} is rational. docs/certified-jacobi-roots.md:334 states the same 'rational multiple of pi/sin pi alpha' form. Lindemann is named without a new bibliography entry, so the reference numbering stays the same.
11. **§6.4, last paragraph (summary field)** — findings cross_doc-21, weight_rounding-2, empirical-7
   - Editor's text (final wording: see the word diff): If any weight has no enclosure, the summary is infinite. It is also infinite, with \texttt{weights=0}, when completeness or the index is unproved and no weights are computed.
   - Grounding: main.cpp:1566 sets rel_inf = !proven. main.cpp:1667-1668 prints 'weights=%lu max_weight_relradius<=inf' with count proven ? nw : 0. Scratch run -n 4 -d 5 -k 0 -B 1 -w prints 'weights=0 max_weight_relradius<=inf BRUNS_AND_STURM_FAILED', rc=1. Saved fail-complete-B1 stdout shows the same fields.
12. **§6.5, first paragraph (tier raise)** — findings weight_rounding-1, gap-recheck-8
   - Editor's text (final wording: see the word diff): and raises a node whose radius exceeds $\varepsilon_d/(4n\theta_j)$ by its measured deficit plus four bits, rounded up to a multiple of 64; a node whose enclosure reaches $\pm1$, or whose $\theta_j$ is infinite, is instead compared with $\varepsilon_dL_\pm$ from~\eqref{eq:31}. This is not
   - Grounding: main.cpp:1466-1480: D = ceil(log2(4n S_j rho_j)+eps_bits)+4, and target = prec + bits_up(D), where bits_up rounds up to a multiple of 64 (1422). The edge or non-finite-S branch (1469-1472) uses D = ceil(log2 rho_j - log2 L+-) + eps_bits, with L- for the last node of non-symmetric rules and L+ otherwise. edge means 1-c-rho<=0 or 1+c-rho<=0 (weight_product, main.cpp:866-871).
13. **§6.5, first paragraph, last sentence (ladder)** — findings weight_rounding-1, gap-recheck-8
   - Editor's text (final wording: see the word diff): Both modes then allow at most three ladder rounds $r=0,1,2$. For a selected weight they add 64, 128 and 256 bits cumulatively. For complete rules, round $r$ tightens the margin to $\varepsilon_d2^{-64\cdot2^r}$, raises each node whose first-order term in an undecided weight $w_k$, $2\rho_j/|c_k-c_j|$ or $2\rho_k\theta_k$, exceeds that margin divided by $2n$ by its measured deficit, rounded up to a multiple of 64 bits, and evaluates the products at $p_w+64\cdot2^r$ bits.
   - Grounding: Selected mode: main.cpp:1536 Bn = cur + (64L<<r), cumulative. Complete rules: main.cpp:1487-1511 er = eps_bits + (64<<r); for undecided weights only, need = log2(2 rho_j/|c_k-c_j|, or 2 rho_k S_k) + log2(2n) + er, target = prec + bits_up(need); weight_pass(pw0 + (64L<<r)) is an offset from p_w, not cumulative. S_k = theta_k (weight_product, main.cpp:857-875).
14. **§6.5, second paragraph, first sentence** — findings residual-2
   - Editor's text (final wording: see the word diff): Every raised node is refined and recertified: a complete-rule node with $B$ equal to its new precision plus 64, a selected node with $B=B'$, the raised precision, after refinement at $B'-64$ bits and the extra correction at $B'$. Completeness or index and node rounding are re-established before the next weight pass.
   - Grounding: Complete rules: raise() at main.cpp:1424-1433 calls certify_root(co, roots[j], P + 64). Selected: main.cpp:1537-1542 uses Newton N(co, Bn-64, Bn), refines at Bn-64, extra_step at Bn (extra_step 391-396 rounds x to Bn), then certify_root(co, r0, Bn). Verifier's run: -n 30 -a 3 -b 1/2 -w -d 30 prints bits=142 B=206.

   Reviewer adjustments:
   - Gap search failure: fails after the fifth count round, so no proved half-width is below 4 rho (gap-faultpaths-4): The claim is correct (main.cpp:910-937: 64 rho floor, h=0..4, at most four halvings before the last count). One wording problem: 'a proved half-width is never below 4 rho' stood right next to the reuse sentence, where the gap is measured from a new center and can be smaller than 4 rho. That clashes with the new delta_+ >= rho hypothesis. → Reworded to 'so it never proves a half-width below $4\rho$', which scopes the statement to the search.
   - §6.5 tier raise: deficit plus four bits rounded up to 64; endpoint/infinite-theta node 'instead compared with eps_d L_pm' (weight_rounding-1, gap-recheck-8): The normal branch is right (main.cpp:1474-1479: ceil(lrj)+4, bits_up). The endpoint branch (1469-1472) uses D = ceil(log2 rho - log2 L) + eps_bits with no +4. 'Instead compared with' suggested that only the threshold changes and the '+4 bits' still applies. → Changed to 'is instead raised by its deficit against $\varepsilon_dL_\pm$ from~\eqref{eq:31}, also rounded up to a multiple of 64.'
   - §6.5 ladder: selected +64/+128/+256 cumulative; complete-rule margin eps_d 2^{-64·2^r}, per-node deficit raises, products at p_w+64·2^r (weight_rounding-1, gap-recheck-8): Correct per main.cpp:1487-1511 and 1536. One omission: in the complete-rule ladder, an endpoint or infinite-theta node k compares rho_k with margin·L_pm (main.cpp:1494-1497), not 2 rho_k theta_k with margin/(2n). → Added one sentence: 'For such an endpoint node $k$, the ladder instead compares $\rho_k$ with the margin times $L_\pm$.'
   - §6.5 recertification B: complete-rule B = new precision + 64; selected B = B' after refinement at B'-64 and extra correction at B' (residual-2): Complete-rule part is correct (main.cpp:1432). In selected mode, refinement at B'-64 runs only if B'-64 > current precision (main.cpp:1539). For ladder round r=0, B' = cur+64, so no refinement step happens and only the extra step at B' runs. The text overclaimed an unconditional refinement. → Changed to 'after any needed refinement at $B'-64$ bits'.

### d07 — §7–8, Tables 2–4

1. **Section 7, first paragraph** — findings evidence-2, cross_doc-2, gap-citations-v1, gap-docs-2, route-S package 6.3 (Section 7 bullet)
   - Editor's text (final wording: see the word diff): The described implementation is the C++20 source at commit \texttt{5fb6e43}, retained unchanged in the evidence release \texttt{v1.0.2} \cite{r7}.
   - Grounding: Route-S package 6.3 wording. `git diff --quiet 5fb6e43 v1.0.2 -- main.cpp CMakeLists.txt tests` reports no difference. v1.0.2 resolves to 16e13b01d27676444d7e459a5ba61d215b9013ae and 5fb6e43 to 5fb6e439a5d1... The 'release's 139 verification-tool tests' in Section 8.3 now also hold: results/2026-10-07-windows/unit-tests.log is in v1.0.2 and absent from v1.0.1 (git ls-tree).
2. **Table 2, row -n** — findings interface-3, gap-headline-5, gap-recheck-6, weight_rounding-4
   - Editor's text (final wording: see the word diff): Degree, $2\le n\le\lfloor\mathrm{LONG\_MAX}/4\rfloor$: $536\,870\,911$ with a 32-bit \texttt{long} (Windows), about $2.3\cdot 10^{18}$ with a 64-bit \texttt{long}.
   - Grounding: main.cpp:1212 N_MAX = LONG_MAX/4. Scratch build: `-n 536870912 -d 3` prints '-n expects an integer in [2, 536870911]', rc=2. LP64: (2^63-1)/4 = 2305843009213693951.
3. **Table 2, row -w** — findings normalization-4
   - Editor's text (final wording: see the word diff): Also compute Gaussian weights; only then can the normalization-range refusal of Section~\ref{sec:6.1} occur.
   - Grounding: main.cpp:1256-1268: mu0/K' are enclosed and refused only inside `if (want_w)`. Scratch build: `-n 3 -a 16777241 -b 0 -d 30 -q` gives rc=0 COMPLETE_ENCLOSURE, and the same with -w gives '-w: the weights are out of range', rc=2. This agrees with d02's new Table 1 row ('normalization-range refusal with -w').
4. **Table 3 caption** — findings candidates-3, normalization-2
   - Editor's text (final wording: see the word diff): $\chi$ is the cluster allowance, and $2^{\Lambda}$ bounds the magnitudes of the log-gamma terms in the normalization: $\Lambda=\max_a L(a)$ over $a\in\{\alpha+1,\beta+1,s+2\}$ and $|s+1|$ if nonzero, where the integer $L(a)$, obtained from bit lengths, satisfies $|\log\Gamma(a)|<2^{L(a)}$ and $a<2^{L(a)}$.
   - Grounding: main.cpp:696-702 lngamma_log2 ('an L >= 0 with |lnGamma(a)| < 2^L ... also |a| < 2^L', computed from sizeinbase); main.cpp:722-730 mu0_prec takes the max over alpha+1, beta+1, s+2 and |s+1| if nonzero, then adds L as bits. The symbol s = alpha+beta is defined in d02 Section 2.
5. **Table 3, new row 'Cluster allowance' after 'Newton target'** — findings candidates-1
   - Editor's text (final wording: see the word diff): Cluster allowance & $\chi=0$ for equal parameters. Otherwise $\chi$ is the largest of $0$, $e_c+1-\kappa$ and, for $n\ge 3$, $\kappa-\operatorname{trunc}((e_b-1)/2)+1-8-\operatorname{bitlen}(n)$. Here $e_c$ is the numerator minus denominator bit length of $a_0$, so $|a_0|<2^{e_c+1}$, and $e_b$ is the smallest such difference for $b_k^2$, $2\le k<n$, in the program's unreduced integer forms.
   - Grounding: main.cpp:177-178 (extra = 0 when symmetric); 197-214: ec from Coeffs::mant(c0,e0) = bitlen|B-A| - bitlen(A+B+2Q) (mant at 157-160 uses mpz_get_d_2exp exponents, '|c| < 2^(ec+1)'); extra = max(0, ec+1-E); ebmin = min eb[i], i=3..n, i.e. b_k^2 for k=2..n-1; for n>=3, extra = max(extra, E-(ebmin-1)/2+1-(8+bitlen(n))), with C truncating division, hence trunc. kappa = E is the exponent defined in d04 Section 4.1/4.4. This is a table row, not a numbered object, so no renumbering.
6. **Table 3, row 'Interval counts'** — findings rounding-2, candidates-6
   - Editor's text (final wording: see the word diff): Ties: $P,2P,4P,8P$, then exact integer counts if their estimated size is within $2^{24}$ bits. Selected-weight gap: half-widths at least $64\rho$, counts at $P,2P,4P$, a failing side halved at most four times and never below $4\rho$.
   - Grounding: resolve_tie main.cpp:633-651 (P<<attempt, attempt<4, then exact_count); exact_count 561-569 refuses when n*per > 16777216 = 2^24. sturm_gap 909-937: seeds raised to at least 64 rho; loop h=0..4 breaks when a side < 4 rho; counts at P<<a, a<3; a wrong or undecided side is halved.
7. **Table 3, row 'Node retries'** — findings candidates-5
   - Editor's text (final wording: see the word diff): Three cumulative increments, 64, 128 and 256 bits, for marked nodes; $B=T'+64$ at the raised precision $T'$.
   - Grounding: main.cpp:1396-1398: Tused += 64<<r (cumulative T+64, T+192, T+448) and Bused = Tused + 64; Newton runs at Tused (1400), so the stopping rule uses the pass precision (main.cpp:345).
8. **Table 3, row 'Product weights'** — findings gap-recheck-8, weight_rounding-1, residual-2
   - Editor's text (final wording: see the word diff): $p_w=D+8+2\operatorname{bitlen}(n)+32$, then a measured-deficit raise and up to three ladder rounds $r=0,1,2$ with accuracy target $2^{-(D+8+64\cdot 2^r)}$ and products at $p_w+64\cdot 2^r$. Node raises are measured deficits (plus 4 bits in the first raise) rounded up to multiples of 64 bits; a node raised to precision $P$ is recertified with $B=P+64$.
   - Grounding: main.cpp:1415-1416 (eps_bits = D+8, pw0); bits_up = 64*ceil(b/64) (1422); raise() recertifies at P+64 (1432); tier D = ceil(lrj)+4, then bits_up (1476-1479); ladder er = eps_bits + (64<<r) (1488), target = prec + bits_up(need) (1505), weight_pass(pw0 + (64<<r)) (1510), which is not cumulative.
9. **Table 3, row 'Selected enclosure'** — findings gap-recheck-8, weight_rounding-1, residual-2
   - Editor's text (final wording: see the word diff): $p_w+448$; a residual/gap deficit raise (deficit plus 16 bits) followed by cumulative 64-, 128- and 256-bit ladder raises of the node. A raise to $B'$ refines at $B'-64$ and recertifies with $B=B'$.
   - Grounding: main.cpp:1514 (pw0+448); 1533-1535 Bn = cur + ceil(miss) + 16; 1536 Bn = cur + (64<<r), with cur the node's current precision, so the raises are cumulative; 1538-1542 Newton(co, Bn-64, Bn), refine at Bn-64, extra_step at Bn, certify_root(..., Bn).
10. **Section 7.3, first paragraph** — findings empirical-8, weight_rounding-6
   - Editor's text (final wording: see the word diff): Correctly rounded successful decimal outputs are platform-independent; candidates, radii and whether a finite retry schedule succeeds can depend on floating-point start generation and on the binary64 library functions used in precision choices. In the saved Windows/Linux experiments all outputs, radii included, agreed apart from timers and line endings (Section~\ref{sec:9.4}), so they contain no instance of such a difference.
   - Grounding: My own comparison of results/2026-10-07-linux/native/runs with the windows and windows-extra runs, after removing CR and the newton=/certificate= timers: 80 files compared, 0 differ. std::log2 is used in the weight precision choices (main.cpp:1476, 1503). The wording matches d08 Section 9.4 ('identical apart from timers and line endings').
11. **Section 7.3, second paragraph, sentence added after the direct-build code block** — findings gap-faultpaths-1, weight_rounding-5, empirical-4, weight_rounding-v1
   - Editor's text (final wording: see the word diff): \end{codeblock}
Such a build assumes, as the static release build ensures, that GMP and MPFR use the executable's C runtime; otherwise standard-output lines can be reordered and some output errors go undetected. The interface validates degree, ...
   - Grounding: main.cpp:1569 printf vs mpfr_printf at 1572, 1587, 1599, 1674; fflush/ferror(stdout) at 1603 and 1678 check only the executable's own stream. CMakeLists.txt:14 '.a .dll.a' (prefers static). reproducibility/README.md:101 says the evidence build used 'static GMP 6.3.0 and MPFR 4.2.2'. The verifiers reproduced the reordering and the undetected error on the mixed-CRT scratch build.
12. **Section 7.3, second paragraph (limits sentence)** — findings rounding-2
   - Editor's text (final wording: see the word diff): Normalization and weight exponent caps and the exact-tie integer-size limit are explicit; for Legendre parameters the exact tie fallback reaches about $n=15{,}700$ at $d=100$ and $n=1{,}670$ at $d=1000$, somewhat more for ties near zero.
   - Grounding: main.cpp:561-569, symmetric per = bu + 2bv + 2(bits A + bits Q) + 4 bitlen(n) + 8, refused when n*per > 2^24. My script agents/align/d07/reach.py, with A=0 and Q=1 (sizeinbase 1): largest admitted n at d=100 is 15,694 (tie near 1/2) and 15,679 (near 1), and 22,641 near 0; at d=1000 it is 1,673, 1,673 and 2,501. This matches the verifier's numbers.
13. **Section 7.3, second paragraph, after the exit-code-2 sentence** — findings gap-headline-5, gap-recheck-6, weight_rounding-4
   - Editor's text (final wording: see the word diff): Invalid arguments, range refusals, output errors and handled allocation failures return exit code 2. With a 64-bit \texttt{long}, however, the degree bound exceeds the C++ library's vector size limit of about $1.15\cdot 10^{18}$; a larger degree that reaches the binary64 start arrays aborts through an uncaught \texttt{std::length\_error}. A successful mathematical status ...
   - Grounding: main.cpp:1212 N_MAX; 178 nu(co.n+2), dg(co.n+2) in StartValues, built at 1282 for non-Chebyshev input; start() at 1686-1689 catches only std::bad_alloc. The verifier's lenerr.exe run showed max_size = 1152921504606846975, then 'terminate called after throwing ... std::length_error'. The sentence is worded 'that reaches the start arrays' because Chebyshev input (bad_alloc, exit 2) and -w all-roots (the kprime loop at 816) take other paths.
14. **Section 7.3, end of second paragraph** — findings empirical-2, interface-1, gap-faultpaths-2
   - Editor's text (final wording: see the word diff): A successful mathematical status applies only to the lines actually produced; an output error can occur afterward. Such a late error leaves the printed status unchanged but sets exit code 2.
   - Grounding: main.cpp:1604-1617: the -o file is written after the computation and rc=2 is set on failure; the status line follows at 1674-1677; stdout error sets rc=2 at 1678. The header comment main.cpp:26-27 says the same. The -o file state (removed or incomplete) is left to d02 Section 2.3, which now states it, to avoid duplication.
15. **Table 4, column specification** — findings cross_doc-16
   - Editor's text (final wording: see the word diff): \begin{tabular}{@{}>{\raggedright\arraybackslash}p{74pt}>{\raggedright\arraybackslash}p{171pt}>{\raggedright\arraybackslash}p{182pt}@{}}
   - Grounding: The baseline render (base-p03) shows stretched justification, e.g. 'Szegő   derivative   formula   using   the'. With ragged-right columns the render is evenly spaced. This is the same technique d02 used for Table 1. array is loaded in preamble.tex:19.
16. **Section 8.1, paragraph on the separate verifier** — findings gap-checker-5
   - Editor's text (final wording: see the word diff): Of those weights, 168 are value-checked by the exact-normalization Szeg\H{o} route. For the two pairs without a closed-form normalization, 140 complete-rule weights are checked only through normalized moments, which are insensitive to a common scale, and 28 selected-node weights only for format and index; the log-gamma normalization is exercised by the Arb checker and the normalization sweep instead.
   - Grounding: tests/verify_adversarial.py:131-196: Szegő value checks only where weight_constants gives mu; the moment check divides by sums[0] (scale-invariant) and needs len(parsed) == n; otherwise only the format/index checks run. Pairs at line 330; degrees 2..8, digits {1,30}. Counts: 4 pairs x 2 digit settings x (35+7) = 336; closed-form 168; others 2x2x35 = 140 full and 2x2x7 = 28 single. Saved verify-adversarial-5fb6e43.json: weights_checked 336, weights_decided_here 168.
17. **Section 8.2, first paragraph, after 'an undetermined check does not count as a pass'** — findings gap-checker-4
   - Editor's text (final wording: see the word diff): A claim is accepted only when proved; an undetermined check does not count as a pass. One gap remains: standard error names the first five failed entries of each kind and only counts the rest, so for unnamed lines after the fifth the checker can require only that no more than that count be wrong, and a wrong claimed decimal among them could pass. In the saved evidence the one such tail under a partial status consists entirely of unclaimed weights.
   - Grounding: main.cpp:1640-1659 (five named entries, then '... and N more'); arb_reference.py:989-1008 (tail mode, tail_fail) and 1381-1385 (fails only if tail_fail > more). grep of all saved stderr: tails only in fail-complete-B1 (NOT_CERTIFIED, weak, so all lines exempt) and fail-digits-B70 (DIGITS_NOT_CERTIFIED: weight[0..4] named, then '... and 15 more', and all 20 weights undecided). 'Partial statuses' follows d02 Section 2.3's terminology.
18. **tests/d07_test.tex, fake labels** — findings (test wrapper)
   - Editor's text (final wording: see the word diff): \dsevfakelabel{sec:2}{2}\dsevfakelabel{sec:5}{5}\dsevfakelabel{sec:6}{6}\dsevfakelabel{eq:16}{16}\dsevfakelabel{sec:6.1}{6.1}\dsevfakelabel{sec:9.4}{9.4}
   - Grounding: New references to sec:6.1 (defined in d06) and sec:9.4 (defined in d08).

   Reviewer adjustments:
   - Table 3 caption: definition of Lambda (2^Lambda bound, L(a) from bit lengths): Correct per lngamma_log2 (main.cpp:696-702) and mu0_prec (722-730). The wording 'over a in {alpha+1,beta+1,s+2} and |s+1| if nonzero' was awkward. → Changed it to 'over a in {alpha+1,beta+1,s+2,|s+1|}, omitting |s+1| if it is zero'. The draft uses \log for natural log (d06 eq. 29) and defines s in d02 Section 2.
   - Table 3: new 'Cluster allowance' row: The formula is correct (main.cpp:197-214), but d04 Section 4.4 has since been edited to give the same rule in its own notation (nu(x), nu_min, '-7-bitlen(n)'). The row restated it in different, newly invented symbols (e_c, e_b, '+1-8'), so the paper defined the same quantity twice with two notations. → Rewrote the row in d04's notation with a pointer: chi = max{0, nu(a_0)+1-kappa, kappa - trunc((nu_min-1)/2) - 7 - bitlen(n)}, the last term only for n>=3 (Section 4.4); chi = 0 for equal parameters. Added a fake label sec:4.4 to the test wrapper.
   - Table 3 Product weights: ladder r=0,1,2 with target 2^-(D+8+64*2^r), products at p_w+64*2^r, node raises = deficits (+4 bits first raise) rounded to 64, B=P+64: (1) 'plus 4 bits in the first raise' overclaims for endpoint nodes. main.cpp:1471-1473 (edge or infinite S) gives D = ceil(lr - log2 L) + eps_bits with no +4; only the interior branch (1476-1477) adds 4. d06 Section 6.5 says so explicitly. (2) The row's 'accuracy target' does not match d06 Section 6.5's term 'margin' (er = eps_bits + 64<<r, main.cpp:1488). → Changed to '(plus 4 bits in the first raise, except for endpoint nodes)' and 'with margin 2^-(D+8+64*2^r)'.
   - Table 3 Selected enclosure: deficit +16; cumulative ladder; refine at B'-64, recertify with B=B': Cumulative is correct. extra_step (main.cpp:391-392) rounds x up to Bn, so the next cur = Bn. But the refinement at Bn-64 happens only when Bn-64 > cur (1539), never in ladder round r=0, and the row omitted the extra correction at B' that d06 Section 6.5 mentions. → Changed to 'A raise to B' refines at B'-64 if needed, takes the extra correction at B' and recertifies with B=B'.'
   - Section 7.3 first paragraph: binary64 library functions; Windows/Linux outputs identical, so no instance of the difference: I reran the comparison: 80 Linux run files against windows/runs plus windows-extra/runs, after removing CR and timers, gave 80 compared and 0 different. std::log2 is used at main.cpp:1476 and 1503. 'all outputs' could be read as including -o files, which the comparison did not cover. → Changed 'all outputs' to 'all recorded outputs'.
   - Section 7.3: Legendre reach of the exact tie fallback (about 15,700 at d=100, 1,670 at d=1000, 'somewhat more' near zero): The numbers are correct; my recomputation of per = bu + 2bv + 4 + 4 bitlen(n) + 8 gives the same. d05 Section 5.4 now states the same reach more precisely (n<=15694 at d=100, n<=1673 at d=1000), so the paper gave the figure twice at different precisions. 'Somewhat more for ties near zero' also understates a ratio of about 1.45 (22,641 vs 15,694). → Replaced the clause with a pointer: 'Section 5.4 states the reach of the latter for Legendre parameters.' Added a fake label sec:5.4 to the wrapper.
   - Section 8.2: tail gap in the checker for unnamed '... and K more' lines: The substance is correct: arb_reference.py:989-1008 and 1383-1385, and the only saved partial-status tail is fail-digits-B70 (DIGITS_NOT_CERTIFIED, all 20 weights undecided: 5 named plus 15 more). But it said stderr names the first five 'failed' entries, while d02 Section 2.3 and main.cpp's messages call them undecided entries. → Changed 'failed entries' to 'undecided entries'.
   - Test wrapper: fake labels sec:6.1, sec:9.4: None. Both labels exist in d06 and d08. → Also added sec:4.4 and sec:5.4 for the new pointers (both exist in d04 and d05).

### d08 — §9, Tables 5–6

1. **§9.1, last sentence of the 'Each workload ran as a fresh process' paragraph** — findings route-S package 6.1
   - Editor's text (final wording: see the word diff): Native runs were not load-gated; comparison timings use the load-gated protocols of Section~\ref{sec:10.2}.
   - Grounding: docs/audits/2026-10-16-designed-route-s-edits.md §6.1 (approved wording). Gates: settings.load_threshold = 10.0 in results/2026-10-07-windows-compare-single-quiet/compare-arb.json and 15 for the L/G report (package §8). sec:10.2 is the label of 'Measured routes and timing boundaries' in chunks/d09.tex:36.
2. **§9.1, SHA-256 display** — findings cross_doc-16
   - Editor's text (final wording: see the word diff): \footnotesize\texttt{8db53f0be6e29100ed0fa0cb80a5083eafba00d2619eebb13b59082ad1c59946}.
   - Grounding: The hash is 64 hex digits without a period: environment sha256 = 8db53f0b...c59946 in results/2026-10-07-windows/native-results.json and -windows-extra/native-results.json. The sentence period now sits outside the code font.
3. **§9.2, end of first paragraph ('The 40 cases comprise ...')** — findings evidence-11
   - Editor's text (final wording: see the word diff): ... exact rational examples; and both signs of an exact decimal node tie. The Windows matrix was recorded in two checked runs of the same executable, 36 cases and then four cases added later; the Linux reproduction in Section~\ref{sec:9.4} ran all 40 together.
   - Grounding: results/2026-10-07-windows/native-results.json: summary.cases = 36, generated_utc 11:11:38Z. results/2026-10-07-windows-extra/native-results.json: 4 cases (tie-n2-k1-d1-refl, hard-alpha-2e5-k0-d20, fail-bruns-k-B1, natural-fail-huge-alpha), generated_utc 13:01:02Z. Both record the same executable sha256 8db53f0b...c59946. results/2026-10-07-linux/native/native-results.json: summary.cases = 40. reproducibility/README.md line 84 says 'The 4 cases added after review'. I wrote 'added later' so that it does not suggest peer review.
4. **§9.2, second paragraph, checker totals** — findings empirical-1, gap-checker-1
   - Editor's text (final wording: see the word diff): Its totals were 20,369 index proofs, 39,726 rounding decisions (15 of them on DNC weights that carry no rounding claim, five of which were indeed not correctly rounded), 39,751 radius containments, ...
   - Grounding: Recount: the sum of check.result.rounding_checks over the 36+4 Windows cases is 39,726, and radius_checks sum to 39,751. Case fail-digits-B70 has rounding_checks = 33, and its notes say 'stderr names 5 weight(s) without a rounding claim and 15 more not named' and 'weight[5], [6], [7], [10], [19]: not correctly rounded, counted against the 15 unnamed uncertified printed weights'. Saved stderr runs/fail-digits-B70.stderr.txt names weight[0..4] and then '... and 15 more'. main.cpp:1648-1659 counts every weight with !w.ok in wundecided, so none of the 20 weights carries a claim. The existing 'No c…
5. **§9.2, third paragraph** — findings evidence-14
   - Editor's text (final wording: see the word diff): Of the 34 runs printing weights, which include the DNC and WNC runs but not the two root-only inputs, 25 exercised the general log-gamma normalization path, ...
   - Grounding: Status counts in the native JSONs: CE 17, IS 16, IB 1 (34 successful runs, including the 2 root-only runs). Weight lines are printed by 16 complete + 16 selected + DNC + WNC = 34 runs. The NC, SF and BSF runs print 'weights=0' (saved stdout of fail-complete-B1, fail-index-k-B1, fail-bruns-k-B1, natural-fail-huge-alpha).
6. **Table 5, \deightab macro (stacked alpha/beta cell)** — findings cross_doc-16
   - Editor's text (final wording: see the word diff): \providecommand{\deightab}[2]{$\vcenter{\baselineskip=10.5pt\lineskiplimit=0pt\vskip2.5pt\hbox{$#1$}\hbox{$#2$}\vskip2.5pt}$}
   - Grounding: Layout only, following the finding's second option ('vertically centre the stacked pair'). Before, alpha sat on a line above the row's other cells and visually joined the previous row. The rendered build (build/d08-edit, p.2-3, zoom at 220 dpi) now shows each alpha/beta pair centred inside its own row band. Columns, cells, caption ('stacked as alpha, beta') and labels are unchanged.
7. **Table 5 caption** — findings empirical-7
   - Editor's text (final wording: see the word diff): $r_x$ is the maximum printed node radius, $R_w$ the relative-weight-error bound; -- marks runs without printed weights, for which the NC, SF and BSF runs print an infinite bound.
   - Grounding: main.cpp:1566 (rel_inf = !proven) and 1666-1668 print 'weights=0 max_weight_relradius<=inf'. Saved stdout of fail-complete-B1 (NC), fail-index-k-B1 (SF), fail-bruns-k-B1 (BSF) and natural-fail-huge-alpha (NC) all end with 'weights=0 max_weight_relradius<=inf'. I kept the '--' cells because the v1.0.2 formatter (paper_tables.py sci(): 'inf' -> '--') prints them that way. I regenerated Table 5 with it in scratch, and only the 33.0 cell differs.
8. **Table 5, n=3000 complete-rule row, time cell** — findings evidence-13
   - Editor's text (final wording: see the word diff): $33.0^{\dagger}$
   - Grounding: The minimum of the windows-repeats runs is 33.0305 s. The v1.0.2 paper_tables.py sig3() ('%#.3g') prints 33.0, and my scratch regeneration of Table 5 with v1.0.2's formatter gives '33.0$^\dagger$'. This matches the text's '33.0 seconds' and the other three-significant-digit daggered cells. The designed draft's evidence tag is now v1.0.2.
9. **Table 6 caption** — findings empirical-6, evidence-9
   - Editor's text (final wording: see the word diff): ... refusals are predicted exponent-range refusals, not failed checks. ``Moments'' counts complete-rule runs whose moment inclusions through degree 4 were verified.}
   - Grounding: results/2026-10-07-windows-sweep/normalization-sweep.json: summary.total.sum_rules_verified = 393. 393 runs carry 5 moment_checks each and 38 carry 0, a total of 1,965 inclusions. All sweep runs have n in {3,8}, so the degree min(2n-1,4) of §8.2 (chunks/d07.tex:110) is 4.
10. **§9.2, end of the long-run-ranges paragraph** — findings route-S package 6.2, comparisons-6
   - Editor's text (final wording: see the word diff): The causes of the larger timing spreads were not isolated. An idle-machine rerun of six of these selected pairs for Table~\ref{tab:8} gave medians from 2\% above to 17\% below their Table~\ref{tab:5} values (Section~\ref{sec:10.3}). For the two long selected runs, all rerun times, 47.7--47.8 and 37.8--37.9 seconds, lay below the native minima, which suggests that machine load contributed to the native spreads.
   - Grounding: The first added sentence is the package's §6.2 approved wording, with Table/Section refs as \ref. Recomputed from compare-single-quiet/compare-arb.json medians.jr_wall: 0.5385, 0.5678, 5.2249, 6.1966, 47.786, 37.833, against Table 5's 0.648, 0.621, 5.13, 6.06, 54.3, 43.6. That is -17% to +2%. The second sentence follows the comparisons-6 verifier ('supports, but does not prove'). JR wall samples: n=10^7 47.704/47.786/47.799 s and n=50,d=10^4 37.792/37.833/37.946 s. Both sets lie below the native minima of 54.3 s (windows-repeats) and 43.6 s, with run_busy_range 11.5-12.5% and 10.0-17.1%.
11. **§9.3, second paragraph** — findings evidence-12, normalization-5
   - Editor's text (final wording: see the word diff): All runs use $n\in\{3,8\}$ and $d\in\{30,100\}$, which suffices to test this common factor; selected-node runs cover both weight paths.
   - Grounding: Counter over (n, d, mode) of all 451 runs in normalization-sweep.json: (3,30,all) 103, (3,100,all) 102, (8,30,all) 102, (8,100,all) 102, (8,30,k) 22, (8,100,k) 20. No other values occur.
12. **§9.3, third paragraph** — findings empirical-6, evidence-9
   - Editor's text (final wording: see the word diff): ... with 2,017 printed weights checked and 1,965 moment inclusions through degree 4 in 393 complete-rule runs, and 20 correctly refused runs ...
   - Grounding: normalization-sweep.json: 393 runs × 5 moment_checks = 1,965, and weights_checked = 2017. The count is now in the same unit as §9.2's '87 moment inclusions' (the sum of len(moment_checks) over the 40 native cases is 87).
13. **§9.4** — findings evidence-4
   - Editor's text (final wording: see the word diff): The counts matched Windows; three tooling tests were skipped because they run the pinned executable from a default Windows path that the runner did not have.
   - Grounding: reproducibility/test_arb_reference.py:27-28: EXE = os.environ.get('JACOBI_EXE', r'C:/Users/rezoc/CLionProjects/JacobiRoots-5fb6e43/build-release/JacobiRoots.exe'). Line 784: @unittest.skipUnless(HAVE_FLINT and os.path.exists(EXE), ...) on class TestWithExecutable, which has 3 tests (lines 790, 795, 800). results/2026-10-07-linux/workflow-run.log lines 337/339: 'Ran 139 tests', 'OK (skipped=3)'.
14. **§9.4, last sentence** — findings route-S package 6.3 (§9.4 bullet), evidence-2, cross_doc-2
   - Editor's text (final wording: see the word diff): The Linux records are retained in the evidence release \texttt{\small v1.0.2}.
   - Grounding: Package §6.3, §9.4 bullet. Tag v1.0.2 = 16e13b01d27676444d7e459a5ba61d215b9013ae ('Release for the ACM TOMS article'). results/2026-10-07-linux is unchanged between v1.0.1 and v1.0.2 (audit evidence-2: git diff --stat v1.0.1 v1.0.2 shows no change there).

   Reviewer adjustments:
   - §9.2: parenthetical on the 39,726 rounding decisions (empirical-1, gap-checker-1): The numbers are right. My recount over the 40 cases gives rounding_checks 39,726 and radius 39,751. fail-digits-B70 has rounding_checks=33, and its notes list weight[5],[6],[7],[10],[19] as not correctly rounded. main.cpp:1648-1659 shows that all 20 weights are undecided. Two wording problems: 'on DNC weights that carry no rounding claim' reads as a restrictive subset of DNC weights, but every wei → Changed to '(15 of them on weights of the DNC run, which carry no rounding claim; five of these were not correctly rounded)'.
   - §9.2 long-run paragraph: package 6.2 sentence plus a new sentence on the two long rerun pairs (route-S 6.2, comparisons-6): The package sentence checks out. The quiet medians 0.5385, 0.5678, 5.2249, 6.1966, 47.786 and 37.833 against Table 5's 0.648, 0.621, 5.13, 6.06, 54.3 and 43.6 give -16.9% to +2.3%. The editor's added sentence has the right numbers: rerun samples 47.704-47.799 and 37.792-37.946 s, native minima 54.322 and 43.6. But it said 'the two long selected runs'. Table 5 has three long selected runs: 54.3†, 4 → Changed 'For the two long selected runs' to 'For the two rerun pairs among the long runs'.

### d09 — §10–12, Tables 7–8

1. **Section 10, Table 7 (float placement and column setting)** — findings cross_doc-16, comparisons-17
   - Editor's text (final wording: see the word diff): The Table 7 float, with unchanged content, moved to just after the first paragraph of Section 10.1, where it is first cited, with placement [htbp]. Each column is now >{\raggedright\arraybackslash}p{...} at the same widths. In the full-document build (agents/align/d09/full/main.pdf) Table 7 now sits on p.26 after the Section 10 heading on p.25, not above it.
   - Grounding: Layout only. Verified in the rendered test and full-document builds (agents/align/d09/png/e-p01.png, full/f-p25.png, f-p26.png). The Storck reference [27] part of comparisons-17 belongs to d10.
2. **Section 10.2, paragraph 1 (route definitions and agreement counts); route-S package section 2** — findings comparisons-1, cross_doc-1, gap-docs-1, gap-headline-2, gap-recheck-1
   - Editor's text (final wording: see the word diff): ... all node and weight roundings are decided. Route S, written by the authors in Python on python-flint with the machinery of the reference checker (Section~\ref{sec:8.2}), computes one selected node and its weight from scratch: Sturm counts in ball arithmetic bracket the zero, Newton steps with precision doubling refine it, Sturm counts at exact dyadic points prove its index, and \eqref{eq:16} with Arb's \texttt{\small lgamma} gives the weight; precision is raised when a rounding is undecided. All three routes produce the same numerical deliverable as \JR. [L/G sentence unchanged] In the route-S records, the eight selected nodes and weights agreed in the same way.
   - Grounding: reproducibility/compare_arb.py lines 42-68 (route S: arb_reference machinery, Sturm bracketing at exact dyadics, Newton with precision doubling, proof by Sturm counts at x*-/+2^-E, Szego weight with K_n from Arb lgamma, refining until decided). Eq. (16) is the derivative formula (d03.tex:85-87). compare-single-quiet/compare-arb.json crosscheck: nodes_agree 8, weights_agree 8, all passed (recomputed with agents/align/d09/recompute.py).
3. **Section 10.2, paragraph 2 (baseline and A_i definition)** — findings comparisons-1, comparisons-7, gap-recheck-1
   - Editor's text (final wording: see the word diff): The former subtracts the median of \texttt{\small -n 2 -d 1 -w -q} measured in the same session, 12.6 milliseconds for routes L and G and 11.9 milliseconds for route S, from the full-process median. ... The alternative's in-process time includes its library calls over all precision attempts and its exact rounding decisions---for route S also the interpreted Python code that issues those calls---but excludes Python start-up and imports, route G's loading and self-check of its FLINT interface, and process teardown; for routes L and G the whole-process time exceeded it by 83--104 milliseconds per case. Thus these columns are not identical computational kernels.
   - Grounding: baselines.jacobiroots_trivial.median: 0.01263 s (windows-compare) and 0.01194 s (compare-single-quiet). The A_i exclusions follow the alt_breakdown fields interpreter_start, harness_import, import_flint, ctypes_setup (route G only), other_in_worker and teardown. Recomputed medians.alt_wall - alt_compute - alt_exact_checks over the 32 L/G cases gives 83.4 ms (L n=100 d=100) to 103.5 ms (G (1/2,-1/3) n=400). Package section 2 wording, with the verifier-corrected exclusion list of comparisons-7 merged in.
4. **Section 10.2, paragraph 3 (Python start-up, start-up rule, load gate)** — findings comparisons-1, comparisons-5, gap-recheck-1
   - Editor's text (final wording: see the word diff): Python start-up and import alone took 67.7 milliseconds in the L/G session and 69.6 milliseconds in the route-S session. Where \JR's whole time is below twice its session's trivial-run baseline, no baseline-adjusted ranking is made. ... Routes L and G start each run after system-wide load falls below 15\%; their recorded load during the runs was 0.0--81.2\%. The route-S session ran with no other benchmark active and gated each run at 10\%; its recorded load was 6.2--25.0\%. Both ranges include the measured process. Neither threshold controls load during execution.
   - Grounding: baselines.worker_interpreter_import_flint medians: 67.7 ms (windows-compare) and 69.6 ms (quiet). settings.load_threshold: 15.0 and 10.0. min/max of medians.run_busy_range: 0.0-81.2 (L/G) and 6.2-25.0 (S). compare-arb.md says the load 'includes the measured process itself'. 'No other benchmark active' comes from commit 6b0b19d and reproducibility/README.md line 89 (package section 2 provenance note). Sample counts in the quiet report are 3 or 5 per side, so the existing sampling sentence still holds. This also reports the L/G load ranges that comparisons-5 asked for.
5. **Table 8 caption** — findings comparisons-1, cross_doc-1, gap-docs-1, gap-headline-2, gap-recheck-1, comparisons-3, gap-recheck-2, evidence-v1
   - Editor's text (final wording: see the word diff): Completed comparisons from the source measurements. L: Arb Gauss--Legendre; G: author-written FLINT isolation plus Arb weights; S: author-written selected-node route on Arb, measured in a separate session with a stricter load gate (Section~\ref{sec:10.2}). Parameters for G and S are indicated by panel. All times are seconds. $J_b$: baseline-adjusted \JR\ process time, using the trivial-run baseline of its session; $A_i$: ... [rest unchanged]
   - Grounding: Package section 1.2 replacement caption. Gates 15% and 10% from settings.load_threshold of the two reports; per-session baselines as above.
6. **Table 8 body (new route-S panel; L-row index format)** — findings comparisons-1, cross_doc-1, gap-docs-1, gap-headline-2, gap-recheck-1
   - Editor's text (final wording: see the word diff): A new panel row, \dninepanel{Route S: selected node and weight, $(\alpha,\beta)=(1/3,-1/4)$}, is appended, followed by 8 rows with the article's alternating shading: S 10^4/50/k=5000: 0.0575 0.125 0.0694 0.230; S 10^5/50/k=0: 0.527 1.28 0.539 1.39; S 10^5/50/k=50\,000: 0.556 1.24 0.568 1.35; S 10^6/30/k=500\,000: 5.21 13.5 5.22 13.7; S 10^6/100/k=0: 6.18 15.3 6.20 15.6; S 10^7/20/k=5\,000\,000: 47.8 178 47.8 179; S 100/1000/k=0: 0.0351 0.00660 0.0470 0.110; S 50/10000/k=0: 37.8 0.235 37.8 0.343. The L row now reads $k=250\,000$.
   - Grounding: docs/audits/2026-10-16-designed-table8-route-s.tex. I recomputed every value from compare-single-quiet/compare-arb.json (J_b = medians.jr_wall - 0.011942, A_i = alt_compute + alt_exact_checks, J_p = jr_wall, A_p = alt_wall, 3 significant digits). I also ran the v1.0.2 formatter from a git-archive export (agents/align/d09/v102: 'python -m reproducibility.paper_tables compare'), which wrote 32 rows identical to these, including 'k=250\,000' for the L row. No row is start-up dominated (jr_wall >= 2 x 11.9 ms in all cases).
7. **Section 10.3, paragraph 2 (route G), restricted to complete rules** — findings comparisons-1, cross_doc-1, gap-headline-2, gap-recheck-1
   - Editor's text (final wording: see the word diff): Against route G, at the two general pairs $(1/2,-1/3)$ and $(1/3,-1/4)$, the baseline-adjusted comparisons favor \JR's complete rules for $100\le n\le 400$. ... For complete rules with $n\le 50$ the adjusted estimate is start-up dominated.
   - Grounding: Package section 3.1. The new S rows at (1/3,-1/4) have n=100 favouring route S (J_b 0.0351 vs A_i 0.00660) and n=50 not start-up dominated, so the unrestricted statements would contradict Table 8.
8. **Section 10.3, paragraph 3 (route S), replaced by two paragraphs** — findings comparisons-1, cross_doc-1, gap-docs-1, gap-headline-2, gap-recheck-1
   - Editor's text (final wording: see the word diff): Package section 3.2 wording, verbatim apart from LaTeX refs. 'Route S demonstrates that selected certified pairs can be assembled ... Its rows in Table~\ref{tab:8} come from a session with no other benchmark running and a 10\% load gate before each run (Section~\ref{sec:10.2}). An earlier session that overlapped another benchmark is not used; it gave the same ranking in all eight cases under both boundaries. For $10^4\le n\le 10^7$ and $20\le d\le 100$, \JR\ delivered the pair 2.2--3.7 times faster under the baseline-adjusted boundary and 2.4--3.7 times faster as whole processes. ... 0.95--1.26 microseconds ... 0.60--0.88 microseconds at precisions from 141 to 1184 bits ... Route S made 12 o…
   - Grounding: Recomputed from compare-single-quiet/compare-arb.json. A_i/J_b = 2.18, 2.43, 2.23, 2.59, 2.48, 3.72 and A_p/J_p = 3.31, 2.57, 2.38, 2.62, 2.51, 3.74. d=1000: J_b/A_i = 5.31, A_p/J_p = 2.34. d=10^4: 161.2 and 110.2. Passes are the medians of sturm+logderiv+ratio: 12, 12, 12, 12, 13, 13, 16, 19. The earlier compare-single report gives the same winners in all 8 cases under both boundaries. Per-step 0.949-1.26 us and counting 0.604-0.877 us (141-1184 bits) come from the compare-arb.md cost-model table. Timers come from crosscheck.jr_untimed.summary ('newton=0.00s certificate=0.00s'; '0.02s/0.03s')…
9. **Section 10.3, paragraph 4 (exact ties), second sentence** — findings comparisons-1, gap-recheck-1
   - Editor's text (final wording: see the word diff): The L, G and S timing cases contain no decimal tie.
   - Grounding: compare-single-quiet/compare-arb.json contains no node_tie key (grep count 0), and every node and weight rounding was decided (n_undecided 0, all crosschecks passed). The final sentence on weight-tie resolvers is unchanged (package section 6.4).
10. **Section 11, paragraph 2 (weight-cap threshold in parameter terms)** — findings gap-headline-3
   - Editor's text (final wording: see the word diff): Only rational parameters are accepted, exponent and integer-size caps limit requests (with $\beta=0$, weights are refused from about $\alpha=1.7\cdot10^7$, while nodes alone are not), and bounded retries ...
   - Grounding: main.cpp:1255-1268: with -w, mu_0 (and K' in all-roots mode) must be within the exponent range or the run exits 2; there is no such check without -w. W_EXP_MAX = 2^24 (main.cpp:683). For beta=0, mu_0 = 2^(alpha+1)/(alpha+1), and log2 mu_0 crosses 2^24 at alpha of about 1.678e7. Scratch build: '-n 5 -a 16000000 -b 0 -d 10 -w -q' gives COMPLETE_ENCLOSURE, exit 0. '-a 17000000 ... -w' (with and without -k 0) prints '-w: the weights are out of range', exit 2. '-a 17000000' without -w gives COMPLETE_ENCLOSURE, exit 0. The body cap description is in d06 (Section 6.1), and the abstract qualification …
11. **Section 11, paragraph 2 (natural failure regimes)** — findings gap-headline-4
   - Editor's text (final wording: see the word diff): ... do not guarantee successful certification for every admissible input. Closely clustered zeros (Remark~\ref{thm:5.2}) can fail at a small $d$ yet certify at a larger one, and a parameter within $10^{-300}$ of $-1$ can leave a node's 200th decimal undecided. Absolute decimal places ...
   - Grounding: Scratch build. '-n 5 -a 10^400 -b 10^400+1 -d 20 -q' gives NOT_CERTIFIED (overlapping enclosures), exit 1. The same with -d 100 gives COMPLETE_ENCLOSURE, exit 0. '-n 2 -a 0 -b -0.(300 nines) -d 200 -q' gives DIGITS_NOT_CERTIFIED with 'root[1]: the certified enclosure (radius 1.12e-195 ...) does not fix decimal 200', exit 1, while -d 100 gives COMPLETE_ENCLOSURE. Remark 5.2 (d05.tex:58) is the certificate-grid limit. This follows the verifier's corrected statement.
12. **Section 11, paragraph 2 (absolute-place caveat near the endpoints)** — findings gap-recheck-7
   - Editor's text (final wording: see the word diff): Absolute decimal places for nodes do not ensure the same number of significant digits near zero, and a node closer than $\frac12\cdot10^{-d}$ to $\pm1$ prints as $\pm1$.
   - Grounding: Correct rounding to d places, half away from zero (Section 2 contract): any x with |x -+ 1| < 0.5*10^-d rounds to +-1. The verifier reproduced n=5, a=0, b=-1+10^-35, d=30: root[4] = -1 + 8.0e-37 prints as -1.000...000 with COMPLETE_ENCLOSURE.
13. **Section 11, paragraph 3 (comparison conclusions)** — findings comparisons-1, cross_doc-1, gap-docs-1, gap-headline-2, gap-recheck-1
   - Editor's text (final wording: see the word diff): ... not a universal superiority claim. Once process start-up is excluded, Arb's specialized routine is faster in every measured Legendre workload; as whole processes, \JR\ is faster only in the two shortest ones. The tested general complete rules show a practical advantage ..., and selected pairs demonstrate operation at much larger degrees without constructing an entire rule. Against the author-written selected-node route on Arb, \JR\ was 2.2--3.7 times faster under the baseline-adjusted boundary (2.4--3.7 times as whole processes) for $10^4\le n\le 10^7$ and $20\le d\le 100$. This margin compares the two implementations, including that route's interpreter overhead, rather than the two algo…
   - Grounding: Package section 4.1. In Table 8's L rows, A_i < J_b in all 8 cases. J_p < A_p only for L 100/100 (0.0265 vs 0.0878) and L 10^4 k=2500 (0.0445 vs 0.0848), the two shortest workloads. This also covers comparisons-13, which is listed under d01. S ratios are as recomputed above.
14. **Section 11, paragraph 4 (natural extensions); optional package section 4.2** — findings comparisons-1
   - Editor's text (final wording: see the word diff): ... less expensive rigorous normalization at very high precision (which accounts for nearly all of \JR's 37.8 seconds in the $d=10^4$ selected pair of Table~\ref{tab:8}), reduced selected-node memory ...
   - Grounding: Quiet report n=50, d=10^4: J_p 37.8 s, Newton+certificate timers 0.02+0.03 s (these include the weight computation, Section 7.1), trivial baseline 11.9 ms. The remainder is normalization outside the timers (main.cpp:1255-1281). This matches Section 9.2's 'the high-precision normalization outside those timers dominated'.
15. **Section 12, paragraph 1 (evidence tag); package section 6.3** — findings comparisons-3, evidence-2, cross_doc-2, evidence-v1, gap-citations-v1, gap-docs-2, gap-recheck-2
   - Editor's text (final wording: see the word diff): The native evidence records and reproduction scripts are identified by tag \texttt{\small v1.0.2}, commit \texttt{\small 16e13b01d27676444d7e459a5ba61d215b9013ae}. The numerical C++ source is unchanged between those identifiers. The native, sweep and Linux run records are unchanged from \texttt{\small v1.0.1}; \texttt{\small v1.0.2} adds the route-S comparison session of Table~\ref{tab:8}, the Windows log of the 139 verification-tool tests (Section~\ref{sec:8.3}), and the revised table formatter that computes Table~\ref{tab:8}'s baseline-adjusted and in-process columns. The repository location ...
   - Grounding: git rev-parse v1.0.2^{commit} = 16e13b01d27676444d7e459a5ba61d215b9013ae. 'git diff --quiet 5fb6e43 v1.0.2 -- main.cpp CMakeLists.txt tests' succeeds (unchanged). 'git diff --stat v1.0.1 v1.0.2 -- reproducibility/results' shows 19 added files: the 2026-10-07-windows-compare-single-quiet session plus results/2026-10-07-windows/unit-tests.log ('Ran 139 tests'), with no change to the native, sweep or Linux records. c999741 (which adds paper_tables.delivery()) is an ancestor of v1.0.2 and not of v1.0.1. The 'Linux run ... at v1.0.0; the later evidence tag retains those results' sentence stays true…
16. **Section 12, after the native command block (new Table 8 command)** — findings comparisons-3, gap-recheck-2, evidence-v1
   - Editor's text (final wording: see the word diff): Table~\ref{tab:8}'s values are computed from the saved comparison reports by
\begin{codeblock}
python -m reproducibility.paper_tables compare table8.tex \
  reproducibility/results/2026-10-07-windows-compare/compare-arb.json \
  reproducibility/results/2026-10-07-windows-compare-single-quiet/compare-arb.json
\end{codeblock}
   - Grounding: v1.0.2 reproducibility/paper_tables.py usage line 6 and main() lines 196-202. I ran the command from a v1.0.2 git-archive export (agents/align/d09/v102), which printed '32 rows written', matching Table 8. Package section 6.3 asked for an inline sentence; the command is set as a codeblock, like the existing native commands, so it does not overrun the line.

   Reviewer adjustments:
   - Section 10.2 para 2: per-session baselines (12.6 / 11.9 ms), A_i exclusions, and the 83-104 ms L/G overhead: The numbers check: baselines 0.012630 and 0.011942 s, and the median alt_wall-(alt_compute+alt_exact_checks) over the 24 L/G cases is 83.4-103.5 ms. The ctypes load and self-check is route-G only (compare_arb.py:86). The wording was unclear: 'for routes L and G the whole-process time exceeded it' could be read as JacobiRoots' whole-process time. → Changed 'the whole-process time' to 'their whole-process time'.
   - Section 11: clustered-zeros and near -1 failure regimes: The facts reproduce on the scratch build. n=5, a=10^400, b=10^400+1 at d=20 gives NOT_CERTIFIED (the Table 5 NC case, d08:92); at d=100 it gives CE. b=-1+10^-300 at d=200 gives DIGITS_NOT_CERTIFIED 'does not fix decimal 200'; at d=100 it gives CE. Style problem: the sentence said that zeros 'can fail ... yet certify', but it is requests that fail or succeed. → Reworded to 'Requests with closely clustered zeros (Remark~\ref{thm:5.2}) can fail at a small $d$ yet succeed at a larger one'.

### d10 — References

1. **References, \bibitem{r7} (reference [7]), URL line** — findings comparisons-3, evidence-2, gap-recheck-2, cross_doc-2, gap-citations-v1, route-S package 6.3 (reference [7] bullet)
   - Editor's text (final wording: see the word diff): \newblock \mbox{\url{https://github.com/rezochika/JacobiRoots/tree/v1.0.2}}
   - Grounding: Route-S edit package 6.3, reference [7] bullet (final wording). `git rev-parse v1.0.2^{commit}` = 16e13b01d27676444d7e459a5ba61d215b9013ae, and its tag message is 'Release for the ACM TOMS article'. `git ls-tree v1.0.2 reproducibility/results/` contains 2026-10-07-windows-compare-single-quiet (the route-S rows), which v1.0.1 lacks. The paper_tables.py delivery() function that computes J_b/A_i was added in c999741 and is in v1.0.2 only.
2. **References, \bibitem{r7} (reference [7]), evidence-tag line** — findings comparisons-3, evidence-2, gap-recheck-2, cross_doc-2, gap-citations-v1, route-S package 6.3 (reference [7] bullet)
   - Editor's text (final wording: see the word diff): Evidence tag v1.0.2, commit 16e13b01d27676444d7e459a5ba61d215b9013ae; numerical source commit 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9.
   - Grounding: The wording follows package 6.3 exactly. `git rev-parse v1.0.2^{commit}` = 16e13b01d27676444d7e459a5ba61d215b9013ae and `git rev-parse 5fb6e43` = 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9; the numerical source commit is unchanged and is byte-identical to main.cpp per the task context. The reference entry has no other changes.
3. **References, \bibitem{r4} (reference [4]), author** — findings gap-citations-3
   - Editor's text (final wording: see the word diff): Dariusz~W. Brzezi\'nski. 2018.
   - Grounding: Per the verified finding, Crossref (works/10.15439/2018F107) gives the given name 'Dariusz' and OpenAlex gives 'Dariusz W. Brzeziński'. The initials agree with docs/related-work.md:450 ('D. W. Brzeziński') and v5 [32]. The title, ACSIS vol. 15, pages 297–306, year and DOI are unchanged.
4. **References, \bibitem{r27} (reference [27]), journal line** — findings comparisons-17
   - Editor's text (final wording: see the word diff): \emph{Interval Computations}, no.~4 (1993), 114--124.
   - Grounding: docs/related-work.md:473 cites [Sto93] as 'Interval Computations 1993(4) 114–124', so 4 is an issue number within the 1993 year, not a volume. v5 [28] likewise uses 'no. 4'. Only the issue marker changes. The Table 7 placement part of this finding is in another chunk.

## Assembly and cross-draft consistency fixes

- d08 §9.2 (route-S package 6.2 sentence): changed 'An idle-machine rerun of six of these selected pairs' to 'A load-gated rerun of six ...'. The new wording matches §9.1 ('Native runs were not load-gated; comparison timings use the load-gated protocols of Section 10.2'), §10.2 (10% gate, recorded load 6.2-25.0% in results/2026-10-07-windows-compare-single-quiet/compare-arb.json) and §10.3. It also follows package §7, which removed the 'otherwise idle machine' claim.
- d08 Table 6: placement changed from [t] to [hb]. Table 5's taller stacked rows now run onto a third page, and the [t] float landed at the top of p.24 between two parts of the Table 5 longtable. It now follows the 'Adding weights ...' paragraph, after Table 5 ends. Rendered and checked on p.24.
- d07 Table 3, 'Product weights' row: changed 'a node raised to precision $P$ is recertified with $B=P+64$' to '$T'$ ... $B=T'+64$'. P already denotes the interval-count precision in the 'Interval counts' row of the same table, and T' is the raised-precision symbol of the 'Node retries' row. The fact is unchanged (main.cpp:1428-1432, certify_root(..., P + 64)).
- d01 abstract: changed 'weights require normalization constants within $2^{\pm 2^{24}}$' to '... with binary exponents within $\pm 2^{24}$'. This states the same exponent cap as §6.1 ('binary-exponent caps ±2^24', 2^{-2^24-1} <= |x| < 2^{2^24}) and main.cpp:683-685 (mpfr_get_exp in [-2^24, 2^24]). The old wording excluded the factor-2 band below 2^{-2^24}.
- Checked and consistent without edits: (1) Evidence tag v1.0.2 / 16e13b01d27676444d7e459a5ba61d215b9013ae is the same in §7, §9.4, §12 and ref [7]; v1.0.1 now appears only in the §12 sentence 'unchanged from v1.0.1'. (2) Route-S figures agree across the abstract, §10.2, §10.3, §11, Table 8 and §9.2. These are 2.2-3.7 baseline-adjusted and 2.4-3.7 whole-process; 5.3x and 161x baseline-adjusted, 110x whole-process; JR 2.3x faster whole-process at d=1000; baselines 12.6 and 11.9 ms; start-up 67.7 and 69.6 ms. §9.2's '2% above to 17% below' is the inverse of §10.3's '2% lower to 20% higher'. (3) The Legendre claims in the abstract, §10.3 and §11 match Table 8: J_p < A_p only in the two shortest runs, 0.0265 and 0.0445 s. (4) Exit-code statements agree across the §1 intro, Table 1, Table 2, §2.3 and §7.3. (5) Retry schedules agree across eq. (20), Algorithm 2 step 4, Table 3 and §6.5: T+64/T+192/T+448, B = precision+64; the selected ladder is cumulative, refines at B'-64 if needed and certifies with B = B'; the complete-rule margin is eps_d 2^{-64·2^r}; endpoint nodes get no +4. (6) The chi/kappa rule is identical in §4.4 and the Table 3 'Cluster allowance' row (same nu, nu_min, -7-bitlen(n) notation). The exact-tie reach (n<=15694 / 1673) appears only in §5.4, and §7.3 points to it. The Selected-weight gap search (64ρ, P/2P/4P, four halvings, >=4ρ) agrees between §6.3 and Table 3. (7) Route S is defined in §10.2 before the Table 8 rows and §10.3; Table 7's capability row is self-describing (package 6.4). nu, kappa, chi, Lambda, L(a), T', zeta, Sigma, Y_i, delta_± and S (eq. 22) are each defined before or at first use. (8) The §12 reproduction command matches paper_tables.py main() (argv: 'compare', output, inputs), and both cited result directories exist.
- (cross-draft) designed/chunks/d09.tex (Sec. 11 limitations): v5 says a node 'within 10^{-d}/2 of an endpoint' prints as +-1, while the designed draft said 'closer than 1/2*10^{-d}'. Changed the designed text to 'a node within $\frac12\cdot10^{-d}$ of $\pm1$ prints as $\pm1$'. Reason: a node exactly half a unit from 1 is a decimal tie, and ties round away from zero (round-half-away in main.cpp's rounding, as both drafts state), so it also prints as +-1. 'Within' (<=) is the correct statement and matches v5.

## Findings not applied

### Left for the authors (outside "align with the algorithm")

- **gap-headline-3 (title part)** (d01): Retitling the paper is not a minimal edit and is an author decision. The abstract now carries the qualification, so the title is left unchanged.
- **gap-headline-5 (§1.1 last sentence 'Resource limits and failure behavior are part of the interface ...')** (d01): The verifier found the paper's wording technically accurate. The defect is an uncaught std::length_error on LP64 for absurd n (main.cpp:178, 1212, 1686-1689), and §1.1 states no specific limit. The concrete fix belongs to Table 2's -n row and §7.3 (other chunks): state the platform-dependent N_MAX = floor(LONG_MAX/4) (536,870,911 on Windows). A code fix is out of scope because the repository is re
- **indexing-6** (d05): The designed (27) already gives the range 1 ≤ i < n and d_i = q_i/q_{i-1}, which is consistent with main.cpp:491-527. The missing range is in v5 (43), in a v5 chunk. Aligning the two manuscripts' indexing conventions is a cross-manuscript decision outside this scope.
- **empirical-1, gap-checker-1** (d07): The 39,726 rounding-decision total is in Section 9.2 (chunk d08).
- **gap-checker-1 suggested checker change (count tail decisions separately)** (d08): It would change repository code, which is read-only and out of scope. The article text now states the composition of the 39,726 instead.
- **gap-headline-2 (v5 parts: Section 1.3 'exploratory', Table 6 S* rows, license)** (d09): These concern the v5 draft. v5 stays consistent with its own tag v1.0.1, and license or declaration items are out of scope.
- **comparisons-5 (rerun L/G under the idle protocol, or qualify the G ratios)** (d09): The verifier showed no ranking is affected: G n=100, d=200 had load 7.5-12.5%. Only the load-range disclosure was needed, and it was added in Section 10.2.
- **Route-S package section 6.3, last two bullets (regenerate the Table 8 transcription in the manuscript-source package; repository still private)** (d09): Neither needs a text change. Package regeneration and repository visibility or DOI are author decisions outside this chunk's text.
- **gap-citations-v1 / route-S package 6.3: the public-repository and DOI-archive remark ('links resolve for referees only once it is public')** (d10): Repository visibility and DOI are author decisions and out of scope. The reference [7] URL is only retargeted to the v1.0.2 tag.

### Not applicable in that section (handled elsewhere, already correct, or invalid on re-check)

- **gap-headline-3 (parameter-level threshold: for beta=0 the refusal starts near alpha ≈ 1.68e7, and the refusal applies only with -w)** (d01): It belongs in the body (§6.1, d06; §11, d09), not in the abstract, which has no room for it.
- **gap-headline-6** (d02): Located in §1 paragraph 2 (chunks/d01.tex:33, 'otherwise an explicit status identifies the remaining guarantee'), not in this chunk. It is also listed in d01.json.
- **gap-headline-5** (d02): The change belongs in Table 2's -n row and §7.3 (chunks/d07.tex). The verifier found that the paper's wording 'handled allocation failures return exit code 2' is technically accurate, since std::length_error on LP64 for n > vector max_size (main.cpp:178, 1212, 1686-1688) is unhandled rather than a h
- **weight_rounding-4** (d02): Same LP64 N_MAX/std::length_error issue as gap-headline-5. Its locations are Table 2 and §7.3 (d07). Table 1 in d02 lists only memory exhaustion, which main.cpp:1162-1164 and 1686-1688 do handle with exit 2. This is a code defect on LP64; any paper-side qualification of the degree range belongs to T
- **gap-faultpaths-1** (d02): This is a code-robustness gap that appears only in mixed-C-runtime builds (printf at main.cpp:1569 versus mpfr_printf, and the stdout check at 1678 seeing only the exe's CRT). The release/evidence builds are not affected. The claim it qualifies, and the build guidance, are in §7.3 (d07). Table 1's '
- **empirical-4** (d02): The verifier concluded the paper makes no claim this contradicts (line reordering occurs only in an unsupported mixed-CRT build). Any build-requirement caveat belongs to the §7.3 direct-build sentence in d07.
- **weight_rounding-3** (d02): The verifier found the designed draft already correct: §2.3 states midpoint printing of undecided enclosed weights, the 'undecided' line and the five-entry stderr cap (main.cpp:1569-1572, 1650-1659). The remaining issue concerns v5 §5.10 only.
- **cross_doc-16 (other tables, status-name font size, SHA-256 period)** (d02): Only Table 1's stretched justification is in this chunk and was fixed. Tables 4, 5, 7 and the SHA-256 line are in other chunks. The smaller monospace for status names comes from the global preamble font scaling (Inconsolatazi4 Scale=0.95), which is outside this chunk.
- **cross_doc-7 (all parts except the unit vector in (11))** (d03): These parts belong to other chunks: g± in Prop 6.2 / Lemma 6.4 (d06), f_i/g_i, e_i, D_t and N_i in (24)/(28) (d05), D = diag((-1)^i) in the Prop 5.3 proof (d05), L/L±/L_k (d05/d06), and the first use of T and χ in §4.3 (d04). Only the e_{n-1} part of eq. (11) is in §3.
- **empirical-2** (d03): The location is designed Table 1 (§2.3, chunk d02) and §7.3 (chunk d07). Nothing in §3 relates to it.
- **gap-faultpaths-1** (d03): The location is designed §7.3 (d07) and Table 1 (d02). It is also mainly a code/build robustness issue (mixed-CRT MPFR). Nothing in §3.
- **gap-faultpaths-2** (d03): The location is designed Table 1 / §2.3 (d02) and §7.3 (d07). Nothing in §3.
- **interface-1** (d03): The location is Table 1, its row and caption (d02), with §7.3 (d07). Nothing in §3.
- **weight_rounding-3** (d03): The verifier refuted the designed part: designed §2.3 already documents midpoint printing and the five-entry stderr cap. The remaining part is v5 §5.10 only. Nothing in §3.
- **weight_rounding-4** (d03): The location is designed Table 2 (d07), §7.3 (d07) and Table 1 (d02). It is also primarily a code issue (std::length_error not caught on LP64). Nothing in §3.
- **candidates-8** (d03): The location is designed §4.1-4.2 eq. (18) and §4.4 (chunk d04), plus v5 §5.3. §3 uses neither τ nor the cluster allowance.
- **candidates-9** (d03): The location is designed §4.2 (chunk d04). Nothing in §3.
- **cross_doc-16** (d03): The finding covers table typesetting in Tables 1, 4, 5 and 7 and the SHA-256 line (chunks d02, d07, d08, d09). §3 contains no tables.
- **gap-recheck-7** (d03): The location is designed §4's χ paragraph (d04) and §11 (d09), plus v5 §10. Nothing in §3.
- **normalization-4** (d03): The location is designed Table 1 (d02), the Table 2 caption (d07) and §6.1 (d06). §3.4 only gives the beta integral for μ0 and says nothing about refusals.
- **candidates-8 (unify notation across the two drafts: chi, 2^kappa, trial point t)** (d04): This is an editorial choice across the two manuscripts. Within the designed draft, tau is used only in §4.2 (grep over all designed chunks) and has a single meaning, the binary64 trial point, distinct from the rational trial point t of the certificate. Renaming it would mean importing v5 notation, a
- **cross_doc-7 (renaming g±, f±, D_t, D sign matrix, e_i, N_i, L symbols)** (d04): Those overloads are in d03, d05 and d06 (eqs. (24), (28), Prop 5.3 proof, Prop 6.2, Lemma 6.4). In d04 only the forward reference for T and chi applied. D = ⌈d log2 10⌉ is kept here as the primary meaning. The new bit-length symbol was deliberately named nu rather than e, so it adds no further 'e' o
- **rounding-4 suggested '... unless the user supplies -B'** (d04): Not added. -B fixes the certificate scale and disables retries (main.cpp:1397, Bopt == 0). It does not raise the candidate precision T (main.cpp:1284-1286), and candidates-2's evidence shows the radius is limited by the candidate precision. The claim is not supported.
- **rounding-4 suggested threshold 'roughly beta+1 < 10^-d'** (d04): My scan (n=10, alpha=0, d=200; beta=-1+10^-e) found a band, not a threshold. e=50..200 certify after retries, e=300 and 400 end DIGITS_NOT_CERTIFIED, and e=500, 700, 1000 certify in the first pass. At d=20 and d=50, e up to 400 certify. So the text gives verified examples instead of a threshold form
- **cross_doc-7 (f_i/g_i vs f^±/g^±, g_± in Lemma 6.4)** (d05): The real double meaning, g_± used for both the factor intervals in Prop 6.2 and the gap half-widths in Lemma 6.4, has already been removed in d06 (half-widths renamed δ_±). f_i/g_i here are subscripted integer pairs used only in (24) and (28). Renaming them as well would mean rewriting (24) for a co
- **cross_doc-7 (e_i denominators vs e_ρ, e in (3), e_{n-1} in (11))** (d05): e_ρ is shared with the Table 3 row in d07 (P=max(e_ρ,0)+64+4 bitlen(n)), so it cannot be renamed from this chunk alone. The finding's suggested fix does not ask for an e rename. I left it unchanged.
- **cross_doc-7 (Bruns bounds L_k, U_k; L_± in (31); 'route L'; T and χ before §4.4)** (d05): Here I removed the clash by renaming the decimal bounds to ℓ,h. L_k/U_k (Bruns) now share the letter L only with other lower/upper bounds. L_±, route L and the T/χ forward reference are in d06, d07/d08 and d04 (d04 has already added 'of Section 4.4').
- **rounding-6 (g_0 = 1 outside b_i^2 = f_i/g_i)** (d05): The verifier rejects this part: the sentence already states 'and g_0 = 1' explicitly, which is exactly the convention needed for the j=0 factor. The D_t clash is fixed (ζ).
- **rounding-4 (§4.4 / v5 parts)** (d05): The §4.4 statement is in d04 and has already been applied there with the same example. The v5 §5.3/§5.10 parts belong to v-chunks. Only the pointer in §5.5 was added here.
- **candidates-5 (eq. (20) and Table 3 retry row)** (d05): (20) is in d04, which has already added 'T is the precision of the current pass'. The Table 3 'Node retries' row is in d07. Only Algorithm 2 step 4 is in this chunk.
- **residual-2 (Table 3 rows, summary B field)** (d05): The Table 3 rows are in d07. The full B rule for weight-driven raises is already in d06 §6.5. This chunk only points to it.
- **rounding-2 (v5 §5.6, designed p.3 §2.1, Table 3, §7.3)** (d05): Located in other chunks (v05, d02, d07, d09).
- **cross_doc-2** (d06): Located in §7 (p.16 'evidence release v1.0.1'), §9.4, §12 and ref [7], all outside d06 (d07/d09/d10). Nothing in §6 names a tag. d10 already moved ref [7] to v1.0.2.
- **gap-citations-v1** (d06): Same as cross_doc-2: §7, §12 and [7] are in d07/d10, not in this chunk.
- **gap-docs-2** (d06): Same as cross_doc-2: §7, §12 and [7] are in other chunks.
- **rounding-4** (d06): Located in §4.4 (allowance chi) and §5.5/Algorithm 2 (d04/d05). §6 has no statement about node retries near beta=-1. d04 already adds the b_1 exclusion and the beta=-1+10^-300 DIGITS_NOT_CERTIFIED example.
- **candidates-5** (d06): Located in §4.3 eq.(20), Algorithm 2 and the Table 3 'Node retries' row (d04/d05/d07). Algorithm 4 in this chunk uses max(T,B) only as the initial selected-candidate precision, which matches main.cpp:1294-1297 at the first pass. The weight-driven B is covered by the residual-2 edit.
- **candidates-6** (d06): The finding concerns the Table 3 'Interval counts' row, which is in d07. The §6.3 prose here already gives the schedule, and its failure sentence is corrected under gap-faultpaths-4.
- **weight_rounding-3** (d06): Designed part refuted by the verifier: §2.3 (d02) already documents midpoint printing for undecided enclosed weights and the five-entry stderr cap, and §6.5's 'distinguished in the weight lines' is accurate (undecided vs value+radius). The remaining issue concerns v5 only.
- **cross_doc-7** (d06): Partially applied: only the g_pm clash between Prop 6.2 and Lemma 6.4 is in this chunk (fixed by renaming the gap half-widths to delta_pm). The other overloads (b_i^2=f_i/g_i, D_t, D=diag, e_i, N_i, the decimal bounds L, and T/chi before §4.4) are in d02-d05. L_pm in (31) and f_pm/g_pm in Prop 6.2 a
- **empirical-7** (d06): Partially applied: the §6.4 sentence now states the inf/weights=0 case. The Table 5 '–' entries (optionally printing 'inf') are in the d09 Table 5 chunk and are left to that chunk.
- **normalization-4** (d06): Partially applied: the §6.1 sentence now says 'With -w'. The Table 1 row 'normalization-range refusal' under mode 'any' (d02) and the Table 2 caption (d07) are in other chunks.
- **product_weights-3** (d06): Partially applied: the citation [22, Eq. (18.9.17)] was added. The display was not numbered, because a new numbered equation would renumber (30)-(35) (rule 3).
- **gap-recheck-8** (d06): Partially applied: the §6.5 prose is corrected. The Table 3 rows 'Product weights' and 'Selected enclosure' are in d07.
- **residual-2** (d06): Partially applied: §6.5 now states B for weight-driven recertifications. The Table 3 rows 'Residual certificate', 'Selected weight' and 'Node retries' (d07), §4.4 (d05) and the v5 part are outside this chunk.
- **cross_doc-21, weight_rounding-2, empirical-7** (d07): The summary-field sentence ('If any weight has no enclosure, the summary is infinite') is in Section 6.4, chunk d06. Table 5's R_w column is in d08. Neither is in this chunk.
- **gap-citations-4, normalization-7** (d07): The Schneider/Lindemann sentence is in Section 6.4 (chunk d06).
- **weight_rounding-3** (d07): The verifier refuted the designed-draft part: Section 2.3 already documents midpoint printing for undecided enclosed weights and the five-name stderr cap. The remaining issue concerns v5 only.
- **empirical-6, evidence-9, evidence-11, evidence-14** (d07): These concern Sections 9.2 and 9.3 and Table 6 (chunk d08).
- **evidence-2 / cross_doc-2 / gap-citations-v1 / gap-docs-2: Section 12, Section 9.4 and reference [7]; route-S Table 8 rows** (d07): Located in chunks d08, d09 and d10. Only the Section 7 sentence of package 6.3 belongs to this chunk, and it was applied. Table 8 is not in this chunk.
- **empirical-2 / interface-1 / gap-faultpaths-2: Table 1 row and caption** (d07): Table 1 is in chunk d02, which has already split the exit-2 row. Only the Section 7.3 sentence was changed here.
- **candidates-5: eq.(20) and Alg. 2 step 4** (d07): Located in chunks d04 and d05. Only the Table 3 'Node retries' row was changed here.
- **gap-recheck-8 / weight_rounding-1: Section 6.5 prose, including the endpoint (L+-) sizing of the tier raise** (d07): Section 6.5 is in chunk d06. In Table 3 I described only the ladder mechanics and left out the endpoint-bound branch, which needs the L+- symbols defined in Section 6.
- **cross_doc-16: Tables 1, 5 and 7 and the SHA-256 line** (d07): Located in chunks d02, d08 and d09. Only Table 4 is in this chunk.
- **residual-2: the meaning of the summary B= field (maximum over nodes)** (d07): No draft defines the summary bits=/B= fields, so there is nothing to correct. The weight-driven recertification scales were added to Table 3.
- **evidence-2 / cross_doc-2: §12 tag and commit, reference [7], §7 'evidence release v1.0.1', §8.3 '139 verification-tool tests', Table 8 route-S rows** (d08): Located in other chunks (d07 §7/§8.3, d09 Table 8/§10, d10 §12/ref [7]). Only the §9.4 sentence is in d08, and it is applied.
- **empirical-7: §6.4 statement that max_weight_relradius is also infinite when indices are unproved** (d08): §6.4 is in chunk d06. In d08 only the Table 5 caption was clarified. The '--' cells were kept because the v1.0.2 formatter prints 'inf' as '--'.
- **cross_doc-16: Table 1, Table 4 and Table 7 justification; mixed font sizes of status names vs '(CE)'** (d08): These tables and the status-name text are in other chunks (d02/d03, d07, d09). Table 5 in d08 uses only abbreviations, so the mixed-size issue does not occur here.
- **comparisons-6: v5 §9.4 'The cause of the larger spreads was not identified'** (d08): v5 is a separate draft and chunk (v08). v5's timing evidence stays at its own tag v1.0.1 per the scope rules. Only the designed part was applied.
- **empirical-1 / gap-checker-1 / evidence-4 / evidence-11 / empirical-6: v5 wording ('correct-rounding decisions ... No check failed', 'three Windows-only skips', '393 moment sum rules')** (d08): These are v5 locations (chunk v08). They are not in this designed chunk.
- **comparisons-1 / cross_doc-1 / gap-headline-2 / gap-docs-1 (abstract part)** (d09): The abstract is in chunk d01; package section 5 belongs there. The current d01 working copy already carries the new comparison sentences.
- **evidence-2 / cross_doc-2 / gap-citations-v1 / gap-docs-2 (Section 7 and Section 9.4 tag mentions, reference [7])** (d09): Section 7 ('retained unchanged in the evidence release v1.0.1') is in d07 and Section 9.4 ('The Linux records are retained in the evidence release v1.0.1') is in d08. Reference [7] is in d10, which already reads v1.0.2 / 16e13b0 in the working copy.
- **gap-recheck-1 / gap-docs-1 / evidence-2 (repository-side alternative: rewording README.md 'Tables 5 and 8 (table5.tex, table6.tex)' and the tag message)** (d09): The repository is read-only. The article-side option (add the S rows, cite v1.0.2) was applied instead.
- **comparisons-7 (route-S specifics: extra Sturm count and weight-refinement rounds charged to A_i; unattributed in-worker time up to 1.07 s)** (d09): The verifier excluded the route-S points because designed had no S rows then. The general A_i definition now covers route S's interpreted code (package wording), and the 83-104 ms figure is stated only for L/G, where it was verified. No further route-S breakdown was added to keep the edit minimal.
- **comparisons-17 (reference [27] Storck 'Interval Computations no. 4 (1993)')** (d09): The bibliography is in chunk d10. Only the Table 7 placement part was applied here.
- **cross_doc-16 (Tables 1, 4, 5 and the SHA-256 line)** (d09): Those are in chunks d02, d03, d07 and d08. Only Table 7's ragged-right setting was applied here.
- **gap-headline-3 (title, abstract and v5 Table 1 qualification)** (d09): These are in d01/d02 and in v5 chunks. d01 already adds 'weights require normalization constants within 2^{+-2^{24}}'. Only the Section 11 parameter-level threshold was added here.
- **gap-headline-4 (v5 Section 10; optional new beta-near--1 native case)** (d09): The v5 part belongs to the v5 chunks. Adding a native test case would be a repository change, and the repository is read-only.
- **comparisons-17 (Table 7 placement before the Sec. 10 heading)** (d10): That part is in another chunk (Sec. 10, d09). Only the reference [27] part applies here.
- **gap-recheck-2 (note that v1.0.1's CITATION.cff says version 1.0.0)** (d10): This is a repository metadata point, not text in the article; the repository is read-only. Moving reference [7] to v1.0.2 removes the mismatch, since CITATION.cff at c999741/v1.0.2 says 1.0.2.
- **cross_doc-2 (LICENSE and unit-tests.log points)** (d10): The verifier's corrected statement says these do not apply to the designed draft, so there is nothing to change in the references.

### Open points reported at assembly

- Abstract length: the rendered abstract went from 203 to 259 words (+28%) and from 1533 to 1885 characters (+23%). That exceeds the ~+15% guideline. Most of the growth is the user-approved route-S package §5 sentence, which the package itself estimated at about +35 words; the gap-headline-3 weight-cap qualifier adds about 9 more. The editor already dropped the optional '161 times' clause. Further cuts need an author decision; candidates are the weight-cap qualifier or compressing 'at degrees 100 and 50 with d = 1000 and 10^4, respectively' to '(n,d) = (100,1000) and (50,10^4)'.
- Table 8 is a full-page float on p.28, after the §10.3 discussion on p.27 that cites it. LaTeX placed it there because it is too tall for p.26-27 with the 8 added route-S rows. This is acceptable, but the authors may want to reposition it manually at final layout.
- Local symbol reuse, not changed: ℓ,h are the bracket-search interval in §4.2 and the scaled decimal bounds in §5.4. e_i are the coefficient denominators in eq. (28), e_{n-1} is the unit vector in eq. (11), and e_ρ appears in §5.3 and Table 3. L(a) in the Table 3 caption sits alongside L_± (eq. 31) and L_k (Prop. 5.4). Each is defined at its use.
- The 'no other benchmark active/running' wording for the route-S session (§10.2, §10.3) is attested only by commit 6b0b19d and reproducibility/README.md, not by the JSON (package §2 provenance note). The authors must attest it or drop it.
- §12 last paragraph: the manuscript-source package's machine-readable Table 8 transcription must be regenerated to include the S panel and the new caption (package §6.3). This is not a text change.
- §11 gives the weight refusal for beta=0 as 'from about alpha = 1.7·10^7'. The exact threshold is about 1.68·10^7 (alpha = 1.6e7 succeeds, 1.7e7 is refused); 'about' covers the difference.
- An overfull hbox of 0.32 pt remains in §11 paragraph 2 (d09 lines 112-113). It is already in the baseline build (d09:101-102 there) and is visually negligible. The font-substitution warnings are also already in the baseline.
- Out of scope, left for the authors: overlap and cross-citation with the v5 manuscript and the description of reference [30]; the missing Supplement S1; repository visibility, DOI, license, declarations and the AI-use disclosure (the 'Use of AI-assisted tools' paragraph is unchanged).
- Nothing is committed. Working-tree edits are in designed/chunks/d01-d10.tex and designed/tests/d05,d07,d08,d09_test.tex. My assembly edits are in d01, d07 and d08 (two). Scratch build of the baseline, label-comparison script and page renders: C:/Users/rezoc/AppData/Local/Temp/claude/C--Users-rezoc--claude-spares-spare-4ft5JV/4e90926b-61b0-45db-a1ab-986fcc0bccec/scratchpad/agents/align/assemble-designed/ (base/, labels.py, r/ed-pNN.png and base-pNN.png).

## Exact text changes (word diff of the LaTeX source; `[-removed-]{+added+}`)

```diff
diff --git a/designed/chunks/d01.tex b/designed/chunks/d01.tex
index e1be600..cede25a 100644
--- a/designed/chunks/d01.tex
+++ b/designed/chunks/d01.tex
@@ -15,7 +15,7 @@ for Rational Parameters\par}

\begin{jrabstract}
\small
Certified Gauss--Jacobi nodes and weights provide reference values for numerical testing, tabulation and computer-assisted proofs. We present \JR, a C++ implementation for exact rational Jacobi parameters $\alpha, \beta > -1$. Numerical candidates are accepted through separate residual-inclusion, root-identification, weight-enclosure and decimal-rounding tests. Complete rules and selected node--weight pairs are [-supported.-]{+supported; weights require normalization constants with binary exponents within $\pm 2^{24}$.+} A successful run establishes the node index, correct rounding to $d$ decimal places for nodes and $d$ significant digits for weights, and an error radius about each printed value. Unsuccessful statuses distinguish unresolved inclusion indexing, decimal decisions and weight certification. An independently implemented Arb checker confirmed the claims of 40 native runs on Windows and Linux, including complete rules through degree $10^4$, a selected pair at degree $10^7$, and, in a separate run, $10^4$ digits. All runs produced their expected outcomes, including six unsuccessful-certification cases. A 105-pair sweep exercises every normalization branch. Comparisons separate whole-process measurements from baseline-adjusted and in-process [-timings:-]{+timings. Once process start-up is excluded,+} Arb's dedicated routine is faster for Legendre parameters, [-while-]{+and+} \JR\ is competitive with an author-written generic FLINT route for complete rules at the tested rational parameters. {+For one selected node and weight, \JR\ was 2.2--3.7 times faster than an author-written Python route on Arb at degrees $10^4$--$10^7$ with $d \le 100$, but slower once start-up is excluded at degrees 100 and 50 with $d = 1000$ and $10^4$, respectively.+} The contribution is a specified acceptance procedure, reusable verification tooling and measured operating regimes, rather than a new recurrence or a universally faster solver.
\end{jrabstract}

{\footnotesize\color{d01meta}\textbf{CCS Concepts:} Mathematics of computing: Mathematical software; Interval arithmetic; Mathematical software performance.\par}
@@ -30,7 +30,7 @@ For $\alpha, \beta > -1$, the $n$-point Gauss--Jacobi rule integrates polynomial

Certified quadrature has substantial precedents. Petras \cite{r24} gives guaranteed-precision Gauss--Legendre rules, Fousse \cite{r9} correctly rounded binary nodes and weights, and Johansson and Mezzarobba \cite{r20} rigorous arbitrary-precision routines in Arb \cite{r19,r29}. Storck \cite{r27} treats verified Gaussian rules, and Cadiot et al.\ \cite{r5} validate orthogonal-polynomial nodes and weights through eigenpairs. Generic certified results can also be assembled from exact polynomial root isolation, inclusion discs or verified eigenvalue methods \cite{r1,r21,r25}. Such components leave application code to specify parameter parsing, one requested index, weight normalization and decimal decisions.

\JR\ \cite{r7} supplies a dedicated command-line interface for this task with rational Jacobi parameters. Candidate generation and precision selection are separated from acceptance: a Newton approximation is converted into exact dyadic data, then tested by integer and outward-rounded arithmetic. A successful run certifies the requested printed values; [-otherwise-]{+a run that finishes without completing its proof prints+} an explicit status [-identifies-]{+identifying+} the remaining [-guarantee.-]{+guarantee, while invalid or out-of-range requests and handled output or allocation failures return exit code 2.+} The recurrence, residual bound, inertia counts, Bruns bounds and quadrature identities are classical. The contribution is their specified implementation and independently checked composition, not a new identity or a capability that cannot be constructed with other libraries.

\subsection{Contribution and evidence}\label{sec:1.1}

diff --git a/designed/chunks/d02.tex b/designed/chunks/d02.tex
index c147560..735269e 100644
--- a/designed/chunks/d02.tex
+++ b/designed/chunks/d02.tex
@@ -9,7 +9,7 @@ Write $w_0,\dots,w_{n-1}>0$ for the weights of the exact Gauss--Jacobi rule. The

\subsection{Exact inputs and decimal outputs}\label{sec:2.1}

Integer, fraction and finite-decimal parameter strings are parsed as reduced rational numbers without binary rounding: \texttt{0.1} means $1/10$ exactly. {+A sign may precede the numerator and the denominator of a fraction (\texttt{1/-2} means $-1/2$), and a decimal may omit its integer or fractional part (\texttt{.5}, \texttt{2.}).+} Exponent notation, {+blanks,+} zero denominators and parameters at most $-1$ are rejected. The defaults are $\alpha=0$ and $\beta=\alpha$. Equality is tested on the rationals, so \texttt{-a 0.5 -b 1/2} selects symmetric mode. Other options and supported ranges are collected in Table~\ref{tab:2}.

For $d\ge 1$, define
\begin{equation}\label{eq:2}
@@ -21,24 +21,24 @@ and, for $x>0$ with $e=\lfloor\log_{10}x\rfloor$,
\end{equation}
Thus nodes have $d$ decimal places and weights have $d$ significant digits, in both cases with halfway values rounded away from zero. Both maps are nondecreasing and $\mathcal{R}_d(-x)=-\mathcal{R}_d(x)$.

A node line has the form \texttt{root[k] = [-X-]{+X\ \+} radius <= r}; a weight line has the form \texttt{weight[k] = [-W-]{+W\ \+} radius <= r}, with $W$ in scientific notation. Radii are rounded upward and printed with three significant digits.

\begin{definition}[Certified line]\label{thm:2.1}
A node line is certified if $X=\mathcal{R}_d(\xi_k)$ and $|X-\xi_k|\le r$. A weight line is certified if $W=\mathcal{R}^{\mathrm{sig}}_d(w_k)$ and $|W-w_k|\le r$.
\end{definition}

A successful status with exit code 0 certifies every printed line. The summary \texttt{max\_radius} bounds the largest printed node radius; \texttt{max\_weight\_relradius} bounds every relative error $|W-w_k|/w_k$. It need not bound the separately upward-rounded displayed radius divided by $w_k$. The contract concerns the exact nodes and weights, not the quadrature error for a supplied integrand. Nodes close to zero can have fewer than $d$ significant digits. Exact node ties are handled within an integer-size [-limit;-]{+limit (Section~\ref{sec:5.4});+} weights have no separate exact-tie resolver.

\subsection{Example and symmetry}\label{sec:2.2}

The run \texttt{JacobiRoots -n 2 -a 7/10 -b -1/2 -d 1 -w} prints
\begin{codeblock}
root[0] = 0.3  radius <= 5.01e-02
weight[0] = 9e-01  radius <= 3.51e-02
root[1] = -0.8  radius <= 2.15e-02
weight[1] = 2e+00  radius <= 4.94e-01
\end{codeblock}
{+and then a summary line ending+} with {+the+} status \texttt{COMPLETE\_ENCLOSURE}. Here $q_2(x)=x^2+4x/7-23/112$, so $\xi_0=1/4$ and $\xi_1=-23/28$. The weights are $w_0=(17/66)\mu_0\approx 0.86497$ and $w_1=(49/66)\mu_0\approx 2.4932$. The exact tie $1/4$ rounds to $0.3$ at one decimal place; even an arbitrarily narrow internal enclosure needs a displayed-value radius at least $0.05$.

For $\alpha=\beta$, parity gives $\xi_{n-1-k}=-\xi_k$ and $w_{n-1-k}=w_k$. Only the $m=\lfloor n/2\rfloor$ positive nodes are computed and printed. For odd $n$, the central node $\xi_m=0$ and its weight are additionally printed in complete-rule mode with \texttt{-w}; the central node has radius zero. In symmetric selected-node mode only $0\le k<m$ is selectable. Reflection supplies the negative-node lines with the same radii, since $\mathcal{R}_d$ is odd. For unequal parameters all nodes are printed and any $0\le k<n$ is selectable.

@@ -47,7 +47,7 @@ For $\alpha=\beta$, parity gives $\xi_{n-1-k}=-\xi_k$ and $w_{n-1-k}=w_k$. Only
\arrayrulecolor{jrbar}%
\renewcommand{\arraystretch}{1.15}%
\rowcolors{2}{jrrow}{white}%
\begin{tabular}{@{}l l [-p{7.3cm}-]{+>{\raggedright\arraybackslash}p{7.3cm}+} r@{}}
\toprule
\rowcolor{jrhead}Status & Mode & Established property & Exit\\
\midrule
@@ -59,7 +59,8 @@ For $\alpha=\beta$, parity gives $\xi_{n-1-k}=-\xi_k$ and $w_{n-1-k}=w_k$. Only
\texttt{NOT\_CERTIFIED} (NC) & all & Every printed node interval contains some zero, but completeness, indices and rounding are not established; no weights. & 1\\
\texttt{STURM\_FAILED} (SF) & selected & Counts do not prove the index; the interval contains some zero; no rounding or weight claim. & 1\\
\texttt{BRUNS\_AND\_STURM\_FAILED} (BSF) & selected & Neither Legendre route proves the index; the same weaker inclusion claim. & 1\\
{+Any of the above & any & Output error after the computation (\texttt{-o} file or standard output); the printed status still applies to the lines produced. & 2\\+}
No status & any & Invalid input, unavailable output file, normalization-range [-refusal, memory exhaustion-]{+refusal with \texttt{-w},+} or [-output error.-]{+memory exhaustion.+} & 2\\
\bottomrule
\end{tabular}
\end{table}
@@ -68,6 +69,6 @@ No status & any & Invalid input, unavailable output file, normalization-range re

Table~\ref{tab:1} specifies the eight statuses. Unproved completeness or index takes precedence over undecided node digits, which takes precedence over undecided weights. A failed test triggers bounded precision increases unless \texttt{-B} fixes the residual scale. The independent interval counts can still increase their own precision with \texttt{-B}.

Under the partial statuses, a node with undecided digits is printed as $\mathcal{R}_d(c)$, where $c$ is its certificate center; an undecided weight with an enclosure is printed as the rounded enclosure midpoint. A weight without an enclosure is printed as \texttt{undecided}. Standard error names the first five undecided entries of each kind and counts the rest. No weights are computed if indices are unproved. The optional \texttt{-o} file is written only after a successful run; [-its-]{+if writing it fails, the exit code is 2, a new file is removed and an existing one can be left incomplete. Its+} five additional digits have error radii but no separate correct-rounding claim.

The proofs below establish the mathematical implications of the acceptance tests. Their realization depends on correct parsing, integer and interval operations, output logic, GMP, MPFR, the compiler and hardware. The program is not formally verified and exports no serialized residual\slash gap witness. Independent output checks complement, but do not replace, these mathematical and implementation obligations.
diff --git a/designed/chunks/d03.tex b/designed/chunks/d03.tex
index da04be5..5324749 100644
--- a/designed/chunks/d03.tex
+++ b/designed/chunks/d03.tex
@@ -48,9 +48,9 @@ Let $y_0(x)=1$, $y_{-1}(x)=0$, and form $y(x)\in\mathbb{R}^n$ by
\end{equation}
Then $y_i(x)=q_i(x)/(b_1\cdots b_i)$ and
\begin{equation}\label{eq:11}
  (J_n-xI)y(x)=-\frac{q_n(x)}{b_1\cdots [-b_{n-1}}e_{n-1}.-]{+b_{n-1}}e_{n-1},+}
\end{equation}
{+where $e_{n-1}$ is the last column of the $n\times n$ identity matrix, with components indexed from zero as in $y(x)$.+} Consequently $y(\xi_k)$ is an eigenvector with first component one. A dyadic approximation to this vector will be used in the residual certificate.

\subsection{Rescaled evaluation for Newton iteration}\label{sec:3.3}

diff --git a/designed/chunks/d04.tex b/designed/chunks/d04.tex
index f970869..832d5c2 100644
--- a/designed/chunks/d04.tex
+++ b/designed/chunks/d04.tex
@@ -39,9 +39,10 @@ approximate counts, not the directed counts used later; their reliability cannot

For index $k$, the search updates an interval $[\ell,h]$ using $\widetilde{N}(\ell)>k\ge\widetilde{N}(h)$. During the first 100
iterations it takes an interior Newton point when available and otherwise bisects; thereafter it bisects.
With $\mathrm{tol}=10^{-13}H$, a[-sufficiently small-] correction {+of magnitude at most $\mathrm{tol}/4$ in those iterations whose Newton point $t$+}
{+lies in $[\ell,h]$+} prompts extra counts at [-$t\pm\mathrm{tol}$ around its Newton-]
[-point.-]{+$t\pm\mathrm{tol}$.+}
The point is returned if the updated interval lies inside these limits. Otherwise the search
continues, ending at its midpoint when its length is [-below-]{+at most+} $2\mathrm{tol}$ or after 300 iterations.

The first trial point is the cosine estimate
\begin{equation}\label{eq:19}
@@ -56,14 +57,16 @@ Selected-weight mode also searches neighboring indices to propose a gap.

\subsection{MPFR refinement and special starts}\label{sec:4.3}

The search result is mapped back in MPFR at $W_0=64+\chi$ [-bits.-]{+bits, with the allowance $\chi$ and the target $T$ of+}
{+Section~\ref{sec:4.4}.+} The recurrence~\eqref{eq:12} and its derivative
use coefficients rounded to nearest once per pass, with one Newton correction at each doubled
precision below the target $T$, then at most 40 corrections at $T$. An applied correction $\Delta$ ends the
iteration if it is zero, if
\begin{equation}\label{eq:20}
|\Delta|<2^{-(\lfloor T/2\rfloor+\operatorname{bitlen}(n)+4)},\qquad \operatorname{bitlen}(n)=\lfloor\log_2 n\rfloor+1,
\end{equation}
or if successive correction exponents cease to decrease by at least two. {+Here $T$ is the precision of the current+}
{+pass; later recomputations at raised precision apply the same rule with that precision.+} This is a termination heuristic
motivated by local quadratic convergence, not a root-error bound; a cluster can increase the local
constant substantially.

@@ -87,18 +90,32 @@ precision before certification.

For unequal parameters the allowance $\chi$ compensates for resolving a cluster around the shift
$a_0$ relative to its spread. It is based on $\log_2(|a_0|/2^{\kappa})$, with an additional allowance when small
off-diagonal entries {+$b_k$, $k\ge2$,+} make the certificate-vector recurrence demanding. The shift may be near an
endpoint or near zero; large parameters do not imply an endpoint cluster. The schedule does
not explicitly track an arbitrarily small total spectral width, which accounts for the natural failure
analyzed in Remark~\ref{thm:5.2}.

{+The release computes $\kappa$ and $\chi$ from bit lengths. For a quotient+}
{+$x=p/q\ne0$ as formed by the program (unreduced, $q>0$), let $\nu(x)=\operatorname{bitlen}|p|-\operatorname{bitlen}(q)$, so that+}
{+$2^{\nu(x)-1}<|x|<2^{\nu(x)+1}$. Then $\kappa$ is the largest of the integers $\nu(a_i-a_0)+1$ (for $a_i\ne a_0$) and+}
{+$\operatorname{trunc}((\nu(b_i^2)+2)/2)$, $1\le i\le n-1$, where $\operatorname{trunc}$ rounds toward zero, and+}
{+\[+}
{+\chi=\max\bigl\{0,\ \nu(a_0)+1-\kappa,\ \kappa-\operatorname{trunc}((\nu_{\min}-1)/2)-7-\operatorname{bitlen}(n)\bigr\},\qquad+}
{+\nu_{\min}=\min_{2\le k\le n-1}\nu(b_k^2),+}
{+\]+}
{+where the last term is present only for $n\ge3$; $\chi=0$ for equal parameters. The off-diagonal term omits $b_1$ and+}
{+is absent for equal parameters, although $b_2^2$ is also small when $\alpha=\beta$ is near $-1$. Such inputs can depend on the node retries of+}
{+Section~\ref{sec:5.5} and may end with undecided digits: for $n=10$, $\alpha=\beta=-1+10^{-21}$ at $d=20$ needs one+}
{+retry, and $\alpha=0$, $\beta=-1+10^{-300}$ at $d=200$ ends \texttt{DIGITS\_NOT\_CERTIFIED} after all three.+}
Table~\ref{tab:3} [-records-]{+summarizes+} the[-precise-] schedule used by the release.

\begin{algo}{candidate generation}\label{alg:1}
\begin{enumerate}
\item Parse the parameters exactly and form the rational coefficients \eqref{eq:6}--\eqref{eq:8}; choose the requested
indices. {+Except for a Chebyshev pair, form the scaled matrix and search interval. Determine $\chi$ ($\chi=0$ for+}
{+equal parameters) and $T$.+}
\item For a Chebyshev pair, evaluate its closed form at $T$ bits and take one Newton step.
\item Otherwise[-form the scaled matrix and search interval; determine $\chi$ and $T$;-] run the bracket search independently for every requested index.
\item Map the search results to MPFR, double the working precision to $T$, and refine until \eqref{eq:20} or
another stated stopping condition applies.
\item Pass the candidates, without an accuracy or index guarantee, to Algorithm~\ref{alg:2}.
diff --git a/designed/chunks/d05.tex b/designed/chunks/d05.tex
index b50416b..5388ecd 100644
--- a/designed/chunks/d05.tex
+++ b/designed/chunks/d05.tex
@@ -74,7 +74,7 @@ Let $I_j=[c_j-\rho_j,c_j+\rho_j]$ be residual enclosures.
\end{proposition}

\begin{proof}
In the first case the $n$ ordered disjoint intervals contain $n$ distinct eigenvalues of the $n\times n$ matrix. They exhaust its spectrum in decreasing order, proving every index and uniqueness. In the symmetric case, [-$DJ_nD=-J_n$-]{+$\Sigma J_n\Sigma=-J_n$+} for [-$D=\operatorname{diag}((-1)^i)$,-]{+$\Sigma=\operatorname{diag}((-1)^i)$,+} so the spectrum is symmetric and contains zero for odd $n$. The positive intervals, their reflections, and the central point when needed are $n$ disjoint ordered sets each containing an eigenvalue. Apply the same counting argument.
\end{proof}

The code tests these inequalities on exact rationals. Both members of an overlapping pair, and every required positive enclosure not above zero, are marked for recomputation. A complete rule needs no pivot counts for its indices: the degree and disjointness establish them.
@@ -105,21 +105,21 @@ If $L_k<c-\rho$ and $c+\rho<U_k$, the residual enclosure isolates $\xi_k$.
The counts in (1) leave exactly $\xi_k$ in $(t_{\mathrm{lo}},t_{\mathrm{hi}}]$. The residual enclosure lies inside and contains a zero, which must be $\xi_k$. At an extreme index the one remaining count and residual inclusion suffice. For (2), Bruns' inequality places the $k$th Legendre zero in the corresponding open cosine bracket \cite[Theorem 6.21.2]{r28}. These $n$ brackets are pairwise disjoint. The residual enclosure lies inside the bracket for $k$, proving the assertion.
\end{proof}

The order of attempts is Bruns bounds for Legendre parameters, then the selected-weight gap counts when requested, then ordinary index counts at $c\pm2\rho$. [-Undetermined-]{+If either+} ordinary [-counts-]{+count is undetermined, both+} are retried once at $c\pm3\rho$ with twice the precision; {+otherwise+} decided counts with the wrong indices fail immediately. {+Counts still undetermined after the retry also fail.+} Success is reported as \texttt{ISOLATED\_BY\_BRUNS} or \texttt{ISOLATED\_BY\_STURM}. Symmetric selected-node counts use the full matrix $J_n$.

\subsection{Correct rounding and exact node ties}\label{sec:5.4}

Let
\[
[-L=10^d\mathcal{R}_d(c-\rho),\qquad U=10^d\mathcal{R}_d(c+\rho),-]{+\ell=10^d\mathcal{R}_d(c-\rho),\qquad h=10^d\mathcal{R}_d(c+\rho),+}
\]
computed exactly from the rational endpoints.

\begin{proposition}[Decimal decision]\label{thm:5.5}
Suppose the enclosure contains $\xi_k$ and no other zero.
\begin{enumerate}
\item If [-$L=U$,-]{+$\ell=h$,+} then [-$\mathcal{R}_d(\xi_k)=10^{-d}L$.-]{+$\mathcal{R}_d(\xi_k)=10^{-d}\ell$.+}
\item If [-$U=L+1$,-]{+$h=\ell+1$,+} put [-$t=(2L+1)/(2\cdot10^d)$.-]{+$t=(2\ell+1)/(2\cdot10^d)$.+} Then $t$ belongs to the enclosure and the rounded value is [-$10^{-d}(L+1)$-]{+$10^{-d}(\ell+1)$+} if $N(t)>k$, or if $q_n(t)=0$ and [-$L\ge0$;-]{+$\ell\ge0$;+} otherwise it is [-$10^{-d}L$.-]{+$10^{-d}\ell$.+}
\end{enumerate}
\end{proposition}

@@ -127,15 +127,15 @@ Suppose the enclosure contains $\xi_k$ and no other zero.
The first statement follows from monotonicity. In the second, $t$ is the only rounding boundary between the endpoint images. If $N(t)>k$, then $\xi_k>t$; otherwise $\xi_k\le t$. Equality is equivalent to $q_n(t)=0$ because the enclosure contains only this zero. Since $t\ne0$, its sign determines the half-away-from-zero decision.
\end{proof}

A radius below $10^{-d}$ does not decide a value close to a midpoint. The program first attempts directed counts at $t$ with precisions $P,2P,4P,8P$. If these remain undetermined, it can use an integer sequence. Write [-$t=u/D_t$,-]{+$t=u/\zeta$ in lowest terms,+} $a_i=\widetilde{a}_i/e_i$, and $b_i^2=f_i/g_i$ with positive denominators and $g_0=1$. Then
\begin{equation}\label{eq:28}
\begin{aligned}
[-N_0&=1,\qquad N_1=ue_0-\widetilde{a}_0D_t,\\-]
[-N_i&=(ue_{i-1}-\widetilde{a}_{i-1}D_t)g_{i-1}N_{i-1}\\-]
[-&\qquad-f_{i-1}D_t^2e_{i-1}e_{i-2}g_{i-2}N_{i-2},\qquad-]{+Y_0&=1,\qquad Y_1=ue_0-\widetilde{a}_0\zeta,\\+}
{+Y_i&=(ue_{i-1}-\widetilde{a}_{i-1}\zeta)g_{i-1}Y_{i-1}\\+}
{+&\qquad-f_{i-1}\zeta^2e_{i-1}e_{i-2}g_{i-2}Y_{i-2},\qquad+} 2\le i\le n.
\end{aligned}
\end{equation}
Induction gives [-$N_i=q_i(t)\prod_{j=0}^{i-1}D_te_jg_j$,-]{+$Y_i=q_i(t)\prod_{j=0}^{i-1}\zeta e_jg_j$,+} a positive multiple of $q_i(t)$. Sign changes, skipping exact zeros, therefore give $N(t)$; a zero intermediate value has neighbors of opposite signs, and strict interlacing deals with a zero final value. In particular, [-$N_n=0$-]{+$Y_n=0$+} decides an exact tie. The integer calculation is used only when its estimated [-size-]{+size, $n$ times a per-step bound formed from the bit lengths of $u$, $\zeta$, $n$ and the parameter integers $\widehat{\alpha},\widehat{\beta},Q$,+} is within $2^{24}$ bits; otherwise the rounding remains undecided. {+For Legendre parameters and a midpoint near $1/2$, this admits $n\le15694$ at $d=100$ and $n\le1673$ at $d=1000$.+} If [-$U\ge L+2$,-]{+$h\ge\ell+2$,+} the enclosure must shrink before this single-boundary test applies.

\subsection{Printed radii and retries}\label{sec:5.5}

@@ -146,9 +146,9 @@ The printed node is $X=\mathcal{R}_d(\xi_k)$ when decided and $X=\mathcal{R}_d(c
\item For every requested candidate, construct $c,v$ and the rational residual radius by \eqref{eq:22}--\eqref{eq:26}.
\item Establish completeness by Proposition~\ref{thm:5.3}, or a selected index by Proposition~\ref{thm:5.4}, including the gap-count route when weights are requested.
\item Test decimal rounding by Proposition~\ref{thm:5.5}; resolve one crossed midpoint by directed counts and, within the size limit, \eqref{eq:28}.
\item Mark failed indices, overlapping or nonpositive enclosures, and undecided node digits. Unless \texttt{-B} is fixed, make at most three retries, [-adding-]{+raising the working precision by+} 64, 128 and 256 [-bits-]{+bits,+} to [-$T$,-]{+$T+64$, $T+192$ and $T+448$,+} setting [-$B=T+64$,-]{+$B$ to that precision plus 64,+} refining marked candidates, and retesting the set.
\item Return the status and the printed-value radii. Weight-driven refinement additionally repeats these acceptance [-tests.-]{+tests, with the certificate scales of Section~\ref{sec:6.5}.+}
\end{enumerate}
\end{algo}

A retry continues Newton iteration from its existing candidate and does not repeat the binary64 bracket search. A candidate converging to the wrong neighbor may therefore remain unsuccessful; increased precision is not an unconditional recovery mechanism. {+Parameters extremely close to $-1$ can also exhaust the three retries (Section~\ref{sec:4.4}).+}
diff --git a/designed/chunks/d06.tex b/designed/chunks/d06.tex
index aef5e0c..624a102 100644
--- a/designed/chunks/d06.tex
+++ b/designed/chunks/d06.tex
@@ -32,7 +32,7 @@ The closed-form factor is exact and all factors are positive; directed multiplic

The normalization is computed before candidate generation and before the program's internal timers. Its precision includes a cancellation allowance based on the magnitudes of the terms in~\eqref{eq:29}; individual terms are evaluated with comparable absolute error targets (Table~\ref{tab:3}). This setup can dominate high-precision runs.

To limit the size of conversions to exact rationals, the program imposes binary-exponent caps $\pm 2^{24}$ on the normalization and weight [-endpoints. A-]{+endpoints, in MPFR's convention $x=m2^e$ with $1/2\le|m|<1$; thus $2^{-2^{24}-1}\le|x|<2^{2^{24}}$. With \texttt{-w}, a+} normalization or complete-rule product constant outside this range refuses the request before any node is computed, with exit code [-2.-]{+2; without \texttt{-w} these constants are not formed.+} A later out-of-range weight has no enclosure and is reported accordingly. These are implementation limits, not claims of mathematical divergence.

\subsection{Complete rules: product enclosures}\label{sec:6.2}

@@ -40,7 +40,7 @@ The Christoffel--Darboux formula gives \cite{r11,r22,r28}
\[
  w_k=\frac{h_{n-1}}{q_{n-1}(\xi_k)q_n'(\xi_k)},\qquad h_{n-1}=\mu_0\prod_{i=1}^{n-1}b_i^2.
\]
At a zero, the Jacobi derivative identity {+\cite[Eq.~(18.9.17)]{r22}+} implies
\[
  (1-\xi_k^2)q_n'(\xi_k)=(2n+s+1)b_n^2q_{n-1}(\xi_k).
\]
@@ -92,7 +92,7 @@ Differences of dyadic centers and the quantities $1\mp c_k$ are formed exactly b

The certificate supplies $c,v,\rho,S_v$ with $v_0=1$. Therefore $\eta=1/\|v\|_2\le 1$, and
\begin{equation}\label{eq:33}
  [-\eta^-:=\frac{2^B}{\isqrt(S_v)+1}<\eta\le\eta^+:=\frac{2^B}{\isqrt(S_v)}\le-]{+\eta^-:=\frac{S}{\isqrt(S_v)+1}<\eta\le\eta^+:=\frac{S}{\isqrt(S_v)}\le+} 1.
\end{equation}
The lower and upper bounds are rounded in their respective directions.

@@ -119,7 +119,7 @@ Thus $\sum_{j\neq k}\gamma_j^2\le\sigma^2$ and $|\gamma_k|\ge\sqrt{1-\sigma^2}$.
\[
  |\gamma_k(u_k)_0-\eta|=\left|\sum_{j\neq k}\gamma_j(u_j)_0\right|\le\sigma.
\]
It follows that $|(u_k)_0|\ge\eta^--\bar\sigma>0$ and $|(u_k)_0|\le(\eta^++\bar\sigma)/\sqrt{1-\bar\sigma^2}$. Squaring and multiplying by the enclosing interval for $\mu_0$ {+from Proposition~\ref{thm:6.1}+} in~\eqref{eq:14} proves~\eqref{eq:35}.
\end{proof}

The essential hypothesis is the residual quotient, not only eigenvalue localization. For example, localization with $c=\xi_k$ and a vector unrelated to $u_k$ would not control its first component. The implementation uses the residual radius from~\eqref{eq:26}. This is an explicit component consequence of a classical residual/gap eigenvector estimate \cite{r23}.
@@ -127,16 +127,16 @@ The essential hypothesis is the residual quotient, not only eigenvalue localizat
For a small weight, $\eta$ is small and the approximate relative half-width of~\eqref{eq:35} is $2\sigma/\eta$. A useful relative enclosure can therefore require substantially more working precision than the node's decimal output. The extra selected-mode Newton step at $\max(T,B)$ helps reduce that residual before testing the weight.

\begin{lemma}[Gap and index from counts]\label{thm:6.4}
Let $(c,v,\rho)$ be a residual [-certificate-]{+certificate, $\delta_+\ge\rho$+} and [-$g_+,g_->\rho$.-]{+$\delta_->\rho$.+} Suppose [-$N(c+g_+)=k$-]{+$N(c+\delta_+)=k$+} and [-$N(c-g_-)=k+1$,-]{+$N(c-\delta_-)=k+1$,+} omitting the upper side for $k=0$ and the lower side for $k=n-1$. Treat an omitted side as unbounded. Then the interval {+$(c-\delta_-,c+\delta_+]$+} contains only $\xi_k$, the residual enclosure contains $\xi_k$, and~\eqref{eq:34} holds with $\delta$ the minimum of the finite half-widths.
\end{lemma}

\begin{proof}
The counts put the preceding zeros above [-$c+g_+$-]{+$c+\delta_+$+} and the following zeros at or below [-$c-g_-$.-]{+$c-\delta_-$.+} All nontarget zeros are consequently at least $\delta$ from $c$. The residual enclosure lies inside this interval and contains an eigenvalue, which must be $\xi_k$.
\end{proof}

The release proposes half-widths from half the approximate neighbor distances, initially at least $64\rho$. A wrong count halves that side, up to four times; an undetermined count raises the precision, up to two doublings, and then causes another narrowing attempt. The search fails [-when-]{+after the fifth count round, so it never proves+} a [-side falls-]{+half-width+} below $4\rho$. A previously proved interval can be reused after refinement while it contains the new residual enclosure; the gap is then measured from the new center. The smallest positive symmetric node uses a lower proposal derived from its distance to zero, avoiding a structural pivot zero at $t=0$.

For Legendre parameters, the neighboring Bruns brackets supply a gap when the Bruns index test [-succeeds.-]{+succeeds: $\delta=\min\{c-\cos((2k+3)\pi/(2n+1)),\ \cos(2k\pi/(2n+1))-c\}$, with directed rounding and the second term only for $k\ge1$. No gap counts are then attempted.+} Otherwise the gap-count route precedes the ordinary index test. [-Ordinary index success without a proved gap-]{+The ordinary counts at $c\pm2\rho$ (or $c\pm3\rho$) fit Lemma~\ref{thm:6.4} only with $\delta=2\rho$ ($3\rho$). The release+} does not [-provide-]{+use that gap: with $\bar\sigma\ge1/3$ the endpoints of~\eqref{eq:35} differ by a factor of at least $4.5$, too wide to decide+} a {+significant digit. Ordinary index success therefore provides no+} selected-weight enclosure.

\begin{algo}{selected node and weight\label{alg:4}}
\begin{enumerate}
@@ -152,13 +152,13 @@ For Legendre parameters, the neighboring Bruns brackets supply a gap when the Br

For an exact positive rational $x$, the exponent in~\eqref{eq:3} is estimated from bit lengths and corrected by exact comparisons. The significand is computed by integer arithmetic; a carry renormalizes $(10^d,e)$ to $(10^{d-1},e+1)$. If both endpoints of a weight interval have the same normalized decimal representation, monotonicity proves correct rounding. Otherwise the displayed value is the rounded interval midpoint, with no rounding claim.

There is no exact weight-tie resolver. At a positive halfway value, a nondegenerate enclosure can decide the upward rounding only if its lower endpoint equals that value; otherwise the test remains undecided. For rational parameters with neither parameter integral, the weights cannot be rational midpoints: the eigenvector factor in~\eqref{eq:14} is algebraic, whereas the beta normalization is [-transcendental by-]{+transcendental. For $s\notin\mathbb{Z}$ this is+} Schneider's [-result, with the integer-sum case also following from-]{+result \cite{r26}; for $s\in\mathbb{Z}$,+} reflection [-\cite{r26}.-]{+\cite[Eq.~(5.5.3)]{r22} makes $\mu_0$ a rational multiple of $\pi/\sin(\pi\alpha)$, which is transcendental because $\pi$ is (Lindemann) and $\sin(\pi\alpha)$ is a nonzero algebraic number.+} The implementation does not use this observation as a substitute for its interval test.

For displayed weight $W$, the exact radius is
\[
  r_w=\max\{|W-w^-|,|w^+-W|\}.
\]
It is rounded upward for output. The summary reports an upward-rounded maximum of $r_w/w^-$, which bounds the relative error because $w_k\ge w^->0$. If any weight has no enclosure, the summary is infinite. {+It is also infinite, with \texttt{weights=0}, when completeness or the index is unproved and no weights are computed.+}

\subsection{Refinement and failure behavior}\label{sec:6.5}

@@ -166,6 +166,6 @@ Let $D=\lceil d\log_2 10\rceil$ and $\varepsilon_d=2^{-(D+8)}$. The initial prod
\[
  \theta_j=\sum_{i\neq j}\frac{1}{|c_j-c_i|}+\frac{2|c_j|}{1-c_j^2}
\]
and raises a node whose radius exceeds $\varepsilon_d/(4n\theta_j)$ by its measured [-deficit.-]{+deficit plus four bits, rounded up to a multiple of 64; a node whose enclosure reaches $\pm1$, or whose $\theta_j$ is infinite, is instead raised by its deficit against $\varepsilon_dL_\pm$ from~\eqref{eq:31}, also rounded up to a multiple of 64.+} This is not the exact logarithmic derivative of the squared product: its role is to choose work, while Proposition~\ref{thm:6.2} decides acceptance. For a selected weight with a proved gap, one preliminary precision raise uses the estimated deficit $\log_2(2\rho\|v\|_2/(\delta\varepsilon_d))$ plus 16 bits. Both modes then allow at most three ladder rounds [-adding-]{+$r=0,1,2$. For a selected weight they add+} 64, 128 and 256 {+bits cumulatively. For complete rules, round $r$ tightens the margin to $\varepsilon_d2^{-64\cdot2^r}$, raises each node whose first-order term in an undecided weight $w_k$, $2\rho_j/|c_k-c_j|$ or $2\rho_k\theta_k$, exceeds that margin divided by $2n$ by its measured deficit, rounded up to a multiple of 64 bits, and evaluates the products at $p_w+64\cdot2^r$+} bits. {+For such an endpoint node $k$, the ladder instead compares $\rho_k$ with the margin times $L_\pm$.+}

Every raised node is refined and [-recertified; completeness-]{+recertified: a complete-rule node with $B$ equal to its new precision plus 64, a selected node with $B=B'$, the raised precision, after any needed refinement at $B'-64$ bits and the extra correction at $B'$. Completeness+} or index and node rounding are re-established before the next weight pass. With fixed \texttt{-B}, these raises are disabled. A nonpositive product factor, missing gap, $\bar\sigma\ge\eta^-$, or range failure leaves no weight enclosure; a valid but wide interval leaves only its rounding undecided. These outcomes are distinguished in the weight lines under \texttt{WEIGHTS\_NOT\_CERTIFIED}, subject to the precedence in Table~\ref{tab:1}.
diff --git a/designed/chunks/d07.tex b/designed/chunks/d07.tex
index 1c62f74..ab9d723 100644
--- a/designed/chunks/d07.tex
+++ b/designed/chunks/d07.tex
@@ -1,7 +1,7 @@
% Chunk d07: Sections 7 "Implementation" and 8 "Verification" (original pages 16--20), Tables 2--4.
\section{Implementation}\label{sec:7}

The described implementation is the C++20 source at commit \texttt{5fb6e43}, retained unchanged in the evidence release [-\texttt{v1.0.1}-]{+\texttt{v1.0.2}+} \cite{r7}. It consists of one source file with GMP integer/rational arithmetic \cite{r17} and MPFR floating-point arithmetic with prescribed rounding \cite{r10}. It is a command-line tool rather than a library; its numerical interface is the printed output specified in Section~\ref{sec:2}.

\begin{table}[t]\small
\caption{Command-line options. Input-range violations return exit code 2.}\label{tab:2}
@@ -12,11 +12,11 @@ The described implementation is the C++20 source at commit \texttt{5fb6e43}, ret
\toprule
\rowcolor{jrhead}Option & Default & Meaning and supported range\\
\midrule
\texttt{-n} & 100 & Degree, $2\le [-n\le\lfloor\mathrm{LONG\_MAX}/4\rfloor$.\\-]{+n\le\lfloor\mathrm{LONG\_MAX}/4\rfloor$: $536\,870\,911$ with a 32-bit \texttt{long} (Windows), about $2.3\cdot 10^{18}$ with a 64-bit \texttt{long}.\\+}
\texttt{-a}, \texttt{-b} & $0$, $\alpha$ & Exact integer, fraction or finite-decimal text; $\alpha,\beta>-1$.\\
\texttt{-d} & 100 & Node decimal places and weight significant digits; $1\le d\le 10^8$.\\
\texttt{-k} & all & One index: $0\le k<n$, or $0\le k<\lfloor n/2\rfloor$ for equal parameters.\\
\texttt{-w} & off & Also compute Gaussian [-weights.\\-]{+weights; only then can the normalization-range refusal of Section~\ref{sec:6.1} occur.\\+}
\texttt{-B} & $T+64$ & Fixed residual scale $2^B$, $1\le B\le 4\cdot 10^8$; disables node and weight-driven retries.\\
\texttt{-q} & off & Suppress individual lines; print the summary.\\
\texttt{-o} & none & Additional output file with five extra digits and radii, written only for a certified run.\\
@@ -25,7 +25,7 @@ The described implementation is the C++20 source at commit \texttt{5fb6e43}, ret
\end{table}

\begin{table}[t]\small
\caption{Working precisions and bounded retries of the described release. $D=\lceil d\log_2 10\rceil$; $\chi$ is the cluster [-allowance-]{+allowance,+} and [-$\Lambda$-]{+$2^{\Lambda}$+} bounds [-logarithmic term-]{+the+} magnitudes {+of the log-gamma terms+} in the [-normalization.}\label{tab:3}-]{+normalization: $\Lambda=\max_a L(a)$ over $a\in\{\alpha+1,\beta+1,s+2,|s+1|\}$, omitting $|s+1|$ if it is zero, where the integer $L(a)$, obtained from bit lengths, satisfies $|\log\Gamma(a)|<2^{L(a)}$ and $a<2^{L(a)}$.}\label{tab:3}+}
\arrayrulecolor{jrbar}%
\renewcommand{\arraystretch}{1.3}%
\rowcolors{2}{jrrow}{white}%
@@ -34,14 +34,15 @@ The described implementation is the C++20 source at commit \texttt{5fb6e43}, ret
\rowcolor{jrhead}Stage & Precision or limit\\
\midrule
Newton target & $T=\max(D+32,32+2\operatorname{bitlen}(n))+\chi$, plus $2\operatorname{bitlen}(n)$ for complete-rule weights.\\
{+Cluster allowance & $\chi=\max\{0,\nu(a_0)+1-\kappa,\kappa-\operatorname{trunc}((\nu_{\min}-1)/2)-7-\operatorname{bitlen}(n)\}$, the last term only for $n\ge3$ (Section~\ref{sec:4.4}); $\chi=0$ for equal parameters.\\+}
MPFR refinement & Start at $64+\chi$ bits; one step per doubling below $T$, at most 40 corrections at $T$. Chebyshev starts use one confirming step at $T$.\\
Residual certificate & $B=T+64$, unless fixed by \texttt{-B}. The vector recurrence uses candidate precision plus 64 bits.\\
Selected weight & Cache precision and extra correction at $\max(T,B)$ before certification.\\
Interval counts & $P=\max(e_\rho,0)+64+4\operatorname{bitlen}(n)$. Ordinary index: $c\pm 2\rho$, then $c\pm 3\rho$ at $2P$ if needed. Ties: $P,2P,4P,8P$, then[-size-limited-] exact [-arithmetic.\\-]{+integer counts if their estimated size is within $2^{24}$ bits. Selected-weight gap: half-widths at least $64\rho$, counts at $P,2P,4P$, a failing side halved at most four times and never below $4\rho$.\\+}
Node retries & Three {+cumulative+} increments, 64, 128 and 256 bits, for marked nodes; [-$B=T+64$.\\-]{+$B=T'+64$ at the raised precision $T'$.\\+}
Normalization & $p_\mu=D+8+448+\operatorname{bitlen}(n)+\Lambda+64$; each log-gamma term receives its own magnitude-adjusted precision.\\
Product weights & $p_w=D+8+2\operatorname{bitlen}(n)+32$, then a measured-deficit raise and up to three ladder [-rounds.\\-]{+rounds $r=0,1,2$ with margin $2^{-(D+8+64\cdot 2^r)}$ and products at $p_w+64\cdot 2^r$. Node raises are measured deficits (plus 4 bits in the first raise, except for endpoint nodes) rounded up to multiples of 64 bits; a node raised to precision $T'$ is recertified with $B=T'+64$.\\+}
Selected enclosure & $p_w+448$; a residual/gap deficit raise {+(deficit plus 16 bits)+} followed by {+cumulative+} 64-, 128- and 256-bit ladder [-rounds.\\-]{+raises of the node. A raise to $B'$ refines at $B'-64$ if needed, takes the extra correction at $B'$ and recertifies with $B=B'$.\\+}
\bottomrule
\end{tabular}
\end{table}
@@ -60,13 +61,13 @@ The principal Newton cache stores $n-1$ MPFR coefficients for equal parameters a

\subsection{Portability, determinism and limits}\label{sec:7.3}

The program is single-threaded and uses no randomness or timing-dependent decisions. Correctly rounded successful decimal outputs are platform-independent; candidates, radii and whether a finite retry schedule succeeds can depend on floating-point start [-generation. The-]{+generation and on the binary64 library functions used in precision choices. In the+} saved Windows/Linux experiments [-test this distinction directly.-]{+all recorded outputs, radii included, agreed apart from timers and line endings (Section~\ref{sec:9.4}), so they contain no instance of such a difference.+}

The common numerical code is C++20. A small platform layer handles Windows arguments and paths and POSIX equivalents. CMake 3.20 or later locates GMP and MPFR and registers the regression suite as one CTest target; Python 3.9 or later is required for that suite. A direct build is also possible:
\begin{codeblock}
g++ -O2 -std=c++20 -o JacobiRoots main.cpp -lmpfr -lgmp
\end{codeblock}
{+Such a build assumes, as the static release build ensures, that GMP and MPFR use the executable's C runtime; otherwise standard-output lines can be reordered and some output errors go undetected.+} The interface validates degree, digit count and optional scale before computation. Normalization and weight exponent caps and the exact-tie integer-size limit are [-explicit.-]{+explicit; Section~\ref{sec:5.4} states the reach of the latter for Legendre parameters.+} Invalid arguments, range refusals, output errors and handled allocation failures return exit code 2. {+With a 64-bit \texttt{long}, however, the degree bound exceeds the C++ library's vector size limit of about $1.15\cdot 10^{18}$; a larger degree that reaches the binary64 start arrays aborts through an uncaught \texttt{std::length\_error}.+} A successful mathematical status applies only to the lines actually produced; an output error can occur afterward. {+Such a late error leaves the printed status unchanged but sets exit code 2.+}

\section{Verification}\label{sec:8}

@@ -81,7 +82,7 @@ CTest registers one regression target containing 91 Python \texttt{unittest} cas
\arrayrulecolor{jrbar}%
\renewcommand{\arraystretch}{1.3}%
\rowcolors{2}{jrrow}{white}%
[-\begin{tabular}{@{}p{74pt}p{171pt}p{182pt}@{}}-]{+\begin{tabular}{@{}>{\raggedright\arraybackslash}p{74pt}>{\raggedright\arraybackslash}p{171pt}>{\raggedright\arraybackslash}p{182pt}@{}}+}
\toprule
\rowcolor{jrhead}Component & \JR & Arb reference checker\\
\midrule
@@ -99,11 +100,11 @@ The separate verifier expands
\[
  P_n^{(\alpha,\beta)}(x)=2^{-n}\sum_{j=0}^{n}\binom{n+\alpha}{j}\binom{n+\beta}{n-j}(x-1)^{n-j}(x+1)^j
\]
in exact rational arithmetic and forms the Euclidean Sturm chain of $P_n$ and $P_n'$. It does not use the program's recurrence coefficients. Its degree-2--8 grids include unequal parameters, reflections, extreme rational inputs and constructed decimal ties. The saved report records 248 executable runs, 708 node checks, 62 reflection checks, eight exact tie polynomials, and 112 weight runs with 336 weights. Of those weights, 168 are [-directly decided-]{+value-checked+} by the exact-normalization Szeg\H{o} [-route; other checks use-]{+route. For+} the [-available-]{+two pairs without a closed-form normalization, 140 complete-rule weights are checked only through+} normalized [-identities.-]{+moments, which are insensitive to a common scale, and 28 selected-node weights only for format and index; the log-gamma normalization is exercised by the Arb checker and the normalization sweep instead.+} No failure is recorded. This grid is small-order and contains no equal-parameter pair; symmetric coverage comes from the other layers.

\subsection{Independent Arb reference checker}\label{sec:8.2}

The checker \texttt{reproducibility/\allowbreak arb\_reference.py} uses python-flint and Arb \cite{r19,r29}. Table~\ref{tab:4} distinguishes its ingredients from the program. Decimal outputs and radii are parsed as exact rationals. For a successful status it proves the claimed node index, correct node rounding, node-radius containment, unnormalized weight containment, weight rounding, and the summary relative-error bound. It also validates the mode, index list, exit code and status. Partial and weak statuses are checked only against their stated guarantees, but a successful status may exempt no line. A claim is accepted only when proved; an undetermined check does not count as a pass. {+One gap remains: standard error names the first five undecided entries of each kind and only counts the rest, so for unnamed lines after the fifth the checker can require only that no more than that count be wrong, and a wrong claimed decimal among them could pass. In the saved evidence the one such tail under a partial status consists entirely of unclaimed weights.+}

Newton iteration locates a reference point but does not prove its index. The checker establishes counts at exact dyadic endpoints around that point. It propagates ratios of consecutive standard Jacobi polynomials in ball arithmetic rather than long value recurrences. If a ratio interval contains zero, a two-step update is used only after the combined ratio $P_{i+1}/P_{i-1}$ is proved strictly negative throughout its enclosure; otherwise the count remains undetermined. Thus it never divides by a ball containing zero or assigns an unsupported sign. A problematic count raises working precision by a factor of 1.5, within a finite limit. Exact polynomial evaluation for $n\le 2000$ resolves rational boundaries and node ties when applicable.

diff --git a/designed/chunks/d08.tex b/designed/chunks/d08.tex
index 50e5531..4dd189b 100644
--- a/designed/chunks/d08.tex
+++ b/designed/chunks/d08.tex
@@ -1,5 +1,5 @@
% Chunk d08: Section 9 "Experiments" (original pp. 20-23), Tables 5 and 6.
[-\providecommand{\deightab}[2]{\shortstack[l]{$#1$\\$#2$}}-]{+\providecommand{\deightab}[2]{$\vcenter{\baselineskip=10.5pt\lineskiplimit=0pt\vskip2.5pt\hbox{$#1$}\hbox{$#2$}\vskip2.5pt}$}+}
\providecommand{\deightgrp}[1]{\rowcolor{jrhead}\multicolumn{9}{@{}l}{\itshape #1}\\}

\section{Experiments}\label{sec:9}
@@ -10,19 +10,19 @@ The numerical results in this section are the recorded measurements of the pinne

The Windows executable was built in Release mode with MinGW-w64 GCC 15.2.0, optimization \texttt{\small -O3}, static GMP 6.3.0 and MPFR 4.2.2. It ran single-threaded on an Intel Core i9-11900K with 32~GiB under Windows 11 Pro. Its SHA-256 is
\begin{quote}
[-\footnotesize\texttt{8db53f0be6e29100ed0fa0cb80a5083eafba00d2619eebb13b59082ad1c59946.}-]{+\footnotesize\texttt{8db53f0be6e29100ed0fa0cb80a5083eafba00d2619eebb13b59082ad1c59946}.+}
\end{quote}
The reference checker used Python 3.14.0 and python-flint 0.9.0 with FLINT 3.6.0 and Arb.

Each workload ran as a fresh process. Time is elapsed wall-clock time seen by the parent, including normalization, and memory is the operating system's peak working set in MiB. Runs below 20 seconds were repeated three times and the median is reported. The six longer workloads were run four times; their reported values are minima, marked \dag, with the observed ranges stated below. This mixed summary convention is preserved from the recorded experiment, not interpreted as a uniform estimator of typical runtime. Native runs were not load-gated; comparison timings use the [-separate protocol in Section~\ref{sec:10}.-]{+load-gated protocols of Section~\ref{sec:10.2}.+}

\subsection{Native results and checks}\label{sec:9.2}

The 40 cases comprise 16 complete rules with weights, 16 selected node--weight pairs, two corresponding root-only inputs, five fixed-scale unsuccessful-status cases, and one natural failure without forced precision. They cover Legendre, Chebyshev, equal nonclassical and unequal rational parameters; decimal input; parameters near $-1$; a large positive parameter; tiny endpoint weights; exact rational examples; and both signs of an exact decimal node tie. {+The Windows matrix was recorded in two checked runs of the same executable, 36 cases and then four cases added later; the Linux reproduction in Section~\ref{sec:9.4} ran all 40 together.+}

All 40 runs produced the expected outcomes. The 34 intended successful runs gave CE 17 times, IS 16 times and IB once, all with exit code 0. The six other cases ended with the expected unsuccessful status and exit code 1. The independent reference checker examined 20,383 printed nodes and 19,368 printed unnormalized weights. Its totals were 20,369 index proofs, 39,726 rounding [-decisions,-]{+decisions (15 of them on weights of the DNC run, which carry no rounding claim; five of these were not correctly rounded),+} 39,751 radius containments, 87 moment inclusions, and 526 additional Arb Gauss--Legendre comparisons. No checked claim failed or remained undetermined. Four weak-status runs account for 14 node lines whose guarantee is only inclusion of some zero, not an indexed root. The largest checker-to-printed-error-bound ratios were 0.9999996 for nodes and 0.9999997 for weights.

The largest degree, $n=10^7$, was a selected pair at $d=20$. The $10^4$-digit request used $n=50$; it is not a $10^7$-degree, $10^4$-digit result. Complete rules reached $n=10^4$ at $d=20$, and $d=1000$ at $n=1000$. Of the 34 runs printing weights, {+which include the DNC and WNC runs but not the two root-only inputs,+} 25 exercised the general log-gamma normalization path, accounting for 16,837 of the 19,368 checked weights.

\begingroup\footnotesize
\captionsetup{font=small}%
@@ -31,7 +31,7 @@ The largest degree, $n=10^7$, was a selected pair at $d=20$. The $10^4$-digit re
\renewcommand{\arraystretch}{1.3}%
\rowcolors{2}{jrrow}{white}%
\begin{longtable}{@{}r l r l l r r r r@{}}
\caption{Native runs of the pinned executable. Parameters are stacked as $\alpha$, $\beta$. $r_x$ is the maximum printed node radius, $R_w$ the relative-weight-error {+bound; -- marks runs without printed weights, for which the NC, SF and BSF runs print an infinite+} bound. Time is whole-process seconds; \dag\ denotes the minimum of four long runs, otherwise the median of three. Memory is the peak working set. All 40 outcomes and their status-dependent claims were independently checked.}\label{tab:5}\\
\toprule
\rowcolor{jrhead}$n$ & $\alpha,\beta$ & $d$ & mode & status & $r_x$ & $R_w$ & s & MiB\\
\midrule
@@ -58,7 +58,7 @@ The largest degree, $n=10^7$, was a selected pair at $d=20$. The $10^4$-digit re
1000 & \deightab{-999/1000}{-999/1000} & 50 & all & CE & $5.00\cdot10^{-51}$ & $4.35\cdot10^{-50}$ & 1.06 & 5.7\\
500 & \deightab{50}{1/7} & 50 & all & CE & $5.00\cdot10^{-51}$ & $4.83\cdot10^{-50}$ & 0.714 & 5.8\\
200 & \deightab{0.7}{-0.5} & 60 & all & CE & $5.00\cdot10^{-61}$ & $3.94\cdot10^{-60}$ & 0.132 & 5.4\\
3000 & \deightab{1/3}{-1/4} & 100 & all & CE & $5.00\cdot10^{-101}$ & $4.91\cdot10^{-100}$ & [-$33^{\dagger}$-]{+$33.0^{\dagger}$+} & 9.3\\
$10^4$ & \deightab{1/3}{-1/4} & 20 & all & CE & $5.00\cdot10^{-21}$ & $4.87\cdot10^{-20}$ & $229^{\dagger}$ & 13.9\\
2 & \deightab{7/10}{-1/2} & 1 & all & CE & $5.01\cdot10^{-2}$ & $1.98\cdot10^{-1}$ & 0.0157 & 5.2\\
2 & \deightab{-1/2}{7/10} & 1 & all & CE & $5.01\cdot10^{-2}$ & $1.98\cdot10^{-1}$ & 0.0137 & 5.2\\
@@ -97,8 +97,8 @@ At $(\alpha,\beta)=(1/3,-1/4)$ and $d=100$, complete-rule elapsed time increased

Adding weights increased the $n=1000,d=100$ complete-rule time from 3.08 to 3.55 seconds. In the selected $n=10^6$ comparison, the difference between 5.09 and 5.13 seconds was within run-to-run variation. These paired observations are measurements, not parameter-uniform overhead estimates.

[-\begin{table}[t]\small-]{+\begin{table}[hb]\small+}
\caption{Normalization sweep. ``Verified'' counts parameter pairs whose in-range runs certified and passed checking; refusals are predicted exponent-range refusals, not failed [-checks.}\label{tab:6}-]{+checks. ``Moments'' counts complete-rule runs whose moment inclusions through degree 4 were verified.}\label{tab:6}+}
\arrayrulecolor{jrbar}%
\renewcommand{\arraystretch}{1.15}%
\setlength{\tabcolsep}{4pt}%
@@ -120,16 +120,16 @@ Total & 105 & 101 & 451 & 20 & 2017 & 393\\

Two workloads illustrate distinct costs. For $\alpha=1000,\beta=0,n=200000,k=0,d=20$, the weight is approximately $2.5993950460202056302\cdot10^{-4896}$. The residual/gap weight enclosure drove the working precision to 8,753 bits and used 49.3 seconds and 463~MiB. At $n=50,d=10^4$, by contrast, the internal timers accounted for only 0.07 seconds of 43.6 seconds; the high-precision normalization outside those timers dominated. At $n=100,d=5000$, the corresponding figures were 0.03 and 3.27 seconds.

The six long-run ranges, in table order, were 28.5--29.1, 33.0--38.9, 229--258, 54.3--71.5, 43.6--50.5, and 49.3--64.5 seconds. Repeats printed identical numerical output apart from timers. The causes of the larger timing spreads were not isolated. {+A load-gated rerun of six of these selected pairs for Table~\ref{tab:8} gave medians from 2\% above to 17\% below their Table~\ref{tab:5} values (Section~\ref{sec:10.3}). For the two rerun pairs among the long runs, all rerun times, 47.7--47.8 and 37.8--37.9 seconds, lay below the native minima, which suggests that machine load contributed to the native spreads.+}

\subsection{Failure outcomes and normalization sweep}\label{sec:9.3}

The five forced-scale failures used $B=70,115,1,2,1$ bits and returned DNC, WNC, NC, SF and BSF respectively. In the Legendre WNC case, all 25 printed weights had valid enclosures but four failed to decide the requested 30th digit. The natural near-zero cluster failed completeness for the reason in Remark~\ref{thm:5.2}. The checker validated the weaker claims actually associated with each status.

Normalization is one common factor per parameter pair. The sweep therefore varies parameters rather than relying only on increasing $n$: 36 pairs use closed forms and 69 exercise log-gamma. It includes large denominators, values close to integers and half-integers, both sides of the $2^{16}$ closed-form threshold, $s+1=0$ and $s+1<0$, parameters close to $-1$, arguments around the gamma minimum, noncanonical input strings and values around the exponent cap. [-Mostly-]{+All runs use+} $n\in\{3,8\}$ and [-$d\in\{30,100\}$ are sufficient-]{+$d\in\{30,100\}$, which suffices+} to test this common factor; selected-node runs cover both weight paths.

Of 105 distinct pairs, 101 yielded certified checked results. The 451 runs comprised 431 accepted runs, with 2,017 printed weights checked and {+1,965 moment inclusions through degree 4 in+} 393 complete-rule [-moment tests,-]{+runs,+} and 20 correctly refused runs from four out-of-range pairs. No failure was recorded. This checks the chain from exact parameters through normalization to printed unnormalized weights across the implemented branches, rather than merely canceling the common factor.

\subsection{Linux reproduction}\label{sec:9.4}

GitHub Actions run 37643705397 on tag \texttt{\small v1.0.0} repeated the correctness campaign on Ubuntu 24.04 with GCC 13.3.0, GMP 6.3.0, MPFR 4.2.1, Python 3.12.15 and python-flint 0.9.0. The recorded outcome includes the regression suite, exact verifier, verification-tool tests, all 40 native cases with full checks, and the sweep. The counts matched Windows; three[-Windows-specific-] tooling tests were [-skipped.-]{+skipped because they run the pinned executable from a default Windows path that the runner did not have.+} Apart from timers and line endings, the recorded standard output and standard error of the 40 native runs were identical. These shared-runner timings are not used for performance claims. The Linux records are retained in the evidence release \texttt{\small [-v1.0.1}.-]{+v1.0.2}.+}
diff --git a/designed/chunks/d09.tex b/designed/chunks/d09.tex
index f475ffb..550957e 100644
--- a/designed/chunks/d09.tex
+++ b/designed/chunks/d09.tex
@@ -4,14 +4,20 @@

\section{Comparison with existing software}\label{sec:10}

[-\begin{table}[t]-]{+The comparisons distinguish output guarantees from measured cost. Their purpose is to identify useful regimes for the described implementation, not to rank all available algorithms or establish a universal crossover.+}

{+\subsection{Capabilities and prior work}\label{sec:10.1}+}

{+Table~\ref{tab:7} separates accuracy established by analysis and tests from rigorous enclosures, and distinguishes a node interval from a proved index or a rounded decimal string. The fast floating-point methods have method-specific parameter ranges \cite{r3,r12,r13,r14,r18}. The validated eigenpair framework of Cadiot et al.\ \cite{r5} is formulated for Jacobi parameters greater than $-1$, although its displayed computations and companion code use more specialized cases. Its general theoretical domain must not be confused with the demonstrated examples or a dedicated selected-node decimal interface.+}

{+\begin{table}[htbp]+}
\caption{Scope and output guarantees of the principal alternatives. A certified enclosure, an identified zero and a correctly rounded decimal are distinct outputs.}\label{tab:7}
\arrayrulecolor{jrbar}%
\renewcommand{\arraystretch}{1.0}%
\setlength{\tabcolsep}{3pt}%
\small
\rowcolors{2}{jrrow}{white}%
[-\hspace*{-\tabcolsep}\begin{tabular}{p{4.27cm} p{5.15cm} p{5.98cm}}-]{+\hspace*{-\tabcolsep}\begin{tabular}{>{\raggedright\arraybackslash}p{4.27cm} >{\raggedright\arraybackslash}p{5.15cm} >{\raggedright\arraybackslash}p{5.98cm}}+}
\toprule
\rowcolor{jrhead}Method & Enclosures and parameter scope & Selected pair and decimal interface\\
\midrule
@@ -25,24 +31,18 @@ Cadiot et al.\ \cite{r5} & Validated eigenpairs and quadrature weights; general
\end{tabular}
\end{table}

[-The comparisons distinguish output guarantees from measured cost. Their purpose is to identify useful regimes for the described implementation, not to rank all available algorithms or establish a universal crossover.-]

[-\subsection{Capabilities and prior work}\label{sec:10.1}-]

[-Table~\ref{tab:7} separates accuracy established by analysis and tests from rigorous enclosures, and distinguishes a node interval from a proved index or a rounded decimal string. The fast floating-point methods have method-specific parameter ranges \cite{r3,r12,r13,r14,r18}. The validated eigenpair framework of Cadiot et al.\ \cite{r5} is formulated for Jacobi parameters greater than $-1$, although its displayed computations and companion code use more specialized cases. Its general theoretical domain must not be confused with the demonstrated examples or a dedicated selected-node decimal interface.-]

The individual ingredients of \JR\ are established methods. Its practical contribution is the combination of exact rational input, candidate generation, explicit acceptance conditions, selected weights, decimal-tie handling and status-aware verification within one executable. A generic user-written route can provide related certified outputs; the comparison includes such routes rather than treating their capabilities as unavailable.

\subsection{Measured routes and timing boundaries}\label{sec:10.2}

Route L calls Arb's Gauss--Legendre routine \cite{r20} through python-flint, starting at $\lceil d\log_2 10\rceil+30$ bits and increasing precision when the returned balls do not decide the requested rounding. Route G constructs the exact integer Jacobi polynomial, isolates all real roots with FLINT, and evaluates \eqref{eq:16} in ball arithmetic, raising precision until the nodes are disjoint and all node and weight roundings are decided. [-Both-]{+Route S, written by the authors in Python on python-flint with the machinery of the reference checker (Section~\ref{sec:8.2}), computes one selected node and its weight from scratch: Sturm counts in ball arithmetic bracket the zero, Newton steps with precision doubling refine it, Sturm counts at exact dyadic points prove its index, and \eqref{eq:16} with Arb's \texttt{\small lgamma} gives the weight; precision is raised when a rounding is undecided. All three+} routes produce the same numerical deliverable as \JR. In the completed L/G comparison records, the rounded strings agreed for 5,013 nodes and 5,013 weights, with every timed run checked against the corresponding untimed result. {+In the route-S records, the eight selected nodes and weights agreed in the same way.+}

The two timing boundaries are deliberately reported separately. The first compares a \emph{baseline-adjusted process time} for \JR\ with \emph{in-process delivery time} for the alternative. The former subtracts the median of \texttt{\small -n 2 -d 1 -w [--q},-]{+-q} measured in the same session,+} 12.6 [-milliseconds,-]{+milliseconds for routes L and G and 11.9 milliseconds for route S,+} from the full-process median. This baseline includes start-up, parsing and a small numerical computation; subtraction estimates rather than directly measures removal of process overhead. The alternative's in-process time includes {+its+} library calls over all precision attempts and {+its+} exact rounding [-decisions, but-]{+decisions---for route S also the interpreted Python code that issues those calls---but+} excludes Python start-up and [-import.-]{+imports, route G's loading and self-check of its FLINT interface, and process teardown; for routes L and G their whole-process time exceeded it by 83--104 milliseconds per case.+} Thus these columns are not identical computational kernels.

The second boundary compares whole fresh processes on both sides. Python start-up and import alone took 67.7 milliseconds in the [-reported environment.-]{+L/G session and 69.6 milliseconds in the route-S session.+} Where \JR's whole time is below twice [-the-]{+its session's+} trivial-run baseline, no baseline-adjusted ranking is made. Samples alternate between programs: five fresh processes per side, or three when a run takes at least ten seconds, reporting medians. [-Runs-]{+Routes L and G+} start {+each run+} after system-wide load falls below 15\%; [-this-]{+their recorded load during the runs was 0.0--81.2\%. The route-S session ran with no other benchmark active and gated each run at 10\%; its recorded load was 6.2--25.0\%. Both ranges include the measured process. Neither+} threshold [-does not control-]{+controls+} load during execution. All statements are restricted to the displayed parameter pairs, precisions and implementations.

\begin{table}[!htbp]
\caption{Completed comparisons from the source measurements. L: Arb Gauss--Legendre; G: author-written FLINT isolation plus Arb [-weights.-]{+weights; S: author-written selected-node route on Arb, measured in a separate session with a stricter load gate (Section~\ref{sec:10.2}).+} Parameters for G {+and S+} are indicated by panel. All times are seconds. $J_b$: baseline-adjusted \JR\ process [-time;-]{+time, using the trivial-run baseline of its session;+} $A_i$: alternative in-process delivery time; $J_p,A_p$: whole-process times. These boundaries are not identical kernels. ``s.d.'' denotes a start-up-dominated case without a baseline-adjusted ranking.}\label{tab:8}
\centering
\small
\arrayrulecolor{jrbar}%
@@ -59,7 +59,7 @@ L & 1000 & 1000 & all & 11.8 & 0.784 & 11.8 & 0.871\\
\dnineshade L & 3000 & 100 & all & 13.2 & 0.281 & 13.2 & 0.370\\
L & $10^4$ & 100 & $k=2500$ & 0.0319 & 0.000774 & 0.0445 & 0.0848\\
\dnineshade L & $10^6$ & 50 & $k=0$ & 2.67 & 0.0152 & 2.68 & 0.0992\\
L & $10^6$ & 50 & [-$k=250000$-]{+$k=250\,000$+} & 2.65 & 0.000670 & 2.66 & 0.0860\\
\dninepanel{General parameters $(\alpha,\beta)=(1/2,-1/3)$}
\dnineshade G & 10 & 50 & all & s.d. & 0.00127 & 0.0145 & 0.0981\\
G & 20 & 50 & all & s.d. & 0.00258 & 0.0152 & 0.100\\
@@ -78,6 +78,15 @@ G & 100 & 50 & all & 0.0278 & 0.0649 & 0.0404 & 0.158\\
G & 400 & 50 & all & 0.431 & 4.72 & 0.444 & 4.82\\
\dnineshade G & 100 & 16 & all & 0.0226 & 0.0531 & 0.0352 & 0.150\\
G & 100 & 200 & all & 0.0561 & 0.0723 & 0.0687 & 0.170\\
{+\dninepanel{Route S: selected node and weight, $(\alpha,\beta)=(1/3,-1/4)$}+}
{+\dnineshade S & $10^4$ & 50 & $k=5000$ & 0.0575 & 0.125 & 0.0694 & 0.230\\+}
{+S & $10^5$ & 50 & $k=0$ & 0.527 & 1.28 & 0.539 & 1.39\\+}
{+\dnineshade S & $10^5$ & 50 & $k=50\,000$ & 0.556 & 1.24 & 0.568 & 1.35\\+}
{+S & $10^6$ & 30 & $k=500\,000$ & 5.21 & 13.5 & 5.22 & 13.7\\+}
{+\dnineshade S & $10^6$ & 100 & $k=0$ & 6.18 & 15.3 & 6.20 & 15.6\\+}
{+S & $10^7$ & 20 & $k=5\,000\,000$ & 47.8 & 178 & 47.8 & 179\\+}
{+\dnineshade S & 100 & 1000 & $k=0$ & 0.0351 & 0.00660 & 0.0470 & 0.110\\+}
{+S & 50 & 10000 & $k=0$ & 37.8 & 0.235 & 37.8 & 0.343\\+}
\bottomrule
\end{tabular}
\end{table}
@@ -86,11 +95,13 @@ G & 100 & 200 & all & 0.0561 & 0.0723 & 0.0687 & 0.170\\

For Legendre parameters, Arb's dedicated routine has lower in-process delivery time than the baseline-adjusted \JR\ time in every displayed case. The difference is particularly large for a selected interior node at $n=10^6$, where Arb avoids an $n$-step recurrence. Whole-process comparisons can reverse the ranking for very short workloads because of Python start-up. They do not establish a reversal in algorithmic efficiency.

[-For-]{+Against route G, at+} the two general pairs $(1/2,-1/3)$ and $(1/3,-1/4)$, the baseline-adjusted comparisons favor [-\JR\-]{+\JR's complete rules+} for $100\le n\le 400$. At $d=50$ the reported ratios are about 2.2--2.3 at $n=100$, 3.8--4.1 at $n=200$, and 10--11 at $n=400$. The small advantage at $n=100, d=200$ is sensitive to baseline subtraction; the raw times are retained in Table~\ref{tab:8}. [-At-]{+For complete rules with+} $n\le 50$ the adjusted estimate is start-up dominated. These observations concern route G as implemented with the stated FLINT version, not every possible certified Jacobi routine.

[-A separately implemented route-]{+Route+} S[-computes a selected node and its weight from scratch using Sturm bracketing, Newton refinement, a dyadic index proof and the derivative weight formula. It therefore-] demonstrates that selected certified pairs can be assembled from generic Arb components without all other nodes. Its {+rows in Table~\ref{tab:8} come from a session with no other benchmark running and a 10\% load gate before each run (Section~\ref{sec:10.2}). An+} earlier [-timings-]{+session that+} overlapped another [-benchmark, and a completed controlled rerun-]{+benchmark+} is not [-supplied with this manuscript. No quantitative route-S speed-]{+used; it gave the same+} ranking [-is consequently asserted here. The algorithmic capability-]{+in all eight cases under both boundaries. For $10^4\le n\le 10^7$+} and {+$20\le d\le 100$, \JR\ delivered+} the [-distinction between its interpreter overhead-]{+pair 2.2--3.7 times faster under the baseline-adjusted boundary+} and [-\JR's compiled implementation remain relevant independently-]{+2.4--3.7 times faster as whole processes. In these cases route S's compute time per recurrence step+} of {+one pass was 0.95--1.26 microseconds, and one counting step took 0.60--0.88 microseconds at precisions from 141 to 1184 bits. This weak dependence on precision indicates+} that [-missing comparison.-]{+per-call interpreter overhead rather than arithmetic dominates, so the ranking compares the two implementations rather than the two algorithms. Route S made 12 or 13 recurrence passes (Sturm counts, Newton steps and the weight product) in these cases, 16 at $d=1000$ and 19 at $d=10^4$.+}

{+At high precision and low degree the baseline-adjusted ranking reverses. For $n=100$, $d=1000$, route S was 5.3 times faster under that boundary, although interpreter start-up and imports made \JR\ 2.3 times faster as a whole process. For $n=50$, $d=10^4$, route S was faster under both boundaries, by 161 and 110 times (0.235 and 0.343 seconds against 37.8 seconds). In both runs \JR's Newton and certificate timers, which start after normalization (Section~\ref{sec:7.1}), recorded almost none of its time: 0.00 seconds each at $d=1000$, and 0.02 and 0.03 seconds at $d=10^4$. As in Section~\ref{sec:9.2}, the remaining time apart from start-up is spent mainly in the MPFR log-gamma enclosure of $\mu_0$ (Section~\ref{sec:6.1}); route S evaluates \eqref{eq:16} with Arb's \texttt{\small lgamma}. Six of these parameter sets also appear in Table~\ref{tab:5}, whose native runs, without \texttt{\small -q}, were not load-gated. Their Table~\ref{tab:5} times, two of them minima of four runs, are 2\% lower to 20\% higher than the $J_p$ values here.+}

Exact ties require additional care. The [-L/G-]{+L, G and S+} timing cases contain no decimal tie. In a separate harness test, route G eventually obtained the exact ball $[1/4,1/4]$ and decided the one-place result 0.3. A positive-width interval straddling a rounding boundary cannot by itself decide equality. \JR's node fallback handles such equality within its integer-size limit; neither its weight path nor the described route S has an exact weight-tie resolver.

MPSolve \cite{r1} and the fast Jacobi implementations cited above were not timed on this machine. Their different accuracy targets and published measurements on other hardware are not used for quantitative speed ratios. For workloads needing only ordinary floating-point accuracy, they remain relevant alternatives; the present software is intended to make the stronger acceptance claims explicit.

@@ -98,15 +109,15 @@ MPSolve \cite{r1} and the fast Jacobi implementations cited above were not timed

\JR\ provides a specified acceptance procedure for rational-parameter Gauss--Jacobi nodes and weights. The node certificate is independent of the accuracy assumptions of its candidate generator. Index and rounding are proved separately, and weights are enclosed either from the complete certified rule or from a residual vector and an exclusion gap. The native tests and normalization sweep exercise this complete chain, including the guarantees retained by unsuccessful runs.

The implementation remains single-threaded, and complete rules require quadratic work. Selected-node storage grows linearly with degree through the coefficient cache; a tiny selected weight can substantially increase the precision of every stored coefficient. General log-gamma normalization can dominate at very high precision. Only rational parameters are accepted, exponent and integer-size caps limit [-requests,-]{+requests (with $\beta=0$, weights are refused from about $\alpha=1.7\cdot10^7$, while nodes alone are not),+} and bounded retries do not guarantee successful certification for every admissible input. {+Requests with closely clustered zeros (Remark~\ref{thm:5.2}) can fail at a small $d$ yet succeed at a larger one, and a parameter within $10^{-300}$ of $-1$ can leave a node's 200th decimal undecided.+} Absolute decimal places for nodes do not ensure the same number of significant digits near [-zero.-]{+zero, and a node within $\frac12\cdot10^{-d}$ of $\pm1$ prints as $\pm1$.+} Weights have no exact-tie resolver, and no proof witness or library interface is exported.

The completed comparisons indicate useful regimes, not a universal superiority claim. {+Once process start-up is excluded,+} Arb's specialized routine is [-preferable-]{+faster+} in [-the-]{+every+} measured Legendre [-workloads.-]{+workload; as whole processes, \JR\ is faster only in the two shortest ones.+} The tested general complete rules show a practical advantage over the particular exact-polynomial route at moderate degrees, [-while-]{+and+} selected pairs demonstrate operation at much larger degrees without constructing an entire rule. [-The controlled route-S timing comparison remains outside-]{+Against the author-written selected-node route on Arb, \JR\ was 2.2--3.7 times faster under the baseline-adjusted boundary (2.4--3.7 times as whole processes) for $10^4\le n\le 10^7$ and $20\le d\le 100$. This margin compares the two implementations, including that route's interpreter overhead, rather than+} the [-quantitative conclusions.-]{+two algorithms. At $n=100$, $d=1000$ and $n=50$, $d=10^4$, the author-written route had the lower baseline-adjusted time, by 5.3 and 161 times; as whole processes it was faster only at $d=10^4$, by 110 times. \JR's time there is spent mainly in its log-gamma normalization.+} Timings from one Windows machine cannot determine performance on every platform.

Natural extensions are parallel complete-rule evaluation, less expensive rigorous normalization at very high [-precision,-]{+precision (which accounts for nearly all of \JR's 37.8 seconds in the $d=10^4$ selected pair of Table~\ref{tab:8}),+} reduced selected-node memory, and a structured library/output interface. None is required for the present mathematical contract: the contribution is an explicit, independently tested tool whose accepted outputs and failure modes have stated meanings.

\section{Software and data identification}\label{sec:12}

The implementation is identified by source commit \texttt{\small 5fb6e43} (full identifier in reference \cite{r7}) in the \JR\ repository \cite{r7}. The native evidence records and reproduction scripts are identified by tag \texttt{\small [-v1.0.1},-]{+v1.0.2},+} commit \texttt{\small [-7522b27d9b113e0a357036d866b3becbc8208d37}.-]{+16e13b01d27676444d7e459a5ba61d215b9013ae}.+} The numerical C++ source is unchanged between those identifiers. The {+native, sweep and Linux run records are unchanged from \texttt{\small v1.0.1}; \texttt{\small v1.0.2} adds the route-S comparison session of Table~\ref{tab:8}, the Windows log of the 139 verification-tool tests (Section~\ref{sec:8.3}), and the revised table formatter that computes Table~\ref{tab:8}'s baseline-adjusted and in-process columns. The+} repository location is {\urlstyle{same}\url{https://github.com/rezochika/JacobiRoots}}; access to the recorded snapshot is required to replay the native experiments.

The \texttt{\small reproducibility/} directory contains the reference checker, native runner, normalization sweep, comparison harness, table formatter and their tests. Saved reports identify the executable by SHA-256 and retain its output and logs. Linux run 37643705397 tests the source and tooling at \texttt{\small v1.0.0}; the later evidence tag retains those results. This identifies the tested snapshot rather than implying that every later script or release has undergone the same run.

@@ -122,6 +133,12 @@ python -m reproducibility.native_results \
python -m reproducibility.normalization_sweep \
  --exe build/JacobiRoots --outdir my-sweep
\end{codeblock}
{+Table~\ref{tab:8}'s values are computed from the saved comparison reports by+}
{+\begin{codeblock}+}
{+python -m reproducibility.paper_tables compare table8.tex \+}
{+  reproducibility/results/2026-10-07-windows-compare/compare-arb.json \+}
{+  reproducibility/results/2026-10-07-windows-compare-single-quiet/compare-arb.json+}
{+\end{codeblock}+}

The recorded Windows and Linux environments and the repository's reproduction guide define the versioned dependencies. Comparison runs should use an otherwise idle system and preserve each timing boundary. The manuscript-source package includes the complete article sources and machine-readable transcriptions of its reported tables; these transcriptions are not substitutes for the repository's raw executable records.

diff --git a/designed/chunks/d10.tex b/designed/chunks/d10.tex
index d1a5c4c..c306d71 100644
--- a/designed/chunks/d10.tex
+++ b/designed/chunks/d10.tex
@@ -24,7 +24,7 @@ James Bremer and Haizhao Yang. 2020.
\newblock \href{https://doi.org/10.1093/imanum/drz016}{doi:\nolinkurl{10.1093/imanum/drz016}}

\bibitem{r4}
[-Dawid~W.-]{+Dariusz~W.+} Brzezi\'nski. 2018.
\newblock Computation of Gauss--Jacobi quadrature nodes and weights with arbitrary precision.
\newblock In \emph{Proceedings of the 2018 Federated Conference on Computer Science and Information Systems (FedCSIS) (Annals of Computer Science and Information Systems, Vol.~15)}. 297--306.
\newblock \href{https://doi.org/10.15439/2018F107}{doi:\nolinkurl{10.15439/2018F107}}
@@ -45,8 +45,8 @@ Revaz Chikashua. 2009.
Revaz Chikashua. 2026.
\newblock JacobiRoots: certified general Jacobi roots and Gauss--Jacobi weights.
\newblock Version-controlled source and evidence repository.
\newblock [-\mbox{\url{https://github.com/rezochika/JacobiRoots/tree/v1.0.1}}-]{+\mbox{\url{https://github.com/rezochika/JacobiRoots/tree/v1.0.2}}+}
\newblock Evidence tag [-v1.0.1,-]{+v1.0.2,+} commit [-7522b27d9b113e0a357036d866b3becbc8208d37;-]{+16e13b01d27676444d7e459a5ba61d215b9013ae;+} numerical source commit 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9.

\bibitem{r8}
James Demmel, Inderjit Dhillon, and Huan Ren. 1995.
@@ -163,7 +163,7 @@ Theodor Schneider. 1941.
\bibitem{r27}
Ulrike Storck. 1993.
\newblock Verified calculation of the nodes and weights for Gaussian quadrature formulas.
\newblock \emph{Interval [-Computations} 4-]{+Computations}, no.~4+} (1993), 114--124.

\bibitem{r28}
G\'abor Szeg\H{o}. 1975.

```
