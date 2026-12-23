#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""离线选品站自检脚本：行数、外链、JS 语法、体积。结果写入 check.txt。"""
import json, os, re, glob, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
lines = []

def log(s=""):
    lines.append(s)
    print(s)

def load_js(fname, var):
    txt = open(os.path.join(DATA, fname), encoding="utf-8").read()
    m = re.search(rf"window\.{var}\s*=\s*(.*);\s*$", txt, re.S)
    return json.loads(m.group(1))

goods = load_js("goods.js", "GOODS")
shops = load_js("shops.js", "SHOPS")
meta = load_js("meta.js", "META")
agg = load_js("agg.js", "AGG")

log("== 行数校验 ==")
log(f"商品行数: {len(goods)} (期望 30887) -> {'PASS' if len(goods) == 30887 else 'FAIL'}")
log(f"店铺行数: {len(shops)} (期望 8835) -> {'PASS' if len(shops) == 8835 else 'FAIL'}")
log(f"赛道数: {len(agg['stages'])}; 同款组数: {len(agg['same'])}; 日增榜条数: {len(agg['daily'])}")

log("\n== 外链扫描（页面不得引用任何远程资源/接口）==")
# 资源引用形式：src=/href=/url()=/fetch=/import=/XHR
ref_pat = re.compile(r'(?:src|href)\s*=\s*["\']https?://|url\(\s*["\']?https?://|fetch\(\s*["\']https?://|import\(\s*["\']https?://')
bad = []
for f in ["index.html", "app.js", "style.css"]:
    txt = open(os.path.join(HERE, f), encoding="utf-8").read()
    if ref_pat.search(txt):
        bad.append(f)
# 数据文件内标题原文可能含链接，属内容而非资源请求，单列信息
data_urls = 0
for f in glob.glob(os.path.join(DATA, "*.js")):
    txt = open(f, encoding="utf-8").read()
    data_urls += len(re.findall(r"https?://[^\s\"'<>)]+", txt))
log(f"远程资源引用命中: {len(bad)} -> {'PASS' if not bad else 'FAIL'}")
for f in bad:
    log(f"  {f}")
log(f"数据标题原文内嵌链接（内容，非资源请求）: {data_urls} 处")

log("\n== JS 语法校验（node --check，若 node 可用）==")
node = subprocess.run(["bash", "-lc", "command -v node"], capture_output=True, text=True)
if node.returncode == 0 and node.stdout.strip():
    r = subprocess.run(["node", "--check", os.path.join(HERE, "app.js")], capture_output=True, text=True)
    log(f"app.js 语法: {'PASS' if r.returncode == 0 else 'FAIL ' + r.stderr}")
else:
    log("node 不可用，跳过 JS 语法校验（NOT RUN）")

log("\n== 体积统计 ==")
pkg_files = []
for root, _, fs in os.walk(HERE):
    for fn in fs:
        p = os.path.join(root, fn)
        if os.path.basename(p) == "check.txt":
            continue
        pkg_files.append(p)
total = sum(os.path.getsize(p) for p in pkg_files)
for p in sorted(pkg_files):
    log(f"  {os.path.getsize(p):>10,} B  {os.path.relpath(p, HERE)}")
log(f"整包合计: {total:,} B ({total / 1024 / 1024:.2f} MB) -> {'PASS' if total <= 15 * 1024 * 1024 else 'FAIL'}")

log("\n== 概览数字 ==")
log(f"商品数 {meta['goods_n']} / 店铺数 {meta['shops_n']} / GMV 粗估 {meta['gmv']:,.2f} 元 / 价格中位 {meta['price_median']} / 累计已售 {meta['sales_total']:,}")

with open(os.path.join(HERE, "check.txt"), "w", encoding="utf-8") as fp:
    fp.write("\n".join(lines) + "\n")

sys.exit(0 if not bad and len(goods) == 30887 and len(shops) == 8835 else 1)
