# -*- coding: utf-8 -*-
import re, io
REN = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A\out\renderer\assets\index-DARTDyhO.js"
src = io.open(REN, encoding="utf-8", errors="replace").read()
for kw in ["隔离异常", "安全配置", "directNavigation", "douyin"]:
    ms = list(re.finditer(re.escape(kw), src))
    print(f"\n=== {kw} ({len(ms)}) ===")
    for m in ms[:6]:
        p = m.start()
        print(f"[{p}] {src[max(0,p-130):p+170].replace(chr(10),' ')}")
