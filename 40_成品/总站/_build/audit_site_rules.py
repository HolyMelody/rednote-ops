#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""站点上线前硬规则审计（机器可判，只读）

依据 `10_规范/03_竞品情报作业.md` §10.6.3 / §10.6.4 与 `progress.md` §12/§13 立的口径，
把「能不能上线」里可机器判定的部分固化成一个闸门。判不了的（审美、卖相、内容对不对）
一律不判，交人。

用法（在 `40_成品/总站` 下）：
    python -B -X utf8 _build/audit_site_rules.py                 # 审 _deploy/index.html、index.new.html
    python -B -X utf8 _build/audit_site_rules.py --target _deploy/index.html
    python -B -X utf8 _build/audit_site_rules.py --url https://... # 追加审线上页
    python -B -X utf8 _build/audit_site_rules.py --json

退出码：全部通过 0；任一 R 项失败 1；文件缺失 2。
任何一项都不打印凭据值，只报命中项名与计数。
"""
import argparse
import io
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SITE_DIR = os.path.dirname(HERE)                     # 40_成品/总站
ROOT = os.path.dirname(os.path.dirname(SITE_DIR))    # D:/RedNoteOps
PW_FILE = os.path.join(ROOT, "10_规范", "站点密码.txt")
WEBHOOK = os.path.expanduser(r"~\.rn-ops\webhook.json")
COOKIE = os.path.expanduser(r"~\.rn-ops\xhs-cookie.txt")

DEFAULT_TARGETS = [os.path.join(SITE_DIR, "_deploy", "index.html"),
                   os.path.join(SITE_DIR, "index.new.html")]

SUBRES = [
    ("script_src", re.compile(r"<script[^>]+src\s*=\s*[\"']([^\"']+)[\"']", re.I)),
    ("link_href", re.compile(r"<link[^>]+href\s*=\s*[\"']([^\"']+)[\"']", re.I)),
    ("img_src", re.compile(r"<img[^>]+src\s*=\s*[\"']([^\"']+)[\"']", re.I)),
    ("iframe_src", re.compile(r"<iframe[^>]+src\s*=\s*[\"']([^\"']+)[\"']", re.I)),
    ("css_url", re.compile(r"url\(\s*[\"']?([^)\"']+)[\"']?\s*\)", re.I)),
    ("css_import", re.compile(r"@import\s+(?:url\()?[\"']([^\"']+)", re.I)),
    ("js_fetch", re.compile(r"fetch\s*\(\s*[\"'`]([^\"'`]+)", re.I)),
    ("js_xhr_open", re.compile(r"\.open\s*\(\s*[\"'](?:GET|POST)[\"']\s*,\s*[\"'`]([^\"'`]+)", re.I)),
    ("js_import", re.compile(r"import\s*\(\s*[\"'`]([^\"'`]+)", re.I)),
]
ANCHOR = re.compile(r"<a[^>]+href\s*=\s*[\"']([^\"']+)[\"']", re.I)
LEGACY = ["holymelody", "xyh0817"]   # 旧品牌名 / 公开账号名，一律不得出现在站点外壳

# 平台（豆包 app 外框）自己注入的第三方子资源。审线上页面时这些不算我方产物违规：
# 我方产物是单文件 HTML，外框的 APM/图标/评论区由平台拼在外面，改不了也不该由本站负责。
PLATFORM_HOSTS = ("lf3-short.ibytedapm.com", "lf3-static.bytednsdoc.com",
                  "lf-cdn-tos.bytescm.com", "comment.doubao.link", "lf1-cdn-tos.bytegoofy.com")


def is_platform_ref(u):
    low = (u or "").lower()
    return any(h in low for h in PLATFORM_HOSTS)


def read_text(path):
    if path.startswith("http"):
        req = urllib.request.Request(path, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode("utf-8", "replace")
    with io.open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def collect_credentials():
    """只用于子串比对，绝不打印。"""
    vals = {}
    try:
        with io.open(PW_FILE, "r", encoding="utf-8") as f:
            pw = f.read().strip().splitlines()[0].strip()
        if pw:
            vals["site_password"] = pw
    except Exception:
        pass
    try:
        with io.open(WEBHOOK, "r", encoding="utf-8") as f:
            for k, v in json.load(f).items():
                if isinstance(v, str) and len(v) > 12:
                    vals["webhook_" + k] = v
    except Exception:
        pass
    try:
        with io.open(COOKIE, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.rstrip("\n")
                if not line.strip() or line.startswith("#"):
                    continue
                parts = line.split("\t")
                if len(parts) >= 7 and len(parts[6].strip()) >= 16:
                    vals["xhs_cookie_value"] = parts[6].strip()
                    break
    except Exception:
        pass
    return vals


def is_local_ref(u):
    u = (u or "").strip().lower()
    if not u:
        return True
    if u.startswith(("data:", "blob:", "#", "javascript:", "mailto:")):
        return True
    return not u.startswith(("http://", "https://", "//"))


def audit(txt, label, creds, is_url=False):
    res = {"target": label, "bytes": len(txt.encode("utf-8"))}

    iters = sorted({int(v) for v in
                    re.findall(r"iterations\s*:\s*(\d+)", txt) + re.findall(r"\bITER\s*=\s*(\d+)", txt)})
    r1 = {
        "pbkdf2_sha256": bool(re.search(r'hash\s*:\s*"SHA-256"', txt)),
        "iterations_found": iters,
        "iterations_ok": bool(iters) and min(iters) >= 150000,
        "aes_gcm_256": bool(re.search(r'name\s*:\s*"AES-GCM"\s*,\s*length\s*:\s*256', txt)),
        "native_webcrypto": "crypto.subtle" in txt,
    }
    r1["pass"] = all([r1["pbkdf2_sha256"], r1["iterations_ok"], r1["aes_gcm_256"], r1["native_webcrypto"]])
    res["R1_加密口径"] = r1

    ext = {}
    platform = []
    for name, rx in SUBRES:
        hits = [m for m in rx.findall(txt) if not is_local_ref(m)]
        if is_url:
            hits, plat = [h for h in hits if not is_platform_ref(h)], [h for h in hits if is_platform_ref(h)]
            platform.extend(plat)
        if hits:
            ext[name] = sorted(set(hits))[:5]
    anchors = sorted({a for a in ANCHOR.findall(txt)
                      if a.lower().startswith(("http://", "https://", "//"))})
    res["R2_零第三方子资源"] = {"external_subresources": ext, "pass": not ext,
                                "external_anchor_links": anchors,
                                "platform_injected": sorted(set(platform))[:6] if is_url else [],
                                "note": "锚点是用户点击才跳转的外链，不计入运行时请求；飞书入口卡属 §10.6.2 设计；"
                                        "线上页的 platform_injected 是豆包外框注入，不在本产物内"}

    m = re.search(r'<meta[^>]+name=["\']robots["\'][^>]*>', txt, re.I)
    res["R3_noindex"] = {"robots_meta": m.group(0) if m else None,
                         "pass": bool(m and re.search(r"noindex", m.group(0), re.I))}

    hits = [k for k, v in creds.items() if v and v in txt]
    res["R4_凭据字面值"] = {"credential_hits": hits, "pass": not hits}

    low = txt.lower()
    legacy_hits = {s: low.count(s) for s in LEGACY if low.count(s)}
    res["R5_旧品牌与账号名"] = {"legacy_hits": legacy_hits, "pass": not legacy_hits}

    res["R6_结构"] = {"has_cipher_payload": bool(re.search(r"id=[\"'][^\"']*(gate|lock|pw)[^\"']*[\"']", txt, re.I)),
                      "has_nav": "nav" in txt, "hash_links": len(re.findall(r'href=["\']#/', txt)),
                      "pass": True}
    res["pass"] = all(res[k]["pass"] for k in
                      ("R1_加密口径", "R2_零第三方子资源", "R3_noindex", "R4_凭据字面值",
                       "R5_旧品牌与账号名", "R6_结构"))
    return res


def main():
    ap = argparse.ArgumentParser(description="站点上线前硬规则审计（R1~R6）")
    ap.add_argument("--target", action="append", default=None,
                    help="要审的文件路径或 http(s) URL，可重复；默认 _deploy/index.html 与 index.new.html")
    ap.add_argument("--url", default=None, help="追加审计线上地址")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    a = ap.parse_args()

    targets = list(a.target or DEFAULT_TARGETS)
    if a.url:
        targets.append(a.url)

    creds = collect_credentials()
    results, missing = [], 0
    for t in targets:
        if not t.startswith("http") and not os.path.exists(t):
            results.append({"target": os.path.relpath(t, SITE_DIR) if t.startswith(SITE_DIR) else t,
                            "error": "missing"})
            missing += 1
            continue
        if t.startswith("http"):
            label = t
        else:
            try:
                label = os.path.relpath(t, ROOT)
            except ValueError:      # 跨盘符（预览文件落在 C: 时）保留绝对路径，不抛错
                label = t
        try:
            txt = read_text(t)
        except Exception as e:
            results.append({"target": label, "error": type(e).__name__ + ": " + str(e)[:120]})
            missing += 1
            continue
        results.append(audit(txt, label, creds, is_url=t.startswith("http")))

    overall = all(r.get("pass") and not r.get("error") for r in results)
    out = {"credential_keys_checked": sorted(creds.keys()), "overall_pass": overall, "results": results}

    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print("凭据比对项：%s" % ", ".join(sorted(creds.keys())))
        for r in results:
            if r.get("error"):
                print("[SKIP] %s -> %s" % (r["target"], r["error"]))
                continue
            print("[%s] %s (%d B)" % ("PASS" if r["pass"] else "FAIL", r["target"], r["bytes"]))
            for k in ("R1_加密口径", "R2_零第三方子资源", "R3_noindex", "R4_凭据字面值",
                      "R5_旧品牌与账号名", "R6_结构"):
                v = dict(r[k])
                flag = v.pop("pass")
                print("   %-18s %s  %s" % (k, "PASS" if flag else "FAIL",
                                           json.dumps(v, ensure_ascii=False)[:160]))
        print("总判定：%s" % ("PASS" if overall else "FAIL"))

    if not overall:
        return 1
    return 2 if missing and missing == len(targets) else 0


if __name__ == "__main__":
    sys.exit(main())
