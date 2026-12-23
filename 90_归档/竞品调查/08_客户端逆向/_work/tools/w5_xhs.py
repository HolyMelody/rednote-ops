# -*- coding: utf-8 -*-
import re, io, os
BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
src = io.open(BASE + r"\out\main\index.js", encoding="utf-8", errors="replace").read()

i = src.find("async detectXhsAccount")
print("=== detectXhsAccount ===")
print(src[i:i+1400])

# XHS selectors block
j = src.find("XHS_SELECTORS")
print("\n=== XHS_SELECTORS ===")
print(src[j:j+1500])

# account profile info extraction: look for stableId / profileUrl expressions near xhs detector
for m in re.finditer(r"stableId", src):
    p = m.start()
    ctx = src[max(0,p-160):p+160]
    if "evaluate" in ctx or "expression" in ctx or "href" in ctx:
        print(f"\n[{p}] {ctx}")
