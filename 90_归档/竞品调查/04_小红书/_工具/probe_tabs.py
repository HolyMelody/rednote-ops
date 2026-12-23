#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""主页 SSR 参数探路：试不同 query 组合，看哪一组能换出别的数据。

只读；每次请求间隔 5 秒；不打印 cookie。
用法：python probe_tabs.py
"""
import json
import sys
import time

sys.path.insert(0, r"D:\RedNoteOps\90_归档\竞品调查\04_小红书\_工具")
import xhs_ssr  # noqa: E402

UID = "67bc2285000000000e02f907"
TOKEN = "YBT2YojjOcuboaIF32FbeZyzr-0pSlfs6CZwIgEMbA2b8%3D"
BASE = ("https://www.xiaohongshu.com/user/profile/%s"
        "?xsec_token=%s&xsec_source=app_share" % (UID, TOKEN))
CURSOR = "69ccdaa2000000001f000e84"

VARIANTS = [
    ("page2", "&page=2"),
    ("cursor_page", "&cursor=%s&page=2" % CURSOR),
    ("tab_note", "&tab=note"),
    ("tab_like", "&tab=like"),
    ("tab_collect", "&tab=collect"),
    ("tab_shop", "&tab=shop"),
]

OUT_DIR = r"D:\RedNoteOps\90_归档\竞品调查\04_小红书\_抓取"


def summarize(data):
    user = data.get("user") or {}
    page = user.get("userPageData") or {}
    groups = user.get("notes") or []
    lengths = [len(g) if isinstance(g, list) else -1 for g in groups]
    first = None
    for g in groups:
        if isinstance(g, list) and g:
            first = g[0].get("id")
            break
    return {
        "activeTab": (user.get("activeTab") or {}).get("query"),
        "groups": lengths,
        "first_id": first,
        "posted": page.get("posted"),
        "cursor": (user.get("noteQueries") or [{}])[0].get("cursor"),
        "hasMore": (user.get("noteQueries") or [{}])[0].get("hasMore"),
    }


def main():
    results = {}
    for name, suffix in VARIANTS:
        try:
            _, html = xhs_ssr.fetch(BASE + suffix)
            blob = xhs_ssr.strip_state(html)
            if blob is None:
                results[name] = {"error": "no state (可能风控)"}
            else:
                data = json.loads(blob)
                results[name] = summarize(data)
                with open("%s\\probe_%s.json" % (OUT_DIR, name), "w",
                          encoding="utf-8") as fh:
                    json.dump(data, fh, ensure_ascii=False, indent=2)
        except Exception as exc:  # noqa: BLE001
            results[name] = {"error": str(exc)[:200]}
        print(name, "->", json.dumps(results[name], ensure_ascii=False))
        time.sleep(5)
    with open("%s\\probe_summary.json" % OUT_DIR, "w", encoding="utf-8") as fh:
        json.dump(results, fh, ensure_ascii=False, indent=2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
