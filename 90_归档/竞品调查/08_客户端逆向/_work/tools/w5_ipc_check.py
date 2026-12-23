# -*- coding: utf-8 -*-
import io, os, re, json
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
PRE = io.open(os.path.join(WORK, r"asar_A\out\preload\index.cjs"), encoding="utf-8", errors="replace").read()
d = json.load(io.open(os.path.join(WORK, "W5_发布工作台.json"), encoding="utf-8"))

# channel strings in preload: quoted "namespace:verb"
pre_channels = set(re.findall(r'"([a-zA-Z]+:[a-zA-Z]+)"', PRE))
json_channels = set(d["ipc_channels"])
print("preload channels:", len(pre_channels))
print("json channels:", len(json_channels))
print("in json but not preload:", sorted(json_channels - pre_channels))
print("in preload but not json:", sorted(pre_channels - json_channels))
