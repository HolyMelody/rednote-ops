# -*- coding: utf-8 -*-
import re, json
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
jar=parse_ns(COOKIE_FILE)
H={"User-Agent":UA,"Referer":f"https://user.qzone.qq.com/{TARGET}",
   "Cookie":"; ".join(f"{k}={v}" for k,v in jar.items())}
with urlopen(Request(f"https://user.qzone.qq.com/{TARGET}",headers=H),timeout=20) as r:
    html=r.read().decode("utf-8","replace")
i=html.find("g_userProfile")
print(html[i-200:i+600])
