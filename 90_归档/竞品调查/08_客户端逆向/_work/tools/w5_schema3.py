# -*- coding: utf-8 -*-
import io, os, re
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
MAIN = io.open(os.path.join(WORK, r"asar_A\out\main\index.js"), encoding="utf-8", errors="replace").read()

i = MAIN.find("CREATE TABLE draft_action_batches")
print(MAIN[i-40:i+900].replace("\n"," "))
print("\n" + "="*90)
j = MAIN.find("CREATE TABLE draft_action_batch_items")
print(MAIN[j-40:j+700].replace("\n"," "))

# schedule_plans migrations
print("\n" + "="*90)
for m in re.finditer(r"addColumnIfMissing\(\s*db,\s*\"(schedule_plans|publish_targets|publish_attempts|manual_reservations|media_assets)\"", MAIN):
    print(MAIN[m.start():m.start()+220].replace("\n"," "))
    print("-"*80)

# tagPolicy migration block
k = MAIN.find("publish_target_tag_policy")
print("\ntagPolicy migration:", MAIN[k:k+500].replace("\n"," "))
