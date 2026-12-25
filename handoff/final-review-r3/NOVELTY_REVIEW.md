# Novelty review (live search 2026-12-24; R1 corrections same date)

Queries run 2026-12-24: "PyPI package license metadata inconsistency
classifiers License-Expression PEP 639 study"; "pip-licenses
licensecheck python package license detection tool comparison";
"ClearlyDefined PyPI license clarity statistics"; "ScanCode toolkit
license detection package metadata mismatch audit"; "top PyPI packages
dataset hugovk". R1 additional queries 2026-12-24: licenseal,
Discourse 2025 PEP 639 discussion, MSR 2024 license usage study,
remotezip. Every URL below was read via live search excerpts on
2026-12-24. Citations that could not be verified live in R1
(safeguard.sh ClearlyDefined blog, MITNC scanner-audit issue,
ferdousazad SBOM blog, CodeScoring awesome-list as evidence) were
deleted rather than retained.

## Nearest neighbours (what already exists)

1. PEP 639 (Improving License Clarity with Better Package Metadata) —
   defines License-Expression, deprecates classifiers, and its appendix
   lists classifiers from which tools MUST NOT auto-infer an expression.
   https://github.com/python/peps/blob/main/peps/pep-0639.rst and
   https://github.com/python/peps/blob/main/peps/pep-0639/appendix-mapping-classifiers.rst
   (read 2026-12-24). We build on it; the ambiguity semantics are
   PEP 639's, not ours.
2. Python Discourse discussion, 2025 — "Expressing project vs.
   distribution licenses post-PEP 639" (posts through 2025, e.g.
   2025-09-06): a standards discussion, not a measurement study. It
   documents that License-Expression describes the distribution file,
   that keeping classifiers beside an expression is blocked, and that
   this forced migration disrupts real projects. R1 correction: any
   earlier framing of a "Discourse 2025 study" was wrong; this is
   qualitative context for why mixed metadata persists.
   https://discuss.python.org/t/expressing-project-vs-distribution-licenses-post-pep-639/90314/195
   (read 2026-12-24)
3. Wu et al., MSR 2024 — "A Large-Scale Empirical Study of Open Source
   License Usage: Practices and Challenges": 33,710,877 packages
   across Maven/npm/PyPI/RubyGems/Cargo, metadata cutoff 2022-12-31,
   licence-name extraction and incompatibility analysis. It predates
   PEP 639 License-Expression adoption and does not cross-check
   expression vs legacy vs classifier against a single-answer
   baseline. Our increment over it is the post-PEP-639 three-source
   consistency measurement on a download-ranked frame, not licence
   metadata mining in general.
   https://baolingfeng.github.io/papers/MSR2024.pdf (read 2026-12-24)
4. pip-licenses (raimon49) — reports licences of *installed* packages;
   `--from=mixed` default. Source of v6.0.2 read locally 2026-12-24
   (select_license_by_source): expression suppresses meta/classifier,
   otherwise classifier suffixes union the legacy field; no ambiguity
   or conflict flag. https://pypi.org/project/pip-licenses/ (read 2026-12-24)
5. licenseal (shcherbak-ai) — R1 correction: this is a closer
   neighbour than originally stated. It is a cross-ecosystem (10
   ecosystems incl. Python/PyPI) licence-compatibility checker that
   reads manifests, lockfiles and public registry metadata, installs
   nothing and does not download package archives, and emits a
   compatible/warning/violation/unknown verdict against the
   project's own licence. What we did not verify it doing:
   cross-checking PEP 639 expression vs legacy field vs classifiers
   for ambiguity/conflict, or inspecting the bundled wheel licence
   file. lic-triad's remaining increment is that declared-source
   consistency audit plus the prevalence measurement; registry-side
   pre-install licence checking as such is not novel.
   https://github.com/shcherbak-ai/licenseal (read 2026-12-24)
6. ScanCode Toolkit — file-level licence detection, over 31,000
   detection rules; packagedcode collects declared vs detected
   licensing. Far stronger detector; operates on fetched code, not
   registry-side pre-install triage.
   https://raw.githubusercontent.com/aboutcode-org/scancode-toolkit/5c53e7be2171596d549f27d0fd25b3d3fd699a4f/docs/source/getting-started/home.rst
   (read 2026-12-24)
7. ClearlyDefined — curated declared-vs-discovered licence database;
   harvests and curates at scale. A database/service, not a local
   pre-install checker; PyPI historically 30% with licence text
   (2019, preliminary ClearlyDefined data).
   https://mcaffer.com/2019/04/Packaging-license-text
   (read 2026-12-24)
8. "One License, Four Texts" blog (2026-12-10) — UNVERIFIED:
   external reviewers could not retrieve the original on
   2026-12-24 live search. Demoted R2 to non-core: removed from the
   paper's references and no claim relies on it. URL as originally
   recorded: http://yaohehe.github.io/2026-12-10-one-license-four-texts-spdx-metadata-and-license-en.html
9. remotezip — R1 addition/correction: HTTP-Range access to single
   members of a remote zip without downloading the archive already
   exists as a maintained library (remotezip 0.12.6 on PyPI; central
   directory fetched with an initial 64 kB buffer). lic-triad's
   Range fetching is a hand-rolled equivalent, not a novelty claim.
   https://pypi.org/project/remotezip/ (read 2026-12-24)

## Packaging self-check

Classical terms for this problem: licence-metadata consistency,
declared-vs-discovered licensing, SBOM licence quality. If lic-triad
were "pip-licenses with a new name" it would fail: it (a) applies
PEP 639 must-not-infer ambiguity semantics that the baseline ignores;
(b) cross-checks three declared sources plus the bundled file and
flags disagreement instead of emitting one string; (c) is evaluated
as a measurement on a defined download-ranked frame (n=550,
stratified) against the faithful baseline, with a per-case manual
audit of the headline subset. Registry-side checking (licenseal), Range zip access
(remotezip), file-level detection (ScanCode) and curated data
(ClearlyDefined) all already exist; the empirical prevalence numbers
— after R1 correction, the truly-unresolved rate, not the inflated
preregistered rate — and the three-source consistency triage are the
contribution. The detector rules are deliberately simple, manual
programmatic reconciliation under the corrected definition
retains 20/40 of the original flags, and a manual audit of a random
40 of the 76 truly-unresolved judges 32/40 correctly flagged
(single annotator); the tool claim is a triage heuristic, and we claim no superiority over ScanCode or
ClearlyDefined. Increment is narrow and stated as such.
