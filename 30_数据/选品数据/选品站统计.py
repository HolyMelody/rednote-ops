#!/usr/bin/env python3
# 复算 data.liuliangfeng.com 全量导出的口径与统计。
# 输入：交付/选品数据分析/数据/llf_goods_all.json（30,887 行）、llf_shops_all.json（8,835 行）
# 列：商品 = [name, cate, shop, price, sales, fans, shop_sales, shop_growth, growth, prec, pid]
#     店铺 = [name, shop_sales, fans, growth, id]
# 输出：交付/选品站统计.json
import json, statistics as st

BASE = "/home/user/Doubao/chats/38461477659367170/交付/选品数据分析/数据"
OUT = "/home/user/Doubao/chats/38461477659367170/交付/选品站统计.json"

g = json.load(open(f"{BASE}/llf_goods_all.json"))
s = json.load(open(f"{BASE}/llf_shops_all.json"))


def f(x):
    try:
        return float(x)
    except Exception:
        return None


def q(v, p):
    v = sorted(v)
    return v[int(round((len(v) - 1) * p))]


price = [f(r[3]) for r in g if f(r[3]) is not None]
sales = [f(r[4]) for r in g if f(r[4]) is not None]
fans = [f(r[5]) for r in g if f(r[5]) is not None]
growth = [f(r[8]) for r in g if f(r[8]) is not None]
ratio = [f(r[4]) / f(r[5]) for r in g if f(r[4]) and f(r[5])]
sfans = [f(r[2]) for r in s if f(r[2]) is not None]
gmv = sum(f(r[3]) * f(r[4]) for r in g if f(r[3]) and f(r[4]))
tot = sum(sales)
top1 = sum(sorted(sales, reverse=True)[: int(len(sales) * 0.01)])

KW = {
    "模板素材": ["模板", "ppt", "PPT", "素材", "设计", "字体", "海报", "壁纸", "头像"],
    "K12学科": ["小学", "初中", "初一", "初二", "初三", "高中", "期末", "专项练习", "教材", "课标", "人教版"],
    "心理测试/情绪": ["测评", "测试", "人格", "MBTI", "抑郁", "焦虑", "心理", "天赋", "七宗罪", "塔罗", "占卜"],
    "考研": ["考研", "管综", "经综", "复试", "西综", "英语一"],
    "职场考证": ["教资", "教师资格", "六级", "四级", "雅思", "托福", "会计", "CPA", "法考", "护士", "医师"],
    "校招实习": ["校招", "秋招", "春招", "实习", "招聘", "简历"],
    "考公考编": ["公基", "公务员", "事业单位", "行测", "申论", "选调", "三支一扶", "省考", "国考", "编制"],
}
buckets = {}
for name, kws in KW.items():
    sel = [r for r in g if any(k in r[0] for k in kws)]
    bs = sum(f(r[4]) or 0 for r in sel)
    bp = [f(r[3]) for r in sel if f(r[3])]
    buckets[name] = {
        "商品数": len(sel),
        "商品占比%": round(len(sel) / len(g) * 100, 1),
        "已售占比%": round(bs / tot * 100, 1),
        "价格中位": round(st.median(bp), 2) if bp else None,
        "单品已售中位": st.median([f(r[4]) for r in sel if f(r[4]) is not None]) if sel else 0,
    }

out = {
    "数据版本": "2026-12-20 19:01:37（站点自报，导出时已超 36 小时）",
    "导出时间": "2026-12-23 09:27",
    "商品数": len(g),
    "店铺数": len(s),
    "价格": {
        "中位": st.median(price), "均值": round(st.mean(price), 2),
        "p10": q(price, .1), "p25": q(price, .25), "p75": q(price, .75),
        "p90": q(price, .9), "p99": q(price, .99),
        "≤1元": sum(1 for x in price if x <= 1),
        "≤9.9元": sum(1 for x in price if x <= 9.9),
        "≤9.9元占比%": round(sum(1 for x in price if x <= 9.9) / len(price) * 100, 1),
        ">30元": sum(1 for x in price if x > 30),
    },
    "已售": {
        "合计": tot, "中位": st.median(sales), "均值": round(st.mean(sales), 1),
        "≥10000": sum(1 for x in sales if x >= 10000),
        "≥1000": sum(1 for x in sales if x >= 1000),
        "<100": sum(1 for x in sales if x < 100),
        "<100占比%": round(sum(1 for x in sales if x < 100) / len(sales) * 100, 1),
        "top1%商品占全部已售%": round(top1 / tot * 100, 1),
    },
    "GMV粗估_元": gmv,
    "日增": {
        "有值": len(growth), "覆盖%": round(len(growth) / len(g) * 100, 1),
        "正日增": sum(1 for x in growth if x > 0),
        "正日增占比%": round(sum(1 for x in growth if x > 0) / len(growth) * 100, 1),
        "中位": st.median(growth), "p90": round(q(growth, .9), 2),
    },
    "销量精度": {"exact": sum(1 for r in g if r[9] == "exact"),
              "approximate": sum(1 for r in g if r[9] == "approximate"),
              "missing": sum(1 for r in g if r[9] == "missing")},
    "分类字段": {str(k): sum(1 for r in g if r[1] == k) for k in {r[1] for r in g}},
    "粉销比": {"中位": round(st.median(ratio), 2), ">50占比%": round(sum(1 for x in ratio if x > 50) / len(ratio) * 100, 1)},
    "店铺": {"粉丝中位": st.median(sfans), "粉丝<1000": sum(1 for x in sfans if x < 1000),
             "低粉高销店铺": len([r for r in s if f(r[2]) is not None and f(r[2]) < 1000 and (f(r[1]) or 0) > 1000 and (f(r[3]) or 0) > 0])},
    "关键词粗分": buckets,
    "TOP商品": [[r[0], r[2], r[3], r[4], r[8], r[1]] for r in sorted(g, key=lambda r: -(f(r[4]) or 0))[:10]],
    "TOP店铺": [[r[0], r[1], r[2], r[3]] for r in sorted(s, key=lambda r: -(f(r[1]) or 0))[:10]],
}

json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1)[:1500])
print("saved:", OUT)
