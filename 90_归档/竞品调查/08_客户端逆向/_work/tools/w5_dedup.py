# -*- coding: utf-8 -*-
import io, os, re
BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
MAIN = os.path.join(BASE, "out", "main", "index.js")
src = io.open(MAIN, encoding="utf-8", errors="replace").read()
for name in ["getLockBackoffMs", "getErrorBackoffMs"]:
    m = re.search(re.escape(name) + r"\(\)\s*\{[^}]*\}", src)
    print(name, "=>", m.group(0) if m else "NOT FOUND")

print("\n----- sharp / metadata / exif / prompt -----")
for kw in ["sharp", "metadata(", "exif", "resize", "watermark", "composite", "ensureExif", "prompt", "rewrite", "改写", "去重", "model"]:
    ms = list(re.finditer(re.escape(kw), src))
    print(f"\n=== {kw} ({len(ms)}) ===")
    for m in ms[:5]:
        p = m.start()
        print(f"[{p}] {src[max(0,p-110):p+170].replace(chr(10),' ')}")
