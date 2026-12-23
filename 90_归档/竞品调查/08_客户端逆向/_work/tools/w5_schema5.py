# -*- coding: utf-8 -*-
import io, os, re
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
MAIN = io.open(os.path.join(WORK, r"asar_A\out\main\index.js"), encoding="utf-8", errors="replace").read()

def full(tbl):
    i = MAIN.find(f"CREATE TABLE IF NOT EXISTS {tbl}")
    if i == -1:
        i = MAIN.find(f"CREATE TABLE {tbl}")
    j = MAIN.find(";", i)
    print("="*90)
    print(tbl)
    print(MAIN[i:j+1].replace("\n", " "))

for t in ["schedule_plans", "publish_targets", "publish_attempts", "manual_reservations", "media_assets", "drafts", "publish_jobs", "platform_overrides"]:
    full(t)
