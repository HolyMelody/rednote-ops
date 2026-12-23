# -*- coding: utf-8 -*-
"""12_AI工作流取证 · 四平台 AI 工作流关键词回扫。

数据源（只读，不改动既有档案）：
  公众号 : D:\\RedNoteOps\\90_归档\\竞品调查\\03_公众号抓取\\正文\\*.md（4 篇全文）
           articles.json 内 id 5/6/7 无正文（httpStatus=None，标 NOT_FOUND）
  小红书 : 04_小红书\\notes.json（42 条标题/标签/摘要）+ _抓取\\notes_detail、yin_detail（40 份详情）
  QQ空间 : 人物素材\\QQ空间\\feeds.json（902 条 content_text/comment_texts）
  朋友圈 : 人物素材\\朋友圈\\朋友圈营销节奏.json（59 条 records 文本字段）

输出：
  03_跨平台关键词回扫\\rescan_hits.json  机读命中清单
  （markdown 摘录由本脚本之后的归档步骤生成，保证每条带平台/日期/文件/原文逐字）
"""
import glob, json, os, re, datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = r"D:\RedNoteOps"

KEYWORDS = ["codex", "chatgpt", "claude", "gemini", "cursor", "antigravity",
            "mcp", "token", "skill", "提示词", "prompt", "工作流", "自动化",
            "智能体", "agent", "一键", "批量", "deepseek", "即梦", "豆包",
            "千问", "gpt", "数字人", "模型", "ai"]

# 词条在中文上下文里的形态归并（ASR/口语同音误写）
ALIAS = {
    "codex": ["codex", "collex", "codeass"],
}

# ai 按独立词匹配，避免 air/ipad/email 类子串误报
AI_RE = re.compile(r"(?<![a-z])ai(?![a-z])", re.I)


def hit_words(text, text_lower):
    out = []
    for kw in KEYWORDS:
        if kw == "ai":
            if AI_RE.search(text):
                out.append(kw)
            continue
        variants = ALIAS.get(kw, [kw])
        if any(v in text_lower for v in variants):
            out.append(kw)
    return out


def excerpt(text, kw, span=70):
    """返回命中词前后的逐字片段；text 为原文。"""
    low = text.lower()
    if kw == "ai":
        m = AI_RE.search(text)
        idx = m.start() if m else -1
        vlen = 2
    else:
        variants = ALIAS.get(kw, [kw])
        idx = -1
        for v in variants:
            idx = low.find(v)
            if idx >= 0:
                break
        vlen = len(variants[0])
    if idx < 0:
        return text[:span * 2]
    a = max(0, idx - span)
    b = min(len(text), idx + span + vlen)
    seg = text[a:b].replace("\n", " ").strip()
    return ("…" if a > 0 else "") + seg + ("…" if b < len(text) else "")


hits = []
missing = []


def add(platform, date, source_file, entry_id, title, text, note=""):
    if not text:
        missing.append({"platform": platform, "entry_id": entry_id, "title": title,
                        "reason": "正文 NOT_FOUND（源文件无文本/接口未返回）"})
        return
    low = text.lower()
    kws = hit_words(text, low)
    if not kws:
        return
    hits.append({
        "platform": platform,
        "date": date or "",
        "source_file": source_file,
        "entry_id": entry_id or "",
        "title": title or "",
        "keywords": kws,
        "excerpt": excerpt(text, kws[0]),
        "note": note,
    })


# ---------- 1. 公众号 4 篇全文 ----------
wechat_dir = os.path.join(ROOT, r"90_归档\竞品调查\03_公众号抓取")
arts = json.load(open(os.path.join(wechat_dir, "articles.json"), encoding="utf-8"))
body_map = {}
for md in glob.glob(os.path.join(wechat_dir, "正文", "*.md")):
    body_map[os.path.basename(md)] = open(md, encoding="utf-8").read()

for a in arts["articles"]:
    body_file = a.get("bodyFile")
    if body_file and os.path.basename(body_file) in body_map:
        text = body_map[os.path.basename(body_file)]
        add("公众号", a.get("publishTime") or "", os.path.basename(body_file),
            str(a["id"]), a["title"], text, "httpStatus=%s" % a.get("httpStatus"))
    else:
        add("公众号", a.get("publishTime") or "", body_file or "无",
            str(a["id"]), a["title"], "",
            "httpStatus=%s，bodyFile=%s" % (a.get("httpStatus"), a.get("bodyFile")))

# ---------- 2. 小红书 42 条 ----------
xhs = json.load(open(os.path.join(ROOT, r"90_归档\竞品调查\04_小红书\notes.json"), encoding="utf-8"))
detail = {}
for p in glob.glob(os.path.join(ROOT, r"90_归档\竞品调查\04_小红书\_抓取\notes_detail\*.json")) + \
         glob.glob(os.path.join(ROOT, r"90_归档\竞品调查\04_小红书\_抓取\yin_detail\*.json")):
    detail[os.path.splitext(os.path.basename(p))[0]] = p

for n in xhs["notes"]:
    nid = n["note_id"]
    title = n.get("title") or ""
    head = n.get("desc_head") or ""
    tags = " ".join(n.get("tags") or [])
    body = ""
    dpath = detail.get(nid)
    if dpath:
        try:
            dd = json.load(open(dpath, encoding="utf-8"))
            m = dd.get("note", {}).get("noteDetailMap", {}).get(nid, {})
            note = m.get("note", {})
            body = note.get("desc") or ""
            if not title:
                title = note.get("title") or ""
        except Exception as e:
            body = ""
            missing.append({"platform": "小红书", "entry_id": nid, "title": title,
                            "reason": "详情解析失败: %r" % e})
    text = "\n".join(x for x in [title, tags, head, body] if x)
    src = os.path.relpath(dpath, ROOT) if dpath else "notes.json（无详情文件）"
    add("小红书", n.get("publish_date") or "", src, nid, title, text,
        "账号=%s" % n.get("account", ""))

# ---------- 3. QQ 空间 902 条 ----------
qq = json.load(open(os.path.join(ROOT, r"30_数据\人物素材\QQ空间\feeds.json"), encoding="utf-8"))
for i, f in enumerate(qq):
    text = f.get("content_text") or ""
    comments = " ".join(f.get("comment_texts") or [])
    add("QQ空间", f.get("created_time") or "", "feeds.json",
        f.get("tid") or str(i), "", (text + "\n" + comments).strip(),
        "image=%d video=%d" % (len(f.get("image_urls") or []), len(f.get("video_urls") or [])))

# ---------- 4. 朋友圈 59 条 ----------
mom = json.load(open(os.path.join(ROOT, r"30_数据\人物素材\朋友圈\朋友圈营销节奏.json"), encoding="utf-8"))
for i, r in enumerate(mom["records"]):
    text = " ".join(str(r.get(k) or "") for k in ("topic", "hook", "proof", "note", "price", "form"))
    add("朋友圈", r.get("date") or "", "朋友圈营销节奏.json",
        "frame-%s" % r.get("frame", str(i)), "", text.strip(), "")

# ---------- 汇总 ----------
by_platform = {}
for h in hits:
    by_platform[h["platform"]] = by_platform.get(h["platform"], 0) + 1

report = {
    "generatedAt": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "keywords": KEYWORDS,
    "source_counts": {
        "公众号_articles": len(arts["articles"]),
        "公众号_fulltext": sum(1 for a in arts["articles"] if a.get("bodyFile")),
        "小红书_notes": len(xhs["notes"]),
        "小红书_detail_files": len(detail),
        "QQ空间_feeds": len(qq),
        "朋友圈_records": len(mom["records"]),
    },
    "hit_counts_by_platform": by_platform,
    "total_hits": len(hits),
    "missing": missing,
    "hits": hits,
}

out = os.path.join(BASE, "03_跨平台关键词回扫", "rescan_hits.json")
json.dump(report, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({"source_counts": report["source_counts"],
                  "hit_counts": by_platform, "total": len(hits),
                  "missing": len(missing)}, ensure_ascii=False, indent=1))
print("->", out)
