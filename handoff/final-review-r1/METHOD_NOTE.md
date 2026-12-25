# Method note

## Normalisation

- License-Expression: tokenised; identifiers collected (AND/OR/WITH and
  parentheses ignored for set comparison; `+` suffix mapped to
  `-or-later`). This is a set semantics, not expression equivalence:
  `MIT OR Apache-2.0` and `MIT AND Apache-2.0` normalise alike. Disclosed
  limitation; conflict detection only fires on disjoint families.
- Legacy License: exact alias table (core.LEGACY_ALIASES) + SPDX-shaped
  strings; bare ambiguous names (BSD, Apache, GPL, dual license...) are
  AMBIGUOUS_LEGACY; everything else FREE_TEXT_NON_SPDX. Long pasted
  licence texts therefore flag free-text — correct for machine use.
- Classifiers: mapping table core.CLASSIFIER_MAP. Ambiguous set follows
  PEP 639 appendix (BSD License, Apache Software License, GPL/LGPL/AGPL
  without only/or-later, AFL, Artistic, APSL, bare OSI Approved...).
  Unmapped suffixes are UNKNOWN_CLASSIFIER, never guessed.
- Family comparison strips -only/-or-later so `GPL-3.0-only` (file text)
  does not conflict with `GPL-3.0-or-later` (declared).

## Bundled-file fingerprinting

Distinctive-phrase rules for MIT/MIT-0, Apache-2.0, BSD-2/3-Clause, ISC,
MPL-2.0, EPL-2.0, GPL-2/3, LGPL-2.1/3, AGPL-3, PSF-2.0, Unlicense, CC0-1.0,
BSL-1.0, Zlib. Multiple matches accumulate (dual-licence files). No match
=> abstain (FILE_UNRECOGNISED). Known confusions: BSD-3 text quoting the
"neither the name" clause in a NOTICE; MIT text embedded in a larger
file; vendored third-party licence files (FILE_EXTRA is expected there
and is not counted as silent-risk).

## Range fetching

Wheel = zip. Fetch last min(size, 65557) bytes, parse EOCD, fetch central
directory if not in tail, then per licence-like entry fetch local header
+ compressed data and inflate. Bytes fetched counted exactly; if a server
ignores Range the full body is counted honestly. Licence-like = under a
`licenses/` directory or basename starting license/licence/copying/
notice/authors, uncompressed <= 300 kB.

## Baseline

pip-licenses 6.0.2 `--from=mixed`, reimplemented from its installed
source (select_license_by_source, read 2026-12-24) and checked against
the real tool on the build venv (experiments/baseline_check.py). The
baseline is not a strawman: it is the default mode of the standard
reporter, including its PEP-639-aware suppression rule. What it never
does is flag ambiguity/conflict — that asymmetry is the measured quantity.

## Statistics

Wilson score intervals (z=1.96) per stratum; frame-weighted overall rate
weights strata by frame share (100/15000, 900/15000, 4000/15000,
10000/15000). Tier differences reported descriptively with intervals; no
significance fishing. Manual precision: 40 flagged packages, rubric in
EXPERIMENT_PROTOCOL.md, single annotator (the author) — a limitation.
