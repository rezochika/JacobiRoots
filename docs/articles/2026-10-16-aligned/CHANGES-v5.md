# Changes aligning the v5 — "Orthogonal-Polynomial Methods for Boundary-Value Problems and Secular Equations" with the JacobiRoots code

*2026-10-16. The edits are applied to the LaTeX source rebuilt from the PDF (rebuild verified against the original: identical numbering, text similarity 0.998). Every changed statement was checked against `main.cpp` (pinned commit 5fb6e43) or the saved evidence by its editor and again by an independent reviewer. Port these edits into the real article sources; the exact text changes are in the word diff below and in `alignment.patch`.*

- Changes: **58** (in 9 sections), plus assembly and cross-draft consistency fixes listed below.
- Numbering: None. All 150 labels in the edited main.aux have the same numbers as in a baseline build from git HEAD (built in agents/align/v5-assemble/base). The sequence of 81 printed equation numbers taken from the PDF text matches the baseline v5-baseline.pdf exactly. The printed sequence of Table / Algorithm / Proposition / Lemma / Theorem headings is identical: Tables 1-7 and B.1, Algorithms 1-7, results 
- Rebuilt PDF: `pdf/v5-aligned.pdf` (35 pages); unedited rebuild for comparison: `pdf/v5-rebuilt-baseline.pdf`.

## Changes by section

### v01 — Title, abstract, §1, Table 1

1. **Abstract, sentence on Gaussian weights (p.1)** — findings gap-headline-3
   - Editor's text (final wording: see the word diff): Gaussian weights are enclosed through complete-node products or a selected eigenvector and a proved spectral gap when the normalization constants lie within binary exponents $\pm 2^{24}$; other weight requests are refused.
   - Grounding: main.cpp:682-686 (W_EXP_MAX = 1<<24; exp_capped), main.cpp:808-829 (kprime_enclose range check), main.cpp:1255-1270 (only when want_w: mu_0 and, in all-roots mode, K' checked up front; '-w: the weights are out of range for these parameters', return 2). Scratch build: -n 5 -a 20000000 -b 0 -d 10 -q exits 0; the same with -w exits 2; alpha=16777239 with -w (all roots and -k 0) exits 0, alpha=16777240 exits 2. Same wording as v5 body §5.7 (v05.tex line 16: binary exponents of mu_0 and K_n' within ±2^24, refusal with exit code 2). Abstract grows from 208 to about 225 words (+8%).
2. **Table 1, JacobiRoots (this work) row, column 'Parameters / representation' (p.3)** — findings gap-headline-3
   - Editor's text (final wording: see the word diff): Exact rational $\alpha,\beta>-1$; weights limited by normalization exponent caps $\pm 2^{24}$ (Section~\ref{sec:5.7})
   - Grounding: Same code as above: main.cpp:682-686, 808-829, 1255-1270; root-only runs have no such cap. Points to the existing label sec:5.7 (v05.tex line 2), which states the cap. Test wrapper tests/v01_test.tex received a stand-in \newlabel{sec:5.7} so the reference resolves in the chunk build; no label changed in the article. The table still fits on its landscape page (row grows to four lines).

   Reviewer adjustments:
   - Abstract (p.1): weight sentence qualified with the normalization-constant cap ('...when the normalization constants lie within binary exponents $\pm 2^{24}$; other weight requests are refused.'): The content is correct. main.cpp:682-686 sets W_EXP_MAX = 1<<24 and exp_capped. main.cpp:738-762 (mu0_enclose), 774-823 (mu0_exact) and 808-829 (kprime_enclose) apply the cap. main.cpp:1255-1270 checks mu_0, and K' only in all-roots mode, and only when want_w; out-of-range parameters print '-w: the weights are out of range for these parameters' and return 2. I re-ran the scratch build: -n 5 -b 0 - → Reworded to 'when the binary exponents of the normalization constants lie within $\pm 2^{24}$; other weight requests are refused.' This matches v05.tex:16. The facts are unchanged.

### v02 — §2–3

1. **Section 2, notation paragraph (first paragraph, original p.4): declaration of the Legendre degree m** — findings cross_doc-6, indexing-5
   - Editor's text (final wording: see the word diff): The Legendre degree $m$ is local to \eqref{eq:1}, \eqref{eq:2}, the derivation of \eqref{eq:8}, \eqref{eq:76}, and Section~\ref{sec:9.6}; the parity factorization instead uses $m_G=\lfloor n/2\rfloor$.
   - Grounding: Mathematics/self-consistency of the draft (no code claim). The verifier noted that m also appears in (2) (P_m(1)=1, P_m(-1)=(-1)^m), and this chunk uses it again in Section 3.1 ('Formula (8) follows by applying xP_m=((m+1)P_{m+1}+mP_{m-1})/(2m+1)'). The §2 list left out both uses, so the list now names them. The Prop 5 use (m=floor(n/2), chunk v04) and the product index in (51)-(53) (chunk v05) are not added: per the corrected statement they are the defects, and they get fixed in those chunks.
2. **Section 2, notation paragraph: declaration of theta** — findings indexing-5, cross_doc-6
   - Editor's text (final wording: see the word diff): and an unsubscripted $\theta$ for the numerical value of the formal parameter $t$.
   - Grounding: Self-consistency: the verifier confirmed that v5 p.12 (chunk v04, line 143) writes the Bruns zero angles as theta_{k+1} ('xi_k = cos theta_{k+1}'). Every parameter-value use of theta has no subscript: v06 lines 106/110 (theta, hat theta, I_theta), v09 lines 84/113 (theta = P_m(1/3), c_k(theta)). With the qualifier, the declaration holds whether chunk v04 keeps theta_{k+1} as a local angle or renames it.
3. **Section 2, notation paragraph: declaration of L** — findings cross_doc-6
   - Editor's text (final wording: see the word diff): The symbol $L$ without subscript denotes the denominator-clearing multiplier;
   - Grounding: Self-consistency: the verifier found the integer bounds L_i, U_i in (40) (chunk v04, line 113: 'L_i=isqrt(z_i)', 'Set U_i=L_i'), which contradicted the bare 'L denotes the denominator-clearing multiplier'. The unsubscripted L is the multiplier in v06 line 26 ('Choose an integer L>0 clearing the denominators'), v06 line 110 (L^N) and v09 lines 84/113 (L=45045, L^6). With the qualifier, the declaration holds whether v04 keeps or renames L_i.

### v03 — §4

1. **§4.4 Weighted variational interpretation, last paragraph: sentence introducing eq. (27) and eq. (27) itself** — findings cross_doc-6
   - Editor's text (final wording: see the word diff): For any proposed stationary split $\mathcal{K} = \mathcal{B} + \mathcal{R}$, convergence from every initial vector still requires the spectral-radius condition
\begin{equation}\label{eq:27}
\varrho(\mathcal{B}^{-1}\mathcal{R}) < 1.
\end{equation}
   - Grounding: This is a notation fix in the mathematics, not a code claim. In v5, rho is the residual radius of §5 (v04.tex eq. (42) area, line 121: rho = (isqrt(S_r)+1)/(S isqrt(S_v)), also used in (44) and r_node) and the certified total error in (74). The finding's suggested fix is to write the spectral radius in (27) as varrho or spr(.). The added words 'the spectral-radius condition' name the symbol, because the text did not define it before. eq:27 is referenced only inside this chunk (line 97), so the equation number and label are unchanged. The test wrapper compiled, and the rendered p.3 clip (agents…

### v04 — §5.1–5.6

1. **§5.1, third paragraph (input model), after the first sentence** — findings interface-6
   - Editor's text (final wording: see the word diff): The implementation parses integer, rational, and finite-decimal parameter strings into exact rational numbers. Each integer field, including a denominator, may carry a sign, and a decimal may omit either its integer or its fractional digits; exponent notation and zero denominators are rejected. A requested precision ...
   - Grounding: main.cpp:1175-1201 parse_rational: the integer() lambda takes one optional sign per field (numerator and denominator separately); a decimal needs digits on at least one side of the dot; a zero denominator returns false; 'e' is not a digit. Scratch build: '1/-2' gives a=-1/2, '+.5' and '.5' give 1/2, '2.' gives 2, '-0/5' gives 0; '1e-3' and '.' give 'cannot read'.
2. **§5.2, sentence introducing eq. (31)** — findings interface-5
   - Editor's text (final wording: see the word diff): When $\alpha=\beta=a$, the diagonal in \eqref{eq:30} vanishes and
   - Grounding: main.cpp:114-115 (Coeffs::diag returns 0/1 when symmetric). This removes the clash between the parameter a and the entries a_k = 0 in one sentence. The §2 notation keeps 'a' for coinciding parameters, so (31) is unchanged.
3. **§5.3, first paragraph (definition of tau)** — findings candidates-1
   - Editor's text (final wording: see the word diff): Otherwise $c_0=a_0$ and $\tau=2^{e_\tau}$, where $e_\tau$ is chosen from exact coefficient sizes so that every entry of $J_n-a_0I$ has magnitude below $\tau$.
   - Grounding: main.cpp:193-199. E = max of trunc((eb+2)/2) over b_k^2 < 2^(eb+1), so b_k < 2^E, and of ea+1 over |a_k - a_0| < 2^(ea+1). Code comment at 247-249: 'every entry of J_n - c I below 2^E'.
4. **§5.3, first paragraph, last sentence** — findings candidates-2
   - Editor's text (final wording: see the word diff): For equal parameters $g=0$, also when $\alpha=\beta$ is close to $-1$ and $b_2$ is small; such inputs may then rely on the node recomputations of Section~\ref{sec:5.10}.
   - Grounding: main.cpp:181-192: the symmetric branch never sets extra. Scratch build: -n 10 -a -1+1e-21 (equal parameters), d=20, ends COMPLETE_ENCLOSURE with bits=163 B=227, so one 64-bit node retry was needed (T=99 at d=20).
5. **§5.3, second paragraph (bracket search), replacing the sentence 'The binary64 search limits iterations and protects small pivots numerically.'** — findings candidates-4
   - Editor's text (final wording: see the word diff): Newton steps are accepted only inside the current bracket; bisection is used otherwise. The bound $H=\max_i(|\widehat{a}_i|+\widehat{b}_i+\widehat{b}_{i+1})$, with $\widehat{b}_0=\widehat{b}_n=0$, is enlarged to $H(1+10^{-12})+2^{-1022}$ and doubled until the approximate counts place no eigenvalue above $H$ and, for unequal parameters, all $n$ above $-H$; the bracket starts as $(0,H]$ for equal parameters and as $(-H,H]$ otherwise. Newton points are used only in the first 100 of at most 300 iterations, and pivots of magnitude below $p_{\min}=2^{-1022}\max(1,\max_i\widehat{b}_i^2)$ are replaced by $-p_{\min}$. These binary64 counts ...
   - Grounding: main.cpp:217-224: pivmin = DBL_MIN*max(1, numax); Gershgorin H; H*(1+1e-12)+DBL_MIN; the doubling loops; lo = symmetric ? 0 : -H. main.cpp:259: |d| < pivmin gives d = -pivmin. main.cpp:271-283: it < 300, Newton only while it < 100. DBL_MIN = 2^-1022.
6. **§5.3, paragraph after eq. (35), appended sentence** — findings candidates-4
   - Editor's text (final wording: see the word diff): ... without using that heuristic tolerance as a certificate. A Newton correction of at most a quarter of this tolerance ends the search once counts one tolerance on either side of the new point confirm that the eigenvalue lies between them.
   - Grounding: main.cpp:271-280: tol = 1e-13*H. If |c| <= 0.25*tol, counts at t-tol and t+tol narrow the bracket, and t is returned when lo >= t-tol and hi <= t+tol.
7. **§5.3, after the unnumbered display of T (new unnumbered display; no equation numbers added)** — findings candidates-1, rounding-4
   - Editor's text (final wording: see the word diff): \[ T=... \]
For unequal parameters, write $e(x)=\operatorname{bitlen}|\mathrm{num}|-\operatorname{bitlen}(\mathrm{den})$ for a rational $x\ne 0$ in the integer form of Section~\ref{sec:5.2}, so that $2^{e(x)-1}<|x|<2^{e(x)+1}$; a difference $a_i-a_0$ is formed over the product of the two denominators. With $\operatorname{trunc}$ denoting truncation toward zero, $e_\tau$ is the largest of $\operatorname{trunc}((e(b_i^2)+2)/2)$ and, for $a_i\ne a_0$, $e(a_i-a_0)+1$, over $1\le i\le n-1$, and
\[ g=\max\bigl\{0,\ e(a_0)+1-e_\tau,\ e_\tau-\operatorname{trunc}((e_{\min}-1)/2)+1-8-\operatorname{bitlen}(n)\bigr\},\qquad e_{\min}=\min_{2\le i\le n-1}e(b_i^2), \]
where the last entry is omitted for $n…
   - Grounding: main.cpp:157-160 (mant: e = mpz_get_d_2exp exponents, i.e. bitlen num - bitlen den), 193-214 (E, ec, extra, ebmin over i=3..n, i.e. b_2..b_{n-1}, n >= 3, C truncating division), 1285-1286 (T). I reimplemented the stated rule (agents/align/v04/chi_check.py) and compared it with the scratch build at -B 5000 (no retries). It matched bits= in all 7 cases, e.g. n=10 a=1000 b=0 d=20 gives g=4, T=103; n=5 a=1e20 b=0 gives g=63, T=162; n=3 a=-1+1e-13 b=-1+1e-14 gives g=15, T=114; n=4 a=-99/100 b=123456/7 d=30 gives g=10, T=142. The pointer to §5.10 is for rounding-4, whose example the v05 agent added …
8. **§5.3, Newton-refinement paragraph, last two sentences** — findings cross_doc-5, candidates-5
   - Editor's text (final wording: see the word diff): Coefficients are cached per pass at $T$, or at $\max(T,B)$ in selected-weight mode, with $B$ the certificate scale of Section~\ref{sec:5.4}; that mode takes one further Newton step at this precision. Recomputations start new passes with raised precision \cite{r3}; in such a pass, $T$ in the stopping rule denotes the raised pass precision.
   - Grounding: main.cpp:288-289 and 1293-1296 (Newton(co, T, max(T,B)) and extra_step at max(T,B)). main.cpp:345: e_stop uses Newton::T, the pass precision. main.cpp:1398-1403: retries construct Newton(co, Tused, ...).
9. **§5.4, first sentence** — findings cross_doc-5, candidates-5
   - Editor's text (final wording: see the word diff): A computed candidate is replaced by a precise mathematical center. Let $S=2^B$, where $B=T+64$ for a pass at precision $T$ unless the user fixes $B$ (Section~\ref{sec:5.10}), and set
   - Grounding: main.cpp:1287: B = Bopt > 0 ? Bopt : T+64. main.cpp:1398: Bused = Tused+64 on retries. Weight raises certify at P+64, and the -k ladder uses Newton(co, B'-64, B'). main.cpp:1397, 1466, 1487 and 1524 disable all raises when Bopt != 0.
10. **§5.4, paragraph after eq. (38)** — findings residual-1
   - Editor's text (final wording: see the word diff): The recurrence is evaluated in MPFR at the candidate precision plus 64 bits, rounding to nearest, with rounded coefficients and center; these generate the vector only, not the final coefficient enclosures.
   - Grounding: main.cpp:409-411: Tc = mpfr_get_prec(mu) + 64. main.cpp:418 and 434-438 use MPFR_RNDN for the center muc, a_i, sqrt(b_i^2) and p_{i+1}.
11. **§5.4, paragraph after eq. (40)** — findings residual-4
   - Editor's text (final wording: see the word diff): The diagonal bounds are rational floor and ceiling operations. Write $\isqrt(z)=\lfloor\sqrt{z}\rfloor$. For $b_i^2=\mathrm{num}_i/\mathrm{den}_i>0$, let $z_i=\lfloor S^2\mathrm{num}_i/\mathrm{den}_i\rfloor$ and $L_i=\isqrt(z_i)$. Since $\lfloor\sqrt{\lfloor y\rfloor}\rfloor=\lfloor\sqrt{y}\rfloor$ for $y\ge 0$, $L_i\le Sb_i<L_i+1$, with equality exactly when $Sb_i$ is an integer. Set $U_i=L_i$ ...
   - Grounding: main.cpp:440-443: mpz_fdiv_qr floor, then mpz_sqrt (floor square root); U = L only if the remainder is 0 and L^2 = z. Equality Sb_i = L_i holds iff S^2 b_i^2 = L_i^2 is an integer, i.e. exactly the code's condition. I placed the isqrt definition first to remove an overfull line.
12. **§5.4, new short paragraph after the paragraph following eq. (42)** — findings residual-3
   - Editor's text (final wording: see the word diff): ... Only adjacent vector components are needed when accumulating the two sums.

The radius is limited by the dyadic grid. If no $Sb_i$ is an integer, every off-diagonal interval in~\eqref{eq:40} has width one, so $E_i\ge(|V_{i-1}|+|V_{i+1}|)/2$ with $V_{-1}=V_n=0$. Hence $S_r\ge S_v/4$ and $\rho>2^{-B-1}$. Completeness (Section~\ref{sec:5.5}) then cannot be proved if $\xi_{j-1}-\xi_{j+1}<2^{-B}$ at the certificate scale of $\xi_j$, because the enclosure of $\xi_j$ would have to fit strictly between those neighbors.
   - Grounding: Mathematics, checked by hand. With U-L = 1, the row-interval width is at least |V_{i-1}|+|V_{i+1}|, and E_i is at least half the width. Summing gives S_r >= (2S_v - V_0^2 - V_{n-1}^2)/4 >= S_v/4 for n >= 2. Then isqrt(S_r)+1 > sqrt(S_r) and isqrt(S_v) <= sqrt(S_v) give rho > 1/(2S). The completeness consequence follows from disjointness: interval j must lie strictly between the neighbouring intervals, which contain xi_{j-1} and xi_{j+1}. Code: main.cpp:440-443, 466-469. This agrees with designed Remark 5.2.
13. **§5.5, Proposition 5** — findings cross_doc-6, indexing-5
   - Editor's text (final wording: see the word diff): it is sufficient that $m_G=\lfloor n/2\rfloor$ residual intervals be strictly positive
   - Grounding: v5 §2 (chunk v02) reserves m for the Legendre degree and names floor(n/2) as m_G, which v06 (eq. for G_{m_G}) and v10 also use.
14. **§5.5, eq. (43) (content of an existing numbered equation; no new number)** — findings indexing-6
   - Editor's text (final wording: see the word diff): d_0=t-a_0,\qquad d_i=t-a_i-\frac{b_i^2}{d_{i-1}},\quad 1\le i\le n-1,
   - Grounding: main.cpp:487-527 sturm_counts: d_1 = s - a_0, then d_{i+1} = s - a_i - b_i^2/d_i for i = 1..n-1 (1-based), i.e. n pivots.
15. **§5.5, sentences after eq. (43) and after eq. (44)** — findings cross_doc-5, indexing-v1, rounding-1, indexing-2
   - Editor's text (final wording: see the word diff): In the certificate, each pivot is enclosed with directed rounding at $P=\max(e_\rho,0)+64+4\operatorname{bitlen}(n)$ bits, where $e_\rho$ is the bit length of the denominator of $\rho$ in lowest terms minus that of its numerator; a pivot interval containing zero returns undetermined ... both are retried once at $c\pm 3\rho$ with doubled working precision $2P$.
   - Grounding: main.cpp:533-536 sturm_prec: max(sizeinbase(den rho) - sizeinbase(num rho), 0) + 64 + 4*bitlen(n), with rho canonical (mpq_canonicalize at 469). main.cpp:545-547 sturm_isolates: P<<attempt, w = (2+attempt) rho. The same P is the base for resolve_tie (639-641: P..8P, which §5.6 already cites) and sturm_gap (920: P, 2P, 4P, now described by v05 in §5.9).
16. **§5.5, sentence before eq. (45)** — findings indexing-5
   - Editor's text (final wording: see the word diff): With the zero-based convention $\xi_k=\cos\vartheta_{k+1}$, it reads
   - Grounding: v5 §2 reserves theta for the numerical value of the formal parameter t (used in v09). The Bruns angle is used only in this sentence, so a local rename removes the clash.
17. **§5.6, midpoint paragraph (exact-fallback gate; new unnumbered display)** — findings rounding-2
   - Editor's text (final wording: see the word diff): The exact fallback is attempted only when an a priori integer-size estimate $np$ is at most $2^{24}$ bits. With $t=u/v$ in lowest terms and $\ell_x\ge 1$ the bit length of $|x|$, for $x=u,v$ and the integers $A,B,Q$ of Section~\ref{sec:5.2}, the per-step growth is
\[ p=\begin{cases} \ell_u+2\ell_v+2(\ell_A+\ell_Q)+4\operatorname{bitlen}(n)+8, & \alpha=\beta,\\ \ell_u+2\ell_v+7\bigl(\max\{\ell_A,\ell_B,\ell_Q\}+\operatorname{bitlen}(n)+3\bigr), & \alpha\ne\beta. \end{cases} \]
For a larger estimate the tie remains undecided (\texttt{DIGITS\_NOT\_CERTIFIED}); no partial exact computation is accepted as a rounding decision. For Legendre ties near $1/2$ the estimate admits $n\le 15{,}694$ at $d=…
   - Grounding: main.cpp:559-569 exact_count: per as stated (mpz_sizeinbase(.,2) >= 1); return -1 when n*per > 16777216 = 2^24. t is canonical (main.cpp:637). My own computation with t = (10^d+1)/(2*10^d), A=0, Q=1 gives a largest admitted n of 15694 at d=100 and 1673 at d=1000. This matches the verifier's refusal thresholds of 15695 and 1674.
18. **§5.6, end of the midpoint paragraph** — findings rounding-3
   - Editor's text (final wording: see the word diff): The positive tie is rounded upward and the negative tie downward, in accordance with~\eqref{eq:46}. An interval that crosses two or more midpoints is not tested by counting; its node is marked for recomputation (Algorithm~\ref{alg:3}).
   - Grounding: main.cpp:619-628 digits_certified: tie is true only when the high minus low rounding equals 1. main.cpp:1380-1388: resolve_tie runs only for a tie with a proven index; otherwise the root is marked bad, and the retry loop at 1397 recomputes it unless -B is given.
19. **§5.6, paragraph after eq. (48), appended sentence** — findings rounding-3
   - Editor's text (final wording: see the word diff): ... however narrow the internal enclosure. If the endpoints round differently and no tie is decided, the printed decimal is $z=\mathcal{R}_d(c)$; it need not equal $\mathcal{R}_d(\xi_k)$, but the radius in~\eqref{eq:48} remains valid.
   - Grounding: main.cpp:625: r.X = round_scaled(c) always. resolve_tie (645-648) changes X only when the tie is decided. printed() (663-667) gives radius = rho + |X/10^d - c| for that X.

   Reviewer adjustments:
   - candidates-2: equal parameters get g=0 even near -1 with small b_2, so they rely on the §5.10 recomputations: The claim is correct (main.cpp:181-192 never sets extra in the symmetric branch; the verifier reproduced the bits=163 retry). One wording problem: 'also when' read as if g were nonzero elsewhere for equal parameters. → Changed 'For equal parameters $g=0$, also when' to 'For equal parameters $g=0$, even when'.
   - rounding-2: exact-fallback gate n·p <= 2^24 with the per-step growth p, and its Legendre reach: The formula matches main.cpp:559-569, and t is canonical (main.cpp:637). I checked the reach by hand: d=100 gives p=333+2*334+4+4*14+8=1069, so n<=15694; d=1000 gives p=3322+6646+4+44+8=10024, so n<=1673. These agree with the verifier's refusal thresholds 15695 and 1674. One wording problem: 'ℓ_x≥1 the bit length of |x|' did not say clearly that GMP counts 0 as 1 bit, which matters for A=0 (Legend → Changed to '$\ell_x$ the bit length of $|x|$, with $\ell_0=1$,'.

### v05 — §5.7–5.11

1. **§5.7, paragraph after eq.(50), log-gamma branches** — findings normalization-1
   - Editor's text (final wording: see the word diff): Monotonicity of $\log\Gamma$ on either side of its positive minimizer $x_0\approx 1.4616$ gives endpoint bounds when the argument interval lies entirely on one side of the binary64 bracket $[1.461632144968362,1.461632144968363]$ of $x_0$. Every other argument interval lies between 1 and 2; there convexity bounds the value above, ...
   - Grounding: main.cpp:704-717 lngamma_enclose: monotone branches if ah <= 1.461632144968362 (711) or al >= 1.461632144968363 (712), else third branch with min-endpoint minus 0.58*width and max-endpoint (713-716); comment 705-706. Verifier's sweep case x0-straddle-alpha (normalization-sweep.json) takes the third branch without containing x0.
2. **§5.7, last paragraph (exponent range and refusal)** — findings normalization-3, normalization-4, product_weights-2
   - Editor's text (final wording: see the word diff): ...and each weight enclosure lie within $\pm 2^{24}$ in MPFR's convention $x=m\,2^e$, $1/2\le|m|<1$, that is, $2^{-2^{24}-1}\le|x|<2^{2^{24}}$. When weights are requested, an out-of-range $\mu_0$ or, in all-root mode, $K_n'$ causes refusal before roots are computed (exit code 2);
   - Grounding: main.cpp:683-686 exp_capped tests mpfr_get_exp in [-2^24, 2^24] (MPFR mantissa in [1/2,1)); main.cpp:1255-1268 encloses mu0 and (k<0 only) K' inside if (want_w) before any Newton work and returns 2; verifier runs -a 16777239 (rc 0) vs -a 16777240 (rc 2), and no refusal without -w.
3. **§5.8, eq.(51), text after eq.(52), eq.(53), and the K'_n sentence** — findings cross_doc-6
   - Editor's text (final wording: see the word diff): \prod_{i\ne j}(\xi_j-\xi_i)^2 ; q_n'(\xi_j)=\prod_{i\ne j}(\xi_j{-}\xi_i) ; |\xi_j-\xi_i|\in[|c_j-c_i|-\rho_j-\rho_i, |c_j-c_i|+\rho_j+\rho_i] ; [2(\xi_j-\xi_i)]^2
   - Grounding: v5 §2 (chunk v02) reserves m for the Legendre degree; the finding's suggested fix uses a different product index (e.g. i). Bound index only; mathematics unchanged. No other chunk references \xi_m/c_m/\rho_m (grep).
4. **§5.8, sentence after eq.(53)** — findings cross_doc-9, gap-recheck-5, product_weights-1
   - Editor's text (final wording: see the word diff): Disjointness makes this lower bound positive. The implementation, however, uses the radii $\rho_j$ rounded upward to 64 bits and rounds their sums upward, so a computed lower bound can be nonpositive even after completeness has been proved; Algorithm~\ref{alg:4} then refines the nodes or leaves the weight undecided. The implementation forms ...
   - Grounding: Exact disjointness proved in mpq at main.cpp:1336-1344; weight_pass stores radii as 64-bit MPFR rounded up (1446, 1451); weight_product rs = zr_p+zr_j RNDU (853), fl = d - rs RNDD (854), WT_WIDE if fl <= 0 (855); refinement tiers/ladder follow at 1465-1511 unless -B fixed, otherwise the weight prints 'undecided' (1569).
5. **§5.8, Algorithm 4** — findings product_weights-2
   - Editor's text (final wording: see the word diff): Before computing nodes, enclose $\mu_0$ and $K_n$, refusing an out-of-range normalization; prove node completeness; reconstruct reflected nodes and the odd central zero when applicable; enclose the positive factors of \eqref{eq:51}, ...
   - Grounding: main.cpp:1255-1268 (mu0_exact/mu0_enclose and kprime_enclose before Newton at 1295ff; return 2 on out of range); consistent with v5's own §5.7 sentence.
6. **§5.9, paragraph after eq.(56)** — findings selected_weight-3, indexing-2, indexing-1, selected_weight-2
   - Editor's text (final wording: see the word diff): Directed Sturm counts $\mathcal{N}(c+g_u)=k$ and $\mathcal{N}(c-g_d)=k+1$ (Section~\ref{sec:5.5}) establish the required exclusion interval $(c-g_d,c+g_u]$, and $\delta$ is the smaller of its finite half-widths. At an extreme root the nonexistent outer neighbor needs no finite-side check. The proposed half-widths are half the approximate distances to the neighboring roots, raised to at least $64\rho$; for the smallest positive root in the equal-parameter case the lower proposal is $c/2$ for odd $n$ and $63c/64$ for even $n$, which keeps the count point away from the structural zero pivot at $t=0$. Counts are tried at the base count precision $P$ and then at $2P$ and $4P$; a wrong or still un…
   - Grounding: sturm_gap main.cpp:904-937 (seeds raised to 64 rho at 913-915; 5 attempts h=0..4 with halving of a wrong side at 932-933; precisions sturm_prec<<a, a=0..2 at 922-923; undecided treated as wrong at 930; fail below 4 rho at 916-919); seeds = half estimated neighbour distances 1300-1313; symmetric k=m-1 lower seed c/2 (odd n) or c-c/64 (even n) 1360-1364; delta = min finite half-width measured from current center 1370-1373; reuse test 1357; Bruns path: bruns_gap 888-902 called only after Bruns index success 1348-1353, and gap counts run only if !index_ok (1355). P is sturm_prec (533-536), to be d…
7. **§5.9, proof of Proposition 7** — findings selected_weight-5
   - Editor's text (final wording: see the word diff): hence $\sum_{j\ne k}|\gamma_j|^2\le\sigma^2$. Because $v_0=1$, $\eta=(v/\|v\|)_0=\sum_j\gamma_j(u_j)_0$. Completeness of the eigenbasis implies $\sum_j|(u_j)_0|^2=1$, so the Cauchy--Schwarz inequality bounds the off-target contribution to the first component: $|\gamma_k(u_k)_0-\eta|=|\sum_{j\ne k}\gamma_j(u_j)_0|\le\sigma$. Consequently ... ensures a positive lower bound and $\bar\sigma<1$. This is a componentwise form of the classical residual/gap eigenvector estimate \cite{r37}.
   - Grounding: Mathematics re-derived: eta=(v/||v||)_0 since v_0=1; Cauchy-Schwarz with sum_{j!=k}|gamma_j|^2<=sigma^2 and sum_{j!=k}|(u_j)_0|^2<=1 gives the bound, from which (59) follows as stated. Parlett is v5 reference r37 (v10.tex:102), already cited at Lemma 4; no chapter given since it was not verified. Code: weight_eigen main.cpp:939-963 implements (57)-(58).
8. **§5.10, sentence after eq.(60)** — findings weight_rounding-7
   - Editor's text (final wording: see the word diff): \end{equation}
It is rounded upward for display, to three significant digits. The summary reports the maximum of $r_{\mathrm{weight}}/w^-$ ...
   - Grounding: main.cpp:1570-1572: mpfr_set_q(rf, rad, MPFR_RNDU) then printed with '%.2RUe' (3 significant digits, rounded up); radius from sig_text 1020-1027 = max(|W-lo|, |hi-W|).
9. **§5.10, paragraph on default target, retries and weight refinement** — findings candidates-5, residual-2, rounding-4
   - Editor's text (final wording: see the word diff): ... and the default residual scale is $B=T+64$, where $T$ is the precision of the current pass: a recomputation at raised precision $T'$ uses $B=T'+64$. Failed root predicates permit three refinement rounds with increments of 64, 128, and 256 bits. The cluster allowance of Section~\ref{sec:5.3} does not include $b_1$, and when $\alpha$ or $\beta$ is extremely close to $-1$ these rounds may not suffice for the adjacent extreme node; for example, $n=10$, $\alpha=0$, $\beta=-1+10^{-300}$ ends with \texttt{DIGITS\_NOT\_CERTIFIED} at $d=200$ but succeeds at $d=100$. Weight refinement uses separate measured deficits and bounded precision ladders. A node raised to precision $T'$ for an all-root wei…
   - Grounding: B=T+64 at main.cpp:1287; retries Tused += 64<<r, Bused = Tused+64 at 1397-1398; stopping rule uses pass precision (345, per verifier). Allowance uses b_k only for k>=2, n>=3 (main.cpp:211-214, comment '(b_1 does not)'). Re-run on scratch build: '-n 10 -a 0 -b -(10^300-1)/10^300 -d 200 -q' -> bits=1145 B=1209 max_radius<=2.40e-195 DIGITS_NOT_CERTIFIED rc=1 (root[9]); same with -d 100 -> COMPLETE_ENCLOSURE rc=0; alpha near -1 fails symmetrically at root[0]. All-root weight raise certifies at P+64 (1428-1432); selected-weight raise: Newton(co, Bn-64, Bn), refine at Bn-64, extra_step to Bn, certif…
10. **§5.10, status paragraph** — findings gap-faultpaths-3
   - Editor's text (final wording: see the word diff): Only a successful status gives exit code 0; an unsuccessful status gives 1. Exit code 2 reports invalid input, an output file that cannot be written, a failed write to it or to standard output, memory exhaustion, or the refusal of Section~\ref{sec:5.7}; a write failure can follow a successful certification.
   - Grounding: rc = ok ? 0 : 1 at main.cpp:1560; return 2 for argument/parameter errors 1205, 1219-1242, 1697; unwritable -o up front 1253; normalization refusal 1266; out_of_memory exit(2) 1162 (and 1686-1688); late -o open/write failure rc=2 at 1606, 1615 (after a certified run, since -o is written only when ok); stdout failure rc=2 at 1678.
11. **§5.10, paragraph 'If nodes are certified but a weight is not'** — findings interface-2, weight_rounding-3
   - Editor's text (final wording: see the word diff): (printed with a radius, in the same form as a certified weight) from the absence of an enclosure (printed as \texttt{undecided}). Standard error names the first five undecided weights, with the reason for each missing enclosure among them. No weights are computed before the node indices are proved. The status is attached to the whole run, not to each root or weight line;
   - Grounding: stdout: 'weight[%ld] = undecided' (main.cpp:1569); wide enclosures print 'weight[%ld] = %s  radius <= %.2RUe' like certified ones (1570-1572); stderr loop 1649-1659: one counter over all undecided weights, first five named, 'no enclosure (%s)' reason for missing enclosures (1655), then '... and N more' (1659).

   Reviewer adjustments:
   - selected_weight-3/indexing-1/indexing-2/selected_weight-2: full gap-search description, Bruns delta formula, reuse measured from new center (§5.9): The details are correct against sturm_gap 904-937, the seeds at 1300-1313, the symmetric lower seed at 1360-1364, the Bruns gap at 888-902 / 1348-1355, and delta from the new center at 1357 and 1370-1373. One imprecision: the text said counts are tried 'at P and then at 2P and 4P', but the code moves to 2P and 4P only while a count is undetermined (922-927). P was also used without a pointer. Whil → Changed to 'Counts are tried at the precision $P$ of Section~\ref{sec:5.5} and, while undetermined, at $2P$ and $4P$;'
   - candidates-5/residual-2: B=T+64 with T the current pass precision; weight-driven recertification scales: Mostly correct (1397-1398; all-root raise 1428-1432 certifies at P+64). The single-root clause 'refines the candidate at B'-64' is too strong. The code refines only if Bn-64 > cur (1539). In the +64 ladder step and in small deficit steps the candidate is not refined; it gets only the one correction at B' (extra_step 391-396). → Changed to 'refines the candidate at $B'-64$ if its precision is lower, corrects it once at $B'$, and recertifies with $B=B'$'
   - rounding-4: b_1 not in the cluster allowance; example n=10, alpha=0, beta=-1+10^-300 fails at d=200, succeeds at d=100: I reproduced the example on the scratch build: d=200 gives DIGITS_NOT_CERTIFIED with root[9], rc=1; d=100 gives COMPLETE_ENCLOSURE, rc=0. While I reviewed, the v04 chunk changed twice. It first carried the same example, which made v05 a duplicate, and I briefly replaced v05's example with a pointer. Then v04 removed the example and now says '$b_1$ enters only through $e_\tau$ (Section 5.10)'. That → Restored the example in §5.10, since v04 now refers to §5.10 for it. Reworded the opening to 'Because a small $b_1$ does not raise the cluster allowance of Section~\ref{sec:5.3}, these rounds may not suffice for the adjacent extreme node when $\alpha$ or $\beta$ is extremely close to $-1$; for example, ...' (fixes a missing space that my interim edit had left as well).

### v06 — §6–8

1. **Section 8, first paragraph after display (77) (Graeffe identity), start of the paragraph beginning 'The roots of g are the squares of the roots of f.'** — findings cross_doc-6
   - Editor's text (final wording: see the word diff): {\emergencystretch=2em Here and in Appendix~\ref{sec:A}, $a_k$ and $b_k$ denote polynomial coefficients, not the Jacobi-matrix entries of~\eqref{eq:30}. The roots of $g$ are the squares of the roots of $f$. Pairing unequal indices gives ...
   - Grounding: Article-internal notation check, no code claim involved. Eq. (30) (chunk v04, Sec. 5.2) defines the Jacobi-matrix diagonal a_0,...,a_{n-1} (with a_0=(beta-alpha)/(s+2)) and off-diagonals b_k. Eq. (77) reuses a_k, b_k for Graeffe coefficients with a_0=1, which is the clash the verifier confirmed. Appendix A (chunk v10, eq. A.1) uses a_k^{(r)} as the Graeffe coefficients of (77), so renaming them only in this chunk would break Appendix A. A disambiguating sentence in the style v5 already uses in Sec. 5.1 ('In this section beta denotes the second Jacobi parameter, not the endpoint exponent used i…

   Reviewer adjustments:
   - Section 8, after display (77): added the sentence 'Here and in Appendix A, a_k and b_k denote polynomial coefficients, not the Jacobi-matrix entries of (30).' (finding cross_doc-6): The idea is right, in scope and in v5's voice. It mirrors the existing Sec. 5.1 remark 'In this section beta denotes ... not ...'. It checks out: (30) in v04, lines 25-28, defines the Jacobi diagonal a_0..a_{n-1} and off-diagonals b_k, while (77) reuses a_k (with a_0=1) and b_k for Graeffe coefficients. The labels eq:30 and sec:A both exist (v04:25, v10:3). One factual problem: the sentence says b → I reworded the sentence to 'Here $a_k$ and $b_k$, like $a_k^{(r)}$ in Appendix~\ref{sec:A}, denote polynomial coefficients, not the Jacobi-matrix entries of~\eqref{eq:30}.' It now names the Appendix A symbol that is actually used. I recompiled tests/v06_test.tex to build/v06-review/v06_test.pdf and rendered p.4 (scratchpad/agents/align/v06-review/rev-p04.png). The sentence sets cleanly in two line

### v08 — §9.4, Table 5

1. **§9.4 'Build and regression tests', after the exact-verifier counts (orig. p.23)** — findings gap-checker-5
   - Editor's text (final wording: see the word diff): ...and 112 weight runs without failure. Of the 336 weights in these runs, the 168 with closed-form normalization were decided exactly through Szegő's formula; the other 140 complete-rule weights were checked only through normalized moments, and 28 selected-node weights only for format and index. The evidence tooling has 139 unit tests.
   - Grounding: tests/verify_adversarial.py:131-196 (check_weights: Szegő value check only when weight_constants returns mu; normalized-moment check gated by len(parsed)==n; otherwise format/index only); results/2026-10-07-windows/verify-adversarial-5fb6e43.json: weights.runs 112, weights_checked 336, weights_decided_here 168. 28 = 2 non-closed-form pairs x 2 digit settings x 7 single-node runs; 140 = 336-168-28.
2. **§9.4 'Native results', first paragraph** — findings empirical-9
   - Editor's text (final wording: see the word diff): requests through $10^4$ digits occur in separate smaller-order cases
   - Grounding: windows/native-results.json: only gen-50-k0-d10000 uses -d 10000; others are d=1000 (three cases) and d=5000 (gen-100-k0-d5000).
3. **§9.4 'Native results', end of paragraph** — findings evidence-11
   - Editor's text (final wording: see the word diff): Repeated output was identical apart from timers. The Windows matrix was recorded in two checked runs of the same executable, 36 cases and four added after review; the Linux reproduction below ran all 40 together.
   - Grounding: results/2026-10-07-windows/native-results.json summary.cases=36 (generated 11:11Z); results/2026-10-07-windows-extra/native-results.json summary.cases=4 (13:01Z, --cases tie-n2-k1-d1-refl,hard-alpha-2e5-k0-d20,fail-bruns-k-B1,natural-fail-huge-alpha), same SHA 8db53f0b...; reproducibility/README.md (v1.0.1) line 82 'The 4 cases added after review'; results/2026-10-07-linux/native/native-results.json cases=40.
4. **§9.4 'Independent reference check', first sentence (only the §9.4 part of these findings)** — findings comparisons-12, gap-citations-5
   - Editor's text (final wording: see the word diff): ...weight formula, and gamma implementation; it ran under Python 3.14.0 with python-flint 0.9.0 (FLINT 3.6.0). It evaluates...
   - Grounding: windows and windows-extra native-results.json environment: python 3.14.0, flint {python_flint 0.9.0, flint 3.6.0}; reproducibility/README.md at v1.0.1 line 99 'Python 3.14.0, python-flint 0.9.0 (FLINT 3.6.0)'.
5. **§9.4 'Independent reference check', weight formula and following sentence** — findings gap-citations-11
   - Editor's text (final wording: see the word diff): Szegő's formula \cite{r33}, Eq.~(15.3.1), gives the unnormalized weight: [...] The derivative is evaluated through the $(\alpha+1,\beta+1)$ family \cite{r5}, Eq.~18.9.15, and gamma values through Arb, rather than through node products, eigenvector bounds, or MPFR log-gamma.
   - Grounding: r33 = Szegő, Orthogonal Polynomials (v10 bibliography); displayed formula is Szegő (15.3.1) with Γ(n+1)=n!; d/dx P_n^{(α,β)} = ½(n+α+β+1)P_{n-1}^{(α+1,β+1)} is DLMF 18.9.15 (r5 = DLMF), matching the chunk's existing citation style '\cite{r5}, Eq.~18.9.2'.
6. **§9.4 'Independent reference check', after 'Failure cases are checked only for the weaker statements their statuses assert.'** — findings gap-checker-4
   - Editor's text (final wording: see the word diff): When the program names only the first five undecided entries of a kind and reports the rest only by their number $K$, the unnamed entries cannot be attributed individually, and the checker only bounds their misroundings by $K$; in Table~\ref{tab:5} this occurs once, in the DNC run, where all 15 unnamed entries are weights without a rounding claim.
   - Grounding: main.cpp:1640-1648 (nodes) and 1650-1659 (weights): first 5 undecided named, then '... and %lu more'; arb_reference.py:989-1008 (rounding_mode 'tail', rounding_result) and 1382-1385 (fail only if tail_fail > more); results/2026-10-07-windows/runs/fail-digits-B70.stderr.txt names weight[0..4] then '... and 15 more' (20 weights, so all 15 unnamed are uncertified); grep shows no other run with an undecided-digit tail.
7. **§9.4 'Across Table 5 ...' paragraph** — findings empirical-1, gap-checker-1, evidence-7, gap-checker-3, cross_doc-10, empirical-3, evidence-3, gap-checker-2
   - Editor's text (final wording: see the word diff): comprising 20,369 index proofs, 39,726 rounding decisions, and 39,751 radius containments. The rounding decisions include those 15 unnamed DNC weights, five of which are not correctly rounded, as their status permits; all 39,711 decimals carrying a rounding claim were confirmed. Of the containments, 14 in four weak-status runs establish only that the interval contains some zero. There were 526 additional comparisons with Arb's dedicated Gauss--Legendre routine \cite{r23}, at no more than 432 bits; the checker's highest working precision, 33,505 bits, occurred in the $d=10^4$ case. No checked claim failed.
   - Grounding: Recomputed from windows + windows-extra native-results.json: totals node_index_proofs 20,369, rounding_checks 39,726, radius_checks 39,751, legendre_arb_checks 526. fail-digits-B70: rounding_checks 33 (18 claimed nodes + 15 tail weights), notes list weight[5],[6],[7],[10],[19] 'not correctly rounded, counted against the 15 unnamed...'; failures [] in every case, so 39,726-15 = 39,711 claimed decisions all confirmed. Weak runs with idx 0: fail-complete-B1 rad 7, fail-index-k-B1 1, fail-bruns-k-B1 1, natural-fail-huge-alpha 5 = 14 (arb_reference.py check_some_zero); 20,369+14+19,368 = 39,751. Le…
8. **§9.4 'Normalization sweep', second paragraph** — findings evidence-6, normalization-6
   - Editor's text (final wording: see the word diff): seven with $\alpha+\beta+1<0$
   - Grounding: results/2026-10-07-windows-sweep/normalization-sweep.json summary.lngamma_features: 's+1<0' cases 7, 's+1=0' cases 6 (+1 closed-pi, (-1/2,-1/2)); closed forms cannot have s+1<0.
9. **§9.4 'Cost and resource behavior', last paragraph** — findings evidence-8, residual-3
   - Editor's text (final wording: see the word diff): ...failure returned exit code 1 and correctly retained only the claims their statuses assert: indexed enclosures and the digits not reported as undecided for DNC and WNC, and inclusion of some zero for the other four. In the natural failure the five zeros lie within about $2\times10^{-200}$ of the origin, whereas the radius $\rho$ of~\eqref{eq:42} exceeds $2^{-B-1}$ whenever no $Sb_i$ is an integer; at the selected $B=617$ this floor is about $9\times10^{-187}$, and the printed radius $2.47\times10^{-186}$ cannot separate the zeros.
   - Grounding: main.cpp:20-28 (radius bounds the indexed zero for certified, DNC and WNC statuses; after NC/SF/BSF each interval only contains some zero) and 1550-1559 (status selection); check results: fail-digits-B70 20 index proofs/33 rounding, fail-weights-B115 25/46. Floor: with U_i-L_i=1 (eq. 40, v04), E_i >= (|V_{i-1}|+|V_{i+1}|)/2, so S_r >= (2S_v-V_0^2-V_{n-1}^2)/4 >= S_v/4 and rho=(isqrt(S_r)+1)/(S isqrt(S_v)) > 1/(2S) = 2^{-B-1} with S=2^B (v04 eq. 42). results/2026-10-07-windows-extra/runs/natural-fail-huge-alpha.stdout.txt: B=617, all centres 0, radius <= 2.47e-186, NOT_CERTIFIED; 2^-618 = 9.19e…
10. **§9.4 'Linux reproduction'** — findings evidence-4
   - Editor's text (final wording: see the word diff): The 139 tooling tests included three skips, the tests that run the pinned executable from its default Windows build path.
   - Grounding: reproducibility/test_arb_reference.py (v1.0.1) lines 27-28 (EXE defaults to C:/Users/rezoc/CLionProjects/JacobiRoots-5fb6e43/build-release/JacobiRoots.exe unless JACOBI_EXE) and 784 (skipUnless(HAVE_FLINT and os.path.exists(EXE)) on class TestWithExecutable); .github/workflows/reproduce.yml at v1.0.1 line 47 runs unittest without JACOBI_EXE; Linux workflow-run.log 'OK (skipped=3)'.
11. **tests/v08_test.tex (test wrapper only)** — findings 
   - Editor's text (final wording: see the word diff): \expandafter\gdef\csname r@eq:42\endcsname{{42}{}{}{}{}} added inside the existing \makeatletter block
   - Grounding: Test-only stand-in so the new \eqref{eq:42} (label defined in chunk v04, §5.4) renders as (42) in the standalone build; same pattern as tests/v06_test.tex.

   Reviewer adjustments:
   - gap-checker-4: new sentence on '... and K more' tails, ending 'in Table 5 this occurs once, in the DNC run': 'This occurs once' is wrong. A '... and K more' tail also appears in fail-complete-B1 (NC): its stderr names root[0..4] and then '... and 1 more', and the checker note reads 'stderr names 5 node(s) without a rounding claim and 1 more not named'. That run is weak-status and has rounding_checks 0, so the tail bound matters only in the DNC run. The rest of the sentence is correct: main.cpp:1640-1659  → Changed 'this occurs once, in the DNC run, where' to 'this affects only the DNC run, where'.

### v09 — §9.5–11, Tables 6–7

1. **§9.5, first paragraph (after the description of route S)** — findings comparisons-12, gap-citations-5
   - Editor's text (final wording: see the word diff): ... and encloses the weight without using \JR{} output. All three routes ran under Python 3.14.0 with python-flint 0.9.0, which bundles FLINT 3.6.0. All 32 comparison cases agreed digit for digit for every requested node and weight.
   - Grounding: v1.0.1:reproducibility/results/2026-10-07-windows-compare/compare-arb.json environment {python: 3.14.0, python_flint: 0.9.0, flint: 3.6.0}; compare-arb.md line 5 of both the compare and compare-single reports ('Python 3.14.0, python-flint 0.9.0 (FLINT 3.6.0)'); v1.0.1:reproducibility/README.md:15-16 and 99. The sentence makes the closing claim 'confined to the named release versions' (§9.5, last paragraph) true without changing it.
2. **Table 6 caption** — findings comparisons-14, cross_doc-11
   - Editor's text (final wording: see the word diff): S*: user-written selected-node Arb route. Process columns include ... the kernel column excludes exact rounding decisions. All times are formatted from the saved comparison reports by the release's \texttt{paper\_tables} utility. S* rows were collected under concurrent load and are exploratory.
   - Grounding: Removes the stray italics so the caption is upright, and labels the rows 'S*' as the table body does; the closing sentence now explains the star. I regenerated Table 6 with v1.0.1:reproducibility/paper_tables.py ('compare' mode, README line 93) from the two saved compare-arb.json reports. All 32 rows match the article's JR process / Alt. process / Alt. kernel (=compute) values exactly. README line 27: paper_tables 'Formats the article's compact Tables 5 and 6 ... no number is typed by hand'. This also matches §9.7's 'The release's paper_tables utility formats their saved reports'.
3. **§10, third paragraph, after 'exponent caps affect the practical scope.'** — findings gap-headline-3
   - Editor's text (final wording: see the word diff): ... exact midpoint work, and exponent caps affect the practical scope. With weights requested, the cap on $\mu_0$ alone refuses $\beta=0$ with $\alpha$ above about $1.68\times10^{7}$, whereas root-only runs have no such cap. ... In particular, ...
   - Grounding: main.cpp:682-686 (W_EXP_MAX = 2^24, exp_capped). main.cpp:1255-1266: the mu_0/K' range check runs only under want_w and refuses with exit 2 before any root is computed. For beta=0, mu_0 = 2^{alpha+1}/(alpha+1), so log2 mu_0 = alpha+1-log2(alpha+1) exceeds 2^24 from alpha = 16777240 on (computed). Scratch build: -n 5 -a 16000000 -b 0 -d 10 -w -q gives COMPLETE_ENCLOSURE, exit 0. -a 17000000 -w gives '-w: the weights are out of range for these parameters', exit 2. -a 17000000 without -w gives COMPLETE_ENCLOSURE, exit 0. The cap itself is already stated in v5 §6 (chunk v05, line 16), so only the …
4. **§10, third paragraph (continuation of the same insertion)** — findings gap-headline-4
   - Editor's text (final wording: see the word diff): For $\alpha=0$, $\beta=-1+10^{-300}$, $n=2$, a node remained undecided at $d=200$ (\texttt{DIGITS\_NOT\_CERTIFIED}) but certified at $d=30$; conversely, the natural $\alpha=10^{400}$, $\beta=\alpha+1$ failure at $d=20$ certifies at $d=100$.
   - Grounding: Following the verifier's corrected statement: the beta-near--1 regime is the undocumented one, and the limitations should say that a higher d can succeed where a lower d fails. Scratch build: -n 2 -a 0 -b -0.(300 nines) -d 200 -q gives DIGITS_NOT_CERTIFIED, exit 1, with 'root[1]: the certified enclosure (radius 1.12e-195 ...) does not fix decimal 200'; the same at -d 30 gives COMPLETE_ENCLOSURE, exit 0. -n 5 -a 10^400 -b 10^400+1 -d 20 -q gives NOT_CERTIFIED, exit 1 (this is Table 5's natural case, chunk v08 line 92: n=5, d=20, NC). The same at -d 100 gives COMPLETE_ENCLOSURE, exit 0, with or …
5. **§10, third paragraph (end of the same insertion, before 'In particular,')** — findings gap-recheck-7
   - Editor's text (final wording: see the word diff): Absolute decimal places can also print a node within $10^{-d}/2$ of an endpoint as $\pm1$.
   - Grounding: Nodes use d places after the decimal point with half-away-from-zero rounding (v5 §6, chunk v04 line 19). Scratch build: -n 5 -a 0 -b -1+10^-35 -d 30 -w gives COMPLETE_ENCLOSURE, exit 0, and prints root[4] = -1.000000000000000000000000000000 (radius <= 8.01e-37), a correctly rounded node equal to the endpoint.

   Reviewer adjustments:
   - §10: β=-1+10^-300 example (DIGITS_NOT_CERTIFIED at d=200, certified at d=30) and the natural α=10^400, β=α+1 failure at d=20 certifying at d=100 (gap-headline-4): The β-near--1 sentence was too general. In the scratch build, n=2, α=0, β=-1+10^-300, d=200 gives DIGITS_NOT_CERTIFIED (exit 1, 'root[1]: ... radius 1.12e-195 ... does not fix decimal 200') only for a root-only run. With -w, the same parameters at d=200 give COMPLETE_ENCLOSURE, exit 0, because the weight path refines nodes. The unqualified sentence suggested that d=200 fails for this input in gene → Changed 'a node remained undecided at $d=200$' to 'a node of a root-only run remained undecided at $d=200$'.

### v10 — Appendices, declarations, references

1. **References, entry [3] (JacobiRoots software reference)** — findings cross_doc-8
   - Editor's text (final wording: see the word diff): R. Chikashua, \emph{JacobiRoots: Certified general Jacobi roots and Gauss--Jacobi weights, version 1.0.1}. (2026). Evidence tag \texttt{v1.0.1}, commit \texttt{7522b27d9b113e0a357036d866b3becbc8208d37}; C++ source identical to commit \texttt{5fb6e439a5d1d2f905da6b1332611cdf3faa51b9}. Accessed: Oct. 07, 2026. [Online]. Available: \url{https://github.com/rezochika/JacobiRoots/tree/v1.0.1}
   - Grounding: `git rev-parse v1.0.1^{commit}` = 7522b27d9b113e0a357036d866b3becbc8208d37 (the annotated tag object is 93f1456...); `git log -1 --format=%H 5fb6e43` = 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9; `git diff --stat 5fb6e43 v1.0.1 -- main.cpp CMakeLists.txt` is empty (identical C++ source); reproducibility/README.md lines 8-9 state that main.cpp and CMakeLists.txt are identical to 5fb6e439...; the wording follows v5's own Data and code availability sentence. The §5.1 claim '(full hash in the software reference) [3]' (chunk v04) is now true and needs no change there.
2. **References, entry [25] (FLINT)** — findings comparisons-12, gap-citations-5
   - Editor's text (final wording: see the word diff): The FLINT Team, \emph{FLINT: Fast library for number theory, version 3.6.0}. 2026. Python bindings python-flint 0.9.0. Available: \url{https://flintlib.org}
   - Grounding: v1.0.1:reproducibility/README.md lines 15-16 ('python-flint 0.9.0 ... which bundles FLINT 3.6.0') and line 99 ('Python 3.14.0, python-flint 0.9.0 (FLINT 3.6.0)'); reproducibility/results/2026-10-07-windows-compare/compare-arb.md line 5 'Environment ... Python 3.14.0, python-flint 0.9.0 (FLINT 3.6.0)'. The version goes in the title, as v5 does for [3]; the year 2026 was already there and matches the FLINT 3.6.0 release date cited by the verifier (2026-06-29).
3. **References, entry [40] (GMP)** — findings gap-citations-5
   - Editor's text (final wording: see the word diff): T. Granlund and The GMP Development Team, \emph{GNU MP: The GNU multiple precision arithmetic library, version 6.3.0}. 2023. Available: \url{https://gmplib.org}
   - Grounding: reproducibility/README.md line 98 ('static GMP 6.3.0 and MPFR 4.2.2'). The v5 body already says GMP 6.3.0 for both the Windows build (chunk v08 line 7) and the Linux run (v08 line 155). GMP 6.3.0 was released in 2023, and designed ref [17] also gives '2023 ... Version 6.3.0'.
4. **References, entry [45] (mpmath)** — findings gap-citations-5
   - Editor's text (final wording: see the word diff): The mpmath Development Team, \emph{Mpmath: A python library for arbitrary-precision floating-point arithmetic, version 1.3.0}. 2023. Available: \url{https://mpmath.org}
   - Grounding: v5's own Table 4 caption (chunk v07 line 72) gives 'mpmath 1.3.0' as the formulation-audit environment. mpmath 1.3.0 was released in March 2023 (PyPI); the version installed locally also reports 1.3.0. The finding's suggested fix gives the same version and year.
5. **References, entry [37] (Parlett)** — findings gap-citations-7, residual-6
   - Editor's text (final wording: see the word diff): B. N. Parlett, \emph{The symmetric eigenvalue problem}. Philadelphia, PA: Society for Industrial and Applied Mathematics, 1998. doi: 10.1137/1.9781611971163.
   - Grounding: The publisher of DOI 10.1137/1.9781611971163 (1998 SIAM Classics reprint) is the Society for Industrial and Applied Mathematics, Philadelphia, as both verifiers confirm and designed [23] states ('SIAM, Philadelphia'). The ';' was a BibTeX and-splitting artifact. 'City, ST: Publisher, year' follows v5's style in [9] and [33].

## Assembly and cross-draft consistency fixes

- v05.tex §5.10 (line 102): the beta-near--1 example said that n=10, alpha=0, beta=-1+10^-300 'ends with DIGITS_NOT_CERTIFIED at d=200 but succeeds at d=100'. Changed it to 'a root-only run with n=10, ...'. Scratch-build check: '-n 10 -a 0 -b -0.(300 nines) -d 200 -q' gives exit 1 DIGITS_NOT_CERTIFIED. The same run with -w gives exit 0 COMPLETE_ENCLOSURE, because the weight path refines the nodes. '-n 10 -d 100' gives exit 0 both with and without -w. Without the qualifier the sentence claimed a failure that does not happen when weights are requested. This is the same issue the v09 reviewer found.
- v09.tex §10 (line 138): the limitation sentence used a different example of the same regime (n=2, certified at d=30). It now repeats the §5.10 example: 'n=10, a node of a root-only run remained undecided at d=200 (DIGITS_NOT_CERTIFIED) but certified at d=100 (Section 5.10)'. Both chapters now state one identical, verified fact. Scratch build: n=10 d=200 root-only gives exit 1 DNC, and n=10 d=100 gives exit 0. The n=2/d=30 facts (n=2 d=200 gives DNC, n=2 d=30 gives CE) were also true but are no longer needed.
- v08.tex §9.4 'Independent reference check' (line 101): 'it ran under Python 3.14.0 with python-flint 0.9.0 (FLINT 3.6.0)' became 'on Windows it ran under Python 3.14.0 ...'. The same section's Linux reproduction says the checker also ran there under Python 3.12. The unqualified sentence contradicted that. Source: reproducibility/README.md at v1.0.1, line 99, gives the Windows machine with Python 3.14.0 and python-flint 0.9.0 (FLINT 3.6.0).
- Checked and consistent, no edit needed: (1) The precision P is defined in §5.5 (v04) before its uses in §5.6 (P,2P,4P,8P) and §5.9 (P, then 2P and 4P); main.cpp:907-908 doubles the precision at most twice. (2) B=T+64 per pass is stated identically in §5.4 (v04) and §5.10 (v05). (3) The ±2^24 cap and the refusal match across the abstract, Table 1, §5.7, Algorithm 4 and §10 ('about 1.68e7' for beta=0 with -w). (4) Exit codes: only §5.10 lists them; §9.4 says 'exit code 1' for failures, which agrees. (5) The FLINT 3.6.0 / python-flint 0.9.0 versions agree in §9.4, §9.5 and ref [25]. (6) Ref [3] now holds both full hashes, matching §1 'fixed commit [3]', §5.1 '(full hash in the software reference)', §9.7 and the Data availability statement. (7) The rho > 2^-B-1 floor is stated with '>' in both §5.4 and §9.4; 2^-618 is about 9.1e-187, matching '9e-187'. (8) Checker counts: 20,383 + 19,368 = 39,751 containments; 39,726 - 15 = 39,711; 168 + 140 + 28 = 336. The abstract and §11 counts agree with §9.4. (9) Order of first use: m_G (§2) comes before Prop. 5; varrho is defined at (27); vartheta, e(x), e_tau, trunc, isqrt, g_u/g_d, l_x and p are each defined where introduced; B in §5.3 points forward to §5.4. DNC and WNC are defined in the Table 5 caption, which precedes their use in the text.
- (cross-draft) v5/chunks/v05.tex (Sec. 5.8, selected-weight gap search): v5 said the search 'fails when a half-width falls below 4rho', but the designed draft (Sec. 6.4 and Table 3) says it 'fails after the fifth count round, so it never proves a half-width below 4rho'. The code backs the designed version. In main.cpp:909-937 (sturm_gap), seeds are raised to at least 64rho (913-915), there are at most 5 rounds (for h=0..4, line 918), and a wrong or still-undetermined side is halved (932-933). The <4rho break at line 919 cannot trigger within those rounds, so with seeds above 64rho the search fails after five rounds even though no half-width is below 4rho. New v5 text: '... halves that side, up to four times, and the search fails after a fifth unsuccessful round of counts, so no half-width below $4\rho$ is ever proved.'

## Findings not applied

### Left for the authors (outside "align with the algorithm")

- **indexing-5: rename theta_{k+1} (Bruns angles) and m in Prop 5** (v02): Located in chunk v04. The §2 declaration was made robust instead: 'unsubscripted theta' holds whether or not v04 renames the angle.
- **candidates-8 (cross-draft symbol differences: g vs chi, tau as scale vs trial point, 0- vs 1-based pivots)** (v04): Each draft is internally consistent and matches main.cpp:255-262. Editing rule 2 requires keeping each draft's own notation, so cross-draft unification is out of scope.
- **evidence-11 (the 40-case Windows matrix was assembled from two runs of the same executable, 36 + 4 cases)** (v07): Located in another chunk. The disclosure belongs with the description of Table 5 in §9.4 'Native results' (chunk v08.tex). Table 5 and its text are not in v07, and v08.json lists the same finding.
- **gap-headline-4 — native-matrix addition of a beta-near--1 case** (v09): This is an optional change to the repository's test matrix, not article text. The repository is read-only and the change is out of scope.

### Not applicable in that section (handled elsewhere, already correct, or invalid on re-check)

- **cross_doc-6** (v01): Located in other chunks: the §2 notation paragraph (v02), Prop 5 / (51)-(53) / (27) / (42) etc. (v04-v06). Nothing in pages 1-4 of this chunk uses m, rho, eta, L, a_k or beta in the clashing senses.
- **indexing-5** (v01): Located in other chunks: §2 notation paragraph (v02) and Proposition 5 / eqs. (43)-(45) (v04). No occurrence in this chunk.
- **cross_doc-8** (v01): The defect is in reference [3] (v10, bibliography) and the '(full hash in the software reference)' remark in §5.1 (v03/v04). The in-chunk mentions ('at a fixed commit [3]' in §1 and 'implementation commit 5fb6e439a5d1 [3]' in §1.2) become correct once [3] carries the full hash, so they need no chang
- **gap-headline-3 (parameter-level threshold and §10 caveat)** (v01): The translation of the cap into parameter terms (for beta=0 refusal starts at alpha = 16777240, i.e. about 1.68e7, confirmed on the scratch build for both all-roots and -k 0) belongs to the limitations section §10 (v09), not to the abstract or Table 1; left to that chunk to keep the abstract short.
- **cross_doc-6 (Prop 5 m -> m_G; product index m in (51)-(53); rho in (27)/(42)/(74); eta_epsilon in (24); Graeffe a_k/b_k in (77); Theorem 9 d, J, S_k, T_k)** (v02): Located in other chunks (v03 eq.24, v04 Prop 5/(40)/(27?), v05 (51)-(53), v06 (74)/(77)/Theorem 9). The verifier also judged eta_epsilon and Theorem 9's local symbols to be ordinary local notation. Since §2 makes no claim about rho, Graeffe a_k or d/J/S/T, no §2 change is needed for them.
- **cross_doc-6: beta remark in §5.1 vs §4's beta_w** (v02): Invalid on re-check (verifier): §4 writes beta_w, so the §5.1 remark is accurate. In any case it lies in chunk v04, not here.
- **indexing-5: Sturm argument t in (43)-(44)** (v02): Already satisfied: §2 itself declares N(t) a Sturm count, so t as the Sturm argument fits (verifier). No change.
- **cross_doc-6 (eta_epsilon cutoff in eq. (24))** (v03): The verifier rules that the subscripted eta_epsilon is ordinary local notation (the cutoff family is defined in place inside the proof of Lemma 3). The genuine defects are the §2 statements about m and L, which are in other chunks. No rename was made.
- **cross_doc-6 (beta_w versus beta remark)** (v03): The verifier confirms that §4.3 writes the exponent as beta_w and explicitly separates it from the Jacobi beta of §5, so it is consistent. No change is needed.
- **cross_doc-6 (m in Prop 5 and (51)-(53); L_i, Graeffe a_k/b_k, Theorem 9 d/J/S; §2 notation paragraph)** (v03): These locations are in other chunks (v02 §2 paragraph, v04/v05/v06, etc.), not in v03.
- **cross_doc-8** (v03): It is located in §5.1 (v04.tex line 5, 'full hash in the software reference') and in ref [3] (v10). §5.1 starts on original p.9 but belongs to chunk v04. Nothing in v03 refers to the commit or to [3].
- **interface-6** (v03): The parameter-syntax sentence is in v5 §5.1 (v04.tex line 19, 'parses integer, rational, and finite-decimal parameter strings'), which is in chunk v04, not v03.
- **indexing-2 / selected_weight-3 (gap-search seeds, 64rho floor, halvings, P/2P/4P, symmetric smallest-node proposal)** (v04): Applied by the v05 chunk in §5.9, where selected_weight-3's suggested fix puts it. I first added the same sentences to §5.5, then removed them to avoid duplicating v05's text. The part located here, defining the base count precision P that v05's 'base count precision P' relies on, is applied in §5.5
- **rounding-4 (beta extremely close to -1: allowance excludes b_1; DNC example)** (v04): The v05 chunk added the regime and the verified example (n=10, alpha=0, beta=-1+10^-300: DIGITS_NOT_CERTIFIED at d=200, COMPLETE_ENCLOSURE at d=100; I reproduced both on the scratch build) to §5.10. In §5.3 I only state the exact allowance rule and that b_1 enters only through e_tau, with a pointer 
- **cross_doc-8 (full hash 'in the software reference' but [3] lacked it)** (v04): Located in reference [3] (chunk v10), which now carries the full source commit 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9 and the evidence tag commit. The §5.1 wording '(full hash in the software reference)' is therefore correct and left unchanged.
- **gap-citations-7 / residual-6 (Parlett [37] publisher garbled)** (v04): The bibliography is in chunk v10, which has already corrected the publisher to 'Society for Industrial and Applied Mathematics'. The '[37, Ch. 4]' locator in the Lemma 4 proof is supported per the verifier. The optional sharpening to Thm. 4.5.1 was not applied because I could not check it against th
- **cross_doc-6 (other overloaded symbols: rho in (27)/(74), eta_eps, L_i/U_i, Graeffe a_k/b_k, Theorem 9 d/J/S/T, m in (51)-(53))** (v04): Only the m = floor(n/2) clash in Proposition 5 is in this chunk; it is fixed (m_G). L_i/U_i in (40) is kept: v02 now restricts the §2 'L' convention to the unsubscripted symbol, and renaming to l_i/u_i would collide with the eigenvectors u_j. The other symbols are in chunks v03, v05, v06, v08 and v1
- **cross_doc-5** (v05): Located in other chunks: the missing definition of P belongs to §5.5/§5.6 and the B forward reference to §5.3/§5.4 (chunk v04). The §5.10 statement B = T+64 in this chunk is correct and is kept (only clarified per candidates-5).
- **indexing-v1** (v05): Location §5.5/§5.6 (chunk v04): P is to be defined where the counts first appear. The new §5.9 text uses P, 2P, 4P and relies on that definition.
- **rounding-1** (v05): Same as indexing-v1: the P definition belongs in §5.5/§5.6 (chunk v04).
- **residual-1** (v05): Location §5.4 after eq.(38) (chunk v04): the recurrence precision Tc = prec+64 with round-to-nearest (main.cpp:409-411). The §5.10 part (B = T+64) is already stated in this chunk.
- **rounding-2** (v05): Located in §5.6 (chunk v04): exact-fallback size gate.
- **rounding-3** (v05): Located in §5.6 / Algorithm 3 (chunk v04): printed decimal for an undecided node.
- **indexing-5** (v05): Located in §5.5 (Prop 5 m = floor(n/2), Bruns angles θ) (chunk v04). Only the m-as-product-index part of cross_doc-6 lies in this chunk and was applied.
- **cross_doc-6 (parts outside §5.8)** (v05): Other symbol overloads (ρ in (27)/(74), η_ε, L_i, Graeffe a_k/b_k, Theorem 9 symbols, Prop 5 m, §2 paragraph) lie in chunks v02/v03/v04/v06/v10. In this chunk only the product index m in (51)-(53) clashed. η in (57) is the local use §2 announces, and ρ here is the residual radius of (42), so neither
- **rounding-4 (formula part)** (v05): The suggested '½·log2(1/(β+1)) extra bits' / 'β+1 < 10^-d' heuristic did not hold on re-check: β = -1+10^-300 succeeds at d = 100 but fails at d = 200. So only the documented regime with a concrete reproduced example was added, and no formula or -B remedy (-B 3000 still gave DIGITS_NOT_CERTIFIED in 
- **residual-2 (summary B field)** (v05): v5 does not define the summary line's bits=/B= fields, so there is nothing to correct there. The B used for weight-driven recertification was added in §5.10.
- **cross_doc-6: rename rho in (74) to epsilon** (v06): Renaming would create a new clash inside this chunk, because epsilon in {0,1} is the parity bit of (78) in Sec. 8, and v08 and Appendix A also use epsilon. rho in (74) is the certified radius about the reported value v (|c(theta)-v|<=rho). That is the same role rho has as the residual or enclosure r
- **cross_doc-6: rename the Graeffe coefficients a_k, b_k in (77) (e.g. c_k, g_k)** (v06): Appendix A (chunk v10, eq. A.1) uses a_k^{(r)} for these same coefficients, and v10 has no cross_doc-6 entry, so a rename here alone would make (77) and Appendix A inconsistent. c_k is also already taken by (67) and Sec. 7.1. I resolved the overload with a disambiguating sentence instead (see change
- **cross_doc-6: rename Theorem 9's d, J, S_k, T_k (e.g. Delta_E, A, M_k, N_k)** (v06): The verifier ruled these to be ordinary local notation ('Some reuses (Theorem 9's local symbols ...) are ordinary local notation'). Every one of them is defined inside the theorem statement (d=det E, J=adj E, S_0=J), and Proposition 8 and Algorithm 6 refer to them consistently. Renaming would touch 
- **cross_doc-6: m in (76), L in (65), eta in Sec. 7.1** (v06): These already satisfied the Sec. 2 notation paragraph. m is declared local to (1), (76) and Sec. 9.6, L is the denominator-clearing multiplier exactly as in (65), and Sec. 2 says Sec. 7 uses eta for its parameter-error bound, which is how (73) uses it.
- **cross_doc-6: Sec. 2 notation paragraph, Prop 5 m=floor(n/2), (51)-(53) product index m, (27) spectral radius rho, (40) L_i/U_i, eta_epsilon cutoff** (v06): These are in other chunks (v02, v03, v04, v05), so I did not touch them here.
- **gap-checker-5 (adversarial verifier value-checks only 168 of 336 weights; 28 selected-node weights get only format checks)** (v07): Located in another chunk. The v5 text it concerns ('it completed 248 runs, 708 root checks, 62 reflection checks, and 112 weight runs without failure') is in §9.4 'Build and regression tests', which is chunk v08.tex, not v07 (§9.1-9.3). v08.json lists the same finding. The finding also says this is 
- **empirical-9 ('requests of 10^4 digits occur in separate smaller-order cases': only one run uses -d 10000)** (v07): Located in another chunk. The sentence is in §9.4 'Native results' (chunk v08.tex, 'The complete-rule maximum is n=10^4; ... requests of 10^4 digits occur in separate smaller-order cases'). Nothing in v07 contains it, and v08.json lists the same finding.
- **empirical-6** (v08): The verifier finds v5's '393 moment sum rules' consistent with its own μ0..μ4 wording; the unit mismatch ('87 moment inclusions' vs '393 complete-rule moment tests') is in the designed draft only. No v5 change needed.
- **comparisons-12 / gap-citations-5 (reference [25] version, GMP/mpmath versions in [40]/[45], §9.5 statement)** (v08): Located in other chunks: reference list is in v10 (r25 already reads 'version 3.6.0 ... python-flint 0.9.0' there), §9.5 is in v09. Only the §9.4 environment statement was applied here.
- **residual-3 (§5.4 remark after eq. (42))** (v08): The §5.4 part belongs to chunk v04; only the §9.4 explanation of the α=10^400 failure was applied here.
- **evidence-4 (three 'Windows-only' skips)** (v09): Located in §9.4 'Linux reproduction' (chunk v08, line 156: 'The 139 tooling tests included three Windows-only skips'), not in v09. Nothing of it is in this chunk.
- **gap-citations-5 — §9.4 Windows checker environment and versions in refs [25], [40], [45]** (v09): §9.4 is in chunk v08 and the bibliography is in chunk v10. Only the §9.5 comparison-environment part is applied here (see the change log).
- **comparisons-12 — FLINT version in reference [25]** (v09): The bibliography is in chunk v10. The §9.5 part is applied here.
- **gap-headline-3 — abstract and Table 1 qualification** (v09): The abstract and Table 1 are in chunk v01. Only the §10 parameter-level threshold is added here.
- **cross_doc-8 (stray period in 'version 1.0.1. (2026)')** (v10): This is a pure style change. 'Title. (Year).' is the IEEE online/software format used throughout v5's bibliography (see [5] too), so changing it would be bibliography reformatting beyond factual corrections, which the scope excludes.
- **gap-citations-7 (optional sharpening of the locator '[37, Ch. 4]' to '[37, Thm. 4.5.1]')** (v10): The finding marks it optional and the verifier says the Ch. 4 locator is supported. It is also in chunk v04 (proof of Lemma 4), not in this chunk.
- **comparisons-12 / gap-citations-5 (state 'Python 3.14.0, python-flint 0.9.0 (FLINT 3.6.0)' for the Windows checker and comparisons in §9.4/§9.5)** (v10): That text is in chunk v08/v09 (pp. 26-29), not in v10. Only the reference-list part ([25], [40], [45]) was applied here.

### Open points reported at assembly

- Ref [3] keeps the stray period in 'version 1.0.1}. (2026).' from the original. The v01 editor's note asked for it to be removed, but that is bibliography formatting, which is out of scope. Left for the author.
- The symbol B is overloaded, and this predates the edits: in §5.2 it is the beta numerator (beta=B/Q), and from §5.4 on it is the certificate scale (S=2^B). The new §5.6 growth formula uses l_B and explicitly says 'the integers A,B,Q of Section 5.2' right after §5.4's B=T+64. A reader can follow it, but renaming is an author decision.
- Optional: the new §9.4 sentence on the natural failure (rho > 2^-B-1, B=617) restates the §5.4 grid-floor argument. A cross-reference '(Section 5.4)' could be added; it was left out to keep the edits minimal.
- v07 observation, not covered by any finding: v07 line 97 calls the test suite's integer/half-integer comparison 'the closed-form normalization path'. The tests cover only a subset of that path, since mixed integer/half-integer pairs (main.cpp:33, 767-770) are not compared. Left to the author.
- Out of scope by user decision and untouched: overlap and cross-citation with the designed manuscript; Supplement S1; repository visibility, DOI, license, declarations and AI disclosure; restructuring v5's comparison section and its route-S timings (v5 stays tied to v1.0.1, and Table 6 S* rows remain exploratory).
- Page count went from 34 to 35 because of the added §5 text. Visual check of rendered pages 1, 3, 4, 9-17, 21, 24, 27-29, 31, 33 and 35 (agents/align/v5-assemble/r/) found no layout defects; the blank lower half of p.28 before the landscape Table 6 is the same as in the baseline. Nothing is committed: the edits to v5/chunks/v05.tex, v08.tex and v09.tex, like the chunk editors' earlier edits, remain in the working tree.

## Exact text changes (word diff of the LaTeX source; `[-removed-]{+added+}`)

```diff
diff --git a/v5/chunks/v01.tex b/v5/chunks/v01.tex
index 9532c9f..79172d9 100644
--- a/v5/chunks/v01.tex
+++ b/v5/chunks/v01.tex
@@ -13,7 +13,7 @@
\vspace{22.3pt}

{\large\bfseries Abstract\par}\vspace{-0.5pt}
This article connects orthogonal-polynomial boundary-value discretization with certified characteristic computation. Legendre trial functions yield rational banded Galerkin matrices. An endpoint correction produces finite-rank weighted matrix updates, with a trace lemma identifying the range in which the trial spaces conform to a closed Dirichlet energy space. The rational spectral pencil admits exact polynomial-coefficient computation and an even-parameter symmetry. For general rational Jacobi parameters $\alpha,\beta>-1$, \JR{} separates Newton candidates from exact dyadic residual inclusion, root identification, and correctly rounded decimal output. Gaussian weights are enclosed through complete-node products or a selected eigenvector and a proved spectral [-gap.-]{+gap when the binary exponents of the normalization constants lie within $\pm 2^{24}$; other weight requests are refused.+} An independent small-order reimplementation checks the certificate formulas. Native execution of the pinned C++ implementation comprises 40 runs, including complete rules through $n=10^4$, selected node--weight pairs through $n=10^7$, and, in separate cases, requests through $10^4$ digits. An Arb-based reference checker confirms 20,383 printed node values and 19,368 unnormalized weights with the guarantees asserted by each status. A 105-pair normalization sweep has 101 verified pairs and four correctly refused out-of-range pairs; correctness checks are reproduced on Linux. Comparisons distinguish dedicated Gauss--Legendre routines, generic complete-rule isolation, and a user-written selected-node route, with their timing boundaries stated explicitly. The contribution is a reproducible formulation and independently checked implementation, connected to the earlier variational and secular-equation constructions.

\textbf{Keywords:} Legendre--Galerkin method; general Jacobi polynomials; Gauss--Jacobi quadrature; weighted energy spaces; matrix pencil; exact residual; correct rounding; certified computation.

@@ -69,7 +69,7 @@ Generic FLINT all-roots route G \cite{r25}, \cite{r26} & Exact polynomial from r
User-written Arb route S (Section~\ref{sec:9.5}) & Rational Jacobi parameters in the implemented route & Sturm/ball root proof; Szeg\H{o} weight enclosure & A posteriori Sturm counts & User rounding loop; no general tie resolver in timed route & Yes; 12--19 passes in measured cases \\
MPSolve \cite{r27} & Polynomial or supported secular representation & Root inclusion discs; no Gaussian weights & Root/cluster inclusion, not the Jacobi index interface & No matched decimal node/weight interface assessed & Not assessed for this node--weight task \\
Earlier validated Gauss frameworks \cite{r28}, \cite{r29}, \cite{r30} & General weights or Jacobi / Legendre according to source; Cadiot: $\alpha,\beta>-1$ & Validated methods; Fousse also addresses binary correct rounding & From the respective validation construction & Output conventions depend on source & A matching selected rational-input interface is not established here \\
\JR{} (this work) & Exact rational [-$\alpha,\beta>-1$-]{+$\alpha,\beta>-1$; weights limited by normalization exponent caps $\pm 2^{24}$ (Section~\ref{sec:5.7})+} & Residual node inclusion; two weight-enclosure paths & Completeness, Sturm or supported Bruns predicates & Nodes: $d$ places; weights: $d$ significant digits; explicit unresolved states & Yes; linear arithmetic per pass; selected cases through $n=10^7$ \\
\bottomrule
\end{tabular}}
\endgroup
diff --git a/v5/chunks/v02.tex b/v5/chunks/v02.tex
index dc20e4b..27c4223 100644
--- a/v5/chunks/v02.tex
+++ b/v5/chunks/v02.tex
@@ -1,6 +1,6 @@
% Chunk v02: original pages 4-7, Sections 2 and 3, equations (1)-(15), Proposition 1, Algorithm 1.
\section{Polynomial identities, notation, and admissible spaces}\label{sec:2}
All one-dimensional integrals without explicit limits are over $[-1,1]$. The tensor-product domain is $\Omega=(-1,1)^2$. The modal indices $i,j$ are one-based; the root index $k$ in Section~\ref{sec:5} is zero-based. We use $N$ for the boundary-value truncation order, $n$ for a polynomial order or matrix dimension as stated locally, $\alpha,\beta$ for the independent Jacobi parameters in Section~\ref{sec:5} (and $a$ when they coincide), $\lambda$ for a Gegenbauer parameter, and {+an unsubscripted+} $\theta$ for the numerical value of the formal parameter $t$. The symbol $L$ {+without subscript+} denotes the denominator-clearing multiplier; $\mathcal{N}(t)$ is a Sturm count, and $\eta=1/\|v\|_2$ is used locally in the selected-weight bound; Section~\ref{sec:7} uses $\eta$ for its parameter-error bound. The Legendre degree $m$ is local to \eqref{eq:1}, {+\eqref{eq:2}, the derivation of \eqref{eq:8},+} \eqref{eq:76}, and Section~\ref{sec:9.6}; the parity factorization instead uses $m_G=\lfloor n/2\rfloor$.

The Legendre normalization and recurrence are
\begin{equation}\label{eq:1}
diff --git a/v5/chunks/v03.tex b/v5/chunks/v03.tex
index e448d5b..1e50a87 100644
--- a/v5/chunks/v03.tex
+++ b/v5/chunks/v03.tex
@@ -90,8 +90,8 @@ The trial and test polynomials vanish at both endpoints for every parameter allo
\begin{equation}\label{eq:26}
\widetilde{\mathcal{K}} = -\bigl( \widetilde{H}^w_y \otimes \widetilde{K}_x + \widetilde{K}_y \otimes \widetilde{H}^w_x \bigr).
\end{equation}
This is a conforming polynomial discretization in the trace-admissible range for both coordinate weights, not a parameter-uniform approximation theorem. For any proposed stationary split $\mathcal{K} = \mathcal{B} + \mathcal{R}$, convergence from every initial vector still requires {+the spectral-radius condition+}
\begin{equation}\label{eq:27}
[-\rho(\mathcal{B}^{-1}\mathcal{R})-]{+\varrho(\mathcal{B}^{-1}\mathcal{R})+} < 1.
\end{equation}
Neither the boundary correction nor finite-dimensional positivity guarantees \eqref{eq:27} for an arbitrary split.
diff --git a/v5/chunks/v04.tex b/v5/chunks/v04.tex
index 49348e4..471f093 100644
--- a/v5/chunks/v04.tex
+++ b/v5/chunks/v04.tex
@@ -16,7 +16,7 @@ The $\xi_j$ are the simple zeros of $P_n^{(\alpha,\beta)}$. The associated Gauss
\end{equation}
These statements concern exact nodes and weights \cite{r5}, Eqs.~3.5.26 and 3.5.32, \cite{r6}; simplicity of the zeros is stated in \cite[Sec.~18.2(vi)]{r5}.

The implementation parses integer, rational, and finite-decimal parameter strings into exact rational numbers. {+Each integer field, including a denominator, may carry a sign, and a decimal may omit either its integer or its fractional digits; exponent notation and zero denominators are rejected.+} A requested precision $d$ means $d$ \textbf{places after the decimal point for a node}, but $d$ \textbf{significant decimal digits for a weight}. The target is nearest rounding with exact halfway cases rounded away from zero. Node midpoints are resolved by counting (Section~\ref{sec:5.6}); the weight path has no exact-midpoint resolver and can report undecided rounding (Section~\ref{sec:5.10}). A successful run proves the requested indices, output rounding, and radii about the displayed values. Weights are optional.

For $\alpha=\beta$ as exact rationals, only the $\lfloor n/2\rfloor$ positive zeros and their weights are computed and printed; reflection $x\mapsto -x$, with unchanged weights, completes the rule. In all-root mode with weights and odd $n$, the exact central zero and its weight are also printed; without weights the central zero is omitted. In symmetric single-root mode only positive roots are selectable. Unequal parameters are processed without reflection.

@@ -30,7 +30,7 @@ b_1^2&=\frac{4(1+\alpha)(1+\beta)}{(s+2)^2(s+3)}, & b_k^2&=\frac{4k(k+\alpha)(k+
\end{equation}
The separate formulas for $a_0$ and $b_1^2$ remove the apparent singularities at $s=0$ and $s=-1$. All later denominators and all $b_k^2$ are positive in the input range. These are the standard monic Jacobi coefficients \cite{r5}, Eqs.~3.5.33\_1--3.5.33\_2. The \texttt{Coeffs} constructor writes $\alpha=A/Q$ and $\beta=B/Q$ over a common positive denominator. \texttt{Coeffs::diag} and \texttt{Coeffs::offdiag2} then form the integer numerators and denominators of~\eqref{eq:30}, or directly those of~\eqref{eq:31} for equal parameters, without floating-point conversion.

When $\alpha=\beta=a$, {+the diagonal in+} \eqref{eq:30} [-reduces to $a_k=0$-]{+vanishes+} and
\begin{equation}\label{eq:31}
b_1^2=\frac{1}{2a+3},\qquad b_k^2=\frac{k(k+2a)}{(2k+2a-1)(2k+2a+1)},\quad k\ge 2.
\end{equation}
@@ -51,7 +51,7 @@ R_i'&=2R_{i-1}+2(x-a_{i-1})R_{i-1}'-4b_{i-1}^2R_{i-2}'.
One pass evaluates $R_n/R_n'=q_n/q_n'$ in $O(n)$ arithmetic operations with a fixed number of live recurrence values. This avoids constructing the degree-$n$ polynomial in monomial-coefficient form. The constant scaling does not change the Newton correction or the signs used in the determinant interpretation.

\subsection{Indexed candidates and precision refinement}\label{sec:5.3}
Candidate generation uses approximate arithmetic and is not part of the final proof. The non-Chebyshev path first constructs a shifted and scaled matrix $\widehat{J}=(J_n-c_0I)/\tau$. For equal parameters, $c_0=0$ and $\tau=b_1$. Otherwise $c_0=a_0$ and $\tau=2^{e_\tau}$, where $e_\tau$ is chosen from exact coefficient [-sizes.-]{+sizes so that every entry of $J_n-a_0I$ has magnitude below $\tau$.+} In particular, $a_i-a_0$ is formed rationally \textbf{before} conversion to binary64. This prevents cancellation in the centering step from being confused with a resolved eigenvalue separation. For unequal parameters, a cluster allowance $g$ is added to both starting and target precision, using the centering scale and, for $n\ge 3$, the sizes of $b_i$, $i\ge 2$. For equal parameters [-$g=0$.-]{+$g=0$, even when $\alpha=\beta$ is close to $-1$ and $b_2$ is small; such inputs may then rely on the node recomputations of Section~\ref{sec:5.10}.+}

A Gershgorin-type bound supplies an initial search interval for $\widehat{J}$. At a trial point $t$, approximate pivots and their derivatives are evaluated as
\begin{equation}\label{eq:34}
@@ -60,19 +60,25 @@ d_0&=t-\widehat{a}_0, & \dot d_0&=1,\\
d_i&=t-\widehat{a}_i-\frac{\widehat{b}_i^2}{d_{i-1}}, & \dot d_i&=1+\frac{\widehat{b}_i^2\dot d_{i-1}}{d_{i-1}^2}.
\end{aligned}
\end{equation}
When the pivots are nonzero, the reciprocal of $\sum_i\dot d_i/d_i$ is the Newton correction for the characteristic determinant. Approximate negative-pivot counts select the bracket for index $k$, with $k=0$ the largest zero. Newton steps are accepted only inside the current bracket; bisection is used otherwise. The [-binary64 search limits iterations-]{+bound $H=\max_i(|\widehat{a}_i|+\widehat{b}_i+\widehat{b}_{i+1})$, with $\widehat{b}_0=\widehat{b}_n=0$, is enlarged to $H(1+10^{-12})+2^{-1022}$ and doubled until the approximate counts place no eigenvalue above $H$ and, for unequal parameters, all $n$ above $-H$; the bracket starts as $(0,H]$ for equal parameters and as $(-H,H]$ otherwise. Newton points are used only in the first 100 of at most 300 iterations,+} and[-protects small-] pivots [-numerically.-]{+of magnitude below $p_{\min}=2^{-1022}\max(1,\max_i\widehat{b}_i^2)$ are replaced by $-p_{\min}$.+} These binary64 counts are heuristic, not Sturm certificates; indices are proved in Section~\ref{sec:5.5}.

The initial cosine estimate is
\begin{equation}\label{eq:35}
x_k^{(0)}=\cos\left(\frac{\pi(4k+2\alpha+3)}{4n+2(\alpha+\beta)+2}\right).
\end{equation}
It is only the first trial point of the scaled bracket search, which is always run for non-Chebyshev inputs. An out-of-bracket seed is replaced by the bracket midpoint. The search targets the $k$-th largest eigenvalue of $\widehat{J}$ to an approximate tolerance $10^{-13}$ times its search bound, without using that heuristic tolerance as a certificate. {+A Newton correction of at most a quarter of this tolerance ends the search once counts one tolerance on either side of the new point confirm that the eigenvalue lies between them.+}

After mapping back, MPFR refinement applies $x\leftarrow x-R_n(x)/R_n'(x)$. Write $\operatorname{bitlen}(n)=\lfloor\log_2 n\rfloor+1$. The initial target is
\[
T=\max\{\lceil d\log_2 10\rceil+32,\ 32+2\operatorname{bitlen}(n)\}+g+2\operatorname{bitlen}(n)\,\mathbf{1}_{\text{all weights}}.
\]
{+For unequal parameters, write $e(x)=\operatorname{bitlen}|\mathrm{num}|-\operatorname{bitlen}(\mathrm{den})$ for a rational $x\ne 0$ in the integer form of Section~\ref{sec:5.2}, so that $2^{e(x)-1}<|x|<2^{e(x)+1}$; a difference $a_i-a_0$ is formed over the product of the two denominators. With $\operatorname{trunc}$ denoting truncation toward zero, $e_\tau$ is the largest of $\operatorname{trunc}((e(b_i^2)+2)/2)$ and, for $a_i\ne a_0$, $e(a_i-a_0)+1$, over $1\le i\le n-1$, and+}
{+\[+}
{+g=\max\bigl\{0,\ e(a_0)+1-e_\tau,\ e_\tau-\operatorname{trunc}((e_{\min}-1)/2)+1-8-\operatorname{bitlen}(n)\bigr\},\qquad e_{\min}=\min_{2\le i\le n-1}e(b_i^2),+}
{+\]+}
{+where the last entry is omitted for $n=2$; $b_1$ enters only through $e_\tau$ (Section~\ref{sec:5.10}).+}

Starting with $64+g$ bits, one Newton step is taken at each intermediate precision and the precision is doubled up to $T$. Each full-precision refinement pass permits at most 40 corrections. After applying a correction $c_N$, the iteration stops if $c_N=0$, if $|c_N|<2^{-(\lfloor T/2\rfloor+\operatorname{bitlen}(n)+4)}$, or if its binary exponent decreases by less than two relative to the preceding correction. These are termination heuristics only. Coefficients are cached per pass at $T$, or at $\max(T,B)$ in selected-weight mode, [-which-]{+with $B$ the certificate scale of Section~\ref{sec:5.4}; that mode+} takes one further Newton step at [-that-]{+this+} precision. Recomputations start new passes with raised precision [-\cite{r3}.-]{+\cite{r3}; in such a pass, $T$ in the stopping rule denotes the raised pass precision.+}

For $\alpha=\beta=-1/2$ and $\alpha=\beta=1/2$, respectively, the closed-form starts are
\begin{equation}\label{eq:36}
@@ -85,7 +91,7 @@ Parse the exact parameters and form~\eqref{eq:30}. Select the requested indices.
\end{algo}

\subsection{A residual enclosure with exact dyadic data}\label{sec:5.4}
A computed candidate is replaced by a precise mathematical center. Let [-$S=2^B$-]{+$S=2^B$, where $B=T+64$ for a pass at precision $T$ unless the user fixes $B$ (Section~\ref{sec:5.10}),+} and set
\begin{equation}\label{eq:37}
c=\frac{M}{S},\qquad M=\operatorname{trunc}(Sx),\qquad v_i=\frac{V_i}{S}.
\end{equation}
@@ -93,7 +99,7 @@ An approximate eigenvector is generated by $p_{-1}=0$, $p_0=1$ and
\begin{equation}\label{eq:38}
p_{i+1}=\frac{(c-a_i)p_i-b_ip_{i-1}}{b_{i+1}},\quad 0\le i<n-1,\qquad b_0=0.
\end{equation}
Each computed component is truncated toward zero, $V_i=\operatorname{trunc}(Sp_i)$. The recurrence [-uses rounded-]{+is evaluated in+} MPFR {+at the candidate precision plus 64 bits, rounding to nearest, with rounded+} coefficients and center; these generate the vector only, not the final coefficient enclosures. In particular, $V_0=S$, so $v\ne 0$. The floating-point recurrence is not required to be stable for the proof: a poor vector increases the measured residual. After truncation, $c$ and $v$ are exact rationals.

\begin{lemma}[symmetric residual inclusion]\label{res:4}
For every real symmetric matrix $J$, real $c$, and nonzero vector $v$,
@@ -110,7 +116,7 @@ To enclose this quotient, compute integers
\begin{equation}\label{eq:40}
A_i^-\le Sa_i\le A_i^+,\qquad L_i\le Sb_i\le U_i.
\end{equation}
The diagonal bounds are rational floor and ceiling operations. {+Write $\isqrt(z)=\lfloor\sqrt{z}\rfloor$.+} For $b_i^2=\mathrm{num}_i/\mathrm{den}_i>0$, let $z_i=\lfloor S^2\mathrm{num}_i/\mathrm{den}_i\rfloor$ and $L_i=\isqrt(z_i)$. {+Since $\lfloor\sqrt{\lfloor y\rfloor}\rfloor=\lfloor\sqrt{y}\rfloor$ for $y\ge 0$, $L_i\le Sb_i<L_i+1$, with equality exactly when $Sb_i$ is an integer.+} Set $U_i=L_i$ only when both $S^2\mathrm{num}_i/\mathrm{den}_i$ is an integer and $L_i^2=z_i$; otherwise set $U_i=L_i+1$. Thus no rounded floating-point square root enters the coefficient enclosure.

With missing endpoint terms omitted, the scaled residual row is
\begin{equation}\label{eq:41}
@@ -122,9 +128,11 @@ E_i=\max\{|r_i^-|,|r_i^+|\},\quad S_r=\sum_{i=0}^{n-1}E_i^2,\quad S_v=\sum_{i=0}
\end{equation}
Then $\|J_nv-cv\|_2/\|v\|_2\le\sqrt{S_r}/(S\sqrt{S_v})\le\rho$. The denominator is nonzero because $S_v\ge S^2$. Lemma~\ref{res:4} therefore proves that $I=[c-\rho,c+\rho]$ contains at least one root. Only adjacent vector components are needed when accumulating the two sums.

{+The radius is limited by the dyadic grid. If no $Sb_i$ is an integer, every off-diagonal interval in~\eqref{eq:40} has width one, so $E_i\ge(|V_{i-1}|+|V_{i+1}|)/2$ with $V_{-1}=V_n=0$. Hence $S_r\ge S_v/4$ and $\rho>2^{-B-1}$. Completeness (Section~\ref{sec:5.5}) then cannot be proved if $\xi_{j-1}-\xi_{j+1}<2^{-B}$ at the certificate scale of $\xi_j$, because the enclosure of $\xi_j$ would have to fit strictly between those neighbors.+}

\subsection{Completeness and individual root indices}\label{sec:5.5}
\begin{proposition}[indexed node inclusion]\label{res:5}
In the unequal-parameter case, suppose $n$ residual intervals are ordered from right to left and pairwise disjoint. Each interval contains exactly one zero, and their order proves indices $0,\dots,n-1$. In the equal-parameter case it is sufficient that [-$m=\lfloor-]{+$m_G=\lfloor+} n/2\rfloor$ residual intervals be strictly positive, ordered, and pairwise disjoint; their reflections and the exact central zero for odd $n$ then form a complete indexed enclosure.
\end{proposition}

\begin{proof}
@@ -133,14 +141,14 @@ Lemma~\ref{res:4} supplies a root in each initial interval. Reflection supplies

A single requested root requires an additional index test. Let $\mathcal{N}(t)$ be the number of eigenvalues strictly above $t$. When all pivots are nonzero, the recurrence
\begin{equation}\label{eq:43}
d_0=t-a_0,\qquad [-d_i=t-a_i-\frac{b_i^2}{d_{i-1}}-]{+d_i=t-a_i-\frac{b_i^2}{d_{i-1}},\quad 1\le i\le n-1,+}
\end{equation}
has exactly $\mathcal{N}(t)$ negative pivots, by the $LDL^T$ congruence and Sylvester's law of inertia. In the certificate, each pivot is enclosed with directed [-rounding;-]{+rounding at $P=\max(e_\rho,0)+64+4\operatorname{bitlen}(n)$ bits, where $e_\rho$ is the bit length of the denominator of $\rho$ in lowest terms minus that of its numerator;+} a pivot interval containing zero returns \emph{undetermined}, not a guessed sign. The conditions
\begin{equation}\label{eq:44}
\mathcal{N}(c+2\rho)=k,\qquad \mathcal{N}(c-2\rho)=k+1
\end{equation}
identify the root in the narrower residual interval as $\xi_k$. If either pivot count at $c\pm 2\rho$ is undetermined, both are retried once at $c\pm 3\rho$ with doubled working [-precision.-]{+precision $2P$.+} Decided counts that violate~\eqref{eq:44} fail the index test.
For a positive Legendre root the implementation first attempts inner-directed bounds from Bruns' inequality \cite{r33}, Thm.~6.21.2, Eq.~6.21.5. With the zero-based convention [-$\xi_k=\cos\theta_{k+1}$,-]{+$\xi_k=\cos\vartheta_{k+1}$,+} it reads
\begin{equation}\label{eq:45}
\cos\frac{(2k+2)\pi}{2n+1}<\xi_k<\cos\frac{(2k+1)\pi}{2n+1}.
\end{equation}
@@ -153,7 +161,14 @@ For the requested number $d$ of decimal places define
\end{equation}
If $\mathcal{R}_d(c-\rho)=\mathcal{R}_d(c+\rho)=z$, monotonicity proves $\mathcal{R}_d(\xi_k)=z$ once the index is established. The test uses exact rational endpoints and integer decimal scaling.

If the interval crosses one midpoint $t=(2\nu+1)/(2\cdot 10^d)$ with $\nu\in\mathbb{Z}$, directed Sturm counts at $t$ compare the indexed root with that midpoint. Counts at the midpoint are tried at four successive precisions $P,2P,4P,8P$. If they remain undetermined, the implementation attempts an exact integer-scaled characteristic recurrence. Its sign-variation count skips exact zeros, while its terminal value detects whether $t$ itself is a root. The exact fallback is attempted only when an a priori integer-size estimate {+$np$+} is at most[-about-] $2^{24}$ bits. [-Otherwise-]{+With $t=u/v$ in lowest terms and $\ell_x$ the bit length of $|x|$, with $\ell_0=1$, for $x=u,v$ and the integers $A,B,Q$ of Section~\ref{sec:5.2}, the per-step growth is+}
{+\[+}
{+p=\begin{cases}+}
{+\ell_u+2\ell_v+2(\ell_A+\ell_Q)+4\operatorname{bitlen}(n)+8, & \alpha=\beta,\\+}
{+\ell_u+2\ell_v+7\bigl(\max\{\ell_A,\ell_B,\ell_Q\}+\operatorname{bitlen}(n)+3\bigr), & \alpha\ne\beta.+}
{+\end{cases}+}
{+\]+}
{+For a larger estimate+} the tie remains undecided (\texttt{DIGITS\_NOT\_CERTIFIED}); no partial exact computation is accepted as a rounding decision. {+For Legendre ties near $1/2$ the estimate admits $n\le 15{,}694$ at $d=100$ and $n\le 1{,}673$ at $d=1000$.+} The positive tie is rounded upward and the negative tie downward, in accordance with~\eqref{eq:46}. {+An interval that crosses two or more midpoints is not tested by counting; its node is marked for recomputation (Algorithm~\ref{alg:3}).+}

For example,
\begin{equation}\label{eq:47}
@@ -165,7 +180,7 @@ The reported absolute radius refers to the \textbf{printed decimal}:
\begin{equation}\label{eq:48}
r_{\mathrm{node}}=\rho+|z-c|,\qquad |\xi_k-z|\le r_{\mathrm{node}}\quad\text{when the index is proved.}
\end{equation}
Otherwise this radius only bounds the distance to some zero, not necessarily $\xi_k$. It is rounded upward for display; for 0.25 printed as 0.3 it is at least 0.05, however narrow the internal enclosure. {+If the endpoints round differently and no tie is decided, the printed decimal is $z=\mathcal{R}_d(c)$; it need not equal $\mathcal{R}_d(\xi_k)$, but the radius in~\eqref{eq:48} remains valid.+}

\begin{algo}{ (node certificate and decimal decision).}\label{alg:3}
Convert a candidate and recurrence vector to exact dyadics; form the integer residual bound~\eqref{eq:42}; prove completeness or the requested index; compare the decimal images of the enclosure endpoints; and resolve a single crossed midpoint by counting when possible. Unless the certificate precision is fixed by the user, recompute failed candidates at most three times with the increments in Section~\ref{sec:5.10}. The run is certified only when the inclusion, index or completeness, and requested rounding predicates pass for every requested node; otherwise its summary reports a weaker status, with failing nodes identified in diagnostics.
diff --git a/v5/chunks/v05.tex b/v5/chunks/v05.tex
index 8a85113..2abc0bf 100644
--- a/v5/chunks/v05.tex
+++ b/v5/chunks/v05.tex
@@ -11,29 +11,29 @@ If both parameters are integers or half-integers not exceeding $2^{16}$, factori
\begin{equation}\label{eq:50}
\log\mu_0=(s+1)\log 2+\log\Gamma(\alpha+1)+\log\Gamma(\beta+1)-\log\Gamma(s+2)
\end{equation}
and exponentiates outward. Exact rational gamma arguments are enclosed before evaluation. Monotonicity of $\log\Gamma$ on either side of its positive minimizer $x_0\approx 1.4616$ gives endpoint [-bounds. On-]{+bounds when+} the[-branch whose-] argument interval [-contains $x_0$ and-]{+lies entirely on one side of the binary64 bracket $[1.461632144968362,1.461632144968363]$ of $x_0$. Every other argument interval+} lies between 1 and [-2,-]{+2; there+} convexity bounds the value above, and $|\psi|\le\gamma_{\mathrm{E}}<0.58$ bounds it below; here $\psi$ is the digamma function and $\gamma_{\mathrm{E}}$ is Euler's constant. Precision includes the sizes of cancelling terms. MPFR's directed elementary and special-function operations supply this arithmetic layer \cite{r38}, \cite{r39}, \cite{r40}.

The supported binary exponents of $\mu_0$, $K_n'=4^{n-1}K_n$ in all-root mode, and each weight enclosure lie within $\pm [-2^{24}$. An-]{+2^{24}$ in MPFR's convention $x=m\,2^e$, $1/2\le|m|<1$, that is, $2^{-2^{24}-1}\le|x|<2^{2^{24}}$. When weights are requested, an+} out-of-range [-normalization-]{+$\mu_0$ or, in all-root mode, $K_n'$+} causes refusal before roots are computed (exit code 2); an out-of-range individual weight is reported as \texttt{undecided}. Section~\ref{sec:9.4} records total wall-clock times including normalization, which the internal candidate and certificate timers omit.

\subsection{All-root weights from certified node products}\label{sec:5.8}
Let $\mathfrak{h}_n=\int q_n^2\omega_{\alpha,\beta}$. The monic recurrence gives $\mathfrak{h}_n=\mu_0\prod_{i=1}^n b_i^2$. The classical Jacobi weight formula therefore takes the form
\begin{equation}\label{eq:51}
\begin{aligned}
K_n&=(2n+s+1)\mu_0\prod_{i=1}^{n}b_i^2,\\
[-w_j&=\frac{K_n}{(1-\xi_j^2)\displaystyle\prod_{m\ne j}(\xi_j-\xi_m)^2}.-]{+w_j&=\frac{K_n}{(1-\xi_j^2)\displaystyle\prod_{i\ne j}(\xi_j-\xi_i)^2}.+}
\end{aligned}
\end{equation}
The factor $b_n^2$, outside the finite matrix $J_n$, is taken from \eqref{eq:30} and must not be omitted. One derivation combines the Christoffel--Darboux weight $\mathfrak{h}_{n-1}/(q_n'(\xi_j)q_{n-1}(\xi_j))$ with
\begin{equation}\label{eq:52}
(1-\xi_j^2)q_n'(\xi_j)=(2n+s+1)b_n^2q_{n-1}(\xi_j)
\end{equation}
which follows from \cite{r5}, Eq.~18.9.17 at a zero of $P_n^{(\alpha,\beta)}$, and [-$q_n'(\xi_j)=\prod_{m\ne j}(\xi_j{-}\xi_m)$.-]{+$q_n'(\xi_j)=\prod_{i\ne j}(\xi_j{-}\xi_i)$.+} The Christoffel--Darboux identity is given in \cite[Sec.~18.2(v)]{r5}, \cite{r33}.

Once all node indices are proved, every factor in \eqref{eq:51} can be enclosed. For centers $c_j$ and radii $\rho_j$,
\begin{equation}\label{eq:53}
[-|\xi_j-\xi_m|\in\bigl[|c_j-c_m|-\rho_j-\rho_m,|c_j-c_m|+\rho_j+\rho_m\bigr].-]{+|\xi_j-\xi_i|\in\bigl[|c_j-c_i|-\rho_j-\rho_i,|c_j-c_i|+\rho_j+\rho_i\bigr].+}
\end{equation}
Disjointness makes [-the-]{+this+} lower bound positive. The {+implementation, however, uses the radii $\rho_j$ rounded upward to 64 bits and rounds their sums upward, so a computed lower bound can be nonpositive even after completeness has been proved; Algorithm~\ref{alg:4} then refines the nodes or leaves the weight undecided. The+} implementation forms the dyadic difference \textbf{exactly before rounding} and handles $1-\xi_j^2$ as $(1-\xi_j)(1+\xi_j)$. This distinction is important for roots close to $\pm1$, where prematurely rounded endpoints may erase a small positive distance. It carries $K_n'=4^{n-1}K_n$ and denominator factors [-$[2(\xi_j-\xi_m)]^2$,-]{+$[2(\xi_j-\xi_i)]^2$,+} an equivalent scaling intended to moderate product magnitudes.

For the two extreme nodes, additional positive lower bounds follow from the logarithmic derivative at the endpoints:
\begin{equation}\label{eq:54}
@@ -53,7 +53,7 @@ The true node factors belong to the enclosing intervals. Their positive products
\end{proof}

\begin{algo}{ (complete-rule weights).}\label{alg:4}
[-Prove-]{+Before computing nodes, enclose $\mu_0$ and $K_n$, refusing an out-of-range normalization; prove+} node completeness; reconstruct reflected nodes and the odd central zero when applicable; enclose[-$\mu_0$ and $K_n$; enclose-] the positive factors of \eqref{eq:51}, using \eqref{eq:54} where needed; divide outward as in \eqref{eq:55}; and test weight rounding. Undetermined or nonpositive denominator bounds trigger refinement or an undecided result.
\end{algo}

\subsection{One selected weight from a spectral gap}\label{sec:5.9}
@@ -61,7 +61,7 @@ In single-root mode, the other nodes have not been computed, so the product path
\begin{equation}\label{eq:56}
\frac{\|J_nv-cv\|_2}{\|v\|_2}\le\rho,\qquad |\xi_j-c|\ge\delta>\rho\quad(j\ne k),\qquad \sigma=\rho/\delta.
\end{equation}
The vector $v$, with $v_0=1$, and $\rho$ are the exact dyadic vector and residual bound of \eqref{eq:42}. Lemma~\ref{res:4} supplies an eigenvalue within $\rho$ of $c$; because $\delta>\rho$, that eigenvalue is $\xi_k$. Here $\delta$ is measured from the \textbf{center}, not from an approximate eigenvalue with an unaccounted radius. Directed Sturm counts [-at suitable points on either side-]{+$\mathcal{N}(c+g_u)=k$ and $\mathcal{N}(c-g_d)=k+1$ (Section~\ref{sec:5.5})+} establish the required exclusion [-interval.-]{+interval $(c-g_d,c+g_u]$, and $\delta$ is the smaller of its finite half-widths.+} At an extreme root the nonexistent outer neighbor needs no finite-side check. {+The proposed half-widths are half the approximate distances to the neighboring roots, raised to at least $64\rho$; for the smallest positive root in the equal-parameter case the lower proposal is $c/2$ for odd $n$ and $63c/64$ for even $n$, which keeps the count point away from the structural zero pivot at $t=0$. Counts are tried at the precision $P$ of Section~\ref{sec:5.5} and, while undetermined, at $2P$ and $4P$; a wrong or still undetermined count halves that side, up to four times, and the search fails after a fifth unsuccessful round of counts, so no half-width below $4\rho$ is ever proved. For a+} Legendre [-inputs may use-]{+root whose index Bruns' bracket~\eqref{eq:45} has proved, no counts are made: the brackets of $\xi_{k\pm1}$ give $\delta=\min\{c-\cos((2k+3)\pi/(2n+1)),\cos(2k\pi/(2n+1))-c\}$, with the second term only for $k\ge1$, evaluated with+} directed [-Bruns bounds instead.-]{+rounding.+} A previously established exclusion interval can be reused after refinement only while the new residual interval remains inside [-it.-]{+it; $\delta$ is then measured from the new center.+}

Let $\eta=1/\|v\|_2$; because $v_0=1$, $0<\eta\le1$. The exact integer $S_v$ from \eqref{eq:42} yields
\begin{equation}\label{eq:57}
@@ -77,11 +77,11 @@ w_k\in\left[\mu_0^-(\eta^--\bar\sigma)^2,\frac{\mu_0^+(\eta^++\bar\sigma)^2}{1-\
with outward rounding of the endpoints in a numerical realization.
\end{proposition}
\begin{proof}
Write $v/\|v\|=\sum_j\gamma_ju_j$ in a unit eigenbasis. The residual hypothesis in \eqref{eq:56} gives $\delta^2\sum_{j\ne k}|\gamma_j|^2\le\|(J_n-cI)v\|_2^2/\|v\|_2^2\le\rho^2$, hence $\sum_{j\ne k}|\gamma_j|^2\le\sigma^2$. {+Because $v_0=1$, $\eta=(v/\|v\|)_0=\sum_j\gamma_j(u_j)_0$.+} Completeness of the eigenbasis implies $\sum_j|(u_j)_0|^2=1$, so the {+Cauchy--Schwarz inequality bounds the+} off-target contribution to the first [-component is bounded by $\sigma$.-]{+component: $|\gamma_k(u_k)_0-\eta|=|\sum_{j\ne k}\gamma_j(u_j)_0|\le\sigma$.+} Consequently
\begin{equation}\label{eq:59}
\eta-\sigma\le|(u_k)_0|\le\frac{\eta+\sigma}{\sqrt{1-\sigma^2}}.
\end{equation}
For the lower bound, use $|\gamma_k|\le1$; for the upper bound, use $|\gamma_k|\ge\sqrt{1-\sigma^2}$. Substitution of $\eta^\pm$, $\bar\sigma$, and the mass enclosure into \eqref{eq:49} proves \eqref{eq:58}. The condition $\bar\sigma<\eta^-$ ensures a positive lower bound and $\bar\sigma<1$. {+This is a componentwise form of the classical residual/gap eigenvector estimate \cite{r37}.+}
\end{proof}

\begin{algo}{ (selected node and weight).}\label{alg:5}
@@ -97,13 +97,13 @@ Let $z_w$ denote the displayed value: the common endpoint rounding when it agree
\begin{equation}\label{eq:60}
r_{\mathrm{weight}}=\max\{|z_w-w^-|,|w^+-z_w|\}.
\end{equation}
{+It is rounded upward for display, to three significant digits.+} The summary reports the maximum of $r_{\mathrm{weight}}/w^-$ over all weights, rounded upward; it is infinite if a weight has no enclosure or the indices are unproved. Unlike the node path, the current weight path has no exact midpoint resolver. A genuine weight-rounding tie, or insufficient refinement near a midpoint, can remain undecided despite a valid positive enclosure.

The default target $T$ is specified in Section~\ref{sec:5.3} and the default residual scale is [-$B=T+64$.-]{+$B=T+64$, where $T$ is the precision of the current pass: a recomputation at raised precision $T'$ uses $B=T'+64$.+} Failed root predicates permit three refinement rounds with increments of 64, 128, and 256 bits. {+Because a small $b_1$ does not raise the cluster allowance of Section~\ref{sec:5.3}, these rounds may not suffice for the adjacent extreme node when $\alpha$ or $\beta$ is extremely close to $-1$; for example, a root-only run with $n=10$, $\alpha=0$, $\beta=-1+10^{-300}$ ends with \texttt{DIGITS\_NOT\_CERTIFIED} at $d=200$ but succeeds at $d=100$.+} Weight refinement uses separate measured deficits and bounded precision ladders. {+A node raised to precision $T'$ for an all-root weight is recertified with $B=T'+64$; in single-root mode each raise to a new scale $B'$ refines the candidate at $B'-64$ if its precision is lower, corrects it once at $B'$, and recertifies with $B=B'$.+} In all-root mode a first-order sensitivity estimate based on reciprocal node gaps and endpoint distances selects which nodes to refine. In single-root mode the measured residual, vector norm, and gap select the extra precision. These estimates only choose work; accepted results still pass the enclosure and rounding tests. A fixed user-supplied certification precision disables these automatic retries.

Failure to prove an index leaves only the statement that a displayed interval contains \emph{some} root. Successful all-root output has status \texttt{COMPLETE\_ENCLOSURE}; a successful selected-root run has status \texttt{ISOLATED\_BY\_BRUNS} or \texttt{ISOLATED\_BY\_STURM}. These require the index or completeness proof and all requested rounding decisions. Unproved completeness or indexing (\texttt{NOT\_CERTIFIED}, \texttt{STURM\_FAILED}, or \texttt{BRUNS\_AND\_STURM\_FAILED}) takes precedence over \texttt{DIGITS\_NOT\_CERTIFIED}, which takes precedence over \texttt{WEIGHTS\_NOT\_CERTIFIED}. Only a successful status gives exit code [-0.-]{+0; an unsuccessful status gives 1. Exit code 2 reports invalid input, an output file that cannot be written, a failed write to it or to standard output, memory exhaustion, or the refusal of Section~\ref{sec:5.7}; a write failure can follow a successful certification.+}

If nodes are certified but a weight is not, the weight line distinguishes an enclosure too wide to decide its digits (printed with a [-radius)-]{+radius, in the same form as a certified weight)+} from the absence of an enclosure (printed as [-\texttt{undecided},-]{+\texttt{undecided}). Standard error names the first five undecided weights,+} with [-a reason).-]{+the reason for each missing enclosure among them.+} No weights are computed before the node indices are proved. The status is attached to the whole run, not to each root {+or weight+} line; diagnostics identify a limited number of failed nodes and summarize further failures.

The optional output file is written only for a fully certified run. Each line contains the index, the center rounded to $d+5$ decimal places and its radius; with weights it also contains the enclosure midpoint to $d+5$ significant digits and its radius. These extra digits have error enclosures but are not separately certified as correctly rounded. Neither output exports the complete residual/gap witness, and the implementation is not formally verified.

diff --git a/v5/chunks/v06.tex b/v5/chunks/v06.tex
index ef3adda..3622092 100644
--- a/v5/chunks/v06.tex
+++ b/v5/chunks/v06.tex
@@ -150,7 +150,7 @@ For a monic polynomial $f(z)=\sum_{k=0}^{n}a_kz^{n-k}$ with $a_0=1$ and zero-ext
\begin{equation}\label{eq:77}
g(z^2)=(-1)^nf(z)f(-z),\qquad b_k=\sum_{j=0}^{2k}(-1)^ja_ja_{2k-j}.
\end{equation}}
{\emergencystretch=2em {+Here $a_k$ and $b_k$, like $a_k^{(r)}$ in Appendix~\ref{sec:A}, denote polynomial coefficients, not the Jacobi-matrix entries of~\eqref{eq:30}.+} The roots of $g$ are the squares of the roots of $f$. Pairing unequal indices gives $b_k=(-1)^ka_k^2+2\sum_{j<k}(-1)^ja_ja_{2k-j}$. For $f(z,t)=\det(zI-A(t))$, determinant multiplication gives $g(y,t)=\det(yI-A(t)^2)$ without a diagonalizability assumption. These are classical Dandelin--Lobachevsky--Graeffe identities \cite{r42}; renormalized tangent variants are discussed in \cite{r43}. The source-relative multiplicity correction is identified in Section~\ref{sec:1.1}.\par}

The v3 manuscript reports execution of this stage on the physical sixth-order pencil at $t=P_{128}(1/3)$, an exact rational by \eqref{eq:76}. Its monic determinant has six real roots, the generalized eigenvalues of $(D-tX,H)$. They approximate the Dirichlet spectral problem $-y''-txy=zy$, whose unperturbed eigenvalues at $t=0$ are $(k\pi/2)^2$. The reported calculation uses 400 decimal digits and renormalizes the coefficient vector after each squaring. Its shortened roots are
\[
diff --git a/v5/chunks/v08.tex b/v5/chunks/v08.tex
index 7c233b8..3370eb0 100644
--- a/v5/chunks/v08.tex
+++ b/v5/chunks/v08.tex
@@ -10,16 +10,19 @@ on an Intel Core i9-11900K with 32 GiB under Windows 11. The executable SHA-256
CTest's single regression target passed, executing 91 Python unittest cases against this executable in
approximately 19 s, including the optional Arb Gauss--Legendre comparison. The exact verifier constructs
generalized-binomial Jacobi polynomials and Euclidean Sturm sequences in rational arithmetic; it completed
248 runs, 708 root checks, 62 reflection checks, and 112 weight runs without failure. {+Of the 336 weights in these+}
{+runs, the 168 with closed-form normalization were decided exactly through Szeg\H{o}'s formula; the other 140+}
{+complete-rule weights were checked only through normalized moments, and 28 selected-node weights only for format+}
{+and index.+} The evidence tooling has 139 unit tests.\par}

\textbf{Native results.} Table~\ref{tab:5} records 40 runs: 16 complete rules with weights, 16 selected node--weight pairs, two
root-only runs, five fixed-precision runs exercising different failure statuses, and one natural failure. The
complete-rule maximum is $n=10^4$; selected pairs reach $n=10^7$; requests [-of-]{+through+} $10^4$ digits occur in separate
smaller-order cases. Parameters include Legendre, Chebyshev, an odd-order Gegenbauer rule, unequal integers,
general rationals, finite decimals, endpoint-near parameters, a large asymmetric parameter, a tiny endpoint
weight, and both exact signed decimal ties. Every run produced its expected status and exit code. Repeated
output was identical apart from timers. {+The Windows matrix was recorded in two checked runs of the same+}
{+executable, 36 cases and four added after review; the Linux reproduction below ran all 40 together.+}

\begin{landscape}
\footnotesize\captionsetup{font=footnotesize}\renewcommand{\arraystretch}{1}% this table's rows keep the spacing measured by the chunk author
@@ -94,27 +97,35 @@ $10^6$ & $1/3$ & $-1/4$ & 30 & $k=500000$ & IS & $5.99\times10^{-32}$ & -- & 5.0
\end{landscape}

\textbf{Independent reference check.} A separate Arb-based program shares no source code with \JR{}
and differs in its polynomial normalization, arithmetic model, weight formula, and gamma [-implementation.-]{+implementation;+}
{+on Windows it ran under Python 3.14.0 with python-flint 0.9.0 (FLINT 3.6.0).+}
It evaluates the standard-normalization recurrence \cite{r5}, Eq.~18.9.2 as a ratio recurrence in Arb \cite{r24}, \cite{r25},
rather than the monic Jacobi matrix in the program's integer and directed-rounding arithmetic. Both stacks
ultimately use GMP, and FLINT links MPFR. Sturm sign counts at exact dyadic points $x^*\pm\varepsilon$ prove the index
independently. Szeg\H{o}'s formula {+\cite{r33}, Eq.~(15.3.1),+} gives the unnormalized weight:
{\abovedisplayskip=15.8pt plus 3pt\abovedisplayshortskip=\abovedisplayskip % layout only: original gap above this display
\[
w_j=\frac{2^{\alpha+\beta+1}\Gamma(n+\alpha+1)\Gamma(n+\beta+1)}{\Gamma(n+\alpha+\beta+1)n!}\,
\frac{1}{(1-\xi_j^2)[P_n^{(\alpha,\beta)\prime}(\xi_j)]^2}.
\]}
The derivative is evaluated through the $(\alpha+1,\beta+1)$ family {+\cite{r5}, Eq.~18.9.15,+} and gamma values through
Arb, rather than through node products, eigenvector bounds, or MPFR [-log-gamma \cite{r33}.-]{+log-gamma.+} Exact comparisons check every
printed radius and every decimal that carries a rounding claim, together with output format, indices, summary
maxima, status, and exit code. Failure cases are checked only for the weaker statements their statuses assert.
{+When the program names only the first five undecided entries of a kind and reports the rest only by their+}
{+number $K$, the unnamed entries cannot be attributed individually, and the checker only bounds their+}
{+misroundings by $K$; in Table~\ref{tab:5} this affects only the DNC run, where all 15 unnamed entries+}
{+are weights without a rounding claim.+}
Complete rules are also checked for moment inclusions $\mu_0,\dots,\mu_4$, or through $\mu_3$ when $n=2$; this native
check is distinct from the through-$2n-1$ small-order audit.

Across Table~\ref{tab:5}, the checker verified \textbf{20,383 printed nodes and 19,368 printed unnormalized weights},
comprising 20,369 index proofs, 39,726 [-correct-rounding-]{+rounding+} decisions, and 39,751 radius containments. {+The rounding+}
{+decisions include those 15 unnamed DNC weights, five of which are not correctly rounded, as their status permits;+}
{+all 39,711 decimals carrying a rounding claim were confirmed. Of the containments, 14 in four weak-status runs+}
{+establish only that the interval contains some zero.+} There were 526 additional comparisons with Arb's dedicated
Gauss--Legendre routine \cite{r23}, at [-precisions up to-]{+no more than 432 bits; the checker's highest working precision,+} 33,505
[-bits.-]{+bits, occurred in the $d=10^4$ case.+} No [-check-]{+checked claim+} failed. The signed ties $1/4\mapsto0.3$ and $-1/4\mapsto-0.3$ were confirmed in complete-rule
and selected-node modes. These are counts of checked printed entries; symmetry supplies reflected rule
entries without new printed lines. Mutation tests of the checker alter digits, radii, indices, normalization,
status, exit codes, and summary fields and require the corruptions to be rejected.
@@ -126,7 +137,7 @@ in-range pairs produced independently checked weights: 2,017 weights and 393 mom
deliberately out-of-range pairs produced 20 predicted refusals. Thus 431 runs passed their certification checks,
20 were correctly refused, and none failed its expected outcome.

The sweep includes seven pairs with $\alpha+\beta+1=0$ (six using log-gamma), seven with [-a negative sum,-]{+$\alpha+\beta+1<0$,+} integers
and half-integers above $2^{16}$, denominators above 1000, five pairs within $10^{-6}$ of $-1$ (the closest at $10^{-30}$), and
finite-decimal inputs. The saved cases exercise every implemented normalization branch and both weight
paths. Branch counts and raw outputs are supplied with the evidence summary; they establish coverage of the
@@ -148,12 +159,17 @@ refinement is charged to \texttt{certificate}; Table~\ref{tab:5} instead reports
The six runs over 20 s have four samples each. Their ranges are 28.5--29.1 s ($n=1000$, $d=1000$), 33--38.9 s
($n=3000$), 229--258 s ($n=10^4$), 54.3--71.5 s ($n=10^7$), 43.6--50.5 s ($d=10^4$), and 49.3--64.5 s ($\alpha=1000$).
The cause of the larger spreads was not identified. The five fixed-precision failures and the natural $\alpha=10^{400}$,
$\beta=\alpha+1$ failure returned exit code 1 and correctly retained only {+the claims+} their [-weaker-]{+statuses assert: indexed+}
{+enclosures and the digits not reported as undecided for DNC and WNC, and+} inclusion [-claims.-]{+of some zero for the other four.+}
{+In the natural failure the five zeros lie within about $2\times10^{-200}$ of the origin, whereas the radius $\rho$+}
{+of~\eqref{eq:42} exceeds $2^{-B-1}$ whenever no $Sb_i$ is an integer; at the selected $B=617$ this floor is about+}
{+$9\times10^{-187}$, and the printed radius $2.47\times10^{-186}$ cannot separate the zeros.+}

\textbf{Linux reproduction.} GitHub Actions run \texttt{37643705397} on tag \texttt{v1.0.0} repeated the Release build, regression
target, exact verifier, evidence-tool unit tests, all 40 native cases with full independent checks, and the sweep
on Ubuntu 24.04 with GCC 13.3.0, GMP 6.3.0, MPFR 4.2.1, Python 3.12, and python-flint 0.9.0. Every
workflow step passed. The 139 tooling tests included three [-Windows-only skips.-]{+skips, the tests that run the pinned executable+}
{+from its default Windows build path.+} The native outcomes and
the 431 checked sweep runs plus 20 predicted refusals agreed with the Windows evidence. Release \texttt{v1.0.1}
contains this reproduction with unchanged C++ source and tests. Linux timings from the shared runner are
not used for performance claims.
diff --git a/v5/chunks/v09.tex b/v5/chunks/v09.tex
index e057858..5c7ef2c 100644
--- a/v5/chunks/v09.tex
+++ b/v5/chunks/v09.tex
@@ -1,7 +1,7 @@
% Chunk v09: original pages 27--31 (Sections 9.5--9.7, 10, 11; Tables 6--7; equation (79)).
\subsection{Comparison measurements and their timing boundaries}\label{sec:9.5}

Table~\ref{tab:6} compares the pinned executable with three certified routes. Route \textbf{L} uses Arb's dedicated Gauss--Legendre routine \cite{r23}, increasing precision until the returned balls decide the requested rounding. Route \textbf{G} isolates all real roots of the exact integer-scaled polynomial with FLINT's \texttt{arb\_fmpz\_poly\_real\_roots}, then evaluates Szeg\H{o} weights in ball arithmetic \cite{r25}, \cite{r26}. Route \textbf{S} is a user-written selected-node method: it brackets from $[-1,1]$ using Sturm counts, refines by Newton, proves the index with exact dyadic endpoint counts, and encloses the weight without using \JR{} output. All {+three routes ran under Python 3.14.0 with python-flint 0.9.0, which bundles FLINT 3.6.0. All+} 32 comparison cases agreed digit for digit for every requested node and weight.

\textbf{What is timed.} The primary end-to-end columns are \textbf{\JR{} process} and \textbf{alternative process}. Both include normalization, the requested rounding decisions, and their respective program setup and teardown. The alternative runs through Python, so its process column includes interpreter and import overhead; it is not a compiled implementation of the same algorithm. A separate \textbf{alternative kernel} column retains the library computation times, excluding exact rounding decisions. Comparing this kernel column with the \JR{} process column does not isolate algorithmic speedup.

@@ -22,7 +22,7 @@ The trivial \JR{} process took 12.6 ms. The Python worker added approximately 83
>{\raggedright\arraybackslash}p{\dimexpr 0.143\dimexpr\linewidth-18\tabcolsep\relax\relax}
>{\raggedright\arraybackslash}p{\dimexpr 0.143\dimexpr\linewidth-18\tabcolsep\relax\relax}
>{\raggedright\arraybackslash}p{\dimexpr 0.128\dimexpr\linewidth-18\tabcolsep\relax\relax}@{}}
\caption{\textbf{Recorded comparison times with explicit cost boundaries.} L: dedicated Arb Gauss--Legendre; G: exact-polynomial root isolation plus Arb weights; [-S\textit{:-]{+S*:+} user-written selected-node Arb route. Process columns include each executable's setup, normalization and requested rounding; the kernel column excludes exact rounding decisions. All [-entries-]{+times+} are {+formatted from the saved comparison reports by+} the [-supplied measured values. S}-]{+release's \texttt{paper\_tables} utility. S*+} rows were collected under concurrent load and are exploratory. ``Digits agree'' means equality of every requested node and weight string in the cross-check, not equality of runtime guarantees.}\label{tab:6}\\
\toprule
Route & $\alpha$ & $\beta$ & $n$ & Nodes & $d$ & JR process & Alt. process & Alt. kernel & Digits agree \\
\midrule
@@ -135,7 +135,7 @@ The source discretizations, exact pencil, and node-and-weight algorithm now have

The boundary correction remains finite-dimensional algebra for all permitted Gegenbauer parameters. Its ordinary trace-Dirichlet interpretation in the adopted energy space is restricted to $-1/2 < \lambda < 3/2$, $\lambda \ne 0$. Parameter-uniform approximation estimates and convergence of arbitrary stationary splits are not supplied. Theorem~\ref{res:9} requires an invertible leading matrix.

The new implementation accepts unequal rational Jacobi parameters and provides both complete-rule and selected-weight certificates. Its spectral and rounding statements are conditional on successful exact or outward-rounded predicates. The heuristic starts, precision budgets, and bounded retries do not guarantee successful termination for every parameter and requested digit count. Endpoint clusters, small eigenvector components, gamma normalization, exact midpoint work, and exponent caps affect the practical scope. {+With weights requested, the cap on $\mu_0$ alone refuses $\beta=0$ with $\alpha$ above about $1.68\times10^{7}$, whereas root-only runs have no such cap. For $\alpha=0$, $\beta=-1+10^{-300}$, $n=10$, a node of a root-only run remained undecided at $d=200$ (\texttt{DIGITS\_NOT\_CERTIFIED}) but certified at $d=100$ (Section~\ref{sec:5.10}); conversely, the natural $\alpha=10^{400}$, $\beta=\alpha+1$ failure at $d=20$ certifies at $d=100$. Absolute decimal places can also print a node within $10^{-d}/2$ of an endpoint as $\pm1$.+} In particular, avoiding interval propagation in vector generation does not prove that useful certificate precision is independent of degree or parameters.

The small-order reimplementation and native runs test different layers: exact formula and interval checks versus executable behavior against an independent reference. Correctness was reproduced on Windows and Linux; the displayed timings come from the Windows platform, with exploratory selected-node samples identified in Section~\ref{sec:9.5}. Complete rules require $O(n^2)$ arithmetic per bounded number of passes and selected pairs $O(n)$; precision and exact-parameter growth are additional. The $n = 10^7$ selected case used about 1.5 GiB, and tiny endpoint weights can increase the coefficient precision substantially. MPFR log-gamma setup is a practical high-precision bottleneck in the reported implementation.

diff --git a/v5/chunks/v10.tex b/v5/chunks/v10.tex
index 69b4f83..80f89f4 100644
--- a/v5/chunks/v10.tex
+++ b/v5/chunks/v10.tex
@@ -65,7 +65,7 @@ The same source reports recompilation of the 2009 C++ program against ARPREC 2.2
\setlength{\itemsep}{0pt}\setlength{\parsep}{0pt}\setlength{\parskip}{0pt}%
\bibitem{r1} R. Chikashua, ``Numerical realization of variational-discrete methods for boundary-value problems using Jacobi polynomials and high-precision root computation,'' Master\textquotesingle s thesis, Ivane Javakhishvili Tbilisi State University, 2009.
\bibitem{r2} T. S. Vashakmadze, R. Chikashua, and G. Manelidze, ``To problem of reliable calculation of coefficients of secular equation by special functions,'' \emph{AIP Conference Proceedings}, vol. 1558, pp. 1164--1166, 2013, doi: 10.1063/1.4825715.
\bibitem{r3} R. Chikashua, \emph{JacobiRoots: Certified general Jacobi roots and Gauss--Jacobi weights, version 1.0.1}. (2026). {+Evidence tag \texttt{v1.0.1}, commit \texttt{7522b27d9b113e0a357036d866b3becbc8208d37}; C++ source identical to commit \texttt{5fb6e439a5d1d2f905da6b1332611cdf3faa51b9}.+} Accessed: Oct. 07, 2026. [Online]. Available: \url{https://github.com/rezochika/JacobiRoots/tree/v1.0.1}
\bibitem{r4} J. Shen, ``Efficient spectral-Galerkin method I. Direct solvers of second- and fourth-order equations using Legendre polynomials,'' \emph{SIAM Journal on Scientific Computing}, vol. 15, no. 6, pp. 1489--1505, 1994, doi: 10.1137/0915089.
\bibitem{r5} National Institute of Standards and Technology, \emph{NIST Digital Library of Mathematical Functions, release 1.2.8 (15 september 2026)}. 2026. Accessed: Oct. 07, 2026. [Online]. Available: \url{https://dlmf.nist.gov/}
\bibitem{r6} G. H. Golub and J. H. Welsch, ``Calculation of Gauss quadrature rules,'' \emph{Mathematics of Computation}, vol. 23, no. 106, pp. 221--230, 1969, doi: 10.1090/S0025-5718-69-99647-1.
@@ -87,7 +87,7 @@ The same source reports recompilation of the 2009 C++ program against ARPREC 2.2
\bibitem{r22} A. Gil, J. Segura, and N. M. Temme, ``Fast and accurate computation of classical Gaussian quadratures,'' \emph{SIAM Journal on Scientific Computing}, vol. 48, no. 3, pp. B289--B316, 2026, doi: 10.1137/25M1755448.
\bibitem{r23} F. Johansson and M. Mezzarobba, ``Fast and rigorous arbitrary-precision computation of Gauss--Legendre quadrature nodes and weights,'' \emph{SIAM Journal on Scientific Computing}, vol. 40, no. 6, pp. C726--C747, 2018, doi: 10.1137/18M1170133.
\bibitem{r24} F. Johansson, ``Arb: Efficient arbitrary-precision midpoint-radius interval arithmetic,'' \emph{IEEE Transactions on Computers}, vol. 66, no. 8, pp. 1281--1292, 2017, doi: 10.1109/TC.2017.2690633.
\bibitem{r25} The FLINT Team, \emph{FLINT: Fast library for number [-theory}.-]{+theory, version 3.6.0}.+} 2026. {+Python bindings python-flint 0.9.0.+} Available: \url{https://flintlib.org}
\bibitem{r26} A. Kobel, F. Rouillier, and M. Sagraloff, ``Computing real roots of real polynomials ... And now for real!'' in \emph{Proceedings of ISSAC 2016}, 2016, pp. 303--310. doi: 10.1145/2930889.2930937.
\bibitem{r27} D. A. Bini and L. Robol, ``Solving secular and polynomial equations: A multiprecision algorithm,'' \emph{Journal of Computational and Applied Mathematics}, vol. 272, pp. 276--292, 2014, doi: 10.1016/j.cam.2013.04.037.
\bibitem{r28} U. Storck, ``Verified calculation of the nodes and weights for Gaussian quadrature formulas,'' \emph{Interval Computations}, no. 4, pp. 114--124, 1993.
@@ -99,15 +99,15 @@ The same source reports recompilation of the 2009 C++ program against ARPREC 2.2
\bibitem{r34} O. Guimar\~aes and J. R. C. Piqueira, ``Embedded boundary conditions in spectral methods: A rectangular matrix approach,'' \emph{Mathematics and Computers in Simulation}, vol. 241, no. Part B, pp. 225--237, 2026, doi: 10.1016/j.matcom.2025.10.001.
\bibitem{r35} O. Guimar\~aes and J. R. C. Piqueira, ``Breaking barriers in high-order spectral methods: The intrinsic matrix approach,'' \emph{International Journal for Numerical Methods in Engineering}, vol. 127, no. 5, p. e70281, 2026, doi: 10.1002/nme.70281.
\bibitem{r36} T. A. Driscoll and N. Hale, ``Rectangular spectral collocation,'' \emph{IMA Journal of Numerical Analysis}, vol. 36, no. 1, pp. 108--132, 2016, doi: 10.1093/imanum/dru062.
\bibitem{r37} B. N. Parlett, \emph{The symmetric eigenvalue problem}. {+Philadelphia, PA:+} Society for [-Industrial;-]{+Industrial and+} Applied Mathematics, 1998. doi: 10.1137/1.9781611971163.
\bibitem{r38} The MPFR Team, \emph{GNU MPFR manual}. Accessed: Oct. 07, 2026. [Online]. Available: \url{https://www.mpfr.org/mpfr-4.2.2/mpfr.html}
\bibitem{r39} L. Fousse, G. Hanrot, V. Lef\`evre, P. P\'elissier, and P. Zimmermann, ``MPFR: A multiple-precision binary floating-point library with correct rounding,'' \emph{ACM Transactions on Mathematical Software}, vol. 33, no. 2, p. 13, 2007, doi: 10.1145/1236463.1236468.
\bibitem{r40} T. Granlund and The GMP Development Team, \emph{GNU MP: The GNU multiple precision arithmetic [-library}.-]{+library, version 6.3.0}. 2023.+} Available: \url{https://gmplib.org}
\bibitem{r41} D. K. Faddeev and V. N. Faddeeva, \emph{Computational methods of linear algebra}. San Francisco, CA: W. H. Freeman, 1963.
\bibitem{r42} A. S. Householder, ``Dandelin, Lobacevskii, or Graeffe?'' \emph{American Mathematical Monthly}, vol. 66, no. 6, pp. 464--466, 1959, doi: 10.1080/00029890.1959.11989328.
\bibitem{r43} G. Malajovich and J. P. Zubelli, ``Tangent Graeffe iteration,'' \emph{Numerische Mathematik}, vol. 89, no. 4, pp. 749--782, 2001, doi: 10.1007/s002110100278.
\bibitem{r44} A. Meurer \emph{et al.}, ``SymPy: Symbolic computing in Python,'' \emph{PeerJ Computer Science}, vol. 3, p. e103, 2017, doi: 10.7717/peerj-cs.103.
\bibitem{r45} The mpmath Development Team, \emph{Mpmath: A python library for arbitrary-precision floating-point [-arithmetic}.-]{+arithmetic, version 1.3.0}. 2023.+} Available: \url{https://mpmath.org}
\bibitem{r46} D. H. Bailey, Y. Hida, X. S. Li, and B. Thompson, ``ARPREC: An arbitrary precision computation package,'' Lawrence Berkeley National Laboratory, 2002.
\end{thebibliography}
\endgroup

```
