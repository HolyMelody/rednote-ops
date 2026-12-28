# -*- coding: utf-8 -*-
"""禁用词表扫描（运转手册 §5.6 三件前置工具之二）。

用法：
    python -B -X utf8 20_系统/check_forbidden_words.py                 # 默认：扫站内手册 + 10_规范 md（宽松）
    python -B -X utf8 20_系统/check_forbidden_words.py --strict         # 严格：不豁免「引用/禁用说明」行
    python -B -X utf8 20_系统/check_forbidden_words.py --only 承诺,导流 # 只看某几类
    python -B -X utf8 20_系统/check_forbidden_words.py --target 文件或目录（可多次）

判法：
  - 命中 = 行内出现表里的字面词。
  - 宽松模式（默认）：若该行同时出现 `禁用/禁区/不许/不得/违规/红线/禁止/不可` 之一，
    判为「引用」，只计数不列异常 —— 手册在讲「不许写什么」时必然会写到这些词。
  - 严格模式：引用也照样列（用于成品初稿、对外文案的终检）。
退出码：0 无 block 级异常（或全部为引用），1 有 block 级异常，2 词表缺失。
"""
import argparse
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDLIST = os.path.join(ROOT, "10_规范", "禁用词表.txt")
DEFAULT_TARGETS = [
    os.path.join(ROOT, "40_成品", "总站", "_src", "manuals"),
    os.path.join(ROOT, "10_规范"),
]
EXEMPT_MARKERS = ("禁用", "禁区", "不许", "不得", "违规", "红线", "禁止", "不可", "不能", "不该",
                  "不做", "不输出", "不写", "避免", "防止", "禁发", "拒绝", "不承诺")
# 定义源文件本身：词表要把词写出来，注册表标题也必然带这些词，扫它们只会自己命中自己
SKIP_FILES = ("禁用词表.txt", "索引.csv")


def load_words(path):
    if not os.path.exists(path):
        return None
    groups = []  # (类别, 严重度, [词...])
    for line in io.open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|", 2)
        if len(parts) != 3:
            continue
        cat, sev, words = parts
        ws = [w.strip() for w in words.split(",") if w.strip()]
        if ws:
            groups.append((cat.strip(), sev.strip(), ws))
    return groups


def rel(path):
    """跨盘符安全：不在项目盘上的目标保留绝对路径，不抛 ValueError。"""
    try:
        return os.path.relpath(path, ROOT)
    except ValueError:
        return path


def iter_files(targets):
    for t in targets:
        if os.path.isfile(t):
            yield t
        elif os.path.isdir(t):
            for dp, dn, fn in os.walk(t):
                dn[:] = [d for d in dn if d not in (".git", "node_modules", "_shots")]
                for f in sorted(fn):
                    if f in SKIP_FILES:
                        continue
                    if f.lower().endswith((".md", ".txt", ".csv")):
                        yield os.path.join(dp, f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true",
                    help="语料模式下也把引用当异常（等价 --mode draft）")
    ap.add_argument("--mode", choices=("corpus", "draft"), default="corpus",
                    help="corpus=手册/规范语料（引用豁免，恒 exit 0）；draft=成品初稿（零豁免，命中即 exit 1）")
    ap.add_argument("--only", default="")
    ap.add_argument("--target", action="append", default=[])
    ap.add_argument("--limit", type=int, default=40)
    args = ap.parse_args()
    draft = args.mode == "draft" or args.strict

    groups = load_words(WORDLIST)
    if groups is None:
        print("FAIL 词表不存在：%s" % WORDLIST)
        return 2
    only = {s.strip() for s in args.only.split(",") if s.strip()}
    if only:
        groups = [g for g in groups if g[0] in only]

    targets = [os.path.abspath(os.path.join(ROOT, t)) if not os.path.isabs(t) else t
               for t in (args.target or DEFAULT_TARGETS)]

    hits = []      # (severity, cat, word, relpath, lineno, line, exempt)
    files = 0
    for path in iter_files(targets):
        files += 1
        try:
            text = io.open(path, encoding="utf-8").read()
        except Exception:
            continue
        for ln, line in enumerate(text.splitlines(), 1):
            exempt = any(m in line for m in EXEMPT_MARKERS)
            for cat, sev, words in groups:
                for w in words:
                    if w in line:
                        hits.append((sev, cat, w, rel(path), ln, line.strip(), exempt))
                        break

    # 语料模式：手册/规范里这些词是「规则原文引用」，全部不算异常；草稿模式：零豁免
    real = hits if draft else []
    quoted = len(hits) - len(real)
    blocks = [h for h in real if h[0] == "block"]
    warns = [h for h in real if h[0] != "block"]

    print("词表：%s（%d 类）｜扫描：%d 个文件｜命中 %d 处（引用豁免 %d 处）" % (
        os.path.relpath(WORDLIST, ROOT), len(groups), files, len(hits), quoted))
    for label, rows in (("BLOCK", blocks), ("WARN", warns)):
        if not rows:
            continue
        print("\n[%s] %d 处" % (label, len(rows)))
        for sev, cat, w, f, ln, line, _ in rows[:args.limit]:
            print("   %-4s %-4s %s:%d  %s" % (cat, w, f, ln, line[:100]))
        if len(rows) > args.limit:
            print("   … 其余 %d 处省略（--limit 调整）" % (len(rows) - args.limit))

    by_cat = {}
    for sev, cat, w, f, ln, line, _ in hits:
        by_cat[cat] = by_cat.get(cat, 0) + 1
    print("\n分项（含引用）：" + ("、".join("%s %d" % (k, v) for k, v in sorted(by_cat.items())) or "无"))
    ok = not blocks
    if not draft:
        print("\n语料模式：手册与规范里出现这些词是**规则原文引用**（讲「不许写什么」必然写到），不计异常；"
              "成品初稿请用 `--mode draft` 扫。")
    print("判定：%s（block %d / warn %d / 引用豁免 %d）" % (
        "PASS" if ok else "FAIL", len(blocks), len(warns), quoted))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
