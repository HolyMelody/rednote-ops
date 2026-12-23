#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""取「尹星河 Ai 虚拟版」10 篇笔记详情（只读，间隔 5 秒），并核对 userId 口径。"""
import json
import os
import sys
import time

sys.path.insert(0, r"D:\RedNoteOps\90_归档\竞品调查\04_小红书\_工具")
import xhs_ssr  # noqa: E402

BASE = r"D:\RedNoteOps\90_归档\竞品调查\04_小红书"
CARDS = os.path.join(BASE, "_抓取", "yin_notes_cards.json")
OUT = os.path.join(BASE, "_抓取", "yin_detail")
INDEX = os.path.join(BASE, "_抓取", "yin_notes_index.json")
RAW = r"C:\Users\xyh\.rn-ops\yin.html"


def num(v):
    if v is None:
        return None
    t = str(v).strip().rstrip("+")
    try:
        return int(float(t[:-1]) * 10000) if t.endswith("万") else int(t)
    except ValueError:
        return None


def main():
    # userId 口径核对
    blob = xhs_ssr.strip_state(open(RAW, encoding="utf-8", errors="ignore").read())
    d = json.loads(blob)
    print("userInfo.userId:", (d["user"].get("userInfo") or {}).get("userId"))
    print("basicInfo.userId:", ((d["user"].get("userPageData") or {}).get("basicInfo") or {}).get("userId"))
    print("noteQueries[0].userId:", ((d["user"].get("noteQueries") or [{}])[0] or {}).get("userId"))

    cards = json.load(open(CARDS, encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for i, c in enumerate(cards, 1):
        nid, tok = c["id"], c.get("xsecToken") or ""
        url = ("https://www.xiaohongshu.com/explore/%s?xsec_token=%s&xsec_source=pc_user"
               % (nid, tok.replace("=", "%3D")))
        try:
            _, html = xhs_ssr.fetch(url)
            b = xhs_ssr.strip_state(html)
            if b is None:
                print(i, nid, "NO_STATE")
                time.sleep(5)
                continue
            data = json.loads(b)
            json.dump(data, open(os.path.join(OUT, nid + ".json"), "w", encoding="utf-8"),
                      ensure_ascii=False, indent=2)
            inner = (data.get("note", {}).get("noteDetailMap") or {}).get(nid) or {}
            note = inner.get("note") or {}
            ii = note.get("interactInfo") or {}
            rows.append({
                "id": nid,
                "title": note.get("title") or c.get("title"),
                "url": "https://www.xiaohongshu.com/explore/" + nid,
                "publishTime": note.get("time"),
                "type": note.get("type"),
                "likes": num(ii.get("likedCount")),
                "collects": num(ii.get("collectedCount")),
                "comments": num(ii.get("commentCount")),
                "shares": num(ii.get("shareCount")),
                "tags": [t.get("name") for t in (note.get("tagList") or [])],
                "desc": (note.get("desc") or "")[:500],
            })
            print(i, nid, rows[-1]["likes"], rows[-1]["collects"], rows[-1]["comments"], (rows[-1]["title"] or "")[:26])
        except Exception as exc:  # noqa: BLE001
            print(i, nid, "ERR", str(exc)[:100])
        time.sleep(5)
    rows.sort(key=lambda r: -(r.get("likes") or 0))
    json.dump(rows, open(INDEX, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("saved", len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
