# -*- coding: utf-8 -*-
import re, json, time
from urllib.request import Request, urlopen
COOKIE_FILE = r"C:\Users\xyh\.rn-ops\cookies\qzone.txt"
TARGET="1755098604"
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
def parse_ns(p):
    jar={}
    for line in open(p,encoding="utf-8"):
        line=line.strip()
        if not line or line.startswith("#"): continue
        x=line.split("\t")
        if len(x)<7: x=line.split()
        if len(x)<7: continue
        jar[x[5]]=x[6]
    return jar
def gtk(s):
    h=5381
    for c in s: h+=(h<<5)+ord(c)
    return h&0x7fffffff
def strip(t):
    m=re.search(r"^[^(]*\((.*)\)\s*;?\s*$",t,re.S); return m.group(1) if m else t
jar=parse_ns(COOKIE_FILE)
H={"User-Agent":UA,"Referer":f"https://user.qzone.qq.com/{TARGET}",
   "Cookie":"; ".join(f"{k}={v}" for k,v in jar.items())}
g=gtk(jar["p_skey"])
for pos in [60,80,100,120,200,400,600,980]:
    url=("https://user.qzone.qq.com/proxy/domain/taotao.qq.com/cgi-bin/emotion_cgi_msglist_v6"
         f"?uin={TARGET}&ftype=0&sort=0&pos={pos}&num=20&replynum=100&g_tk={g}"
         "&callback=_preloadCallback&code_version=1&format=jsonp&need_private_comment=1")
    with urlopen(Request(url,headers=H),timeout=20) as r:
        data=json.loads(strip(r.read().decode("utf-8","replace")))
    ms=data.get("msglist") or []
    print(f"pos={pos} code={data.get('code')} sub={data.get('subcode')} msg={data.get('msg')} n={len(ms)} total={data.get('total')}")
    if ms:
        print("   first:", ms[0].get("created_time"), (ms[0].get("content") or "")[:40])
    time.sleep(2)
