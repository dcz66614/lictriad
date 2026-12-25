# P073 LicTriad — Final Review R1 Brief

Please review independently. Think independently and do not defer to the
authors' framing （独立思考，不要迎合）: if this is packaging of existing
tools rather than a real measurement/tool contribution, say so and fail it.

## What this is
lic-triad: registry-side, pre-install PyPI licence-consistency audit.
Cross-checks PEP 639 License-Expression, legacy License field and Trove
classifiers (PEP 639 must-not-infer ambiguity semantics) against each
other and the bundled wheel licence file fetched by HTTP Range.
Measured on a preregistered stratified sample of 550 packages from the
15,000 most-downloaded PyPI projects (frame last_update 2026-12-01,
fetched 2026-12-24), against a faithful pip-licenses 6.0.2 --from=mixed
baseline (9/9 verified against the real tool).

## Coverage statement （覆盖声明）
Attachments (8): paper.pdf, paper.tex, RESULTS_SUMMARY.md, summary.json,
SPEC_FREEZE.md, NOVELTY_REVIEW.md, METHOD_NOTE.md, RESEARCH_REVIEW.md.
These cover claims, numbers (summary.json is the single source), novelty
boundary, method and known weaknesses. Source, tests, snapshot data and
release zip are in the Drive project folder (see RESULTS_SUMMARY /
release info); if you cannot read an attachment, say which one rather
than assuming its content.

## Main results (incl. negative)
Silent-risk (baseline non-UNKNOWN while declared sources conflict or are
ambiguous): 161/550 (29.3%, 95% CI
25.6-33.2%), frame-weighted
34.1%; by tier 15.0% / 29.3% / 32.7% /
35.3%. Strict sensitivity excluding expression-resolved redundant
classifier flags: 140/550 (25.4%). Ambiguous
classifier 23.1%, free-text legacy 8.0%, no bundled licence file 10.7%,
missing-all 4.4%, conflict only 0.5%, unknown classifier 0. Manual
precision 35/40 (87.5%, single annotator). Bandwidth: 1.20% of total
wheel bytes fetched; median 1.7% for wheels over 1 MB (81.4% median
overall because most wheels are smaller than the zip tail).

## Live prior-art check (2026-12-24)
Full queries/URLs in NOVELTY_REVIEW.md. Key sources:
- https://github.com/python/peps/blob/main/peps/pep-0639.rst
- https://github.com/python/peps/blob/main/peps/pep-0639/appendix-mapping-classifiers.rst
- https://pypi.org/project/pip-licenses/6.0.0b14/
- http://yaohehe.github.io/2026-12-10-one-license-four-texts-spdx-metadata-and-license-en.html
- https://mcaffer.com/2019/04/Packaging-license-text
- https://github.com/shcherbak-ai/licenseal

## Unverified list （未核实清单）
1. No head-to-head against ScanCode/ClearlyDefined on the same sample.
2. No independent-model （异模型） review; RESEARCH_REVIEW is same-agent.
3. Manual precision single-annotator; no inter-rater check.
4. Smallest-wheel licence files assumed representative of platform wheels.
5. Novelty search was six targeted queries, not systematic-review grade.
6. Paper PDF built with ReportLab; paper.tex not compiled (no TeX on VM).
7. Long tail beyond rank 15,000 unmeasured.

## Verdict requested
End your reply with exactly one of these literal lines:
FINAL_VERDICT: PASS
FINAL_VERDICT: REVISE
FINAL_VERDICT: FAIL
If REVISE, list blocking items numbered. If FAIL on novelty/packaging
grounds, say so explicitly; the project will be archived honestly rather
than re-titled.

请使用谷歌云盘以及任何需要的插件，如果有了的话就算了。
