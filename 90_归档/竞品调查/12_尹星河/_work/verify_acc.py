# -*- coding: utf-8 -*-
import json, io, subprocess, os
BASE = "OpeYbYRhIaFGKps7iwmc0ec8nyd"
TABLE = "tblHDjgmE6ZE5U4v"
out = r"D:\RedNoteOps\90_归档\竞品调查\12_尹星河\_work\acc_after.json"
p = subprocess.run(["lark-cli", "base", "+record-list", "--base-token", BASE, "--table-id", TABLE,
                    "--as", "user", "--format", "json", "--limit", "20"],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
io.open(out, "w", encoding="utf-8").write(p.stdout)
d = json.loads(p.stdout)
data = d["data"]
fs = data["fields"]
for r, rid in zip(data["data"], data["record_id_list"]):
    rec = dict(zip(fs, r))
    if rec.get("账号ID") in ("ACC-001", "ACC-007"):
        print(rid, rec["账号ID"], {k: rec.get(k) for k in ("昵称", "粉丝", "已发布", "已建档篇数", "建档赞", "建档藏", "建档评", "藏赞比", "获赞与收藏", "分析档案链接")})
