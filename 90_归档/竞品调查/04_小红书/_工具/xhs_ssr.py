#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""小红书 SSR 取数（只读）

用法：
    python xhs_ssr.py <url> <out.json> [--raw <out.html>]

要点：
  1) cookie 从 C:\\Users\\xyh\\.rn-ops\\xhs-cookie.txt（Netscape 格式）读取，只在内存里拼 Cookie 头，不落盘、不打印；
  2) UA 用桌面 Chrome，Referer 固定 https://www.xiaohongshu.com/；
  3) 取回 HTML 后定位 window.__INITIAL_STATE__，解析前先做清洗：
     undefined -> null、new Set([...]) -> []、new Map([...]) -> {}；
  4) 每次请求后 sleep >= 5 秒（只读纪律）。
"""
import json
import re
import sys
import time
import urllib.request

COOKIE_PATH = r"C:\Users\xyh\.rn-ops\xhs-cookie.txt"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
HEADERS = {
    "User-Agent": UA,
    "Referer": "https://www.xiaohongshu.com/",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9",
}


def load_cookie_header():
    pairs = []
    with open(COOKIE_PATH, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if line.startswith("#HttpOnly_"):
                line = line[len("#HttpOnly_"):]
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) >= 7:
                pairs.append("%s=%s" % (parts[5], parts[6]))
    return "; ".join(pairs)


def strip_state(html):
    idx = html.find("window.__INITIAL_STATE__=")
    if idx < 0:
        return None
    start = idx + len("window.__INITIAL_STATE__=")
    end = html.find("</script>", start)
    blob = html[start:end]
    blob = re.sub(r"undefined(?![A-Za-z0-9_])", "null", blob)
    blob = re.sub(r"new Set\(\[[\s\S]*?\]\)", "[]", blob)
    blob = re.sub(r"new Map\(\[[\s\S]*?\]\)", "{}", blob)
    return blob


def fetch(url):
    req = urllib.request.Request(url, headers=dict(HEADERS))
    req.add_header("Cookie", load_cookie_header())
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read()
        charset = resp.headers.get_content_charset() or "utf-8"
        return resp.status, raw.decode(charset, errors="replace")


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    url, out_path = sys.argv[1], sys.argv[2]
    raw_path = None
    if "--raw" in sys.argv:
        raw_path = sys.argv[sys.argv.index("--raw") + 1]

    status, html = fetch(url)
    if raw_path:
        with open(raw_path, "w", encoding="utf-8") as fh:
            fh.write(html)

    blob = strip_state(html)
    if blob is None:
        print(json.dumps({"ok": False, "status": status,
                          "error": "no __INITIAL_STATE__ (可能被风控或需重新登录)",
                          "html_len": len(html)}, ensure_ascii=False))
        return 1
    try:
        data = json.loads(blob)
    except json.JSONDecodeError as exc:
        print(json.dumps({"ok": False, "status": status,
                          "error": "JSONDecodeError: %s" % exc,
                          "blob_head": blob[:200]}, ensure_ascii=False))
        return 1

    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)

    user = (data.get("user") or {})
    page = user.get("userPageData") or {}
    print(json.dumps({
        "ok": True,
        "status": status,
        "top_keys": list(data.keys()),
        "user_keys": list(user.keys()),
        "page_keys": list(page.keys()),
        "note_groups": len(user.get("notes") or []),
        "out": out_path,
    }, ensure_ascii=False))
    time.sleep(5)
    return 0


if __name__ == "__main__":
    sys.exit(main())
