# -*- coding: utf-8 -*-
import re, io, os
BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
src = io.open(BASE + r"\out\main\index.js", encoding="utf-8", errors="replace").read()

i = src.find('name: "platform_accounts"')
print(src[i-200:i+1800])

# endpointUrl / local mcp port
for kw in ["endpointUrl", "endpointPath", "MCP_ENDPOINT", "localhost", "127.0.0.1", "createAdaptorServer", "serve(", "port:"]:
    ms = list(re.finditer(re.escape(kw), src))
    if ms:
        print(f"\n=== {kw} ({len(ms)}) ===")
        for mm in ms[:5]:
            p = mm.start()
            print("  ", src[max(0,p-80):p+140].replace(chr(10)," "))
