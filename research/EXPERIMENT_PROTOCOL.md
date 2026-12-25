# Experiment protocol

Frozen with SPEC_FREEZE.md (2026-12-24) before main fetch.

1. Frame: hugovk top-pypi-packages.min.json (last_update 2026-12-01),
   sha256 recorded in summary.json at fetch time.
2. Sample: strata 1-100 census; 101-1000, 1001-5000, 5001-15000 random
   n=150 each, seed 20261224, pilot names excluded.
3. Fetch: PyPI JSON + smallest wheel licence files via Range; 6 workers (amended
   2026-12-24 before outcomes, see SPEC_FREEZE), 0.15 s spacing per
   worker; one retry; 429 = stop and report. Snapshot extracted
   records to data/snapshot.jsonl with hashes.
4. Analyse offline from snapshot only (experiments/analyze.py) ->
   results/summary.json (single source of numbers).
5. Baseline check: real pip-licenses 6.0.2 in build venv vs
   reimplementation on same installed packages.
6. Manual precision rubric (40 flagged, seed 4242): a flag is CORRECT if
   the stored evidence shows a human compliance reviewer would need to
   look beyond the baseline's single answer: ambiguous classifier really
   is version/variant-ambiguous; conflict sources really name different
   licence families; free-text really is not a machine SPDX id;
   multi-classifier relation really is unstated. INCORRECT if the flag is
   an artefact of our normalisation (e.g. alias we missed that is in fact
   unambiguous, classifier mapping error). Borderline counts INCORRECT.
   Labels in data/manual_labels.json with one-line justification each.
7. No retuning after seeing main results. Bugs found after the run are
   fixed only if they crash; semantic fixes require re-running the whole
   sample and disclosing both numbers.
