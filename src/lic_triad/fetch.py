"""Registry fetching: PyPI JSON + wheel license files via HTTP Range.

Only the zip central directory and the license-file entries are fetched
from a wheel, never the whole wheel (unless the server ignores Range,
in which case we fall back and record the bytes honestly).

R1 fix: licence-like entries larger than the size cap are no longer
silently dropped (which manufactured NO_LICENSE_FILE false positives,
e.g. scipy).  They are returned in ``skipped_large`` and recorded on
the package record, so audit can emit FILE_TOO_LARGE instead.
"""
import hashlib
import io
import json
import struct
import time
import urllib.error
import urllib.request
import zipfile
import zlib

UA = "lic-triad/0.1 (P073 research audit; +https://pypi.org)"
LICENSE_NAME_HINTS = ("license", "licence", "copying", "notice", "authors")
MAX_LICENSE_FILE_BYTES = 300_000


class RateLimited(Exception):
    pass


def _get(url, headers=None, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        if e.code == 429:
            raise RateLimited(url)
        raise


def fetch_pypi_json(name):
    status, headers, body = _get(f"https://pypi.org/pypi/{name}/json")
    return json.loads(body), hashlib.sha256(body).hexdigest(), len(body)


def _range_get(url, start, end):
    """Inclusive range. Returns (bytes, total_size or None, ranged_bool)."""
    status, headers, body = _get(url, {"Range": f"bytes={start}-{end}"})
    if status == 206:
        total = None
        cr = headers.get("Content-Range", "")
        if "/" in cr:
            try:
                total = int(cr.rsplit("/", 1)[1])
            except ValueError:
                pass
        return body, total, True
    return body, len(body), False  # server ignored Range: full body


def is_license_like(name):
    base = name.rsplit("/", 1)[-1].lower()
    return "/licenses/" in name.lower() or \
        any(base.startswith(h) for h in LICENSE_NAME_HINTS)


def _parse_central_directory(cd):
    entries = []
    pos = 0
    while pos + 46 <= len(cd) and cd[pos:pos + 4] == b"PK\x01\x02":
        method = struct.unpack_from("<H", cd, pos + 10)[0]
        comp_size, uncomp = struct.unpack_from("<II", cd, pos + 20)
        nlen, elen, clen = struct.unpack_from("<HHH", cd, pos + 28)
        local_off = struct.unpack_from("<I", cd, pos + 42)[0]
        name = cd[pos + 46:pos + 46 + nlen].decode("utf-8", "replace")
        extra = cd[pos + 46 + nlen:pos + 46 + nlen + elen]
        # ZIP64 extra field (0x0001): values present, in order, only for
        # fields holding the 0xFFFFFFFF sentinel.
        epos = 0
        while epos + 4 <= len(extra):
            tag, esize = struct.unpack_from("<HH", extra, epos)
            body = extra[epos + 4:epos + 4 + esize]
            if tag == 0x0001:
                off = 0
                if uncomp == 0xFFFFFFFF and off + 8 <= len(body):
                    uncomp = struct.unpack_from("<Q", body, off)[0]; off += 8
                if comp_size == 0xFFFFFFFF and off + 8 <= len(body):
                    comp_size = struct.unpack_from("<Q", body, off)[0]; off += 8
                if local_off == 0xFFFFFFFF and off + 8 <= len(body):
                    local_off = struct.unpack_from("<Q", body, off)[0]; off += 8
            epos += 4 + esize
        entries.append({"name": name, "method": method,
                        "comp_size": comp_size, "uncomp": uncomp,
                        "local_off": local_off})
        pos += 46 + nlen + elen + clen
    return entries


def fetch_wheel_entries(url, size):
    """Central-directory listing via Range. Returns
    (entries, bytes_fetched, ranged). entries=[] with ranged=False
    means the server ignored Range and sent the whole body (counted
    in bytes_fetched; caller may parse it as a zip)."""
    fetched = 0
    tail_len = min(size, 65557)
    tail, total, ranged = _range_get(url, size - tail_len, size - 1)
    fetched += len(tail)
    if not ranged:
        return [], fetched, tail
    eocd = tail.rfind(b"PK\x05\x06")
    if eocd < 0:
        return [], fetched, None
    cd_size, cd_offset = struct.unpack_from("<II", tail, eocd + 12)
    if cd_size == 0xFFFFFFFF or cd_offset == 0xFFFFFFFF:
        # ZIP64: locator (PK\x06\x07) sits just before the EOCD and
        # points at the ZIP64 EOCD record (PK\x06\x06).
        loc = tail.rfind(b"PK\x06\x07", 0, eocd)
        if loc < 0:
            return [], fetched, None
        z64_off = struct.unpack_from("<Q", tail, loc + 8)[0]
        rec, _, _ = _range_get(url, z64_off, z64_off + 55)
        fetched += len(rec)
        if len(rec) < 56 or rec[:4] != b"PK\x06\x06":
            return [], fetched, None
        cd_size, cd_offset = struct.unpack_from("<QQ", rec, 40)
    if cd_offset >= size - tail_len:
        start = cd_offset - (size - tail_len)
        cd = tail[start:start + cd_size]
    else:
        # R1 fix: central directory larger than the 64 kB tail (many-
        # file wheels such as scipy/torch) starts before the tail;
        # the old code sliced the tail at a negative offset and parsed
        # zero entries, manufacturing NO_LICENSE_FILE false positives.
        # Fetch the whole central directory by Range instead.
        cd, _, _ = _range_get(url, cd_offset, cd_offset + cd_size - 1)
        fetched += len(cd)
    return _parse_central_directory(cd), fetched, None


def fetch_wheel_license_files(url, size, max_bytes=MAX_LICENSE_FILE_BYTES):
    """Return (files, bytes_fetched, skipped_large).
    files=[{name,text,sha256,bytes}]; skipped_large=[{name,
    uncompressed_bytes}] for licence-like entries over max_bytes --
    recorded, never silently dropped (R1)."""
    entries, fetched, full_body = fetch_wheel_entries(url, size)
    if full_body is not None:
        files, skipped = _extract_from_zipfile(
            zipfile.ZipFile(io.BytesIO(full_body)), max_bytes)
        return files, fetched, skipped
    files, skipped = [], []
    for e in entries:
        if not is_license_like(e["name"]):
            continue
        if e["uncomp"] > max_bytes:
            skipped.append({"name": e["name"],
                            "uncompressed_bytes": e["uncomp"]})
            continue
        head, _, _ = _range_get(url, e["local_off"], e["local_off"] + 29)
        fetched += len(head)
        if len(head) < 30 or head[:4] != b"PK\x03\x04":
            continue
        lnlen, lelen = struct.unpack_from("<HH", head, 26)
        data_start = e["local_off"] + 30 + lnlen + lelen
        if e["comp_size"] == 0:
            raw = b""
        else:
            raw, _, _ = _range_get(url, data_start,
                                   data_start + e["comp_size"] - 1)
            fetched += len(raw)
        try:
            data = zlib.decompress(raw, -15) if e["method"] == 8 else raw
        except zlib.error:
            continue
        files.append({"name": e["name"],
                      "text": data.decode("utf-8", "replace")[:20000],
                      "sha256": hashlib.sha256(data).hexdigest(),
                      "bytes": len(data)})
    return files, fetched, skipped


def _extract_from_zipfile(zf, max_bytes=MAX_LICENSE_FILE_BYTES):
    files, skipped = [], []
    for info in zf.infolist():
        if not is_license_like(info.filename):
            continue
        if info.file_size > max_bytes:
            skipped.append({"name": info.filename,
                            "uncompressed_bytes": info.file_size})
            continue
        data = zf.read(info)
        files.append({"name": info.filename,
                      "text": data.decode("utf-8", "replace")[:20000],
                      "sha256": hashlib.sha256(data).hexdigest(),
                      "bytes": len(data)})
    return files, skipped


def license_file_status(has_wheel, files, skipped_large):
    if not has_wheel:
        return "no_wheel"
    if files:
        return "ok"
    if skipped_large:
        return "file_too_large"
    return "no_license_file"


def fetch_package(name, sleep_s=0.15):
    """One package record (extracted fields + provenance hashes)."""
    data, raw_sha, raw_len = fetch_pypi_json(name)
    info = data["info"]
    wheels = [f for f in data.get("urls", []) if f["packagetype"] == "bdist_wheel"]
    # smallest wheel: license files are identical across platform wheels
    # in the overwhelmingly common case; choice recorded for audit.
    wheel = min(wheels, key=lambda f: f["size"]) if wheels else None
    license_files, wheel_bytes, skipped = [], 0, []
    if wheel:
        license_files, wheel_bytes, skipped = fetch_wheel_license_files(
            wheel["url"], wheel["size"])
    if sleep_s:
        time.sleep(sleep_s)
    return {
        "name": info["name"], "version": info["version"],
        "license": info.get("license"),
        "license_expression": info.get("license_expression"),
        "classifiers": info.get("classifiers") or [],
        "has_wheel": bool(wheel),
        "wheel_filename": wheel["filename"] if wheel else None,
        "wheel_size": wheel["size"] if wheel else None,
        "wheel_sha256": (wheel.get("digests") or {}).get("sha256") if wheel else None,
        "wheel_bytes_fetched": wheel_bytes,
        "license_files": license_files,
        "skipped_large_license_files": skipped,
        "license_file_status": license_file_status(
            bool(wheel), license_files, skipped),
        "pypi_json_sha256": raw_sha, "pypi_json_bytes": raw_len,
    }
