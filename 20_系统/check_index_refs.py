# -*- coding: utf-8 -*-
"""编号交叉检查：注册表存在性 + 引用面（运转手册 §5.6 要求的前置工具之一）。

用法：
    python -B -X utf8 20_系统/check_index_refs.py            # 全库检查
    python -B -X utf8 20_系统/check_index_refs.py --quiet     # 只报结论与异常

检查项：
  R1 引用不存在：正文引用了 `T-xx/R-xx/C-xx/K-xx`，但 `10_规范/索引.csv` 里没有这个编号
  R2 已废止仍被引用：注册表状态含「废止」，正文还在引用
  R3 注册表未被引用：注册了但全库没有引用（只提示，不算失败）
  R4 编号格式：注册表内编号不是 `[TRCK]-两位/三位数字`
退出码：0 通过（无 R1/R2/R4 命中），1 有失败项，2 注册表缺失。
"""
import argparse
import csv
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "10_规范", "索引.csv")
SCAN_DIRS = [
    os.path.join(ROOT, "40_成品", "总站", "_src", "manuals"),
    os.path.join(ROOT, "10_规范"),
]
REF_RE = re.compile(r"(?<![A-Za-z0-9])([TRCK])-(\d{2,3})(?![0-9])")


def load_index():
    if not os.path.exists(INDEX):
        return None
    rows = []
    with io.open(INDEX, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            rows.append(r)
    return rows


def iter_md():
    for d in SCAN_DIRS:
        if not os.path.isdir(d):
            continue
        for name in sorted(os.listdir(d)):
            if name.lower().endswith(".md"):
                yield os.path.join(d, name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    rows = load_index()
    if rows is None:
        print("FAIL 注册表不存在：%s" % INDEX)
        return 2

    ids, dep = set(), set()
    bad_fmt = []
    for r in rows:
        code = (r.get("编号") or "").strip()
        if not re.match(r"^[TRCK]-\d{2,3}$", code):
            bad_fmt.append(code or "(空)")
            continue
        ids.add(code)
        if "废止" in (r.get("状态") or ""):
            dep.add(code)

    refs = {}  # code -> [(file, lineno, line)]
    files_scanned = 0
    for path in iter_md():
        files_scanned += 1
        try:
            text = io.open(path, encoding="utf-8").read()
        except Exception:
            continue
        for i, line in enumerate(text.splitlines(), 1):
            for m in REF_RE.finditer(line):
                code = "%s-%s" % (m.group(1), m.group(2))
                refs.setdefault(code, []).append((os.path.relpath(path, ROOT), i, line.strip()[:90]))

    missing = sorted(set(refs) - ids)
    deprecated_ref = sorted(set(refs) & dep)
    unused = sorted(ids - set(refs))

    if not args.quiet:
        print("注册表：%s（%d 条，其中废止 %d 条）" % (
            os.path.relpath(INDEX, ROOT), len(ids), len(dep)))
        print("扫描：%d 个 md 文件，命中引用 %d 个编号 / 共 %d 处" % (
            files_scanned, len(refs), sum(len(v) for v in refs.values())))
        if missing:
            print("\n[R1] 正文引用了注册表里没有的编号：")
            for c in missing:
                for f, ln, line in refs[c][:2]:
                    print("   %-6s %s:%d  %s" % (c, f, ln, line))
        if deprecated_ref:
            print("\n[R2] 引用了已废止编号：")
            for c in deprecated_ref:
                print("   %-6s 出现在 %s" % (c, "、".join(sorted({x[0] for x in refs[c]}))))
        if bad_fmt:
            print("\n[R4] 注册表编号格式异常：%s" % ", ".join(bad_fmt[:10]))
        if unused:
            print("\n[R3] 已注册但全库未引用（%d 个，仅提示）：%s" % (
                len(unused), ", ".join(unused[:20]) + ("…" if len(unused) > 20 else "")))

    ok = not (missing or deprecated_ref or bad_fmt)
    print("\n判定：%s（R1 %d / R2 %d / R4 %d；R3 未引用 %d）" % (
        "PASS" if ok else "FAIL", len(missing), len(deprecated_ref), len(bad_fmt), len(unused)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
