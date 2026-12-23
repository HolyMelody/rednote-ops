# -*- coding: utf-8 -*-
"""Probe: homepage visibility + first msglist page, both g_tk variants. Reads cookies only from file."""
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
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 7:
                parts = line.split()
                if len(parts) < 7:
                    continue
            _domain, _flag, _path, _sec, _exp, name, value = parts[:7]
            jar[name] = value
    return jar

def gtk(skey):
    h = 5381
    for c in skey:
        h += (h << 5) + ord(c)
    return h & 0x7FFFFFFF

def strip_jsonp(text):
    m = re.search(r"^[^(]*\((.*)\)\s*;?\s*$", text, re.S)
    return m.group(1) if m else text

def http_get(url, headers):
    req = Request(url, headers=headers)
    with urlopen(req, timeout=20) as resp:
        raw = resp.read()
        return resp.status, raw.decode("utf-8", errors="replace")

jar = parse_netscape(COOKIE_FILE)
cookie_header = "; ".join(f"{k}={v}" for k, v in jar.items())
print("cookie keys:", sorted(jar.keys()))

skey = jar.get("skey", "")
pskey = jar.get("p_skey", "")
gtk_s, gtk_p = gtk(skey), gtk(pskey)
print("gtk_skey=", gtk_s, "gtk_pskey=", gtk_p)

headers = {
    "User-Agent": UA,
    "Referer": f"https://user.qzone.qq.com/{TARGET}",
    "Cookie": cookie_header,
    "Accept": "*/*",
    "Accept-Language": "zh-CN,zh;q=0.9",
}

status, home = http_get(f"https://user.qzone.qq.com/{TARGET}", headers)
print("HOME status:", status, "len:", len(home))
for marker in ["权限", "仅好友", "抱歉", "没有权限", "需要登录", "no_permission", "emotion", "限制"]:
    idx = home.find(marker)
    if idx >= 0:
        snippet = re.sub(r"\s+", " ", home[max(0,idx-60):idx+120])
        print(f"  marker [{marker}] @{idx}: {snippet}")

def call(gtk_val, label):
    url = ("https://user.qzone.qq.com/proxy/domain/taotao.qq.com/cgi-bin/emotion_cgi_msglist_v6"
           f"?uin={TARGET}&ftype=0&sort=0&pos=0&num=20&replynum=100&g_tk={gtk_val}"
           "&callback=_preloadCallback&code_version=1&format=jsonp&need_private_comment=1")
    status, text = http_get(url, headers)
    print(f"API[{label}] status:", status, "len:", len(text))
    body = strip_jsonp(text)
    try:
        data = json.loads(body)
        print("  code=", data.get("code"), "msg=", data.get("msg"),
              "subcode=", data.get("subcode"), "msgnum=", len(data.get("msglist") or []),
              "hasmore=", data.get("hasmore"))
        if data.get("msglist"):
            first = data["msglist"][0]
            print("  keys:", sorted(first.keys()))
            print("  first sample:", json.dumps(first, ensure_ascii=False)[:800])
    except Exception as e:
        print("  parse err:", e, "raw head:", body[:300])

call(gtk_s, "skey")
time.sleep(2)
call(gtk_p, "pskey")
