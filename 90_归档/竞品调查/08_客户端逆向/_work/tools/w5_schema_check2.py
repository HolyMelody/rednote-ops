# -*- coding: utf-8 -*-
import io, os, re
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
MAIN = io.open(os.path.join(WORK, r"asar_A\out\main\index.js"), encoding="utf-8", errors="replace").read()
for tbl in ["publish_jobs", "drafts", "schedule_plans", "media_assets", "platform_overrides",
            "draft_action_batches", "draft_action_batch_items", "app_settings", "manual_reservations"]:
    m = re.search(r"CREATE TABLE IF NOT EXISTS %s \((.*?)\)\s*;" % tbl, MAIN, re.S)
    print("="*80)
    print(tbl)
    if m:
        cols = re.findall(r"^\s*([A-Za-z_]+)\s+(TEXT|INTEGER|REAL|NUMERIC|BLOB)", m.group(1), re.M)
        print("  " + ", ".join(f"{c} {t}" for c, t in cols))
    else:
        print("  NOT FOUND")
