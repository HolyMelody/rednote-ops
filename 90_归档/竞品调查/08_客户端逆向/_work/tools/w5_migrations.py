# -*- coding: utf-8 -*-
import io, os, re
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
MAIN = io.open(os.path.join(WORK, r"asar_A\out\main\index.js"), encoding="utf-8", errors="replace").read()

# all addColumnIfMissing calls
for m in re.finditer(r"addColumnIfMissing\(\s*db,\s*\"([a-z_]+)\",\s*\"([a-zA-Z_]+)\",\s*`([^`]+)`", MAIN):
    print(f"{m.group(1):28s} {m.group(2):32s} {m.group(3).strip()[:60]}")

# find batch tables by name
for kw in ["draft_action_batches", "draft_action_batch_items", "batch_action"]:
    print("\n", kw, MAIN.count(kw))
    i = MAIN.find(kw)
    while i != -1 and i < len(MAIN):
        print("  @", i, MAIN[max(0,i-80):i+120].replace("\n"," ")[:200])
        i = MAIN.find(kw, i+1)
