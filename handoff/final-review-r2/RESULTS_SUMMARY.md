# P073 LicTriad — RESULTS SUMMARY (R1 revised)

When a developer adds a Python dependency, the registry serves up to three declared licence answers (PEP 639 License-Expression, legacy free-text License, Trove classifiers) plus the licence file bundled in the wheel. Standard reporters emit one string and never flag disagreement or PEP 639 ambiguity. We built lic-triad, a registry-side pre-install triage heuristic that cross-checks all three declared sources and fingerprints the bundled licence file fetched by HTTP Range requests (1.20% of total wheel bytes; median 1.7% for wheels over 1 MB), and measured it on a preregistered stratified sample of 550 packages from the 15,000 most-downloaded PyPI projects (fetched 2026-12-24). Against a faithful reimplementation of pip-licenses 6.0.2 --from=mixed (fixture table 26/26 against the real tool, all branches), the truly-unresolved rate -- baseline emits a non-UNKNOWN answer while no precise declared source resolves the ambiguity or conflict -- is 76/550 (13.8%, 95% CI 11.2-17.0%), frame-weighted 16.9%. This replaces our originally reported preregistered silent-risk rate of 161/550 (29.3%), which counted coarse classifiers already resolved by a precise legacy or expression value in the baseline output itself; recomputing that definition after bug fixes gives 153/550 (27.8%). Manual precision re-reviewed under the corrected definition is 20/40 (50.0%), below the preregistered 0.70 gate, so the tool claim is downgraded to triage heuristic. The contribution is the corrected measurement and the pre-install triage workflow, not superiority over file-level scanners such as ScanCode.

## Headline and comparators (three layers, same snapshot)

| definition | k/n | rate | 95% CI | frame-weighted |
|---|---|---|---|---|
| **Truly-unresolved (R1 headline)** | 76/550 | 13.8% | 11.2-17.0% | 16.9% |
| Preregistered silent-risk, bug-fixed recomputation | 153/550 | 27.8% | 24.2-31.7% | 31.4% |
| Preregistered silent-risk, as originally reported | 161/550 | 29.3% | 25.6-33.2% | 34.1% |
| Strict sensitivity, bug-fixed | 132/550 | 24.0% | 20.6-27.7% | — |
| Strict sensitivity, as originally reported | 140/550 | 25.4% | 22.0-29.3% | — |

Definition difference: the preregistered definition flagged every
ambiguous classifier, including the majority already resolved by a
precise legacy-SPDX or expression value printed in the baseline
output itself (e.g. legacy Apache-2.0 beside classifier Apache
Software License). Truly-unresolved excludes those, bare OSI/DFSG
approval (no licence claim), corroborated free text, and stated
multi-licence relations; it keeps ambiguous classifiers/legacy
values with no precise source in their candidate set, uncorroborated
free text, unstated multi-classifier relations, unknown classifiers
and genuine conflicts. Unresolved-reason breakdown (packages can
have several): {'AMBIGUOUS_CLASSIFIER': 57, 'AMBIGUOUS_LEGACY': 19, 'CONFLICT': 2, 'FREE_TEXT_NON_SPDX': 32, 'MULTI_CLASSIFIER': 4}.

## Primary result by tier

| tier | n | truly-unresolved | preregistered (bug-fixed) | expression | baseline UNKNOWN |
|---|---|---|---|---|---|
| 1-100 | 100 | 4/100 (4.0%) | 15/100 (15.0%) | 65.0% | 0.0% |
| 101-1000 | 150 | 21/150 (14.0%) | 42/150 (28.0%) | 43.3% | 3.3% |
| 1001-5000 | 150 | 25/150 (16.7%) | 49/150 (32.7%) | 31.3% | 6.7% |
| 5001-15000 | 150 | 26/150 (17.3%) | 47/150 (31.3%) | 22.0% | 6.0% |
| ALL | 550 | 76/550 (13.8%) | 153/550 (27.8%) | 38.2% | 4.4% |

## Finding prevalence (pooled, bug-fixed)

| finding | k/n | rate | 95% CI |
|---|---|---|---|
| AMBIGUOUS_CLASSIFIER | 120/550 | 21.8% | 18.6-25.5% |
| FILE_EXTRA | 45/550 | 8.2% | 6.2-10.8% |
| FREE_TEXT_NON_SPDX | 44/550 | 8.0% | 6.0-10.6% |
| NO_LICENSE_FILE | 37/550 | 6.7% | 4.9-9.1% |
| FILE_UNRECOGNISED | 30/550 | 5.5% | 3.9-7.7% |
| MISSING_ALL | 24/550 | 4.4% | 2.9-6.4% |
| AMBIGUOUS_LEGACY | 19/550 | 3.5% | 2.2-5.3% |
| FILE_MISMATCH | 8/550 | 1.5% | 0.7-2.8% |
| MULTI_CLASSIFIER | 8/550 | 1.5% | 0.7-2.8% |
| CONFLICT | 2/550 | 0.4% | 0.1-1.3% |
| FILE_TOO_LARGE | 0/550 | 0.0% | 0.0-0.7% |
| LICENSE_FILE_FETCH_ERROR | 0/550 | 0.0% | 0.0-0.7% |
| UNKNOWN_CLASSIFIER | 0/550 | 0.0% | 0.0-0.7% |

CONFLICT is 2/550 after the proprietary-family fix (generic
Other/Proprietary classifier vs LicenseRef-NVIDIA-Proprietary legacy
is one family, not a conflict; Apache-2.0 vs Other/Proprietary and
CC-BY-ND-4.0 vs MIT remain genuine conflicts).
AMBIGUOUS_CLASSIFIER is 120/550 after removing bare OSI Approved
(7 packages, no licence claim; PEP 639 appendix permits ignoring it).

## Licence-file reconciliation (R1 recheck of all 59)

Originally flagged NO_LICENSE_FILE: 59/550. Central-directory
recheck by HTTP Range (2026-12-24, sequential, version-pinned wheel,
19,912,315 bytes fetched) found:

| category | count | denominator |
|---|---|---|
| Recovered on recheck (licence file present; original fetch missed it) | 22 | of 59 flagged |
| True NO_LICENSE_FILE (no licence-like entry in central directory) | 37 | of 59 flagged; 37/550 pooled, 37/534 wheels |
| FILE_TOO_LARGE (licence-like entry over 300 kB cap, none fetched) | 0 | of 59 flagged |
| Fetch error | 0 | of 59 flagged |
| NO_WHEEL (never in the 59; no wheel to audit) | 16 | of 550 |
| Licence file fetched originally | 475 | of 550 |

Root cause of the 22 false positives was not the 300 kB cap (zero
cases): the original fetcher sliced the 64 kB zip tail at a negative
offset when the central directory was larger than the tail
(many-file wheels such as scipy, torch, botocore), parsing zero or
partial entries. Fixed by fetching the whole central directory by
Range; skipped over-cap entries are now recorded as FILE_TOO_LARGE
instead of silently dropped. File-level findings for the 475
originally-ok packages may still undercount extra licence files on
many-file wheels (partial central directory); only the 59 were
rechecked. Headline uses declared sources only and is unaffected.

## Provenance reconciliation (538 vs 550)

| count | value |
|---|---|
| Snapshot records | 550 |
| Tier counts | {'1-100': 100, '1001-5000': 150, '101-1000': 150, '5001-15000': 150} |
| fetch_meta sample_n as originally written | 538 |
| Wheels audited | 534 |
| No wheel | 16 |
| With licence files (after recheck) | 497 |
| Fetch failures | [] |

run_sample.py applied pilot exclusion to the census stratum when counting the sample (88 + 150*3 = 538); the snapshot itself contains the full 1-100 census (all 12 pilot census ranks present) and 150 per random stratum with pilot ranks excluded, i.e. the preregistered 550. 538 is a counting bug in fetch_meta, not missing data. Fixed in run_sample.py for future runs. Frame: hugovk/top-pypi-packages
(last_update 2026-12-01 06:58:41, sha256
d502e93071852666...), fetched 2026-12-24.
Per-package PyPI JSON sha256 in data/snapshot.jsonl. Numbers:
results/summary.json (single source).

## Bandwidth

Wheels audited: 534; total wheel bytes
2,250,813,623; bytes actually fetched
27,060,710 (1.20%); median
per-wheel ratio 81.4% overall,
1.7% for wheels over 1 MB.
R1 recheck fetched a further 19,912,315 bytes
(central directories of the 59 plus recovered licence files),
recorded separately and not counted above.

## Manual precision

Original: 35/40 (87.5%). R1 re-review of the same 40 under the
truly-unresolved rule: 20/40
(50.0%), below the preregistered 0.70 gate; tool claim
downgraded to triage heuristic in the abstract. Per-case table:
research/MANUAL_PRECISION_R1.md; labels data/manual_labels_r1.json.
Single annotator throughout.

## Baseline faithfulness

pip-licenses 6.0.2 --from=mixed reimplementation checked branch by
branch: fixture table 26/
26 against the real tool's
select_license_by_source (tests/test_baseline_fixtures.py,
results/baseline_fixture_check.json), plus
8/
8 on installed packages in the
check venv (results/baseline_check.json; originally 9/9 in the
build venv). R1 fixed one branch: expression exactly "UNKNOWN" no
longer suppresses the legacy field.

## Examples (first truly-unresolved by rank per finding)

- AMBIGUOUS_CLASSIFIER: Jinja2==3.1.6 (rank 42), baseline=['BSD License'], declared={'classifier': [], 'expression': [], 'legacy': []}, ambiguous=['BSD License'], reasons=['AMBIGUOUS_CLASSIFIER:BSD License'], files=['BSD-3-Clause']
- AMBIGUOUS_LEGACY: pyasn1-modules==0.4.2 (rank 94), baseline=['BSD', 'BSD License'], declared={'classifier': [], 'expression': [], 'legacy': []}, ambiguous=['BSD License'], reasons=['AMBIGUOUS_CLASSIFIER:BSD License', 'AMBIGUOUS_LEGACY:BSD'], files=['BSD-2-Clause']
- CONFLICT: nvidia-nvtx-cu12==12.9.79 (rank 1085), baseline=['Apache 2.0', 'Other/Proprietary License'], declared={'classifier': ['LicenseRef-Proprietary'], 'expression': [], 'legacy': ['Apache-2.0']}, ambiguous=[], reasons=['CONFLICT'], files=['Apache-2.0']
- FILE_MISMATCH: docutils==0.23.2 (rank 245), baseline=['BSD License', 'GNU General Public License (GPL)', 'Public Domain'], declared={'classifier': ['LicenseRef-Public-Domain'], 'expression': [], 'legacy': []}, ambiguous=['BSD License', 'GNU General Public License (GPL)'], reasons=['AMBIGUOUS_CLASSIFIER:BSD License', 'AMBIGUOUS_CLASSIFIER:GNU General Public License (GPL)', 'MULTI_CLASSIFIER'], files=['BSD-2-Clause', 'GPL-3.0-only', 'ISC']
- FILE_UNRECOGNISED: dicttoxml==1.7.16 (rank 3110), baseline=['GNU GENERAL PUBLIC LICENSE  Version 2, June 1991  Copyright (C) 1989, 1991 Free Software Foundation, Inc. 51 Franklin St'], declared={'classifier': [], 'expression': [], 'legacy': []}, ambiguous=[], reasons=['FREE_TEXT_NON_SPDX'], files=[]
- FREE_TEXT_NON_SPDX: scipy==1.18.1 (rank 86), baseline=['BSD License', 'Copyright (c) 2001-2002 Enthought, Inc. 2003, SciPy Developers.\n         All rights reserved.\n         \n         Redistr'], declared={'classifier': [], 'expression': [], 'legacy': []}, ambiguous=['BSD License'], reasons=['AMBIGUOUS_CLASSIFIER:BSD License', 'FREE_TEXT_NON_SPDX'], files=['BSD-2-Clause', 'BSD-3-Clause', 'GPL-3.0-only']
- MULTI_CLASSIFIER: docutils==0.23.2 (rank 245), baseline=['BSD License', 'GNU General Public License (GPL)', 'Public Domain'], declared={'classifier': ['LicenseRef-Public-Domain'], 'expression': [], 'legacy': []}, ambiguous=['BSD License', 'GNU General Public License (GPL)'], reasons=['AMBIGUOUS_CLASSIFIER:BSD License', 'AMBIGUOUS_CLASSIFIER:GNU General Public License (GPL)', 'MULTI_CLASSIFIER'], files=['BSD-2-Clause', 'GPL-3.0-only', 'ISC']
- NO_LICENSE_FILE: browsermob-proxy==0.8.0 (rank 2963), baseline=['Apache Software License'], declared={'classifier': [], 'expression': [], 'legacy': []}, ambiguous=['Apache Software License'], reasons=['AMBIGUOUS_CLASSIFIER:Apache Software License'], files=[]
