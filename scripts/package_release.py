"""Deterministic release zip: sorted entries, fixed timestamp."""
import hashlib
import os
import zipfile

ROOT = os.path.join(os.path.dirname(__file__), "..")
INCLUDE_DIRS = ["src", "tests", "experiments", "research", "paper", "results",
                "data", "scripts", "figures", "handoff", "review"]
INCLUDE_FILES = ["README.md", "SPEC_FREEZE.md", "RESULTS_SUMMARY.md",
                 "pyproject.toml", "LICENSE"]
SKIP = ("__pycache__", ".pyc", ".pytest_cache", ".aux", ".log", ".out",
        ".bbl", ".blg")


def collect():
    paths = []
    for d in INCLUDE_DIRS:
        for base, dirs, files in os.walk(os.path.join(ROOT, d)):
            dirs[:] = [x for x in dirs if x not in SKIP]
            for f in files:
                if any(s in f for s in SKIP):
                    continue
                paths.append(os.path.relpath(os.path.join(base, f), ROOT))
    paths += [f for f in INCLUDE_FILES if os.path.exists(os.path.join(ROOT, f))]
    return sorted(paths)


def build(out):
    paths = collect()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in paths:
            info = zipfile.ZipInfo(p, date_time=(2026, 12, 24, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, open(os.path.join(ROOT, p), "rb").read())
    data = open(out, "rb").read()
    return len(paths), len(data), hashlib.sha256(data).hexdigest()


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "release"), exist_ok=True)
    out = os.path.join(ROOT, "release", "P073_RELEASE.zip")
    n, size, sha = build(out)
    n2, size2, sha2 = build(out + ".tmp")
    assert sha == sha2, "non-deterministic zip"
    os.remove(out + ".tmp")
    with open(os.path.join(ROOT, "release", "RELEASE_INFO.txt"), "w") as fh:
        fh.write(f"entries={n}\nbytes={size}\nsha256={sha}\ndeterministic_two_builds=yes\n")
    print(f"entries={n} bytes={size} sha256={sha}")
