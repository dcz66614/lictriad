"""Check the fixture table + reimplementation against the REAL
pip-licenses 6.0.2 select_license_by_source / find_license_from_classifier.

Run with a python that has pip-licenses==6.0.2 installed:
  python experiments/baseline_fixture_check.py
Writes results/baseline_fixture_check.json."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tests"))
from lic_triad.core import baseline_pip_licenses_mixed  # noqa: E402
from test_baseline_fixtures import FIXTURES  # noqa: E402

from piplicenses.core import (find_license_from_classifier,  # noqa: E402
                              select_license_by_source)
from piplicenses.cli.pseudo_choices import FromArg  # noqa: E402


def main():
    rows = []
    for expr, meta, cls, expected in FIXTURES:
        real = sorted(select_license_by_source(
            FromArg.MIXED, find_license_from_classifier(cls),
            meta, expr))
        mine = baseline_pip_licenses_mixed(
            {"license_expression": expr, "license": meta, "classifiers": cls})
        rows.append({"expression": expr, "meta": meta, "classifiers": cls,
                     "expected": expected, "real": real, "mine": mine,
                     "match": real == mine == expected})
    out = {"tool": "pip-licenses 6.0.2", "from": "mixed",
           "n": len(rows), "matches": sum(r["match"] for r in rows),
           "rows": rows}
    path = os.path.join(os.path.dirname(__file__), "..",
                        "results", "baseline_fixture_check.json")
    json.dump(out, open(path, "w"), indent=2)
    print(f"fixture check: {out['matches']}/{out['n']} match real tool")
    assert out["matches"] == out["n"]


if __name__ == "__main__":
    main()
