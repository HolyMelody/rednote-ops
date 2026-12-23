# -*- coding: utf-8 -*-
"""扫描 视频文字稿 下的 md，解析头部元信息，生成 index.csv（可重跑）。"""
import csv, os, re

ROOT = r"D:\RedNoteOps\30_数据\人物素材\视频文字稿"
OUT = r"D:\RedNoteOps\30_数据\人物素材\index.csv"
FIELDS = ["平台", "日期", "标题", "链接", "时长", "播放/点赞", "来源文件", "转写工具", "是否校对"]

def parse(path):
    txt = open(path, encoding="utf-8").read()
    title = txt.splitlines()[0].lstrip("# ").strip() if txt else ""
    kv = {}
    for k, v in re.findall(r"^\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|\s*$", txt, re.M):
        kv[k] = v
    return {
        "平台": kv.get("平台", ""),
        "日期": kv.get("发布时间", ""),
        "标题": title,
        "链接": kv.get("链接", ""),
        "时长": kv.get("时长", ""),
        "播放/点赞": kv.get("播放 / 点赞 / 评论 / 收藏 / 弹幕") or kv.get("播放/点赞") or kv.get("播放 / 点赞") or "",
        "来源文件": os.path.relpath(path, os.path.dirname(ROOT)),
        "转写工具": kv.get("转写工具", ""),
        "是否校对": kv.get("转写时间") and "未校对" or "未校对",
    }

rows = []
for dirpath, _, files in os.walk(ROOT):
    for f in sorted(files):
        if f.lower().endswith(".md"):
            rows.append(parse(os.path.join(dirpath, f)))
rows.sort(key=lambda r: (r["平台"], r["日期"]))
with open(OUT, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=FIELDS)
    w.writeheader()
    w.writerows(rows)
print("rows", len(rows), "->", OUT)
for r in rows[:5]:
    print(r["平台"], r["日期"], r["标题"][:30])
