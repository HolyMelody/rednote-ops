#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 SSR 实测数据写入 notes.json / accounts.json，并生成飞书回填用的行数据。"""
import datetime as dt
import json
import os

BASE = r"D:\RedNoteOps\90_归档\竞品调查\04_小红书"
PE = os.path.join(BASE, "_抓取", "notes_detail_index.json")
YIN = os.path.join(BASE, "_抓取", "yin_notes_index.json")
ZHE = os.path.join(BASE, "_抓取", "zhe_notes_index.json")
PROF_PE = os.path.join(BASE, "_抓取", "profile_p1.json")
PROF_YIN = os.path.join(BASE, "_抓取", "yin_profile.json")


def day(ms):
    if not ms:
        return None
    return dt.datetime.fromtimestamp(ms / 1000).strftime("%Y-%m-%d")


def pack(path, account_key, nickname):
    rows = json.load(open(path, encoding="utf-8"))
    out = []
    for r in rows:
        out.append({
            "account_key": account_key,
            "account": nickname,
            "note_id": r["id"],
            "title": r["title"],
            "type": r.get("type"),
            "publish_date": day(r.get("publishTime")),
            "likes": r.get("likes"),
            "collects": r.get("collects"),
            "comments": r.get("comments"),
            "shares": r.get("shares"),
            "tags": r.get("tags") or [],
            "url": r["url"],
            "collect_like_ratio": (round((r["collects"] or 0) / (r["likes"] or 1), 2)
                                   if r.get("collects") is not None else None),
            "desc_head": (r.get("desc") or "").replace("\n", " ")[:160],
        })
    return out


def main():
    pe = pack(PE, "xhs-peitongxue", "裴同学聊AI")
    yin = pack(YIN, "xhs-yinxinghe", "尹星河 Ai 虚拟版")
    zhe = pack(ZHE, "xhs-zheyu258", "哲宇258")
    allrows = pe + yin + zhe

    summary = {
        "generatedAt": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "source": "小红书主页与笔记详情 SSR（__INITIAL_STATE__）实测，curl + cookie，只读",
        "coverage": {
            "xhs-peitongxue": {"posted": 79, "collected": len(pe), "missing": 79 - len(pe)},
            "xhs-yinxinghe": {"posted": 10, "collected": len(yin), "missing": 0},
            "xhs-zheyu258": {"posted": 3, "ssr_visible": 2, "missing": 1,
                             "note": "主页计数 3 / SSR 可见 2，差额 1 条疑为隐藏或审核中，不计入发布数"},
        },
        "totals": {},
        "accounts": {
            "xhs-zheyu258": {
                "nickname": "哲宇258", "red_id": "9762439033",
                "user_id": "64cbb409000000000b0049a0",
                "fans": 59, "follows": 0, "likes_collects": 251,
                "posted": 3, "ssr_visible": 2, "liked": 127, "collected": 124,
                "ip": "", "verify_info": None,
                "note": "老号回收：内容停在 2025-12-22，一年未更新",
            },
            "xhs-peitongxue": {
                "nickname": "裴同学聊AI", "red_id": "63019008062",
                "user_id": "67bc2285000000000e02f907",
                "fans": 8653, "follows": 20, "likes_collects": 51284,
                "posted": 79, "liked": 24873, "collected": 26411,
                "ip": "四川", "verify_info": "redOfficialVerifyType=2（专业号/个人认证）",
            },
            "xhs-yinxinghe": {
                "nickname": "尹星河 Ai 虚拟版", "red_id": "95666669420",
                "user_id_url": "67cc1aec000000000601e2b9",
                "user_id_ssr": "67cc7711000000000e012166",
                "fans": 4795, "follows": 7, "likes_collects": 22647,
                "posted": 10, "liked": 9839, "collected": 12808,
                "ip": "四川", "verify_info": None,
            },
        },
        "notes": allrows,
    }
    for key in ("xhs-peitongxue", "xhs-yinxinghe", "xhs-zheyu258"):
        rows = [r for r in allrows if r["account_key"] == key]
        summary["totals"][key] = {
            "n": len(rows),
            "likes": sum(r["likes"] or 0 for r in rows),
            "collects": sum(r["collects"] or 0 for r in rows),
            "comments": sum(r["comments"] or 0 for r in rows),
            "top": [{"title": r["title"], "likes": r["likes"], "date": r["publish_date"]}
                    for r in sorted(rows, key=lambda x: -(x["likes"] or 0))[:5]],
        }
    with open(os.path.join(BASE, "notes.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)
    print(json.dumps(summary["totals"], ensure_ascii=False, indent=1))
    print("rows", len(allrows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
