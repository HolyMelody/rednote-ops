# -*- coding: utf-8 -*-
"""Dump context snippets around keywords in main/index.js, read-only."""
import re, io, os, json

BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
MAIN = os.path.join(BASE, "out", "main", "index.js")
OUT = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\tools"
src = io.open(MAIN, encoding="utf-8", errors="replace").read()

GROUPS = {
 "login": ["startLoginBinding", "openLoginPage", "platformAccountDetect", "cookies", "safeStorage",
           "session.defaultSession", "session.fromPartition", "partition", "loginBinding", "relogin"],
 "publish": ["127.0.0.1:54345", "api/sns", "ros-upload", "edith.xiaohongshu", "creator.xiaohongshu",
             "creator.douyin.com", "cdp", "openProfile", "inspectProfile", "upload", "createNote"],
 "isolation": ["proxy", "fingerprint", "userAgent", "user-agent", "timezone", "canvas", "webgl", "bitbrowser_profiles"],
 "ratelimit": ["retry", "backoff", "sleep", "delay", "random", "验证码", "滑块", "异常", "风控", "登录失效", "interval"],
 "dedup": ["sharp", "metadata", "exif", "prompt", "model", "改写", "去重", "watermark", "resize"],
 "backend": ["ai.liuliangfeng.com", "key.liuliangfeng.com", "WebSocket", "EventSource", "baseUrl", "endpoint",
             "deviceSession", "workstation", "license", "redeem", "bitbrowser.net"],
}

def nearest_func(pos):
    # search backwards for function name / const name
    window = src[max(0, pos-600):pos]
    m = re.findall(r"(?:function\s+([A-Za-z0-9_$]+)|(?:const|let|var)\s+([A-Za-z0-9_$]+)\s*=)", window)
    names = [a or b for a, b in m]
    return names[-1] if names else "?"

for g, kws in GROUPS.items():
    entries = []
    seen = set()
    for kw in kws:
        for m in re.finditer(re.escape(kw), src):
            p = m.start()
            a, b = max(0, p-180), min(len(src), p+220)
            snip = src[a:b].replace("\n", " ")
            key = snip[:80]
            if key in seen:
                continue
            seen.add(key)
            entries.append({"kw": kw, "offset": p, "func": nearest_func(p), "snippet": snip})
    entries.sort(key=lambda e: e["offset"])
    io.open(os.path.join(OUT, f"w5_main_{g}.txt"), "w", encoding="utf-8").write(
        json.dumps(entries, ensure_ascii=False, indent=2))
    print(g, len(entries))
