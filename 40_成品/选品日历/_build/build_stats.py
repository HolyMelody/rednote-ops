# -*- coding: utf-8 -*-
"""为「2027 全年考试与选品日历」算平台基线：考试族 → 在售数 / 已售中位 / 价格中位等。
输入：D:\\RedNoteOps\\30_数据\\选品数据\\llf_goods_all.json（30,887 行 × 11 列）
      _build\\families.json
输出：_build\\family_stats.json
口径：商品名子串匹配（casefold）；销量/价格为 None 的样本不计入中位数，但在售数照计。
"""
import json, os, statistics as st, re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.abspath(os.path.join(HERE, "..", "..", "..", "30_数据", "选品数据"))
GOODS = os.path.join(DATA, "llf_goods_all.json")

COLS = ["name", "cate", "shop", "price", "sales", "fans", "shop_sales", "shop_growth", "growth", "prec", "pid"]


def num(x):
    try:
        v = float(x)
        return v
    except Exception:
        return None


def med(v):
    v = [x for x in v if x is not None]
    return round(st.median(v), 2) if v else None


def q(v, p):
    v = sorted(x for x in v if x is not None)
    if not v:
        return None
    i = min(len(v) - 1, int(round((len(v) - 1) * p)))
    return round(v[i], 2)


def main():
    fam = json.load(open(os.path.join(HERE, "families.json"), encoding="utf-8"))
    rows = json.load(open(GOODS, encoding="utf-8"))
    recs = []
    for r in rows:
        d = dict(zip(COLS, r + [None] * (11 - len(r))))
        recs.append((str(d["name"] or ""), num(d["price"]), num(d["sales"]), str(d["shop"] or "")))
    total = len(recs)
    all_sales = [s for _, _, s, _ in recs]
    out = {
        "_generated_by": "build_stats.py",
        "_source": "30_数据/选品数据/llf_goods_all.json",
        "_baseline": {
            "商品数": total,
            "已售中位": med(all_sales),
            "已售合计": int(sum(s for s in all_sales if s)),
            "价格中位": med([p for _, p, _, _ in recs]),
            "价格p75": q([p for _, p, _, _ in recs], 0.75),
        },
        "families": {},
    }
    for f in fam["families"]:
        kws = [k.casefold() for k in f["kw"]]
        hits = [x for x in recs if any(k in x[0].casefold() for k in kws)]
        sales = [h[2] for h in hits]
        prices = [h[1] for h in hits]
        top = sorted([h for h in hits if h[2]], key=lambda x: -x[2])[:3]
        out["families"][f["fam"]] = {
            "kw": f["kw"],
            "在售数": len(hits),
            "已售中位": med(sales),
            "已售均值": round(st.mean([s for s in sales if s is not None]), 1) if any(s is not None for s in sales) else None,
            "已售合计": int(sum(s for s in sales if s)),
            "价格中位": med(prices),
            "价格p25": q(prices, 0.25),
            "价格p75": q(prices, 0.75),
            "动销率%": round(100.0 * sum(1 for s in sales if s) / len(hits), 1) if hits else None,
            "样例": [{"名": t[0][:40], "价": t[1], "已售": int(t[2]) if t[2] else None} for t in top],
        }
    with open(os.path.join(HERE, "family_stats.json"), "w", encoding="utf-8") as fp:
        json.dump(out, fp, ensure_ascii=False, indent=1)
    print("families:", len(out["families"]), "| goods:", total, "| baseline median sales:", out["_baseline"]["已售中位"])
    for k in ["考研", "教资", "国考", "初级会计", "一建", "特种设备", "应急特种作业", "生活技能证", "幼小衔接"]:
        v = out["families"].get(k)
        if v:
            print(f"  {k}: 在售 {v['在售数']} / 已售中位 {v['已售中位']} / 价格中位 {v['价格中位']}")


if __name__ == "__main__":
    main()
