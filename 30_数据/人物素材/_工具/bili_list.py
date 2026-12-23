# -*- coding: utf-8 -*-
"""B站 UP 主全量投稿清单（WBI 签名版），仅用标准库。"""
import json, os, sys, time, hashlib, urllib.parse, urllib.request, http.cookiejar

MID = 125931368
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
OUT_DIR = r"D:\RedNoteOps\30_数据\人物素材\_raw"
os.makedirs(OUT_DIR, exist_ok=True)

cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
opener.addheaders = [("User-Agent", UA), ("Referer", "https://space.bilibili.com/%d" % MID)]

def get_json(url):
    for attempt in range(4):
        try:
            with opener.open(url, timeout=20) as r:
                raw = r.read()
            return json.loads(raw.decode("utf-8", "ignore"))
        except Exception as e:
            print("  retry", attempt, e, file=sys.stderr)
            time.sleep(2 + attempt * 2)
    raise RuntimeError("failed: " + url)

# 1) buvid
try:
    spi = get_json("https://api.bilibili.com/x/frontend/finger/spi")["data"]
    ck = http.cookiejar.Cookie(0, "buvid3", spi["b_3"], None, False, ".bilibili.com", True, False, "/", True, False, None, True, None, None, {})
    cj.set_cookie(ck)
    ck4 = http.cookiejar.Cookie(0, "buvid4", spi["b_4"], None, False, ".bilibili.com", True, False, "/", True, False, None, True, None, None, {})
    cj.set_cookie(ck4)
    print("buvid ok")
except Exception as e:
    print("buvid fail", e)

# 2) wbi keys
nav = get_json("https://api.bilibili.com/x/web-interface/nav")
img = nav["data"]["wbi_img"]["img_url"].rsplit("/", 1)[-1].split(".")[0]
sub = nav["data"]["wbi_img"]["sub_url"].rsplit("/", 1)[-1].split(".")[0]
MIXIN = [46,47,18,2,53,8,23,32,15,50,10,31,58,3,45,35,27,43,5,49,33,9,42,19,29,28,14,39,12,38,41,13,
         37,48,7,16,24,55,40,61,26,17,0,1,60,51,30,4,22,25,54,21,56,59,6,63,57,62,11,36,20,34,44,52]
raw = img + sub
mixin_key = "".join(raw[i] for i in MIXIN if i < len(raw))[:32]

def sign(params):
    params = dict(params)
    params["wts"] = int(time.time())
    items = sorted(params.items())
    params["w_rid"] = hashlib.md5((urllib.parse.urlencode(items) + mixin_key).encode()).hexdigest()
    return urllib.parse.urlencode(params)

# 3) page through arc/search
videos, page, total = [], 1, None
while True:
    q = sign({"mid": MID, "ps": 50, "pn": page, "order": "pubdate", "platform": "web", "web_location": 1550101})
    url = "https://api.bilibili.com/x/space/wbi/arc/search?" + q
    try:
        d = get_json(url)
    except Exception as e:
        print("list page %d failed %s" % (page, e)); break
    if d.get("code") != 0:
        print("code", d.get("code"), d.get("message")); break
    vlist = d["data"]["list"]["vlist"]
    total = d["data"]["page"]["count"]
    if not vlist:
        break
    videos.extend(vlist)
    print("page", page, "got", len(vlist), "total", total)
    if len(videos) >= total:
        break
    page += 1
    time.sleep(1.2)

# dedupe
seen, uniq = set(), []
for v in videos:
    if v["bvid"] in seen: continue
    seen.add(v["bvid"]); uniq.append(v)

with open(os.path.join(OUT_DIR, "bili_videos_raw.json"), "w", encoding="utf-8") as f:
    json.dump({"mid": MID, "total": total, "count": len(uniq), "videos": uniq}, f, ensure_ascii=False, indent=1)
print("SAVED", len(uniq), "of total", total)
for v in uniq[:5]:
    print(v.get("bvid"), v.get("title"), v.get("length"), v.get("created"), v.get("play"))
