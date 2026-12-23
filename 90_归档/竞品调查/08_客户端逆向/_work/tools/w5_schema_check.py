# -*- coding: utf-8 -*-
import io, os, re, json
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
MAIN = io.open(os.path.join(WORK, r"asar_A\out\main\index.js"), encoding="utf-8", errors="replace").read()

for tbl in ["platform_accounts", "bitbrowser_profiles", "operation_identities", "publish_targets", "publish_attempts", "publish_evidence"]:
    m = re.search(r"CREATE TABLE IF NOT EXISTS %s \((.*?)\)\s*;" % tbl, MAIN, re.S)
    print("="*90)
    print(tbl)
    if m:
        cols = re.findall(r"^\s*([A-Za-z_]+)\s+(TEXT|INTEGER|REAL|NUMERIC|BLOB)", m.group(1), re.M)
        for c, t in cols:
            print(f"  {c} {t}")
    else:
        print("  NOT FOUND in single CREATE (may be addColumn migrations)")

# JSON stored columns
d = json.load(io.open(os.path.join(WORK, "W5_发布工作台.json"), encoding="utf-8"))
print("\n##### JSON columns vs source #####")
for t in d["tables"]:
    if t["name"] in ("platform_accounts", "bitbrowser_profiles"):
        print(t["name"], "->", t["columns"])
