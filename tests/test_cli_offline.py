import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from lic_triad.cli import main


def test_cli_offline_snapshot(tmp_path, capsys):
    rows = [
        {"name": "good", "version": "1.0", "license": None,
         "license_expression": "MIT", "classifiers": [], "has_wheel": False,
         "license_files": []},
        {"name": "amb", "version": "2.0", "license": "BSD",
         "license_expression": None,
         "classifiers": ["License :: OSI Approved :: BSD License"],
         "has_wheel": False, "license_files": []},
    ]
    p = tmp_path / "snap.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows))
    assert main(["--file", str(p), "--json"]) == 1
    out = json.loads(capsys.readouterr().out)
    assert out[0]["silent_risk"] is False
    assert out[1]["silent_risk"] is True
    assert "AMBIGUOUS_CLASSIFIER" in out[1]["findings"]


def test_cli_exit_code_truly_unresolved_default(tmp_path, capsys):
    # Coarse classifier resolved by precise legacy SPDX in baseline
    # output: preregistered silent-risk, but NOT truly unresolved.
    rows = [{"name": "resolved", "version": "1.0", "license": "Apache-2.0",
             "license_expression": None,
             "classifiers": ["License :: OSI Approved :: "
                             "Apache Software License"],
             "has_wheel": False, "license_files": []}]
    p = tmp_path / "snap.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows))
    assert main(["--file", str(p), "--json"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out[0]["silent_risk"] is True
    assert out[0]["truly_unresolved"] is False
    assert main(["--file", str(p), "--legacy-silent-risk"]) == 1
    capsys.readouterr()
