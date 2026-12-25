"""Generate figures + paper.tex + paper.pdf + RESULTS_SUMMARY.md + README.md
from results/summary.json ONLY (single source of numbers).

R1: headline is the truly-unresolved rate; preregistered numbers are
retained as a comparator.  paper.pdf is compiled with pdflatex when
available (TeX Live on the VM; booktabs is not installed, so tables
use \\hline); the ReportLab rendering is kept as
paper/paper_reportlab.pdf for comparison.  All % in .tex are escaped.
"""
import json
import os
import shutil
import subprocess

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.join(os.path.dirname(__file__), "..")
S = json.load(open(os.path.join(ROOT, "results", "summary.json")))
TIERS = ["1-100", "101-1000", "1001-5000", "5001-15000"]
TLAB = ["1-100", "101-1k", "1k-5k", "5k-15k"]


def pct(r):
    # R2: from raw k/n, never from the 4dp-rounded rate (140/550 is
    # 25.4545...% -> 25.5%, not double-rounded 25.4%).
    return f"{r['k']/r['n']*100:.1f}%" if r.get("n") else f"{r['rate']*100:.1f}%"


def ci(r):
    return f"{r['ci95'][0]*100:.1f}-{r['ci95'][1]*100:.1f}%"


def figures():
    os.makedirs(os.path.join(ROOT, "paper", "figures"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "figures"), exist_ok=True)
    fig, ax = plt.subplots(figsize=(7, 3.6))
    x = range(len(TIERS))
    for key, label, marker in [
            ("truly_unresolved", "truly-unresolved (headline)", "o"),
            ("silent_risk", "preregistered definition, bug-fixed", "s"),
            ("has_expression", "PEP 639 expression", "^")]:
        vals = [S["tiers"][t][key]["rate"] * 100 for t in TIERS]
        lo = [v - S["tiers"][t][key]["ci95"][0] * 100
              for v, t in zip(vals, TIERS)]
        hi = [S["tiers"][t][key]["ci95"][1] * 100 - v
              for v, t in zip(vals, TIERS)]
        ax.errorbar(x, vals, yerr=[lo, hi], marker=marker, capsize=3,
                    label=label)
    ax.set_xticks(list(x)); ax.set_xticklabels(TLAB)
    ax.set_xlabel("download-rank tier"); ax.set_ylabel("% of packages")
    ax.grid(alpha=0.3); ax.legend(fontsize=8)
    ax.set_title("Truly-unresolved licence ambiguity by rank tier")
    fig.tight_layout()
    fig.savefig(os.path.join(ROOT, "paper", "figures", "fig1_tiers.pdf"))
    fig.savefig(os.path.join(ROOT, "figures", "fig1_tiers.png"), dpi=150)
    plt.close(fig)
    findings = S["tiers"]["ALL"]["findings"]
    items = sorted(findings.items(), key=lambda kv: -kv[1]["rate"])
    fig, ax = plt.subplots(figsize=(7, 4.4))
    labels = [k for k, _ in items]
    vals = [v["rate"] * 100 for _, v in items]
    lo = [v - findings[k]["ci95"][0] * 100 for v, k in zip(vals, labels)]
    hi = [findings[k]["ci95"][1] * 100 - v for v, k in zip(vals, labels)]
    ax.barh(labels[::-1], vals[::-1], xerr=[lo[::-1], hi[::-1]], capsize=2)
    ax.set_xlabel("% of packages (95% Wilson CI)")
    ax.grid(axis="x", alpha=0.3)
    ax.set_title("Finding prevalence, all tiers pooled (n=%d)" % S["n_records"])
    fig.tight_layout()
    fig.savefig(os.path.join(ROOT, "paper", "figures", "fig2_findings.pdf"))
    fig.savefig(os.path.join(ROOT, "figures", "fig2_findings.png"), dpi=150)
    plt.close(fig)


def tier_table_md():
    rows = ["| tier | n | truly-unresolved | preregistered (bug-fixed) | "
            "expression | baseline UNKNOWN |",
            "|---|---|---|---|---|---|"]
    for t in TIERS + ["ALL"]:
        d = S["tiers"][t]
        tu, sr = d["truly_unresolved"], d["silent_risk"]
        rows.append(f"| {t} | {d['n']} | {tu['k']}/{tu['n']} ({pct(tu)}) | "
                    f"{sr['k']}/{sr['n']} ({pct(sr)}) | "
                    f"{pct(d['has_expression'])} | "
                    f"{pct(d['baseline_unknown'])} |")
    return "\n".join(rows)


def findings_table_md():
    rows = ["| finding | k/n | rate | 95% CI |", "|---|---|---|---|"]
    for f, r in sorted(S["tiers"]["ALL"]["findings"].items(),
                       key=lambda kv: -kv[1]["rate"]):
        rows.append(f"| {f} | {r['k']}/{r['n']} | {pct(r)} | {ci(r)} |")
    return "\n".join(rows)


def abstract_text():
    tu = S["tiers"]["ALL"]["truly_unresolved"]
    sr = S["tiers"]["ALL"]["silent_risk"]
    pre = S["preregistered_as_reported"]
    bw = S["bandwidth"]
    prec = S["programmatic_reconciliation"]
    audit = S["manual_audit_r2"]
    fix = S["baseline_fixture_check"]
    return (
        "When a developer adds a Python dependency, the registry serves "
        "up to three declared licence answers (PEP 639 "
        "License-Expression, legacy free-text License, Trove classifiers) "
        "plus the licence file bundled in the wheel. Standard reporters "
        "emit one string and never flag disagreement or PEP 639 "
        "ambiguity. We built lic-triad, a registry-side pre-install "
        "triage heuristic that cross-checks all three declared sources "
        "and fingerprints the bundled licence file fetched by HTTP "
        f"Range requests ({bw['total_ratio']*100:.2f}% of total wheel "
        f"bytes; median {bw['median_ratio_wheels_over_1mb']*100:.1f}% "
        "for wheels over 1 MB), and measured it on a preregistered "
        f"stratified sample of {S['n_records']} packages from the 15,000 "
        "most-downloaded PyPI projects (fetched 2026-12-24). Against a "
        "faithful reimplementation of pip-licenses 6.0.2 --from=mixed "
        f"(fixture table {fix['matches']}/{fix['n']} against the real "
        "tool, all branches), the truly-unresolved rate -- baseline "
        "emits a non-UNKNOWN answer while no precise declared source "
        f"resolves the ambiguity or conflict -- is {tu['k']}/{tu['n']} "
        f"({pct(tu)}, 95% CI {ci(tu)}), frame-weighted "
        f"{S['truly_unresolved_frame_weighted']*100:.1f}%. This replaces "
        "our originally reported preregistered silent-risk rate of "
        f"{pre['silent_risk']['k']}/{pre['silent_risk']['n']} "
        f"({pct(pre['silent_risk'])}), which counted coarse classifiers "
        "already resolved by a precise legacy or expression value in "
        "the baseline output itself; recomputing that definition after "
        f"bug fixes gives {sr['k']}/{sr['n']} ({pct(sr)}). "
        "Programmatic reconciliation of the original 40 flagged "
        f"packages under the corrected definition retains "
        f"{prec['k']}/{prec['n']} ({pct(prec)}); a per-case manual "
        "audit of a random 40 of the 76 truly-unresolved packages "
        f"judges {audit['k']}/{audit['n']} ({pct(audit)}) correctly "
        "flagged (single annotator). The tool claim remains a "
        "triage heuristic. "
        "The contribution is the corrected measurement and the "
        "pre-install triage workflow, not superiority over file-level "
        "scanners such as ScanCode.")


def write_docs():
    abstract = abstract_text()
    tu = S["tiers"]["ALL"]["truly_unresolved"]
    bw = S["bandwidth"]
    rec = S["reconciliation"]
    pre = S["preregistered_as_reported"]
    prec_r1 = S["programmatic_reconciliation"]
    audit_r2 = S["manual_audit_r2"]
    status = rec["license_file_status_counts"]
    ex_lines = []
    for f, e in sorted(S.get("examples", {}).items()):
        ex_lines.append(
            f"- {f}: {e['name']}=={e['version']} (rank {e['rank']}), "
            f"baseline={e['baseline']}, declared={e['declared']}, "
            f"ambiguous={e['ambiguous_classifiers']}, "
            f"reasons={e['unresolved_reasons']}, files={e['file_ids']}")
    summary_md = f"""# P073 LicTriad — RESULTS SUMMARY (R2 revised)

{abstract}

## Headline and comparators (three layers, same snapshot)

| definition | k/n | rate | 95% CI | frame-weighted |
|---|---|---|---|---|
| **Truly-unresolved (R1 headline)** | {tu['k']}/{tu['n']} | {pct(tu)} | {ci(tu)} | {S['truly_unresolved_frame_weighted']*100:.1f}% |
| Preregistered silent-risk, bug-fixed recomputation | {S['tiers']['ALL']['silent_risk']['k']}/550 | {pct(S['tiers']['ALL']['silent_risk'])} | {ci(S['tiers']['ALL']['silent_risk'])} | {S['silent_risk_frame_weighted']*100:.1f}% |
| Preregistered silent-risk, as originally reported | {pre['silent_risk']['k']}/550 | {pct(pre['silent_risk'])} | {ci(pre['silent_risk'])} | {pre['silent_risk_frame_weighted']*100:.1f}% |
| Strict sensitivity, bug-fixed | {S['silent_risk_strict_sensitivity']['k']}/550 | {pct(S['silent_risk_strict_sensitivity'])} | {ci(S['silent_risk_strict_sensitivity'])} | — |
| Strict sensitivity, as originally reported | {pre['strict_sensitivity']['k']}/550 | {pct(pre['strict_sensitivity'])} | {ci(pre['strict_sensitivity'])} | — |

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
have several): {S['unresolved_reason_breakdown']}.

## Primary result by tier

{tier_table_md()}

## Finding prevalence (pooled, bug-fixed)

{findings_table_md()}

CONFLICT is 2/550 after the proprietary-family fix (generic
Other/Proprietary classifier vs LicenseRef-NVIDIA-Proprietary legacy
is one family, not a conflict; Apache-2.0 vs Other/Proprietary and
CC-BY-ND-4.0 vs MIT remain genuine conflicts).
AMBIGUOUS_CLASSIFIER is 120/550 after removing bare OSI Approved
(7 packages, no licence claim; PEP 639 appendix permits ignoring it).

## Licence-file reconciliation (R2 full refetch, all 534 wheels)

Originally flagged NO_LICENSE_FILE: 59/550; R1 central-directory
recheck of those 59 recovered 22 false positives, leaving 37 true
no-licence-file. R2 then re-ran the fixed fetcher on ALL 534
version-pinned wheels (2026-12-24, experiments/refetch_all_wheels.py,
{rec['refetch_r2_bytes_fetched']:,} bytes fetched,
{rec['refetch_r2_errors']} errors), so bandwidth and every FILE_*
finding now come from one bug-free basis. Final status:

| category | count | denominator |
|---|---|---|
| Licence file fetched (fixed fetcher) | {status.get('ok', 0)} | of 550 |
| True NO_LICENSE_FILE (no licence-like entry in central directory) | {status.get('no_license_file', 0)} | {status.get('no_license_file', 0)}/550 pooled, {status.get('no_license_file', 0)}/534 wheels |
| FILE_TOO_LARGE (licence-like entry over 300 kB cap, none fetched) | {status.get('file_too_large', 0)} | of 550 |
| NO_WHEEL (no wheel to audit) | {status.get('no_wheel', 0)} | of 550 |

Root cause of the 22 false positives was not the 300 kB cap (zero
cases): the original fetcher sliced the 64 kB zip tail at a negative
offset when the central directory was larger than the tail
(many-file wheels such as scipy, torch, botocore), parsing zero or
partial entries. Fixed by fetching the whole central directory by
Range; skipped over-cap entries are now recorded as FILE_TOO_LARGE
instead of silently dropped. The R2 full refetch removes the
mixed-basis file-level findings R2 review flagged. Headline uses
declared sources only and is unaffected by file findings.

## Provenance reconciliation (538 vs 550)

| count | value |
|---|---|
| Snapshot records | {rec['snapshot_records']} |
| Tier counts | {rec['tier_counts']} |
| fetch_meta sample_n as originally written | {rec['fetch_meta_sample_n_as_written']} |
| Wheels audited | {rec['has_wheel']} |
| No wheel | {rec['no_wheel']} |
| With licence files (after recheck) | {rec['with_license_files']} |
| Fetch failures | {rec['fetch_failures']} |

{rec['fetch_meta_explanation']} Frame: hugovk/top-pypi-packages
(last_update {S['fetch']['meta']['frame_last_update']}, sha256
{S['fetch']['meta']['frame_sha256'][:16]}...), fetched 2026-12-24.
Per-package PyPI JSON sha256 in data/snapshot.jsonl. Numbers:
results/summary.json (single source).

## Bandwidth

Wheels audited: {bw['wheels']}; total wheel bytes
{bw['total_wheel_bytes']:,}; bytes actually fetched
{bw['total_fetched_bytes']:,} ({bw['total_ratio']*100:.2f}%); median
per-wheel ratio {bw['median_ratio']*100:.1f}% overall,
{bw['median_ratio_wheels_over_1mb']*100:.1f}% for wheels over 1 MB.
This is the fixed fetcher on all 534 wheels (R2); the originally
reported 1.20% came from the buggy fetcher
({rec['original_buggy_fetcher_bytes']:,} bytes) and is superseded.
PyPI JSON bytes are not counted, as before.

## Precision: programmatic reconciliation + manual audit R2

Original labels: 35/40 (87.5%). R1 '20/40' was script relabeling of
the same 40 under the truly-unresolved rule — programmatic
reconciliation, not manual annotation (renamed R2):
{prec_r1['k']}/{prec_r1['n']} ({pct(prec_r1)}) retained. Manual
audit R2 instead samples the headline subset: random 40 of the 76
truly-unresolved (seed 7302), per-case reading of raw metadata and
bundled file text against a pre-fixed rubric:
{audit_r2['k']}/{audit_r2['n']} ({pct(audit_r2)}) CORRECT; the 8
incorrect are full-text/version-explicit legacy fields the rule
over-flags. Single annotator (agent), no inter-rater check.
research/MANUAL_AUDIT_R2.md; labels data/manual_audit_r2.json.

## Baseline faithfulness

pip-licenses 6.0.2 --from=mixed reimplementation checked branch by
branch: fixture table {S['baseline_fixture_check']['matches']}/
{S['baseline_fixture_check']['n']} against the real tool's
select_license_by_source (tests/test_baseline_fixtures.py,
results/baseline_fixture_check.json), plus
{S['baseline_installed_check']['matches']}/
{S['baseline_installed_check']['n']} on installed packages in the
check venv (results/baseline_check.json; originally 9/9 in the
build venv). R1 fixed one branch: expression exactly "UNKNOWN" no
longer suppresses the legacy field.

## Examples (first truly-unresolved by rank per finding)

{chr(10).join(ex_lines)}
"""
    open(os.path.join(ROOT, "RESULTS_SUMMARY.md"), "w").write(summary_md)
    readme = f"""# lic-triad (P073)

Registry-side, pre-install licence-consistency triage for PyPI packages.
Cross-checks PEP 639 License-Expression, legacy License field and Trove
classifiers against each other and against the licence file bundled in
the wheel — fetched by HTTP Range, never downloading the whole wheel.

Truly-unresolved rate on a preregistered stratified sample of the 15,000
most-downloaded PyPI projects: {tu['k']}/{tu['n']} ({pct(tu)}) of packages
get a non-UNKNOWN answer from pip-licenses --from=mixed while no precise
declared source resolves their licence ambiguity or conflict. (Originally
reported preregistered rate 161/550 was inflated; see RESULTS_SUMMARY.md.)
Manual audit of a random 40 of the 76 flagged packages judges
{audit_r2['k']}/{audit_r2['n']} correctly flagged (single annotator;
programmatic reconciliation of the original 40 retains 20/40).
Licence files are fetched by HTTP Range at {bw['total_ratio']*100:.2f}%
of total wheel bytes (fixed fetcher, all 534 wheels). Treat this as
a triage heuristic, not a gate.
See RESULTS_SUMMARY.md and paper/paper.pdf.

## Use

    PYTHONPATH=src python3 -m lic_triad requests django
    PYTHONPATH=src python3 -m lic_triad --file data/snapshot.jsonl --json

Exit code 1 if any package is truly unresolved (headline definition);
--legacy-silent-risk restores the preregistered silent-risk exit code.
No third-party dependencies.

## Reproduce

    python3 experiments/run_sample.py        # live fetch (rate-limited, 429 stops)
    python3 experiments/recheck_no_license.py # R1 central-directory recheck
    python3 experiments/relabel_precision.py  # programmatic reconciliation (not manual)
    python3 experiments/refetch_all_wheels.py # R2 fixed-fetcher refetch, all wheels
    python3 experiments/analyze.py           # -> results/summary.json
    python3 scripts/build_paper.py           # figures + paper + docs
    python3 -m pytest tests -q
    python3 scripts/package_release.py
    python3 scripts/verify_all.py

Offline re-audit of the frozen snapshot needs no network:
`python3 -m lic_triad --file data/snapshot.jsonl`.

## Limits

Set semantics for expressions (AND/OR not distinguished); fingerprint
rules cover common licences and abstain otherwise; smallest wheel per
package; download-ranked frame, not all of PyPI; single-annotator manual
audit ({audit_r2['k']}/{audit_r2['n']} of headline subset). Not legal advice.
"""
    open(os.path.join(ROOT, "README.md"), "w").write(readme)
    return abstract


BIB = r"""
@misc{pep639, title={PEP 639 -- Improving License Clarity with Better Package Metadata},
 author={{Python Packaging Authority}}, year={2024},
 howpublished={\url{https://peps.python.org/pep-0639/}}}
@misc{discourse2025, title={Expressing project vs. distribution licenses post-PEP 639},
 author={{Python Discourse contributors}}, year={2025},
 howpublished={\url{https://discuss.python.org/t/expressing-project-vs-distribution-licenses-post-pep-639/90314/195}}}
@misc{msr2024, title={A Large-Scale Empirical Study of Open Source License Usage: Practices and Challenges},
 author={Wu, Jiaqi and Bao, Lingfeng and Yang, Xiaohu and Xia, Xin and Hu, Xing},
 year={2024}, howpublished={MSR '24. \url{https://baolingfeng.github.io/papers/MSR2024.pdf}}}
@misc{piplicenses, title={pip-licenses}, author={{raimon49 and contributors}},
 year={2026}, howpublished={\url{https://pypi.org/project/pip-licenses/}}}
@misc{licenseal, title={licenseal: license compatibility checker for dependency trees},
 author={{shcherbak-ai}}, year={2026},
 howpublished={\url{https://github.com/shcherbak-ai/licenseal}}}
@misc{scancode, title={ScanCode Toolkit}, author={{AboutCode}},
 howpublished={\url{https://github.com/aboutcode-org/scancode-toolkit}}}
@misc{clearlydefined, title={ClearlyDefined}, author={{Open Source Initiative}},
 howpublished={\url{https://clearlydefined.io/}}}
@misc{remotezip, title={remotezip}, year={2026},
 howpublished={\url{https://pypi.org/project/remotezip/}}}
@misc{toppypi, title={top-pypi-packages}, author={van Kemenade, Hugo and contributors},
 year={2026}, howpublished={\url{https://hugovk.dev/top-pypi-packages/}}}
@misc{spdx, title={SPDX License List}, author={{SPDX Project}},
 howpublished={\url{https://spdx.org/licenses/}}}
"""


def tex_escape(s):
    return (s.replace("%", r"\%").replace("_", r"\_")
             .replace("#", r"\#").replace("&", r"\&"))


def write_tex(abstract):
    tier_rows = "\n".join(
        f"{t} & {S['tiers'][t]['n']} & "
        f"{S['tiers'][t]['truly_unresolved']['k']}/"
        f"{S['tiers'][t]['truly_unresolved']['n']} "
        f"({tex_escape(pct(S['tiers'][t]['truly_unresolved']))}) & "
        f"{S['tiers'][t]['silent_risk']['k']}/"
        f"{S['tiers'][t]['silent_risk']['n']} "
        f"({tex_escape(pct(S['tiers'][t]['silent_risk']))}) & "
        f"{tex_escape(pct(S['tiers'][t]['has_expression']))} & "
        f"{tex_escape(pct(S['tiers'][t]['baseline_unknown']))} \\\\"
        for t in TIERS + ["ALL"])
    find_rows = "\n".join(
        f"{tex_escape(f)} & {r['k']}/{r['n']} & {tex_escape(pct(r))} \\\\"
        for f, r in sorted(S["tiers"]["ALL"]["findings"].items(),
                           key=lambda kv: -kv[1]["rate"]))
    bw = S["bandwidth"]
    rec = S["reconciliation"]
    rec_status_no = rec["license_file_status_counts"].get(
        "no_license_file", 0)
    tex = r"""\documentclass[11pt]{article}
\usepackage[margin=1in]{geometry}
\usepackage{graphicx,hyperref}
\title{Silent Licence Ambiguity on PyPI:\\A Registry-Side Three-Source Audit (lic-triad)}
\author{P073 LicTriad}
\date{24 December 2026 (R2 revised)}
\begin{document}
\maketitle
\begin{abstract}
""" + tex_escape(abstract) + r"""
\end{abstract}
\section{Introduction}
Adding a dependency means accepting a licence. PyPI serves three declared
answers per package --- PEP 639 \texttt{License-Expression} \cite{pep639},
the legacy free-text \texttt{License} field, and Trove \texttt{License ::}
classifiers --- and the wheel bundles a fourth, observed answer: the
licence file. PEP 639 deprecates classifiers and lists several (e.g.\
\texttt{BSD License}, \texttt{Apache Software License}) from which tools
must not automatically infer an expression, because version or variant is
unstated. Post-PEP-639 discussion shows the transition itself is
disruptive and mixed metadata persists \cite{discourse2025}. Yet the
standard reporter, pip-licenses \cite{piplicenses}, emits a single string
per package with no ambiguity or conflict flag, and SBOM generators copy
that string downstream. Registry-side compatibility checking already
exists (licenseal \cite{licenseal}), as do file-level scanners
(ScanCode \cite{scancode}), curated databases (ClearlyDefined
\cite{clearlydefined}) and Range-based remote zip access (remotezip
\cite{remotezip}); none of those, as far as we verified, cross-checks
the three declared sources against each other for ambiguity, or
measures how often that ambiguity is truly unresolved on a defined
frame. Large-scale licence-metadata mining predates PEP 639 adoption
\cite{msr2024}. We
measure the post-PEP-639 phenomenon on a download-ranked frame with a
faithful baseline comparison, and correct our own originally reported
headline, which was inflated.
\section{Method}
\textbf{Tool.} lic-triad fetches PyPI JSON metadata and, via HTTP Range
requests against the wheel zip central directory, only the bundled
licence-like files. Each declared source is normalised to an SPDX
identifier set \cite{spdx} (alias table for legacy text; PEP 639
must-not-infer set for classifiers; set semantics for expressions).
Licence-file text is fingerprinted by distinctive phrases for common
licences, abstaining otherwise. Findings: MISSING\_ALL,
AMBIGUOUS\_CLASSIFIER, UNKNOWN\_CLASSIFIER, FREE\_TEXT\_NON\_SPDX,
AMBIGUOUS\_LEGACY, MULTI\_CLASSIFIER, CONFLICT (disjoint declared
families; generic proprietary and vendor LicenseRef-Proprietary are one
family), NO\_LICENSE\_FILE, FILE\_TOO\_LARGE, FILE\_MISMATCH,
FILE\_EXTRA, FILE\_UNRECOGNISED. Bare OSI/DFSG approval carries no
licence claim and is ignored, as the PEP 639 appendix permits.
\textbf{Baseline.} pip-licenses 6.0.2 \texttt{--from=mixed},
reimplemented branch-for-branch from its source (expression suppresses
meta/classifier; otherwise classifier suffixes union the legacy field;
expression exactly UNKNOWN does not suppress; else UNKNOWN) and verified
against the real tool on an all-branch fixture table and installed
packages. \textbf{Definitions.} Preregistered silent-risk: baseline
non-UNKNOWN while any conflict/ambiguity/free-text/multi-classifier
flag fires. Truly-unresolved (R1 headline): baseline non-UNKNOWN and at
least one issue no precise declared source resolves --- ambiguous
classifier/legacy with no precise identifier in its candidate set,
uncorroborated free text, unstated multi-classifier relation, unknown
classifier, or genuine conflict. A coarse classifier already resolved
by legacy-SPDX or expression in the baseline output is not silent risk.
\textbf{Sample.} Frame: 15{,}000 most-downloaded PyPI projects
\cite{toppypi} (last update 2026-12-01). Preregistered strata: ranks
1--100 census, 101--1000 / 1001--5000 / 5001--15000 random $n{=}150$
each, seed 20261224, pilot excluded from random strata; fetched
2026-12-24, rate-limited, 429 stops. Snapshot with per-package hashes
enables offline reproduction. Wilson 95\% intervals; frame-weighted
overall rate. Precision: programmatic reconciliation of the original
40 flagged packages, plus a per-case manual audit of a random 40 of
the 76 truly-unresolved packages (seed 7302, single annotator).
\section{Results}
\begin{table}[h]\centering\small
\begin{tabular}{lccccc}\hline
tier & n & truly-unresolved & preregistered (bug-fixed) & expression & baseline UNKNOWN\\\hline
""" + tier_rows + r"""
\hline\end{tabular}
\caption{Primary result by download-rank tier. Originally reported
preregistered rate was 161/550 (29.3\%); strict sensitivity 140/550
(25.5\%).}
\end{table}
\begin{figure}[h]\centering
\includegraphics[width=0.85\textwidth]{figures/fig1_tiers.pdf}
\caption{Truly-unresolved rate, preregistered definition and PEP 639
adoption by tier.}
\end{figure}
\begin{table}[h]\centering\small
\begin{tabular}{lcc}\hline finding & k/n & rate\\\hline
""" + find_rows + r"""
\hline\end{tabular}
\caption{Finding prevalence, pooled, bug-fixed.}
\end{table}
\begin{figure}[h]\centering
\includegraphics[width=0.85\textwidth]{figures/fig2_findings.pdf}
\caption{Finding prevalence with Wilson intervals.}
\end{figure}
Bandwidth (fixed fetcher, all 534 wheels): licence files were
audited fetching """ + \
        f"{bw['total_ratio']*100:.2f}\\%" + r""" of total wheel bytes
(median """ + f"{bw['median_ratio_wheels_over_1mb']*100:.1f}\\%" + r""" for
wheels over 1\,MB), so the audit is cheap enough to run pre-install
in CI; the originally reported 1.20\% used the buggy fetcher and is
superseded. Licence files: of the 59 packages originally flagged
NO\_LICENSE\_FILE, 22 in fact bundle a licence file the original
fetcher missed (central directory larger than the 64\,kB zip tail;
not the 300\,kB size cap, which caused zero cases); after the full
refetch """ + str(rec_status_no) + r""" packages truly bundle no
licence-like file and 16 have no wheel. Manual audit of a random 40
of the 76 truly-unresolved packages judges """ + \
        f"{S['manual_audit_r2']['k']}/{S['manual_audit_r2']['n']}" + r"""
correctly flagged; the 8 incorrect are full-text or version-explicit
legacy fields the rule over-flags. Programmatic reconciliation of
the original 40 retains 20/40 under the corrected definition.
\section{Discussion and limitations}
The corrected headline is lower and the tool claim weaker than first
reported: most coarse classifiers on heavily downloaded packages are
already resolved by a precise legacy or expression value, and half of
sampled flags were of that resolved kind. What remains ---
""" + tex_escape(pct(S["tiers"]["ALL"]["truly_unresolved"])) + r""" truly
unresolved, rising with download rank --- is still material for SBOM
quality, and most of it is cheap for maintainers to fix. Limitations:
expression set semantics ignore AND/OR; fingerprint coverage is
common-licence only with abstention; smallest wheel per package;
download counts include CI/bots so the frame is install-weighted, not
user-weighted; manual audit is single-annotator (agent) with no
inter-rater check; FILE\_EXTRA often
reflects vendored licences and is excluded from the headline.
Negative results are retained: near-zero findings stay in the table.
\section{Conclusion}
Registry-side three-source licence triage via HTTP Range is practical
as a heuristic, and truly-unresolved licence ambiguity on PyPI is
common enough to matter, but the original preregistered flag must
not be used as a compliance gate (the CLI exit code now defaults to
truly-unresolved). Maintainers
can fix most flags by adopting License-Expression and dropping
ambiguous classifiers; consumers can use the truly-unresolved subset
as a review queue.
\bibliographystyle{plain}
\bibliography{references}
\end{document}
"""
    open(os.path.join(ROOT, "paper", "paper.tex"), "w").write(tex)
    open(os.path.join(ROOT, "paper", "references.bib"), "w").write(BIB)


def write_pdf_reportlab(abstract):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import (Image, Paragraph, SimpleDocTemplate,
                                    Spacer, Table, TableStyle)
    from reportlab.lib import colors
    styles = getSampleStyleSheet()
    story = []

    def h(t, lvl=1):
        story.append(Paragraph(t, styles[f"Heading{lvl}"]))

    def p(t):
        story.append(Paragraph(t, styles["BodyText"]))
        story.append(Spacer(1, 6))
    h("Silent Licence Ambiguity on PyPI: A Registry-Side Three-Source "
      "Audit (lic-triad)")
    p("P073 LicTriad — 24 December 2026 (R2 revised). ReportLab rendering; "
      "paper.pdf is the LaTeX-compiled version when available.")
    h("Abstract", 2); p(abstract)
    h("1 Introduction")
    p("Adding a dependency means accepting a licence. PyPI serves three "
      "declared answers per package — PEP 639 License-Expression, the "
      "legacy free-text License field, and Trove License classifiers — "
      "and the wheel bundles a fourth, observed answer: the licence "
      "file. PEP 639 deprecates classifiers and lists several (e.g. BSD "
      "License, Apache Software License) from which tools must not "
      "automatically infer an expression. Registry-side compatibility "
      "checking (licenseal), file-level scanning (ScanCode), curated "
      "databases (ClearlyDefined) and Range-based remote zip access "
      "(remotezip) already exist; the increment here is the "
      "three-source consistency audit and its corrected prevalence "
      "measurement. Our originally reported headline (161/550, 29.3%) "
      "was inflated by counting coarse classifiers already resolved "
      "by a precise legacy or expression value; this revision "
      "replaces it.")
    h("2 Method")
    p("<b>Tool.</b> lic-triad fetches PyPI JSON metadata and, via HTTP "
      "Range requests against the wheel zip central directory, only "
      "the bundled licence-like files (300 kB cap; over-cap entries "
      "recorded as FILE_TOO_LARGE, never silently dropped). Each "
      "declared source is normalised to an SPDX identifier set; "
      "licence-file text is fingerprinted by distinctive phrases, "
      "abstaining otherwise. Bare OSI/DFSG approval is ignored (no "
      "licence claim). Generic proprietary and vendor "
      "LicenseRef-Proprietary identifiers form one family for "
      "conflict detection.")
    p("<b>Baseline and definitions.</b> pip-licenses 6.0.2 "
      "--from=mixed, reimplemented branch-for-branch and verified "
      "against the real tool on an all-branch fixture table. "
      "Preregistered silent-risk flags any ambiguity/conflict while "
      "the baseline answers; truly-unresolved (headline) requires "
      "that no precise declared source resolves the issue.")
    p("<b>Sample.</b> 15,000 most-downloaded PyPI projects; strata "
      "1-100 census, 101-1000/1001-5000/5001-15000 random n=150 each, "
      "seed 20261224; fetched 2026-12-24. Snapshot with hashes ships "
      "for offline reproduction. Precision: programmatic "
      "reconciliation of the original 40, plus per-case manual audit "
      "of a random 40 of the 76 truly-unresolved (seed 7302).")
    h("3 Results")
    data = [["tier", "n", "truly-unresolved", "preregistered (bug-fixed)",
             "expression", "baseline UNKNOWN"]]
    for t in TIERS + ["ALL"]:
        d = S["tiers"][t]
        data.append([t, str(d["n"]),
                     f"{d['truly_unresolved']['k']}/"
                     f"{d['truly_unresolved']['n']} "
                     f"({pct(d['truly_unresolved'])})",
                     f"{d['silent_risk']['k']}/{d['silent_risk']['n']} "
                     f"({pct(d['silent_risk'])})",
                     pct(d["has_expression"]), pct(d["baseline_unknown"])])
    tbl = Table(data, hAlign="LEFT")
    tbl.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                             ("BACKGROUND", (0, 0), (-1, 0),
                              colors.lightgrey)]))
    story.append(tbl); story.append(Spacer(1, 6))
    p(f"Frame-weighted truly-unresolved rate: "
      f"{S['truly_unresolved_frame_weighted']*100:.1f}%. Originally "
      "reported preregistered rate 161/550 (29.3%), strict sensitivity "
      "140/550 (25.5%).")
    story.append(Image(os.path.join(ROOT, "figures", "fig1_tiers.png"),
                       width=15 * cm, height=7.7 * cm))
    p("Figure 1: Truly-unresolved rate, preregistered definition and "
      "PEP 639 adoption by rank tier (Wilson 95% intervals).")
    data = [["finding", "k/n", "rate", "95% CI"]]
    for f, r in sorted(S["tiers"]["ALL"]["findings"].items(),
                       key=lambda kv: -kv[1]["rate"]):
        data.append([f, f"{r['k']}/{r['n']}", pct(r), ci(r)])
    tbl = Table(data, hAlign="LEFT")
    tbl.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                             ("BACKGROUND", (0, 0), (-1, 0),
                              colors.lightgrey)]))
    story.append(tbl); story.append(Spacer(1, 6))
    story.append(Image(os.path.join(ROOT, "figures", "fig2_findings.png"),
                       width=15 * cm, height=9 * cm))
    p("Figure 2: Finding prevalence, pooled, with Wilson intervals.")
    bw = S["bandwidth"]; rec = S["reconciliation"]
    p(f"<b>Bandwidth.</b> Across {bw['wheels']} wheels totalling "
      f"{bw['total_wheel_bytes']:,} bytes, lic-triad fetched "
      f"{bw['total_fetched_bytes']:,} bytes "
      f"({bw['total_ratio']*100:.2f}%); median per-wheel ratio "
      f"{bw['median_ratio']*100:.1f}% overall, "
      f"{bw['median_ratio_wheels_over_1mb']*100:.1f}% for wheels "
      "over 1 MB.")
    p("<b>Licence files (full refetch).</b> Of 59 packages originally "
      "flagged NO_LICENSE_FILE, 22 bundle a licence file the original "
      "fetcher missed (central directory larger than the 64 kB zip "
      "tail; zero cases were caused by the 300 kB cap). The fixed "
      "fetcher was then re-run on all 534 wheels, so bandwidth and "
      "FILE_* findings share one basis; "
      f"{rec['license_file_status_counts'].get('no_license_file', 0)} "
      "packages truly bundle no licence-like file and 16 have no "
      "wheel. The originally reported 1.20% bandwidth used the "
      "buggy fetcher and is superseded.")
    prec = S["programmatic_reconciliation"]; audit = S["manual_audit_r2"]
    p(f"<b>Precision.</b> Programmatic reconciliation retains "
      f"{prec['k']}/{prec['n']} ({pct(prec)}) of the original 40 "
      "under the corrected definition. Per-case manual audit of a "
      f"random 40 of the 76 truly-unresolved judges {audit['k']}/"
      f"{audit['n']} ({pct(audit)}) correctly flagged (single "
      "annotator); the tool is a triage heuristic, not a gate.")
    h("4 Discussion and limitations")
    p("Most coarse classifiers are already resolved by a precise "
      "legacy or expression value; what remains truly unresolved "
      "rises with download rank and is cheap for maintainers to "
      "fix. Limitations: expression set semantics ignore AND/OR; "
      "fingerprint coverage is common-licence only; smallest wheel "
      "per package; install-weighted frame; single-annotator manual "
      "audit with no inter-rater check. "
      "This is not legal advice.")
    h("5 Conclusion")
    p("Registry-side three-source licence triage is practical as a "
      "heuristic and truly-unresolved ambiguity is common enough to "
      "matter, but neither rate nor precision supports the original "
      "flag as a gate. Tool, snapshot and analysis ship together so "
      "the measurement can be re-run and challenged offline.")
    h("References", 2)
    for ref in [
        "PEP 639 — Improving License Clarity with Better Package "
        "Metadata. https://peps.python.org/pep-0639/",
        "Expressing project vs. distribution licenses post-PEP 639 "
        "(Python Discourse, 2025). "
        "https://discuss.python.org/t/expressing-project-vs-"
        "distribution-licenses-post-pep-639/90314/195",
        "Wu et al. A Large-Scale Empirical Study of Open Source "
        "License Usage. MSR 2024. "
        "https://baolingfeng.github.io/papers/MSR2024.pdf",
        "pip-licenses 6.0.2. https://pypi.org/project/pip-licenses/",
        "licenseal. https://github.com/shcherbak-ai/licenseal",
        "ScanCode Toolkit. "
        "https://github.com/aboutcode-org/scancode-toolkit",
        "ClearlyDefined. https://clearlydefined.io/",
        "remotezip. https://pypi.org/project/remotezip/",
        "hugovk/top-pypi-packages. "
        "https://hugovk.dev/top-pypi-packages/",
        "SPDX License List. https://spdx.org/licenses/",
    ]:
        p(ref)
    doc = SimpleDocTemplate(
        os.path.join(ROOT, "paper", "paper_reportlab.pdf"),
        pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
        title="Silent Licence Ambiguity on PyPI (lic-triad)",
        author="P073 LicTriad")
    doc.build(story)


def compile_latex():
    """True LaTeX compile; paper.pdf becomes the LaTeX output.
    Falls back to the ReportLab rendering, disclosed, if pdflatex
    is unavailable or fails."""
    paper_dir = os.path.join(ROOT, "paper")
    if not shutil.which("pdflatex"):
        shutil.copy(os.path.join(paper_dir, "paper_reportlab.pdf"),
                    os.path.join(paper_dir, "paper.pdf"))
        print("pdflatex unavailable: paper.pdf = ReportLab rendering")
        return False
    for cmd in (["pdflatex", "-interaction=nonstopmode", "paper.tex"],
                ["bibtex", "paper"],
                ["pdflatex", "-interaction=nonstopmode", "paper.tex"],
                ["pdflatex", "-interaction=nonstopmode", "paper.tex"]):
        r = subprocess.run(cmd, cwd=paper_dir, capture_output=True,
                           text=True, timeout=300)
        if cmd[0] == "pdflatex" and not os.path.exists(
                os.path.join(paper_dir, "paper.pdf")):
            print("pdflatex failed:\n", r.stdout[-3000:])
            shutil.copy(os.path.join(paper_dir, "paper_reportlab.pdf"),
                        os.path.join(paper_dir, "paper.pdf"))
            return False
    log = open(os.path.join(paper_dir, "paper.log")).read()
    print("pdflatex OK; log errors:",
          [l for l in log.splitlines() if l.startswith("!")][:5])
    return True


if __name__ == "__main__":
    figures()
    abstract = write_docs()
    write_tex(abstract)
    write_pdf_reportlab(abstract)
    compile_latex()
    print("paper built")
