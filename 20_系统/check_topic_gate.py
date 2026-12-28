# -*- coding: utf-8 -*-
"""选题供给门（00_判定指标「D 商业」里机器可判的那一半）。

规则来源（不自己造阈值）：
  - `10_规范/00_判定指标.md` §1：D 类在**立项前**跑；「一个主题已经 3 家在卖、头名卖了 1 万件以上，
    就不要做同质单份，只做差异化形态」。
  - 同文件 §1 参数：全量库 30,887 商品；价格中位 ¥8.79；65.4% 定价 ≤¥9.9；
    已售 ≥1 万仅 237 件(0.77%)；前 1% 商品吃掉 22.9% 销量。

数据：`30_数据/选品数据/llf_goods_all.json`（30,887 行，列序
      [name, cate, shop, price, sales, fans, shop_sales, shop_growth, growth, prec, pid]）。
      口径：非实时、非官方；GMV = 价格 × 已售，只做结构判断，不做金额核算。

用法：
    python -B -X utf8 20_系统/check_topic_gate.py --kw 公基,事业单位
    python -B -X utf8 20_系统/check_topic_gate.py --kw 公基 --kw 三支一扶 --top 8
    python -B -X utf8 20_系统/check_topic_gate.py --kw MBTI --cate 心理 --json
    python -B -X utf8 20_系统/check_topic_gate.py --selftest

判定四档：
    可做同质   —— 命中家数 <3 且 头名已售 <10000
    只做差异   —— 命中家数 ≥3 或 头名已售 ≥10000（但不在红海）
    不做同质   —— 命中家数 >300 且 头名已售 ≥10000（红海，只能换形态/换学段/换考区）
    数据不足   —— 命中 <5，样本太小，结论只作参考（按 00 §5，样本不足不硬判）
退出码：0 可做同质；1 只做差异；2 不做同质；3 数据不足/参数错。
"""
import argparse
import io
import json
import os
import re
import statistics as st
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "30_数据", "选品数据", "llf_goods_all.json")
LEDGER = os.path.join(ROOT, "10_规范", "判定台账.csv")
RULE_VER = "topic-gate-v1.0（00_判定指标 §1 + 全量库 30,887 参数）"

# 全库基线（00 §1 参数，脚本不做二次估计，用来给「相对位置」）
BASE = {"n": 30887, "price_median": 8.79, "p_le_9p9": 0.654,
        "sales_median": 238, "ge_1w": 237, "ge_1w_ratio": 0.0077, "top1pct_sales": 0.229}

COLS = ["name", "cate", "shop", "price", "sales", "fans", "shop_sales",
        "shop_growth", "growth", "prec", "pid"]


def load_rows(path):
    raw = io.open(path, "rb").read()
    rows = json.loads(raw.decode("utf-8"))
    out = []
    for r in rows:
        d = dict(zip(COLS, r))
        try:
            d["price"] = float(d["price"]) if d["price"] not in (None, "") else None
        except (TypeError, ValueError):
            d["price"] = None
        try:
            d["sales"] = float(d["sales"]) if d["sales"] not in (None, "") else None
        except (TypeError, ValueError):
            d["sales"] = None
        d["name"] = d["name"] or ""
        d["cate"] = d["cate"] or "未归类"
        out.append(d)
    return out


def match(rows, kws, exclude=(), cate=None):
    pats = [re.compile(re.escape(k), re.I) for k in kws]
    xpats = [re.compile(re.escape(k), re.I) for k in exclude]
    hit = []
    for r in rows:
        n = r["name"]
        if cate and cate not in r["cate"]:
            continue
        if not any(p.search(n) for p in pats):
            continue
        if any(p.search(n) for p in xpats):
            continue
        hit.append(r)
    return hit


def q(vals, p):
    if not vals:
        return None
    v = sorted(vals)
    return v[int(round((len(v) - 1) * p))]


def analyze(hit, kws):
    prices = [r["price"] for r in hit if r["price"]]
    sales = [r["sales"] for r in hit if r["sales"] is not None]
    gmv = [r["price"] * r["sales"] for r in hit if r["price"] and r["sales"]]
    shops = [r["shop"] for r in hit]
    cates = {}
    for r in hit:
        cates[r["cate"]] = cates.get(r["cate"], 0) + 1
    top = sorted(hit, key=lambda r: (r["sales"] or 0), reverse=True)
    tot_sales = sum(sales) or 1
    top10 = sum((r["sales"] or 0) for r in top[:10])
    res = {
        "keywords": kws,
        "n": len(hit),
        "shops": len(set(shops)),
        "cates": sorted(cates.items(), key=lambda kv: kv[1], reverse=True)[:4],
        "price_median": q(prices, 0.5),
        "price_p10": q(prices, 0.1),
        "price_p90": q(prices, 0.9),
        "p_le_9p9": (sum(1 for p in prices if p <= 9.9) / len(prices)) if prices else None,
        "sales_median": q(sales, 0.5),
        "sales_sum": sum(sales),
        "top1": top[0] if top else None,
        "top10_share": (top10 / tot_sales) if tot_sales else None,
        "gmv_median": q(gmv, 0.5),
        "gmv_sum": sum(gmv),
        "top": top[:20],
    }
    return res


def verdict_of(a):
    n, shops = a["n"], a["shops"]
    top1_sales = ((a["top1"] or {}).get("sales") or 0)
    if n < 3:
        return "数据不足", 3, "命中 %d 件，样本太小；按 00 §5 不硬判（也可能是本库覆盖不到该赛道，先看覆盖那一行）" % n
    if n > 300 and top1_sales >= 10000:
        return "不做同质", 2, "%d 件 >300 且头名已售 %.0f ≥1 万：红海，只能换形态/学段/考区" % (n, top1_sales)
    if shops < 3 and top1_sales < 10000:
        return "可做同质", 0, "仅 %d 家在卖（<3）、头名已售 %.0f（<1 万），供给未饱和（00 §1）" % (shops, top1_sales)
    reasons = []
    if shops >= 3:
        reasons.append("%d 家在卖 ≥3（00 §1：3 家在卖就不做同质单份）" % shops)
    if top1_sales >= 10000:
        reasons.append("头名已售 %.0f ≥1 万" % top1_sales)
    return "只做差异", 1, "；".join(reasons) or "未达同质条件"


def fmt_money(x):
    return "—" if x is None else ("¥%.2f" % x)


def fmt_num(x):
    return "—" if x is None else ("%.0f" % x)


def library_coverage(rows):
    """平台原始分类只有几类这一事实必须打出来：命中少不等于供给少。"""
    c = {}
    for r in rows:
        c[r["cate"]] = c.get(r["cate"], 0) + 1
    tot = len(rows) or 1
    return [(k, v, v / tot) for k, v in sorted(c.items(), key=lambda kv: -kv[1])]


def render(a, v, code, why, top_n, cover):
    top2 = cover[:2]
    covered = sum(x[2] for x in top2)
    print("关键词：%s｜命中 %d 件 / %d 家店｜数据：%s" % (
        "/".join(a["keywords"]), a["n"], a["shops"], os.path.relpath(DATA, ROOT)))
    print("覆盖：本库平台分类仅 %d 类（%s），前两类占 %.1f%% —— 命中少可能是**本库没采到**，不是市场没有" % (
        len(cover),
        "、".join("%s %.1f%%" % (k, s * 100) for k, _, s in top2),
        covered * 100))
    print("赛道分布：" + ("、".join("%s %d" % (c, n) for c, n in a["cates"]) or "—"))
    print("价格：中位 %s（p10 %s / p90 %s），≤¥9.9 占 %s（全库 %.1f%%）" % (
        fmt_money(a["price_median"]), fmt_money(a["price_p10"]), fmt_money(a["price_p90"]),
        ("%.1f%%" % (a["p_le_9p9"] * 100)) if a["p_le_9p9"] is not None else "—",
        BASE["p_le_9p9"] * 100))
    print("销量：中位 %s，合计 %s（全库中位 %.0f）" % (
        fmt_num(a["sales_median"]), fmt_num(a["sales_sum"]), BASE["sales_median"]))
    print("集中度：TOP10 占该组销量 %.1f%%；单件产出（价×售）中位 %s" % (
        (a["top10_share"] or 0) * 100, fmt_money(a["gmv_median"])))
    t1 = a["top1"]
    if t1:
        print("头名：%s｜%s｜%s｜已售 %s" % (
            (t1["name"] or "")[:40], t1["shop"], fmt_money(t1["price"]), fmt_num(t1["sales"])))
    if top_n:
        print("\nTOP %d（按已售）：" % min(top_n, len(a["top"])))
        for i, r in enumerate(a["top"][:top_n], 1):
            print("  %2d. %-46s %-8s %-8s %s" % (
                i, (r["name"] or "")[:46], fmt_money(r["price"]),
                fmt_num(r["sales"]), r["shop"][:14]))
    print("\n判定（D 商业｜%s）：**%s**" % (RULE_VER.split("（")[0], v))
    print("依据：%s" % why)
    if v != "可做同质":
        print("下一步：按 00 §1 只做差异化形态（换学段/换考区/换交付形态/加真人服务边界），不抬价做同质单份")


def append_ledger(biz_id, verdict, a, why, evidence):
    import csv
    import time
    import uuid
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    new = not os.path.exists(LEDGER)
    with io.open(LEDGER, "a", encoding="utf-8-sig" if new else "utf-8", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["judgment_id", "biz_id", "ts", "rule_ver", "A", "B", "C", "D",
                        "score", "verdict", "detail", "actor", "evidence"])
        w.writerow(["J-" + uuid.uuid4().hex[:8], biz_id, time.strftime("%Y-%m-%d %H:%M:%S"),
                    RULE_VER, "n/a", "n/a", "n/a", verdict, "",
                    "不出片" if verdict == "不做同质" else ("待改" if verdict in ("只做差异", "数据不足") else "可发"),
                    "命中 %d 件 / %d 店；价格中位 %s；头名已售 %s；%s" % (
                        a["n"], a["shops"], fmt_money(a["price_median"]),
                        fmt_num((a["top1"] or {}).get("sales")), why),
                    "脚本 check_topic_gate.py", evidence])


SELFTEST = [("公基", 3), ("教资", 1), ("模板", 2)]


def selftest():
    rows = load_rows(DATA)
    cover = library_coverage(rows)
    ok = 0
    for kw, expect in SELFTEST:
        a = analyze(match(rows, [kw]), [kw])
        v, code, why = verdict_of(a)
        good = (expect is None) or (code == expect)
        print("[%s] %s → %s（%d 件 / %d 店）%s" % (
            "OK " if good else "BAD", kw, v, a["n"], a["shops"],
            "" if expect is None else "期望 exit %d" % expect))
        ok += 1 if good else 0
    print("\n覆盖：%s" % "、".join("%s %d(%.1f%%)" % (k, n, s * 100) for k, n, s in cover))
    print("注：「可做同质」档要真正空白主题才出得来；本库只采了前两类，所以样例集里没有这一档。")
    print("自检：%d/%d（装载 %d 行）" % (ok, len(SELFTEST), len(rows)))
    return 0 if ok == len(SELFTEST) else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kw", action="append", default=[], help="关键词，可多次；同一 --kw 内逗号=同义")
    ap.add_argument("--exclude", default="", help="排除词，逗号分隔")
    ap.add_argument("--cate", default="", help="只在该赛道内统计（子串匹配）")
    ap.add_argument("--top", type=int, default=6)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--biz-id", default="")
    ap.add_argument("--no-ledger", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if not os.path.exists(DATA):
        print("FAIL 选品库不存在：%s" % DATA)
        return 3
    if args.selftest:
        return selftest()
    kws = []
    for chunk in args.kw:
        kws += [s.strip() for s in chunk.split(",") if s.strip()]
    if not kws:
        print("FAIL 缺 --kw（例：--kw 公基,事业单位）")
        return 3

    rows = load_rows(DATA)
    hit = match(rows, kws, [s.strip() for s in args.exclude.split(",") if s.strip()],
                args.cate or None)
    a = analyze(hit, kws)
    v, code, why = verdict_of(a)
    cover = library_coverage(rows)
    if args.json:
        out = {k: a[k] for k in a if k != "top"}
        out["coverage"] = [{"cate": k, "n": n, "share": round(s, 4)} for k, n, s in cover]
        out["verdict"] = v
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        render(a, v, code, why, args.top, cover)
    if not args.no_ledger:
        append_ledger(args.biz_id or ("TOPIC-" + "-".join(kws[:2])), v, a, why,
                      os.path.relpath(DATA, ROOT))
        print("台账：已追加一行（D 列=%s）" % v)
    return code


if __name__ == "__main__":
    sys.exit(main())
