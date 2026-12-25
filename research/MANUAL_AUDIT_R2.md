# Manual audit R2 (truly-unresolved headline subset)

R2 reviewer correctly noted the R1 '20/40 manual precision' was a
deterministic relabeling script (experiments/relabel_precision.py),
i.e. programmatic reconciliation of the old sample under the new
rule, not manual annotation. It is renamed as such everywhere.

This audit instead samples the headline subset itself: 40 of the 76
truly-unresolved packages, random.Random(7302).sample over the
rank-sorted 76, then rank-sorted for presentation. Labels in
data/manual_audit_r2.json.

Rubric (fixed before labelling): CORRECT iff a competent consumer
relying only on the pip-licenses --from=mixed baseline output cannot
determine the exact licence identity/version/relation, or the
baseline contradicts other declared/bundled evidence. INCORRECT iff
the baseline output itself (including a full-text legacy field)
already names the exact licence and version, so the ambiguity is
formal/SPDX-normalisation only. Annotator read, per case, the raw
expression/legacy/classifiers and the bundled licence-file text.
Single annotator (the P073 agent), no inter-rater check; this is
not independent human annotation and is disclosed as such.

Result: 32/40 CORRECT (80.0%). The 8 INCORRECT are all full-text or
version-explicit legacy fields (kiwisolver, nbconvert,
scikit-image, jupyter-console, statsforecast, cf-xarray,
dynamic-network-architectures, paper-qa): the truly-unresolved
rule over-flags packages whose legacy field pastes the exact
licence text. Two reviewer-named boundary cases outside the sample
were checked separately (both CORRECT): teradataml, rfc3987-syntax
(data/manual_audit_r2_boundary.json).

| package | label | justification |
|---|---|---|
| Jinja2 | CORRECT | Baseline is only 'BSD License'; variant (file shows BSD-3-Clause) cannot be determined from baseline. |
| scipy | CORRECT | Baseline pairs coarse 'BSD License' with a 55kB text blob; bundled files also carry GPL-3.0 vendored terms baseline never names. |
| psycopg2-binary | CORRECT | 'LGPL with exceptions' states neither version nor exception; file specifies LGPL-3.0-or-later. |
| kiwisolver | INCORRECT | Legacy text in baseline itself opens 'Modified BSD License (also known as New or Revised BSD)' = BSD-3-Clause; ambiguity is formal, not silent. |
| nodeenv | CORRECT | Baseline 'BSD'/'BSD License' twice, variant unstated; file is BSD-2-Clause. |
| docutils | CORRECT | BSD+GPL+Public Domain classifiers with no stated relation; files add BSD-0/BSD-2/GPL-3.0/ISC components baseline cannot express. |
| bleach | CORRECT | Legacy 'Apache Software License' gives no version; file is Apache-2.0 and vendored html5lib is MIT, neither in baseline. |
| nbconvert | INCORRECT | Baseline legacy text begins 'BSD 3-Clause License' verbatim; exact licence is named, only SPDX normalisation is missing. |
| amqp | CORRECT | 'BSD'/'BSD License' only; file is BSD-3-Clause, variant silent in baseline. |
| omegaconf | CORRECT | Coarse BSD classifier only; main file BSD-3-Clause plus ANTLR attribution file, none distinguishable from baseline. |
| nest-asyncio2 | CORRECT | 'BSD' twice; file header says BSD 2-Clause, which baseline does not. |
| scikit-image | INCORRECT | Legacy Debian copyright text in baseline explicitly states 'License: BSD-3-Clause' per file; a human reader gets exact terms, flag is machine-format only. |
| torchvision | CORRECT | Legacy 'BSD' alone; file is BSD 3-Clause. |
| sphinxcontrib-jsmath | CORRECT | Coarse BSD classifier only; bundled LICENCE.rst is BSD-2-Clause. |
| opentelemetry-propagator-aws-xray | CORRECT | Apache classifier with no version anywhere declared; file is Apache License 2.0. |
| jupyter-console | INCORRECT | Same Jupyter text as nbconvert: baseline legacy field itself starts 'BSD 3-Clause License'; exact licence named. |
| zstd | CORRECT | Legacy 'BSD' alone; file is BSD-2-Clause. |
| lancedb | CORRECT | Apache classifier, no version declared; file is Apache-2.0. |
| jinja2-ansible-filters | CORRECT | Baseline 'GPL3' hides that file declares two licences (GPL3 and BSD) and leaves only/or-later unstated. |
| browsermob-proxy | CORRECT | Apache classifier, no version, and no bundled licence file to consult. |
| dicttoxml | CORRECT | Full GPL Version 2 text in baseline, but only-vs-or-later is nowhere stated; that distinction changes obligations. |
| statsforecast | INCORRECT | Legacy 'Apache Software License 2.0' names exact version beside coarse classifier; baseline answer is already precise. |
| docker-py | CORRECT | Apache classifier with legacy UNKNOWN and no licence file; version silent. |
| Lazify | CORRECT | Legacy 'BSD' alone and no bundled licence file; variant indeterminable. |
| vortex-data | CORRECT | Declared Apache classifier but both bundled LICENSE files are MIT; baseline actively misleads. |
| catkin-pkg | CORRECT | 'BSD'/'BSD License' only; file is BSD-3-Clause. |
| pyrepl | CORRECT | BSD classifier contradicts legacy 'MIT X11 style'; bundled text is X11-style, relation unresolved in baseline. |
| Flask-OpenID | CORRECT | 'BSD' twice; file is BSD-2-Clause. |
| cf-xarray | INCORRECT | Legacy field is the full 'Apache License Version 2.0' text; version is explicit in baseline output. |
| lime | CORRECT | Legacy 'BSD' alone, no licence file in wheel; variant silent. |
| vonage-jwt | CORRECT | Apache classifier, no version, no bundled licence file. |
| pykeepass | CORRECT | GPLv3 classifier + 'GPL-3.0' legacy leave only-vs-or-later unstated. |
| kubernetes-validate | CORRECT | Legacy 'Apache' alone; file specifies Apache License Version 2.0. |
| dynamic-network-architectures | INCORRECT | Legacy field is full Apache License Version 2.0 text; exact licence already in baseline. |
| paper-qa | INCORRECT | Full Apache Version 2.0 text in legacy field beside coarse classifier; version explicit. |
| strongtyping | CORRECT | Legacy CC-BY-ND-4.0 conflicts with MIT classifier; bundled LICENSE.md is CC-BY-ND-4.0, so baseline MIT half is wrong. |
| rlax | CORRECT | Apache classifier, no version declared; file is Apache-2.0. |
| httpserver | CORRECT | 'BSD'/'BSD License', no bundled licence file; variant silent. |
| eight | CORRECT | 'Apache Software License' in both legacy and classifier, version nowhere; file is Apache-2.0. |
| Fuzzy | CORRECT | Artistic+MIT classifiers, Artistic version and relation unstated, no bundled licence file. |
