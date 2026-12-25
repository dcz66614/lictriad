"""lic-triad CLI: audit PyPI packages before installing them.

Usage:
  python -m lic_triad requests django ...
  python -m lic_triad --file snapshot.jsonl        (offline re-audit)
Exit code 1 if any package is truly unresolved (the headline
definition: baseline answers, but no precise declared source resolves
the ambiguity/conflict), else 0.  --legacy-silent-risk restores the
preregistered silent-risk definition for the exit code instead.
"""
import argparse
import json
import sys

from .core import (audit_record, baseline_pip_licenses_mixed,
                   is_silent_risk, is_truly_unresolved, unresolved_reasons)


def audit_one(rec):
    audit = audit_record(rec)
    return {
        "name": rec["name"], "version": rec.get("version"),
        "baseline_pip_licenses_mixed": baseline_pip_licenses_mixed(rec),
        "findings": audit["findings"],
        "declared": audit["declared"],
        "ambiguous_classifiers": audit["ambiguous_classifiers"],
        "file_ids": audit["file_ids"],
        "silent_risk": is_silent_risk(rec, audit),
        "truly_unresolved": is_truly_unresolved(rec, audit),
        "unresolved_reasons": unresolved_reasons(rec, audit),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(prog="lic-triad")
    ap.add_argument("packages", nargs="*", help="PyPI package names (live fetch)")
    ap.add_argument("--file", help="JSONL snapshot of extracted records (offline)")
    ap.add_argument("--json", action="store_true", help="emit JSON")
    ap.add_argument("--legacy-silent-risk", action="store_true",
                    help="exit 1 on preregistered silent-risk instead "
                         "of truly-unresolved")
    args = ap.parse_args(argv)
    records = []
    if args.file:
        with open(args.file) as fh:
            records = [json.loads(line) for line in fh if line.strip()]
    else:
        from .fetch import fetch_package
        for name in args.packages:
            records.append(fetch_package(name))
    if not records:
        ap.error("give package names or --file")
    results = [audit_one(r) for r in records]
    if args.json:
        print(json.dumps(results, indent=2, sort_keys=True))
    else:
        for r in results:
            key = "silent_risk" if args.legacy_silent_risk \
                else "truly_unresolved"
            label = "SILENT-RISK" if args.legacy_silent_risk \
                else "TRULY-UNRESOLVED"
            flag = label if r[key] else "ok"
            print(f"{r['name']}=={r['version']} [{flag}] "
                  f"baseline={'; '.join(r['baseline_pip_licenses_mixed'])} "
                  f"findings={','.join(r['findings']) or 'none'} "
                  f"declared={r['declared']} files={r['file_ids']}")
    key = "silent_risk" if args.legacy_silent_risk else "truly_unresolved"
    return 1 if any(r[key] for r in results) else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.exit(0)
