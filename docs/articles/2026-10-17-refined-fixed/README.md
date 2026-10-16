# Both refined drafts, fixed (2026-10-17)

These are the two refined drafts of 16 October with the review fixes and the authors' decisions applied:

- **OPM:** *Orthogonal-Polynomial Methods for Boundary-Value Problems and Secular Equations*, the companion report. Its sources are in `v5/`.
- **JR:** *JacobiRoots: Certified Gauss-Jacobi Nodes and Weights for Rational Parameters*. Its sources are in `designed/`.

The review behind the fixes is [docs/audits/2026-10-16-refined-drafts-review.md](../../audits/2026-10-16-refined-drafts-review.md).

| | OPM | JR |
|---|---|---|
| Fixed draft | `pdf/OPM-fixed.pdf` (36 pp.) | `pdf/JR-fixed.pdf` (33 pp.) |
| Refined draft as received, rebuilt | `pdf/OPM-refined-baseline.pdf` (35 pp.) | `pdf/JR-refined-baseline.pdf` (32 pp.) |
| Change log and word diff | [CHANGES-OPM.md](CHANGES-OPM.md) (68 edits) | [CHANGES-JR.md](CHANGES-JR.md) (42 edits) |
| Sources | `v5/main.tex`, `v5/preamble.tex`, `v5/chunks/*.tex` | `designed/main.tex`, `designed/preamble.tex`, `designed/chunks/*.tex` |

`fixes.patch` is the unified diff of both source trees, from the refined baseline to the fixed drafts. Its paths are `v5/...` and `designed/...`.

`Supplement-S1-formulation-audit.zip` is Supplement S1. Both drafts say it is supplied with the article, so attach it to each submission. The same files are in `reproducibility/formulation_audit/`.

## What changed

- **Dashes.** Every dash is now a plain hyphen. This covers name pairs (Gauss-Jacobi, Cauchy-Schwarz), numeric, section and page ranges, citation ranges ("[12-15]") and the OPM title separator. Neither PDF contains an en dash or an em dash.
- **Lost alignment fixes restored.** The review found alignment fixes that were dropped when the edits were carried into the refined drafts: 12 in OPM and 10 in JR. They are back. Examples: m_G and the angle variable in OPM Section 5.5, the exit-code rules, the Sturm retry sentence in JR Section 5.3, "33.0" for n = 3000, and the two spaces before `radius`.
- **New slips corrected.** Among them: OPM's Python overhead is now "83-104 ms", OPM calls itself "this report", the proposed-enclosure sentence in JR Section 6.1 is reworded, JR Section 9.2 says "four samples per case", the reference punctuation is fixed, and status names no longer break at underscores.
- **Supplement S1** is described as built and verified. It covers 48 cases with 0 failures, and both drafts give the same counts and versions.
- **Licence and access.** Both drafts say "The software is released under the MIT licence. The source-and-evidence snapshots are available to reviewers on request; a public archive with a DOI will accompany publication."
- **Author information.** The title blocks and declarations have marked placeholders in square brackets.
- **Route S.** The unattested clause that no other benchmark was running is gone from JR. OPM keeps its S* rows as exploratory and points to the load-gated rerun in JR.
- **Overlap and AI use.** The two drafts now describe each other the same way. JR Section 1.2 also names the shared L and G comparison runs. The AI-use statements are identical and credit Claude Code with the S1 formulation audit.

## Checks

- **Build:** both drafts compile with Tectonic (XeTeX) without errors.
- **Numbering:** unchanged. All 198 OPM labels and 138 JR labels (sections, equations, tables, results, algorithms, citations) have the same numbers as in the refined baseline.
- **Edit review:** an independent reviewer checked every edit, and both drafts were cross-checked against each other on the shared facts.
- **Supplement S1:** the zip passes `sha256sum -c SHA256SUMS`, and `python -I -S replay_formulation_witnesses.py` prints `RESULT: PASS`.

## Still needed from the authors

- Real affiliations, addresses, e-mail addresses, ORCIDs, corresponding author, funding and competing interests.
- **Repository visibility.** `github.com/rezochika/JacobiRoots` is still private. Create the DOI archive (Zenodo or Software Heritage) before publication and cite it.
- **AI-use statement.** It still credits ChatGPT with "formulation-audit and verification-code preparation". Keep that clause only if it describes earlier work.
- **OPM only:**
  - the issue date;
  - whether to call JR the "primary publication";
  - a reference for the predecessor report v3 (the placeholder is "[identification of the v3 report to be added]");
  - the "Revaz" and "Rezo" name forms in the references.
- **Cover letter:** disclose the companion manuscript to the editor.
- **Layout:** recheck it once the placeholders are replaced. OPM page 36 holds only three references, and the JR placeholders push Section 2 to page 3.

## Porting into the real sources

These sources were rebuilt from the PDFs, because the authors' own files are not on this machine. Carry the changes over with the word diff at the end of each change log. It shows every removed and added phrase in context. The "Changes by section" list explains each edit and the code line or data file behind it.

## Building

Run this from `v5/` or `designed/`:

```
tectonic -X compile main.tex --outdir build
```
