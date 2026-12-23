# -*- coding: utf-8 -*-
"""Merge the extra older QQ-zone pages (pos 980-1254) into _raw_dump.json, then the
existing _collect.py cache-hit path re-normalizes feeds.json and the markdown list."""
import json, os, sys, datetime
sys.stdout.reconfigure(encoding="utf-8")

D = r"D:\RedNoteOps\30_数据\人物素材\QQ空间"
RAW = os.path.join(D, "_raw_dump.json")
OLD = os.path.join(D, "_older_fetch.json")
BAK = os.path.join(D, "_raw_dump.before_older.json")

dump = json.load(open(RAW, encoding="utf-8"))
old = json.load(open(OLD, encoding="utf-8"))
if not os.path.exists(BAK):
    json.dump(dump, open(BAK, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("backup ->", BAK)

have = {m.get("tid") for m in dump["msgs"]}
added, dup = 0, 0
for m in old:
    if not m.get("tid"):
        continue
    if m["tid"] in have:
        dup += 1
        continue
    have.add(m["tid"])
    m.setdefault("commentlist", [])
    dump["msgs"].append(m)
    added += 1

dump["msgs"].sort(key=lambda m: (m.get("created_time") or 0), reverse=True)
dump["total_reported"] = 1254
dump["older_pages_merged"] = {
    "source": "_older_fetch.json",
    "fetched_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
    "pos_range": "980-1254",
    "added": added, "duplicate_skipped": dup,
}
json.dump(dump, open(RAW, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

ts = [m.get("created_time") for m in dump["msgs"] if m.get("created_time")]
conv = lambda t: datetime.datetime.fromtimestamp(int(t), datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d")
print(f"added={added} dup={dup} raw_total={len(dump['msgs'])} span={conv(min(ts))}~{conv(max(ts))}")
