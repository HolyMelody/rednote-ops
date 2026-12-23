# -*- coding: utf-8 -*-
"""把 today.json 合成一条可发正文。

退出码：
  0  有内容，已写入 data/pending.txt 与 data/pending.json
  3  今日无变化，不发（空正文）
  1  处理出错
子命令：
  --mark          发送成功后调用：把 pending 条目写入 seen，并刷新招聘基线
  --log-nosend    向运行日志写一条「今日无变化，未推送」
"""
import json
import sys

import common

MAX_CHARS = 900
TITLE_CLIP = 40


def clip(text: str, n: int = TITLE_CLIP) -> str:
    text = str(text or "").strip()
    return text if len(text) <= n else text[: n - 1] + "…"


def fmt_metrics(m: dict) -> str:
    parts = []
    if m.get("likes") is not None:
        parts.append(f"赞 {m['likes']}")
    if m.get("collects") is not None:
        parts.append(f"藏 {m['collects']}")
    if m.get("comments") is not None:
        parts.append(f"评 {m['comments']}")
    return " · ".join(parts)


def build_lines(today: dict):
    """按优先级生成正文行；返回 (lines, total_count)。"""
    items = today.get("items", [])
    site_changes = today.get("siteChanges", [])
    jobs = today.get("jobChanges", {})
    added, removed = jobs.get("added", []), jobs.get("removed", [])

    lines = []
    n = len(items) + len(site_changes) + len(added) + len(removed)

    wx = [i for i in items if i["source"] == "公众号"]
    xhs = [i for i in items if i["source"] == "小红书"]
    other = [i for i in items if i["source"] not in ("公众号", "小红书")]

    if wx:
        body = "；".join(f"{clip(i['title'])}" + (f"｜{i['account']}" if i.get("account") else "")
                         for i in wx)
        lines.append(f"· 公众号：{len(wx)} 篇（{body}）")
    if xhs:
        body = "；".join(
            f"{clip(i['title'])}" + (f" {fmt_metrics(i['metrics'])}" if fmt_metrics(i['metrics']) else "")
            for i in xhs)
        lines.append(f"· 小红书：{len(xhs)} 条（{body}）")
    for ch in site_changes:
        lines.append(f"· 站点：{ch['site']} {ch['fieldLabel']}「{clip(str(ch['old']), 30)}」"
                     f"→「{clip(str(ch['new']), 30)}」")
    if added:
        body = "；".join(f"{clip(j['title'])}" + (f"（{j['city']}）" if j.get("city") else "")
                         for j in added)
        lines.append(f"· 招聘：新增 {len(added)} 条（{body}）")
    if removed:
        body = "；".join(clip(j["title"]) for j in removed)
        lines.append(f"· 招聘：下线 {len(removed)} 条（{body}）")
    for i in other:
        lines.append(f"· {i['source']}：{clip(i['title'])}")

    return lines, n


def compose_text(today: dict) -> str:
    lines, n = build_lines(today)
    if n == 0:
        return ""
    header = f"【流量蜂竞品日报 {today['date']}】新增 {n} 条"
    evidence = f"证据：{common.TODAY_FILE}"

    # 截断：先保头部与高优先级段落，超出预算逐项丢弃并标注
    budget = MAX_CHARS - len(header) - len(evidence) - 6
    kept, used = [], 0
    truncated = False
    for line in lines:
        if used + len(line) > budget:
            truncated = True
            break
        kept.append(line)
        used += len(line)
    body = "\n".join(kept)
    suffix = "\n（已截断）" if truncated else ""
    return f"{header}\n{body}{suffix}\n{evidence}"


def cmd_default() -> int:
    today = common.load_json(common.TODAY_FILE, {})
    if not today:
        common.log_line("today.json 缺失或为空，按无变化处理")
        return 3

    # 防御性去重：已在 seen 中的条目不计入
    seen = common.load_seen()["seen"]
    today["items"] = [i for i in today.get("items", []) if i["key"] not in seen]
    today["siteChanges"] = [c for c in today.get("siteChanges", []) if c["key"] not in seen]
    today["jobChanges"]["added"] = [j for j in today["jobChanges"].get("added", [])
                                    if j["key"] not in seen]
    today["jobChanges"]["removed"] = [j for j in today["jobChanges"].get("removed", [])
                                      if j["key"] not in seen]

    text = compose_text(today)
    if not text:
        return 3

    pending = {
        "date": today["date"],
        "keys": [i["key"] for i in today["items"]]
        + [c["key"] for c in today["siteChanges"]]
        + [j["key"] for j in today["jobChanges"]["added"]]
        + [j["key"] for j in today["jobChanges"]["removed"]],
        "jobCurrentIds": today.get("meta", {}).get("jobCurrentIds", []),
    }
    common.save_json(common.PENDING_JSON, pending)
    common.PENDING_TXT.write_text(text, encoding="utf-8")
    print(text)
    common.log_line(f"compose 完成：待发条目 {len(pending['keys'])}，正文 {len(text)} 字")
    return 0


def cmd_mark() -> int:
    pending = common.load_json(common.PENDING_JSON, {"keys": []})
    seen_doc = common.load_seen()
    seen = seen_doc["seen"]
    stamp = common.now_iso()
    for key in pending.get("keys", []):
        seen.setdefault(key, {"firstSeen": stamp})
    common.save_seen(seen_doc)
    if pending.get("jobCurrentIds"):
        common.save_job_baseline(pending["jobCurrentIds"])
    common.log_line(f"mark 完成：已记录 {len(pending.get('keys', []))} 个条目为已推送")
    return 0


def cmd_log_nosend() -> int:
    common.log_line("今日无变化，未推送")
    return 0


def main() -> int:
    if "--mark" in sys.argv:
        return cmd_mark()
    if "--log-nosend" in sys.argv:
        return cmd_log_nosend()
    return cmd_default()


if __name__ == "__main__":
    raise SystemExit(main())
