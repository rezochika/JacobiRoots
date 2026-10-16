# Both draft articles, aligned with the JacobiRoots code (2026-10-16)

The authors' LaTeX/Markdown sources were not available, so both drafts were **rebuilt as LaTeX from their PDFs** and then edited. Each draft went through three stages:

- **Baseline:** a faithful transcription of the PDF. Every word, formula and table cell was checked against the original page images. Equation, table, result, algorithm and citation numbering is identical to the original, and nothing was reworded.
- **Aligned:** the baseline plus the verified audit fixes that make the text agree with `main.cpp` (pinned commit `5fb6e43`) and the saved evidence. For the designed draft this also includes the approved route-S rows in Table 8 and the switch of the evidence tag to v1.0.2.
- **Review:** every change was checked against the code or data by its editor and again by an independent reviewer. The two drafts were then cross-checked against each other on the facts both state.

| | v5 | designed |
|---|---|---|
| Rebuilt baseline | `pdf/v5-rebuilt-baseline.pdf` (34 pp.) | `pdf/designed-rebuilt-baseline.pdf` (29 pp.) |
| Aligned | `pdf/v5-aligned.pdf` (35 pp.) | `pdf/designed-aligned.pdf` (32 pp.) |
| Changes (log + word diff) | [CHANGES-v5.md](CHANGES-v5.md) (58 changes) | [CHANGES-designed.md](CHANGES-designed.md) (89 changes) |
| Sources | `v5/main.tex`, `v5/preamble.tex`, `v5/chunks/*.tex` | `designed/main.tex`, `designed/preamble.tex`, `designed/chunks/*.tex` |

[alignment.patch](alignment.patch) is the unified diff from the baseline transcription to the aligned version, covering both drafts.

## Porting the changes into the real sources

The rebuilt sources reproduce the published text. Their layout is only approximate: the originals used pdfTeX font expansion, which XeTeX lacks, so some lines, floats and page breaks fall differently.

To carry the changes into your own `.tex`/`.md` files, apply the word diff at the end of each `CHANGES-*.md`. It shows every removed and added phrase in context. Use the "Changes by section" list in the same file to see why each edit was made and which code lines or data files ground it. If you would rather adopt the rebuilt sources outright, compare every page of `pdf/*-rebuilt-baseline.pdf` with your originals first.

## Building

The sources compile with [Tectonic](https://tectonic-typesetting.github.io/) (XeTeX):

```
tectonic -X compile main.tex --outdir build
```

Run this from `v5/` or `designed/`. Tectonic was installed from conda-forge for this work; TeX Live's `xelatex` should also work.

## Not changed, because they need the authors' decision

These items are listed with reasons in the "Findings not applied" section of each change log:

- **Manuscript overlap.** The two manuscripts publish the same algorithm and native evidence. Designed ref. [30] describes v5 as covering only boundary-value and pencil material, and v5 does not cite the designed paper.
- **Supplement S1** (v5 abstract, §9.3, Table 4) is not in the repository.
- **Repository visibility.** Both drafts cite `github.com/rezochika/JacobiRoots`, which is private. Licence, DOI, declarations and AI-use statements are also unchanged.
- **v5's comparison section** still uses v1.0.1's timing boundaries and the loaded route-S session (labelled exploratory). Only the designed draft was moved to v1.0.2 and the idle-machine rows.
- **Out of scope.** The boundary-value and pencil mathematics of v5 §2–4 and §6–8, which the audit found correct, apart from minor presentation points. Bibliography formatting beyond factual corrections is also unchanged.
- **Wording that needs your attestation.** In the designed draft, "no other benchmark active" for the route-S session (§10.2, §10.3) is recorded only in commit `6b0b19d` and the reproducibility README. Keep it only if you can attest it.
- **Length.** The designed abstract grew from 203 to 259 words, mostly from the route-S sentence.
