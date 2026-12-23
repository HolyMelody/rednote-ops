# -*- coding: utf-8 -*-
import json, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
at = open(os.path.join(root, "02_竞品仓库资产", "提示词与工作流资产表.md"), encoding="utf-8").read()
detail = at.split("## 二、资产明细")[1].split("## 三、")[0]
rows = [l for l in detail.splitlines() if l.startswith("| `")]
r = json.load(open(os.path.join(root, "02_竞品仓库资产", "repo_assets.json"), encoding="utf-8"))
print("md detail rows:", len(rows), "| json assets:", sum(len(x["assets"]) for x in r["repos"]))
# overview asset_count consistency
import re
ov = at.split("## 一、仓库总览")[1].split("## 二、")[0]
for line in ov.splitlines():
    if line.startswith("| `"):
        parts = [p.strip() for p in line.split("|")]
        repo, head, auth, cnt, dist = parts[1].strip("`"), parts[2], parts[3], parts[4], parts[5]
        j = next(x for x in r["repos"] if x["repo"] == repo)
        if int(cnt) != j["asset_count"]:
            print("MISMATCH", repo, cnt, j["asset_count"])
print("overview checked")
