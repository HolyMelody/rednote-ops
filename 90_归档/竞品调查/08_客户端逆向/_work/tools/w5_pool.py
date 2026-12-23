# -*- coding: utf-8 -*-
import re, io, os
BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
src = io.open(BASE + r"\out\main\index.js", encoding="utf-8", errors="replace").read()
for kw in ["采集", "笔记工具", "扩展", "插件", "extension", "chrome", "shared", "账号池", "accountPool", "syncAccounts", "assets"]:
    ms = list(re.finditer(re.escape(kw), src))
    print(f"{kw}: {len(ms)}")
    for m in ms[:3]:
        p = m.start()
        print("   ", src[max(0,p-80):p+130].replace(chr(10)," "))
