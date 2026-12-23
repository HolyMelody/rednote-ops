#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""哲宇258 建档 + 关注列表/关联字段探路（只读，间隔 5 秒）。

用法：python probe_zheyu.py
产出：_抓取/zhe_profile.json、_抓取/zhe_notes_index.json、_抓取/probe_follow.json
"""
import json
import os
import sys
import time

sys.path.insert(0, r"D:\RedNoteOps\90_归档\竞品调查\04_小红书\_工具")
import xhs_ssr  # noqa: E402

BASE = r"D:\RedNoteOps\90_归档\竞品调查\04_小红书"
OUT = os.path.join(BASE, "_抓取")
SRC = r"C:\Users\xyh\.rn-ops\zhe2.html"
UID = "64cbb409000000000b0049a0"


def num(v):
    if v is None:
        return None
    t = str(v).strip().rstrip("+")
    try:
        return int(float(t[:-1]) * 10000) if t.endswith("万") else int(t)
    except ValueError:
        return None


def main():
    blob = xhs_ssr.strip_state(open(SRC, encoding="utf-8", errors="ignore").read())
    data = json.loads(blob)
    user = data["user"]
    page = user.get("userPageData") or {}
    basic = page.get("basicInfo") or {}
    prof = {
        "nickname": basic.get("nickname"),
        "redId": basic.get("redId"),
        "userId": UID,
        "ipLocation": basic.get("ipLocation"),
        "desc": basic.get("desc"),
        "interactions": page.get("interactions"),
        "postedCount_field": page.get("posted"),
        "liked": page.get("liked"),
        "collected": page.get("collected"),
        "tabPublic": page.get("tabPublic"),
        "verifyInfo": page.get("verifyInfo"),
        "ssr_visible_notes": len((user.get("notes") or [[]])[0]),
        "noteQueries": (user.get("noteQueries") or [])[:1],
        "viewer": ((user.get("userInfo") or {}).get("nickname")),
        "viewer_red_id": ((user.get("userInfo") or {}).get("red_id")),
    }
    json.dump(prof, open(os.path.join(OUT, "zhe_profile.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(json.dumps(prof, ensure_ascii=False)[:600])

    cards = (user.get("notes") or [[]])[0]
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
            else:
                d = json.loads(b)
                inner = (d.get("note", {}).get("noteDetailMap") or {}).get(nid) or {}
                note = inner.get("note") or {}
                ii = note.get("interactInfo") or {}
                rows.append({
                    "id": nid, "title": note.get("title") or c.get("title"),
                    "url": "https://www.xiaohongshu.com/explore/" + nid,
                    "publishTime": note.get("time"), "type": note.get("type"),
                    "likes": num(ii.get("likedCount")), "collects": num(ii.get("collectedCount")),
                    "comments": num(ii.get("commentCount")), "shares": num(ii.get("shareCount")),
                    "tags": [t.get("name") for t in (note.get("tagList") or [])],
                    "desc": (note.get("desc") or "")[:500],
                })
                print(i, nid, rows[-1]["likes"], rows[-1]["collects"], (rows[-1]["title"] or "")[:24])
        except Exception as exc:  # noqa: BLE001
            print(i, nid, "ERR", str(exc)[:100])
        time.sleep(5)
    json.dump(rows, open(os.path.join(OUT, "zhe_notes_index.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    # 关注列表探路：两种 URL 形态各一次
    probes = []
    token = "YB4cKZqQqcQCR7D8tHvrNXhIKYdV2MIqjt95dzczbUTgs%3D"
    for label, u in (
        ("path_follow", "https://www.xiaohongshu.com/user/profile/%s/follow" % UID),
        ("query_tab_follow", "https://www.xiaohongshu.com/user/profile/%s?tab=follow&xsec_token=%s" % (UID, token)),
    ):
        try:
            status, html = xhs_ssr.fetch(u)
            b = xhs_ssr.strip_state(html)
            n = 0
            ids = []
            if b:
                d = json.loads(b)
                uu = d.get("user") or {}
                n = len((uu.get("notes") or [[]])[0])
                ids = sorted(set(__import__("re").findall(r"/user/profile/([0-9a-f]{24})", html)))[:6]
            probes.append({"probe": label, "url": u, "status": status, "note_cards": n,
                           "profile_ids_in_html": ids})
            print(label, status, "cards", n, "ids", ids)
        except Exception as exc:  # noqa: BLE001
            probes.append({"probe": label, "url": u, "error": str(exc)[:160]})
            print(label, "ERR", str(exc)[:120])
        time.sleep(5)
    json.dump(probes, open(os.path.join(OUT, "probe_follow.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
