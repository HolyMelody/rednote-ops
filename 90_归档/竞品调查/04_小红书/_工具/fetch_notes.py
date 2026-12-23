#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按主页 SSR 的 30 张卡片逐条取笔记详情（只读，间隔 5 秒）。

产出：
  _抓取/notes_detail/<noteId>.json   单条原始
  notes_detail_index.json            聚合（标题/时间/赞藏评/标签/正文摘要）
用法：python fetch_notes.py [max_count]
"""
import json
import os
import sys
import time

sys.path.insert(0, r"D:\RedNoteOps\90_归档\竞品调查\04_小红书\_工具")
import xhs_ssr  # noqa: E402

BASE_DIR = r"D:\RedNoteOps\90_归档\竞品调查\04_小红书"
PROFILE = os.path.join(BASE_DIR, "_抓取", "profile_p1.json")
DETAIL_DIR = os.path.join(BASE_DIR, "_抓取", "notes_detail")
INDEX = os.path.join(BASE_DIR, "_抓取", "notes_detail_index.json")


def num(value):
    if value is None:
        return None
    text = str(value).strip()
    if text.endswith("万"):
        try:
            return int(float(text[:-1]) * 10000)
        except ValueError:
            return None
    if text.endswith("+"):
        text = text[:-1]
    try:
        return int(text)
    except ValueError:
        return None


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    os.makedirs(DETAIL_DIR, exist_ok=True)
    profile = json.load(open(PROFILE, encoding="utf-8"))
    cards = (profile["user"]["notes"] or [[]])[0][:limit]

    out = []
    for i, card in enumerate(cards, 1):
        note_id = card["id"]
        token = card.get("xsecToken") or ""
        url = ("https://www.xiaohongshu.com/explore/%s?xsec_token=%s&xsec_source=pc_user"
               % (note_id, token.replace("=", "%3D")))
        try:
            _, html = xhs_ssr.fetch(url)
            blob = xhs_ssr.strip_state(html)
            if blob is None:
                print(i, note_id, "NO_STATE")
                time.sleep(5)
                continue
            data = json.loads(blob)
            with open(os.path.join(DETAIL_DIR, note_id + ".json"), "w",
                      encoding="utf-8") as fh:
                json.dump(data, fh, ensure_ascii=False, indent=2)
            inner = (data.get("note", {}).get("noteDetailMap") or {}).get(note_id) or {}
            note = inner.get("note") or {}
            inter = note.get("interactInfo") or {}
            item = {
                "id": note_id,
                "title": note.get("title") or (card.get("noteCard") or {}).get("displayTitle"),
                "url": "https://www.xiaohongshu.com/explore/" + note_id,
                "author": (note.get("user") or {}).get("nickname"),
                "publishTime": note.get("time"),
                "type": note.get("type"),
                "likes": num(inter.get("likedCount")),
                "collects": num(inter.get("collectedCount")),
                "comments": num(inter.get("commentCount")),
                "shares": num(inter.get("shareCount")),
                "tags": [t.get("name") for t in (note.get("tagList") or [])],
                "desc": (note.get("desc") or "")[:400],
                "likedCountRaw": inter.get("likedCount"),
            }
            out.append(item)
            print(i, json.dumps({k: item[k] for k in ("id", "likes", "collects", "comments")},
                                ensure_ascii=False))
        except Exception as exc:  # noqa: BLE001
            print(i, note_id, "ERR", str(exc)[:120])
        time.sleep(5)

    out.sort(key=lambda r: -(r.get("likes") or 0))
    with open(INDEX, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)
    print("saved", len(out), "->", INDEX)
    return 0


if __name__ == "__main__":
    sys.exit(main())
