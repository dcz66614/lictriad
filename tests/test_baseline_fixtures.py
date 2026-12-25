"""All-branch fixture table for pip-licenses 6.0.2 --from=mixed.

Expected outputs transcribed from the real 6.0.2 source
(piplicenses/core.py find_license_from_classifier +
select_license_by_source, re-read 2026-12-24) and verified against
the real tool by experiments/baseline_fixture_check.py
(results/baseline_fixture_check.json).  Covers every branch of the
mixed selection: expression present/absent/empty/UNKNOWN, meta
present/absent/empty/UNKNOWN, classifier present/absent, bare
OSI Approved excluded, DFSG approved not excluded, deduplication,
and no stripping of values.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from lic_triad.core import baseline_pip_licenses_mixed  # noqa: E402

MIT_CLS = ["License :: OSI Approved :: MIT License"]
APACHE_CLS = ["License :: OSI Approved :: Apache Software License"]

# (license_expression, license, classifiers, expected)
FIXTURES = [
    # expression present: sole answer, meta+classifier suppressed
    ("MIT", "Apache-2.0", APACHE_CLS, ["MIT"]),
    ("MIT", None, [], ["MIT"]),
    ("Apache-2.0 OR MIT", "BSD", MIT_CLS, ["Apache-2.0 OR MIT"]),
    # expression absent: classifier union meta
    (None, "Apache-2.0", APACHE_CLS, ["Apache Software License", "Apache-2.0"]),
    (None, "MIT", MIT_CLS, ["MIT", "MIT License"]),
    (None, None, MIT_CLS, ["MIT License"]),
    (None, "MIT", [], ["MIT"]),
    (None, None, [], ["UNKNOWN"]),
    # expression empty string behaves as absent
    ("", "MIT", MIT_CLS, ["MIT", "MIT License"]),
    ("", None, [], ["UNKNOWN"]),
    # expression exactly UNKNOWN behaves as absent (R1 bug fix:
    # previous reimplementation suppressed meta here)
    ("UNKNOWN", "MIT", MIT_CLS, ["MIT", "MIT License"]),
    ("UNKNOWN", "MIT", [], ["MIT"]),
    ("UNKNOWN", None, MIT_CLS, ["MIT License"]),
    ("UNKNOWN", None, [], ["UNKNOWN"]),
    # meta UNKNOWN / empty excluded, classifier still used
    (None, "UNKNOWN", MIT_CLS, ["MIT License"]),
    (None, "UNKNOWN", [], ["UNKNOWN"]),
    (None, "", MIT_CLS, ["MIT License"]),
    (None, "", [], ["UNKNOWN"]),
    # bare OSI Approved excluded by find_license_from_classifier
    (None, None, ["License :: OSI Approved"], ["UNKNOWN"]),
    (None, "Apache-2.0", ["License :: OSI Approved"], ["Apache-2.0"]),
    # DFSG approved is NOT excluded by the real tool
    (None, None, ["License :: DFSG approved"], ["DFSG approved"]),
    # non-license classifiers ignored; duplicates deduplicated
    (None, None, ["Programming Language :: Python"] + MIT_CLS + MIT_CLS,
     ["MIT License"]),
    # classifier without " :: " separator: suffix is the whole string
    (None, None, ["License"], ["License"]),
    # values are not stripped by the real tool
    (None, " MIT ", [], [" MIT "]),
    (" MIT ", "Apache-2.0", APACHE_CLS, [" MIT "]),
    # multi-classifier union, sorted output
    (None, None, MIT_CLS + APACHE_CLS,
     ["Apache Software License", "MIT License"]),
]


def test_mixed_fixtures():
    for expr, meta, cls, expected in FIXTURES:
        rec = {"license_expression": expr, "license": meta,
               "classifiers": cls}
        got = baseline_pip_licenses_mixed(rec)
        assert got == expected, (expr, meta, cls, got, expected)
