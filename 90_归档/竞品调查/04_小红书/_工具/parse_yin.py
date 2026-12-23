#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""解析本地已保存的 SSR HTML（C:\\Users\\xyh\\.rn-ops\\yin.html），抽出档案与笔记卡片。"""
import json
import os
import sys

sys.path.insert(0, r"D:\RedNoteOps\90_归档\竞品调查\04_小红书\_工具")
import xhs_ssr  # noqa: E402

SRC = r"C:\Users\xyh\.rn-ops\yin.html"
OUT_DIR = r"D:\RedNoteOps\90_归档\竞品调查\04_小红书\_抓取"


def main():
    html = open(SRC, encoding="utf-8", errors="ignore").read()
    blob = xhs_ssr.strip_state(html)
    if blob is None:
        print("NO_STATE in raw html")
        return 1
    data = json.loads(blob)
    user = data["user"]
    page = user.get("userPageData") or {}
    basic = page.get("basicInfo") or {}
    inter = page.get("interactions") or []
    tab = page.get("tabPublic") or {}
    cards = (user.get("notes") or [[]])[0]
    queries = user.get("noteQueries") or []

    profile = {
        "nickname": basic.get("nickname"),
        "redId": basic.get("redId"),
        "userId": basic.get("userId") or data.get("user", {}).get("userInfo", {}).get("userId"),
        "ipLocation": basic.get("ipLocation"),
        "desc": basic.get("desc"),
        "gender": basic.get("gender"),
        "verifyInfo": page.get("verifyInfo"),
        "interactions": inter,
        "tabPublic": tab,
        "noteQueries": queries,
        "notesCount": len(cards),
        "rawLoggedIn": user.get("loggedIn"),
    }
    notes = []
    for c in cards:
        nc = c.get("noteCard") or {}
        ii = nc.get("interactInfo") or {}
        notes.append({
            "id": c.get("id"),
            "title": nc.get("displayTitle"),
            "type": nc.get("type"),
            "likes": ii.get("likedCount"),
            "xsecToken": c.get("xsecToken"),
            "cover": (nc.get("cover") or {}).get("urlDefault"),
        })
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "yin_profile.json"), "w", encoding="utf-8") as fh:
        json.dump(profile, fh, ensure_ascii=False, indent=2)
    with open(os.path.join(OUT_DIR, "yin_notes_cards.json"), "w", encoding="utf-8") as fh:
        json.dump(notes, fh, ensure_ascii=False, indent=2)
    print(json.dumps(profile, ensure_ascii=False)[:1200])
    print("cards:", len(notes))
    for n in notes:
        print(n["id"], n["likes"], n["type"], (n["title"] or "")[:40], (n["xsecToken"] or "")[:12])
    return 0


if __name__ == "__main__":
    sys.exit(main())
