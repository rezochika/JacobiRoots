# Designed draft: route S in Table 8 — rows and replacement text

*2026-10-16. Edits to* JacobiRoots: Certified Gauss–Jacobi Nodes and Weights for Rational Parameters *(the TOMS-style "designed" draft, PDF of 2026-10-07 21:36 UTC). They add the eight idle-machine route-S comparisons from `reproducibility/results/2026-10-07-windows-compare-single-quiet/` (commit `6b0b19d`, in release v1.0.2) to Table 8, and rewrite the text that depended on their absence.*

Contents:
- **Requested:** Table 8 (§1), §10.3 (§3), §11 (§4) and the abstract (§5).
- **Required for consistency:** without these, the new rows contradict the article. They are in §2 (§10.2) and §6 (§9.1, §9.2, §12, §7, §9.4, ref. [7]).
- The LaTeX rows are in [2026-10-16-designed-table8-route-s.tex](2026-10-16-designed-table8-route-s.tex).

Every number was recomputed from the saved JSON reports by an independent script. Three independent reviews then checked the draft: numbers, whole-article consistency and a referee critique. Their corrections are incorporated. §8 gives the source of each number.

---

## 1. Table 8

### 1.1 New panel (append after the $(\alpha,\beta)=(1/3,-1/4)$ G panel)

| Route | n | d | node(s) | J_b | A_i | J_p | A_p |
|---|---:|---:|---|---:|---:|---:|---:|
| *Route S: selected node and weight, (α, β) = (1/3, −1/4)* | | | | | | | |
| S | 10⁴ | 50 | k = 5000 | 0.0575 | 0.125 | 0.0694 | 0.230 |
| S | 10⁵ | 50 | k = 0 | 0.527 | 1.28 | 0.539 | 1.39 |
| S | 10⁵ | 50 | k = 50 000 | 0.556 | 1.24 | 0.568 | 1.35 |
| S | 10⁶ | 30 | k = 500 000 | 5.21 | 13.5 | 5.22 | 13.7 |
| S | 10⁶ | 100 | k = 0 | 6.18 | 15.3 | 6.20 | 15.6 |
| S | 10⁷ | 20 | k = 5 000 000 | 47.8 | 178 | 47.8 | 179 |
| S | 100 | 1000 | k = 0 | 0.0351 | 0.00660 | 0.0470 | 0.110 |
| S | 50 | 10000 | k = 0 | 37.8 | 0.235 | 37.8 | 0.343 |

- **No "s.d." entries:** every JacobiRoots whole-process time is at least twice that session's 11.9 ms baseline, so every row has a baseline-adjusted value.
- **Index format:** the index is grouped with thin spaces, as in Table 5 and the v1.0.2 formatter. Write the existing L row as k = 250 000 to match.
- **Layout:** p.25 has room for about four more rows, and the panel needs nine. The float will move and later pages will reflow. Consider `[p]` placement, and re-check the page references after inserting.

### 1.2 Caption

**Current:**
> Completed comparisons from the source measurements. L: Arb Gauss–Legendre; G: author-written FLINT isolation plus Arb weights. Parameters for G are indicated by panel. All times are seconds. *J_b*: baseline-adjusted JacobiRoots process time; *A_i*: alternative in-process delivery time; *J_p*, *A_p*: whole-process times. These boundaries are not identical kernels. "s.d." denotes a start-up-dominated case without a baseline-adjusted ranking.

**Replacement:**
> Completed comparisons from the source measurements. L: Arb Gauss–Legendre; G: author-written FLINT isolation plus Arb weights; S: author-written selected-node route on Arb, measured in a separate session with a stricter load gate (Section 10.2). Parameters for G and S are indicated by panel. All times are seconds. *J_b*: baseline-adjusted JacobiRoots process time, using the trivial-run baseline of its session; *A_i*: alternative in-process delivery time; *J_p*, *A_p*: whole-process times. These boundaries are not identical kernels. "s.d." denotes a start-up-dominated case without a baseline-adjusted ranking.

---

## 2. §10.2 Measured routes and timing boundaries (required)

Table 8 sits in §10.2, which currently defines only routes L and G.

**Paragraph 1.** Replace the sentence "Both routes produce the same numerical deliverable as JacobiRoots." with:
> Route S, written by the authors in Python on python-flint with the machinery of the reference checker (Section 8.2), computes one selected node and its weight from scratch: Sturm counts in ball arithmetic bracket the zero, Newton steps with precision doubling refine it, Sturm counts at exact dyadic points prove its index, and (16) with Arb's `lgamma` gives the weight; precision is raised when a rounding is undecided. All three routes produce the same numerical deliverable as JacobiRoots.

**Paragraph 1, last sentence.** Append:
> In the route-S records, the eight selected nodes and weights agreed in the same way.

**Paragraph 2, baseline.** Replace "The former subtracts the median of `-n 2 -d 1 -w -q`, 12.6 milliseconds, from the full-process median." with:
> The former subtracts the median of `-n 2 -d 1 -w -q` measured in the same session, 12.6 milliseconds for routes L and G and 11.9 milliseconds for route S, from the full-process median.

**Paragraph 2, A_i.** Replace "The alternative's in-process time includes library calls over all precision attempts and exact rounding decisions, but excludes Python start-up and import." with:
> The alternative's in-process time includes its library calls over all precision attempts and its exact rounding decisions—for route S also the interpreted Python code that issues those calls—but excludes Python start-up and imports.

**Paragraph 3, Python start-up.** Replace "Python start-up and import alone took 67.7 milliseconds in the reported environment." with:
> Python start-up and import alone took 67.7 milliseconds in the L/G session and 69.6 milliseconds in the route-S session.

**Paragraph 3, start-up rule.** Replace "below twice the trivial-run baseline" with "below twice its session's trivial-run baseline".

**Paragraph 3, load gate.** Replace "Runs start after system-wide load falls below 15%; this threshold does not control load during execution." with:
> Routes L and G start each run after system-wide load falls below 15%; their recorded load during the runs was 0.0–81.2%. The route-S session ran with no other benchmark active and gated each run at 10%; its recorded load was 6.2–25.0%. Both ranges include the measured process. Neither threshold controls load during execution.

*Provenance:* the JSON records the gates and the load ranges. "No other benchmark active" is stated in commit `6b0b19d` and `reproducibility/README.md`, not in the JSON; keep it only if you attest it. Unlike the first draft of these edits, this version drops "otherwise idle" and "five minutes below 8%".

The sampling rule ("five fresh processes per side, or three when a run takes at least ten seconds") already holds for the route-S session.

---

## 3. §10.3 Results and interpretation

### 3.1 Paragraph 2 (route G): make it specific to complete rules

As written, it is now contradicted by the S rows at the same pair (1/3, −1/4), where n = 100 favors route S and the n = 50 row is not start-up dominated.

**Current (first sentence and the "n ≤ 50" sentence):**
> For the two general pairs (1/2, −1/3) and (1/3, −1/4), the baseline-adjusted comparisons favor JacobiRoots for 100 ≤ n ≤ 400. […] At n ≤ 50 the adjusted estimate is start-up dominated.

**Replacement:**
> Against route G, at the two general pairs (1/2, −1/3) and (1/3, −1/4), the baseline-adjusted comparisons favor JacobiRoots's complete rules for 100 ≤ n ≤ 400. […] For complete rules with n ≤ 50 the adjusted estimate is start-up dominated.

### 3.2 Paragraph 3 (route S): replace with two paragraphs

**Current:**
> A separately implemented route S computes a selected node and its weight from scratch using Sturm bracketing, Newton refinement, a dyadic index proof and the derivative weight formula. It therefore demonstrates that selected certified pairs can be assembled from generic Arb components without all other nodes. Its earlier timings overlapped another benchmark, and a completed controlled rerun is not supplied with this manuscript. No quantitative route-S speed ranking is consequently asserted here. The algorithmic capability and the distinction between its interpreter overhead and JacobiRoots's compiled implementation remain relevant independently of that missing comparison.

**Replacement:**
> Route S demonstrates that selected certified pairs can be assembled from generic Arb components without all other nodes. Its rows in Table 8 come from a session with no other benchmark running and a 10% load gate before each run (Section 10.2). An earlier session that overlapped another benchmark is not used; it gave the same ranking in all eight cases under both boundaries. For $10^4 \le n \le 10^7$ and $20 \le d \le 100$, JacobiRoots delivered the pair 2.2–3.7 times faster under the baseline-adjusted boundary and 2.4–3.7 times faster as whole processes. In these cases route S's compute time per recurrence step of one pass was 0.95–1.26 microseconds, and one counting step took 0.60–0.88 microseconds at precisions from 141 to 1184 bits. This weak dependence on precision indicates that per-call interpreter overhead rather than arithmetic dominates, so the ranking compares the two implementations rather than the two algorithms. Route S made 12 or 13 recurrence passes (Sturm counts, Newton steps and the weight product) in these cases, 16 at $d = 1000$ and 19 at $d = 10^4$.
>
> At high precision and low degree the baseline-adjusted ranking reverses. For $n = 100$, $d = 1000$, route S was 5.3 times faster under that boundary, although interpreter start-up and imports made JacobiRoots 2.3 times faster as a whole process. For $n = 50$, $d = 10^4$, route S was faster under both boundaries, by 161 and 110 times (0.235 and 0.343 seconds against 37.8 seconds). In both runs JacobiRoots's Newton and certificate timers, which start after normalization (Section 7.1), recorded almost none of its time: 0.00 seconds each at $d = 1000$, and 0.02 and 0.03 seconds at $d = 10^4$. As in Section 9.2, the remaining time apart from start-up is spent mainly in the MPFR log-gamma enclosure of $\mu_0$ (Section 6.1); route S evaluates (16) with Arb's `lgamma`. Six of these parameter sets also appear in Table 5, whose native runs, without `-q`, were not load-gated. Their Table 5 times, two of them minima of four runs, are 2% lower to 20% higher than the $J_p$ values here.

### 3.3 Paragraph 4 (exact ties), second sentence

Replace "The L/G timing cases contain no decimal tie." with:
> The L, G and S timing cases contain no decimal tie.

In the route-S records, no node was decided as an exact tie (no `node_tie` flag), and every weight rounding was decided.

---

## 4. §11 Limitations and conclusions

### 4.1 Paragraph 3: replace

**Current:**
> The completed comparisons indicate useful regimes, not a universal superiority claim. Arb's specialized routine is preferable in the measured Legendre workloads. The tested general complete rules show a practical advantage over the particular exact-polynomial route at moderate degrees, while selected pairs demonstrate operation at much larger degrees without constructing an entire rule. The controlled route-S timing comparison remains outside the quantitative conclusions. Timings from one Windows machine cannot determine performance on every platform.

**Replacement:**
> The completed comparisons indicate useful regimes, not a universal superiority claim. Once process start-up is excluded, Arb's specialized routine is faster in every measured Legendre workload; as whole processes, JacobiRoots is faster only in the two shortest ones. The tested general complete rules show a practical advantage over the particular exact-polynomial route at moderate degrees, and selected pairs demonstrate operation at much larger degrees without constructing an entire rule. Against the author-written selected-node route on Arb, JacobiRoots was 2.2–3.7 times faster under the baseline-adjusted boundary (2.4–3.7 times as whole processes) for $10^4 \le n \le 10^7$ and $20 \le d \le 100$. This margin compares the two implementations, including that route's interpreter overhead, rather than the two algorithms. At $n = 100$, $d = 1000$ and $n = 50$, $d = 10^4$, the author-written route had the lower baseline-adjusted time, by 5.3 and 161 times; as whole processes it was faster only at $d = 10^4$, by 110 times. JacobiRoots's time there is spent mainly in its log-gamma normalization. Timings from one Windows machine cannot determine performance on every platform.

The Legendre sentence also fixes audit finding comparisons-13.

### 4.2 Optional: paragraph 4 (the last paragraph, "Natural extensions are …")

After "less expensive rigorous normalization at very high precision", add:
> (which accounts for nearly all of JacobiRoots's 37.8 seconds in the $d = 10^4$ selected pair of Table 8)

---

## 5. Abstract: replace the comparison sentence

**Current:**
> Comparisons separate whole-process measurements from baseline-adjusted and in-process timings: Arb's dedicated routine is faster for Legendre parameters, while JacobiRoots is competitive with an author-written generic FLINT route for complete rules at the tested rational parameters.

**Replacement:**
> Comparisons separate whole-process measurements from baseline-adjusted and in-process timings. Once process start-up is excluded, Arb's dedicated routine is faster for Legendre parameters, and JacobiRoots is competitive with an author-written generic FLINT route for complete rules at the tested rational parameters. For one selected node and weight, JacobiRoots was 2.2–3.7 times faster than an author-written Python route on Arb at degrees $10^4$ to $10^7$ with at most 100 digits; at degrees 100 and 50 with 1000 and $10^4$ digits, that route was faster once start-up is excluded, by up to 161 times, where JacobiRoots's log-gamma normalization dominates.

- **Boundaries:** "2.2–3.7 times faster" holds under both boundaries (2.2–3.7 baseline-adjusted, 2.4–3.7 whole-process). The reversal is stated only for the boundary under which it holds both times.
- **Length:** the abstract grows by about 35 words. If the venue's limit is tight, drop the clause "by up to 161 times".
- **Legendre wording:** "once process start-up is excluded" replaces the unqualified "is faster for Legendre parameters", which overstated the result. Under the whole-process columns JacobiRoots is faster in 2 of the 8 Legendre cases (audit finding comparisons-13).

---

## 6. Other required edits

### 6.1 §9.1 (p.20), last sentence

Replace "comparison timings use the separate protocol in Section 10" with:
> comparison timings use the load-gated protocols of Section 10.2

### 6.2 §9.2 (p.23), end of the timing paragraph

After "The causes of the larger timing spreads were not isolated.", add:
> An idle-machine rerun of six of these selected pairs for Table 8 gave medians from 2% above to 17% below their Table 5 values (Section 10.3).

Without this pointer, Table 5's 54.3† and 43.6† appear to contradict Table 8's 47.8 and 37.8 for the same workloads.

### 6.3 Evidence tag: §7, §9.4, §12 and reference [7]

The idle-machine route-S data, and the formatter that computes Table 8's J_b and A_i columns, exist only from tag v1.0.2 onward. The earlier, overlapped route-S session is already in v1.0.1. Use v1.0.2, or the tag you create after the pending documentation fixes, in:

- **§7** (p.16): "retained unchanged in the evidence release v1.0.1 [7]" → "… v1.0.2 [7]".
- **§9.4** (p.23): "The Linux records are retained in the evidence release v1.0.1." → "… v1.0.2."
- **§12** (p.27), first paragraph: "identified by tag v1.0.1, commit 7522b27d9b113e0a357036d866b3becbc8208d37" → "identified by tag v1.0.2, commit 16e13b01d27676444d7e459a5ba61d215b9013ae". Then add:
  > The native, sweep and Linux run records are unchanged from v1.0.1; v1.0.2 adds the route-S comparison session of Table 8, the Windows log of the 139 verification-tool tests (Section 8.3), and the revised table formatter that computes Table 8's baseline-adjusted and in-process columns.
- **§12**, after the native commands, add:
  > Table 8's values are computed from the saved comparison reports by `python -m reproducibility.paper_tables compare table8.tex reproducibility/results/2026-10-07-windows-compare/compare-arb.json reproducibility/results/2026-10-07-windows-compare-single-quiet/compare-arb.json`.
- **§12, last paragraph** ("machine-readable transcriptions of its reported tables"): no text change, but regenerate the Table 8 transcription in the manuscript-source package so that it includes the S panel and the new caption.
- **Reference [7]** (p.28): URL `https://github.com/rezochika/JacobiRoots/tree/v1.0.2`; "Evidence tag v1.0.2, commit 16e13b01d27676444d7e459a5ba61d215b9013ae; numerical source commit 5fb6e439a5d1d2f905da6b1332611cdf3faa51b9."

The repository is still private; see audit item 1.1. These links resolve for referees only once it is public, or once a public archive with a DOI replaces them.

### 6.4 Checked, no change needed

- **Table 7, route-S row:** it describes capability only.
- **§10.1:** "a generic user-written route can provide related certified outputs" is generic and remains true.
- **§10.3 exact-tie paragraph, last sentence:** "neither its weight path nor the described route S has an exact weight-tie resolver" remains true.
- **The L and G rows of Table 8:** unchanged; all 24 match the v1.0.2 formatter.

---

## 7. What changed after the independent checks

Compared with the first version of this file:

- **Boundaries:** the abstract and §11 now name the timing boundary for the reversal. At d = 1000 route S is faster only once start-up is excluded; as a whole process JacobiRoots was 2.3× faster there.
- **The G paragraph** of §10.3 is now restricted to complete rules. Otherwise it contradicts the n = 100 and n = 50 S rows.
- **Route S definition:** route S is now defined in §10.2, where its rows appear. A_i's definition covers route S's interpreted code.
- **Interpreter overhead:** the claim is now presented as an inference, with its evidence (per-step time nearly independent of precision).
- **Removed claims:**
  - "about four python-flint calls per step": the code makes 5–8 per step.
  - "implementation-independent cost": the passes are reported as plain counts.
  - "otherwise idle machine".
- **Timers:** the timer sentence now quotes the printed values. "At most 0.05 s" was not established, because the timers print to 0.01 s.
- **Table 5 comparison:** the sentence says "parameter sets", not "commands", because Table 5 ran without `-q`. It notes the two minima-of-four values, and it compares against J_p.
- **New knock-on edits:** the tie sentence, §9.1, §9.2, the §12 tag text, the Table 8 command, the transcription, and the start-up rule per session.
- **Corrections to this file:** the source labels, two roundings, the v1.0.2 description and the paragraph number of the optional §11 insertion.

---

## 8. Where every number comes from

All values come from `reproducibility/results/2026-10-07-windows-compare-single-quiet/compare-arb.json` (generated 2026-10-07 22:06:23 UTC; all 8 cases passed the cross-check), except where another file is named. The ratios use Table 8's A_i, which is compute plus exact rounding checks. The companion `compare-arb.md` column "JR net vs compute" divides by compute alone, so it prints 5.4× and 168× for the two high-precision cases.

| Value in the text | Source |
|---|---|
| J_b, A_i, J_p, A_p (all eight rows) | `medians.jr_wall − baselines.jacobiroots_trivial.median`; `medians.alt_compute + medians.alt_exact_checks`; `medians.jr_wall`; `medians.alt_wall`. Three significant digits, as in v1.0.2 `paper_tables.delivery()` and `sig3()` |
| 2.2–3.7× (baseline-adjusted, d ≤ 100) | A_i/J_b: 2.18, 2.43, 2.23, 2.59, 2.48, 3.72 |
| 2.4–3.7× (whole process, d ≤ 100) | A_p/J_p: 3.31, 2.57, 2.38, 2.62, 2.51, 3.74 |
| 5.3× and 2.3× (n = 100, d = 1000) | J_b/A_i = 0.03507/0.00660; A_p/J_p = 0.1099/0.0470 |
| 161× and 110× (n = 50, d = 10⁴) | J_b/A_i = 37.821/0.23461; J_p/A_p = 37.833/0.34338 |
| Same ranking in the earlier session | `-compare-single/compare-arb.json`: the same winner in all 8 cases under both boundaries (its own baseline 13.0 ms) |
| 11.9 ms and 69.6 ms (S); 12.6 ms and 67.7 ms (L/G) | `baselines.jacobiroots_trivial` and `baselines.worker_interpreter_import_flint` medians of the two reports |
| 10% and 15% gates; load 6.2–25.0% (S) and 0.0–81.2% (L/G) | `settings.load_threshold`; min/max of `medians.run_busy_range` over each report's cases |
| 0.95–1.26 µs per step of a pass; 0.60–0.88 µs per counting step at 141–1184 bits | `compare-arb.md` cost-model table ("compute per step"; "one count per step"), the six d ≤ 100 cases |
| Passes 12, 12, 12, 12, 13, 13, 16, 19 | `medians.alt_passes` (Sturm counts + log-derivative + ratio product) |
| Timers 0.00 + 0.00 s (d = 1000), 0.02 + 0.03 s (d = 10⁴) | `crosscheck.jr_untimed.summary` (`newton=`, `certificate=`, each printed to 0.01 s); timers start after normalization (`main.cpp:1255–1281`) |
| Table 5 vs Table 8: −2% to +20%; "2% above to 17% below" | Table 5 cells 0.648, 0.621, 5.13, 6.06, 54.3†, 43.6† against J_p 0.539, 0.568, 5.22, 6.20, 47.8, 37.8 (Table 5 / J_p = 1.20, 1.09, 0.98, 0.98, 1.14, 1.15) |
| No decimal tie in the S cases | No `node_tie` flag in the quiet report; all node and weight roundings decided |
| 5,013 + 5,013 (L/G); 8 + 8 (S) | `crosscheck` counts in the two reports |

**Supporting checks, not for the paper.** These were run on the audit's scratch build (MinGW with Anaconda MPFR 4.2.1, whose absolute times are not comparable with the article's), timing the selected pair with and without `-w`:

| Request | Trivial run | Without `-w` | With `-w` |
|---|---|---|---|
| d = 10⁴, n = 50 | — | 0.21 s | 146 s |
| d = 1000, n = 100 | 33 ms | 44 ms | 114 ms |

In both cases the weight normalization, not the root, accounts for most of the work. A root-only rerun of these two requests on the evidence machine would let the article state this from its own records.
