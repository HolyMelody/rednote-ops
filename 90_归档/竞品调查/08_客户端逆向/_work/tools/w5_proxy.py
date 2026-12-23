# -*- coding: utf-8 -*-
import re, io, os
BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
MAIN = os.path.join(BASE, "out", "main", "index.js")
src = io.open(MAIN, encoding="utf-8", errors="replace").read()

for pat in [r"/browser/[A-Za-z0-9_/-]+", r"bitbrowser\.net[^\s\"']*", r"proxy[A-Za-z]*\s*:",
            r"userAgent[^\n,;]{0,60}", r"timezoneId[^\n,;]{0,40}"]:
    ms = list(re.finditer(pat, src))
    print(f"\n=== {pat} ({len(ms)}) ===")
    seen = set()
    for m in ms:
        v = m.group(0)
        if v in seen: continue
        seen.add(v)
        p = m.start()
        print(f"[{p}] {v}  || ctx: {src[max(0,p-90):p+120].replace(chr(10),' ')}")
