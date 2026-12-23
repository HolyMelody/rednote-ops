# -*- coding: utf-8 -*-
import io, os, re
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
MAIN = io.open(os.path.join(WORK, r"asar_A\out\main\index.js"), encoding="utf-8", errors="replace").read()
REN  = io.open(os.path.join(WORK, r"asar_A\out\renderer\assets\index-DARTDyhO.js"), encoding="utf-8", errors="replace").read()

def cnt(src, kws):
    return {k: src.count(k) for k in kws}

print("=== main: private API paths ===")
for p in ["/api/sns/web", "/web_api/sns", "/api/sns", "edith.xiaohongshu.com", "ros-upload", "xhscdn.com"]:
    print(p, MAIN.count(p))

print("\n=== main: session / cookie ===")
for p in ["session.defaultSession", "session.fromPartition", "partition", "cookies.set", "cookies.get", "safeStorage", "encryptString", "decryptString", "app_settings"]:
    print(p, MAIN.count(p))

print("\n=== renderer: cookie/token paste UI ===")
for p in ["粘贴", "Cookie", "cookie", "Token", "token", "代理", "proxy", "指纹", "时区", "canvas", "WebGL", "水印", "EXIF", "改写", "去重", "每日上限", "随机延时"]:
    print(p, REN.count(p))

print("\n=== main: LLM / model endpoints ===")
for p in ["openai", "anthropic", "deepseek", "ark.cn", "doubao", "chat/completions", "model:", "llm", "改写"]:
    print(p, MAIN.count(p))

print("\n=== main: proxy / fingerprint / UA ===")
for p in ["proxy", "Proxy", "userAgent", "User-Agent", "timezone", "canvas", "webgl", "fingerprint", "指纹", "代理"]:
    print(p, MAIN.count(p))

print("\n=== main: captcha / slider ===")
for p in ["captcha", "slider", "滑块", "geetest", "极验", "verify", "验证码"]:
    print(p, MAIN.count(p))

print("\n=== main: collection / extension / pool ===")
for p in ["采集", "collector", "extension", "插件", "账号池", "accountPool", "syncAccounts", "exportAccounts"]:
    print(p, MAIN.count(p))

# dump context around safeStorage
i = MAIN.find("safeStorage")
print("\n=== safeStorage ctx ===")
print(MAIN[max(0,i-200):i+300].replace("\n"," ")[:500])
