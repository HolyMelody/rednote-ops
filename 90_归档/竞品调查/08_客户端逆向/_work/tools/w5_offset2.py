# -*- coding: utf-8 -*-
import io, os, re
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
MAIN = io.open(os.path.join(WORK, r"asar_A\out\main\index.js"), encoding="utf-8", errors="replace").read()

for label, off in [("498729", 498729), ("1504182", 1504182), ("1314391", 1314391),
                   ("1047000", 1047000), ("615252", 615252), ("284617", 284617)]:
    print("="*90)
    print(label)
    print(MAIN[max(0, off-180):off+260].replace("\n", " "))

# locate platform_accounts CREATE TABLE
i = MAIN.find("CREATE TABLE IF NOT EXISTS platform_accounts")
print("\nplatform_accounts CREATE at", i)
print(MAIN[i:i+520].replace("\n"," "))
