# -*- coding: utf-8 -*-
"""
Zhihu public-search collector.
Stage 1: probe people/content HTML + API entries for four keywords.
Cookie is parsed in-memory only; never written to logs/json/result files.

Verdict per entry: HIT / NO_RESULT / AUTH_INVALID / RISK_BLOCKED.
- RISK_BLOCKED: 403/429, unhuman, 安全验证, captcha, 验证码, zse-ck, 访问验证 ...
- AUTH_INVALID: 未登录/请先登录/login/40362/10001, {"error":...}, or abnormally short body
- NO_RESULT:    200, normal search structure, empty result list, no error field
- HIT:           200, result list non-empty with entities
"""
import json, os, re, time, html
from urllib.parse import quote
import requests

OUT_DIR = r"D:\RedNoteOps\90_归档\竞品调查\07_知乎"
COOKIE_FILE = r"C:\Users\xyh\.rn-ops\cookies\zhihu.txt"
KEYWORDS = ["裴明亮", "杰尼", "流量蜂", "裴同学"]
INTERVAL = 5.0
TIMEOUT = 20

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

HEADERS = {
    "User-Agent": UA,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive",
    "Referer": "https://www.zhihu.com/",
}

# Page-level risk markers: only meaningful on HTML challenge pages, not in JSON answer bodies.
RISK_MARKERS = ["unhuman", "安全验证", "captcha", "zse-ck",
                "你已被限制", "访问验证", "verification", "forbidden"]
AUTH_MARKERS = ["未登录", "请先登录", "40362", "10001"]

def load_cookies(path):
    jar = requests.Session()
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 7:
                continue
            domain, _flag, _path, secure, _exp, name, value = parts[:7]
            jar.cookies.set(name, value, domain=domain.lstrip("."), path="/")
    return jar

def snippet(text, marker, width=60):
    i = text.find(marker)
    if i < 0:
        return marker
    a = max(0, i - width)
    b = min(len(text), i + len(marker) + width)
    return text[a:b].replace("\n", " ").strip()

def extract_initial_data(html_text):
    m = re.search(r'<script id="js-initialData"[^>]*>(.*?)</script>', html_text, re.S)
    if not m:
        return None
    try:
        return json.loads(html.unescape(m.group(1)))
    except Exception:
        return None

def parse_api_payload(payload):
    found, candidates = set(), []
    data = payload.get("data", []) if isinstance(payload, dict) else []
    for it in data:
        if not isinstance(it, dict):
            continue
        o = it.get("object") or {}
        au = o.get("author") or {}
        tok = o.get("url_token") or au.get("url_token")
        name = o.get("name") or au.get("name")
        headline = o.get("headline") or o.get("description") or au.get("headline") or ""
        title = o.get("title") or (o.get("question") or {}).get("title") or ""
        if tok:
            found.add(tok)
        candidates.append({
            "type": it.get("type"), "url_token": tok or "",
            "name": (name or "").replace("<em>", "").replace("</em>", ""),
            "headline": (headline or "")[:120],
            "title": (title or "")[:120],
        })
    return sorted(found), candidates

def classify(status, text, kind, payload=None):
    """Return (verdict, reason)."""
    stripped = text.strip()
    if status in (403, 429):
        hit = next((m for m in RISK_MARKERS if m in text), None)
        reason = f"HTTP {status}" + (f"; body marker: {snippet(text, hit)}" if hit else "")
        return "RISK_BLOCKED", reason
    if len(stripped) < 30:
        return "AUTH_INVALID", f"响应体异常短（{len(stripped)} 字符），疑似被降级"
    if kind == "html":
        for m in RISK_MARKERS:
            if m in text:
                return "RISK_BLOCKED", f"body 命中风控标记「{m}」：{snippet(text, m)}"
    for m in AUTH_MARKERS:
        if m in text:
            return "AUTH_INVALID", f"body 命中登录态标记「{m}」：{snippet(text, m)}"
    if isinstance(payload, dict) and "error" in payload:
        return "AUTH_INVALID", f"JSON 顶层含 error 字段：{json.dumps(payload['error'], ensure_ascii=False)[:120]}"
    if kind == "api":
        data = (payload or {}).get("data", [])
        if len(data) == 0:
            return "NO_RESULT", "返回结构正常（JSON 含 data/paging），结果列表为空"
        return "HIT", f"API data 非空，{len(data)} 条候选"
    # html
    if extract_initial_data(text) is None and not re.search(r"/people/[A-Za-z0-9_\-]{3,}", text):
        return "AUTH_INVALID", "HTML 未下发 SSR 数据（无 js-initialData、无 /people 链接），疑似降级"
    return "HIT", "HTML 含可解析的用户/内容实体"

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    sess = load_cookies(COOKIE_FILE)
    records = []

    entries = [
        ("html_people", "html", "https://www.zhihu.com/search?type=people&q={q}"),
        ("html_content", "html", "https://www.zhihu.com/search?type=content&q={q}"),
        ("api_people", "api", "https://www.zhihu.com/api/v4/search_v3?t=people&q={q}&correction=1&offset=0&limit=20"),
        ("api_content", "api", "https://www.zhihu.com/api/v4/search_v3?t=general&q={q}&correction=1&offset=0&limit=20"),
    ]

    for kw in KEYWORDS:
        for entry_id, kind, tpl in entries:
            url = tpl.format(q=quote(kw))
            rec = {"keyword": kw, "entry": entry_id, "url": url,
                   "http_status": None, "content_type": None,
                   "body_head_300": "", "verdict": "", "verdict_reason": "",
                   "url_tokens": [], "candidates": [], "error": ""}
            try:
                r = sess.get(url, headers=HEADERS, timeout=TIMEOUT)
                rec["http_status"] = r.status_code
                rec["content_type"] = r.headers.get("Content-Type", "")
                text = r.text
                rec["body_head_300"] = text[:300]
                payload = None
                if kind == "api":
                    try:
                        payload = r.json()
                    except Exception:
                        payload = None
                verdict, reason = classify(r.status_code, text, kind, payload)
                rec["verdict"] = verdict
                rec["verdict_reason"] = reason
                if verdict == "HIT":
                    if kind == "html":
                        data = extract_initial_data(text)
                        toks = set()
                        if data:
                            blob = json.dumps(data, ensure_ascii=False)
                            toks.update(re.findall(r'"urlToken"\s*:\s*"([^"]+)"', blob))
                            toks.update(re.findall(r'"url_token"\s*:\s*"([^"]+)"', blob))
                        toks.update(re.findall(r"/people/([A-Za-z0-9_\-]{3,})", text))
                        rec["url_tokens"] = sorted(toks)
                    else:
                        toks, cands = parse_api_payload(payload)
                        rec["url_tokens"] = toks
                        rec["candidates"] = cands
            except requests.RequestException as e:
                rec["error"] = f"{type(e).__name__}: {e}"
                rec["verdict"] = ""
                rec["verdict_reason"] = f"请求异常：{type(e).__name__}"
            records.append(rec)
            time.sleep(INTERVAL)

    log_path = os.path.join(OUT_DIR, "search_log.json")
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump({"cookies_used": "zhihu.txt (z_c0, d_c0 present; values not logged)",
                   "interval_sec": INTERVAL, "records": records},
                  f, ensure_ascii=False, indent=2)

    from collections import Counter
    dist = Counter(r["verdict"] for r in records)
    print("WROTE", log_path)
    print("verdict distribution:", dict(dist))
    for r in records:
        print(f"{r['keyword']:<6} {r['entry']:<13} status={r['http_status']} "
              f"verdict={r['verdict']:<13} n={len(r['url_tokens'])} err={r['error'][:50]}")

if __name__ == "__main__":
    main()
