# Programmatic reconciliation R1 (40 flagged packages) — script relabeling, NOT manual annotation (renamed R2; see MANUAL_AUDIT_R2.md)

Rule: CORRECT iff truly unresolved under the R1 headline definition (core.unresolved_reasons non-empty, baseline non-UNKNOWN); INCORRECT iff a precise declared source already in the baseline output resolves the flag, or the flag is an artefact. Single annotator, borderline counted INCORRECT. Original labels: data/manual_labels.json (35/40 CORRECT).

R1 result: 20/40 (50.0%) CORRECT. Preregistered gate 0.70: FAIL.

| package | rank | original | R1 | reason |
|---|---|---|---|---|
| httpx | 31 | INCORRECT | INCORRECT | resolved by precise declared source(s) BSD-3-Clause already in baseline output; coarse/free-text flag adds no silent risk |
| sniffio | 68 | CORRECT | INCORRECT | resolved by precise declared source(s) Apache-2.0, MIT already in baseline output; coarse/free-text flag adds no silent risk |
| aiosignal | 70 | CORRECT | INCORRECT | resolved by precise declared source(s) Apache-2.0 already in baseline output; coarse/free-text flag adds no silent risk |
| sortedcontainers | 141 | CORRECT | INCORRECT | resolved by precise declared source(s) Apache-2.0 already in baseline output; coarse/free-text flag adds no silent risk |
| ormsgpack | 429 | INCORRECT | INCORRECT | resolved by precise declared source(s) Apache-2.0, MIT already in baseline output; coarse/free-text flag adds no silent risk |
| amqp | 446 | CORRECT | CORRECT | truly unresolved: AMBIGUOUS_CLASSIFIER:BSD License; AMBIGUOUS_LEGACY:BSD |
| webcolors | 478 | CORRECT | INCORRECT | resolved by precise declared source(s) BSD-3-Clause already in baseline output; coarse/free-text flag adds no silent risk |
| ddtrace | 501 | CORRECT | CORRECT | truly unresolved: FREE_TEXT_NON_SPDX |
| omegaconf | 540 | CORRECT | CORRECT | truly unresolved: AMBIGUOUS_CLASSIFIER:BSD License |
| rfc3987-syntax | 604 | CORRECT | CORRECT | truly unresolved: AMBIGUOUS_CLASSIFIER:Apache Software License |
| scikit-image | 616 | CORRECT | CORRECT | truly unresolved: AMBIGUOUS_CLASSIFIER:BSD License; FREE_TEXT_NON_SPDX |
| db-dtypes | 710 | CORRECT | CORRECT | truly unresolved: AMBIGUOUS_CLASSIFIER:Apache Software License |
| snowflake-sqlalchemy | 797 | INCORRECT | INCORRECT | resolved by precise declared source(s) Apache-2.0 already in baseline output; coarse/free-text flag adds no silent risk |
| google-cloud-monitoring | 818 | CORRECT | INCORRECT | resolved by precise declared source(s) Apache-2.0 already in baseline output; coarse/free-text flag adds no silent risk |
| rfc3986 | 823 | CORRECT | INCORRECT | resolved by precise declared source(s) Apache-2.0 already in baseline output; coarse/free-text flag adds no silent risk |
| vulture | 875 | CORRECT | INCORRECT | resolved by precise declared source(s) MIT already in baseline output; coarse/free-text flag adds no silent risk |
| jupyter-console | 1084 | CORRECT | CORRECT | truly unresolved: AMBIGUOUS_CLASSIFIER:BSD License; FREE_TEXT_NON_SPDX |
| nvidia-nvtx-cu12 | 1085 | CORRECT | CORRECT | truly unresolved: CONFLICT |
| sqlalchemy-spanner | 1553 | CORRECT | INCORRECT | resolved by precise declared source(s) Apache-2.0 already in baseline output; coarse/free-text flag adds no silent risk |
| celery-types | 1814 | INCORRECT | INCORRECT | resolved by precise declared source(s) Apache-2.0 already in baseline output; coarse/free-text flag adds no silent risk |
| pymilvus | 2344 | CORRECT | CORRECT | truly unresolved: AMBIGUOUS_CLASSIFIER:Apache Software License |
| ibm-db | 2601 | CORRECT | INCORRECT | resolved by precise declared source(s) Apache-2.0 already in baseline output; coarse/free-text flag adds no silent risk |
| jinja2-ansible-filters | 2730 | CORRECT | CORRECT | truly unresolved: FREE_TEXT_NON_SPDX |
| browsermob-proxy | 2963 | CORRECT | CORRECT | truly unresolved: AMBIGUOUS_CLASSIFIER:Apache Software License |
| kafka-python-ng | 3792 | CORRECT | INCORRECT | resolved by precise declared source(s) Apache-2.0 already in baseline output; coarse/free-text flag adds no silent risk |
| databricks-feature-engineering | 3857 | CORRECT | CORRECT | truly unresolved: FREE_TEXT_NON_SPDX |
| catkin-pkg | 4888 | CORRECT | CORRECT | truly unresolved: AMBIGUOUS_CLASSIFIER:BSD License; AMBIGUOUS_LEGACY:BSD |
| jupyter-packaging | 5945 | CORRECT | CORRECT | truly unresolved: AMBIGUOUS_CLASSIFIER:BSD License; FREE_TEXT_NON_SPDX |
| lime | 6816 | CORRECT | CORRECT | truly unresolved: AMBIGUOUS_LEGACY:BSD |
| teradataml | 6919 | CORRECT | CORRECT | truly unresolved: FREE_TEXT_NON_SPDX |
| pyodata | 7523 | CORRECT | INCORRECT | resolved by precise declared source(s) Apache-2.0 already in baseline output; coarse/free-text flag adds no silent risk |
| json-spec | 7557 | CORRECT | CORRECT | truly unresolved: AMBIGUOUS_CLASSIFIER:Apache Software License; MULTI_CLASSIFIER |
| cosl | 8243 | CORRECT | CORRECT | truly unresolved: AMBIGUOUS_CLASSIFIER:Apache Software License; FREE_TEXT_NON_SPDX |
| pykeepass | 8405 | CORRECT | CORRECT | truly unresolved: AMBIGUOUS_CLASSIFIER:GNU General Public License v3 (GPLv3); AMBIGUOUS_LEGACY:GPL-3.0 |
| arcticdb | 8580 | CORRECT | CORRECT | truly unresolved: FREE_TEXT_NON_SPDX |
| gfpgan | 9722 | CORRECT | INCORRECT | resolved by precise declared source(s) Apache-2.0 already in baseline output; coarse/free-text flag adds no silent risk |
| aws-cdk.aws-s3 | 10312 | INCORRECT | INCORRECT | resolved by precise declared source(s) Apache-2.0 already in baseline output; coarse/free-text flag adds no silent risk |
| android_backup | 11926 | CORRECT | INCORRECT | resolved by precise declared source(s) Apache-2.0 already in baseline output; coarse/free-text flag adds no silent risk |
| solara-ui | 13202 | CORRECT | INCORRECT | resolved by precise declared source(s) MIT already in baseline output; coarse/free-text flag adds no silent risk |
| alibabacloud-gpdb20160503 | 14070 | CORRECT | INCORRECT | resolved by precise declared source(s) Apache-2.0 already in baseline output; coarse/free-text flag adds no silent risk |
