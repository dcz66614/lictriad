"""R1 recheck of every NO_LICENSE_FILE case (59) plus status for all.

For each flagged package: fetch the version-pinned PyPI JSON, locate
the exact wheel recorded in the snapshot, list its zip central
directory by HTTP Range (polite: sequential, 0.15 s spacing, 429
stops), and classify:
  file_too_large  licence-like entry exists but exceeded the 300 kB cap
                  (then re-fetched with a 5 MB cap and fingerprinted)
  no_license_file central directory really has no licence-like entry
  fetch_error     anything else (recorded verbatim, not hidden)
NO_WHEEL packages (16) never entered the 59; they get status no_wheel.
Snapshot is updated in place with license_file_status for all 550,
skipped_large_license_files + recheck provenance for the 59, and any
recovered licence files.  Original wheel_bytes_fetched is untouched;
recheck bytes are recorded separately.
"""
import json
import os
import sys
import time
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from lic_triad.core import audit_record  # noqa: E402
from lic_triad.fetch import (RateLimited, fetch_wheel_entries,  # noqa: E402
                             fetch_wheel_license_files, is_license_like)

ROOT = os.path.join(os.path.dirname(__file__), "..")
UA = "lic-triad/0.1 (P073 research audit; +https://pypi.org)"


def main():
    path = os.path.join(ROOT, "data", "snapshot.jsonl")
    records = [json.loads(l) for l in open(path) if l.strip()]
    flagged = [r for r in records
               if "NO_LICENSE_FILE" in audit_record(r)["findings"]
               and "recheck" not in r]
    print(f"rechecking {len(flagged)} NO_LICENSE_FILE packages")
    for rec in flagged:
        url = f"https://pypi.org/pypi/{rec['project']}/{rec['version']}/json"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                if resp.status == 429:
                    raise RateLimited(url)
                data = json.loads(resp.read())
            wheels = [f for f in data.get("urls", [])
                      if f["packagetype"] == "bdist_wheel"]
            wheel = next((f for f in wheels
                          if f["filename"] == rec["wheel_filename"]), None)
            if wheel is None:
                rec["license_file_status"] = "fetch_error"
                rec["recheck"] = {"date": "2026-12-24",
                                  "error": "recorded wheel not in version urls"}
                print(rec["name"], "fetch_error wheel-not-found")
                continue
            entries, fetched, full = fetch_wheel_entries(
                wheel["url"], wheel["size"])
            like = [e for e in entries if is_license_like(e["name"])]
            skipped = [{"name": e["name"], "uncompressed_bytes": e["uncomp"]}
                       for e in like if e["uncomp"] > 300_000]
            rec["skipped_large_license_files"] = skipped
            recheck = {"date": "2026-12-24", "entries_total": len(entries),
                       "license_like_entries": [
                           {"name": e["name"], "uncompressed_bytes": e["uncomp"]}
                           for e in like],
                       "bytes_fetched": fetched}
            if skipped and len(skipped) == len(like):
                files, fetched2, skipped2 = fetch_wheel_license_files(
                    wheel["url"], wheel["size"], max_bytes=5_000_000)
                recheck["bytes_fetched"] += fetched2
                recheck["recovered_files"] = [f["name"] for f in files]
                recheck["still_skipped_over_5mb"] = skipped2
                if files:
                    rec["license_files"] = files
                    rec["license_file_status"] = "file_too_large_recovered"
                else:
                    rec["license_file_status"] = "file_too_large"
            elif like:
                # licence-like entries under the cap exist now but were
                # not captured originally: fetch and record honestly
                files, fetched2, _ = fetch_wheel_license_files(
                    wheel["url"], wheel["size"], max_bytes=5_000_000)
                recheck["bytes_fetched"] += fetched2
                recheck["recovered_files"] = [f["name"] for f in files]
                if files:
                    rec["license_files"] = files
                    rec["license_file_status"] = "recovered_on_recheck"
                else:
                    rec["license_file_status"] = "fetch_error"
                    recheck["error"] = "entries listed but none fetched"
            else:
                rec["license_file_status"] = "no_license_file"
            rec["recheck"] = recheck
            print(rec["name"], rec["license_file_status"],
                  "like=", [(e["name"], e["uncomp"]) for e in like][:4])
        except RateLimited:
            print("HTTP 429: stopping per protocol")
            break
        except Exception as e:  # recorded, not hidden
            rec["license_file_status"] = "fetch_error"
            rec["recheck"] = {"date": "2026-12-24", "error": str(e)[:300]}
            print(rec["name"], "fetch_error", str(e)[:120])
        time.sleep(0.15)
    for rec in records:
        if "license_file_status" not in rec:
            rec["license_file_status"] = "ok" if rec.get("license_files") \
                else ("no_wheel" if not rec.get("has_wheel")
                      else "no_license_file")
    with open(path, "w") as fh:
        for rec in sorted(records, key=lambda r: r["rank"]):
            fh.write(json.dumps(rec, sort_keys=True) + "\n")
    from collections import Counter
    print(Counter(r["license_file_status"] for r in records))


if __name__ == "__main__":
    main()
