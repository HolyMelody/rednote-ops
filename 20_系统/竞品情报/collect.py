# -*- coding: utf-8 -*-
"""采集四路输入（公众号 / 小红书 / 招聘 / 站点快照），产出 data/today.json。

约束：
- 输入文件缺失按「无数据」处理，不报错退出；
- 站点每站仅 1 次请求，两站间隔 ≥5 秒，不登录、不抓付费内容；
- 已推送过的条目（state/seen.json）不进入今日清单。
"""
import json
import re
import time
import urllib.error
import urllib.request

import common

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
      "AppleWebKit/537.36 (KHTML, like Gecko) RedNoteOps-Intel")

TITLE_RE = re.compile(r"<title>(.*?)</title>", re.I | re.S)
BEIAN_RE = re.compile(r"[^\s<>（）()]*(?:ICP备|蜀ICP备)[0-9A-Za-z\-号]+")
H1_RE = re.compile(r"<h1[^>]*>(.*?)</h1>", re.I | re.S)
OG_DESC_RE = re.compile(r'<meta[^>]+property=["\']og:description["\'][^>]+content=["\'](.*?)["\']', re.I)
VERSION_RE = re.compile(r'"version"\s*:\s*"([^"]+)"')
TAG_RE = re.compile(r"<[^>]+>")


def _clean(text: str) -> str:
    text = TAG_RE.sub("", text or "")
    return re.sub(r"\s+", " ", text).strip()


def _fetch_site(target: dict) -> dict:
    """单站一次只读请求；任何异常都落到 error 字段，不抛出去。"""
    record = {
        "url": target["url"], "reachable": False, "status": None,
        "title": None, "beian": None, "keyCopy": None,
        "version": None, "error": None,
    }
    req = urllib.request.Request(target["url"], headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            body = resp.read(200_000).decode("utf-8", errors="replace")
            record["status"] = resp.status
            record["reachable"] = 200 <= resp.status < 500
        m = TITLE_RE.search(body)
        if m:
            record["title"] = _clean(m.group(1))[:120]
        m = BEIAN_RE.search(body)
        if m:
            record["beian"] = m.group(0)
        m = OG_DESC_RE.search(body) or H1_RE.search(body)
        if m:
            record["keyCopy"] = _clean(m.group(1))[:200]
        m = VERSION_RE.search(body)
        if m:
            record["version"] = m.group(1)
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as exc:
        record["error"] = f"{type(exc).__name__}: {exc}"[:200]
    return record


def previous_snapshot(today: str):
    """取上一份站点快照（排除今日）。"""
    if not common.SNAP_DIR.exists():
        return None
    candidates = [p for p in common.SNAP_DIR.glob("*.json") if p.stem != today]
    if not candidates:
        return None
    candidates.sort(key=lambda p: p.stem)
    prev = common.load_json(candidates[-1], None)
    return prev if isinstance(prev, dict) else None


def collect_sites():
    """抓两站、存今日快照、与上一份比对；返回 (changes, snapshot_meta)。"""
    sites = {}
    changes = []
    for idx, target in enumerate(common.SITE_TARGETS):
        if idx > 0:
            time.sleep(5)  # 两站间隔 ≥5 秒
        sites[target["key"]] = _fetch_site(target)

    prev = previous_snapshot(common.today_str())
    prev_sites = (prev or {}).get("sites", {})

    field_label = {"title": "标题", "beian": "备案号", "keyCopy": "关键文案",
                   "status": "HTTP状态", "reachable": "可达性", "version": "版本"}
    for key, rec in sites.items():
        old = prev_sites.get(key, {})
        for field in ("title", "beian", "keyCopy", "status", "reachable", "version"):
            ov, nv = old.get(field), rec.get(field)
            if ov is not None and ov != nv:
                changes.append({
                    "key": f"sitechange:{key}:{field}:{ov}->{nv}",
                    "site": key, "field": field,
                    "fieldLabel": field_label[field], "old": ov, "new": nv,
                })

    snapshot = {"date": common.today_str(), "fetchedAt": common.now_iso(), "sites": sites}
    common.save_json(common.SNAP_DIR / f"{common.today_str()}.json", snapshot)
    return changes, snapshot


def collect_wechat(seen: dict, items: list, meta: dict):
    src = common.INPUTS["wechat"]
    if not src.exists():
        meta["wechatMissing"] = True
        return
    data = common.load_json(src, {})
    meta["wechatStatus"] = (data.get("meta") or {}).get("status")
    for a in data.get("articles", []) or []:
        aid = str(a.get("id"))
        key = f"wechat:{aid}"
        if key in seen:
            continue
        evidence = a.get("bodyFile") or a.get("url") or ""
        items.append({
            "source": "公众号", "key": key,
            "title": a.get("title") or "(无标题)", "url": a.get("url") or "",
            "time": a.get("publishTime") or "", "evidence": str(evidence),
            "account": a.get("account") or "", "metrics": {}, "test": False,
        })


def collect_xhs(seen: dict, items: list, meta: dict):
    src = common.INPUTS["xhs"]
    if not src.exists():
        meta["xhsMissing"] = True
        return
    data = common.load_json(src, {})
    for n in data.get("notes", []) or []:
        nid = str(n.get("id"))
        key = f"xhs:{nid}"
        if key in seen:
            continue
        items.append({
            "source": "小红书", "key": key,
            "title": n.get("title") or "(无标题)", "url": n.get("url") or "",
            "time": n.get("publishTime") or "", "evidence": src.name,
            "author": n.get("author") or "",
            "metrics": {
                "likes": n.get("likes"), "collects": n.get("collects"),
                "comments": n.get("comments"), "type": n.get("type"),
            }, "test": False,
        })


def collect_jobs(seen: dict, job_changes: dict, meta: dict):
    src = common.INPUTS["jobs"]
    baseline = common.load_job_baseline()["ids"]
    baseline_set = set(baseline)
    if not src.exists():
        meta["jobsMissing"] = True
        job_changes["added"], job_changes["removed"] = [], []
        return
    data = common.load_json(src, {})
    current = {str(j.get("id")): j for j in data.get("jobs", []) or [] if j.get("id") is not None}
    current_set = set(current)
    added = []
    for jid in sorted(current_set - baseline_set):
        key = f"job:{jid}"
        if key in seen:
            continue
        j = current[jid]
        added.append({
            "key": key, "id": jid, "title": j.get("title") or "(无标题)",
            "city": j.get("city") or "", "url": j.get("url") or "",
            "time": j.get("updateTime") or "",
        })
    removed = []
    for jid in sorted(baseline_set - current_set):
        key = f"job-off:{jid}"
        if key in seen:
            continue
        removed.append({"key": key, "id": jid, "title": f"招聘职位 {jid} 下线"})
    job_changes["added"], job_changes["removed"] = added, removed
    meta["jobCurrentIds"] = sorted(current_set)


def collect_inbox(seen: dict, items: list, meta: dict):
    """本地人工投入口（data/inbox.json），用于临时测试；条目须标注 test。"""
    if not common.INBOX_FILE.exists():
        return
    data = common.load_json(common.INBOX_FILE, {"items": []})
    for it in data.get("items", []) or []:
        key = str(it.get("key") or f"inbox:{it.get('id')}")
        if key in seen:
            continue
        items.append({
            "source": str(it.get("source") or "本地投入"), "key": key,
            "title": it.get("title") or "(无标题)", "url": it.get("url") or "",
            "time": it.get("time") or "", "evidence": "data/inbox.json",
            "account": it.get("account") or "", "metrics": it.get("metrics") or {},
            "test": bool(it.get("test", True)),
        })
    meta["inboxUsed"] = True


def main():
    common.ensure_dirs()
    seen = common.load_seen()["seen"]
    items, site_changes, job_changes = [], [], {"added": [], "removed": []}
    meta = {}

    collect_wechat(seen, items, meta)
    collect_xhs(seen, items, meta)
    collect_jobs(seen, job_changes, meta)
    site_changes, snapshot = collect_sites()
    collect_inbox(seen, items, meta)

    today = {
        "date": common.today_str(), "generatedAt": common.now_iso(),
        "items": items, "siteChanges": site_changes,
        "jobChanges": job_changes, "meta": meta,
    }
    common.save_json(common.TODAY_FILE, today)

    print(f"collect: 公众号 {sum(1 for i in items if i['source']=='公众号')} 篇, "
          f"小红书 {sum(1 for i in items if i['source']=='小红书')} 条, "
          f"站点变更 {len(site_changes)} 项, "
          f"招聘新增 {len(job_changes['added'])} / 下线 {len(job_changes['removed'])}")
    for site, rec in snapshot["sites"].items():
        print(f"  站点 {site}: status={rec['status']} reachable={rec['reachable']}"
              + (f" error={rec['error']}" if rec["error"] else ""))
    common.log_line(f"collect 完成：条目 {len(items)}，站点变更 {len(site_changes)}，"
                    f"招聘新增 {len(job_changes['added'])}，下线 {len(job_changes['removed'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
