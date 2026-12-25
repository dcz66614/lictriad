"""Offline analysis from data/snapshot.jsonl -> results/summary.json.
summary.json is the single source of numbers for paper/README.

R1 three-layer reporting (all from the same snapshot):
  1. preregistered_as_reported: numbers as originally reported
     (161/550 silent-risk, 140/550 strict), retained as comparator;
  2. bug-fixed recomputation of the preregistered definition
     (bare-OSI, proprietary-family, baseline UNKNOWN-branch and
     central-directory fixes applied);
  3. headline truly-unresolved rate: baseline non-UNKNOWN and at
     least one issue no precise declared source resolves.
"""
import json
import math
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from lic_triad.core import (audit_record, baseline_pip_licenses_mixed,  # noqa: E402
                            is_silent_risk, is_truly_unresolved,
                            unresolved_reasons)

ROOT = os.path.join(os.path.dirname(__file__), "..")
TIERS = ["1-100", "101-1000", "1001-5000", "5001-15000"]
FRAME_W = {"1-100": 100 / 15000, "101-1000": 900 / 15000,
           "1001-5000": 4000 / 15000, "5001-15000": 10000 / 15000}
FINDINGS = ["MISSING_ALL", "AMBIGUOUS_CLASSIFIER", "UNKNOWN_CLASSIFIER",
            "FREE_TEXT_NON_SPDX", "AMBIGUOUS_LEGACY", "MULTI_CLASSIFIER",
            "CONFLICT", "NO_LICENSE_FILE", "FILE_TOO_LARGE",
            "LICENSE_FILE_FETCH_ERROR", "FILE_MISMATCH", "FILE_EXTRA",
            "FILE_UNRECOGNISED"]


def wilson(k, n, z=1.96):
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, c - h), 4), round(min(1.0, c + h), 4)]


def rate(k, n):
    return {"k": k, "n": n, "rate": round(k / n, 4) if n else 0.0,
            "ci95": wilson(k, n)}


def main():
    records = [json.loads(l) for l in open(os.path.join(
        ROOT, "data", "snapshot.jsonl")) if l.strip()]
    fetch_meta = json.load(open(os.path.join(ROOT, "data", "fetch_meta.json")))
    per = []
    for rec in records:
        audit = audit_record(rec)
        per.append({"rec": rec, "audit": audit,
                    "baseline": baseline_pip_licenses_mixed(rec),
                    "silent": is_silent_risk(rec, audit),
                    "truly": is_truly_unresolved(rec, audit),
                    "reasons": unresolved_reasons(rec, audit)})
    summary = {"fetch": fetch_meta, "n_records": len(records), "tiers": {}}
    for tier in TIERS + ["ALL"]:
        rows = per if tier == "ALL" else [p for p in per
                                          if p["rec"]["tier"] == tier]
        n = len(rows)
        summary["tiers"][tier] = {
            "n": n,
            "truly_unresolved": rate(sum(p["truly"] for p in rows), n),
            "silent_risk": rate(sum(p["silent"] for p in rows), n),
            "baseline_unknown": rate(
                sum(p["baseline"] == ["UNKNOWN"] for p in rows), n),
            "has_expression": rate(
                sum(bool(p["rec"].get("license_expression")) for p in rows), n),
            "has_legacy": rate(
                sum(bool((p["rec"].get("license") or "").strip())
                    for p in rows), n),
            "has_classifier": rate(
                sum(any(c.startswith("License ::")
                        for c in p["rec"]["classifiers"]) for p in rows), n),
            "has_wheel": rate(sum(bool(p["rec"].get("has_wheel"))
                                  for p in rows), n),
            "findings": {f: rate(sum(f in p["audit"]["findings"]
                                     for p in rows), n) for f in FINDINGS},
        }
    summary["truly_unresolved_frame_weighted"] = round(sum(
        FRAME_W[t] * summary["tiers"][t]["truly_unresolved"]["rate"]
        for t in TIERS), 4)
    summary["silent_risk_frame_weighted"] = round(sum(
        FRAME_W[t] * summary["tiers"][t]["silent_risk"]["rate"]
        for t in TIERS), 4)
    summary["preregistered_as_reported"] = {
        "silent_risk": rate(161, 550),
        "silent_risk_frame_weighted": 0.3413,
        "strict_sensitivity": rate(140, 550),
        "manual_precision": rate(35, 40),
        "note": "As originally reported in R1 handoff, before R1 bug "
                "fixes (bare-OSI ambiguous, proprietary-family "
                "conflict, baseline UNKNOWN branch) and before the "
                "truly-unresolved headline definition. Retained as "
                "comparator, not the headline.",
    }
    strict = [p for p in per if p["silent"] and not (
        p["rec"].get("license_expression") and
        set(p["audit"]["findings"]) <= {"AMBIGUOUS_CLASSIFIER",
                                        "MULTI_CLASSIFIER",
                                        "NO_LICENSE_FILE", "FILE_TOO_LARGE",
                                        "FILE_EXTRA", "FILE_UNRECOGNISED"})]
    summary["silent_risk_strict_sensitivity"] = rate(len(strict), len(per))
    summary["unresolved_reason_breakdown"] = dict(Counter(
        r.split(":")[0] for p in per if p["truly"] for r in p["reasons"]))
    # bandwidth: R2 fixed-fetcher refetch of ALL 534 wheels
    # (wheel_bytes_fetched now holds fixed-fetcher bytes; original
    # buggy-fetcher bytes preserved per record)
    ratios = sorted(p["rec"]["wheel_bytes_fetched"] / p["rec"]["wheel_size"]
                    for p in per if p["rec"].get("wheel_size"))
    big = sorted(p["rec"]["wheel_bytes_fetched"] / p["rec"]["wheel_size"]
                 for p in per if (p["rec"].get("wheel_size") or 0) > 1_000_000)
    summary["bandwidth"] = {
        "wheels": len(ratios),
        "median_ratio": round(ratios[len(ratios) // 2], 4) if ratios else None,
        "total_wheel_bytes": sum(p["rec"]["wheel_size"] or 0 for p in per),
        "total_fetched_bytes": sum(p["rec"]["wheel_bytes_fetched"] for p in per),
        "median_ratio_wheels_over_1mb":
            round(big[len(big) // 2], 4) if big else None,
        "wheels_over_1mb": len(big),
    }
    summary["bandwidth"]["total_ratio"] = round(
        summary["bandwidth"]["total_fetched_bytes"] /
        max(1, summary["bandwidth"]["total_wheel_bytes"]), 4)
    # provenance reconciliation (R1 item 5)
    status = Counter(r.get("license_file_status", "unknown") for r in records)
    rechecked = [r for r in records if "recheck" in r]
    summary["reconciliation"] = {
        "snapshot_records": len(records),
        "tier_counts": {t: summary["tiers"][t]["n"] for t in TIERS},
        "fetch_meta_sample_n_as_written": fetch_meta.get("sample_n"),
        "fetch_meta_explanation":
            "run_sample.py applied pilot exclusion to the census "
            "stratum when counting the sample (88 + 150*3 = 538); the "
            "snapshot itself contains the full 1-100 census (all 12 "
            "pilot census ranks present) and 150 per random stratum "
            "with pilot ranks excluded, i.e. the preregistered 550. "
            "538 is a counting bug in fetch_meta, not missing data. "
            "Fixed in run_sample.py for future runs.",
        "has_wheel": sum(bool(r.get("has_wheel")) for r in records),
        "no_wheel": sum(not r.get("has_wheel") for r in records),
        "with_license_files": sum(bool(r.get("license_files"))
                                  for r in records),
        "license_file_status_counts": dict(status),
        "originally_flagged_no_license_file": len(rechecked),
        "refetch_r2_wheels": sum(1 for r in records if "refetch_r2" in r),
        "refetch_r2_errors": sum(
            1 for r in records if r.get("refetch_r2", {}).get("error")),
        "refetch_r2_bytes_fetched": sum(
            r.get("wheel_bytes_fetched_fixed", 0) for r in records),
        "original_buggy_fetcher_bytes": sum(
            r.get("wheel_bytes_fetched_original",
                  r.get("wheel_bytes_fetched", 0)) for r in records),
        "recheck_bytes_fetched": sum(
            r["recheck"].get("bytes_fetched", 0) for r in rechecked),
        "fetch_failures": fetch_meta.get("failures"),
        "stopped_429": fetch_meta.get("stopped_429"),
    }
    # examples: first truly-unresolved per finding type, by rank
    examples = {}
    for p in sorted(per, key=lambda x: x["rec"]["rank"]):
        for f in p["audit"]["findings"]:
            if f not in examples and p["truly"]:
                examples[f] = {
                    "name": p["rec"]["name"], "version": p["rec"]["version"],
                    "rank": p["rec"]["rank"],
                    "baseline": [b[:120] for b in p["baseline"]],
                    "declared": p["audit"]["declared"],
                    "ambiguous_classifiers":
                        p["audit"]["ambiguous_classifiers"],
                    "unresolved_reasons": p["reasons"],
                    "file_ids": p["audit"]["file_ids"]}
    summary["examples"] = examples
    # manual_precision_r1 renamed R2: it is programmatic
    # reconciliation (script relabeling), not manual annotation.
    for key, fname, label_key in [
            ("manual_precision", "manual_labels.json", "label"),
            ("programmatic_reconciliation", "manual_labels_r1.json",
             "r1_label"),
            ("manual_audit_r2", "manual_audit_r2.json", "label")]:
        path = os.path.join(ROOT, "data", fname)
        if os.path.exists(path):
            labels = json.load(open(path))
            k = sum(1 for x in labels if x[label_key] == "CORRECT")
            summary[key] = {**rate(k, len(labels)), "labels": labels}
    for key, fname in [("baseline_installed_check", "baseline_check.json"),
                       ("baseline_fixture_check",
                        "baseline_fixture_check.json")]:
        path = os.path.join(ROOT, "results", fname)
        if os.path.exists(path):
            d = json.load(open(path))
            summary[key] = {"n": d["n"], "matches": d["matches"]}
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results", "summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2, sort_keys=True)
    print("truly", {t: summary["tiers"][t]["truly_unresolved"]
                    for t in TIERS + ["ALL"]})
    print("weighted truly", summary["truly_unresolved_frame_weighted"],
          "silent bugfixed", summary["tiers"]["ALL"]["silent_risk"],
          "strict bugfixed", summary["silent_risk_strict_sensitivity"])
    print("reconciliation", summary["reconciliation"])


if __name__ == "__main__":
    main()
