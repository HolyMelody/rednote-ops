# -*- coding: utf-8 -*-
import json, io, os, sys
OUT = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\tools"
g = sys.argv[1]
limit = int(sys.argv[2]) if len(sys.argv) > 2 else 999
data = json.load(io.open(os.path.join(OUT, f"w5_main_{g}.txt"), encoding="utf-8"))
for e in data[:limit]:
    snip = e["snippet"]
    print(f"[{e['offset']:>7}] {e['func'][:28]:<28} <{e['kw']}> {snip}")
