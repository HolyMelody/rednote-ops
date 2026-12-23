#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
离线选品站数据构建脚本（python3 标准库 + pandas 读 pkl，可重跑）。

输入（只读，不改动原文件）：
  ../选品数据分析/数据/llf_goods_all.json   30,887 行商品
  ../选品数据分析/数据/llf_shops_all.json    8,835 行店铺
  ../选品数据分析/labeled_v.pkl             带赛道粗分/归一化标题的标注表（按 pid 关联）
输出（写入本目录 data/）：
  data/meta.js    概览与质量统计
  data/goods.js   商品记录（紧凑数组）
  data/shops.js   店铺记录（含在售商品数/商品已售）
  data/agg.js     赛道、价带、同款、日增榜聚合
"""
import json, os, re, statistics as st
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, "..", "选品数据分析"))
DATA = os.path.join(SRC, "数据")
OUT = os.path.join(HERE, "data")
os.makedirs(OUT, exist_ok=True)

VERSION = "2026-12-20 19:01:37"
FRESHNESS = "数据版本 2026-12-20 19:01:37（站点自报），导出时已超 36 小时；本页数据仅作历史参考，非实时、非官方。"

# ---------- 读取原始数据 ----------
goods_raw = json.load(open(os.path.join(DATA, "llf_goods_all.json"), encoding="utf-8"))
shops_raw = json.load(open(os.path.join(DATA, "llf_shops_all.json"), encoding="utf-8"))


def fnum(x):
    try:
        return float(x)
    except Exception:
        return None


# 标注表按 pid 关联：stage（赛道粗分）、nname（归一化标题）
stage_map, nname_map = {}, {}
try:
    import pickle
    import pandas as pd
    df = pd.read_pickle(os.path.join(SRC, "labeled_v.pkl"))
    for _, r in df.iterrows():
        pid = r.get("pid")
        if pid is None:
            continue
        stage_map[pid] = None if pd.isna(r.get("stage")) else str(r.get("stage"))
        nname_map[pid] = None if pd.isna(r.get("nname")) else str(r.get("nname"))
except Exception as e:
    print("[warn] 标注表读取失败，赛道字段置为未归类：", e)


def norm_title(t):
    t = re.sub(r"[【\[（(].*?[】\]）)]", "", t or "")
    t = re.sub(r"[^一-龥a-zA-Z0-9]", "", t)
    return t[:24]


# 商品记录：[name, cate, stage, shop, price, sales, fans, growth, pid]
goods = []
prices, sales_all, growth_all = [], [], []
prec = {"exact": 0, "approximate": 0, "missing": 0}
cate_null = growth_null = growth_zero = sales_missing = 0
for r in goods_raw:
    name, cate, shop, price_s, sales_s, fans_s, _ss, _sg, growth_s, prec_s, pid = r
    price = fnum(price_s)
    sales = fnum(sales_s)
    fans = fnum(fans_s)
    growth = fnum(growth_s)
    stage = stage_map.get(pid) or "未归类"
    nname = nname_map.get(pid) or norm_title(name)
    goods.append([
        name,
        cate if cate else None,
        stage,
        shop,
        round(price, 2) if price is not None else None,
        int(sales) if sales is not None else None,
        int(fans) if fans is not None else None,
        round(growth, 4) if growth is not None else None,
        pid,
        nname,
    ])
    if price is not None:
        prices.append(price)
    if sales is not None:
        sales_all.append(sales)
    if growth is not None:
        growth_all.append(growth)
        if growth == 0:
            growth_zero += 1
    else:
        growth_null += 1
    if sales is None:
        sales_missing += 1
    if cate is None:
        cate_null += 1
    prec[prec_s] = prec.get(prec_s, 0) + 1

n_goods = len(goods)
gmv = sum((g[4] or 0) * (g[5] or 0) for g in goods)

# ---------- 店铺聚合 ----------
shop_goods_n, shop_goods_sales = {}, {}
for g in goods:
    shop_goods_n[g[3]] = shop_goods_n.get(g[3], 0) + 1
    shop_goods_sales[g[3]] = shop_goods_sales.get(g[3], 0) + (g[5] or 0)

shops = []
for r in shops_raw:
    name, sales_s, fans_s, growth_s, sid = r
    sales, fans, growth = fnum(sales_s), fnum(fans_s), fnum(growth_s)
    shops.append([
        name,
        int(sales) if sales is not None else None,
        int(fans) if fans is not None else None,
        round(growth, 4) if growth is not None else None,
        sid,
        shop_goods_n.get(name, 0),
        shop_goods_sales.get(name, 0),
    ])
n_shops = len(shops)

# ---------- 赛道聚合 ----------
stages = {}
for g in goods:
    s = g[2]
    d = stages.setdefault(s, {"n": 0, "sales": 0, "prices": [], "sales_list": []})
    d["n"] += 1
    d["sales"] += g[5] or 0
    if g[4] is not None:
        d["prices"].append(g[4])
    if g[5] is not None:
        d["sales_list"].append(g[5])

stage_rows = []
total_sales = sum(sales_all)
for s, d in stages.items():
    stage_rows.append({
        "stage": s,
        "n": d["n"],
        "share": round(d["n"] / n_goods * 100, 2),
        "sales": d["sales"],
        "sales_share": round(d["sales"] / total_sales * 100, 2) if total_sales else 0,
        "price_median": round(st.median(d["prices"]), 2) if d["prices"] else None,
        "sales_median": round(st.median(d["sales_list"]), 1) if d["sales_list"] else None,
    })
stage_rows.sort(key=lambda x: -x["n"])

# ---------- 价带聚合 ----------
BINS = [(0, 1, "0-1元"), (1, 2, "1-2元"), (2, 3, "2-3元"), (3, 5, "3-5元"),
        (5, 10, "5-10元"), (10, 20, "10-20元"), (20, 30, "20-30元"),
        (30, 50, "30-50元"), (50, 100, "50-100元"), (100, 300, "100-300元"),
        (300, 1e12, "300元以上")]
buckets = []
for lo, hi, lab in BINS:
    sel = [g for g in goods if g[4] is not None and lo <= g[4] < hi]
    buckets.append({
        "bucket": lab,
        "n": len(sel),
        "sales": sum(g[5] or 0 for g in sel),
        "gmv": round(sum((g[4] or 0) * (g[5] or 0) for g in sel), 2),
    })

# ---------- 同款竞争（按归一化标题聚组） ----------
groups = {}
for g in goods:
    nname = g[9]
    groups.setdefault(nname, []).append(g)
same = []
for nname, gs in groups.items():
    if len(gs) < 2:
        continue
    shop_set = {x[3] for x in gs}
    prices_g = [x[4] for x in gs if x[4] is not None]
    sales_g = [x[5] or 0 for x in gs]
    same.append({
        "title": nname,
        "shops": len(shop_set),
        "goods_n": len(gs),
        "sales": sum(sales_g),
        "gmv": round(sum((x[4] or 0) * (x[5] or 0) for x in gs), 2),
        "price_min": round(min(prices_g), 2) if prices_g else None,
        "price_max": round(max(prices_g), 2) if prices_g else None,
    })
same.sort(key=lambda x: -x["sales"])

# ---------- 日增榜 ----------
daily = [g for g in goods if g[7] is not None and g[7] > 0]
daily.sort(key=lambda x: -x[7])
daily_top = [{
    "name": g[0], "shop": g[3], "price": g[4], "sales": g[5],
    "growth": g[7], "stage": g[2],
} for g in daily[:300]]

# ---------- 汇总写出 ----------
meta = {
    "version": VERSION,
    "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "freshness": FRESHNESS,
    "goods_n": n_goods,
    "shops_n": n_shops,
    "gmv": round(gmv, 2),
    "price_median": round(st.median(prices), 2),
    "sales_total": int(total_sales),
    "sales_median": round(st.median(sales_all), 1),
    "prec": prec,
    "prec_exact_cover": round(prec["exact"] / n_goods * 100, 2),
    "quality": {
        "cate_null": cate_null,
        "growth_null": growth_null,
        "growth_zero": growth_zero,
        "growth_present": len(growth_all),
        "growth_positive": len(daily),
        "sales_missing": sales_missing,
    },
}

agg = {
    "stages": stage_rows,
    "buckets": buckets,
    "same": same,
    "daily": daily_top,
    "daily_coverage": {
        "present": len(growth_all),
        "null": growth_null,
        "zero": growth_zero,
        "positive": len(daily),
        "total": n_goods,
    },
}

# 去掉 goods 数组里的 nname 辅助列（前端同款用 agg.same）
goods_out = [g[:9] for g in goods]


def write_js(fname, var, obj):
    path = os.path.join(OUT, fname)
    with open(path, "w", encoding="utf-8") as fp:
        fp.write(f"window.{var} = ")
        json.dump(obj, fp, ensure_ascii=False, separators=(",", ":"))
        fp.write(";\n")
    return path


write_js("meta.js", "META", meta)
write_js("goods.js", "GOODS", goods_out)
write_js("shops.js", "SHOPS", shops)
write_js("agg.js", "AGG", agg)

print(json.dumps({
    "goods_n": n_goods, "shops_n": n_shops, "gmv": round(gmv, 2),
    "price_median": meta["price_median"], "sales_total": int(total_sales),
    "stages": len(stage_rows), "same_groups": len(same), "daily_top": len(daily_top),
}, ensure_ascii=False, indent=1))
