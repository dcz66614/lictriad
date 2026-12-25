"""R2: re-run fixed central-directory fetcher on ALL 534 wheels.

Reviewer R2 blocking item 2: bandwidth (1.20%) and FILE_* findings
mixed the old negative-offset fetcher (475 wheels) with the fixed
recheck (59). This script re-fetches every version-pinned wheel in
the snapshot with the fixed fetcher, 6-way concurrent, 429 stops (progress is checkpointed after each package so a stop
can resume). It updates license_files / skipped_large_license_files
/ license_file_status and records wheel_bytes_fetched_fixed plus
refetch_r2 provenance; the original wheel_bytes_fetched is preserved
as wheel_bytes_fetched_original and wheel_bytes_fetched is then set
to the fixed-fetcher value so analyze.py bandwidth is singlebasis.
PyPI JSON bytes are NOT counted in wheel bandwidth (as before).
"""
import json
import os
import sys
import time
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from lic_triad.fetch import (RateLimited, fetch_wheel_license_files,  # noqa: E402
                             license_file_status)

ROOT = os.path.join(os.path.dirname(__file__), "..")
UA = "lic-triad/0.1 (P073 research audit; +https://pypi.org)"


def save(records, path):
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        for rec in sorted(records, key=lambda r: r["rank"]):
            fh.write(json.dumps(rec, sort_keys=True) + "\n")
    os.replace(tmp, path)


def _one(rec):
    url = f"https://pypi.org/pypi/{rec['project']}/{rec['version']}/json"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        if resp.status == 429:
            raise RateLimited(url)
        data = json.loads(resp.read())
    wheel = next((f for f in data.get("urls", [])
                  if f["filename"] == rec["wheel_filename"]), None)
    if wheel is None:
        return rec, {"date": "2026-12-24",
                     "error": "recorded wheel not in urls"}, None
    assert wheel["size"] == rec["wheel_size"], rec["name"]
    files, fetched, skipped = fetch_wheel_license_files(
        wheel["url"], wheel["size"])
    return rec, {"date": "2026-12-24", "bytes_fetched": fetched,
                 "license_files": [f["name"] for f in files],
                 "skipped_large": skipped}, (files, fetched, skipped)


def main():
    from concurrent.futures import ThreadPoolExecutor, as_completed
    path = os.path.join(ROOT, "data", "snapshot.jsonl")
    records = [json.loads(l) for l in open(path) if l.strip()]
    todo = [r for r in records if r.get("has_wheel")
            and "refetch_r2" not in r]
    print(f"refetching {len(todo)} wheels (fixed fetcher)", flush=True)
    done = 0
    stop = False
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(_one, r): r for r in todo}
        for fut in as_completed(futs):
            rec = futs[fut]
            try:
                rec, meta, payload = fut.result()
            except RateLimited:
                print("HTTP 429: stopping per protocol", flush=True)
                stop = True
                for f in futs:
                    f.cancel()
                break
            except Exception as e:
                rec["refetch_r2"] = {"date": "2026-12-24",
                                     "error": str(e)[:300]}
                print(rec["name"], "ERROR", str(e)[:120], flush=True)
                save(records, path)
                continue
            rec["refetch_r2"] = meta
            if payload is not None:
                files, fetched, skipped = payload
                rec.setdefault("wheel_bytes_fetched_original",
                               rec["wheel_bytes_fetched"])
                rec["wheel_bytes_fetched_fixed"] = fetched
                rec["wheel_bytes_fetched"] = fetched
                rec["license_files"] = files
                rec["skipped_large_license_files"] = skipped
                rec["license_file_status"] = license_file_status(
                    True, files, skipped)
            done += 1
            if done % 50 == 0:
                print(f"...{done}/{len(todo)}", flush=True)
            save(records, path)
    save(records, path)
    if stop:
        return 2
    from collections import Counter
    print("status", Counter(r.get("license_file_status")
                            for r in records))
    print("errors", sum(1 for r in records
                        if r.get("refetch_r2", {}).get("error")))
    print("fixed bytes total", sum(r.get("wheel_bytes_fetched_fixed", 0)
                                   for r in records))
    return 0


if __name__ == "__main__":
    sys.exit(main())
