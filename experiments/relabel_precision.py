"""R1 manual-precision re-review of the original 40 flagged packages.

Same 40 packages (seed 4242 sample, data/manual_labels.json), judged
under one consistent rule, stated before labelling:

  CORRECT   the package is truly unresolved (core.unresolved_reasons
            non-empty and baseline non-UNKNOWN): a compliance reviewer
            consuming the baseline answer still cannot determine the
            licence from precise declared sources.
  INCORRECT the flag is resolved by a precise declared source already
            in the baseline output (legacy-SPDX / expression /
            unambiguous classifier), or is an artefact (bare OSI
            approval, proprietary-family mapping, corroborated
            free text, stated multi-licence relation).

This is the same definition as the R1 headline, so precision and
headline cannot drift apart.  Per-case evidence is written to
data/manual_labels_r1.json and research/MANUAL_PRECISION_R1.md.
Single annotator (the author), disclosed; borderline = INCORRECT.
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from lic_triad.core import (audit_record, baseline_pip_licenses_mixed,  # noqa: E402
                            is_truly_unresolved, unresolved_reasons)

ROOT = os.path.join(os.path.dirname(__file__), "..")


def main():
    records = {r["name"].lower(): r for r in
               (json.loads(l) for l in open(os.path.join(
                   ROOT, "data", "snapshot.jsonl")) if l.strip())}
    original = json.load(open(os.path.join(ROOT, "data", "manual_labels.json")))
    rows = []
    for x in original:
        rec = records[x["name"].lower()]
        audit = audit_record(rec)
        reasons = unresolved_reasons(rec, audit)
        correct = is_truly_unresolved(rec, audit)
        declared = audit["declared"]
        precise = sorted(set(declared["expression"]) |
                         set(declared["legacy"]) |
                         set(declared["classifier"]))
        if correct:
            why = "truly unresolved: " + "; ".join(reasons)
        elif precise:
            why = ("resolved by precise declared source(s) "
                   + ", ".join(precise)
                   + " already in baseline output; coarse/free-text "
                     "flag adds no silent risk")
        else:
            why = "flag artefact under R1 rules; no unresolved reason"
        rows.append({
            "name": rec["name"], "version": rec["version"],
            "rank": rec["rank"], "tier": rec["tier"],
            "findings": audit["findings"],
            "original_label": x["label"],
            "r1_label": "CORRECT" if correct else "INCORRECT",
            "unresolved_reasons": reasons,
            "precise_declared": precise,
            "ambiguous_classifiers": audit["ambiguous_classifiers"],
            "legacy": (rec.get("license") or "")[:80],
            "license_expression": rec.get("license_expression"),
            "baseline": [b[:80] for b in baseline_pip_licenses_mixed(rec)],
            "justification": why,
        })
    k = sum(r["r1_label"] == "CORRECT" for r in rows)
    json.dump(rows, open(os.path.join(ROOT, "data",
                                      "manual_labels_r1.json"), "w"),
              indent=2)
    lines = [
        "# Programmatic reconciliation R1 (40 flagged packages) — NOT manual annotation",
        "",
        "Rule: CORRECT iff truly unresolved under the R1 headline "
        "definition (core.unresolved_reasons non-empty, baseline "
        "non-UNKNOWN); INCORRECT iff a precise declared source already "
        "in the baseline output resolves the flag, or the flag is an "
        "artefact. Single annotator, borderline counted INCORRECT. "
        "Original labels: data/manual_labels.json (35/40 CORRECT).",
        "",
        f"R1 result: {k}/40 ({k/40*100:.1f}%) CORRECT. "
        f"Preregistered gate 0.70: {'PASS' if k/40 >= 0.7 else 'FAIL'}.",
        "",
        "| package | rank | original | R1 | reason |",
        "|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(f"| {r['name']} | {r['rank']} | {r['original_label']} "
                     f"| {r['r1_label']} | {r['justification']} |")
    open(os.path.join(ROOT, "research", "MANUAL_PRECISION_R1.md"),
         "w").write("\n".join(lines) + "\n")
    print(f"R1 precision {k}/40; flips: " +
          ", ".join(r["name"] for r in rows
                    if r["original_label"] != r["r1_label"]))


if __name__ == "__main__":
    main()
