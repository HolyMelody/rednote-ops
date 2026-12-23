# -*- coding: utf-8 -*-
"""Static string extraction for W5 发布工作台 main/index.js (read-only)."""
import re, json, io, sys, os

BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
MAIN = os.path.join(BASE, "out", "main", "index.js")
RENDERER = os.path.join(BASE, "out", "renderer", "assets", "index-DARTDyhO.js")
OUT = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\tools"

src = io.open(MAIN, encoding="utf-8", errors="replace").read()
print("main length:", len(src))

# 1. URLs and bare domains
url_re = re.compile(r"https?://[^\s\"'`\\)\]}<>]+")
urls = sorted(set(url_re.findall(src)))
dom = {}
for u in urls:
    m = re.match(r"https?://([^/]+)", u)
    if m:
        dom.setdefault(m.group(1).lower(), set()).add(u)

# bare domain-ish tokens
bare = sorted(set(re.findall(r"\b(?:[a-z0-9-]+\.)+(?:com|cn|net|org|xyz|io|dev|ai|app|link|top|cc|shop|club)\b", src, re.I)))

# 2. CREATE TABLE
tables = re.findall(r"CREATE TABLE[^;\"']{0,600}", src, re.I)

# 3. IPC channel strings
chans = sorted(set(re.findall(r"\"([a-z][a-zA-Z0-9]+:[a-zA-Z0-9]+)\"", src)))

# 4. keyword hit locations -> list (context snippet, capped)
KEYWORDS = [
    "safeStorage", "electron-store", "session", "partition", "cookies", "cookie",
    "proxy", "fingerprint", "userAgent", "user-agent", "canvas", "webgl", "timezone",
    "sharp", "metadata", "exif", "watermark",
    "BrowserWindow", "WebView", "webview", "playwright", "puppeteer", "cdp", "CDP",
    "bitbrowser", "BitBrowser", "bsbrowser",
    "retry", "backoff", "delay", "sleep", "setTimeout", "interval", "random",
    "验证码", "滑块", "异常", "风控", "登录失效", "需要验证", "封号",
    "websocket", "WebSocket", "EventSource", "SSE", "baseURL", "baseUrl", "endpoint",
    "createNote", "upload", "sns/web", "api/sns", "creator",
    "model", "prompt", "rewrite", "改写", "去重",
    "license", "redeem", "licenseKey",
]
hits = {}
for kw in KEYWORDS:
    idxs = [m.start() for m in re.finditer(re.escape(kw), src)]
    if idxs:
        hits[kw] = len(idxs)

io.open(os.path.join(OUT, "w5_main_urls.json"), "w", encoding="utf-8").write(
    json.dumps({k: sorted(v) for k, v in dom.items()}, ensure_ascii=False, indent=2))
io.open(os.path.join(OUT, "w5_main_bare_domains.txt"), "w", encoding="utf-8").write("\n".join(bare))
io.open(os.path.join(OUT, "w5_main_tables.txt"), "w", encoding="utf-8").write("\n\n".join(tables))
io.open(os.path.join(OUT, "w5_main_channels.txt"), "w", encoding="utf-8").write("\n".join(chans))
io.open(os.path.join(OUT, "w5_main_keyword_counts.json"), "w", encoding="utf-8").write(
    json.dumps(hits, ensure_ascii=False, indent=2))

print("domains:", len(dom))
for k in sorted(dom):
    print(" ", k)
print("bare:", len(bare))
print("tables:", len(tables))
print("channels:", len(chans))
print("keyword counts:")
for k, v in sorted(hits.items()):
    print(f"  {k}: {v}")
