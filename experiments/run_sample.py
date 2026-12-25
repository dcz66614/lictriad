"""Fetch the frozen stratified sample -> data/snapshot.jsonl.
6 workers (amended, see SPEC_FREEZE), one retry, 429 stops the run."""
import hashlib
import json
import os
import random
import sys
import time
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from lic_triad.fetch import fetch_package, RateLimited  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
FRAME_URL = "https://hugovk.dev/top-pypi-packages/top-pypi-packages.min.json"
PILOT_SEED = 7301


def pilot_names(rows):
    rng = random.Random(PILOT_SEED)
    names = set()
    for lo, hi in [(0, 100), (100, 1000), (1000, 5000), (5000, 15000)]:
        for i in rng.sample(range(lo, hi), 12):
            names.add(rows[i]["project"])
    return names


def main():
    req = urllib.request.Request(FRAME_URL, headers={"User-Agent": "lic-triad/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        frame_bytes = r.read()
    frame = json.loads(frame_bytes)
    rows = frame["rows"]
    meta = {"frame_url": FRAME_URL, "frame_last_update": frame["last_update"],
            "frame_sha256": hashlib.sha256(frame_bytes).hexdigest(),
            "frame_rows": len(rows), "fetch_date": "2026-12-24"}
    pilot = pilot_names(rows)
    rng = random.Random(20261224)
    strata = [(1, 100, None), (101, 1000, 150), (1001, 5000, 150), (5001, 15000, 150)]
    sample = []
    for lo, hi, n in strata:
        # R1 fix: census stratum (n is None) includes pilot packages
        # (census means census, SPEC_FREEZE); pilot exclusion applies
        # only to random strata.  The old code excluded pilot from the
        # census too, counting 538 instead of 550 in fetch_meta.
        cand = [(i + 1, rows[i]["project"]) for i in range(lo - 1, hi)
                if n is None or rows[i]["project"] not in pilot]
        chosen = cand if n is None else [cand[i] for i in sorted(rng.sample(range(len(cand)), n))]
        for rank, name in chosen:
            sample.append({"rank": rank, "tier": f"{lo}-{hi}", "project": name})
    print(f"sample n={len(sample)} pilot_excluded={len(pilot)}")
    out_path = os.path.join(ROOT, "data", "snapshot.jsonl")
    done = {}
    if os.path.exists(out_path):
        for line in open(out_path):
            if line.strip():
                r = json.loads(line)
                done[r["project"]] = r
    failures = []
    todo = [s for s in sample if s["project"] not in done]
    print(f"todo={len(todo)} already={len(done)}", flush=True)
    from concurrent.futures import ThreadPoolExecutor, as_completed
    def work(item):
        for attempt in (1, 2):
            try:
                rec = fetch_package(item["project"])
                rec.update(item)
                return rec, None
            except RateLimited:
                raise
            except Exception as e:
                if attempt == 2:
                    return None, {"project": item["project"], "error": str(e)[:200]}
                time.sleep(2)
    stopped = False
    with open(out_path, "a") as out, ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(work, s): s for s in todo}
        done_n = 0
        for fut in as_completed(futs):
            try:
                rec, err = fut.result()
            except RateLimited:
                print("HTTP 429: stopping per protocol", flush=True)
                stopped = True
                break
            if err:
                failures.append(err)
                continue
            out.write(json.dumps(rec, sort_keys=True) + "\n")
            out.flush()
            done_n += 1
            if done_n % 50 == 0:
                print(f"{done_n}/{len(todo)}", flush=True)
    if stopped:
        json.dump({"meta": meta, "failures": failures, "stopped_429": True},
                  open(os.path.join(ROOT, "data", "fetch_meta.json"), "w"), indent=2)
        return 2
    json.dump({"meta": meta, "failures": failures, "stopped_429": False,
               "sample_n": len(sample)},
              open(os.path.join(ROOT, "data", "fetch_meta.json"), "w"), indent=2)
    print("failures:", failures)
    return 0


if __name__ == "__main__":
    sys.exit(main())
