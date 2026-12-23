# -*- coding: utf-8 -*-
"""下载单条 B站视频的 mp4（360p 渐进流）到本地，供 ASR 使用。"""
import json, os, sys, time, urllib.parse, urllib.request, http.cookiejar

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
DOWNLOAD_DIR = r"D:\RedNoteOps\30_数据\人物素材\_raw\audio"

cj = http.cookiejar.CookieJar()

def opener_for(bv):
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    op.addheaders = [("User-Agent", UA), ("Referer", "https://www.bilibili.com/video/%s" % bv)]
    return op

def get_json(op, url, tries=3):
    for i in range(tries):
        try:
            with op.open(url, timeout=25) as r:
                return json.loads(r.read().decode("utf-8", "ignore"))
        except Exception as e:
            print("  retry", i, e, file=sys.stderr); time.sleep(2 + 2 * i)
    return {"code": -1}

def bootstrap():
    op = opener_for("BV1htU5zcEMW")
    spi = get_json(op, "https://api.bilibili.com/x/frontend/finger/spi").get("data") or {}
    for k, v in (("buvid3", spi.get("b_3", "")), ("buvid4", spi.get("b_4", "")), ("b_nut", "1700000000")):
        if v:
            cj.set_cookie(http.cookiejar.Cookie(0, k, v, None, False, ".bilibili.com", True, False, "/", True, False, None, True, None, None, {}))

def fetch(bv):
    """返回 (view_data, mp4_path)"""
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    op = opener_for(bv)
    v = get_json(op, "https://api.bilibili.com/x/web-interface/view?bvid=" + bv)
    if v.get("code") != 0:
        raise RuntimeError("view failed %s %s" % (v.get("code"), v.get("message")))
    d = v["data"]; cid = d["cid"]
    out = os.path.join(DOWNLOAD_DIR, bv + ".mp4")
    if os.path.exists(out) and os.path.getsize(out) > 20000:
        return d, out
    p = get_json(op, "https://api.bilibili.com/x/player/wbi/playurl?bvid=%s&cid=%s&qn=16&fnval=1&fourk=1" % (bv, cid))
    dd = p.get("data") or {}
    durl = dd.get("durl") or []
    if not durl:
        raise RuntimeError("no durl for %s code=%s" % (bv, p.get("code")))
    url = durl[0]["url"]
    dl = urllib.request.build_opener()
    dl.addheaders = [("User-Agent", UA), ("Referer", "https://www.bilibili.com/video/%s" % bv)]
    tmp = out + ".part"
    with dl.open(url, timeout=60) as r, open(tmp, "wb") as f:
        while True:
            chunk = r.read(1 << 16)
            if not chunk: break
            f.write(chunk)
    os.replace(tmp, out)
    return d, out

if __name__ == "__main__":
    bootstrap()
    for bv in sys.argv[1:]:
        d, path = fetch(bv)
        print("%s\t%s\t%d s\t%.1f MB\t%s" % (bv, d.get("title"), d.get("duration"), os.path.getsize(path) / 1048576.0, path))
