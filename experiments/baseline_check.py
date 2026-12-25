"""Check baseline reimplementation against real pip-licenses output.
Run inside a venv that has pip-licenses installed:
  python experiments/baseline_check.py /tmp/p073venv/bin/pip-licenses
Compares, for every installed distribution, real --from=mixed JSON vs
core.baseline_pip_licenses_mixed applied to the same dist metadata."""
import json
import os
import subprocess
import sys
from importlib import metadata

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from lic_triad.core import baseline_pip_licenses_mixed  # noqa: E402


def main():
    exe = sys.argv[1] if len(sys.argv) > 1 else "pip-licenses"
    real = {r["Name"].lower(): sorted(s.strip() for s in r["License"].split(";"))
            for r in json.loads(subprocess.check_output(
                [exe, "--from=mixed", "--format=json"]))}
    rows, mismatches = [], []
    for dist in metadata.distributions():
        name = dist.metadata["Name"]
        if name.lower() not in real:
            continue
        rec = {"license": dist.metadata.get("License"),
               "license_expression": dist.metadata.get("License-Expression"),
               "classifiers": dist.metadata.get_all("Classifier") or []}
        mine = baseline_pip_licenses_mixed(rec)
        ok = mine == real[name.lower()]
        rows.append({"name": name, "real": real[name.lower()], "mine": mine, "match": ok})
        if not ok:
            mismatches.append(rows[-1])
    out = {"n": len(rows), "matches": sum(r["match"] for r in rows),
           "mismatches": mismatches, "rows": rows}
    path = os.path.join(os.path.dirname(__file__), "..", "results", "baseline_check.json")
    json.dump(out, open(path, "w"), indent=2)
    print(f"baseline check: {out['matches']}/{out['n']} match; mismatches={mismatches}")


if __name__ == "__main__":
    main()
