# -*- coding: utf-8 -*-
import json, io, os
p = r"D:\RedNoteOps\90_归档\竞品调查\12_尹星河\_work\acc_before.json"
d = json.load(io.open(p, encoding="utf-8"))
data = d["data"]
fs = data["fields"]
print("FIELDS:", fs)
for r, rid in zip(data["data"], data["record_id_list"]):
    rec = dict(zip(fs, r))
    if rec.get("账号ID") == "ACC-001":
        print("RID:", rid)
        print(json.dumps(rec, ensure_ascii=False, indent=1))
