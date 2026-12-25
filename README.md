# lic-triad (P073)

Registry-side, pre-install licence-consistency triage for PyPI packages.
Cross-checks PEP 639 License-Expression, legacy License field and Trove
classifiers against each other and against the licence file bundled in
the wheel — fetched by HTTP Range, never downloading the whole wheel.

Truly-unresolved rate on a preregistered stratified sample of the 15,000
most-downloaded PyPI projects: 76/550 (13.8%) of packages
get a non-UNKNOWN answer from pip-licenses --from=mixed while no precise
declared source resolves their licence ambiguity or conflict. (Originally
reported preregistered rate 161/550 was inflated; see RESULTS_SUMMARY.md.)
Manual audit of a random 40 of the 76 flagged packages judges
32/40 correctly flagged (single annotator;
programmatic reconciliation of the original 40 retains 20/40).
Licence files are fetched by HTTP Range at 1.58%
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
audit (32/40 of headline subset). Not legal advice.
