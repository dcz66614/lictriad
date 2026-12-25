# P073 LicTriad — RESULTS SUMMARY

When a developer adds a Python dependency, the registry serves up to three declared licence answers (PEP 639 License-Expression, legacy free-text License, Trove classifiers) plus the licence file bundled in the wheel. Standard reporters emit one string and never flag disagreement or PEP 639 ambiguity. We built lic-triad, a registry-side pre-install auditor that cross-checks all three declared sources and fingerprints the bundled licence file fetched by HTTP Range requests (1.20% of total wheel bytes; median 1.7% for wheels over 1 MB), and measured it on a preregistered stratified sample of 550 packages from the 15,000 most-downloaded PyPI projects (fetched 2026-12-24). Against a faithful reimplementation of pip-licenses 6.0.2 --from=mixed (9/9 match on installed packages), the silent-risk rate -- baseline emits a non-UNKNOWN answer while sources conflict or are ambiguous -- is 161/550 (29.3%, 95% CI 25.6-33.2%), frame-weighted 34.1%. A stricter sensitivity excluding expression-resolved redundant classifier flags gives 140/550 (25.4%). Manual precision on flagged packages is 35/40 (87.5%) (single annotator). The detector is deliberately simple; the contribution is the measurement and the pre-install triage workflow, not superiority over file-level scanners such as ScanCode.

## Primary result by tier

| tier | n | silent-risk | expression | baseline UNKNOWN |
|---|---|---|---|---|
| 1-100 | 100 | 15/100 (15.0%) | 65.0% | 0.0% |
| 101-1000 | 150 | 44/150 (29.3%) | 43.3% | 3.3% |
| 1001-5000 | 150 | 49/150 (32.7%) | 31.3% | 6.7% |
| 5001-15000 | 150 | 53/150 (35.3%) | 22.0% | 6.0% |
| ALL | 550 | 161/550 (29.3%) | 38.2% | 4.4% |

Frame-weighted silent-risk rate: 34.1%.

## Finding prevalence (pooled)

| finding | k/n | rate | 95% CI |
|---|---|---|---|
| AMBIGUOUS_CLASSIFIER | 127/550 | 23.1% | 19.8-26.8% |
| NO_LICENSE_FILE | 59/550 | 10.7% | 8.4-13.6% |
| FREE_TEXT_NON_SPDX | 44/550 | 8.0% | 6.0-10.6% |
| FILE_EXTRA | 37/550 | 6.7% | 4.9-9.1% |
| FILE_UNRECOGNISED | 29/550 | 5.3% | 3.7-7.5% |
| MISSING_ALL | 24/550 | 4.4% | 2.9-6.4% |
| AMBIGUOUS_LEGACY | 19/550 | 3.5% | 2.2-5.3% |
| FILE_MISMATCH | 9/550 | 1.6% | 0.9-3.1% |
| MULTI_CLASSIFIER | 8/550 | 1.5% | 0.7-2.8% |
| CONFLICT | 3/550 | 0.5% | 0.2-1.6% |
| UNKNOWN_CLASSIFIER | 0/550 | 0.0% | 0.0-0.7% |

## Bandwidth

Wheels audited: 534; total wheel bytes 2,250,813,623;
bytes actually fetched 27,060,710 (1.20%);
median per-wheel ratio 81.4%.

## Manual precision

35/40 (87.5%) flagged packages labelled CORRECT (40 sampled, seed 4242,
single annotator, rubric in research/EXPERIMENT_PROTOCOL.md).

## Examples (first by rank per finding)

- AMBIGUOUS_CLASSIFIER: requests==2.34.2 (rank 8), baseline=['Apache Software License', 'Apache-2.0'], declared={'classifier': [], 'expression': [], 'legacy': ['Apache-2.0']}, ambiguous=['Apache Software License'], files=['Apache-2.0']
- AMBIGUOUS_LEGACY: pyasn1-modules==0.4.2 (rank 94), baseline=['BSD', 'BSD License'], declared={'classifier': [], 'expression': [], 'legacy': []}, ambiguous=['BSD License'], files=['BSD-2-Clause']
- CONFLICT: nvidia-cusolver-cu12==11.7.5.82 (rank 1000), baseline=['LicenseRef-NVIDIA-Proprietary', 'Other/Proprietary License'], declared={'classifier': ['LicenseRef-Proprietary'], 'expression': [], 'legacy': ['LicenseRef-NVIDIA-Proprietary']}, ambiguous=[], files=[]
- FILE_EXTRA: opencv-python-headless==5.1.0.95 (rank 384), baseline=['Apache 2.0', 'Apache Software License'], declared={'classifier': [], 'expression': [], 'legacy': ['Apache-2.0']}, ambiguous=['Apache Software License'], files=['Apache-2.0', 'BSD-3-Clause', 'LGPL-2.1-only', 'MIT']
- FILE_MISMATCH: docutils==0.23.2 (rank 245), baseline=['BSD License', 'GNU General Public License (GPL)', 'Public Domain'], declared={'classifier': ['LicenseRef-Public-Domain'], 'expression': [], 'legacy': []}, ambiguous=['BSD License', 'GNU General Public License (GPL)'], files=['BSD-2-Clause', 'GPL-3.0-only', 'ISC']
- FILE_UNRECOGNISED: nvidia-cusolver-cu12==11.7.5.82 (rank 1000), baseline=['LicenseRef-NVIDIA-Proprietary', 'Other/Proprietary License'], declared={'classifier': ['LicenseRef-Proprietary'], 'expression': [], 'legacy': ['LicenseRef-NVIDIA-Proprietary']}, ambiguous=[], files=[]
- FREE_TEXT_NON_SPDX: scipy==1.18.1 (rank 86), baseline=['BSD License', 'Copyright (c) 2001-2002 Enthought, Inc. 2003, SciPy Developers.\n         All rights reserved.\n         \n         Redistr'], declared={'classifier': [], 'expression': [], 'legacy': []}, ambiguous=['BSD License'], files=[]
- MULTI_CLASSIFIER: sniffio==1.3.1 (rank 68), baseline=['Apache Software License', 'MIT License', 'MIT OR Apache-2.0'], declared={'classifier': ['MIT'], 'expression': [], 'legacy': ['Apache-2.0', 'MIT']}, ambiguous=['Apache Software License'], files=['Apache-2.0', 'MIT']
- NO_LICENSE_FILE: scipy==1.18.1 (rank 86), baseline=['BSD License', 'Copyright (c) 2001-2002 Enthought, Inc. 2003, SciPy Developers.\n         All rights reserved.\n         \n         Redistr'], declared={'classifier': [], 'expression': [], 'legacy': []}, ambiguous=['BSD License'], files=[]

## Provenance

Frame: hugovk/top-pypi-packages (last_update 2026-12-01 06:58:41,
sha256 d502e93071852666...), fetched 2026-12-24.
Per-package PyPI JSON sha256 in data/snapshot.jsonl. Fetch failures:
[]. Numbers: results/summary.json (single source).
