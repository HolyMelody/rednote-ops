# -*- coding: utf-8 -*-
"""取证补全 mid 400287229 公开资料（只读），原始 JSON 落 raw/。"""
import json, os, time, hashlib, urllib.parse, urllib.request, http.cookiejar, datetime

MID = 400287229
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)))
NOW = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
opener.addheaders = [("User-Agent", UA), ("Referer", f"https://space.bilibili.com/{MID}")]

def get_json(url):
    with opener.open(url, timeout=20) as r:
        return json.loads(r.read().decode("utf-8", "ignore"))

def save(name, obj):
    with open(os.path.join(RAW, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    print("SAVED", name)

# 0) buvid
try:
    spi = get_json("https://api.bilibili.com/x/frontend/finger/spi")["data"]
    for k, v in (("buvid3", spi["b_3"]), ("buvid4", spi["b_4"])):
        cj.set_cookie(http.cookiejar.Cookie(0, k, v, None, False, ".bilibili.com", True, False, "/", True, False, None, True, None, None, {}))
except Exception as e:
    print("buvid fail", e)

# 1) relation/stat
try:
    rel = get_json(f"https://api.bilibili.com/x/relation/stat?vmid={MID}")
    save("relation_stat.json", rel)
except Exception as e:
    rel = {"code": -999, "message": f"exception: {e}"}
    save("relation_stat.json", rel)

# 2) card
try:
    card = get_json(f"https://api.bilibili.com/x/web-interface/card?mid={MID}")
    save("web_interface_card.json", card)
except Exception as e:
    card = {"code": -999, "message": f"exception: {e}"}
    save("web_interface_card.json", card)

# 3) wbi keys + signed arc/search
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

q = sign({"mid": MID, "ps": 50, "pn": 1, "order": "pubdate", "platform": "web", "web_location": 1550101})
try:
    arc = get_json("https://api.bilibili.com/x/space/wbi/arc/search?" + q)
except Exception as e:
    arc = {"code": -999, "message": f"exception: {e}"}
save("wbi_arc_search.json", arc)

# 4) wbi acc/info
q2 = sign({"mid": MID})
try:
    acc = get_json("https://api.bilibili.com/x/space/wbi/acc/info?" + q2)
except Exception as e:
    acc = {"code": -999, "message": f"exception: {e}"}
save("wbi_acc_info.json", acc)

# 5) per-video view (non-wbi)
bvids = []
if arc.get("code") == 0 and arc.get("data", {}).get("list"):
    bvids = [v["bvid"] for v in arc["data"]["list"]["vlist"]]
for bv in bvids:
    try:
        v = get_json(f"https://api.bilibili.com/x/web-interface/view?bvid={bv}")
        save(f"view_{bv}.json", v)
    except Exception as e:
        save(f"view_{bv}.json", {"code": -999, "message": f"exception: {e}"})

print("FETCHED_AT", NOW)
