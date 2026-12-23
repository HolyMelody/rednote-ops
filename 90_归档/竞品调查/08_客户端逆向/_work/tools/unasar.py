# -*- coding: utf-8 -*-
"""Minimal ASAR extractor (read-only, no execution).

Handles the classic layout [u32=4][u32 headerSize][u32 jsonLen][json ... pad][files...]
and the variant where jsonLen sits at offset 12. Validates the data base before writing.

Usage: python unasar.py <app.asar> <outdir>
"""
import json
import os
import struct
import sys


def load_header(data):
    json_len = struct.unpack("<I", data[12:16])[0]
    if not (0 < json_len < len(data)):
        raise SystemExit("bad json length")
    header = json.loads(data[16:16 + json_len].decode("utf-8", "replace"))
    header_size = struct.unpack("<I", data[4:8])[0]
    return header, json_len, header_size


def iter_entries(node, path=""):
    for name, v in (node.get("files") or {}).items():
        np = path + "/" + name if path else name
        if "files" in v:
            yield from iter_entries(v, np)
        else:
            yield np, v


def main():
    src, outdir = sys.argv[1], sys.argv[2]
    with open(src, "rb") as f:
        data = f.read()
    header, json_len, header_size = load_header(data)
    entries = list(iter_entries(header))
    max_end = max((int(v.get("offset", 0)) + int(v.get("size", 0))) for _, v in entries if not v.get("unpacked"))
    candidates = [8 + header_size, 12 + header_size, 16 + header_size,
                  8 + json_len, 12 + json_len, 16 + json_len]
    base = None
    for c in candidates:
        if 0 < c <= len(data) and max_end <= len(data) - c:
            base = c
            break
    if base is None:
        raise SystemExit("cannot determine data base; candidates=%s max_end=%s len=%s" % (candidates, max_end, len(data)))
    written = 0
    skipped = 0
    for rel, v in entries:
        if v.get("unpacked"):
            skipped += 1
            continue
        off = int(v.get("offset", 0))
        size = int(v.get("size", 0))
        dest = os.path.join(outdir, *rel.split("/"))
        os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
        with open(dest, "wb") as g:
            g.write(data[base + off: base + off + size])
        written += 1
    print(json.dumps({"files": written, "unpacked_skipped": skipped, "base": base,
                      "header_entries": len(entries), "outdir": outdir}, ensure_ascii=False))


if __name__ == "__main__":
    main()
