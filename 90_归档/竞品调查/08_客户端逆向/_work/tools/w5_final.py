# -*- coding: utf-8 -*-
import re, io, os
BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
src = io.open(BASE + r"\out\main\index.js", encoding="utf-8", errors="replace").read()

# ws urls
print("ws://:", sorted(set(re.findall(r"wss?://[^\s\"'`]+", src))))
# evidence types
m = re.search(r"CREATE TABLE IF NOT EXISTS publish_evidence \(.*?\)", src, re.S)
print("\n=== publish_evidence ===\n", m.group(0)[:900] if m else "NF")
# wechat official flow
i = src.find("startWechatAuth")
print("\n=== wechat auth ctx ===\n", src[i-200:i+700])
# schedule thresholds
for kw in ["MISSED", "threshold", "THRESHOLD", "missedBy", "AUTO_DISPATCH"]:
    for mm in re.finditer(re.escape(kw), src):
        p = mm.start()
        print(f"[{p}] {src[max(0,p-70):p+110].replace(chr(10),' ')}")
        break
