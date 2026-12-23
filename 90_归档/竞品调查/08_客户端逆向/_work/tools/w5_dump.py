# -*- coding: utf-8 -*-
import io, os
BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
MAIN = os.path.join(BASE, "out", "main", "index.js")
src = io.open(MAIN, encoding="utf-8", errors="replace").read()
for off, length, tag in [
    (276143, 5200, "BitBrowserService"),
    (616000, 4200, "CDP transport"),
    (1047000, 3600, "baseUrl client"),
]:
    print(f"\n========== {tag} @{off} ==========")
    print(src[off:off+length])
