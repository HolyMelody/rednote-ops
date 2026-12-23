# -*- coding: utf-8 -*-
import io, os, re
BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
MAIN = os.path.join(BASE, "out", "main", "index.js")
src = io.open(MAIN, encoding="utf-8", errors="replace").read()
print(src[1306800:1309200])
print("\n----- settings schema -----")
for m in re.finditer(r"SETTINGS_KEYS\$\d\s*=\s*\{[^}]*\}", src):
    print(m.group(0))
for m in re.finditer(r"SYSTEM_SETTING_LIMITS\s*=\s*\{[^}]*\}", src):
    print(m.group(0))
