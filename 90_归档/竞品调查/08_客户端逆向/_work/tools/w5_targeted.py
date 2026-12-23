# -*- coding: utf-8 -*-
import re, io, os, json
BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
MAIN = os.path.join(BASE, "out", "main", "index.js")
src = io.open(MAIN, encoding="utf-8", errors="replace").read()

patterns = [
    r"api/sns", r"/publish/publish", r"Runtime\.evaluate", r"Input\.insertText",
    r"DOM\.setFileInputFiles", r"Page\.navigate", r"selector", r"querySelector",
    r"ros-upload", r"edith\.", r"creator\.douyin", r"member\.bilibili",
]
for pat in patterns:
    ms = list(re.finditer(pat, src))
    print(f"\n=== {pat}  ({len(ms)}) ===")
    for m in ms[:10]:
        p = m.start()
        snip = src[max(0,p-140):min(len(src),p+170)].replace("\n"," ")
        print(f"[{p}] {snip}")
