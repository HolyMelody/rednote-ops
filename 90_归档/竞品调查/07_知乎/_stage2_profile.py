# -*- coding: utf-8 -*-
"""Stage 2: fetch public profiles for candidate url_tokens from search_log."""
import json, os, time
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
AUTH = ["未登录", "请先登录", "40362", "10001"]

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

def classify(status, text):
    if status in (403, 429):
        return "RISK_BLOCKED", f"HTTP {status}"
    if len(text.strip()) < 30:
        return "AUTH_INVALID", f"响应体异常短（{len(text.strip())} 字符），疑似被降级"
    for m in RISK:
        if m in text:
            return "RISK_BLOCKED", f"body 命中风控标记「{m}」"
    for m in AUTH:
        if m in text:
            return "AUTH_INVALID", f"body 命中登录态标记「{m}」"
    return "OK", "正常返回"

def main():
    log = json.load(open(os.path.join(OUT_DIR, "search_log.json"), encoding="utf-8"))
    by_kw = {}
    for r in log["records"]:
        if r["entry"] not in ("api_people", "api_content"):
            continue
        for c in r.get("candidates", []):
            if c["url_token"]:
                by_kw.setdefault(r["keyword"], []).append(c)

    sess = load_cookies(COOKIE_FILE)
    profiles = []
    blocked = False
    seen = set()

    for kw, cands in by_kw.items():
        for c in cands:
            tok = c["url_token"]
            if tok in seen or blocked:
                continue
            seen.add(tok)
            url = f"https://www.zhihu.com/api/v4/members/{tok}"
            params = ("include=answer_count,articles_count,columns_count,"
                      "follower_count,following_count,description,headline,"
                      "business,locations,gender,is_org,name")
            rec = {"keyword": kw, "url_token": tok, "name": c["name"],
                   "http_status": None, "verdict": "", "verdict_reason": "",
                   "headline": "", "description": "", "business": [],
                   "locations": [], "is_org": None, "gender": None,
                   "answer_count": None, "articles_count": None,
                   "columns_count": None, "follower_count": None,
                   "following_count": None, "error": ""}
            try:
                r = sess.get(url + "?" + params, headers=HEADERS, timeout=TIMEOUT)
                rec["http_status"] = r.status_code
                v, reason = classify(r.status_code, r.text)
                rec["verdict"], rec["verdict_reason"] = v, reason
                if v in ("RISK_BLOCKED", "AUTH_INVALID"):
                    blocked = True
                else:
                    d = r.json()
                    rec["name"] = d.get("name") or rec["name"]
                    rec["headline"] = d.get("headline") or ""
                    rec["description"] = d.get("description") or ""
                    rec["business"] = [b.get("name") for b in (d.get("business") or []) if isinstance(b, dict)]
                    rec["locations"] = [b.get("name") for b in (d.get("locations") or []) if isinstance(b, dict)]
                    rec["is_org"] = d.get("is_org")
                    rec["gender"] = d.get("gender")
                    rec["answer_count"] = d.get("answer_count")
                    rec["articles_count"] = d.get("articles_count")
                    rec["columns_count"] = d.get("columns_count")
                    rec["follower_count"] = d.get("follower_count")
                    rec["following_count"] = d.get("following_count")
            except requests.RequestException as e:
                rec["error"] = f"{type(e).__name__}: {e}"
            profiles.append(rec)
            time.sleep(INTERVAL)

    out = os.path.join(OUT_DIR, "profile_raw.json")
    json.dump({"profiles": profiles}, open(out, "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("WROTE", out, "n=", len(profiles))
    for p in profiles:
        print(f"{p['keyword']:<5} {p['url_token']:<28} {str(p['name']):<14} "
              f"ans={p['answer_count']} art={p['articles_count']} fol={p['follower_count']} "
              f"status={p['http_status']} v={p['verdict']}")

if __name__ == "__main__":
    main()
