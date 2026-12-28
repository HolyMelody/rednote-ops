#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""对标池建表：把选品库里「与自营主线同赛道」的商品挑出来，逐件挂机器判得了的结论。

用途：站点「对标库」页此前是占位（不画假数据）。这个脚本产出真表：
  - 池子边界：自营主线两组关键词（事业单位系 / 教资系）命中的商品
  - 每件：店铺、粉丝、价格、已售、单件产出（价格×已售）、形态、客单档、低粉高销、违规词
  - 每组：件数、在卖店数、价格分位、销量分位、TOP10 集中度、头名、供给档（3 家在卖 / 头名 1 万件）

机器判不了的（内容质量、审美、交付形态好不好）不填，页面里明写「人工待补三列」。

用法：
  python -B -X utf8 20_系统/build_duibiao.py            # 建表并打印摘要
  python -B -X utf8 20_系统/build_duibiao.py --json     # 只打 JSON 路径与摘要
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

GROUPS = [
    ("事业单位系", ["事业单位", "公基", "职测", "综应", "三支一扶", "选调"]),
    ("教资系", ["教资", "教师资格", "教师编", "教师招聘", "特岗"]),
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
    low = name
    for tag, kws in FORMS:
        if any(k in low for k in kws):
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
    """00 §1 D 类四档：3 家在卖 / 头名 1 万件。"""
    shops = {r["店铺"] for r in pool}
    top = max((r["已售"] for r in pool), default=0)
    if len(pool) < 3:
        return "数据不足", len(shops), top
    if top >= 10000 and len(shops) <= 3:
        return "不做同质", len(shops), top
    if top >= 10000:
        return "只做差异", len(shops), top
    return "可做同质", len(shops), top


def build():
    rows = json.load(io.open(GOODS, encoding="utf-8"))
    pool, groups = [], []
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
        hit.sort(key=lambda x: -x["单件产出"])
        pool.extend(hit)
        prices = [x["价格"] for x in hit if x["价格"] is not None]
        sales = [x["已售"] for x in hit]
        shops = {x["店铺"] for x in hit}
        total = sum(sales)
        top10 = sum(sorted(sales, reverse=True)[:10])
        g, nshop, top = grade(hit)
        groups.append({
            "组": gname,
            "件数": len(hit),
            "在卖店数": len(shops),
            "价格中位": round(statistics.median(prices), 2) if prices else None,
            "价格P25": round(sorted(prices)[len(prices) // 4], 2) if prices else None,
            "价格P75": round(sorted(prices)[min(len(prices) - 1, 3 * len(prices) // 4)], 2) if prices else None,
            "销量中位": int(statistics.median(sales)) if sales else 0,
            "合计已售": int(total),
            "TOP10占比": round(100.0 * top10 / total, 1) if total else 0.0,
            "头名已售": int(top),
            "头名": (max(hit, key=lambda x: x["已售"])["商品名"] if hit else ""),
            "供给档": g,
            "低粉高销件数": sum(1 for x in hit if x["低粉高销"]),
            "含违规词件数": sum(1 for x in hit if x["违规词"]),
        })
    # 形态 × 客单档 交叉（给站点画图）
    cross = {}
    for x in pool:
        cross.setdefault(x["形态"], {}).setdefault(x["客单档"], 0)
        cross[x["形态"]][x["客单档"]] += 1
    bands = ["低客单 <9.9", "中客单 9.9–39.9", "高客单 ≥39.9", "无价"]
    data = {
        "生成口径": "30_数据/选品数据/llf_goods_all.json（30,887 件）× 自营主线两组关键词；"
                    "单件产出 = 价格 × 已售；供给档按 00 §1「3 家在卖 / 头名 1 万件」",
        "件数": len(pool),
        "组": groups,
        "形态客单交叉": cross,
        "客单档顺序": bands,
        "池": pool,
    }
    return data


def write(data):
    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)
    jp = os.path.join(OUT_DIR, "duibiao.json")
    io.open(jp, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    cp = os.path.join(OUT_DIR, "对标池.csv")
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


def summary(data):
    out = []
    out.append("对标池：%d 件（自营主线两组关键词命中）" % data["件数"])
    for g in data["组"]:
        out.append("  %-6s %3d 件 / %2d 家店 / 价格中位 ¥%s / 销量中位 %s / 头名 %s 件 → %s" % (
            g["组"], g["件数"], g["在卖店数"],
            g["价格中位"] if g["价格中位"] is not None else "—",
            g["销量中位"], g["头名已售"], g["供给档"]))
        out.append("         低粉高销 %d 件 / 含违规词 %d 件 / TOP10 占 %.1f%%" % (
            g["低粉高销件数"], g["含违规词件数"], g["TOP10占比"]))
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true", help="只输出摘要与路径")
    args = ap.parse_args()
    data = build()
    jp, cp = write(data)
    print(summary(data))
    print("落盘：%s" % os.path.relpath(jp, ROOT))
    print("落盘：%s" % os.path.relpath(cp, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
