#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""对标池建表：把选品库里「与自营主线同赛道」的商品挑出来，逐件挂机器判得了的结论。

用途：站点「对标库」页此前是占位（不画假数据）。这个脚本产出真表：
  - 池子边界：自营主线三组关键词（事业单位系 / 教资系 / 考研系）命中的商品
  - 每件：店铺、粉丝、价格、已售、单件产出（价格×已售）、形态、客单档、低粉高销、违规词
  - 每组：件数、在卖店数、价格分位、销量分位、TOP10 集中度、头名、供给档（00 §1 四档）
  - 顶层：全库基线（价格/销量中位、合计已售）、跨组重合件数与明细

机器判不了的（内容质量、审美、交付形态好不好）不填，页面里明写「人工待补三列」。

用法：
  python -B -X utf8 20_系统/build_duibiao.py                  # 建表，落到 30_数据/对标池
  python -B -X utf8 20_系统/build_duibiao.py --out <目录>     # 落到指定目录（R6 复算用）
  python -B -X utf8 20_系统/build_duibiao.py --json           # 只打 JSON 路径与摘要
"""
import argparse
import io
import json
import os
import statistics
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
GOODS = os.path.join(ROOT, "30_数据", "选品数据", "llf_goods_all.json")
OUT_DIR = os.path.join(ROOT, "30_数据", "对标池")

# 三组关键词（取舍理由见 30_数据/对标池/README-口径与来源.md §1）
GROUPS = [
    ("事业单位系", ["事业单位", "公基", "职测", "综应", "三支一扶", "选调"]),
    ("教资系", ["教资", "教师资格", "教师编", "教师招聘", "特岗"]),
    ("考研系", ["考研", "管综", "西综"]),
]

# 形态：名字里出现这些词就归到对应形态（顺序敏感，先具体后笼统）
FORMS = [
    ("PPT", ["ppt", "PPT", "模板"]),
    ("卡片", ["卡片", "背诵卡", "记忆卡"]),
    ("题库", ["题库", "刷题", "题册"]),
    ("视频课", ["视频", "网课", "课程"]),
    ("表格", ["表格", "excel", "Excel", "xlsx"]),
    ("文档", ["pdf", "PDF", "docx", "word", "Word", "文档", "电子版", "电子资料"]),
]

BANDS = ["低客单 <9.9", "中客单 9.9–39.9", "高客单 ≥39.9", "无价"]

BAD_WORDS = ["必过", "包过", "保过", "押题", "内部资料", "绝密", "泄题"]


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


def fans_of(r):
    try:
        return float(r[5] or 0)
    except Exception:
        return 0.0


def form_of(name):
    for tag, kws in FORMS:
        if any(k in name for k in kws):
            return tag
    return "未标"


def band_of(p):
    if p is None:
        return "无价"
    if p < 9.9:
        return "低客单 <9.9"
    if p < 39.9:
        return "中客单 9.9–39.9"
    return "高客单 ≥39.9"


def grade(pool):
    """00 §1 + 08 §3 四档（顺序即优先级，不自造阈值）：
      1) 数据不足：命中 <3 件
      2) 不做同质：命中 >300 件 且 头名已售 ≥1 万
      3) 只做差异：在卖 ≥3 家 或 头名已售 ≥1 万
      4) 可做同质：命中 ≥3 件、在卖 <3 家、头名已售 <1 万
    """
    n = len(pool)
    shops = {r["店铺"] for r in pool}
    top = max((r["已售"] for r in pool), default=0)
    if n < 3:
        return "数据不足", len(shops), top
    if n > 300 and top >= 10000:
        return "不做同质", len(shops), top
    if len(shops) >= 3 or top >= 10000:
        return "只做差异", len(shops), top
    return "可做同质", len(shops), top


def median_or_none(vals):
    return statistics.median(vals) if vals else None


def baseline_of(rows):
    prices = [price_of(r) for r in rows]
    prices = [p for p in prices if p is not None]
    sales = [sales_of(r) for r in rows]
    return {
        "件数": len(rows),
        "价格中位": round(median_or_none(prices), 2) if prices else None,
        "价格P25": round(sorted(prices)[len(prices) // 4], 2) if prices else None,
        "价格P75": round(sorted(prices)[min(len(prices) - 1, 3 * len(prices) // 4)], 2) if prices else None,
        "销量中位": int(median_or_none(sales) or 0) if sales else 0,
        "合计已售": int(sum(sales)),
    }


def build():
    rows = json.load(io.open(GOODS, encoding="utf-8"))
    base = baseline_of(rows)
    pool, groups = [], []
    group_hits = []  # 每组命中条目，供跨组重合复算
    for gname, kws in GROUPS:
        hit = []
        for r in rows:
            name = r[0] or ""
            hits = [k for k in kws if k in name]
            if not hits:
                continue
            p, s, f = price_of(r), sales_of(r), fans_of(r)
            bad = [w for w in BAD_WORDS if w in name]
            item = {
                "组": gname,
                "商品名": name.strip(),
                "店铺": (r[2] or "").strip(),
                "粉丝": int(f),
                "价格": round(p, 2) if p is not None else None,
                "已售": int(s),
                "单件产出": round((p or 0) * s, 2),
                "形态": form_of(name),
                "客单档": band_of(p),
                "低粉高销": bool(f < 10000 and s >= 1000),
                "违规词": bad,
                "命中词": hits,
                "平台分类": r[1] or "",
            }
            hit.append(item)
        # 组内去重：同款多价位/多 SKU 在源库拆成多行，按 (商品名, 店铺, 已售) 只留先出现的一条；
        # 跨组不去重，跨组重合仍按原口径统计。
        seen, dedup = set(), []
        for x in hit:
            k = (x["商品名"], x["店铺"], x["已售"])
            if k in seen:
                continue
            seen.add(k)
            dedup.append(x)
        hit = dedup
        hit.sort(key=lambda x: -x["单件产出"])
        group_hits.append((gname, hit))
        pool.extend(hit)
        prices = [x["价格"] for x in hit if x["价格"] is not None]
        sales = [x["已售"] for x in hit]
        shops = {x["店铺"] for x in hit}
        total = sum(sales)
        top10 = sum(sorted(sales, reverse=True)[:10])
        g, nshop, top = grade(hit)
        form_dist, band_dist = {}, {}
        for x in hit:
            form_dist[x["形态"]] = form_dist.get(x["形态"], 0) + 1
            band_dist[x["客单档"]] = band_dist.get(x["客单档"], 0) + 1
        g_med_price = round(median_or_none(prices), 2) if prices else None
        g_med_sales = int(median_or_none(sales) or 0) if sales else 0
        groups.append({
            "组": gname,
            "件数": len(hit),
            "在卖店数": len(shops),
            "价格中位": g_med_price,
            "价格P25": round(sorted(prices)[len(prices) // 4], 2) if prices else None,
            "价格P75": round(sorted(prices)[min(len(prices) - 1, 3 * len(prices) // 4)], 2) if prices else None,
            "销量中位": g_med_sales,
            "合计已售": int(total),
            "TOP10占比": round(100.0 * top10 / total, 1) if total else 0.0,
            "头名已售": int(top),
            "头名": (max(hit, key=lambda x: x["已售"])["商品名"] if hit else ""),
            "供给档": g,
            "低粉高销件数": sum(1 for x in hit if x["低粉高销"]),
            "含违规词件数": sum(1 for x in hit if x["违规词"]),
            # —— 以下为本轮新增键，旧键名与语义一律不动 ——
            "形态分布": {k: form_dist.get(k, 0) for k, _ in FORMS} | {"未标": form_dist.get("未标", 0)},
            "客单档分布": {b: band_dist.get(b, 0) for b in BANDS},
            "基线对照": {
                "价格中位差": round((g_med_price - base["价格中位"]), 2)
                if g_med_price is not None and base["价格中位"] is not None else None,
                "销量中位倍数": round(g_med_sales / base["销量中位"], 2) if base["销量中位"] else None,
            },
        })

    # 跨组重合：以 (商品名, 店铺, 价格, 已售) 为键，同一件命中多组即重合
    def key_of(x):
        return (x["商品名"], x["店铺"], x["价格"], x["已售"])

    group_order = [g[0] for g in group_hits]
    membership = {}
    for gname, hit in group_hits:
        for x in hit:
            membership.setdefault(key_of(x), set()).add(gname)
    overlap_keys = [k for k, gs in membership.items() if len(gs) > 1]
    overlap_keys.sort(key=lambda k: (k[0], k[1]))
    pair_counts = {}
    detail = []
    for k in overlap_keys:
        gs = sorted(membership[k], key=group_order.index)
        for i in range(len(gs)):
            for j in range(i + 1, len(gs)):
                pair = "%s｜%s" % (gs[i], gs[j])
                pair_counts[pair] = pair_counts.get(pair, 0) + 1
        detail.append({
            "商品名": k[0], "店铺": k[1], "价格": k[2], "已售": k[3],
            "命中组": gs,
        })
    for gname, hit in group_hits:
        n = sum(1 for x in hit if len(membership[key_of(x)]) > 1)
        groups[[g["组"] for g in groups].index(gname)]["跨组重合件数"] = n

    # 形态 × 客单档 交叉（给站点画图）
    cross = {}
    for x in pool:
        cross.setdefault(x["形态"], {}).setdefault(x["客单档"], 0)
        cross[x["形态"]][x["客单档"]] += 1
    data = {
        "生成口径": "30_数据/选品数据/llf_goods_all.json（30,887 件）× 自营主线三组关键词；"
                    "单件产出 = 价格 × 已售；供给档按 00 §1 + 08 §3「3 家在卖 / 头名 1 万件」四档",
        "件数": len(pool),
        "组": groups,
        "形态客单交叉": cross,
        "客单档顺序": BANDS,
        "池": pool,
        "全库基线": base,
        "跨组重合": {
            "件数": len(overlap_keys),
            "组对": pair_counts,
            "明细": detail,
        },
    }
    return data


def write(data, out_dir):
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    jp = os.path.join(out_dir, "duibiao.json")
    io.open(jp, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    cp = os.path.join(out_dir, "对标池.csv")
    head = ["组", "商品名", "店铺", "粉丝", "价格", "已售", "单件产出",
            "形态", "客单档", "低粉高销", "违规词", "命中词", "平台分类"]
    lines = [",".join(head)]
    for x in data["池"]:
        cells = []
        for h in head:
            v = x.get(h)
            if isinstance(v, list):
                v = "/".join(v)
            if isinstance(v, bool):
                v = "是" if v else "否"
            v = "" if v is None else str(v)
            if any(c in v for c in (",", '"', "\n")):
                v = '"%s"' % v.replace('"', '""')
            cells.append(v)
        lines.append(",".join(cells))
    io.open(cp, "w", encoding="utf-8-sig").write("\n".join(lines) + "\n")
    return jp, cp


def rel(p):
    try:
        return os.path.relpath(p, ROOT)
    except ValueError:
        return p


def summary(data):
    b = data["全库基线"]
    out = []
    out.append("对标池：%d 件（自营主线三组关键词命中）｜全库基线：%d 件 / 价格中位 ¥%s / 销量中位 %s" % (
        data["件数"], b["件数"], b["价格中位"], b["销量中位"]))
    for g in data["组"]:
        out.append("  %-6s %3d 件 / %2d 家店 / 价格中位 ¥%s / 销量中位 %s / 头名 %s 件 → %s" % (
            g["组"], g["件数"], g["在卖店数"],
            g["价格中位"] if g["价格中位"] is not None else "—",
            g["销量中位"], g["头名已售"], g["供给档"]))
        out.append("         低粉高销 %d 件 / 含违规词 %d 件 / TOP10 占 %.1f%% / 跨组重合 %d 件" % (
            g["低粉高销件数"], g["含违规词件数"], g["TOP10占比"], g["跨组重合件数"]))
    ov = data["跨组重合"]
    out.append("跨组重合：%d 件｜组对：%s" % (ov["件数"],
              "、".join("%s %d" % kv for kv in ov["组对"].items()) or "无"))
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=OUT_DIR, help="输出目录（默认 30_数据/对标池）")
    ap.add_argument("--json", action="store_true", help="只输出摘要与路径")
    args = ap.parse_args()
    data = build()
    jp, cp = write(data, args.out)
    print(summary(data))
    print("落盘：%s" % rel(jp))
    print("落盘：%s" % rel(cp))
    return 0


if __name__ == "__main__":
    sys.exit(main())
