# -*- coding: utf-8 -*-
import io, os
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
MAIN = io.open(os.path.join(WORK, r"asar_A\out\main\index.js"), encoding="utf-8", errors="replace").read()
for t in ["app_metadata", "app_settings", "schema_migrations", "profile_execution_locks", "publish_evidence"]:
    i = MAIN.find(t)
    while i != -1 and "CREATE" not in MAIN[max(0,i-60):i]:
        i = MAIN.find(t, i+1)
    j = MAIN.find(";", i)
    print("="*80)
    print(MAIN[max(0,i-30):j+1].replace("\n"," "))
