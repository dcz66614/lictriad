"""R1 regression tests: proprietary conflict, bare OSI, truly-
unresolved resolution rules, FILE_TOO_LARGE classification, and
central-directory parsing (incl. ZIP64 extra fields)."""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from lic_triad.core import (audit_record, is_silent_risk,  # noqa: E402
                            is_truly_unresolved, unresolved_reasons)
from lic_triad.fetch import _parse_central_directory, license_file_status  # noqa: E402

MIT_TEXT = ("MIT License\nPermission is hereby granted, free of charge, "
            "to any person. The above copyright notice and this "
            "permission notice shall be included in all copies. "
            "THE SOFTWARE IS PROVIDED \"AS IS\".")


def rec(**kw):
    base = {"name": "x", "version": "1.0", "license": None,
            "license_expression": None, "classifiers": [],
            "has_wheel": True,
            "license_files": [{"name": "LICENSE", "text": MIT_TEXT}]}
    base.update(kw)
    return base


def test_proprietary_family_not_conflict():
    r = rec(license="LicenseRef-NVIDIA-Proprietary",
            classifiers=["License :: Other/Proprietary License"],
            license_files=[])
    assert "CONFLICT" not in audit_record(r)["findings"]


def test_proprietary_vs_open_is_conflict():
    r = rec(license="Apache 2.0",
            classifiers=["License :: Other/Proprietary License"])
    a = audit_record(r)
    assert "CONFLICT" in a["findings"]
    assert is_truly_unresolved(r, a)


def test_bare_osi_not_ambiguous():
    r = rec(license="Apache-2.0", classifiers=["License :: OSI Approved"])
    a = audit_record(r)
    assert "AMBIGUOUS_CLASSIFIER" not in a["findings"]
    assert not is_silent_risk(r, a)


def test_legacy_spdx_resolves_coarse_classifier():
    # requests pattern: baseline prints both, nothing silent
    r = rec(license="Apache-2.0",
            classifiers=["License :: OSI Approved :: Apache Software License"])
    a = audit_record(r)
    assert "AMBIGUOUS_CLASSIFIER" in a["findings"]  # preregistered flag
    assert is_silent_risk(r, a)                     # preregistered metric
    assert not is_truly_unresolved(r, a)            # R1 headline excludes


def test_expression_resolves_coarse_classifier():
    r = rec(license_expression="BSD-3-Clause",
            classifiers=["License :: OSI Approved :: BSD License"])
    assert not is_truly_unresolved(r, audit_record(r))


def test_coarse_classifier_alone_unresolved():
    r = rec(classifiers=["License :: OSI Approved :: BSD License"])
    a = audit_record(r)
    assert is_truly_unresolved(r, a)
    assert unresolved_reasons(r, a) == ["AMBIGUOUS_CLASSIFIER:BSD License"]


def test_precise_outside_candidate_set_unresolved():
    # rfc3987-syntax pattern: MIT expression vs Apache classifier
    r = rec(license_expression="MIT",
            classifiers=["License :: OSI Approved :: Apache Software License"])
    assert is_truly_unresolved(r, audit_record(r))


def test_ambiguous_legacy_unresolved_and_resolved():
    r = rec(license="BSD")
    assert is_truly_unresolved(r, audit_record(r))
    r2 = rec(license="BSD",
             classifiers=["License :: OSI Approved :: BSD 3-Clause"])
    assert not is_truly_unresolved(r2, audit_record(r2))


def test_freetext_corroborated_by_classifier_resolved():
    r = rec(license=MIT_TEXT,
            classifiers=["License :: OSI Approved :: MIT License"])
    assert not is_truly_unresolved(r, audit_record(r))


def test_freetext_uncorroborated_unresolved():
    r = rec(license="Teradata License Agreement",
            classifiers=["License :: Other/Proprietary License"])
    assert is_truly_unresolved(r, audit_record(r))
    r2 = rec(license="Business Source License 1.1 (See LICENSE.txt)")
    assert is_truly_unresolved(r2, audit_record(r2))


def test_multi_classifier_relation_stated_resolved():
    r = rec(license="MIT OR Apache-2.0",
            classifiers=["License :: OSI Approved :: MIT License",
                         "License :: OSI Approved :: Apache Software License"])
    assert not is_truly_unresolved(r, audit_record(r))


def test_file_too_large_not_no_license_file():
    r = rec(license_expression="MIT", license_files=[],
            license_file_status="file_too_large",
            skipped_large_license_files=[
                {"name": "x.dist-info/licenses/LICENSE",
                 "uncompressed_bytes": 900_000}])
    a = audit_record(r)
    assert "FILE_TOO_LARGE" in a["findings"]
    assert "NO_LICENSE_FILE" not in a["findings"]
    assert license_file_status(True, [], [{"name": "L"}]) == "file_too_large"
    assert license_file_status(True, [], []) == "no_license_file"
    assert license_file_status(False, [], []) == "no_wheel"
    assert license_file_status(True, [{"name": "L"}], []) == "ok"


def _cd_entry(name, comp, uncomp, local_off, extra=b""):
    n = name.encode()
    return (struct.pack("<IHHHHHHIIIHHHHHII", 0x02014b50, 20, 20, 0, 8,
                        0, 0, 0, comp, uncomp, len(n), len(extra), 0, 0, 0,
                        0, local_off) + n + extra)


def test_parse_central_directory():
    cd = _cd_entry("a/LICENSE", 10, 20, 0) + _cd_entry("b.py", 5, 5, 100)
    entries = _parse_central_directory(cd)
    assert [e["name"] for e in entries] == ["a/LICENSE", "b.py"]
    assert entries[0]["uncomp"] == 20


def test_parse_central_directory_zip64_extra():
    extra = struct.pack("<HHQQQ", 0x0001, 24, 5_000_000, 4_000_000, 12345)
    cd = _cd_entry("big/LICENSE", 0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF, extra)
    (e,) = _parse_central_directory(cd)
    assert e["uncomp"] == 5_000_000
    assert e["comp_size"] == 4_000_000
    assert e["local_off"] == 12345
