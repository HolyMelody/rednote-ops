# -*- coding: utf-8 -*-
import re, io, os
BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
src = io.open(BASE + r"\out\main\index.js", encoding="utf-8", errors="replace").read()
for kw in ["electron-store", "userData", "app.getPath", "databasePath", ".sqlite", ".db\"", "settings.json", "config.json", "safeStorage", "plaintext", "fallback_plaintext"]:
    ms = list(re.finditer(re.escape(kw), src))
    print(f"\n=== {kw} ({len(ms)}) ===")
    for m in ms[:5]:
        p = m.start()
        print(f"[{p}] {src[max(0,p-100):p+170].replace(chr(10),' ')}")
