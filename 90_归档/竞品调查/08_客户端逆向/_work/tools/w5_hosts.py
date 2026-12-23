# -*- coding: utf-8 -*-
import io, os, re, collections
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
for name, rel in [("main", r"asar_A\out\main\index.js"), ("renderer", r"asar_A\out\renderer\assets\index-DARTDyhO.js")]:
    src = io.open(os.path.join(WORK, rel), encoding="utf-8", errors="replace").read()
    hosts = collections.Counter(re.findall(r"https?://([A-Za-z0-9.-]+)", src))
    print(f"\n===== {name} hosts ({len(hosts)}) =====")
    for h, c in hosts.most_common():
        print(f"{c:5d}  {h}")
