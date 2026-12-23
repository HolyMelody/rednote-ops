# -*- coding: utf-8 -*-
import re, io, os
BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
MAIN = os.path.join(BASE, "out", "main", "index.js")
src = io.open(MAIN, encoding="utf-8", errors="replace").read()
for kw in ["EventSource", "SSE", "device-sessions", "aiWorkstation", "desktopSessionToken"]:
    ms = list(re.finditer(re.escape(kw), src))
    print(f"\n=== {kw} ({len(ms)}) ===")
    for m in ms[:6]:
        p = m.start()
        print(f"[{p}] {src[max(0,p-100):p+180].replace(chr(10),' ')}")
# backoff defaults
for name in ["DEFAULT_LOCK_BACKOFF_MS", "DEFAULT_ERROR_BACKOFF_MS"]:
    m = re.search(re.escape(name) + r"\s*=\s*\d+", src)
    print(name, "=>", m.group(0) if m else "NF")
