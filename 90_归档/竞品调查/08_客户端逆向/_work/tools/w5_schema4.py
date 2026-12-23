# -*- coding: utf-8 -*-
import io, os, re
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
MAIN = io.open(os.path.join(WORK, r"asar_A\out\main\index.js"), encoding="utf-8", errors="replace").read()
i = MAIN.find("CREATE TABLE IF NOT EXISTS schedule_plans")
print(MAIN[i:i+800].replace("\n"," "))
print("\n===== all schedule_plans column refs =====")
for col in ["timezone","lastRunAt","dispatchStartedAt","finishedAt","dispatchAttemptCount","autoDispatchReason","lastErrorCode","lastErrorMessage"]:
    print(col, MAIN.count(col))
# target full create
j = MAIN.find("CREATE TABLE IF NOT EXISTS publish_targets")
print("\n" + MAIN[j:j+900].replace("\n"," "))
# attempts full
k = MAIN.find("CREATE TABLE IF NOT EXISTS publish_attempts")
print("\n" + MAIN[k:k+700].replace("\n"," "))
# reservations full
l = MAIN.find("CREATE TABLE IF NOT EXISTS manual_reservations")
print("\n" + MAIN[l:l+500].replace("\n"," "))
