#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""朋友圈截图 → 按左右分栏还原「日期锚点 + 正文行」的结构。

微信朋友圈版式：左侧窄列放日期（如「18 12月」「昨天」），右侧宽列放正文/卡片。
本脚本用 OCR 的坐标把两列拆开，日期锚点向下管辖到下一个锚点为止。

缓存 blocks（含坐标）到 <cache>/blocks.json，重跑不重复调 API。

用法:
    python parse_moments.py                 # 全量
    python parse_moments.py --redo          # 强制重新 OCR
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

MOMENTS = Path(r"C:\Users\xyh\.rn-ops\moments")
CACHE = Path(r"D:\RedNoteOps\30_数据\人物素材\_raw\ocr_cache")
BLOCKS = CACHE / "blocks.json"
LINE_TOL = 16
DATE_COL_X = 320  # px，小于此宽度视为左列日期
DATE_RE = re.compile(r"^(昨天|前天|今天|\d{1,2}\s*\d{1,2}月|\d{1,2}月|\d{1,2}/\d{1,2})")


def ocr(path: Path) -> list:
    cmd = ["mediakit-cli", "image", "image-ocr", "--image-url", str(path)]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=180)
    raw = (p.stdout or "").strip()
    m = re.search(r"\{[\s\S]*\}", raw)
    if not m:
        return []
    try:
        data = json.loads(m.group(0))
    except json.JSONDecodeError:
        return []
    return data.get("ocr_result") or []


def group_rows(blocks: list) -> list[tuple[float, str, float]]:
    """返回 [(y, 合并文本, 最小x)]，同 y 的行内按 x 拼。"""
    items = []
    for b in blocks:
        c = (b.get("content") or "").strip()
        if not c:
            continue
        items.append((float(b.get("top_left_y", 0)), float(b.get("top_left_x", 0)), c))
    items.sort(key=lambda t: (t[0], t[1]))

    rows, cur, base = [], [], None
    for y, x, c in items:
        if base is None or abs(y - base) <= LINE_TOL:
            cur.append((x, c))
            base = y if base is None else base
        else:
            cur.sort(key=lambda t: t[0])
            rows.append((base, " ".join(t[1] for t in cur), cur[0][0]))
            cur, base = [(x, c)], y
    if cur:
        cur.sort(key=lambda t: t[0])
        rows.append((base, " ".join(t[1] for t in cur), cur[0][0]))
    return rows


def split_cols(rows: list) -> tuple[list, list]:
    dates, body = [], []
    for y, text, x in rows:
        if x < DATE_COL_X and DATE_RE.match(text.replace(" ", "")):
            dates.append((y, text.replace(" ", "")))
        elif x >= DATE_COL_X * 0.8:
            body.append((y, text))
    return dates, body


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--redo", action="store_true")
    args = ap.parse_args(argv)

    pngs = sorted(p for p in MOMENTS.glob("*.png") if p.stem != "018")
    cache = {}
    if BLOCKS.exists() and not args.redo:
        cache = json.loads(BLOCKS.read_text(encoding="utf-8"))

    for p in pngs:
        if p.stem not in cache:
            blocks = ocr(p)
            cache[p.stem] = blocks
            print(f"OCR {p.stem}: {len(blocks)} blocks")
    BLOCKS.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")

    for p in pngs:
        rows = group_rows(cache.get(p.stem, []))
        dates, body = split_cols(rows)
        print(f"\n===== {p.stem} =====")
        print("  日期锚点:", [d[1] for d in dates] or "（无）")
        for y, t in body:
            print(f"   {int(y):4d} | {t}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
