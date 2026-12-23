#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""朋友圈截图批量 OCR（mediakit image-ocr）→ 每屏按 y 坐标重排成文本行。

只做"图 → 文本行"这一步，不做任何内容判断。判断在人工/上层合并环节完成。

用法::

    python ocr_moments.py                       # 默认扫描 C:\\Users\\xyh\\.rn-ops\\moments
    python ocr_moments.py --dir <图目录> --out <缓存目录>
    python ocr_moments.py --only 001 002        # 只跑指定序号

输出:
    <out>/<序号>.json   每屏一块：{file, blocks, lines, error}
    <out>/_index.json   序号 -> 行数 / 首行 / 错误
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_DIR = r"C:\Users\xyh\.rn-ops\moments"
DEFAULT_OUT = r"D:\RedNoteOps\30_数据\人物素材\_raw\ocr_cache"
LINE_TOL = 14  # 同一文本行的 y 容差（px）


def run_ocr(path: Path) -> tuple[list, str]:
    """调 mediakit image-ocr，返回 (blocks, error)。"""
    cmd = ["mediakit-cli", "image", "image-ocr", "--image-url", str(path)]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=180)
    except subprocess.TimeoutExpired:
        return [], "timeout"
    raw = (p.stdout or "").strip()
    if not raw:
        return [], f"empty stdout (rc={p.returncode}) {(p.stderr or '')[:200]}"
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        m = re.search(r"\{[\s\S]*\}", raw)
        if not m:
            return [], f"no json in stdout: {raw[:200]}"
        try:
            data = json.loads(m.group(0))
        except json.JSONDecodeError as exc:
            return [], f"json err: {exc}"
    blocks = data.get("ocr_result") or []
    if not blocks and data.get("error"):
        return [], f"api error: {data.get('error')}"
    return blocks, ""


def to_lines(blocks: list) -> list[str]:
    """按 y 聚类成行，行内按 x 排序。"""
    items = []
    for b in blocks:
        c = (b.get("content") or "").strip()
        if not c:
            continue
        items.append((float(b.get("top_left_y", 0)), float(b.get("top_left_x", 0)), c))
    items.sort(key=lambda t: (t[0], t[1]))
    lines, cur, cur_y = [], [], None
    for y, x, c in items:
        if cur_y is None or abs(y - cur_y) <= LINE_TOL:
            cur.append((x, c))
            cur_y = y if cur_y is None else cur_y
        else:
            cur.sort(key=lambda t: t[0])
            lines.append(" ".join(t[1] for t in cur))
            cur, cur_y = [(x, c)], y
    if cur:
        cur.sort(key=lambda t: t[0])
        lines.append(" ".join(t[1] for t in cur))
    return lines


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=DEFAULT_DIR)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--only", nargs="*", default=None, help="只跑这些序号，如 001 002")
    args = ap.parse_args(argv)

    src = Path(args.dir)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if not src.exists():
        print(f"图目录不存在: {src}", file=sys.stderr)
        return 2

    pngs = sorted(p for p in src.glob("*.png"))
    if args.only:
        keep = set(args.only)
        pngs = [p for p in pngs if p.stem in keep]
    if not pngs:
        print(f"{src} 里没有 PNG，先等截图落盘。")
        return 0

    index = {}
    if (out / "_index.json").exists():
        try:
            index = json.loads((out / "_index.json").read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            index = {}

    for p in pngs:
        blocks, err = run_ocr(p)
        lines = to_lines(blocks)
        rec = {"file": str(p), "blocks": len(blocks), "lines": lines, "error": err}
        (out / f"{p.stem}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
        index[p.stem] = {
            "lines": len(lines),
            "first": lines[0] if lines else "",
            "error": err,
        }
        flag = "ERR " if err else "ok  "
        print(f"{flag}{p.stem}  {len(blocks):3d} blocks  {len(lines):2d} lines  {lines[0][:40] if lines else ''}")

    (out / "_index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    bad = [k for k, v in index.items() if v.get("error")]
    print(f"\n完成 {len(pngs)} 张，失败 {len(bad)} 张" + (f"：{bad}" if bad else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
