# -*- coding: utf-8 -*-
import re, io, os
BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
src = io.open(BASE + r"\out\main\index.js", encoding="utf-8", errors="replace").read()

# platform_accounts full schema
m = re.search(r"CREATE TABLE IF NOT EXISTS platform_accounts \(.*?\)", src, re.S)
print("=== platform_accounts ===")
print(m.group(0)[:1600] if m else "NF")

# operation_identities schema
m2 = re.search(r"CREATE TABLE IF NOT EXISTS operation_identities \(.*?\)", src, re.S)
print("\n=== operation_identities ===")
print(m2.group(0)[:1200] if m2 else "NF")

# local http port / hono listen
for kw in ["listen", "PORT", "127.0.0.1:", "localhost:", "MCP_SERVER", "mcp endpoint", "stdout"]:
    ms = list(re.finditer(re.escape(kw), src))
    if ms:
        print(f"\n=== {kw} ({len(ms)}) ===")
        for mm in ms[:4]:
            p = mm.start()
            print("  ", src[max(0,p-90):p+150].replace(chr(10)," "))

# 隔离异常 context
p = src.find("隔离异常")
print("\n=== 隔离异常 ===")
print(src[max(0,p-300):p+300])
