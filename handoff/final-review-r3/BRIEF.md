# P073 LicTriad — Final Review R3 Brief (R2 REVISE response)

Please review independently. Think independently and do not defer to the
authors' framing （独立思考，不要迎合）: if the corrected measurement is
still packaging of existing tools (licenseal, ScanCode, ClearlyDefined,
remotezip, pip-licenses) rather than a real contribution, say so and
fail it. R1 and R2 were right on headline inflation, script-labelled
"manual precision", and buggy-fetcher bandwidth; judge what remains.

## What this is
lic-triad: registry-side, pre-install PyPI licence-consistency triage
heuristic. Cross-checks PEP 639 License-Expression, legacy License
field and Trove classifiers (PEP 639 must-not-infer ambiguity
semantics) against each other and the bundled wheel licence file
fetched by HTTP Range. Preregistered stratified sample of 550 from
the 15,000 most-downloaded PyPI projects (frame 2026-12-01, fetched
2026-12-24), faithful pip-licenses 6.0.2 --from=mixed baseline
(all-branch fixture 26/26 against the real tool).

## Coverage statement （覆盖声明）
Attachments (8): paper.pdf, paper.tex, RESULTS_SUMMARY.md,
summary.json, SPEC_FREEZE.md, NOVELTY_REVIEW.md, METHOD_NOTE.md,
RESEARCH_REVIEW.md. summary.json is the single source of numbers and
now embeds the manual-audit labels. Source, tests, snapshot,
research/MANUAL_AUDIT_R2.md and release zip are in the Drive project
folder; if you cannot read an attachment, say which one.
paper.pdf is pdflatex-compiled from paper.tex (5 pages).

## Headline (unchanged) and corrected supporting numbers
Truly-unresolved 76/550 (13.8%, 95% CI 11.2-17.0%), frame-weighted
16.9%; tiers 4.0% / 14.0% / 16.7% / 17.3%. Preregistered comparator
161/550 (29.3%), strict 140/550 (25.5%), bug-fixed 153/550 (27.8%).
Bandwidth (fixed fetcher, all 534 wheels): 35,634,397 /
2,250,813,623 bytes = 1.58%; median 2.2% for wheels over 1 MB,
81.4% overall. Licence files: 497 ok / 37 true NO_LICENSE_FILE /
16 NO_WHEEL / 0 FILE_TOO_LARGE / 0 fetch errors.

## Point-by-point response to R2's 4 blocking items
1. "Manual precision" was script relabeling: conceded and renamed
   programmatic reconciliation everywhere (20/40 retained of the
   original 40). New manual audit of the headline subset: random
   40 of the 76 truly-unresolved (random.Random(7302) over
   rank-sorted 76), per-case reading of raw metadata + bundled
   licence-file text against a pre-fixed rubric (CORRECT iff
   baseline output alone cannot determine exact licence/version/
   relation or contradicts other evidence; INCORRECT iff baseline
   itself names exact licence+version). Result 32/40 (80.0%)
   CORRECT; 8 incorrect are full-text/version-explicit legacy
   fields (kiwisolver, nbconvert, scikit-image, jupyter-console,
   statsforecast, cf-xarray, dynamic-network-architectures,
   paper-qa) the rule over-flags. Per-case justifications in
   summary.json manual_audit_r2.labels and
   research/MANUAL_AUDIT_R2.md. Reviewer-named boundary cases
   checked separately, both CORRECT: teradataml (proprietary terms
   only in bundled LICENSE.pdf), rfc3987-syntax (MIT expression/file
   vs Apache classifier disagreement). Single annotator (agent),
   no inter-rater check — disclosed, not independent human labels.
2. Bandwidth/FILE_* mixed fetcher basis: fixed fetcher re-run on
   ALL 534 version-pinned wheels (experiments/refetch_all_wheels.py,
   2026-12-24, 0 errors, 429-stop/resume). Bandwidth regenerated:
   1.58% total (supersedes buggy 1.20% / 27,060,710 bytes), median
   >1 MB 2.2%. FILE_* regenerated on same basis: FILE_EXTRA 45/550,
   FILE_MISMATCH 8/550, FILE_UNRECOGNISED 30/550, NO_LICENSE_FILE
   37/550 (37/534 wheels). Original buggy bytes preserved per
   record in snapshot.
3. Double rounding: all percentages now computed directly from k/n
   (build_paper.pct); 140/550 = 25.5% everywhere, erroneous
   "not 25.5% as misstated" notes deleted; verify_all fails if
   25.4% appears in generated docs.
4. CLI/paper contradiction: exit code now defaults to
   truly-unresolved; --legacy-silent-risk restores preregistered
   definition (test_cli_exit_code_truly_unresolved_default).
   NOVELTY_REVIEW pip-licenses link updated to
   https://pypi.org/project/pip-licenses/ . Non-blocking item:
   unverified yaohehe blog removed from paper references, demoted
   to non-core in NOVELTY_REVIEW, no claim relies on it.

## Unverified list （未核实清单）
1. No head-to-head against ScanCode/ClearlyDefined/licenseal on the
   same sample; whether they flag the same 76 is unverified.
2. No independent-model （异模型） review; RESEARCH_REVIEW is
   same-agent. Manual audit is single-annotator (agent), no
   inter-rater check.
3. Smallest-wheel licence files assumed representative of platform
   wheels.
4. Novelty search was targeted queries, not systematic-review grade.
5. Long tail beyond rank 15,000 unmeasured.
6. yaohehe blog citation unverified (removed from paper).

## Verdict requested
End your reply with exactly one of these literal lines:
FINAL_VERDICT: PASS
FINAL_VERDICT: REVISE
FINAL_VERDICT: FAIL
If REVISE, list blocking items numbered. If FAIL on novelty/packaging
grounds, say so explicitly; the project will be archived honestly
rather than re-titled.

请使用谷歌云盘以及任何需要的插件，如果有了的话就算了。
