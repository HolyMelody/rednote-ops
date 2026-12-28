# -*- coding: utf-8 -*-
"""校验「对标池」产物是否还能由数据源与脚本复算，快照会不会手改漂移。

检查项（阈值全部出自 10_规范/00_判定指标.md §1 + 10_规范/08_对标库覆盖边界.md §3）：
  R1 CSV 与 JSON 逐件一致：件数、顺序、13 列关键字段逐行对得上
  R2 组统计可由池复算：件数、店数、价格中位、销量中位、合计已售、TOP10 占比、头名、
     低粉高销件数、含违规词件数，全部从「池」重新算一遍
  R3 自洽：JSON 件数 = 各组件数之和 = 池长度 = CSV 数据行数
  R4 供给档独立复算：按 00 §1 / 08 §3 四档顺序重判（不 import build_duibiao.grade，
     避免自己校验自己），与组里记的供给档一致
  R5 形态×客单交叉表合计 = 池长度；每组形态分布、客单档分布合计 = 该组件数
  R6 重跑 build_duibiao.py --out <临时目录>，两份产物与盘上文件逐字节一致
  R7 组内无 (商品名, 店铺, 已售) 重复（同款多价位/多 SKU 只算一件；跨组重合不算重复）
  R0 全库基线可由源库 llf_goods_all.json 复算（价格中位 / 销量中位 / 合计已售）

用法：
    python -B -X utf8 20_系统/check_duibiao_consistency.py
    python -B -X utf8 20_系统/check_duibiao_consistency.py --no-rebuild   # 跳过 R6
退出码：0 全 PASS；1 有漂移（逐条列出）；2 缺文件 / 脚本缺失。
"""
import argparse
import csv
import io
import json
import os
import statistics
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POOL_DIR = os.path.join(ROOT, "30_数据", "对标池")
JSON_PATH = os.path.join(POOL_DIR, "duibiao.json")
CSV_PATH = os.path.join(POOL_DIR, "对标池.csv")
BUILD = os.path.join(ROOT, "20_系统", "build_duibiao.py")
GOODS = os.path.join(ROOT, "30_数据", "选品数据", "llf_goods_all.json")

CSV_FIELDS = ["组", "商品名", "店铺", "粉丝", "价格", "已售", "单件产出",
              "形态", "客单档", "低粉高销", "违规词", "命中词", "平台分类"]

# 00 §1 / 08 §3 四档阈值（独立抄录，不引用被测脚本）
MIN_N = 3          # 数据不足：命中 <3 件
RED_SEA_N = 300    # 不做同质：命中 >300 件
TOP1 = 10000       # 头名已售 ≥1 万
MIN_SHOPS = 3      # 在卖 ≥3 家


def price_of(r):
    try:
        return float(r[3])
    except Exception:
        return None


def sales_of(r):
    try:
        return float(r[4] or 0)
    except Exception:
        return 0.0


def verdict_independent(n, shops, top):
    """00 §1 + 08 §3 四档，顺序即优先级。"""
    if n < MIN_N:
        return "数据不足"
    if n > RED_SEA_N and top >= TOP1:
        return "不做同质"
    if shops >= MIN_SHOPS or top >= TOP1:
        return "只做差异"
    return "可做同质"


def norm(v):
    if v is None:
        return ""
    if isinstance(v, list):
        return "/".join(v)
    if isinstance(v, bool):
        return "是" if v else "否"
    return str(v)


def med(vals):
    return statistics.median(vals) if vals else None


def close(a, b, tol=0.01):
    if a is None and b is None:
        return True
    if a is None or b is None:
        return False
    try:
        return abs(float(a) - float(b)) <= tol
    except (TypeError, ValueError):
        return str(a).strip() == str(b).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-rebuild", action="store_true")
    ap.add_argument("--limit", type=int, default=12)
    args = ap.parse_args()

    for p in (JSON_PATH, CSV_PATH, BUILD, GOODS):
        if not os.path.exists(p):
            print("FAIL 缺文件：%s" % p)
            return 2

    data = json.load(io.open(JSON_PATH, encoding="utf-8"))
    rows = list(csv.DictReader(io.open(CSV_PATH, encoding="utf-8-sig")))
    pool = data.get("池") or []
    problems = []

    # R3 先算自洽基数，后面 R1/R2 都要对照
    sum_group = sum(g["件数"] for g in data["组"])
    if data["件数"] != sum_group:
        problems.append(("R3", "JSON 件数 %d ≠ 各组件数之和 %d" % (data["件数"], sum_group), ""))
    if data["件数"] != len(pool):
        problems.append(("R3", "JSON 件数 %d ≠ 池长度 %d" % (data["件数"], len(pool)), ""))
    if data["件数"] != len(rows):
        problems.append(("R3", "JSON 件数 %d ≠ CSV 数据行数 %d" % (data["件数"], len(rows)), ""))

    # R1 CSV ↔ JSON 逐件一致
    if len(rows) != len(pool):
        problems.append(("R1", "CSV 行数 %d ≠ 池长度 %d" % (len(rows), len(pool)), ""))
    for i, (r, x) in enumerate(zip(rows, pool), start=2):
        for f in CSV_FIELDS:
            if norm(x.get(f)) != r.get(f, ""):
                problems.append(("R1", "第 %d 行字段「%s」CSV=%r / JSON=%r" % (
                    i, f, r.get(f, ""), norm(x.get(f))), x.get("商品名", "")[:20]))
                break

    # R2 组统计由池复算
    for g in data["组"]:
        hit = [x for x in pool if x["组"] == g["组"]]
        prices = [x["价格"] for x in hit if x["价格"] is not None]
        sales = [x["已售"] for x in hit]
        shops = {x["店铺"] for x in hit}
        total = sum(sales)
        top10 = sum(sorted(sales, reverse=True)[:10])
        top = max(sales) if sales else 0
        top_name = max(hit, key=lambda x: x["已售"])["商品名"] if hit else ""
        expect = {
            "件数": len(hit),
            "在卖店数": len(shops),
            "价格中位": round(med(prices), 2) if prices else None,
            "销量中位": int(med(sales)) if sales else 0,
            "合计已售": int(total),
            "TOP10占比": round(100.0 * top10 / total, 1) if total else 0.0,
            "头名已售": int(top),
            "头名": top_name,
            "低粉高销件数": sum(1 for x in hit if x["低粉高销"]),
            "含违规词件数": sum(1 for x in hit if x["违规词"]),
        }
        for k, v in expect.items():
            if k in ("价格中位", "TOP10占比"):
                ok = close(g.get(k), v)
            else:
                ok = g.get(k) == v
            if not ok:
                problems.append(("R2", "组「%s」%s 台账=%r / 池复算=%r" % (
                    g["组"], k, g.get(k), v), g["组"]))

    # R4 供给档独立复算（不引用被测脚本的 grade）
    for g in data["组"]:
        got = verdict_independent(g["件数"], g["在卖店数"], g["头名已售"])
        if got != g["供给档"]:
            problems.append(("R4", "组「%s」供给档台账=%s / 独立复算=%s（n=%d shops=%d top=%d）" % (
                g["组"], g["供给档"], got, g["件数"], g["在卖店数"], g["头名已售"]), g["组"]))

    # R5 交叉表 / 分布合计
    cross_total = sum(sum(v.values()) for v in (data.get("形态客单交叉") or {}).values())
    if cross_total != len(pool):
        problems.append(("R5", "形态×客单交叉合计 %d ≠ 池长度 %d" % (cross_total, len(pool)), ""))
    for g in data["组"]:
        fd = g.get("形态分布") or {}
        if sum(fd.values()) != g["件数"]:
            problems.append(("R5", "组「%s」形态分布合计 %d ≠ 件数 %d" % (
                g["组"], sum(fd.values()), g["件数"]), g["组"]))
        bd = g.get("客单档分布") or {}
        if sum(bd.values()) != g["件数"]:
            problems.append(("R5", "组「%s」客单档分布合计 %d ≠ 件数 %d" % (
                g["组"], sum(bd.values()), g["件数"]), g["组"]))

    # R0 全库基线由源库复算
    src = json.load(io.open(GOODS, encoding="utf-8"))
    src_prices = [price_of(r) for r in src]
    src_prices = [p for p in src_prices if p is not None]
    src_sales = [sales_of(r) for r in src]
    base_expect = {
        "件数": len(src),
        "价格中位": round(med(src_prices), 2) if src_prices else None,
        "销量中位": int(med(src_sales)) if src_sales else 0,
        "合计已售": int(sum(src_sales)),
    }
    base = data.get("全库基线") or {}
    for k, v in base_expect.items():
        if not close(base.get(k), v):
            problems.append(("R0", "全库基线 %s 台账=%r / 源库复算=%r" % (k, base.get(k), v), ""))

    # R7 组内去重：无 (商品名, 店铺, 已售) 重复
    for g in data["组"]:
        hit = [x for x in pool if x["组"] == g["组"]]
        seen = {}
        for x in hit:
            k = (x["商品名"], x["店铺"], x["已售"])
            if k in seen:
                problems.append(("R7", "组「%s」组内重复键 %r（已售 %s）" % (
                    g["组"], x["商品名"][:24], x["已售"]), g["组"]))
            seen[k] = seen.get(k, 0) + 1

    # R6 重跑字节一致
    rebuild_note = "SKIP"
    if not args.no_rebuild:
        tmp = tempfile.mkdtemp(prefix="duibiao_")
        p = subprocess.run([sys.executable, "-B", "-X", "utf8", BUILD, "--out", tmp],
                          cwd=ROOT, capture_output=True)
        if p.returncode != 0:
            problems.append(("R6", "build_duibiao.py 重跑失败 rc=%d" % p.returncode,
                             (p.stderr or b"").decode("utf-8", "replace")[:200]))
            rebuild_note = "FAIL"
        else:
            same = True
            for name in ("duibiao.json", "对标池.csv"):
                a = io.open(os.path.join(POOL_DIR, name), "rb").read()
                b = io.open(os.path.join(tmp, name), "rb").read()
                if a != b:
                    problems.append(("R6", "重跑产物 %s 与盘上文件字节不同（盘上 %d B / 重跑 %d B）" % (
                        name, len(a), len(b)), name))
                    same = False
            rebuild_note = "IDENTICAL" if same else "DRIFT"

    print("对标池：JSON 件数 %d / 池 %d / CSV %d 行｜组 %d 个｜基线：%s 件 ¥%s 中位 销量中位 %s｜R6：%s" % (
        data["件数"], len(pool), len(rows), len(data["组"]),
        base.get("件数"), base.get("价格中位"), base.get("销量中位"), rebuild_note))

    if not problems:
        print("判定：PASS（CSV/JSON/组统计/供给档/交叉表/基线均可复算，重跑字节一致）")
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
    print("\n判定：FAIL（%d 处漂移；按上表回到 build_duibiao.py 或产物文件对齐）" % len(problems))
    return 1


if __name__ == "__main__":
    sys.exit(main())
