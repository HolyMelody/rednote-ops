# -*- coding: utf-8 -*-
import re, io, os, json
BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
MAIN = os.path.join(BASE, "out", "main", "index.js")
src = io.open(MAIN, encoding="utf-8", errors="replace").read()

# all /api/... path literals
paths = sorted(set(re.findall(r"\"(/api/[^\"]+)\"", src)))
print("=== /api paths ===")
for p in paths: print(" ", p)

# liuliangfeng contexts
print("\n=== liuliangfeng.com ===")
for m in re.finditer(r"[^\s\"'`]*liuliangfeng\.com[^\s\"'`]*", src):
    p = m.start()
    print(f"[{p}] {m.group(0)} || {src[max(0,p-80):p+100].replace(chr(10),' ')}")

# WebSocket / EventSource
print("\n=== WebSocket / EventSource ===")
for kw in ["new WebSocket", "WebSocket(", "EventSource(", "webSocketDebuggerUrl", "wsEndpoint", "httpEndpoint"]:
    for m in re.finditer(re.escape(kw), src):
        p = m.start()
        print(f"[{p}] <{kw}> {src[max(0,p-90):p+140].replace(chr(10),' ')}")

# license / workstation endpoints
print("\n=== license client ===")
i = src.find("KEY_LICENSE_DEFAULT_BASE_URL")
print(src[i-200:i+1500])
