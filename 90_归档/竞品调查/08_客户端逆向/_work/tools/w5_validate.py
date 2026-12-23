# -*- coding: utf-8 -*-
import json, io, os
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
d = json.load(io.open(os.path.join(WORK, "W5_发布工作台.json"), encoding="utf-8"))
print("answers:", [(a["q"], a["confidence"]) for a in d["answers"]])
print("domains:", len(d["domains"]), "tables:", len(d["tables"]), "ipc:", len(d["ipc_channels"]),
      "risk:", len(d["risk_signals"]), "dead:", len(d["dead_ends"]))
for a in d["answers"]:
    print(a["q"], "evidence:", len(a["evidence"]))
# sanity: main source verify constants
src = io.open(os.path.join(WORK, r"asar_A\out\main\index.js"), encoding="utf-8", errors="replace").read()
for kw in ["17321", "AI_MCP_DEFAULT_PORT", "console.bitbrowser.net", "ros-upload", "edith.xiaohongshu.com"]:
    print(kw, src.count(kw))
