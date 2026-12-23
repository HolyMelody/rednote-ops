#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ocr_dynamics.py — 朋友圈 / QQ 空间截图批量 OCR 转文字表

链路：扫描指定目录下的图片 → 逐张调用 mediakit-cli image image-ocr →
      按版式把文字块拼成正文 → 输出 Markdown 表（日期 / 正文 / 图片描述 / 互动数 /
      线索·金额 / 校对状态）。

特性：
  * 断点续跑：每张图对应一个同名 .json 缓存；缓存存在、状态正常且文件哈希一致时跳过 OCR。
  * 按文件名（自然序）排序，输出顺序可复现。
  * 识别失败的行字段留空，校对状态标记「待人工校对」，不编造任何数字或文字。
  * 金额只进入「线索·金额（口径不明，不可当营收或利润）」一列；脚本不把金额归类为
    收入、利润、营收或 GMV。

仅处理用户本人截好的图；不登录微信 / QQ，不抓取私密内容。

用法示例（Git Bash / PowerShell 均可）：
  python ocr_dynamics.py --src "D:\\RedNoteOps\\30_数据\\人物素材\\朋友圈"
  python ocr_dynamics.py --src "D:\\RedNoteOps\\30_数据\\人物素材\\朋友圈" \
      --src "D:\\RedNoteOps\\30_数据\\人物素材\\QQ空间" \
      --out "D:\\RedNoteOps\\30_数据\\人物素材\\_raw\\朋友圈与QQ空间_OCR结果.md"
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

# ----------------------------------------------------------------------------
# 常量
# ----------------------------------------------------------------------------

IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".tiff", ".bmp", ".heic"}
CLI_BIN = "mediakit-cli"
CLI_TIMEOUT = 180  # 单张超时秒数

# 本机代理回退：系统 IE 代理为 127.0.0.1:7890，Go 版 CLI 不读 IE 设置，
# 环境变量未给代理时回退到该本地端口；--no-proxy 可关闭。
FALLBACK_PROXY = "http://127.0.0.1:7890"

BASE_DIR = Path(r"D:\RedNoteOps\30_数据\人物素材")
DEFAULT_SRC = [BASE_DIR / "朋友圈", BASE_DIR / "QQ空间"]
DEFAULT_OUT = BASE_DIR / "_raw" / "朋友圈与QQ空间_OCR结果.md"
DEFAULT_CACHE = BASE_DIR / "_raw" / "ocr_cache"

# 日期：2026年12月15日 18:54 / 2026-10-29 / 2026/10/29
DATE_RE = re.compile(
    r"(20\d{2})\s*[年/\-]\s*(\d{1,2})\s*[月/\-]\s*(\d{1,2})\s*日?"
    r"((?:\s*\d{1,2}[:：]\d{2}(?:[:：]\d{2})?)?)"
)
# 文件名内嵌日期：朋友圈_2026-10-29_001.png
FNAME_DATE_RE = re.compile(r"(20\d{2}-\d{2}-\d{2})")

# 互动数：阅读 / 赞 / 转发 / 收藏 / 评论 / 朋友转发 / 朋友关注
INTERACT_PATTERNS = [
    ("阅读", re.compile(r"阅读\s*\d+")),
    ("赞", re.compile(r"点赞\s*\d+|赞\s*\d+")),
    ("转发", re.compile(r"(?:转发|分享)\s*\d+")),
    ("收藏", re.compile(r"收藏\s*\d+")),
    ("评论", re.compile(r"(?:评论|留言)\s*\d+")),
    ("朋友转发", re.compile(r"\d+\s*个朋友转发")),
    ("朋友关注", re.compile(r"\d+\s*个朋友关注")),
]

# 金额线索：带货币符号 / 千分位 / 两位小数 / 元块 标记的数
MONEY_RE = re.compile(
    r"(?:¥|￥)\s*\d[\d,]*(?:\.\d{1,2})?"
    r"|\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?"
    r"|\d+\.\d{2}\s*(?:元|块|RMB|rmb)"
)

PENDING = "待人工校对"
IMG_DESC_PLACEHOLDER = "（截图含配图，OCR 未提取画面内容，待人工标注）"


# ----------------------------------------------------------------------------
# 工具函数
# ----------------------------------------------------------------------------

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def natural_key(name: str):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", name)]


def collect_images(src_dirs):
    images = []
    for d in src_dirs:
        if not d.exists():
            continue
        for p in sorted(d.rglob("*"), key=lambda x: natural_key(x.name)):
            if p.is_file() and p.suffix.lower() in IMG_EXTS:
                images.append(p)
    images.sort(key=lambda p: natural_key(str(p.relative_to(BASE_DIR))))
    return images


def parse_json_lenient(text: str):
    """从 CLI 输出里提取 JSON（容忍前置日志行）。"""
    if not text:
        return None
    i = text.find("{")
    if i < 0:
        return None
    try:
        return json.loads(text[i:])
    except json.JSONDecodeError:
        return None


def run_ocr(image_path: Path, env: dict):
    """调用 mediakit-cli image image-ocr，返回 dict。"""
    cmd = [CLI_BIN, "image", "image-ocr", "--image-url", str(image_path)]
    try:
        proc = subprocess.run(
            cmd, capture_output=True, text=True,
            encoding="utf-8", errors="replace", env=env, timeout=CLI_TIMEOUT,
        )
    except FileNotFoundError as e:
        return {"status": "error", "error": f"未找到 CLI：{e}"}
    except subprocess.TimeoutExpired:
        return {"status": "error", "error": f"OCR 超时（{CLI_TIMEOUT}s）"}
    except Exception as e:  # 网络 / 代理等异常一律落错，不抛断批
        return {"status": "error", "error": f"{type(e).__name__}: {e}"}

    out = proc.stdout or ""
    err = proc.stderr or ""
    data = parse_json_lenient(out)
    if data is None:
        return {"status": "error",
                "error": (err or out or "CLI 无 JSON 输出").strip()[:300]}
    if data.get("success") is False or "error" in data:
        return {"status": "error",
                "error": json.dumps(data.get("error", {}), ensure_ascii=False)[:300],
                "raw": data}
    blocks = data.get("ocr_result") or []
    return {"status": "ok", "blocks": blocks, "raw": data}


def blocks_to_lines(blocks):
    """按 y 聚成行，行内按 x 排序，返回文本行列表。"""
    rows = []
    for b in blocks:
        y = b.get("top_left_y")
        x = b.get("top_left_x")
        content = (b.get("content") or "").strip()
        if not content:
            continue
        y = float(y) if y is not None else 0.0
        x = float(x) if x is not None else 0.0
        for row in rows:
            if abs(row["y"] - y) <= 12:
                row["items"].append((x, content))
                row["y"] = (row["y"] + y) / 2
                break
        else:
            rows.append({"y": y, "items": [(x, content)]})
    rows.sort(key=lambda r: r["y"])
    lines = []
    for row in rows:
        row["items"].sort(key=lambda t: t[0])
        lines.append(" ".join(c for _, c in row["items"]))
    return lines


def extract_date(lines, filename: str) -> str:
    full = "\n".join(lines)
    m = DATE_RE.search(full)
    if m:
        y, mo, d, tm = m.groups()
        tm = tm.replace("：", ":") if tm else ""
        date_str = f"{y}-{int(mo):02d}-{int(d):02d}" + (f" {tm}" if tm else "")
        return date_str.strip()
    m = FNAME_DATE_RE.search(filename)
    if m:
        return m.group(1) + "（取自文件名）"
    return ""


def extract_interaction(full: str):
    hits = []
    for label, pat in INTERACT_PATTERNS:
        found = pat.findall(full)
        if found:
            hits.append(f"{label}：{ '、'.join(dict.fromkeys(found)) }")
    return "；".join(hits)


def extract_money(full: str):
    hits = MONEY_RE.findall(full)
    seen, out = set(), []
    for h in hits:
        h = h.strip()
        if h and h not in seen:
            seen.add(h)
            out.append(h)
    return "；".join(out)


def md_escape(text: str) -> str:
    if not text:
        return ""
    return text.replace("|", "\\|").replace("\r", "").replace("\n", "<br>")


def build_row(idx, image: Path, cache: dict, rel_path: str) -> dict:
    if cache.get("status") != "ok":
        return {
            "idx": idx, "file": rel_path, "date": "", "body": "",
            "image_desc": "", "interaction": "", "money": "",
            "status": PENDING,
            "note": cache.get("error", "识别失败"),
        }

    lines = blocks_to_lines(cache.get("blocks") or [])
    full = "\n".join(lines)
    body = "\n".join(lines)
    date = extract_date(lines, image.name)
    interaction = extract_interaction(full)
    money = extract_money(full)

    pending_fields = [not date, not body, not interaction]
    status = PENDING if any(pending_fields) else "已识别"
    return {
        "idx": idx, "file": rel_path,
        "date": date or PENDING,
        "body": body or PENDING,
        "image_desc": IMG_DESC_PLACEHOLDER,
        "interaction": interaction or PENDING,
        "money": money,  # 口径不明线索，留空表示截图未出现金额
        "status": status,
        "note": "",
    }


def render_markdown(rows, src_dirs, out_path: Path) -> str:
    now = __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = []
    lines.append("# 朋友圈 / QQ 空间截图 OCR 结果")
    lines.append("")
    lines.append(f"- 生成时间：{now}")
    lines.append(f"- 来源目录：{'; '.join(str(s) for s in src_dirs)}")
    lines.append("- 金额口径：表内「线索·金额」仅为截图中出现的数字线索，**口径不明，"
                 "不可当作收入、利润、营收或 GMV**。")
    lines.append("- 校对约定：状态为「待人工校对」的行，字段为空或不完整，须回看原图核对；"
                 "脚本不补写任何未识别到的数字。")
    lines.append("")
    lines.append("| 序号 | 截图文件 | 日期 | 正文 | 图片描述 | 互动数 | 线索·金额（口径不明，不可当营收或利润） | 校对状态 |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in rows:
        note = f"（{md_escape(r['note'])}）" if r["note"] else ""
        lines.append(
            "| {idx} | {file} | {date} | {body} | {desc} | {inter} | {money} | {status}{note} |".format(
                idx=r["idx"], file=md_escape(r["file"]), date=md_escape(r["date"]),
                body=md_escape(r["body"]), desc=md_escape(r["image_desc"]),
                inter=md_escape(r["interaction"]), money=md_escape(r["money"]),
                status=md_escape(r["status"]), note=note,
            )
        )
    lines.append("")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="朋友圈 / QQ 空间截图批量 OCR 转文字表")
    ap.add_argument("--src", action="append", type=Path,
                    help="待扫描目录，可重复传入；默认扫 朋友圈 与 QQ空间 两个目录")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT, help="输出 Markdown 路径")
    ap.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE, help="OCR 缓存目录")
    ap.add_argument("--no-proxy", action="store_true", help="不使用本地代理回退")
    args = ap.parse_args()

    src_dirs = args.src if args.src else DEFAULT_SRC
    args.cache_dir.mkdir(parents=True, exist_ok=True)

    env = dict(os.environ)
    if not args.no_proxy and not env.get("HTTPS_PROXY") and not env.get("HTTP_PROXY"):
        env["HTTPS_PROXY"] = FALLBACK_PROXY
        env["HTTP_PROXY"] = FALLBACK_PROXY

    images = collect_images(src_dirs)
    if not images:
        print("[提示] 指定目录下没有可识别的图片：" + "; ".join(str(s) for s in src_dirs))
        sys.exit(0)

    rows = []
    ok = fail = skipped = 0
    for idx, image in enumerate(images, start=1):
        rel = str(image.relative_to(BASE_DIR)) if str(image).startswith(str(BASE_DIR)) else image.name
        cache_file = args.cache_dir / (image.stem + ".ocr.json")
        digest = sha256_file(image)

        cache = None
        if cache_file.exists():
            try:
                old = json.loads(cache_file.read_text(encoding="utf-8"))
                if old.get("sha256") == digest and old.get("status") in ("ok", "error"):
                    cache = old
            except Exception:
                cache = None

        if cache is None:
            print(f"[{idx}/{len(images)}] OCR: {rel}")
            cache = run_ocr(image, env)
            cache["sha256"] = digest
            cache["source"] = rel
            cache_file.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
        else:
            skipped += 1
            print(f"[{idx}/{len(images)}] 缓存命中，跳过: {rel}")

        row = build_row(idx, image, cache, rel)
        rows.append(row)
        if row["status"] == "待人工校对":
            fail += 1
        else:
            ok += 1

    render_markdown(rows, src_dirs, args.out)
    print("-" * 60)
    print(f"完成：共 {len(images)} 张，已识别 {ok}，待人工校对 {fail}，缓存跳过 {skipped}")
    print(f"输出：{args.out}")
    print(f"缓存：{args.cache_dir}")


if __name__ == "__main__":
    main()
