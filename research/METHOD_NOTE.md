# Method note (revised through R2, 2026-12-24)

## Definitions: three layers

1. Preregistered silent-risk, as originally reported: 161/550
   (29.3%), strict sensitivity 140/550 (25.5%; R2 corrected a
   double-rounding error that printed 25.4% — all percentages are
   now computed directly from k/n). Retained as comparator.
2. Same definition, bug-fixed recomputation: 153/550 (27.8%),
   strict 132/550 (24.0%). Fixes: bare OSI Approved is not an
   ambiguous licence classifier (7 packages); generic
   Other/Proprietary vs LicenseRef-NVIDIA-Proprietary is one
   proprietary family, not a conflict (1 package); baseline
   expression exactly "UNKNOWN" no longer suppresses the legacy
   field (0 packages in sample, fixture-verified); legacy
   "Apache-2" alias.
3. Truly-unresolved (headline): 76/550 (13.8%, 95% CI 11.2-17.0%),
   frame-weighted 16.9%; tiers 4/100, 21/150, 25/150, 26/150.
   Baseline non-UNKNOWN and at least one issue no precise declared
   source resolves (core.unresolved_reasons): ambiguous
   classifier/legacy with no precise identifier in its candidate
   family set; free-text legacy uncorroborated by a precise source
   (fingerprint or exact short-name alias); multi-classifier
   relation not stated by an expression/legacy-SPDX covering all
   classifier families; unknown classifier; genuine conflict.
   A coarse classifier resolved by legacy-SPDX/expression already
   in the baseline output is excluded — that was the inflation.
   A full licence text pasted into the legacy field does not
   resolve a coarse classifier for machine consumers (baseline
   answer is a text blob, not an SPDX identifier).

## Normalisation

- License-Expression: tokenised; identifiers collected (AND/OR/WITH
  and parentheses ignored for set comparison; `+` suffix mapped to
  `-or-later`). Set semantics, not expression equivalence.
- Legacy License: exact alias table (core.LEGACY_ALIASES) + SPDX-shaped
  strings; bare ambiguous names (BSD, Apache, GPL...) are
  AMBIGUOUS_LEGACY; everything else FREE_TEXT_NON_SPDX.
- Classifiers: mapping table core.CLASSIFIER_MAP. Ambiguous set
  follows PEP 639 appendix (BSD License, Apache Software License,
  GPL/LGPL/AGPL without only/or-later, AFL, Artistic, APSL...).
  Bare OSI Approved / DFSG approved carry no licence claim and are
  ignored (appendix: tools SHOULD treat as ambiguous or MUST ignore;
  we ignore, disclosed). Other/Proprietary maps to
  LicenseRef-Proprietary per the appendix; vendor
  LicenseRef-*Proprietary* shares that family.
- Family comparison strips -only/-or-later.

## Bundled-file fingerprinting

Distinctive-phrase rules for MIT/MIT-0, Apache-2.0, BSD-2/3-Clause,
ISC, MPL-2.0, EPL-2.0, GPL-2/3, LGPL-2.1/3, AGPL-3, PSF-2.0,
Unlicense, CC0-1.0, BSL-1.0, Zlib. No match => abstain
(FILE_UNRECOGNISED). FILE_EXTRA often reflects vendored licences and
is excluded from the headline.

## Range fetching and the licence-file recheck

Wheel = zip. Fetch last min(size, 65557) bytes, parse EOCD, fetch
the central directory by Range whenever it is not wholly inside the
tail, then per licence-like entry fetch local header + compressed
data and inflate. Licence-like = under a `licenses/` directory or
basename starting license/licence/copying/notice/authors,
uncompressed <= 300 kB; over-cap entries are recorded as
FILE_TOO_LARGE, never silently dropped.

R1 recheck (experiments/recheck_no_license.py) of all 59 originally
flagged NO_LICENSE_FILE packages, version-pinned wheel, sequential
Range requests: 22 recovered (licence file present), 37 true
no-licence-file, 0 FILE_TOO_LARGE, 0 fetch errors; 16 further
packages have no wheel (NO_WHEEL, never in the 59). Root cause of
the 22 was the original fetcher slicing the 64 kB tail at a negative
offset when the central directory exceeded the tail (scipy, torch,
botocore...), not the 300 kB cap. Denominators: true
NO_LICENSE_FILE 37/550 pooled, 37/534 wheels at R1. R2 re-ran the
fixed fetcher on ALL 534 wheels (experiments/refetch_all_wheels.py)
so bandwidth and FILE_* findings share one bug-free basis; final
counts in summary.json reconciliation. Headline uses declared
sources only.

## Provenance reconciliation

fetch_meta.json sample_n=538 is a counting bug (pilot exclusion
applied to the census stratum: 88+150*3). Snapshot contains the
full 1-100 census (all 12 pilot census ranks) + 150 per random
stratum with pilot ranks excluded = preregistered 550; 534 with
wheels, 16 without, 497 with licence files after recheck, fetch
failures [], stopped_429 false. summary.json reconciliation block
is the single source.

## Baseline

pip-licenses 6.0.2 `--from=mixed`, reimplemented branch-for-branch
from the real wheel source re-read 2026-12-24
(find_license_from_classifier + select_license_by_source):
expression (nonempty, not "UNKNOWN") suppresses meta/classifier;
otherwise classifier suffixes (bare OSI Approved excluded, DFSG
approved not excluded) union the legacy field (nonempty, not
"UNKNOWN"); no stripping; empty selection is UNKNOWN. Verified:
26/26 all-branch fixture table against the real tool
(tests/test_baseline_fixtures.py,
experiments/baseline_fixture_check.py) and 8/8 installed packages
in the check venv (originally 9/9 in the build venv).

## Statistics and precision

Wilson score intervals (z=1.96) per stratum; frame-weighted overall
rate weights strata by frame share. Precision, two distinct
numbers: (a) programmatic reconciliation — script relabeling of
the original 40 flagged packages under the truly-unresolved rule
retains 20/40 (50.0%); this is NOT manual annotation (renamed R2).
(b) Manual audit R2 — random 40 of the 76 truly-unresolved
(seed 7302), per-case reading of raw metadata + bundled file text
against a pre-fixed rubric: 32/40 (80.0%) CORRECT, 8 incorrect all
full-text/version-explicit legacy fields. Single annotator
(agent), no inter-rater check — a limitation. Tool claim remains
triage heuristic. research/MANUAL_AUDIT_R2.md.
