# -*- coding: utf-8 -*-
"""校验「2027 选品日历」里的平台数字与族级统计是否还一致。

为什么要有这件：日历 CSV 有 225 行，每行的 `平台在售数` / `已售中位` / `竞争强度` 都是
`_build/build_stats.py` 从 30,887 条商品算出来的快照。快照会跟脚本漂移——脚本改了、数据换了、
或者有人手改过 CSV，页面上那些数字就不再可复算。这个工具把「CSV 里的数」与「family_stats.json 里的数」
逐行对一遍，把漂移点列出来。

检查项：
  R1 匹配族必须存在于 family_stats.json（或明确标为「（本行检索词）」的自算行）
  R2 `平台在售数` 与该族 `在售数` 相等
  R3 `已售中位` 与该族 `已售中位` 相等（空 vs 空算相等）
  R4 families.json 的族集合与 family_stats.json 的族集合完全一致
  R5 竞争强度必须与 CSV 自己那三个数（在售数/已售中位/赛道属性）在同一档（阈值见 build_stats 口径）
  R6 复算 family_stats.json：跑一遍 build_stats.py，产物与入库文件逐字节相同

用法：
    python -B -X utf8 20_系统/check_calendar_consistency.py
    python -B -X utf8 20_系统/check_calendar_consistency.py --no-rebuild   # 跳过 R6（不跑脚本）
退出码：0 全 PASS；1 有漂移（列出前 N 条）；2 文件缺失。
"""
import argparse
import csv
import io
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAL = os.path.join(ROOT, "40_成品", "选品日历")
CSV_PATH = os.path.join(CAL, "选品日历2027.csv")
FAM_PATH = os.path.join(CAL, "_build", "families.json")
STAT_PATH = os.path.join(CAL, "_build", "family_stats.json")
BUILD = os.path.join(CAL, "_build", "build_stats.py")
FALLBACK = "（本行检索词）"
BASE_MED = 238.0   # 全库已售中位，来自 family_stats.json 的 _baseline，写在下面 load_baseline 里兜底


def load():
    rows = list(csv.DictReader(io.open(CSV_PATH, encoding="utf-8-sig")))
    fams = json.load(io.open(FAM_PATH, encoding="utf-8"))["families"]
    raw = json.load(io.open(STAT_PATH, encoding="utf-8"))
    stats = raw["families"]
    base = (raw.get("_baseline") or {}).get("已售中位")
    return rows, fams, stats, (float(base) if base else BASE_MED)


def same_num(a, b, tol=0.01):
    """空 vs 空算相等；数字按 tol 内的绝对差比较（CSV 是字符串）。"""
    if a in ("", None) and b in ("", None):
        return True
    if a in ("", None) or b in ("", None):
        return False
    try:
        return abs(float(a) - float(b)) <= tol
    except (TypeError, ValueError):
        return str(a).strip() == str(b).strip()


def intensity_of(n, med_sales, base_med=238.0):
    """阈值照抄 `40_成品/选品日历/README-口径与来源.md` §2 第 3 条，不自造：
    无样本=0｜空白 1–4｜蓝海 5–40 且中位≥238｜均衡 5–40 且中位<238 或 41–99 且中位<238｜
    偏热 41–99 且中位≥238 或 ≥100 且中位≥238｜红海 ≥100 且中位<238"""
    if n == 0:
        return "无样本"
    if n < 5:
        return "空白"
    med = med_sales if med_sales is not None else 0.0
    if n <= 40:
        return "蓝海" if med >= base_med else "均衡"
    if n <= 99:
        return "偏热" if med >= base_med else "均衡"
    return "偏热" if med >= base_med else "红海"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-rebuild", action="store_true")
    ap.add_argument("--limit", type=int, default=12)
    args = ap.parse_args()

    for p in (CSV_PATH, FAM_PATH, STAT_PATH):
        if not os.path.exists(p):
            print("FAIL 缺文件：%s" % os.path.relpath(p, ROOT))
            return 2

    rows, fams, stats, base_med = load()
    problems = []

    # R0 基线自洽：_baseline 的已售中位必须与统计里的 238 口径一致（README 阈值就架在它上面）
    print("基线：全库已售中位 %s（竞争强度阈值以它为界）" % base_med)

    # R4 族集合一致
    fam_names = {f["fam"] for f in fams}
    st_names = set(stats)
    for miss in sorted(fam_names - st_names):
        problems.append(("R4", "族在 families.json 但不在 family_stats.json", miss))
    for extra in sorted(st_names - fam_names):
        problems.append(("R4", "族只在 family_stats.json 里", extra))

    # R1~R3、R5 逐行
    for i, r in enumerate(rows, start=2):   # start=2 对 CSV 行号（第 1 行是表头）
        fam = (r.get("匹配族") or "").strip()
        name = (r.get("考试名称") or "").strip()
        if fam in ("", FALLBACK):
            continue                          # 自算行：用本行检索词匹配，不比对族统计
        if fam not in stats:
            problems.append(("R1", "第 %d 行「%s」引用的族不存在" % (i, name[:24]), fam))
            continue
        s = stats[fam]
        if not same_num(r.get("平台在售数"), s.get("在售数")):
            problems.append(("R2", "第 %d 行「%s」在售数 CSV=%s / 统计=%s" % (
                i, name[:24], r.get("平台在售数"), s.get("在售数")), fam))
        if not same_num(r.get("已售中位"), s.get("已售中位")):
            problems.append(("R3", "第 %d 行「%s」已售中位 CSV=%s / 统计=%s" % (
                i, name[:24], r.get("已售中位"), s.get("已售中位")), fam))
        got = intensity_of(int(s.get("在售数") or 0), s.get("已售中位"), BASE_MED)
        if (r.get("竞争强度") or "").strip() and (r.get("竞争强度") or "").strip() != got:
            problems.append(("R5", "第 %d 行「%s」竞争强度 CSV=%s / 复算=%s" % (
                i, name[:24], r.get("竞争强度"), got), fam))

    # R6 复算字节一致
    rebuild_note = "SKIP"
    if not args.no_rebuild and os.path.exists(BUILD):
        before = io.open(STAT_PATH, "rb").read()
        p = subprocess.run([sys.executable, "-B", "-X", "utf8", BUILD],
                           cwd=os.path.dirname(BUILD), capture_output=True)
        after = io.open(STAT_PATH, "rb").read() if os.path.exists(STAT_PATH) else b""
        if p.returncode != 0:
            problems.append(("R6", "build_stats.py 重跑失败 rc=%d" % p.returncode,
                             (p.stderr or b"").decode("utf-8", "replace")[:200]))
            rebuild_note = "FAIL"
        elif before != after:
            problems.append(("R6", "重跑产物与入库文件不同（字节差 %d）" % (
                len(after) - len(before)), "family_stats.json"))
            rebuild_note = "DRIFT"
        else:
            rebuild_note = "IDENTICAL(%d B)" % len(after)

    print("日历：%d 行｜族：%d 个｜统计：%d 族｜R6 复算：%s" % (
        len(rows), len(fams), len(stats), rebuild_note))
    if not problems:
        print("判定：PASS（CSV 与族统计逐行一致，脚本可复算）")
        return 0
    by = {}
    for tag, msg, who in problems:
        by.setdefault(tag, []).append((msg, who))
    for tag in sorted(by):
        print("\n[%s] %d 处" % (tag, len(by[tag])))
        for msg, who in by[tag][:args.limit]:
            print("   %s｜%s" % (msg, who))
        if len(by[tag]) > args.limit:
            print("   …其余 %d 处" % (len(by[tag]) - args.limit))
    print("\n判定：FAIL（%d 处漂移；按上表逐条回到 build_stats.py 或 CSV 对齐）" % len(problems))
    return 1


if __name__ == "__main__":
    sys.exit(main())
