# Novelty review (live search 2026-12-24)

Queries run 2026-12-24: "PyPI package license metadata inconsistency
classifiers License-Expression PEP 639 study"; "pip-licenses
licensecheck python package license detection tool comparison";
"ClearlyDefined PyPI license clarity statistics"; "ScanCode toolkit
license detection package metadata mismatch audit"; "top PyPI packages
dataset hugovk".

## Nearest neighbours (what already exists)

1. PEP 639 (Improving License Clarity with Better Package Metadata) —
   defines License-Expression, deprecates classifiers, and its appendix
   lists classifiers from which tools MUST NOT auto-infer an expression.
   https://github.com/python/peps/blob/main/peps/pep-0639.rst and
   https://github.com/python/peps/blob/main/peps/pep-0639/appendix-mapping-classifiers.rst
   (read via search excerpts 2026-12-24). We build on it; the ambiguity
   semantics are PEP 639's, not ours.
2. pip-licenses (raimon49) — reports licences of *installed* packages;
   `--from=mixed` default. Source of v6.0.2 read locally 2026-12-24
   (select_license_by_source): expression suppresses meta/classifier,
   otherwise classifier suffixes union the legacy field; no ambiguity or
   conflict flag. https://pypi.org/project/pip-licenses/6.0.0b14/
3. ScanCode Toolkit — file-level licence detection against ~31k rules;
   packagedcode collects declared vs detected licensing. Far stronger
   detector; operates on fetched code, not registry-side pre-install
   triage. https://raw.githubusercontent.com/aboutcode-org/scancode-toolkit/5c53e7be2171596d549f27d0fd25b3d3fd699a4f/docs/source/getting-started/home.rst
4. ClearlyDefined — curated declared-vs-discovered licence database
   (CC0 data), harvests and curates at scale. A database/service, not a
   local pre-install checker; PyPI historically ~30% with licence text
   (2019). https://mcaffer.com/2019/04/Packaging-license-text ;
   https://safeguard.sh/resources/blog/clearlydefined-explained-crowdsourced-license-and-source-metadata-for-open-source-components
5. "One License, Four Texts" blog (2026-12-10) — 87 distributions in one
   site-packages; half migrated to PEP 639; 15/56 legacy License values
   non-SPDX. Closest measurement neighbour; single-machine convenience
   sample, no frame, no baseline comparison, no bundled-file check.
   http://yaohehe.github.io/2026-12-10-one-license-four-texts-spdx-metadata-and-license-en.html
6. License-compatibility checkers (licenseal, LicenseCheck, liccheck,
   pylic, pip-license-checker) — check a dependency set against a policy;
   they consume a single licence answer per package.
   https://github.com/shcherbak-ai/licenseal ;
   https://github.com/CodeScoring/awesome-open-source-licensing
7. SBOM generators (syft, cyclonedx-bom) — copy metadata licence into
   SBOM; blindness audits exist (e.g. MITNC-1.0 scanner audit,
   2026-12-21). https://github.com/the-shop/mitnc/issues/154 ;
   https://www.ferdousazad.com/blog/audit-open-source-licenses-syft-scancode

## Packaging self-check

Classical terms for this problem: licence-metadata consistency,
declared-vs-discovered licensing, SBOM licence quality. If lic-triad
were "pip-licenses with a new name" it would fail: it (a) runs
registry-side before install, fetching licence files by HTTP Range
instead of downloading wheels; (b) applies PEP 639 must-not-infer
ambiguity semantics that the baseline ignores; (c) cross-checks three
declared sources plus the bundled file and flags disagreement instead of
emitting one string; (d) is evaluated as a measurement on a defined
download-ranked frame (n=550, stratified) against the faithful baseline,
with manual precision labelling. The empirical prevalence numbers and
the silent-risk rate are the contribution; the detector rules are
deliberately simple and we claim no superiority over ScanCode or
ClearlyDefined. Increment is narrow and stated as such.
