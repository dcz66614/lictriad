import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from lic_triad.core import (audit_record, baseline_pip_licenses_mixed,
                            fingerprint_license_text, is_silent_risk,
                            normalise_legacy, parse_expression)

MIT_TEXT = ("MIT License\nCopyright (c) 2020 X\nPermission is hereby granted, "
            "free of charge, to any person obtaining a copy of this software. "
            "The above copyright notice and this permission notice shall be "
            "included in all copies. THE SOFTWARE IS PROVIDED \"AS IS\".")
BSD3_TEXT = ("Redistribution and use in source and binary forms, with or "
             "without modification, are permitted provided that the following "
             "conditions are met: Neither the name of the copyright holder "
             "nor the names of its contributors may be used to endorse.")
APACHE_TEXT = ("Apache License\nVersion 2.0, January 2004\n"
               "http://www.apache.org/licenses/")


def rec(**kw):
    base = {"name": "x", "version": "1.0", "license": None,
            "license_expression": None, "classifiers": [],
            "has_wheel": True, "license_files": [{"name": "LICENSE", "text": MIT_TEXT}]}
    base.update(kw)
    return base


def test_expression_parse():
    assert parse_expression("Apache-2.0 OR BSD-2-Clause") == {"Apache-2.0", "BSD-2-Clause"}
    assert parse_expression("GPL-2.0+") == {"GPL-2.0-or-later"}
    assert parse_expression("") is None


def test_legacy_normalisation():
    assert normalise_legacy("MIT License") == ("ok", {"MIT"})
    assert normalise_legacy("BSD")[0] == "ambiguous"
    assert normalise_legacy("See LICENSE file for details")[0] == "freetext"
    assert normalise_legacy(None)[0] == "missing"
    assert normalise_legacy("Apache-2.0") == ("ok", {"Apache-2.0"})


def test_ambiguous_classifier_silent_risk():
    r = rec(license="Apache-2.0",
            classifiers=["License :: OSI Approved :: Apache Software License"],
            license_files=[{"name": "LICENSE", "text": APACHE_TEXT}])
    a = audit_record(r)
    assert "AMBIGUOUS_CLASSIFIER" in a["findings"]
    assert baseline_pip_licenses_mixed(r) == ["Apache Software License", "Apache-2.0"]
    assert is_silent_risk(r, a)


def test_expression_suppresses_baseline():
    r = rec(license_expression="MIT",
            classifiers=["License :: OSI Approved :: BSD License"])
    assert baseline_pip_licenses_mixed(r) == ["MIT"]
    # classifier still ambiguous: silent risk even though baseline hides it
    assert is_silent_risk(r, audit_record(r))


def test_conflict():
    r = rec(license="MIT", classifiers=["License :: OSI Approved :: BSD 3-Clause"]
            if False else ["License :: OSI Approved :: Mozilla Public License 2.0 (MPL 2.0)"])
    assert "CONFLICT" in audit_record(r)["findings"]


def test_missing_all_baseline_unknown_not_silent():
    r = rec()
    a = audit_record(r)
    assert "MISSING_ALL" in a["findings"]
    assert baseline_pip_licenses_mixed(r) == ["UNKNOWN"]
    assert not is_silent_risk(r, a)


def test_no_license_file_and_file_mismatch():
    assert "NO_LICENSE_FILE" in audit_record(rec(license_expression="MIT", license_files=[]))["findings"]
    r = rec(license_expression="Apache-2.0")
    assert "FILE_MISMATCH" in audit_record(r)["findings"]


def test_fingerprints():
    assert fingerprint_license_text(MIT_TEXT) == {"MIT"}
    assert fingerprint_license_text(BSD3_TEXT) == {"BSD-3-Clause"}
    assert fingerprint_license_text(APACHE_TEXT) == {"Apache-2.0"}
    assert fingerprint_license_text("some custom terms, all rights reserved") == set()


def test_consistent_package_clean():
    r = rec(license_expression="MIT")
    a = audit_record(r)
    assert a["findings"] == []
    assert not is_silent_risk(r, a)
