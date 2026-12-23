# -*- coding: utf-8 -*-
import re, io, os
BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
REN = os.path.join(BASE, "out", "renderer", "assets", "index-DARTDyhO.js")
src = io.open(REN, encoding="utf-8", errors="replace").read()
for kw in ["采集", "笔记工具", "扩展", "插件", "代理", "指纹", "水印", "改写", "去重", "延时", "随机",
           "滑块", "验证码", "风控", "每日", "每天", "上限", "打字", "cookie", "Cookie", "session", "扩展程序"]:
    ms = list(re.finditer(re.escape(kw), src))
    print(f"{kw}: {len(ms)}")
    for m in ms[:4]:
        p = m.start()
        print("   ", src[max(0,p-70):p+110].replace(chr(10)," "))
# any other host:port / domain strings
hosts = sorted(set(re.findall(r"\b(?:[a-z0-9-]+\.)+(?:com|cn|net|org|xyz|io|dev|ai|app|top)\b", src, re.I)))
print("\nhosts:", hosts)
