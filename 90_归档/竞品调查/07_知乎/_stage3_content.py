# -*- coding: utf-8 -*-
"""Stage 3: fetch public answers/articles for people-search candidates with output.
Only people-entry candidates are deep-scraped; content-entry media accounts are excluded.
No private-life inference; hooks detected from public text only.
"""
import json, os, re, time, html
from datetime import datetime
import requests

OUT_DIR = r"D:\RedNoteOps\90_归档\竞品调查\07_知乎"
COOKIE_FILE = r"C:\Users\xyh\.rn-ops\cookies\zhihu.txt"
INTERVAL = 5.0
TIMEOUT = 20

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
HEADERS = {
    "User-Agent": UA,
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Accept-Encoding": "gzip, deflate",
    "Referer": "https://www.zhihu.com/",
}

RISK = ["unhuman", "安全验证", "captcha", "zse-ck", "你已被限制", "访问验证"]
# Auth markers only counted when present as a top-level JSON error, not as body digits.
AUTH_TEXT = ["未登录", "请先登录"]
HOOK_PATTERNS = {
    "报价/价格": [r"报价", r"多少钱", r"费用", r"价格", r"收费", r"\d+\s*元", r"\d+\s*块"],
    "限时/名额": [r"限时", r"名额", r"名额有限", r"截止", r"仅剩", r"原价", r"优惠"],
    "微信号": [r"微信", r"vx", r"VX", r"v信", r"[:：]\s*[A-Za-z0-9_-]{5,}", r"qw\d+"],
    "公众号": [r"公众号", r"微信公众号"],
    "课程/陪跑": [r"课程", r"陪跑", r"社群", r"训练营", r"报名", r"学员", r"私教"],
}
IDENTITY_TERMS = ["裴明亮", "杰尼", "流量蜂", "裴同学"]

def load_cookies(path):
    s = requests.Session()
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            p = line.split("\t")
            if len(p) >= 7:
                s.cookies.set(p[5], p[6], domain=p[0].lstrip("."), path="/")
    return s

def classify(status, text, payload=None):
    if status in (403, 429):
        return "RISK_BLOCKED", f"HTTP {status}"
    if len(text.strip()) < 30:
        return "AUTH_INVALID", f"响应体异常短（{len(text.strip())} 字符），疑似被降级"
    for m in RISK:
        if m in text:
            return "RISK_BLOCKED", f"body 命中风控标记「{m}」"
    if isinstance(payload, dict) and "error" in payload:
        return "AUTH_INVALID", f"JSON 顶层 error：{json.dumps(payload['error'], ensure_ascii=False)[:120]}"
    for m in AUTH_TEXT:
        if m in text:
            return "AUTH_INVALID", f"body 命中登录态标记「{m}」"
    return "OK", "正常返回"

TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")

def strip_html(raw):
    if not raw:
        return ""
    t = re.sub(r"<noscript>.*?</noscript>", " ", raw, flags=re.S)
    t = re.sub(r"<figure[^>]*>", " ", t)
    t = TAG_RE.sub(" ", t)
    t = html.unescape(t)
    return WS_RE.sub(" ", t).strip()

def detect_hooks(text):
    hits = []
    for label, pats in HOOK_PATTERNS.items():
        for pat in pats:
            if re.search(pat, text):
                hits.append(label)
                break
    return sorted(set(hits))

def identity_evidence(text, profile_name):
    """Cross-term mentions in public text; return list of matched terms."""
    found = [t for t in IDENTITY_TERMS if t in text]
    return found

def get_json(sess, url):
    r = sess.get(url, headers=HEADERS, timeout=TIMEOUT)
    try:
        payload = r.json()
    except Exception as e:
        payload = None
        v, reason = classify(r.status_code, r.text, None)
        if v == "OK":
            v, reason = "AUTH_INVALID", f"JSON 解析失败: {type(e).__name__}"
        return None, v, reason
    v, reason = classify(r.status_code, r.text, payload)
    return payload, v, reason

def main():
    prof = json.load(open(os.path.join(OUT_DIR, "profile_raw.json"), encoding="utf-8"))
    log = json.load(open(os.path.join(OUT_DIR, "search_log.json"), encoding="utf-8"))
    people_tokens = set()
    for r in log["records"]:
        if r["entry"] == "api_people":
            for c in r.get("candidates", []):
                if c["url_token"]:
                    people_tokens.add(c["url_token"])
    # people-entry candidates only, with any public output
    targets = [p for p in prof["profiles"]
               if p["url_token"] in people_tokens and p["verdict"] == "OK"
               and ((p["answer_count"] or 0) + (p["articles_count"] or 0)) > 0]

    sess = load_cookies(COOKIE_FILE)
    answers, articles = [], []
    blocked = False
    fetch_log = []

    for p in targets:
        if blocked:
            break
        tok = p["url_token"]
        base = f"https://www.zhihu.com/api/v4/members/{tok}"
        # ---- answers ----
        offset = 0
        stop_kind = False
        while not blocked and not stop_kind:
            url = (f"{base}/answers?include=data[*].content,voteup_count,comment_count,"
                   f"created_time,question,title,reaction&offset={offset}&limit=20")
            payload, v, reason = get_json(sess, url)
            fetch_log.append({"url_token": tok, "kind": "answers", "offset": offset,
                              "http_status": None, "verdict": v, "reason": reason})
            if v == "RISK_BLOCKED":
                blocked = True
                break
            if v != "OK":
                stop_kind = True
                break
            data = payload.get("data", [])
            for it in data:
                q = it.get("question") or {}
                qid = q.get("id")
                aid = it.get("id")
                text = strip_html(it.get("content") or "")
                like = ((it.get("reaction") or {}).get("statistics") or {}).get("like_count")
                vote = it.get("voteup_count")
                url_web = (f"https://www.zhihu.com/question/{qid}/answer/{aid}"
                           if qid and aid else it.get("url"))
                answers.append({
                    "keyword": p["keyword"], "url_token": tok, "author": p["name"],
                    "title": q.get("title") or "", "text": text,
                    "created_time": it.get("created_time"),
                    "voteup_count": vote if vote is not None else like,
                    "comment_count": it.get("comment_count"),
                    "url": url_web,
                    "hooks": detect_hooks(text),
                    "identity_terms_in_text": identity_evidence(text, p["name"]),
                })
            paging = payload.get("paging") or {}
            if paging.get("is_end") or not data:
                break
            offset += 20
            time.sleep(INTERVAL)
        time.sleep(INTERVAL)

        # ---- articles ----
        offset = 0
        stop_kind = False
        while not blocked and not stop_kind:
            url = (f"{base}/articles?include=data[*].title,content,voteup_count,comment_count,"
                   f"created_time,column&offset={offset}&limit=20")
            payload, v, reason = get_json(sess, url)
            fetch_log.append({"url_token": tok, "kind": "articles", "offset": offset,
                              "verdict": v, "reason": reason})
            if v == "RISK_BLOCKED":
                blocked = True
                break
            if v != "OK":
                stop_kind = True
                break
            data = payload.get("data", [])
            for it in data:
                text = strip_html(it.get("content") or "")
                col = it.get("column") or {}
                articles.append({
                    "keyword": p["keyword"], "url_token": tok, "author": p["name"],
                    "title": it.get("title") or "", "text": text,
                    "created_time": it.get("created_time"),
                    "voteup_count": it.get("voteup_count"),
                    "comment_count": it.get("comment_count"),
                    "url": f"https://zhuanlan.zhihu.com/p/{it.get('id')}" if it.get("id") else it.get("url"),
                    "column": col.get("title") or "",
                    "hooks": detect_hooks(text),
                    "identity_terms_in_text": identity_evidence(text, p["name"]),
                })
            paging = payload.get("paging") or {}
            if paging.get("is_end") or not data:
                break
            offset += 20
            time.sleep(INTERVAL)
        time.sleep(INTERVAL)

    json.dump(answers, open(os.path.join(OUT_DIR, "answers.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    json.dump(articles, open(os.path.join(OUT_DIR, "articles.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    json.dump({"fetch_log": fetch_log, "blocked": blocked},
              open(os.path.join(OUT_DIR, "_content_fetch_log.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(f"answers={len(answers)} articles={len(articles)} blocked={blocked}")
    # identity cross-term summary
    for a in answers + articles:
        if a["identity_terms_in_text"]:
            print("IDENTITY", a["keyword"], a["url_token"], a["author"],
                  a["identity_terms_in_text"], "|", a["title"][:30])

if __name__ == "__main__":
    main()
