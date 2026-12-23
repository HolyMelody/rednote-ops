# -*- coding: utf-8 -*-
import re, io, os, json
BASE = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\asar_A"
REN = os.path.join(BASE, "out", "renderer", "assets", "index-DARTDyhO.js")
src = io.open(REN, encoding="utf-8", errors="replace").read()
print("renderer length:", len(src))

# domains in renderer
urls = sorted(set(re.findall(r"https?://[^\s\"'`\\)\]}<>]+", src)))
print("\n=== renderer URLs ===")
for u in urls: print(" ", u)

# chinese strings grouped by keyword
cn = sorted(set(re.findall(r"\"([^\"\\]*(?:[\u4e00-\u9fff])[^\"\\]*)\"", src)))
KEYS = ["登录", "账号", "cookie", "Cookie", "令牌", "token", "粘贴", "间隔", "上限", "重试", "延时",
        "随机", "代理", "指纹", "代理", "改写", "去重", "采集", "笔记", "授权", "验证码", "滑块",
        "异常", "风控", "并发", "定时", "草稿", "发布", "封面", "水印", "模型", "AI", "服务器", "域名", "密钥"]
buckets = {k: [] for k in KEYS}
for s in cn:
    for k in KEYS:
        if k in s:
            buckets[k].append(s)
for k, v in buckets.items():
    if v:
        print(f"\n=== {k} ({len(v)}) ===")
        for s in v[:25]: print("  ", s[:120])
io.open(os.path.join(r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work\tools", "w5_renderer_cn.json"),
        "w", encoding="utf-8").write(json.dumps(buckets, ensure_ascii=False, indent=2))
