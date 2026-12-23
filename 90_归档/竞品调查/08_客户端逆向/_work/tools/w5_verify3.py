# -*- coding: utf-8 -*-
import io, os, re
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
MAIN = io.open(os.path.join(WORK, r"asar_A\out\main\index.js"), encoding="utf-8", errors="replace").read()

for kw in ["指纹", "model", "extension"]:
    print("="*90)
    print(kw)
    for i in [m.start() for m in re.finditer(re.escape(kw), MAIN)][:10]:
        print("-"*70)
        print(MAIN[max(0,i-90):i+110].replace("\n"," "))
