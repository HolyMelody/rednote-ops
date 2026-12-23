# -*- coding: utf-8 -*-
import re, io, os
BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
src = io.open(BASE + r"\out\main\index.js", encoding="utf-8", errors="replace").read()
# evidence type check
for m in re.finditer(r"publish_evidence[^\n]*\n(?:.*\n){0,12}", src):
    if "CHECK" in m.group(0):
        print(m.group(0)[:1200]); print("---")
# evidence type literals in code
types = sorted(set(re.findall(r"type:\s*\"([a-z_]+)\"", src)))
print("type literals:", types)
# evidence add calls with type
for m in re.finditer(r"evidence(?:Service|Repository)?\.?(?:add|create|record)[A-Za-z]*\(\{[^}]{0,200}", src):
    print(" ", m.group(0)[:220].replace(chr(10)," "))
