# P073 LicTriad — SPEC FREEZE (preregistration)

Frozen 2026-12-24, before the main sample was fetched. Pilot (below)
preceded the freeze and is excluded from the main sample.

## Pain point (user first)

A developer or compliance engineer adding a Python dependency must answer
"what licence am I accepting?" The registry serves up to three declared
answers (PEP 639 `License-Expression`, legacy free-text `License`, Trove
`License ::` classifiers) plus a fourth observed answer (the licence file
bundled in the wheel). Existing single-answer reporters (e.g.
pip-licenses) emit one string and never flag that the sources disagree or
that a classifier is ambiguous in the PEP 639 sense (tools MUST NOT
auto-infer an expression from e.g. `BSD License`). The pain is silent
ambiguity reaching SBOMs and allowlists.

## Tool

`lic-triad` CLI (`src/lic_triad/`): for each PyPI package, fetch registry
metadata and — via HTTP Range requests against the wheel zip central
directory — only the bundled licence files, never the whole wheel.
Normalise each declared source to an SPDX identifier set; fingerprint
licence-file text by distinctive phrases with abstention; emit findings:
MISSING_ALL, AMBIGUOUS_CLASSIFIER, UNKNOWN_CLASSIFIER,
FREE_TEXT_NON_SPDX, AMBIGUOUS_LEGACY, MULTI_CLASSIFIER, CONFLICT,
NO_LICENSE_FILE, FILE_MISMATCH, FILE_EXTRA, FILE_UNRECOGNISED.
Exit 1 iff any package is silent-risk (below).

## Data (real, public)

- Sampling frame: hugovk/top-pypi-packages, 15,000 most-downloaded
  projects, file `top-pypi-packages.min.json`, last_update
  2026-12-01 06:58:41, fetched 2026-12-24 from
  https://hugovk.dev/top-pypi-packages/top-pypi-packages.min.json
  (dataset CC BY 4.0 via its Zenodo record; ranking from PyPI download
  logs). Frame snapshot hash recorded in summary.json.
- Per package: PyPI JSON API https://pypi.org/pypi/<name>/json and the
  smallest wheel file on files.pythonhosted.org (Range requests only).
  PyPI metadata is publisher-supplied public metadata. Fetch date
  2026-12-24; raw JSON sha256 per package stored in the snapshot.
- Snapshot of extracted records: `data/snapshot.jsonl` (with per-package
  hashes) so every number reproduces offline.

## Pilot (pre-freeze, excluded from main sample)

48 packages, 12 per rank tier, seed 7301, metadata only, 2026-12-24:
expression present 24/48, legacy License 19/48, classifier 18/48,
ambiguous classifier 7/48 (14.6%), missing-all 2/48, multi-classifier
1/48, long free-text legacy 1/48. Gate: not degenerate (primary metric
plausibly 5–25%); proceed without taxonomy change. Degenerate-regime
checks: top tier is PEP-639-migrated (expression-heavy), long tail is
classifier/legacy-heavy — hence rank stratification, not a pooled
convenience sample. Selection bias: frame is download-ranked (CI/bots
inflate counts); claims are about the download-ranked frame, not all
PyPI. No grid/threshold tuning: taxonomy is rule-based, frozen here.

## Main sample (frozen)

Strata by frame rank: 1–100 (census, n=100), 101–1000 (n=150),
1001–5000 (n=150), 5001–15000 (n=150); total n=550. Random draw seed
20261224 within strata, pilot packages excluded from random strata
(replaced by next draw); the 1-100 census includes its 12 pilot
packages, fetched fresh in the main run (census means census). Sequential fetch, 0.15 s spacing, one retry on transient error;
HTTP 429 stops the run (recorded, not circumvented).
AMENDMENT 2026-12-24 (before any outcome computed; sequential rate was
~9 packages/min, ETA ~60 min): fetch with 6 concurrent workers, each
package still one PyPI JSON + Range requests, 0.15 s spacing per worker;
429 still stops the run. Sample, taxonomy and metrics unchanged. Fetch failures are
reported, not silently dropped from the denominator statement.

## Preregistered metrics and gates

- PRIMARY: silent-risk rate = share of packages where the faithful
  pip-licenses 6.0.2 `--from=mixed` baseline emits a non-UNKNOWN answer
  while lic-triad flags CONFLICT / AMBIGUOUS_CLASSIFIER /
  AMBIGUOUS_LEGACY / MULTI_CLASSIFIER / FREE_TEXT_NON_SPDX /
  UNKNOWN_CLASSIFIER. Reported overall (frame-weighted), per tier, with
  Wilson 95% intervals. No pass/fail threshold on the rate itself; the
  claim is the measurement. Negative/small results are reported as-is.
- SECONDARY: prevalence of each finding; PEP 639 expression adoption by
  tier; NO_LICENSE_FILE rate; FILE_MISMATCH/FILE_EXTRA rates; bandwidth
  ratio (bytes fetched / wheel size, median + total); baseline UNKNOWN
  rate.
- PRECISION: manual labelling of a random sample of 40 flagged packages
  (seed 4242) against the stored evidence with a written rubric
  (research/EXPERIMENT_PROTOCOL.md); single annotator, disclosed.
  Gate: if precision < 0.7 the tool claim is downgraded to
  "triage heuristic" in the paper abstract.
- Baseline faithfulness gate: reimplementation checked against real
  pip-licenses 6.0.2 output on the build venv's installed packages
  (experiments/baseline_check.py); any mismatch is reported.

## ADR

- ADR-1: No ScanCode/ClearlyDefined dependency. Those are stronger
  file-level scanners / curated databases; lic-triad's increment is
  registry-side, pre-install, three-source declared-consistency triage
  with ambiguity semantics, at Range-request cost. Claiming detector
  superiority over ScanCode would be packaging; we claim none.
- ADR-2: Smallest wheel per package for licence files (platform wheels
  share licence files in the common case); filename+sha256 recorded so
  the choice is auditable. Residual risk disclosed.
- ADR-3: Fingerprint abstention over coverage: unrecognised licence
  files are FILE_UNRECOGNISED, never guessed.
- ADR-4: Paper PDF built with ReportLab (no TeX toolchain on the VM);
  paper.tex is the archival source, generated from the same numbers.

## R1 amendment (2026-12-24, after external final review R1 REVISE)

The preregistration above is unchanged. R1 found the primary metric
definition inflated (coarse classifiers already resolved by precise
legacy/expression values counted as silent risk) and several bugs.
Revised reporting, same snapshot: preregistered numbers retained as
comparator (161/550, strict 140/550 = 25.5%); bug-fixed
recomputation 153/550 (strict 132/550); new headline
truly-unresolved 76/550 (13.8%, frame-weighted 16.9%).
Programmatic reconciliation under the corrected definition:
20/40 retained, tool claim downgraded to triage heuristic as
preregistered. Licence-file recheck: 22/59 NO_LICENSE_FILE were
central-directory fetch false positives, 37 true, 0 over-cap,
16 no-wheel. Paper PDF now LaTeX-compiled (pdflatex available;
ADR-4 ReportLab rendering kept as paper_reportlab.pdf).

## R2 amendment (2026-12-24, after external final review R2 REVISE)

Preregistration unchanged. R2 corrections: (1) R1 'manual precision
20/40' renamed programmatic reconciliation (script relabeling);
new per-case manual audit of random 40/76 truly-unresolved
(seed 7302): 32/40 CORRECT, single annotator. (2) Fixed fetcher
re-run on all 534 wheels; bandwidth and FILE_* findings regenerated
on one basis (1.20% buggy-fetcher figure superseded). (3) All
percentages computed directly from k/n (140/550 = 25.5%).
(4) CLI exit code defaults to truly-unresolved;
--legacy-silent-risk restores preregistered definition. Unverified
blog citation removed from paper references.
