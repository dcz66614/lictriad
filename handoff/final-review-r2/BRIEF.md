# P073 LicTriad — Final Review R2 Brief (R1 REVISE response)

Please review independently. Think independently and do not defer to the
authors' framing （独立思考，不要迎合）: if the corrected measurement is
still packaging of existing tools (licenseal, ScanCode, ClearlyDefined,
remotezip, pip-licenses) rather than a real contribution, say so and
fail it. R1 was right that our headline was inflated; we have lowered
it and downgraded the tool claim. Judge what remains, not what we
originally claimed.

## What this is
lic-triad: registry-side, pre-install PyPI licence-consistency triage
heuristic. Cross-checks PEP 639 License-Expression, legacy License
field and Trove classifiers (PEP 639 must-not-infer ambiguity
semantics) against each other and the bundled wheel licence file
fetched by HTTP Range. Measured on a preregistered stratified sample
of 550 packages from the 15,000 most-downloaded PyPI projects (frame
last_update 2026-12-01, fetched 2026-12-24), against a faithful
pip-licenses 6.0.2 --from=mixed baseline (all-branch fixture 26/26
against the real tool).

## Coverage statement （覆盖声明）
Attachments (8): paper.pdf, paper.tex, RESULTS_SUMMARY.md,
summary.json, SPEC_FREEZE.md, NOVELTY_REVIEW.md, METHOD_NOTE.md,
RESEARCH_REVIEW.md. These cover claims, numbers (summary.json is the
single source), novelty boundary, method, R1 corrections and known
weaknesses. Source, tests, snapshot data, manual-precision per-case
table and release zip are in the Drive project folder; if you cannot
read an attachment, say which one rather than assuming its content.
paper.pdf is now truly LaTeX-compiled from paper.tex (pdflatex,
5 pages); a ReportLab rendering is kept in the release as
paper_reportlab.pdf.

## New headline
Truly-unresolved rate (baseline non-UNKNOWN while no precise declared
source resolves the ambiguity/conflict): 76/550 (13.8%, 95% CI
11.2-17.0%), frame-weighted 16.9%; by tier 4.0% / 14.0% / 16.7% /
17.3%. Preregistered silent-risk retained as comparator: originally
reported 161/550 (29.3%, frame-weighted 34.1%), strict sensitivity
140/550 (25.4%); bug-fixed recomputation 153/550 (27.8%), strict
132/550 (24.0%). Manual precision re-reviewed: 20/40 (50.0%), below
the preregistered 0.70 gate; tool claim downgraded to triage
heuristic in the abstract.

## Point-by-point response to R1's 8 blocking items
1. Headline inflation: fixed. Coarse classifiers resolved by
   legacy-SPDX/expression in the baseline output are excluded;
   truly-unresolved 76/550 is the headline, preregistered numbers
   transparently retained with definition difference stated
   (RESULTS_SUMMARY three-layer table, METHOD_NOTE).
2. Precision rubber stamp: same 40 re-reviewed under one consistent
   truly-unresolved rule; 15 labels flipped, 20/40 (50.0%), gate
   0.70 FAIL, claim downgraded. Per-case table in
   research/MANUAL_PRECISION_R1.md (Drive/release), labels in
   data/manual_labels_r1.json.
3. NO_LICENSE_FILE false positives: all 59 rechecked by central
   directory Range listing (version-pinned wheel, sequential).
   22 recovered (licence file present), 37 true no-licence-file,
   0 FILE_TOO_LARGE, 0 fetch errors; 16 NO_WHEEL separate.
   Denominators stated (37/550, 37/534 wheels). Root cause was not
   the 300 kB cap (0 cases) but slicing the 64 kB zip tail at a
   negative offset when the central directory exceeded it (scipy,
   torch, botocore...). Fetch/core classification fixed
   (FILE_TOO_LARGE recorded, never silently dropped) with tests.
4. CONFLICT proprietary bug: generic Other/Proprietary vs
   LicenseRef-NVIDIA-Proprietary is one proprietary family;
   CONFLICT 3 -> 2 (Apache vs Proprietary and CC-BY-ND vs MIT
   remain), regression tests added.
5. Fetch 538 vs 550: fetch_meta sample_n=538 was a counting bug
   (pilot exclusion applied to census stratum, 88+150*3); snapshot
   is the preregistered 550 (full census incl. all 12 pilot census
   ranks + 3x150, pilot excluded from random strata), 534 wheels,
   16 no-wheel, 497 with licence files after recheck. Reconciliation
   table in RESULTS_SUMMARY and summary.json (single source).
6. pip-licenses mixed baseline: all-branch fixture table (26 cases:
   expression present/absent/empty/UNKNOWN, meta
   present/absent/empty/UNKNOWN, classifier present/absent, bare
   OSI excluded, DFSG not excluded, dedup, no stripping) verified
   26/26 against the real 6.0.2 select_license_by_source; one
   branch bug fixed (expression "UNKNOWN" suppressed legacy).
   Installed-package check 8/8 in check venv (9/9 originally).
7. paper.tex: all % escaped (verified mechanically), numbers synced
   to summary.json, 25.5% corrected to 25.4% (140/550) with the
   misstatement disclosed, true pdflatex compile (5 pages, no log
   errors) replaces the ReportLab PDF as paper.pdf; ReportLab
   version retained as paper_reportlab.pdf.
8. Prior art corrected live 2026-12-24 (URLs + read date in
   NOVELTY_REVIEW): licenseal is a closer registry-side neighbour
   than stated; Discourse 2025 is a standards discussion, not a
   study; MSR 2024 (Wu et al.) mined licence metadata pre-PEP-639;
   remotezip already does Range zip access. Unverified citations
   (safeguard.sh blog, MITNC issue, ferdousazad blog, awesome-list
   as evidence) deleted from NOVELTY_REVIEW and paper references.

## Unverified list （未核实清单）
1. No head-to-head against ScanCode/ClearlyDefined/licenseal on the
   same sample; whether they flag the same 76 is unverified.
2. No independent-model （异模型） review; RESEARCH_REVIEW is
   same-agent.
3. Manual precision single-annotator; no inter-rater check.
4. File-level findings for the 475 originally-ok packages may
   undercount extra licence files on many-file wheels (only the 59
   flagged were rechecked).
5. Smallest-wheel licence files assumed representative of platform
   wheels.
6. Novelty search was targeted queries, not systematic-review grade.
7. Long tail beyond rank 15,000 unmeasured.

## Verdict requested
End your reply with exactly one of these literal lines:
FINAL_VERDICT: PASS
FINAL_VERDICT: REVISE
FINAL_VERDICT: FAIL
If REVISE, list blocking items numbered. If FAIL on novelty/packaging
grounds, say so explicitly; the project will be archived honestly
rather than re-titled.

请使用谷歌云盘以及任何需要的插件，如果有了的话就算了。
