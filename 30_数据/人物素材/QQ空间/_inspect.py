# -*- coding: utf-8 -*-
import re, json, time
from urllib.request import Request, urlopen

COOKIE_FILE = r"C:\Users\xyh\.rn-ops\cookies\qzone.txt"
TARGET = "1755098604"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

def parse_netscape(path):
    jar = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"): continue
            parts = line.split("\t")
            if len(parts) < 7:
                parts = line.split()
                if len(parts) < 7: continue
            jar[parts[5]] = parts[6]
    return jar

def gtk(skey):
    h = 5381
    for c in skey: h += (h << 5) + ord(c)
    return h & 0x7FFFFFFF

def strip_jsonp(t):
    m = re.search(r"^[^(]*\((.*)\)\s*;?\s*$", t, re.S)
    return m.group(1) if m else t

jar = parse_netscape(COOKIE_FILE)
headers = {
    "User-Agent": UA,
    "Referer": f"https://user.qzone.qq.com/{TARGET}",
    "Cookie": "; ".join(f"{k}={v}" for k, v in jar.items()),
    "Accept-Language": "zh-CN,zh;q=0.9",
}
g = gtk(jar["p_skey"])
url = ("https://user.qzone.qq.com/proxy/domain/taotao.qq.com/cgi-bin/emotion_cgi_msglist_v6"
       f"?uin={TARGET}&ftype=0&sort=0&pos=0&num=20&replynum=100&g_tk={g}"
       "&callback=_preloadCallback&code_version=1&format=jsonp&need_private_comment=1")
req = Request(url, headers=headers)
with urlopen(req, timeout=20) as resp:
    data = json.loads(strip_jsonp(resp.read().decode("utf-8", errors="replace")))

print("top-level keys:", sorted(data.keys()))
print("hasmore=", data.get("hasmore"), "total=", data.get("total"), "usrinfo=", json.dumps(data.get("usrinfo"), ensure_ascii=False)[:300])
ms = data["msglist"]
print("n=", len(ms))
for i, m in enumerate(ms):
    pics = m.get("pic") or []
    print(f"\n--- [{i}] tid={m.get('tid')} time={m.get('created_time')} pics={len(pics)} cmtnum={m.get('cmtnum')} fwdnum={m.get('fwdnum')} rt_sum={m.get('rt_sum')} t1_subtype={m.get('t1_subtype')} t1_termtype={m.get('t1_termtype')} source={m.get('source_name')} conlist={json.dumps(m.get('conlist'), ensure_ascii=False)[:200]}")
    print("    content:", (m.get("content") or "")[:160])
    if pics:
        p0 = pics[0]
        print("    pic0 keys:", sorted(p0.keys()))
        print("    pic0 pic_id:", str(p0.get("pic_id"))[:150])
