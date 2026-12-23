# -*- coding: utf-8 -*-
import re, io
BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
src = io.open(BASE + r"\out\main\index.js", encoding="utf-8", errors="replace").read()
for name in ["DEFAULT_LOCK_BACKOFF_MS", "DEFAULT_ERROR_BACKOFF_MS", "BACKOFF"]:
    for m in re.finditer(re.escape(name) + r"[^\n,;]{0,60}", src):
        print(m.group(0))
# device session flow: read 1044394..1046000
print("\n--- AiWorkstationClient start/poll ---")
print(src[1044394:1046000])
