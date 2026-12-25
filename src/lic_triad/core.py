"""Core license-consistency logic for lic-triad.

Three declared sources are normalised to SPDX identifier sets:
  (1) PEP 639 License-Expression, (2) legacy free-text License field,
  (3) Trove License classifiers.
A fourth, observed source is the bundled license file text inside the
wheel, fingerprinted by distinctive phrases (with abstention).

Ambiguous classifiers follow PEP 639's appendix: tools MUST NOT
automatically infer a License-Expression from them (e.g. "BSD License",
"Apache Software License", GPL without only/or-later distinction).
"""
import re

# classifier suffix -> (spdx set or None if ambiguous, candidate set)
CLASSIFIER_MAP = {
    "MIT License": ({"MIT"}, None),
    "MIT No Attribution License (MIT-0)": ({"MIT-0"}, None),
    "ISC License (ISCL)": ({"ISC"}, None),
    "BSD 3-Clause": ({"BSD-3-Clause"}, None),
    "BSD 2-Clause": ({"BSD-2-Clause"}, None),
    "Mozilla Public License 2.0 (MPL 2.0)": ({"MPL-2.0"}, None),
    "Python Software Foundation License": ({"PSF-2.0"}, None),
    "The Unlicense (Unlicense)": ({"Unlicense"}, None),
    "zlib/libpng License": ({"Zlib"}, None),
    "Boost Software License 1.0 (BSL-1.0)": ({"BSL-1.0"}, None),
    "Eclipse Public License 2.0 (EPL-2.0)": ({"EPL-2.0"}, None),
    "Eclipse Public License 1.0 (EPL-1.0)": ({"EPL-1.0"}, None),
    "GNU General Public License v3 or later (GPLv3+)": ({"GPL-3.0-or-later"}, None),
    "GNU General Public License v2 or later (GPLv2+)": ({"GPL-2.0-or-later"}, None),
    "GNU Lesser General Public License v3 or later (LGPLv3+)": ({"LGPL-3.0-or-later"}, None),
    "GNU Lesser General Public License v2 or later (LGPLv2+)": ({"LGPL-2.0-or-later"}, None),
    "GNU Affero General Public License v3 or later (AGPLv3+)": ({"AGPL-3.0-or-later"}, None),
    "GNU General Public License v3 (GPLv3)": (None, {"GPL-3.0-only", "GPL-3.0-or-later"}),
    "GNU General Public License v2 (GPLv2)": (None, {"GPL-2.0-only", "GPL-2.0-or-later"}),
    "GNU General Public License (GPL)": (None, {"GPL-1.0-only", "GPL-2.0-only", "GPL-3.0-only",
                                                "GPL-1.0-or-later", "GPL-2.0-or-later", "GPL-3.0-or-later"}),
    "GNU Lesser General Public License v3 (LGPLv3)": (None, {"LGPL-3.0-only", "LGPL-3.0-or-later"}),
    "GNU Lesser General Public License v2 (LGPLv2)": (None, {"LGPL-2.0-only", "LGPL-2.0-or-later"}),
    "GNU Library or Lesser General Public License (LGPL)": (None, {"LGPL-2.0-only", "LGPL-2.1-only",
                                                                    "LGPL-3.0-only", "LGPL-2.0-or-later",
                                                                    "LGPL-2.1-or-later", "LGPL-3.0-or-later"}),
    "GNU Affero General Public License v3": (None, {"AGPL-3.0-only", "AGPL-3.0-or-later"}),
    "BSD License": (None, {"BSD-1-Clause", "BSD-2-Clause", "BSD-3-Clause"}),
    "Apache Software License": (None, {"Apache-1.0", "Apache-1.1", "Apache-2.0"}),
    "Academic Free License (AFL)": (None, {"AFL-1.1", "AFL-1.2", "AFL-2.0", "AFL-2.1", "AFL-3.0"}),
    "Artistic License": (None, {"Artistic-1.0", "Artistic-2.0"}),
    "Apple Public Source License": (None, {"APSL-1.0", "APSL-1.1", "APSL-1.2", "APSL-2.0"}),
    "Mozilla Public License 1.0 (MPL)": ({"MPL-1.0"}, None),
    "Mozilla Public License 1.1 (MPL 1.1)": ({"MPL-1.1"}, None),
    "Public Domain": ({"LicenseRef-Public-Domain"}, None),
    "Other/Proprietary License": ({"LicenseRef-Proprietary"}, None),
    "Freeware": ({"LicenseRef-Proprietary"}, None),
    "Free For Educational Use": ({"LicenseRef-Proprietary"}, None),
    "Free for non-commercial use": ({"LicenseRef-Proprietary"}, None),
    "CC0 1.0 Universal (CC0 1.0) Public Domain Dedication": ({"CC0-1.0"}, None),
    "Creative Commons Attribution 4.0 International (CC BY 4.0)": ({"CC-BY-4.0"}, None),
    "Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)": ({"CC-BY-SA-4.0"}, None),
    "European Union Public Licence 1.2 (EUPL 1.2)": ({"EUPL-1.2"}, None),
    "PostgreSQL License": ({"PostgreSQL"}, None),
    "NCSA Open Source License": ({"NCSA"}, None),
    "Open Software License 3.0 (OSL-3.0)": ({"OSL-3.0"}, None),
    "Common Public License": (None, {"CPL-1.0"}),
    "Common Development and Distribution License 1.0 (CDDL-1.0)": ({"CDDL-1.0"}, None),
    "CeCILL-B Free Software License Agreement (CECILL-B)": ({"CECILL-B"}, None),
    "CeCILL-C Free Software License Agreement (CECILL-C)": ({"CECILL-C"}, None),
    "LaTeX Project Public License v1.3c (LPPL-1.3c)": ({"LPPL-1.3c"}, None),
    "X.Net License": ({"Xnet"}, None),
    "Historical Permission Notice and Disclaimer (HPND)": ({"HPND"}, None),
    "MITRE Collaborative Virtual Workspace License (CVW)": ({"LicenseRef-CVW"}, None),
}

LEGACY_ALIASES = {
    "mit": {"MIT"}, "mit license": {"MIT"}, "the mit license": {"MIT"},
    "apache-2.0": {"Apache-2.0"}, "apache 2.0": {"Apache-2.0"},
    "apache-2": {"Apache-2.0"},  # R1: requests-mock legacy typo for Apache-2.0
    "apache license 2.0": {"Apache-2.0"}, "apache license, version 2.0": {"Apache-2.0"},
    "apache license version 2.0": {"Apache-2.0"}, "apache2": {"Apache-2.0"},
    "bsd-3-clause": {"BSD-3-Clause"}, "bsd 3-clause": {"BSD-3-Clause"},
    "3-clause bsd": {"BSD-3-Clause"}, "bsd-3": {"BSD-3-Clause"},
    "bsd-2-clause": {"BSD-2-Clause"}, "bsd 2-clause": {"BSD-2-Clause"},
    "2-clause bsd": {"BSD-2-Clause"}, "bsd-2": {"BSD-2-Clause"},
    "isc": {"ISC"}, "mpl-2.0": {"MPL-2.0"}, "mpl 2.0": {"MPL-2.0"},
    "psf-2.0": {"PSF-2.0"}, "python software foundation license": {"PSF-2.0"},
    "unlicense": {"Unlicense"}, "the unlicense": {"Unlicense"},
    "zlib": {"Zlib"}, "bsl-1.0": {"BSL-1.0"}, "boost software license 1.0": {"BSL-1.0"},
    "gpl-3.0": None, "gplv3": None, "gpl-2.0": None, "gplv2": None,
    "lgpl-3.0": None, "lgplv3": None, "agpl-3.0": None,
    "bsd": None, "apache": None, "apache license": None, "gpl": None, "lgpl": None,
    "cc0-1.0": {"CC0-1.0"}, "cc0": {"CC0-1.0"},
    "epl-2.0": {"EPL-2.0"}, "epl-1.0": {"EPL-1.0"},
    "gpl-3.0-only": {"GPL-3.0-only"}, "gpl-3.0-or-later": {"GPL-3.0-or-later"},
    "gpl-2.0-only": {"GPL-2.0-only"}, "gpl-2.0-or-later": {"GPL-2.0-or-later"},
    "lgpl-3.0-only": {"LGPL-3.0-only"}, "lgpl-3.0-or-later": {"LGPL-3.0-or-later"},
    "lgpl-2.1-only": {"LGPL-2.1-only"}, "lgpl-2.1-or-later": {"LGPL-2.1-or-later"},
    "agpl-3.0-only": {"AGPL-3.0-only"}, "agpl-3.0-or-later": {"AGPL-3.0-or-later"},
    "mit-0": {"MIT-0"}, "0bsd": {"0BSD"}, "postgresql": {"PostgreSQL"},
    "dual license": None, "new bsd": {"BSD-3-Clause"},
}
AMBIGUOUS_LEGACY = {k for k, v in LEGACY_ALIASES.items() if v is None}

SPDX_TOKEN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.+-]*$")


def parse_expression(expr):
    """Return set of SPDX ids in an expression, or None if unparseable."""
    if not expr:
        return None
    tokens = re.findall(r"\(|\)|[^\s()]+", expr)
    ids = set()
    for tok in tokens:
        if tok in ("(", ")", "AND", "OR", "WITH", "+"):
            continue
        if tok.endswith("+") and SPDX_TOKEN.match(tok[:-1]):
            ids.add(tok[:-1] + "-or-later" if not tok[:-1].endswith("-only") else tok[:-1])
            continue
        if not SPDX_TOKEN.match(tok):
            return None
        ids.add(tok)
    return ids or None


def normalise_legacy(text):
    """-> (status, set) status in {ok, ambiguous, freetext, missing}"""
    if not text or not text.strip():
        return ("missing", set())
    t = " ".join(text.strip().split())
    low = t.lower()
    if low in ("unknown", "none", "n/a"):
        return ("missing", set())
    if low in LEGACY_ALIASES:
        v = LEGACY_ALIASES[low]
        return ("ambiguous", set()) if v is None else ("ok", set(v))
    # SPDX expression in legacy field
    if re.fullmatch(r"[A-Za-z0-9.+\-() ]+(AND|OR)[A-Za-z0-9.+\-() ]+", t) or \
       (SPDX_TOKEN.match(t) and ("-" in t or t.isupper())):
        ids = parse_expression(t)
        if ids and all(any(c.isalpha() for c in i) for i in ids):
            # single bare word like "Proprietary" is not an SPDX id we trust
            if len(ids) == 1 and "-" not in t and t not in ("MIT", "ISC", "Zlib", "Unlicense", "0BSD", "NCSA", "HPND"):
                return ("freetext", set())
            return ("ok", ids)
    return ("freetext", set())


def normalise_classifiers(classifiers):
    """-> (unambiguous set, ambiguous suffix list, unknown suffix list)"""
    unamb, amb, unknown = set(), [], []
    for c in classifiers or []:
        if not c.startswith("License ::"):
            continue
        suffix = c.split("::")[-1].strip()
        if suffix in ("OSI Approved", "DFSG approved"):
            # R1 fix: bare OSI/DFSG approval carries no licence claim at
            # all; it is not an ambiguous licence classifier.
            continue
        if suffix in CLASSIFIER_MAP:
            spdx, cand = CLASSIFIER_MAP[suffix]
            if spdx:
                unamb |= spdx
            else:
                amb.append(suffix)
        else:
            unknown.append(suffix)
    return unamb, amb, unknown


# ---- bundled license-file fingerprinting (distinctive phrases, abstain) ----
def fingerprint_license_text(text):
    """Return set of SPDX ids strongly evidenced by license text."""
    if not text:
        return set()
    t = " ".join(text.lower().split())
    found = set()
    def has(*phrases):
        return all(p in t for p in phrases)
    if has("gnu affero general public license", "version 3"):
        found.add("AGPL-3.0-only")  # only/or-later not distinguished by text alone
    if has("gnu lesser general public license", "version 3"):
        found.add("LGPL-3.0-only")
    if has("gnu lesser general public license", "version 2.1"):
        found.add("LGPL-2.1-only")
    if has("gnu general public license", "version 3") and "affero" not in t and "lesser" not in t:
        found.add("GPL-3.0-only")
    if has("gnu general public license", "version 2") and "lesser" not in t and "library" not in t:
        found.add("GPL-2.0-only")
    if has("apache license", "version 2.0", "www.apache.org/licenses"):
        found.add("Apache-2.0")
    if has("mozilla public license version 2.0"):
        found.add("MPL-2.0")
    if has("eclipse public license - v 2.0") or has("eclipse public license 2.0"):
        found.add("EPL-2.0")
    if has("redistribution and use in source and binary forms"):
        if "neither the name" in t:
            found.add("BSD-3-Clause")
        else:
            found.add("BSD-2-Clause")
    if has("permission is hereby granted, free of charge", "the software is provided \"as is\""):
        # MIT-0 omits the attribution condition; plain MIT keeps it
        if "the above copyright notice and this permission notice shall be included" in t:
            found.add("MIT")
        else:
            found.add("MIT-0")
    if has("permission to use, copy, modify, and/or distribute this software for any purpose"):
        found.add("ISC")
    if has("python software foundation license version 2"):
        found.add("PSF-2.0")
    if has("this is free and unencumbered software released into the public domain"):
        found.add("Unlicense")
    if has("cc0 1.0 universal") or has("creative commons legal code", "cc0"):
        found.add("CC0-1.0")
    if has("boost software license - version 1.0"):
        found.add("BSL-1.0")
    if has("this software is provided 'as-is'", "altered source versions must be plainly marked"):
        found.add("Zlib")
    return found


def _family(spdx_id):
    """Coarse family for only/or-later-insensitive comparison.

    R1 fix (CONFLICT proprietary mapping bug): the generic classifier
    "Other/Proprietary License" maps to LicenseRef-Proprietary, while a
    vendor legacy/expression value such as
    LicenseRef-NVIDIA-Proprietary is the same proprietary family, not a
    disjoint licence.  Any LicenseRef-*Proprietary* identifier therefore
    shares one family.  A proprietary classifier against a named open
    licence (e.g. Apache-2.0) remains a genuine conflict.
    """
    if spdx_id.startswith("LicenseRef-") and "proprietary" in spdx_id.lower():
        return "LicenseRef-Proprietary"
    return re.sub(r"-(only|or-later)$", "", spdx_id)


def audit_record(rec):
    """rec keys: license, license_expression, classifiers, license_files
    (list of {name, text}), has_wheel. Returns findings dict."""
    expr_ids = parse_expression(rec.get("license_expression")) or set()
    legacy_status, legacy_ids = normalise_legacy(rec.get("license"))
    cls_ids, cls_amb, cls_unknown = normalise_classifiers(rec.get("classifiers"))
    file_ids = set()
    for f in rec.get("license_files") or []:
        file_ids |= fingerprint_license_text(f.get("text") or "")
    declared = {"expression": expr_ids, "legacy": legacy_ids, "classifier": cls_ids}
    nonempty = {k: v for k, v in declared.items() if v}
    findings = []
    if not expr_ids and legacy_status == "missing" and not cls_ids and not cls_amb and not cls_unknown:
        findings.append("MISSING_ALL")
    if cls_amb:
        findings.append("AMBIGUOUS_CLASSIFIER")
    if cls_unknown:
        findings.append("UNKNOWN_CLASSIFIER")
    if legacy_status == "freetext":
        findings.append("FREE_TEXT_NON_SPDX")
    if legacy_status == "ambiguous":
        findings.append("AMBIGUOUS_LEGACY")
    n_cls = len([c for c in (rec.get("classifiers") or []) if c.startswith("License ::")])
    if n_cls > 1:
        findings.append("MULTI_CLASSIFIER")
    keys = list(nonempty)
    conflict = False
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            a = {_family(x) for x in nonempty[keys[i]]}
            b = {_family(x) for x in nonempty[keys[j]]}
            if a.isdisjoint(b):
                conflict = True
    if conflict:
        findings.append("CONFLICT")
    declared_union = set().union(*nonempty.values()) if nonempty else set()
    if rec.get("has_wheel"):
        if not (rec.get("license_files")):
            # R1 fix: a licence-like entry skipped only for exceeding the
            # size cap is FILE_TOO_LARGE, never NO_LICENSE_FILE.  The
            # snapshot records this as license_file_status / skipped list
            # after the R1 central-directory recheck of all 59 cases.
            if rec.get("license_file_status") == "file_too_large" or \
                    rec.get("skipped_large_license_files"):
                findings.append("FILE_TOO_LARGE")
            elif rec.get("license_file_status") == "fetch_error":
                findings.append("LICENSE_FILE_FETCH_ERROR")
            else:
                findings.append("NO_LICENSE_FILE")
        elif file_ids and declared_union:
            if {_family(x) for x in file_ids}.isdisjoint({_family(x) for x in declared_union}):
                findings.append("FILE_MISMATCH")
            elif not {_family(x) for x in file_ids} <= {_family(x) for x in declared_union}:
                findings.append("FILE_EXTRA")
        elif rec.get("license_files") and not file_ids:
            findings.append("FILE_UNRECOGNISED")
    return {
        "findings": findings,
        "declared": {k: sorted(v) for k, v in declared.items()},
        "ambiguous_classifiers": cls_amb,
        "unknown_classifiers": cls_unknown,
        "legacy_status": legacy_status,
        "file_ids": sorted(file_ids),
    }


def baseline_pip_licenses_mixed(rec):
    """Faithful reimplementation of pip-licenses 6.0.2 --from=mixed.

    Transcribed branch-for-branch from the real 6.0.2 wheel source
    (piplicenses/core.py: find_license_from_classifier +
    select_license_by_source, re-read 2026-12-24 for R1; fixture table
    in tests/test_baseline_fixtures.py, checked against the real tool):

    * classifier values: every classifier starting with "License",
      suffix after the last " :: ", except bare "OSI Approved"
      ("DFSG approved" is NOT excluded by the real tool);
    * a nonempty License-Expression other than "UNKNOWN" is the sole
      answer (meta and classifier suppressed, GHI-414);
    * otherwise (expression absent, empty, or exactly "UNKNOWN")
      classifier suffixes union the legacy License field, each included
      only when nonempty and not exactly "UNKNOWN";
    * no stripping/normalisation of meta or expression values;
    * empty selection yields ["UNKNOWN"].
    No ambiguity/conflict flag is ever emitted.
    R1 fix: the previous version suppressed the legacy field whenever
    the expression string was "UNKNOWN"; the real tool includes it.
    """
    expr = rec.get("license_expression")
    meta = rec.get("license")
    cls = []
    for c in rec.get("classifiers") or []:
        if c.startswith("License"):
            suffix = c.split(" :: ")[-1]
            if suffix != "OSI Approved":
                cls.append(suffix)
    out = set()
    if expr and expr != "UNKNOWN":
        out.add(expr)
    if not out:
        # expression absent/empty/UNKNOWN: classifier + meta union
        out.update(cls)
        if meta and meta != "UNKNOWN":
            out.add(meta)
    return sorted(out) if out else ["UNKNOWN"]


SILENT_RISK_FINDINGS = {"CONFLICT", "AMBIGUOUS_CLASSIFIER", "AMBIGUOUS_LEGACY",
                        "MULTI_CLASSIFIER", "FREE_TEXT_NON_SPDX", "UNKNOWN_CLASSIFIER"}


def is_silent_risk(rec, audit):
    base = baseline_pip_licenses_mixed(rec)
    return base != ["UNKNOWN"] and bool(SILENT_RISK_FINDINGS & set(audit["findings"]))


# ---- R1: truly-unresolved silent risk (new headline definition) ----
# The preregistered silent-risk definition counted every ambiguous
# classifier even when another declared source already gave the precise
# SPDX answer in the baseline output itself (e.g. legacy "Apache-2.0"
# beside classifier "Apache Software License": baseline prints both, so
# nothing is silent).  R1 therefore reports, as the headline, the
# truly-unresolved rate: baseline non-UNKNOWN and at least one issue
# that no precise declared source resolves.  The preregistered numbers
# are retained transparently as a comparator in summary.json.
#
# Resolution rules (applied uniformly, per package):
# * Ambiguous classifier: resolved iff a precise declared identifier
#   (expression, legacy-SPDX, or unambiguous classifier) lies in the
#   classifier's candidate family set.  A precise identifier outside
#   the candidate set does not resolve it (disagreement remains).
#   Bare OSI/DFSG approval is not a licence claim (see above).
# * Ambiguous legacy value: resolved iff a precise declared identifier
#   lies in its candidate family set.
# * Free-text legacy value: resolved iff a precise declared source
#   exists AND the free text is corroborated as naming that licence,
#   either by the distinctive-phrase fingerprint or by an exact
#   short-name alias below.  Uncorroborated free text beside a precise
#   classifier stays unresolved (contradiction cannot be ruled out);
#   free text with no precise source is unresolved.  A full licence
#   text pasted into the legacy field does not by itself resolve a
#   coarse classifier for machine consumers: the baseline answer is
#   then a text blob, not an SPDX identifier.
# * Multi-classifier: resolved iff a precise expression or legacy-SPDX
#   expression covers every classifier licence family (relation
#   stated); otherwise unresolved.
# * CONFLICT and UNKNOWN_CLASSIFIER: always unresolved.
AMBIGUOUS_LEGACY_CANDIDATES = {
    "bsd": {"BSD-1-Clause", "BSD-2-Clause", "BSD-3-Clause"},
    "apache": {"Apache-1.0", "Apache-1.1", "Apache-2.0"},
    "apache license": {"Apache-1.0", "Apache-1.1", "Apache-2.0"},
    "gpl": {"GPL-1.0-only", "GPL-2.0-only", "GPL-3.0-only",
            "GPL-1.0-or-later", "GPL-2.0-or-later", "GPL-3.0-or-later"},
    "gpl-3.0": {"GPL-3.0-only", "GPL-3.0-or-later"},
    "gplv3": {"GPL-3.0-only", "GPL-3.0-or-later"},
    "gpl-2.0": {"GPL-2.0-only", "GPL-2.0-or-later"},
    "gplv2": {"GPL-2.0-only", "GPL-2.0-or-later"},
    "lgpl": {"LGPL-2.0-only", "LGPL-2.1-only", "LGPL-3.0-only",
             "LGPL-2.0-or-later", "LGPL-2.1-or-later", "LGPL-3.0-or-later"},
    "lgpl-3.0": {"LGPL-3.0-only", "LGPL-3.0-or-later"},
    "lgplv3": {"LGPL-3.0-only", "LGPL-3.0-or-later"},
    "agpl-3.0": {"AGPL-3.0-only", "AGPL-3.0-or-later"},
    "dual license": set(),
}
# exact short free-text names that corroborate a precise declared id
FREETEXT_CORROBORATION = {
    "public domain": {"LicenseRef-Public-Domain"},
    "psf": {"PSF-2.0"},
    "python software foundation license version 2": {"PSF-2.0"},
    "agplv3+": {"AGPL-3.0-or-later"},
    "gnu lgpl v3+": {"LGPL-3.0-or-later"},
    "cc0 1.0 universal": {"CC0-1.0"},
    "license :: osi approved :: mit license": {"MIT"},
}


def _families(ids):
    return {_family(i) for i in ids}


def unresolved_reasons(rec, audit):
    """List of truly-unresolved reasons (empty = resolved / clean)."""
    declared = audit["declared"]
    precise = set(declared["expression"]) | set(declared["legacy"]) | \
        set(declared["classifier"])
    precise_fam = _families(precise)
    reasons = []
    if "CONFLICT" in audit["findings"]:
        reasons.append("CONFLICT")
    if "UNKNOWN_CLASSIFIER" in audit["findings"]:
        reasons.append("UNKNOWN_CLASSIFIER")
    for suffix in audit["ambiguous_classifiers"]:
        cand = (CLASSIFIER_MAP.get(suffix) or (None, set()))[1] or set()
        if not (precise_fam & _families(cand)):
            reasons.append(f"AMBIGUOUS_CLASSIFIER:{suffix}")
    if audit["legacy_status"] == "ambiguous":
        key = " ".join((rec.get("license") or "").strip().lower().split())
        cand = AMBIGUOUS_LEGACY_CANDIDATES.get(key, set())
        if not (precise_fam & _families(cand)):
            reasons.append(f"AMBIGUOUS_LEGACY:{rec.get('license')}")
    if audit["legacy_status"] == "freetext":
        text = rec.get("license") or ""
        key = " ".join(text.strip().lower().split())
        corroborated = set()
        corroborated |= fingerprint_license_text(text)
        corroborated |= FREETEXT_CORROBORATION.get(key, set())
        if not (precise and (precise_fam & _families(corroborated))):
            reasons.append("FREE_TEXT_NON_SPDX")
    if "MULTI_CLASSIFIER" in audit["findings"]:
        # relation stated only if expression/legacy-SPDX covers all
        # classifier families (precise classifier ids + ambiguous
        # candidates that are resolved by that same precise source)
        stated = set(declared["expression"]) | set(declared["legacy"])
        stated_fam = _families(stated)
        cls_fam = _families(declared["classifier"])
        amb_resolved = all(
            stated_fam & _families((CLASSIFIER_MAP.get(s) or (None, set()))[1] or set())
            for s in audit["ambiguous_classifiers"])
        if not (stated and cls_fam <= stated_fam and amb_resolved):
            reasons.append("MULTI_CLASSIFIER")
    return reasons


def is_truly_unresolved(rec, audit):
    base = baseline_pip_licenses_mixed(rec)
    return base != ["UNKNOWN"] and bool(unresolved_reasons(rec, audit))
