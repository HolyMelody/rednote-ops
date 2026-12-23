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
            p = line.split("\t")
            if len(p) < 7:
                p = line.split()
                if len(p) < 7: continue
            jar[p[5]] = p[6]
    return jar

def gtk(s):
    h=5381
    for c in s: h += (h<<5)+ord(c)
    return h & 0x7fffffff

def strip_jsonp(t):
    m=re.search(r"^[^(]*\((.*)\)\s*;?\s*$", t, re.S)
    return m.group(1) if m else t

jar=parse_netscape(COOKIE_FILE)
headers={"User-Agent":UA,"Referer":f"https://user.qzone.qq.com/{TARGET}",
         "Cookie":"; ".join(f"{k}={v}" for k,v in jar.items()),"Accept-Language":"zh-CN,zh;q=0.9"}
g=gtk(jar["p_skey"])

# scan first 5 pages, collect token stats
all_msgs=[]
for pos in range(0,100,20):
    url=("https://user.qzone.qq.com/proxy/domain/taotao.qq.com/cgi-bin/emotion_cgi_msglist_v6"
         f"?uin={TARGET}&ftype=0&sort=0&pos={pos}&num=20&replynum=100&g_tk={g}"
         "&callback=_preloadCallback&code_version=1&format=jsonp&need_private_comment=1")
    with urlopen(Request(url,headers=headers),timeout=20) as resp:
        data=json.loads(strip_jsonp(resp.read().decode("utf-8",errors="replace")))
    ms=data.get("msglist") or []
    all_msgs+=ms
    print(f"pos={pos} code={data.get('code')} n={len(ms)}")
    time.sleep(2)

raw=json.dumps(all_msgs,ensure_ascii=False)
for tok in ["like","zan","likeNum","praise","video","mp4","source_url","source_name","conlist","url1","url2","url3","smallurl","richsubtype","rtype","pictype"]:
    print(tok, "count=", raw.count(tok))

# distinct t1_subtype / t1_termtype / richsubtype
from collections import Counter
print("subtype:", Counter(m.get("t1_subtype") for m in all_msgs))
print("termtype:", Counter(m.get("t1_termtype") for m in all_msgs))
print("source_url samples:", [m.get("source_url") for m in all_msgs if m.get("source_url")][:5])
# entries with source_name
for m in all_msgs:
    if m.get("source_url") or m.get("source_appid"):
        print("LINK/VIDEO:", m.get("tid"), m.get("source_name"), m.get("source_url"), m.get("source_appid"), (m.get("content") or "")[:60])
# check a pic url1/2/3
p0=[m for m in all_msgs if m.get("pic")][0]["pic"][0]
print("pic0 full:", json.dumps(p0,ensure_ascii=False)[:500])
# any entry with nonempty like-ish field
for m in all_msgs:
    for k in m:
        if "like" in k.lower() or "zan" in k.lower():
            print("like field:", k, m[k])
