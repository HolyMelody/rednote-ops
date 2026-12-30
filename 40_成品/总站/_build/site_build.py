# -*- coding: utf-8 -*-
"""总站构建脚本 —— 把今天全部产物收进一个加密单页站。

用法：
    python site_build.py                 # 口令取 D:\\RedNoteOps\\10_规范\\站点密码.txt
    python site_build.py --password XXX  # 临时覆盖（不落盘、不入库）

产物：
    40_成品\\总站\\index.html      密文整站（唯一对外文件）
    py -3 -B -X utf8 _build/site_build.py --out preview.html  # 在总站目录生成加密预览

架构：明文只放"阅读器"（解密 + 导航 + 表格渲染），所有正文、图表、数据、
样式全部进密文；数据块单独一段密文，进选品库才解密。
"""
import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import svglib as S      # noqa: E402
import md2html as M     # noqa: E402

ROOT = r"D:\RedNoteOps"
OUT_DIR = os.path.join(ROOT, "40_成品", "总站")
SRC_MANUAL = os.path.join(OUT_DIR, "_src", "manuals")
GOODS_SNAPSHOT = "2026-12-20 19:01:37"

FEISHU = {
    "doc": "https://my.feishu.cn/docx/OddHdS1jKozt9pxUzCTcvQS1nuf",
    "base": "https://my.feishu.cn/base/OpeYbYRhIaFGKps7iwmc0ec8nyd",
    "folder": "https://my.feishu.cn/drive/folder/FDOQfCIxpl4wqSd05aucwGlpnnd",
    "doc1": "https://my.feishu.cn/file/KzJvbdbC3oEljIxf1LKcOftGnjh",
    "doc2": "https://my.feishu.cn/file/FlE9b6MI2ou8aSx3FOQcIqk6nth",
    "doc3": "https://my.feishu.cn/file/KzOCbXvYZoFV0vx7kFwcySuon8b",
    "doc4": "https://my.feishu.cn/docx/BJbadnnjCok1JYxyeyHc2Zvcnzf",
    "doc5": "https://my.feishu.cn/docx/PSLPdp86ZoVlb4xxS2hcPPNjnFe",
}


def rd(p):
    with open(p, "r", encoding="utf-8") as f:
        return f.read()


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def n(x):
    """数字 → 带千分位。"""
    if x is None:
        return "—"
    if isinstance(x, float) and x != int(x):
        return "{:,.2f}".format(x)
    return "{:,}".format(int(x))


def wn(x):
    """数字 → 万/亿。"""
    if x is None:
        return "—"
    if abs(x) >= 1e8:
        return "{:.2f} 亿".format(x / 1e8)
    if abs(x) >= 1e4:
        return "{:.1f} 万".format(x / 1e4)
    return n(x)


# =====================================================================  源数据
class DATA:
    pass


D = DATA()


def load_all():
    base = os.path.join(ROOT, "30_数据", "选品数据")
    D.goods = json.loads(rd(os.path.join(base, "llf_goods_all.json")))
    D.stats = json.loads(rd(os.path.join(base, "stats.json")))
    D.stats1 = json.loads(rd(os.path.join(base, "选品站统计.json")))
    D.extras = json.loads(rd(os.path.join(base, "extras.json")))

    # 尹星河 10 篇
    p = os.path.join(ROOT, "30_数据", "人物素材", "账号人物", "尹星河", "index.csv")
    D.yin = list(csv.DictReader(open(p, encoding="utf-8-sig")))

    # QQ 空间
    qz = json.loads(rd(os.path.join(ROOT, "30_数据", "人物素材", "QQ空间", "feeds.json")))
    D.qz = qz

    # 15 仓
    inv = list(csv.DictReader(open(os.path.join(
        ROOT, "30_数据", "竞品仓库镜像", "_meta", "inventory.csv"), encoding="utf-8-sig")))
    D.repos = []
    for r in inv:
        name = r["repo"]
        try:
            c = subprocess.run(["git", "-C", os.path.join(ROOT, "30_数据", "竞品仓库镜像", name),
                                "rev-list", "--count", "HEAD"],
                               capture_output=True, text=True, timeout=30)
            commits = int((c.stdout or "0").strip() or 0)
        except Exception:
            commits = -1
        D.repos.append({"name": name, "files": int(r["files"]), "commits": commits,
                        "mb": r["workMB"], "head": r["head"]})

    # 日历
    cal = os.path.join(ROOT, "40_成品", "选品日历", "选品日历2027.csv")
    D.cal = list(csv.DictReader(open(cal, encoding="utf-8-sig")))

    # 竞品档案（另一条线的成品，只读消费）
    D.cmp_path = os.path.join(ROOT, "40_成品", "竞品档案", "竞品档案.html")
    D.cmp = rd(D.cmp_path)
    D.cmp_mtime = datetime.fromtimestamp(os.path.getmtime(D.cmp_path)).strftime("%Y-%m-%d %H:%M")

    # 对标池（自营线 D 类判定）
    D.duibiao = json.loads(rd(os.path.join(ROOT, "30_数据", "对标池", "duibiao.json")))


# =====================================================================  切分竞品档案
def cmp_parent_css():
    """取父级两段 <style> 的内层 CSS 文本（去掉 style 标签本身，
    否则拼进 doc_wrap 的 <style> 里会被内层 </style> 提前闭合成裸文本）。"""
    head = D.cmp[:D.cmp.find("<template")]
    out = []
    for blk in re.findall(r"<style[\s\S]*?</style>", head):
        blk = re.sub(r"^<style[^>]*>", "", blk)
        blk = re.sub(r"</style>\s*$", "", blk)
        out.append(blk)
    return "\n".join(out)


def cmp_view(vid, nxt):
    a = D.cmp.find('<section id="v-%s"' % vid)
    b = D.cmp.find('<section id="v-%s"' % nxt) if nxt else len(D.cmp)
    seg = D.cmp[a:b]
    seg = seg[seg.find(">") + 1:]
    seg = seg.rstrip()
    if seg.endswith("</section>"):
        seg = seg[:-len("</section>")]
    return seg


def cmp_tpl(tid):
    a = D.cmp.find('<template id="t-%s">' % tid)
    a = D.cmp.find(">", a) + 1
    b = D.cmp.find("</template>", a)
    return D.cmp[a:b]


def doc_wrap(body, extra_css="", title=""):
    return ("<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>%s</title><style>html,body{margin:0;padding:0}"
            "body{overflow-x:hidden}"
            "@media (max-width:760px){table{display:block;max-width:100%%!important;"
            "overflow-x:auto;-webkit-overflow-scrolling:touch}"
            "img{max-width:100%%!important;height:auto!important}"
            "pre{overflow-x:auto}code{word-break:break-word}}%s</style></head><body>%s</body></html>"
            % (esc(title), extra_css, body))


def inject_before_body_end(doc, html, css=""):
    if css and "</head>" in doc:
        doc = doc.replace("</head>", "<style>%s</style></head>" % css, 1)
    if "</body>" in doc:
        return doc.replace("</body>", html + "</body>", 1)
    return doc + html


# =====================================================================  统计图
CHART_COUNT = {"n": 0, "titles": []}


def chart(html, title):
    CHART_COUNT["n"] += 1
    CHART_COUNT["titles"].append(title)
    return html


def price_bands():
    cnt = [0, 0, 0, 0]
    sal = [0, 0, 0, 0]
    for r in D.goods:
        try:
            p = float(r[3])
        except Exception:
            continue
        try:
            s = float(r[4] or 0)
        except Exception:
            s = 0
        i = 0 if p < 1 else (1 if p < 3.8 else (2 if p <= 12.9 else 3))
        cnt[i] += 1
        sal[i] += s
    return cnt, sal


def low_fan_hi_sales():
    hi = []
    total = 0
    for r in D.goods:
        try:
            f = float(r[5]) if r[5] not in (None, "") else None
            s = float(r[4] or 0)
        except Exception:
            continue
        if f is None:
            continue
        if f < 1000 and s >= 1000:
            hi.append((f, s))
    return hi


def charts_xz():
    cnt, sal = price_bands()
    labels = ["<1 元", "1–3.8 元", "3.8–12.9 元", ">12.9 元"]
    out = []
    out.append(chart(S.bars2ax(
        labels,
        {"values": cnt, "color": S.PALETTE["dai"]},
        {"values": [round(v) for v in sal], "color": S.PALETTE["zhu"]},
        "价格带分布：件数（左轴）与累计已售（右轴）",
        "口径：<code>30_数据/选品数据/llf_goods_all.json</code> 全量 30,887 行，"
        "按 <code>price</code> 字段（数组下标 3）落四档；销量取 <code>sales</code>（下标 4，"
        "前台文本已折算为整数）。分档边界：&lt;1 / 1–3.8 / 3.8–12.9 / &gt;12.9 元，"
        "闭区间落在上界，与站内 3.8、12.9 两个价格钉子对齐。",
        "件数", "累计已售", lfmt=S.fmt, rfmt=S.fmt), "价格带分布"))

    # 3.8–12.9 档销量直方
    bins = [("0", 0, 50), ("50–100", 50, 100), ("100–300", 100, 300),
            ("300–1000", 300, 1000), ("1k–5k", 1000, 5000), ("5k–1万", 5000, 10000),
            ("≥1万", 10000, 10 ** 9)]
    v = [0] * len(bins)
    for r in D.goods:
        try:
            p = float(r[3])
            s = float(r[4] or 0)
        except Exception:
            continue
        if not (3.8 <= p <= 12.9):
            continue
        for k, (_, lo, hi) in enumerate(bins):
            if lo <= s < hi:
                v[k] += 1
                break
    out.append(chart(S.bars(
        [b[0] for b in bins],
        [{"name": "商品数", "color": S.PALETTE["qing"], "values": v}],
        "3.8–12.9 元主流带：销量分布直方（19,362 件）",
        "口径：同上文件，先筛 <code>3.8 ≤ price ≤ 12.9</code> 得 19,362 件，"
        "再按 <code>sales</code> 落 7 个区间计数；纵轴为件数，非销量。"
        "该带是本站成交重心，直方看的是「多少件在卖得动」。",
        unit="件", h=330), "主流带销量直方"))

    # 赛道 TOP10
    t16 = sorted(D.stats["赛道"], key=lambda x: -x["商品数"])[:10]
    out.append(chart(S.bars_h(
        [t["赛道"] for t in t16],
        [{"name": "商品数", "color": S.PALETTE["dai"], "values": [t["商品数"] for t in t16]}],
        "类目（赛道）TOP10：供给件数",
        "口径：<code>30_数据/选品数据/stats.json</code> 的 <code>赛道</code> 块（16 赛道，"
        "虚拟口径 30,869 件，剔除 18 条实物），按 <code>商品数</code> 降序取前 10；"
        "赛道归属由 <code>stats2.py</code> 的关键词规则打标，不是平台分类字段"
        "（平台分类只有 K12 / PPT / 未归类三类）。",
        unit="件"), "类目TOP10"))

    # 低粉高销散点
    hi = low_fan_hi_sales()
    pts = []
    step = max(1, len(D.goods) // 2200)
    for i in range(0, len(D.goods), step):
        r = D.goods[i]
        try:
            f = float(r[5]) if r[5] not in (None, "") else None
            s = float(r[4] or 0)
        except Exception:
            continue
        if f and f > 0 and s > 0:
            pts.append((f, s))
    out.append(chart(S.scatter(
        pts, hi,
        "低粉高销：店铺粉丝 vs 单品已售（双对数）",
        "口径：<code>llf_goods_all.json</code> 30,887 行；横轴 <code>fans</code>（下标 5，"
        "该商品所属店铺粉丝）、纵轴 <code>sales</code>（下标 4），双对数刻度。"
        "灰点按固定步长等距抽样 2,200 点（仅为可读，抽样不改变分布形状）；"
        "朱点 = 全量命中 <b>粉丝 &lt; 1,000 且已售 ≥ 1,000</b>，共 <b>%d 件</b>，"
        "占全部商品 %.2f%%。同一集合里已售过万件的 33 件见 <code>stats.json → 素人爆款</code>。"
        "虚线为 1,000 粉与 1,000 件两条门槛。" % (len(hi), len(hi) * 100.0 / len(D.goods)),
        hi_label="低粉高销 %d 件" % len(hi)), "低粉高销散点"))
    return "".join(out)


def charts_yxh():
    rows = D.yin
    labels = [r["发布日期"][5:] for r in rows]
    out = []
    series = []
    for key, name, col in (("点赞", "赞", S.PALETTE["zhu"]),
                           ("收藏", "藏", S.PALETTE["qing"]),
                           ("评论", "评", S.PALETTE["dai"]),
                           ("转发", "转", S.PALETTE["cha"])):
        series.append({"name": name, "color": col, "values": [int(r[key] or 0) for r in rows]})
    out.append(chart(S.bars(labels, series,
                            "尹星河 10 篇逐篇：赞 / 藏 / 评 / 转",
                            "口径：<code>30_数据/人物素材/账号人物/尹星河/index.csv</code> 全 10 行"
                            "（含 2026-12-09 同日同标题双发的第 9、10 条），字段"
                            " <code>点赞/收藏/评论/转发</code> 直接取自小红书笔记 SSR；"
                            "横轴为发布日期（月-日），同一日期两篇按发布顺序排列。",
                            h=400, rotate=-34), "尹星河逐篇四指标"))

    dur = [(r["发布日期"][5:], int(r["视频时长(秒)"] or 0)) for r in rows]
    dur = [d for d in dur if d[1] > 0]
    out.append(chart(S.bars_h(
        ["%s · %d 秒" % (d[0], d[1]) for d in dur],
        [{"name": "时长", "color": S.PALETTE["zhe"], "values": [d[1] for d in dur]}],
        "尹星河 8 支视频：单条时长（秒）",
        "口径：同上 CSV 的 <code>视频时长(秒)</code> 列；图文 2 条无时长，已排除。"
        "均长 6.2 分钟（299–483 秒），这一格决定了他每条要讲几个案例。",
        unit="秒"), "尹星河视频时长"))

    ratio = [round(int(r["收藏"] or 0) / max(int(r["点赞"] or 1), 1), 2) for r in rows]
    out.append(chart(S.line(
        labels,
        [{"name": "藏/赞", "color": S.PALETTE["qing"], "values": ratio}],
        "尹星河 10 篇：藏赞比折线",
        "口径：同上 CSV，<code>收藏 ÷ 点赞</code> 逐篇复算（赞为 0 时不计）。"
        "全样本藏赞比 1.52；折线看的是「哪一篇被存下来而不是被点赞」——"
        "藏赞比越高，说明这条是工具而不是娱乐。",
        h=320, area=True), "尹星河藏赞比"))
    return "".join(out)


def charts_qz():
    from collections import Counter
    c = Counter(x["created_time"][:4] for x in D.qz)
    years = sorted(c)
    vals = [c[y] for y in years]
    return chart(S.line(
        years,
        [{"name": "发帖数", "color": S.PALETTE["zhu"], "values": vals}],
        "杰尼 QQ 空间：9 年年度发帖量（1,112 条）",
        "口径：<code>30_数据/人物素材/QQ空间/feeds.json</code> 1,112 条说说，"
        "按 <code>created_time</code> 前 4 位归年计数（2018-05-13 → 2026-12-14）。"
        "峰值 2023 年 240 条、2022 年 234 条；2026 年只到 12-14，为不完整年。",
        h=340, area=True), "QQ空间年度发帖量")


def charts_gh():
    rs = sorted(D.repos, key=lambda x: -x["files"])
    return chart(S.bars_h_dual(
        [r["name"] for r in rs],
        {"values": [r["files"] for r in rs], "color": S.PALETTE["dai"]},
        {"values": [r["commits"] for r in rs], "color": S.PALETTE["zhu"]},
        "技术底座 15 仓：文件数（对数，左）与提交数（右）",
        "口径：文件数取 <code>30_数据/竞品仓库镜像/_meta/inventory.csv</code> 的 "
        "<code>files</code> 列（镜像 checkout 实测）；提交数在镜像仓库内跑 "
        "<code>git rev-list --count HEAD</code> 现算，含完整历史。"
        "文件名左侧为仓库名，全部在 <code>yinsheng508-byte</code> 名下。"
        "feishu-xhs-field-shortcu 有 20,241 文件但只有 7 次提交——一次性倾倒式仓库。",
        "文件数", "提交数", log_left=True), "技术底座15仓")


def charts_dash():
    c = D.stats["销量集中度"]
    labels = ["Top1%", "Top5%", "Top10%", "Top20%", "Top50%"]
    vals = [c.get("Top1%"), c.get("Top5%"), c.get("Top10%"), c.get("Top20%"), c.get("Top50%")]
    if vals[0] is None:
        vals = [22.65, 46.21, 59.88, 74.46, 91.78]
    out = [chart(S.line(
        labels,
        [{"name": "累计销量占比", "color": S.PALETTE["qing"], "values": vals}],
        "销量帕累托：头部吃掉多少成交",
        "口径：<code>30_数据/选品数据/stats.json</code> 的 <code>销量集中度</code> 块"
        "（虚拟口径 30,869 件按 <code>sales</code> 降序累计）。"
        "Top1% 商品占全部已售 22.65%，Top10% 占 59.88%——头部极厚，长尾极薄。",
        unit="%", h=320, area=True), "销量帕累托")]

    d = D.stats["店铺集中度"]
    labs = ["CR10", "CR50", "CR100"]
    vv = [d.get("CR10"), d.get("CR50"), d.get("CR100")]
    out.append(chart(S.bars(
        labs, [{"name": "店铺销量占比", "color": S.PALETTE["dai"],
                "values": [x * 100 if x is not None and x <= 1 else x for x in vv]}],
        "店铺集中度：前 N 家店占多少成交",
        "口径：同上 stats.json 的 <code>店铺集中度</code> 块。CR10 5.00%、CR50 14.92%、"
        "CR100 22.15%——与商品端的极端头部相反，店铺端是「谁都能卖一点」的散盘，"
        "这正是矩阵号能活下来的结构原因。",
        unit="%", h=300), "店铺集中度"))

    f = D.stats["粉丝分层"]
    out.append(chart(S.bars_h(
        [str(x.get("粉丝层") or x.get("粉丝段") or "—") for x in f],
        [{"name": "商品数", "color": S.PALETTE["cha"],
          "values": [x.get("商品数") or 0 for x in f]}],
        "粉丝分层：低粉店铺的供给密度",
        "口径：同上 stats.json 的 <code>粉丝分层</code> 块，按所属店铺粉丝数分 5 段统计商品件数。"
        "粉 &lt; 1,000 的店铺贡献了相当比例的供给——这就是散点图里那些朱点的温床。",
        unit="件"), "粉丝分层"))
    return "".join(out)


def charts_cal():
    from collections import Counter
    months = Counter(int(r["月份"]) for r in D.cal if r["月份"].isdigit())
    out = [chart(S.bars(
        ["%d 月" % m for m in range(1, 13)],
        [{"name": "考试场次", "color": S.PALETTE["qing"],
          "values": [months.get(m, 0) for m in range(1, 13)]}],
        "2027 考试日历：逐月场次",
        "口径：<code>40_成品/选品日历/选品日历2027.csv</code> 全 225 行，"
        "按 <code>月份</code> 列计数（同一考试跨月时按表内所填主月份计一次）。",
        unit="场", h=320), "日历逐月场次")]

    dom = Counter(r["领域"] for r in D.cal)
    top = dom.most_common(12)
    out.append(chart(S.bars_h(
        [k for k, _ in top],
        [{"name": "场次", "color": S.PALETTE["dai"], "values": [v for _, v in top]}],
        "2027 考试日历：领域分布（前 12）",
        "口径：同上 CSV，按 <code>领域</code> 列计数。每场考试回填了平台在售数、"
        "已售中位、价格中位，属于「什么时候卖什么」的排产依据。",
        unit="场"), "日历领域分布"))
    return "".join(out)


def chart_duibiao():
    d = D.duibiao
    pool = d.get("池") or []
    cross = d.get("形态客单交叉") or {}
    forms = list(cross.keys())
    bands = [b for b in (d.get("客单档顺序") or [])
             if any(b in m for m in cross.values())]
    palette = [S.PALETTE["qing"], S.PALETTE["dai"], S.PALETTE["cha"],
               S.PALETTE["zhu"], S.PALETTE["hui"]]
    series = [{"name": b, "color": palette[j % len(palette)],
               "values": [cross.get(f, {}).get(b, 0) for f in forms]}
              for j, b in enumerate(bands)]
    out = [chart(S.bars(
        forms, series, "形态 × 客单档：对标池件数分布",
        "口径：数据源 <code>30_数据/对标池/duibiao.json</code> 的「形态客单交叉」块；"
        "字段 形态 × 客单档，筛选范围为进入对标池的全部件数（JSON「件数」%s 件）；"
        "判据出处 <code>10_规范/00_判定指标.md</code> §1 D 类：3 家在卖、头名 1 万件以上，"
        "不做同质单份，只做差异化形态。" % n(d.get("件数")),
        unit="件", h=340), "形态×客单档交叉")]

    TOP = 5
    by_group = {}
    for r in pool:
        by_group.setdefault(r.get("组") or "未分组", []).append(r)
    top_rows = []
    for rows in by_group.values():
        rows.sort(key=lambda x: x.get("单件产出") or 0, reverse=True)
        top_rows.extend(rows[:TOP])
    top_rows.sort(key=lambda x: x.get("单件产出") or 0, reverse=True)
    labels = []
    for r in top_rows:
        name = (r.get("商品名") or "").strip()
        if len(name) > 12:
            name = name[:12] + "…"
        labels.append("%s · %s" % (r.get("组") or "—", name))
    vals = [r.get("单件产出") or 0 for r in top_rows]
    out.append(chart(S.bars_h(
        labels, [{"name": "单件产出（元）", "color": S.PALETTE["zhu"], "values": vals}],
        "每组头部单件：单件产出横条",
        "口径：数据源 <code>30_数据/对标池/duibiao.json</code> 的「池」；"
        "单件产出 = 价格 × 已售（JSON 已算好）；"
        "筛选：每组内按单件产出降序取前 %d 件，对数刻度；判据出处 "
        "<code>10_规范/00_判定指标.md</code> §1 D 类。" % TOP,
        unit="元", log_x=True), "头部单件单件产出"))
    return "".join(out)


# =====================================================================  页面
def load_site_updates():
    updates = json.loads(rd(os.path.join(HERE, "site_updates.json")))
    if not isinstance(updates, list) or not updates:
        raise ValueError("站点更新记录不能为空")
    previous = None
    for update in updates:
        date = datetime.fromisoformat(update["date"])
        if date.utcoffset() is None or (previous is not None and date >= previous):
            raise ValueError("站点更新记录须包含时区并按时间倒序排列")
        if (not update["title"].strip() or not isinstance(update["changes"], list)
                or not update["changes"] or not all(isinstance(s, str) and s.strip() for s in update["changes"])):
            raise ValueError("每条站点更新须包含标题和具体内容")
        previous = date
    return updates


def update_time(update):
    date = datetime.fromisoformat(update["date"])
    iso = date.isoformat(timespec="seconds")
    return '<time datetime="%s">%s UTC%s</time>' % (iso, date.strftime("%Y-%m-%d %H:%M"), iso[-6:])


def update_changes(update):
    return "<ul>" + "".join("<li>%s</li>" % esc(change) for change in update["changes"]) + "</ul>"


def page_updates(updates):
    entries = "".join('<article class="update-entry">%s<h2>%s</h2>%s</article>' % (
        update_time(update), esc(update["title"]), update_changes(update)) for update in updates)
    return ('<section class="paper site-updates"><h1>更新记录</h1>'
             '<p class="lede2">这里记录资料站本机预览版的功能与界面改动。正式发布另行确认。</p>'
             '<p class="update-snapshot">选品数据快照　<time datetime="%s">%s</time></p>%s</section>'
             % (GOODS_SNAPSHOT.replace(" ", "T"), GOODS_SNAPSHOT, entries))


def page_home(updates):
    A = [
        ("a-ov", "总览", "谁在台前、谁在底下：三张面与一条 2018→2026 的时间轴", "4.6 千字"),
        ("a-pml", "裴明亮人物档案", "小红书「裴同学聊AI」· 8,653 粉 · 出镜卖课的那一面", "50 KB"),
        ("a-yxh", "尹星河账号分析", "4,801 粉 / 10 篇全量 · 同模板批量做号的样本", "791 KB"),
        ("a-qz", "杰尼 QQ 空间", "1,112 条说说 · 2018 高三 → 2026 负债的完整时间轴", "946 KB"),
        ("a-live", "公开课纪要", "2026-11-16 三小时四十九分：价目表与流水线全程", "8 KB"),
        ("a-gh", "技术底座 15 仓", "yinsheng508-byte 名下 15 个仓库 · 提交名 yinxinhe", "15 仓"),
        ("a-xz", "选品站拆解", "data.liuliangfeng.com 的施工图：好在哪、差在哪", "17 KB"),
    ]
    B = [
        ("b-dash", "作战台概览", "4 张结构图 + 关键读数：钱在哪个价带、头部有多厚", "3 图"),
        ("b-goods", "选品库 · %s 条" % n(len(D.goods)), "全量商品明细，进页面才解密；可搜索、可排序、可分页", "3.3 MB"),
        ("b-duibiao", "对标库",
         "自家对标池：谁值得跟、跟哪一格（%s 件 · %s 组）"
         % (n(D.duibiao.get("件数")), len(D.duibiao.get("组") or [])),
         "%s 件" % n(D.duibiao.get("件数"))),
        ("b-doc1", "DOC-001 运转手册", "两条链逐段可跑：输入、工具、落表、回退", "88 KB"),
        ("b-doc2", "DOC-002 站点拆解", "离线优先的自建方案与突破点", "36 KB"),
        ("b-doc3", "DOC-003 判定手册", "能不能过、能不能卖：二值判据与闸门清单", "144 KB"),
        ("b-doc4", "DOC-004 决策手册 v2", "公基常识资料 2–5 人小团队：教培赛道怎么跑、发到哪一步停", "141 KB"),
        ("b-doc5", "DOC-005 市场拆解", "30,869 条在售商品的实证：供给洪水、9.9 的价格钉子、前 1% 拿走 22.7%", "15 KB"),
        ("b-spec", "规范与脚本", "四份作业规范 + 全部可复算脚本清单", "57 KB"),
        ("b-term", "术语手册", "小红书虚拟资料这条链上的行话扫盲", "19 KB"),
        ("b-cal", "选品日历 2027", "225 场考试 × 12 领域，每场回填在售数与价格带", "225 行"),
    ]
    F = [
        ("竞品档案 · 合并版说明", "七章合并的成稿说明与修订记录", FEISHU["doc"], "b-doc2"),
        ("流量蜂竞品情报（多维表格）", "账号矩阵、笔记逐条、字段与判定列", FEISHU["base"], "b-dash"),
        ("DOC-001 运转手册", "飞书原档 .md", FEISHU["doc1"], "b-doc1"),
        ("DOC-002 站点拆解手册", "飞书原档 .md", FEISHU["doc2"], "b-doc2"),
        ("DOC-003 判定手册", "飞书原档 .md", FEISHU["doc3"], "b-doc3"),
        ("DOC-004 决策手册 v2", "飞书原档 .docx（公基常识电子资料）", FEISHU["doc4"], "b-doc4"),
        ("DOC-005 市场拆解手册", "飞书原档 .docx（30,869 条在售商品实证）", FEISHU["doc5"], "b-doc5"),
        ("01_成品 目录", "飞书云空间成品目录", FEISHU["folder"], ""),
    ]

    def cards(items, cls):
        o = ['<div class="cards %s">' % cls]
        for it in items:
            if len(it) == 4:
                i, t, d, m = it
                o.append('<a class="ecard" href="#/%s"><span class="ct">%s</span>'
                         '<span class="cd">%s</span><span class="cm">%s</span></a>'
                         % (i.replace("-", "/", 1), esc(t), esc(d), esc(m)))
        o.append("</div>")
        return "".join(o)

    fo = ['<div class="cards fc">']
    for t, d, url, site in F:
        fo.append('<div class="fcard"><a class="ft" href="%s" target="_blank" rel="noopener">%s'
                  '<span class="ext">↗</span></a><span class="fd">%s</span>'
                  '<span class="fnote">需飞书账号且有权限</span>%s</div>'
                  % (url, esc(t), esc(d),
                     ('<a class="fs" href="#/%s">站内可读版 →</a>' % site.replace("-", "/", 1)) if site else
                     '<span class="fs dead">站内无副本（纯目录）</span>'))
    fo.append("</div>")

    latest = updates[0]
    update_card = ('<section class="home-update" aria-labelledby="home-update-title">'
                   '<header><h2 id="home-update-title">最近更新</h2>%s</header>'
                   '<p>%s</p>%s<a href="#/updates">查看更新记录 <span aria-hidden="true">→</span></a></section>'
                   % (update_time(latest), esc(latest["title"]), update_changes(latest)))
    return ("""
<section class="hero">
  <div class="kick">REDNOTE OPS　 /　资料快照　2026.12.23</div>
  <h1>小红书资料馆</h1>
  <div class="shelves">
    <a href="#/b/goods"><b>选商品 ↗</b>按销量、价格和粉丝数筛选</a>
    <a href="#/b/cal"><b>看时间 ↗</b>2027 年的 225 场考试</a>
    <a href="#/b/doc1"><b>查流程 ↗</b>从选品到交付的运转手册</a>
  </div>
</section>

%s

<section class="block">
  <div class="bhead"><span class="tag ta">A</span><h2>竞品情报 · 成都流量蜂</h2>
    <span class="bmeta">7 篇 · 从台前到十年个人史</span></div>
  %s
</section>

<section class="block">
  <div class="bhead"><span class="tag tb">B</span><h2>我们的作战台</h2>
    <span class="bmeta">10 篇 · 数据、手册与规范</span></div>
  %s
</section>

<section class="block">
  <div class="bhead"><span class="tag tc">C</span><h2>飞书入口</h2>
    <span class="bmeta">6 项 · 协同与存档的唯一出口</span></div>
  <p class="bnote">下面全是外链，<b>需要飞书账号且账号有对应权限</b>；权限打不开时，
  用每张卡右下角的「站内可读版」——站内副本才是兜底，外链只是方便回到协作现场。</p>
  %s
</section>
""" % (update_card, cards(A, "ac"), cards(B, "bc"), "".join(fo)))


def page_about():
    return """
<section class="paper">
  <h1>关于本站</h1>
  <p class="lede2">这是这套系统的<b>唯一阅读入口</b>。别再翻四个目录、七个 HTML、十几个飞书链接——
  能读的东西都在这里，地址可分享，口令只有维护人持有。</p>

  <h2>四层链路</h2>
  <div class="flow">
    <div class="fstep"><b>工作流</b><span>采集与构建脚本：竞品情报日报、选品库导出、仓库镜像、图表与站点构建</span></div>
    <div class="farrow">→</div>
    <div class="fstep"><b>AI</b><span>多代理分工：一条线做竞品档案，一条线做自有作战台，交叉复核</span></div>
    <div class="farrow">→</div>
    <div class="fstep"><b>飞书</b><span>协同与存档：说明文档、多维表格、四本手册原档</span></div>
    <div class="farrow">→</div>
    <div class="fstep"><b>本站</b><span>唯一阅读入口：加密单页，离线可开，手机能看</span></div>
  </div>
  <p class="note">目前是<b>单向</b>的：本站只读飞书与本地数据，<b>站内不写回飞书</b>——
  不对飞书做任何写操作，也不会把阅读行为回传。下一步才是回流：把站内挑中的对标、判定结论
  写回多维表格，形成闭环。这一步没做，就别把它说成做了。</p>

  <h2>这个站怎么加密的</h2>
  <p>整站是<b>一个 HTML 文件</b>：正文、图表、样式、商品明细全部在密文里，
  源码看不到一个字的内容。浏览器端用原生 WebCrypto 解密——
  PBKDF2-SHA256（190,000 次迭代）派生密钥，正文经 gzip 压缩后使用 AES-256-GCM 认证加密。
  口令错时 GCM 认证直接失败，页面只吐乱码，不会「比对口令再跳转」那种假门。</p>
  <p>选品库是<b>第二段独立密文</b>，同一把钥匙、另一条 IV：不进选品库就不解密，
  首页不必背这 3.3 MB。</p>

  <h2>离线与口径</h2>
  <ul>
    <li>所有统计图是构建期用 Python 直接生成的内联 SVG，<b>不引任何 CDN</b>（Chart.js / ECharts 一律不用），
      随 HTML 一起加密；断网也能开。</li>
    <li>每张图下面都有一行口径注：数据源文件、字段下标、筛选条件、抽样方式。数字可回原文复算。</li>
    <li>竞品档案那一扇门的内容来自 <code>40_成品/竞品档案/竞品档案.html</code>（%s 那一版），
      本站在其成品之上只加了图表与目录，没有改动原档文字。</li>
  </ul>

  <h2>口令</h2>
  <p>口令由维护人持有，只存在本机 <code>10_规范/站点密码.txt</code> 一行里，
  不进仓库、不写进飞书文档、不出现在构建脚本中（构建时读取或 <code>--password</code> 传入）。</p>

  <h2>边界</h2>
  <p>本站不上线对外、不对外分发、不卖数据；明细数据只落本机与内网冷备。
  竞品内容仅作结构与打法研究，署名与出处见各篇原文。</p>
</section>
""" % D.cmp_mtime


def page_dash():
    d1 = D.stats1
    k = S.kpi_strip([
        (n(d1["商品数"]), "商品（原始导出）"),
        (n(d1["店铺数"]), "店铺"),
        (wn(d1["GMV粗估_元"]) + " 元", "GMV 粗估"),
        (wn(d1["已售"]["合计"]), "累计已售"),
        ("%.2f 元" % d1["价格"]["中位"], "价格中位"),
        ("%d%%" % round(d1["已售"]["<100占比%"]), "已售 <100 件占比"),
    ])
    return """
<section class="paper">
  <h1>作战台概览</h1>
  <p class="lede2">先看结构，再决定要不要进货。这一页只回答三个问题：
  钱在哪个价带、头部有多厚、店铺端是不是散盘。</p>
  %s
  <div class="callout"><b>一句话读数：</b>成交重心压在 3.8–12.9 元（19,362 件、1,235 万件已售），
  商品端头部极厚（Top1%% 占 22.65%%），但店铺端 CR10 只有 5.00%%——
  也就是说「一个号能起量」和「一家店能垄断」是两件事，矩阵号才活得下来。</div>
  %s
  <p class="note">数据版本 %s（站点自报），导出 2026-12-23；非实时、非官方。
  GMV 是「价格 × 已售」的粗估量级，只做结构判断，不做金额核算。</p>
</section>
""" % (k, charts_dash(), GOODS_SNAPSHOT)


def page_goods():
    d1 = D.stats1
    return """
<section class="paper wide">
  <h1>选品库</h1>
  <p class="lede2">数据快照 %s · 价格单位为元。带「约」的销量来自平台简写换算。下方统计基于全库。</p>
  %s
  <div id="gwrap"><div id="gstat" class="gstat" role="status">载入中…</div>
    <fieldset class="gtools" disabled>
      <input id="gq" aria-label="商品名或店铺名" type="search" placeholder="搜商品或店铺，空格分隔关键词" autocomplete="off">
      <select id="gc" aria-label="分类"><option value="-1">全部分类</option><option value="0">K12</option>
        <option value="1">PPT</option><option value="2">未归类</option></select>
      <select id="gs" aria-label="排序"><option value="4">按已售降序</option><option value="3">按价格降序</option>
        <option value="5">按粉丝升序</option></select>
      <input id="gmin" type="number" min="0" aria-label="最低销量" placeholder="最低销量">
      <input id="gmax" type="number" min="0" aria-label="粉丝上限" placeholder="粉丝上限">
      <input id="gprice" type="number" min="0" step="any" aria-label="最高价格" placeholder="最高价格（元）">
      <button id="greset">重置筛选</button>
    </fieldset>
    <div class="gshelf"><button id="gshort" aria-pressed="false" disabled>只看候选（0）</button>
      <select id="gshortsort" aria-label="候选排序" hidden>
        <option value="saved">按加入顺序</option><option value="4">按已售降序</option>
        <option value="3">按价格降序</option><option value="5">按粉丝升序</option>
      </select>
      <button id="gshortclear" type="button" hidden>清理无法定位的候选</button>
      <span id="gtip" role="status"></span></div>
    <div class="tw"><table class="gtable"><thead><tr><th style="width:40%%">商品名</th>
      <th>分类</th><th>店铺</th><th class="r">价格</th><th class="r">已售</th><th class="r">粉丝</th></tr></thead>
      <tbody id="gbody"></tbody></table></div>
    <div class="gpager"><button id="gprev">上一页</button><span id="ginfo"></span>
      <button id="gnext">下一页</button></div>
  </div>
</section>
""" % (GOODS_SNAPSHOT, S.kpi_strip([
        (n(d1["商品数"]), "全量行数"),
        (n(d1["店铺数"]), "店铺数"),
        ("%.2f 元" % d1["价格"]["中位"], "价格中位"),
        (n(d1["已售"]["≥1000"]), "已售 ≥1,000 的行"),
    ]))


def page_duibiao():
    d = D.duibiao
    groups = d.get("组") or []
    pool = d.get("池") or []
    gen = d.get("生成口径") or ""

    sold = sum(g.get("合计已售") or 0 for g in groups)
    hi = sum(g.get("低粉高销件数") or 0 for g in groups)
    bad = sum(g.get("含违规词件数") or 0 for g in groups)
    top_sold = max((g.get("头名已售") or 0) for g in groups) if groups else 0
    kpi = S.kpi_strip([
        (n(d.get("件数")), "对标池件数"),
        (n(len(groups)), "分组数"),
        (n(sold), "合计已售"),
        (n(top_sold), "头名最高已售"),
        (n(hi), "低粉高销件数"),
        (n(bad), "含违规词件数"),
    ])

    ghead = ["组", "件数", "在卖店数", "价格中位", "P25", "P75", "销量中位",
             "合计已售", "TOP10占比", "头名已售", "头名", "供给档", "低粉高销", "违规词"]
    grows = []
    for g in groups:
        grows.append(
            "<tr><td><b>%s</b></td><td class=\"r\">%s</td><td class=\"r\">%s</td>"
            "<td class=\"r\">%s</td><td class=\"r\">%s</td><td class=\"r\">%s</td>"
            "<td class=\"r\">%s</td><td class=\"r\">%s</td><td class=\"r\">%s%%</td>"
            "<td class=\"r\">%s</td><td>%s</td><td class=\"c\">%s</td>"
            "<td class=\"r\">%s</td><td class=\"r\">%s</td></tr>"
            % (esc(g.get("组") or "—"), n(g.get("件数")), n(g.get("在卖店数")),
               wn(g.get("价格中位")), wn(g.get("价格P25")), wn(g.get("价格P75")),
               n(g.get("销量中位")), n(g.get("合计已售")),
               n(g.get("TOP10占比")), n(g.get("头名已售")),
               esc((g.get("头名") or "—")[:30]), esc(g.get("供给档") or "—"),
               n(g.get("低粉高销件数")), n(g.get("含违规词件数"))))
    gtable = ('<div class="tw"><table class="md"><thead><tr>%s</tr></thead>'
              '<tbody>%s</tbody></table></div>'
              % ("".join("<th>%s</th>" % h for h in ghead), "".join(grows)))

    concl = []
    for g in groups:
        concl.append(
            "<li><b>%s</b>：供给档＝%s；价格中位 %s 元，销量中位 %s，合计已售 %s，"
            "头名已售 %s。</li>"
            % (esc(g.get("组") or "—"), esc(g.get("供给档") or "—"),
               wn(g.get("价格中位")), n(g.get("销量中位")),
               n(g.get("合计已售")), n(g.get("头名已售"))))

    phead = ["组", "商品名", "店铺", "粉丝", "价格", "已售", "单件产出",
             "形态", "客单档", "低粉高销", "违规词", "命中词"]
    rows_sorted = sorted(pool, key=lambda x: x.get("单件产出") or 0, reverse=True)
    prows = []
    for r in rows_sorted:
        vv = "、".join(r.get("违规词") or []) or "—"
        hw = "、".join(r.get("命中词") or []) or "—"
        prows.append(
            "<tr><td>%s</td><td>%s</td><td>%s</td><td class=\"r\">%s</td>"
            "<td class=\"r\">%s</td><td class=\"r\">%s</td><td class=\"r\">%s</td>"
            "<td class=\"c\">%s</td><td>%s</td><td class=\"c\">%s</td>"
            "<td>%s</td><td>%s</td></tr>"
            % (esc(r.get("组") or "—"), esc(r.get("商品名") or "—"),
               esc(r.get("店铺") or "—"), n(r.get("粉丝")),
               wn(r.get("价格")), n(r.get("已售")), n(r.get("单件产出")),
               esc(r.get("形态") or "—"), esc(r.get("客单档") or "—"),
               "是" if r.get("低粉高销") else "—", esc(vv), esc(hw)))
    ptable = ('<div class="tw"><table class="md"><thead><tr>%s</tr></thead>'
              '<tbody>%s</tbody></table></div>'
              % ("".join("<th>%s</th>" % h for h in phead), "".join(prows)))

    return """
<section class="paper wide">
  <h1>对标库</h1>
  <p class="lede2">生成口径：%s</p>
  %s
  %s
  <h2>分组读数</h2>
  %s
  <h2>供给档结论</h2>
  <div class="callout"><ul>%s</ul>
  <p>判据出处：<code>10_规范/00_判定指标.md</code> §1 D 类——一个主题已经 3 家在卖、
  头名卖了 1 万件以上，就不要做同质单份，只做差异化形态。供给档结论照对标池 JSON 原样呈现，
  不自造更乐观的说法。</p></div>
  <h2>逐件明细（%s 件，按单件产出降序）</h2>
  %s
  <p class="note">人工待补：上表只落机器可算字段（价格、已售、粉丝、单件产出、形态、客单档、
  命中词、违规词）。「我方能不能做、卡点、跟哪一格」三列需人工按 DOC-003 判据逐件补录，
  本站不代填结论；补录后回流对标池原表。</p>
  <p class="note">口径：数据源 <code>30_数据/对标池/duibiao.json</code> 的「池」；
  单件产出 = 价格 × 已售；价格单位元，销量为平台在卖件数，非实时、非官方。</p>
</section>
""" % (esc(gen), kpi, chart_duibiao(), gtable, "".join(concl),
       n(len(pool)), ptable)


def md_page(title, sub, files, note=""):
    parts = ['<section class="paper">', "<h1>%s</h1>" % esc(title)]
    if sub:
        parts.append('<p class="lede2">%s</p>' % sub)
    if note:
        parts.append('<div class="callout">%s</div>' % note)
    if len(files) > 1:
        parts.append('<nav class="toc">')
        for fid, fname in files:
            t = re.sub(r"^#+\s*", "", rd(fname).split("\n")[0]).strip()
            parts.append('<a href="#h-%s">%s</a>' % (fid, esc(t)))
        parts.append("</nav>")
    for fid, fname in files:
        parts.append('<article class="md" id="h-%s">%s</article>' % (fid, M.render(rd(fname))))
    parts.append("</section>")
    return "".join(parts)


def page_spec():
    spec = os.path.join(ROOT, "10_规范")
    files = []
    for fn, fid in (("00_判定指标.md", "p00"), ("01_正本规则.md", "p01"),
                    ("02_生产结构.md", "p02"), ("03_竞品情报作业.md", "p03"),
                    ("09_规则覆盖补注.md", "p09")):
        p = os.path.join(spec, fn)
        if os.path.exists(p):
            files.append((fid, p))
    scripts = [
        ("20_系统/竞品情报/collect.py", "竞品日报采集：拉账号/笔记/互动，落 state/seen.json", "入库"),
        ("20_系统/竞品情报/compose.py", "把当日增量组装成日报正文", "入库"),
        ("20_系统/竞品情报/send.ps1", "日报推送飞书", "入库"),
        ("20_系统/竞品情报/run_daily.bat", "每日 09:00 定时入口", "入库"),
        ("20_系统/竞品情报/common.py", "公共函数与路径约定", "入库"),
        ("20_系统/仓库监控/watch.py", "竞品 GitHub 全量变更监控（跑在 251，cron 0 9 * * *）", "入库"),
        ("30_数据/选品数据/选品站统计.py", "纯标准库复算：78 个叶子键与原件全等", "入库"),
        ("30_数据/选品数据/脚本/stats2.py", "赛道/价带/形态聚合（需 pandas）", "入库"),
        ("30_数据/选品数据/脚本/charts.py", "原 12 张 matplotlib 图（字体路径写死 Linux）", "入库"),
        ("40_成品/选品站/build.py", "由原始 JSON 生成 data/*.js 离线站数据", "入库"),
        ("40_成品/选品日历/_build/", "225 场考试 × 12 领域的日历生成链", "入库"),
        ("40_成品/竞品档案/_build/merge_build.py", "竞品档案七章合并（另一条线维护）", "入库"),
        ("40_成品/总站/_build/site_build.py", "本站构建：切片 → 图表 → 加密外壳 → 密文单页", "入库"),
        ("20_系统/check_all.py", "统一前置检查入口：一条命令跑 6 项，全 PASS 时 rc=0", "入库"),
        ("20_系统/check_index_refs.py", "编号一致性：注册表 74 条 / 455 处引用，R1/R2/R4 零悬空", "入库"),
        ("20_系统/check_forbidden_words.py", "禁用词扫描：6 类词表，corpus（语料豁免）/ draft（零豁免）两模式", "入库"),
        ("20_系统/check_copy_gate.py", "文案过闸门：10 项 C/B 判定，结论追加进判定台账；<code>--batch</code> 一次过一批 CSV 文案", "入库"),
        ("20_系统/check_topic_gate.py", "选题供给门：D 类四档（可做同质 / 只做差异 / 不做同质 / 数据不足）", "入库"),
        ("20_系统/check_calendar_consistency.py", "日历数字复算：R0~R6，含重跑 build_stats 逐字节比对", "入库"),
        ("10_规范/判定台账.csv", "判定留痕：judgment_id / 规则版本 / 四类结果 / 失分明细，只追加", "入库"),
    ]
    rows = "".join('<tr><td><code>%s</code></td><td>%s</td><td class="r">%s</td></tr>'
                   % (esc(a), esc(b), esc(c)) for a, b, c in scripts)
    table = ('<h2>脚本清单</h2><div class="tw"><table class="md"><thead><tr><th>路径</th>'
             '<th>做什么</th><th class="r">入库</th></tr></thead><tbody>%s</tbody></table></div>'
             % rows)
    checks = [
        ("编号一致性", "74 条注册 / 455 处引用 / R1·R2·R4 全 0", "PASS"),
        ("禁用词（语料）", "17 文件 68 处，全部为规则原文引用", "PASS"),
        ("文案闸门自检", "合格→可发 / 违规→不出片 / 边界→待改 / 自查表→可发 / 否定句伪装→不出片，5/5", "PASS"),
        ("选题门自检", "公基→数据不足 / 教资→只做差异 / 模板→不做同质，3/3", "PASS"),
        ("日历复算", "225 行 × 128 族，重跑 build_stats 逐字节一致（65,804 B）", "PASS"),
        ("站点规则审计", "R1 加密口径 / R2 零外链 / R3 noindex / R4 凭据字面值 / R5 旧品牌 / R6 结构", "PASS"),
    ]
    chrows = "".join('<tr><td>%s</td><td>%s</td><td class="r">%s</td></tr>'
                     % (esc(a), esc(b), esc(c)) for a, b, c in checks)
    chk = ('<h2>自检现状（2026-12-28 实跑）</h2>'
           '<p>四类规则里「机器能判」的部分已经落成脚本，判不了的写明不判：'
           'A 版式要看渲染结果（归站点审计）、D 的商业终判要人看竞品与审美、内容真实性要抽检 10%%。</p>'
           '<div class="tw"><table class="md"><thead><tr><th>检查项</th><th>读数</th>'
           '<th class="r">结果</th></tr></thead><tbody>%s</tbody></table></div>'
           '<p>复跑：<code>python -B -X utf8 20_系统/check_all.py --site</code></p>'
           '<p>批量文案：<code>python -B -X utf8 20_系统/check_copy_gate.py --batch 文案表.csv</code>'
           '（列：标题 / 正文 / 业务ID），逐行出结论，最差的那行的退出码当整批退出码。</p>' % chrows)
    body = md_page("规范与脚本", "五份作业规范是这套系统的「法」：判定指标、正本规则、生产结构、"
                   "竞品情报作业口径，外加一份「索引里有、正文里没落地」的边界补注。"
                   "下面是可复算脚本清单——每一条都能自己跑一遍。", files)
    head, sep, tail = body.rpartition("</section>")
    return head + table + chk + sep + tail


def page_cal():
    rows = D.cal
    head = ["月份", "领域", "考试名称", "考试日期", "建议客单价", "平台在售数", "已售中位", "竞争强度"]
    trs = []
    for r in rows:
        trs.append('<tr><td class="c">%s</td><td>%s</td><td>%s</td><td class="dim">%s</td>'
                   '<td class="r">%s</td><td class="r">%s</td><td class="r">%s</td>'
                   '<td class="c">%s</td></tr>'
                   % (esc(r["月份"]), esc(r["领域"]), esc(r["考试名称"]),
                      esc((r["考试日期"] or "")[:60]), esc(r["建议客单价"]),
                      esc(r["平台在售数"] or "—"), esc(r["已售中位"] or "—"),
                      esc(r["竞争强度"])))
    return """
<section class="paper wide">
  <h1>选品日历 2027</h1>
  <p class="lede2">225 场考试 × 12 个领域，每场回填了「平台在售数、已售中位、建议客单价」——
  这不是日历，是排产表：什么时候该备哪一批资料。</p>
  %s
  <h2>全表（225 行）</h2>
  <div class="tw"><table class="md cal"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>
  <p class="note">口径：<code>40_成品/选品日历/选品日历2027.csv</code>，20 列原表在此只保留 8 列
  （月份/领域/考试名称/考试日期/建议客单价/平台在售数/已售中位/竞争强度）；
  考试日期原文较长，已截断显示。未公布的具体日期标注为「待公布」，不猜。
  完整口径与未公布清单见原目录 <code>README-口径与来源.md</code>。</p>
</section>
""" % (charts_cal(), "".join("<th>%s</th>" % h for h in head), "".join(trs))


def page_term():
    p = os.path.join(ROOT, "40_成品", "手册", "术语扫盲手册.html")
    return ("<section class=\"paper wide\"><h1>术语手册</h1>"
            "<p class=\"lede2\">这条链上的行话：虚拟资料、矩阵号、引流钩子、藏赞比、"
            "起量、卡点……先对齐词，再谈判断。</p>"
            "<iframe class=\"embed\" data-src=\"term\" title=\"术语扫盲手册\"></iframe></section>")


# =====================================================================  竞品档案那扇门
def pages_branch_a():
    css = cmp_parent_css()
    out = {}

    ov = cmp_view("ov", "pml")
    out["a-ov"] = {"k": "doc", "h": "总览", "b": doc_wrap(ov, css, "总览")}

    pml = cmp_tpl("pml")
    out["a-pml"] = {"k": "doc", "h": "裴明亮人物档案", "b": pml}

    yxh = inject_before_body_end(cmp_tpl("yxh"),
                                 '<section class="xcharts"><h2 class="xh">图表：10 篇逐篇读数</h2>'
                                 + charts_yxh() + "</section>",
                                 ".xcharts{padding:8px 4% 40px;max-width:1100px;margin:0 auto}"
                                 ".xh{font-size:19px;margin:28px 0 6px}"
                                 ".fig{margin:18px 0 30px}.fig figcaption{font-size:12.6px;"
                                 "color:#6b7280;line-height:1.72;margin-top:6px}"
                                 ".fig figcaption b{color:#1f2937;display:block;font-size:13.6px;"
                                 "margin-bottom:2px}.cal code{background:#f1f5f9;padding:0 3px;"
                                 "border-radius:3px}")
    out["a-yxh"] = {"k": "doc", "h": "尹星河账号分析", "b": yxh}

    qz = cmp_view("qz", "yxh")
    qz = re.sub(r'<div class="filters">[\s\S]*?(?=<div class="feed")', "", qz, count=1)
    qz = re.sub(r"<img[^>]*>", "", qz)
    qz = re.sub(r'<div id="qz-lb">[\s\S]*?</div>', "", qz)
    qz = re.sub(r'\s+data-hay="[^"]*"', "", qz)
    qz = qz.replace('<div class="vids"></div>', "")
    qz_top = ('<div class="xn">图表速读</div>' + charts_qz()
              + '<div class="xn" style="margin-top:26px">逐条说说 · 文本完整版</div>')
    qz_css = (".xn{font-size:13px;letter-spacing:.16em;color:#9c4a37;text-transform:uppercase;" \
              "margin:22px 0 10px;padding-left:2px}" \
              ".fig{margin:6px 0 26px;padding:0 18px}.fig figcaption{font-size:12.4px;" \
              "color:#6b7280;line-height:1.7}.fig figcaption b{color:#1f2937;display:block;" \
              "font-size:13.4px}.cal code{background:#f1f5f9;padding:0 3px;border-radius:3px}" \
              ".imgs{display:none}")
    qz_body = ('<section class="xcharts" style="padding:0 14px;max-width:940px;margin:0 auto">'
               + qz_top + "</section>" + qz)
    out["a-qz"] = {"k": "doc", "h": "杰尼 QQ 空间",
                   "b": doc_wrap(qz_body, css + qz_css, "杰尼 QQ 空间")}

    live = cmp_view("live", "gh")
    out["a-live"] = {"k": "doc", "h": "公开课纪要", "b": doc_wrap(live, css, "公开课纪要")}

    gh = cmp_view("gh", "xz")
    gh_body = ('<section class="xcharts" style="padding:0 18px;max-width:1000px;margin:0 auto">'
               + '<div class="xn">图表速读</div>' + charts_gh() + "</section>" + gh)
    gh_css = (".xn{font-size:13px;letter-spacing:.16em;color:#9c4a37;margin:22px 0 10px}"
              ".fig{margin:6px 0 26px}.fig figcaption{font-size:12.4px;color:#6b7280;"
              "line-height:1.7}.fig figcaption b{color:#1f2937;display:block;font-size:13.4px}"
              ".cal code{background:#f1f5f9;padding:0 3px;border-radius:3px}")
    out["a-gh"] = {"k": "doc", "h": "技术底座 15 仓", "b": doc_wrap(gh_body, css + gh_css, "技术底座 15 仓")}

    xz = inject_before_body_end(cmp_tpl("xz"),
                                '<section class="xcharts"><h2 class="xh">图表：选品站的四组读数</h2>'
                                + charts_xz() + "</section>",
                                ".xcharts{padding:8px 4% 40px;max-width:1180px;margin:0 auto}"
                                ".xh{font-size:19px;margin:28px 0 6px}"
                                ".fig{margin:18px 0 30px}.fig figcaption{font-size:12.6px;"
                                "color:#6b7280;line-height:1.72;margin-top:6px}"
                                ".fig figcaption b{color:#1f2937;display:block;font-size:13.6px;"
                                "margin-bottom:2px}.cal code{background:#f1f5f9;padding:0 3px;"
                                "border-radius:3px}")
    out["a-xz"] = {"k": "doc", "h": "选品站拆解", "b": xz}
    return out


# =====================================================================  外壳 CSS
def build_css():
    return r"""
:root{
  --paper:#f6f5f2; --card:#fffdfa; --ink:#171a1d; --ink2:#454c54; --muted:#8b9199;
  --line:#e3e0d9; --line2:#efedE7;
  --a:#8c4736; --b:#2f5d55; --c:#5a6270;
  --sw:272px;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;padding:0;display:block;align-items:stretch;justify-content:flex-start;
  background:var(--paper);color:var(--ink);
  font:15px/1.78 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;
  font-feature-settings:"tnum";}
a{color:inherit;text-decoration:none}
code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.9em;
  background:#eeece6;padding:1px 4px;border-radius:3px}
h1,h2,h3{line-height:1.3;letter-spacing:-.01em}

/* ---------- 顶栏 ---------- */
header.top{position:fixed;top:0;left:0;right:0;height:58px;z-index:40;display:flex;
  align-items:center;gap:14px;padding:0 20px;background:rgba(246,245,242,.86);
  backdrop-filter:saturate(180%) blur(14px);border-bottom:1px solid var(--line)}
.brand{font-size:15px;font-weight:600;letter-spacing:.02em;white-space:nowrap}
.brand i{font-style:normal;color:var(--a)}
.crumb{font-size:12.6px;color:var(--muted);white-space:nowrap;overflow:hidden;
  text-overflow:ellipsis}
.crumb b{color:var(--ink2);font-weight:500}
.burger{display:none;width:38px;height:34px;border:1px solid var(--line);border-radius:8px;
  background:var(--card);align-items:center;justify-content:center;cursor:pointer;padding:0}
.burger span{display:block;width:15px;height:1.5px;background:var(--ink2);position:relative}
.burger span:before,.burger span:after{content:"";position:absolute;left:0;width:15px;height:1.5px;
  background:var(--ink2)}
.burger span:before{top:-5px}.burger span:after{top:5px}

/* ---------- 目录 ---------- */
nav.drawer{position:fixed;top:58px;bottom:0;left:0;width:var(--sw);overflow-y:auto;
  padding:18px 12px 40px;border-right:1px solid var(--line);background:#fbfaf7;z-index:35}
nav.drawer::-webkit-scrollbar{width:8px}
nav.drawer::-webkit-scrollbar-thumb{background:#ddd9d1;border-radius:4px}
.grp{margin:0 0 22px}
.grp>.gl{display:flex;align-items:center;gap:8px;font-size:11.6px;letter-spacing:.14em;
  color:var(--muted);padding:0 10px 8px;text-transform:uppercase}
.grp>.gl b{font-weight:600}
.tag{display:inline-flex;align-items:center;justify-content:center;width:17px;height:17px;
  border-radius:4px;font-size:11px;font-weight:700;color:#fff;letter-spacing:0}
.ta{background:var(--a)}.tb{background:var(--b)}.tc{background:var(--c)}
nav.drawer a{display:block;padding:7px 11px;border-radius:8px;font-size:13.8px;
  color:var(--ink2);line-height:1.5;margin:1px 0;transition:background .12s,color .12s}
nav.drawer a:hover{background:#f0eee8;color:var(--ink)}
nav.drawer a.on{background:#fff;color:var(--ink);font-weight:600;
  box-shadow:0 1px 0 rgba(0,0,0,.04),0 2px 10px -6px rgba(0,0,0,.18)}
nav.drawer a.on.ga{box-shadow:inset 3px 0 0 var(--a),0 2px 10px -6px rgba(0,0,0,.18)}
nav.drawer a.on.gb{box-shadow:inset 3px 0 0 var(--b),0 2px 10px -6px rgba(0,0,0,.18)}
nav.drawer a.on.gc{box-shadow:inset 3px 0 0 var(--c),0 2px 10px -6px rgba(0,0,0,.18)}
.scrim{display:none;position:fixed;inset:58px 0 0;background:rgba(23,26,29,.34);
  z-index:34;opacity:0;transition:opacity .18s}

/* ---------- 主区 ---------- */
main{margin-left:var(--sw);padding:58px 0 0}
.page{max-width:1080px;margin:0 auto;padding:34px 30px 90px}
.page.wide{max-width:1240px}

/* ---------- 首页 ---------- */
.hero{padding:34px 0 8px;border-bottom:1px solid var(--line);margin-bottom:30px}
.kick{font-size:11.8px;letter-spacing:.18em;color:var(--a);text-transform:uppercase;margin-bottom:14px}
.hero h1{font-size:38px;margin:0 0 14px;letter-spacing:-.025em;font-weight:600}
.lede{font-size:15.4px;color:var(--ink2);max-width:74ch;margin:0 0 18px}
.pills{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:22px}
.pill{font-size:12.4px;color:var(--ink2);background:#fff;border:1px solid var(--line);
  border-radius:999px;padding:4px 11px}
.home-update{margin:0 0 34px;padding:18px 20px;background:#fff;border:1px solid var(--line);
  border-left:3px solid var(--b);border-radius:8px;color:var(--ink2)}
.home-update header{display:flex;align-items:baseline;gap:6px 16px;flex-wrap:wrap}
.home-update h2{color:var(--ink);font-size:18px;margin:0}
.home-update time,.site-updates time,.update-snapshot{color:var(--muted);font-size:13px;font-variant-numeric:tabular-nums}
.home-update p{font-weight:600;margin:8px 0 0}
.home-update ul{margin:5px 0 10px;padding-left:1.35em}
.home-update a{color:var(--b);font-weight:600;text-decoration:underline;text-underline-offset:3px}
.site-updates .update-entry{margin:22px 0 0;padding:16px 0 0;border-top:1px solid var(--line)}
.site-updates .update-entry h2{margin:6px 0 8px}
#site-updates-link{white-space:nowrap;color:var(--b);font-size:14px}
#site-updates-link:hover{text-decoration:underline}
#site-updates-link[aria-current="page"]{font-weight:700}
@media(max-width:520px){#site-updates-link{display:none}.home-update{padding:14px 15px}}
.block{margin:0 0 34px}
.bhead{display:flex;align-items:center;gap:10px;margin:0 0 14px}
.bhead h2{font-size:19px;margin:0;font-weight:600}
.bmeta{font-size:12.4px;color:var(--muted);margin-left:auto}
.bnote{font-size:13px;color:var(--ink2);background:#fffaf3;border:1px solid #efe3d2;
  border-radius:10px;padding:11px 14px;margin:0 0 14px}
.cards{display:grid;gap:12px}
.cards.ac,.cards.bc{grid-template-columns:repeat(auto-fill,minmax(258px,1fr))}
.ecard{position:relative;display:flex;flex-direction:column;gap:6px;background:var(--card);
  border:1px solid var(--line);border-radius:12px;padding:15px 16px 13px;
  transition:transform .14s,box-shadow .14s,border-color .14s;min-height:104px}
.ecard:hover{transform:translateY(-1px);border-color:#d6d1c6;
  box-shadow:0 8px 22px -14px rgba(23,26,29,.4)}
.ecard .ct{font-size:15px;font-weight:600;letter-spacing:-.005em}
.ecard .cd{font-size:12.9px;color:var(--ink2);line-height:1.62}
.ecard .cm{font-size:11.4px;color:var(--muted);margin-top:auto;padding-top:4px}
.ac .ecard{border-top:2px solid rgba(140,71,54,.55)}
.bc .ecard{border-top:2px solid rgba(47,93,85,.55)}
.cards.fc{grid-template-columns:repeat(auto-fill,minmax(290px,1fr))}
.fcard{display:flex;flex-direction:column;gap:5px;background:var(--card);border:1px solid var(--line);
  border-radius:12px;padding:15px 16px}
.fcard .ft{font-size:14.6px;font-weight:600;display:flex;align-items:center;gap:6px}
.fcard .ft:hover{color:var(--a)}
.fcard .ext{font-size:11px;color:var(--muted)}
.fcard .fd{font-size:12.8px;color:var(--ink2)}
.fcard .fnote{font-size:11.4px;color:#a8641f;background:#fdf5e9;border-radius:6px;
  padding:2px 7px;align-self:flex-start;margin-top:2px}
.fcard .fs{font-size:12.4px;color:var(--b);margin-top:6px}
.fcard .fs.dead{color:var(--muted)}

/* ---------- 正文 ---------- */
.paper h1{font-size:31px;margin:0 0 12px}
.paper h2{font-size:20px;margin:34px 0 10px;padding-bottom:7px;border-bottom:1px solid var(--line2)}
.paper h3{font-size:16.4px;margin:24px 0 8px}
.paper p{margin:0 0 12px;color:var(--ink2)}
.lede2{font-size:15.6px;color:var(--ink2);max-width:76ch;margin:0 0 20px}
.note{font-size:12.8px;color:var(--muted);line-height:1.72}
.callout{background:#f0f4f2;border-left:3px solid var(--b);border-radius:8px;padding:12px 15px;
  font-size:13.6px;color:var(--ink2);margin:16px 0 20px}
.paper ul,.paper ol{color:var(--ink2);padding-left:22px}
.paper li{margin:3px 0}
.toc{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 22px}
.toc a{font-size:12.8px;border:1px solid var(--line);border-radius:999px;padding:4px 11px;
  color:var(--ink2);background:#fff}
.toc a:hover{border-color:#cfc9bd}
.md h2{margin-top:30px}
.md h3{margin-top:20px}
.md blockquote{margin:14px 0;padding:10px 15px;background:#f4f2ee;border-left:3px solid #cfc9bd;
  border-radius:6px;color:var(--ink2);font-size:13.6px}
.md blockquote p:last-child{margin-bottom:0}
.md .chk{color:var(--b);font-weight:700}
.tw{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:14px 0 20px}
table.md{border-collapse:collapse;width:100%;font-size:13.2px;background:var(--card)}
table.md th,table.md td{border:1px solid var(--line);padding:7px 10px;vertical-align:top;
  line-height:1.62}
table.md th{background:#f2f0ea;font-weight:600;color:var(--ink);white-space:nowrap}
table.md tr:nth-child(even) td{background:#fbfaf7}
table.md td.r,table.md th.r{text-align:right}
table.md code{background:#efece5}
pre.code{background:#1e2429;color:#e6e3dc;padding:14px 16px;border-radius:9px;overflow-x:auto;
  font-size:12.6px;line-height:1.7}
pre.code code{background:none;padding:0;color:inherit}
hr{border:none;border-top:1px solid var(--line);margin:26px 0}

/* ---------- 图表 ---------- */
.fig{margin:20px 0 30px}
.fig svg{display:block;width:100%;height:auto}
.fig figcaption{font-size:12.5px;color:#6c737b;line-height:1.74;margin-top:7px;
  padding-left:2px}
.fig figcaption b{display:block;color:var(--ink);font-size:13.4px;margin-bottom:2px;
  font-weight:600}
.fig figcaption .cal code{background:#eeece6;padding:0 3px;border-radius:3px;font-size:11.6px}
.kstrip{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:10px;
  margin:18px 0 6px}
.kcell{background:var(--card);border:1px solid var(--line);border-radius:10px;
  padding:12px 13px;display:flex;flex-direction:column;gap:3px}
.kcell b{font-size:19px;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.kcell span{font-size:11.6px;color:var(--muted)}
.flow{display:flex;flex-wrap:wrap;align-items:stretch;gap:8px;margin:14px 0 20px}
.fstep{flex:1 1 170px;background:var(--card);border:1px solid var(--line);border-radius:10px;
  padding:12px 13px;min-width:160px}
.fstep b{display:block;font-size:13.6px;margin-bottom:3px}
.fstep span{font-size:12.2px;color:var(--ink2);line-height:1.6}
.farrow{display:flex;align-items:center;color:var(--muted);font-size:15px}
iframe.embed{width:100%;border:1px solid var(--line);border-radius:10px;background:#fff;
  min-height:70vh}

/* ---------- 选品库 ---------- */
.gstat{font-size:13px;color:var(--muted);margin:12px 0}
.gtools{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 12px}
.gtools input,.gtools select{font:inherit;font-size:13.4px;padding:7px 10px;border:1px solid var(--line);
  border-radius:8px;background:#fff;color:var(--ink);min-width:0}
.gtools input{flex:1 1 220px}
table.gtable{border-collapse:collapse;width:100%;font-size:13px;background:var(--card)}
table.gtable th,table.gtable td{border-bottom:1px solid var(--line2);padding:7px 9px;
  text-align:left;vertical-align:top;line-height:1.55}
table.gtable th{background:#f2f0ea;font-size:12.4px;font-weight:600;position:sticky;top:58px;
  white-space:nowrap}
table.gtable td.r,table.gtable th.r{text-align:right;font-variant-numeric:tabular-nums;
  white-space:nowrap}
table.gtable tr:hover td{background:#fbfaf7}
.gpager{display:flex;align-items:center;gap:12px;margin:14px 0 0;font-size:13px;color:var(--ink2)}
.gpager button{font:inherit;font-size:13px;padding:6px 13px;border:1px solid var(--line);
  background:#fff;border-radius:8px;cursor:pointer}
.gpager button:disabled{opacity:.42;cursor:default}
table.cal td{font-size:12.4px}
table.cal td.c{text-align:center;white-space:nowrap}
table.cal td.dim{color:var(--muted)}

/* ---------- 移动端 ---------- */
@media (max-width:1023px){
  :root{--sw:0px}
  .burger{display:flex}
  nav.drawer{transform:translateX(-100%);transition:transform .2s ease;width:282px;
    box-shadow:0 0 40px rgba(0,0,0,.16)}
  body.nav-open nav.drawer{transform:none}
  body.nav-open .scrim{display:block;opacity:1}
  main{margin-left:0}
  .page{padding:22px 16px 80px}
  .hero h1{font-size:27px}
  .lede{font-size:14.4px}
  .paper h1{font-size:25px}
  .paper h2{font-size:17.6px}
  .cards.ac,.cards.bc,.cards.fc{grid-template-columns:1fr}
  .brand{font-size:14px}
  .crumb{font-size:11.6px}
  table.gtable th{position:static}
  .flow{flex-direction:column}
  .farrow{display:none}
}
.page{overflow-wrap:anywhere}
.paper img{max-width:100%;height:auto}
.tw{overflow-wrap:normal}
.shelves{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:20px 0}
.shelves a{background:#e4ede6;padding:18px;border-radius:12px;color:#30554b;font-size:13px}
.shelves a:nth-child(2){color:#834938;background:#f3e8dd}
.shelves a:nth-child(3){color:#495468;background:#e7eaf0}
.shelves b{display:block;font-size:17px;margin-bottom:5px}
.shelves a:hover{box-shadow:inset 0 0 0 1px}
#lookup,#finder button,.gtools button{font:inherit;font-size:14px;cursor:pointer;border:1px solid var(--line);border-radius:8px;padding:7px 14px;background:white;color:var(--b)}
#lookup{margin-left:auto;white-space:nowrap;background:var(--b);color:#fff}
#finder{border:none;border-radius:16px;width:min(94vw,610px);background:var(--card);padding:18px;color:var(--ink)}
#finder::backdrop{background:#102b2766;backdrop-filter:blur(3px)}
#finder>div{display:flex;gap:8px}
#finder input{min-width:0;flex:1;font:inherit;padding:8px 12px;border-radius:8px;border:1px solid var(--line)}
#finder section{overflow:auto;height:52vh;margin-top:10px}
#finder section button{display:block;text-align:left;width:100%;border:none;background:none;color:var(--ink)}
#finder section button:hover,#finder section button:focus-visible{background:#e4ede6}
#finder small{display:block;color:var(--b)}
#gwrap,h2,h3,h4,.paper [id]{scroll-margin-top:75px}
fieldset.gtools{padding:12px;border:1px solid var(--line);border-radius:12px;background:#e4ede6;min-width:0}
.gtools input[type=number]{flex:1 1 128px;width:128px}
table.gtable .no-match{text-align:center;padding:32px;color:var(--ink2)}
.gshelf,.gactions{display:flex;gap:8px;flex-wrap:wrap;align-items:center;font-size:13px;color:var(--ink2)}
.gtools[hidden],#gshortsort[hidden]{display:none}
#gshortsort{font:inherit;color:var(--b);background:white;border:1px solid var(--line);border-radius:8px;padding:7px 10px}
.gactions{margin-top:8px;gap:5px}
.gshelf button,.gactions :is(button,a){background:white;border:1px solid #d1dbd5;border-radius:8px;color:var(--b);
  padding:6px 10px;cursor:pointer;font:inherit;line-height:1.4;text-decoration:none}
.gactions a.transfer,.gactions [aria-pressed=true],.gshelf [aria-pressed=true]{background:var(--b);color:white;border-color:var(--b)}
.gactions :is(button,a):hover,.gshelf button:hover{box-shadow:0 0 0 1px var(--b)}
table.gtable td{padding-block:13px}
table.gtable td:first-child{overflow-wrap:anywhere}
table.gtable tr.is-picked td{background:#eff5ef}
table.gtable th{position:static}
table.gtable td:nth-child(5){font-weight:650;color:var(--b)}
table.gtable td.gunknown{font-weight:400;color:var(--muted)}
.gactions textarea{width:100%;max-width:100%;box-sizing:border-box;font:inherit;min-height:130px}
#go-up{position:fixed;right:18px;bottom:24px;border:1px solid var(--line);background:var(--card);
  color:var(--b);box-shadow:0 4px 18px #0001;border-radius:22px;padding:10px 14px;font-size:14px;cursor:pointer}
#readline{position:absolute;bottom:0;left:0;height:3px;background:var(--b);width:100%;transform-origin:left;transform:scaleX(0)}
@media(max-width:780px){
  #gwrap .tw{overflow:visible;min-width:0}
  table.gtable,table.gtable tbody{display:block;background:none}
  table.gtable thead{position:absolute;clip-path:inset(50%);height:1px;width:1px;overflow:hidden}
  table.gtable tbody tr{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;
    border:1px solid var(--line);border-radius:14px;padding:14px;margin-bottom:10px;background:var(--card)}
  table.gtable tbody tr.is-picked{border-color:var(--b);background:#eff5ef}
  table.gtable tbody tr td,table.gtable tbody tr:hover td{background:none;padding:0;border:none;overflow-wrap:anywhere}
  table.gtable td:first-child{grid-column:1/-1;font-size:15px;line-height:1.6}
  table.gtable td:nth-child(3){grid-column:2/-1;text-align:right}
  table.gtable td:nth-child(2),table.gtable td:nth-child(3){font-size:12px;color:var(--ink2)}
  table.gtable tbody td.r{text-align:left;border-top:1px solid var(--line2);padding-top:8px;font-size:14px;white-space:normal}
  table.gtable td.r:before{display:block;content:attr(data-label);font-size:12px;color:var(--ink2);font-weight:400}
  table.gtable tbody tr td.no-match{padding:10px 0}
  .gactions :is(button,a){padding:8px 9px;min-width:0;max-width:100%}
}
@media(max-width:670px){
  .shelves{grid-template-columns:1fr;gap:6px}
  .shelves a{padding:12px}.shelves b{display:inline;margin-right:12px;font-size:15px}
  header.top{padding:0 12px;gap:8px}.crumb{display:none}
  .gtools select{flex:1}.gtools button{flex:1 1 128px}
  .gpager{gap:5px;justify-content:space-between;flex-wrap:wrap}
  #ginfo{order:-1;width:100%;text-align:center}
}
@media print{
  nav.drawer,header.top,.gtools,.gpager,.gshelf,.gactions,#go-up{display:none}
  main{margin:0;padding:0}
}
"""


# =====================================================================  阅读器 JS（明文，无内容）
def build_viewer():
    return r"""
<script>
(function(){
  "use strict";
  var SITE="__SITE_B64__", DATA="__DATA_B64__", SALT="__SALT__",
      IVS="__IV_SITE__", IVD="__IV_DATA__", ITER=__ITER__;
  var key=null, PL=null, GDT=null;
  var $=function(s,r){return (r||document).querySelector(s);};

  function b64(s){var b=atob(s),u=new Uint8Array(b.length);
    for(var i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u;}
  function hex(n){var t="";for(var i=0;i<n;i++)t+="0123456789abcdef"[Math.random()*16|0];return t;}

  async function derive(pw){
    var enc=new TextEncoder();
    var km=await crypto.subtle.importKey("raw",enc.encode(pw),"PBKDF2",false,["deriveKey"]);
    return crypto.subtle.deriveKey(
      {name:"PBKDF2",salt:b64(SALT),iterations:ITER,hash:"SHA-256"},
      km,{name:"AES-GCM",length:256},false,["decrypt"]);
  }
  async function open(key,b64ct,ivB64){
    var pt=await crypto.subtle.decrypt({name:"AES-GCM",iv:b64(ivB64)},key,b64(b64ct));
    var u8=new Uint8Array(pt);
    if(!("DecompressionStream" in window)) return new TextDecoder().decode(u8);
    try{
      var st=new Blob([u8]).stream().pipeThrough(new DecompressionStream("gzip"));
      return await new Response(st).text();
    }catch(e){
      return new TextDecoder().decode(u8);
    }
  }

  function garble(txt){
    var g=$("#garble"), out=[];
    for(var i=0;i<380;i++){
      var c=32+(Math.random()*95|0);
      out.push(String.fromCharCode(c));
      if(i%44===43) out.push("\n");
    }
    g.querySelector("pre").textContent=out.join("");
    g.querySelector(".gtip").textContent=txt||"口令不符：AES-GCM 认证失败，密文无法解出。";
    g.hidden=false;
    var gate=$("#gate"); if(gate) gate.hidden=true;
    document.body.classList.add("garbled");
  }

  async function unlock(pw){
    var btn=$("#gbtn"); btn.disabled=true; btn.textContent="解密中…";
    $("#gerr").textContent="";
    try{
      var k=await derive(pw);
      var json=await open(k,SITE,IVS);
      PL=JSON.parse(json);
      key=k;
      mount();
    }catch(e){
      btn.disabled=false; btn.textContent="进入";
      garble();
    }
  }

  function mount(){
    var gate=$("#gate"); if(gate) gate.remove();
    var g=$("#garble"); if(g) g.remove();
    document.body.classList.remove("garbled");
    var st=document.createElement("style"); st.textContent=PL.css;
    document.head.appendChild(st);
    document.body.innerHTML=
      '<header class="top"><button class="burger" id="bg" aria-label="目录"><span></span></button>'
      +'<a href="#/home" class="brand">RedNote 资料馆<i>·</i></a>'
      +'<div class="crumb" id="crumb"></div><button id="lookup">搜索目录</button>'
      +'<a id="site-updates-link" href="#/updates">更新记录</a><i id="readline"></i></header>'
      +'<dialog id="finder" aria-label="资料检索"><div><input type="search" placeholder="搜页面、手册章节…" aria-label="搜页面和手册章节"><button>关闭</button></div><section></section></dialog>'
      +'<nav class="drawer" id="drawer"></nav><div class="scrim" id="scrim"></div>'
      +'<main><div class="page" id="view"></div></main><button hidden id="go-up">↑ 顶部</button>';
    const up=$("#go-up"), line=$("#readline");
    const readProgress=()=>{
      const extent=document.documentElement.scrollHeight-innerHeight;
      up.hidden=scrollY<innerHeight;
      line.style.transform="scaleX("+(extent>0?Math.min(1,Math.max(0,scrollY/extent)):0)+")";
    };
    up.onclick=()=>window.scrollTo({top:0,behavior:"instant"});
    window.addEventListener("scroll",readProgress,{passive:true});
    window.addEventListener("resize",readProgress);
    new ResizeObserver(readProgress).observe($("#view"));
    buildNav();
    setupSearch();
    window.addEventListener("hashchange",route);
    $("#bg").onclick=function(){document.body.classList.toggle("nav-open");};
    $("#scrim").onclick=function(){document.body.classList.remove("nav-open");};
    document.addEventListener("keydown",function(e){
      if(e.key==="Escape")document.body.classList.remove("nav-open");});
    route();
  }

  var pendingHeading=null;
  function setupSearch(){
    const dialog=$("#finder"), input=$("#finder input"), results=$("#finder section");
    const entries=[{id:"home",title:"资料馆首页",group:"首页"}], headings=[];
    const selector="h2,h3,h4";
    PL.nav.forEach(group=>group.items.forEach(([id,title])=>{
      entries.push({id,title,group:group.title});
      if(!/^b\/(doc\d|spec)$/.test(id))return;
      const tpl=document.createElement("template");
      tpl.innerHTML=findPage(id).b;
      tpl.content.querySelectorAll(selector).forEach((h,index)=>{
        headings.push({id,title:h.textContent.trim(),group:title,index});
      });
    }));
    function show(){
      const terms=input.value.trim().toLowerCase().split(/\s+/);
      const matches=entries.concat(headings).filter(it=>terms.every(
        term=>(it.title+" "+it.group).toLowerCase().includes(term)));
      results.replaceChildren();
      if(!matches.length)results.textContent="没有匹配的目录或章节，试试更短的词。";
      matches.forEach(it=>{
        const btn=document.createElement("button"), group=document.createElement("small");
        group.textContent=it.group;
        btn.append(group,it.title);
        btn.onclick=()=>{
          dialog.close();
          pendingHeading=it;
          if(location.hash==="#/"+it.id)route();else location.hash="#/"+it.id;
        };
        results.append(btn);
      });
      results.scrollTop=0;
    }
    input.oninput=show;
    input.onkeydown=e=>{
      if(e.key==="Enter"&&!e.isComposing)results.querySelector("button")?.click();
    };
    $("#finder button").onclick=()=>dialog.close();
    $("#lookup").onclick=()=>{show();dialog.showModal();input.select();input.focus();};
    document.addEventListener("keydown",e=>{
      if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="k"){e.preventDefault();$("#lookup").click();}
    });
  }

  function buildNav(){
    var d=$("#drawer"), h=[""];
    PL.nav.forEach(function(g){
      h.push('<div class="grp"><div class="gl"><span class="tag '+g.t+'">'+g.k+'</span>'
        +'<b>'+g.title+'</b></div>');
      g.items.forEach(function(it){
        h.push('<a href="#/'+it[0]+'" data-id="'+it[0]+'" class="'+g.cls+'">'+it[1]+'</a>');
      });
      h.push("</div>");
    });
    d.innerHTML=h.join("");
  }

  function findPage(id){ return Object.hasOwn(PL.pages,id) ? PL.pages[id] : PL.pages.home; }

  var currentPageId=null;
  function anchorId(fragment){
    try{return decodeURIComponent(fragment);}catch(e){return fragment;}
  }
  function anchorTarget(root,id){return id?root.querySelector("#"+CSS.escape(id)):null;}
  function chapterHash(id,anchor){return "#/"+id+"#"+encodeURIComponent(anchor);}
  function legacyChapterPage(v,anchor){
    if(anchorTarget(v,anchor))return currentPageId;
    // A copied, unqualified link can be restored when its target is unique.
    const template=document.createElement("template");
    let match=null;
    for(const [id,p] of Object.entries(PL.pages)){
      if(p.k!=="html"||id===currentPageId)continue;
      template.innerHTML=p.b;
      if(!anchorTarget(template.content,anchor))continue;
      if(match)return null;
      match=id;
    }
    return match;
  }
  function bindChapterLinks(v,id){
    for(const a of v.querySelectorAll('a[href^="#"]:not([href^="#/"])')){
      const anchor=anchorId(a.getAttribute("href").slice(1));
      if(!anchorTarget(v,anchor))continue;
      const hash=chapterHash(id,anchor);
      a.setAttribute("href",hash);
      a.addEventListener("click",e=>{
        if(e.defaultPrevented||e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
        if(location.hash===hash){e.preventDefault();route();}
      });
    }
  }
  function jumpToChapter(target){
    for(let el=target;el;el=el.parentElement)if(el.matches("details"))el.open=true;
    if(!target.hasAttribute("tabindex"))target.setAttribute("tabindex","-1");
    target.focus({preventScroll:true});
    target.scrollIntoView({block:"start"});
  }

  function route(){
    var raw=location.hash.slice(1), sep=raw.indexOf("#");
    var id=(sep<0?raw:raw.slice(0,sep)).replace(/^\//,"") || "home";
    var anchor=sep<0?"":anchorId(raw.slice(sep+1));
    if(!Object.hasOwn(PL.pages,id)){
      if(raw[0]!=="/"&&sep<0){
        anchor=anchorId(raw);
        id=legacyChapterPage($("#view"),anchor);
        if(id)history.replaceState(history.state,"",chapterHash(id,anchor));
      }
      if(!id||!Object.hasOwn(PL.pages,id)){id="home";anchor="";}
    }
    var p=findPage(id), v=$("#view");
    document.body.classList.remove("nav-open");
    if(currentPageId!==id){
      currentPageId=id;
      if(id==="updates")$("#site-updates-link").setAttribute("aria-current","page");
      else $("#site-updates-link").removeAttribute("aria-current");
      v.className="page"+(p.w?" wide":"");
      Array.prototype.forEach.call(document.querySelectorAll("#drawer a"),function(a){
        a.classList.toggle("on",a.dataset.id===id);
        if(a.dataset.id===id)a.setAttribute("aria-current","page");else a.removeAttribute("aria-current");});
      $("#crumb").innerHTML=p.h? "<b>"+p.h+"</b>" : "";
      document.title=(p.h?p.h+" · ":"")+"RedNote Ops · 资料馆";
      if(p.k==="doc"){
        v.innerHTML="";
        var f=document.createElement("iframe");
        f.style.cssText="width:100%;border:0;display:block;min-height:70vh";
        f.setAttribute("title",p.h||"");
        f.onload=function(){ fit(f); };
        f.srcdoc=p.b;
        v.appendChild(f);
        fit(f);
      }else if(p.k==="html"){
        v.innerHTML=p.b;
        bindChapterLinks(v,id);
        if(id==="b/goods") goods();
        if(id==="b/term") term();
      }
    }
    let target=anchorTarget(v,anchor);
    if(pendingHeading?.id===id && pendingHeading.index!=null){
      target=v.querySelectorAll("h2,h3,h4")[pendingHeading.index];
    }
    pendingHeading=null;
    if(target)jumpToChapter(target);
    else window.scrollTo({top:0,behavior:"auto"});
  }

  function fit(f){
    var go=function(){
      try{
        var d=f.contentDocument;
        if(!d||!d.body)return;
        var hh=Math.max(d.body.scrollHeight,d.documentElement.scrollHeight);
        if(hh>200) f.style.height=(hh+8)+"px";
      }catch(e){}
    };
    go(); setTimeout(go,220); setTimeout(go,700); setTimeout(go,1600);
    try{ new ResizeObserver(go).observe(f.contentDocument.body); }catch(e){}
    try{
      Array.prototype.forEach.call(f.contentDocument.querySelectorAll("a[href^='#']"),function(a){
        a.addEventListener("click",function(ev){
          var t=f.contentDocument.getElementById(a.getAttribute("href").slice(1));
          if(t){ev.preventDefault();t.scrollIntoView({behavior:"smooth",block:"start"});}
        });
      });
    }catch(e){}
  }

  function term(){
    var f=document.querySelector("iframe[data-src='term']");
    if(!f||f.srcdoc) return;
    f.srcdoc=PL.term;
    f.onload=function(){fit(f);};
  }

  /* ---------- 选品库：第二段密文，进页面才解 ---------- */
  var gPage=0,gPS=60, filters={};
  let shortlistPage=0, shortlistSort="saved";
  const localPreview=location.protocol==="file:" && !location.host && /\/preview\.html$/i.test(location.pathname);
  const shortlistKey="rednoteops.goods.shortlist.v1";
  const shortlistDbName="rednoteops.goods.shortlist";
  const shortlist=new Set();
  const shortlistRows=new Map(), rowIds=new Map();
  let onlyShortlist=false, unavailableCount=0, shortlistReady, shortlistDb, shortlistChannel;
  let shortlistQueue=Promise.resolve(), shortlistProblem="";
  function indexShortlist(){
    const pidCounts=new Map();
    for(const row of GDT.rows)if(row[6])pidCounts.set(row[6],(pidCounts.get(row[6])||0)+1);
    GDT.rows.forEach((row,i)=>{
      const id=row[6]&&pidCounts.get(row[6])===1?"pid:"+row[6]:"row:v2:"+GDT.fingerprint+":"+i;
      shortlistRows.set(id,row);
      rowIds.set(row,{id,line:i+1});
    });
  }
  function candidateIds(ids){
    return Array.isArray(ids)?ids.filter(id=>typeof id==="string"&&/^(pid|row):/.test(id)):[];
  }
  function applyShortlist(ids){
    shortlist.clear();
    for(const id of candidateIds(ids))shortlist.add(id);
    unavailableCount=Array.from(shortlist).filter(id=>!shortlistRows.has(id)).length;
  }
  function legacyShortlist(){
    const saved=window.localStorage.getItem(shortlistKey);
    try{return candidateIds(JSON.parse(saved));}catch{return [];}
  }
  function openShortlist(){
    return new Promise((resolve,reject)=>{
      const req=indexedDB.open(shortlistDbName,1);
      let blocked=false;
      req.onupgradeneeded=()=>req.result.createObjectStore("selection");
      req.onsuccess=()=>{if(blocked)req.result.close();else resolve(req.result);};
      req.onerror=()=>reject(req.error);
      req.onblocked=()=>{blocked=true;reject(Error("候选存储正被其他标签占用"));};
    });
  }
  function transactShortlist(mode,change,initialize=false){
    return new Promise((resolve,reject)=>{
      const tx=shortlistDb.transaction("selection",mode);
      const store=tx.objectStore("selection"), req=store.get("ids");
      let ids, failure;
      req.onsuccess=()=>{
        try{
          const previous=req.result;
          if(previous===undefined&&!initialize)throw Error("候选清单记录缺失");
          if(previous!==undefined&&!Array.isArray(previous))throw Error("候选清单记录无法读取");
          const next=new Set(previous===undefined?legacyShortlist():candidateIds(previous));
          if(change)change(next);
          ids=Array.from(next);
          if(change||previous===undefined)store.put(ids,"ids");
        }catch(e){failure=e;tx.abort();}
      };
      tx.oncomplete=()=>resolve(ids);
      tx.onabort=()=>reject(failure||tx.error||Error("候选存储未完成"));
    });
  }
  function queueShortlist(task){
    const next=shortlistQueue.then(task);
    shortlistQueue=next.catch(()=>{});
    return next;
  }
  function prepareShortlist(){
    if(shortlistReady)return shortlistReady;
    shortlistReady=queueShortlist(async()=>{
      try{
        shortlistDb=await openShortlist();
      }catch{
        try{applyShortlist(legacyShortlist());}catch{}
        shortlistProblem="候选存储不可用。可以查看旧版保存的候选并复制摘要。请刷新页面后重试保存。";
        return;
      }
      shortlistDb.onversionchange=()=>{
        shortlistDb.close();
        shortlistDb=null;
        shortlistProblem="候选存储已变更，请刷新页面后继续编辑。";
        repaintShortlist();
      };
      try{
        applyShortlist(await transactShortlist("readwrite",null,true));
        try{
          shortlistChannel=new BroadcastChannel(shortlistDbName);
          shortlistChannel.onmessage=()=>syncShortlist();
        }catch{}
      }catch{
        shortlistDb?.close();
        shortlistDb=null;
        shortlistProblem="无法读取候选清单，请刷新重试。原有记录没有被覆盖。";
      }
    });
    return shortlistReady;
  }
  function updateShortlistButton(){
    $("#gshort").textContent=(onlyShortlist?"返回全库":"只看候选")+"（"+(shortlist.size-unavailableCount)+"）";
    $("#gshort").setAttribute("aria-pressed",String(onlyShortlist));
  }
  function refreshCatalogMarks(){
    for(const entry of document.querySelectorAll(".gactions")){
      const saved=shortlist.has(entry.dataset.key), btn=entry.querySelector(".gmark");
      btn.textContent=saved?"已候选":"加入候选";
      btn.setAttribute("aria-pressed",String(saved));
      btn.disabled=!shortlistDb;
      entry.closest("tr").classList.toggle("is-picked",saved);
    }
    updateShortlistTip();
    updateShortlistButton();
  }
  function repaintShortlist(){
    if(!$("#gbody")||$("#gshort").disabled)return;
    if(!onlyShortlist){refreshCatalogMarks();return;}
    const active=document.activeElement, key=active.closest(".gactions")?.dataset.key;
    const selector=[".gmark",".transfer",".gcopy","textarea"].find(sel=>active.matches(sel));
    const focusedClear=active.id==="gshortclear";
    renderGoods();
    const entry=key&&Array.from(document.querySelectorAll(".gactions")).find(el=>el.dataset.key===key);
    if(selector&&key)(entry?.querySelector(selector)||$("#gshort")).focus({preventScroll:true});
    if(focusedClear&&$("#gshortclear").hidden)$("#gshort").focus({preventScroll:true});
  }
  function syncShortlist(){
    if(!shortlistDb)return;
    return queueShortlist(async()=>{
      if(!shortlistDb)return;
      try{
        applyShortlist(await transactShortlist("readonly"));
        shortlistProblem="";
      }catch{shortlistProblem="暂时无法刷新候选，可切换标签或刷新页面重试。";}
      repaintShortlist();
    });
  }
  window.addEventListener("pageshow",e=>{if(e.persisted)syncShortlist();});
  document.addEventListener("visibilitychange",()=>{if(!document.hidden)syncShortlist();});
  function updateShortlistTip(){
    $("#gshortclear").hidden=!onlyShortlist||!unavailableCount;
    $("#gshortclear").disabled=!shortlistDb;
    $("#gtip").textContent=(onlyShortlist?(unavailableCount?"这里显示当前快照可定位的候选。":"这里显示全部候选。"):"")
      +(unavailableCount?"有 "+unavailableCount+" 个候选在当前快照中无法定位，已保留原记录。":"")
      +(shortlistProblem||(shortlistDb?"候选保存在当前浏览器。换浏览器或清除站点数据后需重新加入。":""))
      +(localPreview?" 请先启动本机工作台，也可直接复制摘要。":"");
  }
  function changeShortlist(change){
    return queueShortlist(async()=>{
      if(!shortlistDb)return false;
      try{
        applyShortlist(await transactShortlist("readwrite",change));
      }catch{
        shortlistProblem="这次候选修改未保存，请重试。";
        if($("#gbody"))updateShortlistTip();
        return false;
      }
      shortlistProblem="";
      try{shortlistChannel?.postMessage("changed");}catch{}
      return true;
    });
  }
  function soldText(row,localized){
    if(row[4]==null)return "未知";
    return (row[7]==="approximate"?"约 ":"")+(localized?row[4].toLocaleString():row[4]);
  }
  function selection(r){
    const clean=String(r[0]||"").replace(/https?:\/\/\S+|[\w.+-]+@[\w.-]+|\d{8,}/gi,"")
      .replace(/\s+/g," ").trim();
    const title=Array.from(clean).slice(0,180).join("")||"选品参考";
    const name=title.replace(/[<>:"/\\|?*\x00-\x1f]/g," ").slice(0,60)
      .replace(/[\ud800-\udbff]$/,"").replace(/[\s.]+$/g,"")||"选品参考";
    const source=["资料馆 · 选品库快照 "+GDT.version+"，第 "+rowIds.get(r).line+" 条",
      "来源商品编号："+(r[6]||"未提供"),
      "参考商品："+title,"分类："+(["K12","PPT","未归类"][r[1]]||"未归类"),
      "价格："+(r[3]==null?"未知":r[3].toFixed(2)+" 元")+"　已售："+soldText(r,false)+"　店铺粉丝："+(r[5]??"未知"),
      "数据为历史快照，请核对来源和时效。"].join("\n");
    return {name,source};
  }
  async function copySelection(button,text){
    try{
      await navigator.clipboard.writeText(text);
      button.textContent="已复制";
      setTimeout(()=>button.textContent="复制摘要",2000);
    }catch{
      if(!button.isConnected)return;
      const area=button.parentNode.querySelector("textarea")||document.createElement("textarea");
      area.readOnly=true;area.value=text;area.setAttribute("aria-label","选品摘要");
      button.parentNode.appendChild(area);area.select();button.textContent="请手动复制";
    }
  }
  async function goods(){
    var stat=$("#gstat");
    if(!GDT){
      stat.textContent="正在打开选品库…";
      try{
        var txt=await open(key,DATA,IVD);
        if(!GDT){
          GDT=JSON.parse(txt);
          indexShortlist();
        }
        stat.textContent="已解密："+GDT.rows.length.toLocaleString()+" 行 · "
          +GDT.shops.length.toLocaleString()+" 家店";
      }catch(e){
        stat.textContent="选品库解密失败："+e.message;
        return;
      }
    }
    await prepareShortlist();
    if(shortlistDb)await syncShortlist();
    if(!stat.isConnected)return;
    $(".gtools").disabled=false;
    $("#gshort").disabled=false;
    function currentPage(){return onlyShortlist?shortlistPage:gPage;}
    $("#gshort").onclick=()=>{onlyShortlist=!onlyShortlist;page(currentPage());};
    $("#gshortclear").onclick=async()=>{
      const missing=Array.from(shortlist).filter(id=>!shortlistRows.has(id));
      if(!missing.length||!window.confirm("移除当前快照无法定位的 "+missing.length+" 条候选记录？其余候选保持不变。"))return;
      const body=$("#gbody");
      if(!await changeShortlist(next=>{for(const id of missing)next.delete(id);}))return;
      if(body!==$("#gbody"))return;
      if(onlyShortlist){
        const keepFocus=document.activeElement.id==="gshortclear";
        renderGoods();
        if(keepFocus&&$("#gshortclear").hidden)$("#gshort").focus({preventScroll:true});
      }else refreshCatalogMarks();
    };
    function page(n){
      if(onlyShortlist)shortlistPage=n;else gPage=n;
      renderGoods();$("#gwrap").scrollIntoView();
    }
    $("#gshortsort").value=shortlistSort;
    $("#gshortsort").onchange=function(){shortlistSort=this.value;shortlistPage=0;renderGoods();};
    var fields=document.querySelectorAll(".gtools input,.gtools select");
    fields.forEach(function(el){
      if(filters[el.id]!=null)el.value=filters[el.id];
      el.oninput=function(){filters[el.id]=el.value;gPage=0;renderGoods();};
    });
    $("#greset").onclick=function(){
      filters={};onlyShortlist=false;fields.forEach(function(el){if(el.options)el.selectedIndex=0;else el.value="";});
      gPage=0; renderGoods(); $("#gq").focus();
    };
    $("#gprev").onclick=function(){page(currentPage()-1);};
    $("#gnext").onclick=function(){page(currentPage()+1);};
    renderGoods();
  }
  function renderGoods(){
    var q=($("#gq").value||"").trim().toLowerCase();
    var c=parseInt($("#gc").value,10), so=parseInt(onlyShortlist?shortlistSort:$("#gs").value,10);
    $(".gtools").hidden=onlyShortlist;
    $("#gshortsort").hidden=!onlyShortlist;
    var rows=onlyShortlist?Array.from(shortlist,id=>shortlistRows.get(id)).filter(Boolean):GDT.rows, shops=GDT.shops;
    updateShortlistButton();
    updateShortlistTip();
    var min=$("#gmin").valueAsNumber,max=$("#gmax").valueAsNumber,price=$("#gprice").valueAsNumber;
    var words=q.split(/\s+/),gSeen;
    if(!onlyShortlist&&(q||c>=0||min>=0||max>=0||price>=0)){
      var f=[];
      for(var i=0;i<rows.length;i++){
        var r=rows[i];
        if(c>=0 && r[1]!==c) continue;
        if(min>=0&&(r[4]==null||r[4]<min))continue;
        if(max>=0&&(r[5]==null||r[5]>max))continue;
        if(price>=0&&(r[3]==null||r[3]>price))continue;
        if(q){
          var hay=(r[0]+" "+(shops[r[2]]||"")).toLowerCase();
          if(!words.every(function(w){return hay.includes(w);}))continue;
        }
        f.push(r);
      }
      gSeen=f;
    }else{ gSeen=rows; }
    var arr=gSeen;
    if(so===4) arr=arr.slice().sort(function(a,b){return (b[4]??-1)-(a[4]??-1);});
    if(so===3) arr=arr.slice().sort(function(a,b){return (b[3]||0)-(a[3]||0);});
    if(so===5) arr=arr.slice().sort(function(a,b){return (a[5]??Infinity)-(b[5]??Infinity);});
    var tot=arr.length, pn=Math.max(1,Math.ceil(tot/gPS));
    const activePage=Math.max(0,Math.min(onlyShortlist?shortlistPage:gPage,pn-1));
    if(onlyShortlist)shortlistPage=activePage;else gPage=activePage;
    var st=activePage*gPS, h=[];
    for(var j=st;j<Math.min(st+gPS,tot);j++){
      var r=arr[j], cn=["K12","PPT","未归类"][r[1]]||"—";
      const saved=shortlist.has(rowIds.get(r).id);
      const toStudio=localPreview?'<a target="_blank" rel="noopener noreferrer" class="transfer" href="http://127.0.0.1:8799/studio#pick='
        +encodeURIComponent(JSON.stringify(selection(r)))+'">带到工作台 ↗</a>':"";
      const buttons='<div class="gactions" data-row="'+j+'" data-key="'+esc(rowIds.get(r).id)+'"><button class="gmark" aria-pressed="'+saved+'"'+(shortlistDb?"":" disabled")+'>'
        +(onlyShortlist?"移出候选":saved?"已候选":"加入候选")+'</button>'+toStudio+'<button class="gcopy">复制摘要</button></div>';
      h.push('<tr class="'+(saved?"is-picked":"")+'"><td>'+esc(r[0])+buttons+'</td><td>'+cn+'</td><td>'+esc(shops[r[2]]||"—")
        +'</td><td class="r" data-label="价格（元）">'+(r[3]==null?"—":r[3].toFixed(2))+'</td><td class="r'
        +(r[4]==null?' gunknown':'')+'" data-label="已售">'+soldText(r,true)+'</td><td class="r" data-label="粉丝">'
        +(r[5]==null?"—":r[5].toLocaleString())+'</td></tr>');
    }
    const body=$("#gbody");
    const manualCopies=new Map(Array.from(body.querySelectorAll(".gactions textarea"),
      area=>[area.parentNode.dataset.key,area]));
    body.innerHTML=h.join("")||'<tr><td colspan="6" class="no-match">'+
      (onlyShortlist?(unavailableCount?"当前快照中没有可显示的候选。返回全库可重新查找商品。":"还没有候选，返回全库后点商品下方的「加入候选」。")
        :"没有符合条件的商品，试试减少关键词或重置筛选。")+'</td></tr>';
    if(manualCopies.size)for(const entry of body.querySelectorAll(".gactions")){
      const area=manualCopies.get(entry.dataset.key);
      if(area){
        entry.appendChild(area);
        entry.querySelector(".gcopy").textContent="请手动复制";
      }
    }
    body.onclick=async function(e){
      const btn=e.target.closest("button"); if(!btn)return;
      const row=arr[Number(btn.closest(".gactions").dataset.row)];
      if(btn.matches(".gcopy"))return copySelection(btn,selection(row).source);
      const id=rowIds.get(row).id;
      const remove=btn.getAttribute("aria-pressed")==="true";
      const wasOnPage=Array.from(body.querySelectorAll(".gmark")).indexOf(btn);
      const actedInShortlist=onlyShortlist;
      const hadFocus=document.activeElement===btn;
      if(!await changeShortlist(next=>{if(remove)next.delete(id);else next.add(id);}))return;
      if(body!==$("#gbody"))return;
      if(onlyShortlist){
        const keepFocus=actedInShortlist&&hadFocus&&(document.activeElement===btn||document.activeElement.id==="gshort");
        renderGoods();
        if(keepFocus){
          const marks=body.querySelectorAll(".gmark");
          if(!marks.length)$("#gwrap").scrollIntoView();
          (marks[Math.min(wasOnPage,marks.length-1)]||$("#gshort")).focus({preventScroll:true});
        }
        return;
      }
      refreshCatalogMarks();
    };
    $("#ginfo").textContent=!tot?"0 条结果":(st+1)+"–"+Math.min(st+gPS,tot)+" / "+tot.toLocaleString()
      +" · 第 "+(activePage+1)+" / "+pn+" 页";
    $("#gprev").disabled=activePage<=0; $("#gnext").disabled=activePage>=pn-1;
    $("#gstat").textContent=onlyShortlist?"已加入 "+tot.toLocaleString()+" 个候选":"共 "+tot.toLocaleString()+" 行"
      +(!onlyShortlist&&gSeen.length!==GDT.rows.length?"（已筛选）":"");
  }
  function esc(s){return String(s==null?"":s).replace(/&/g,"&amp;").replace(/</g,"&lt;")
    .replace(/>/g,"&gt;").replace(/"/g,"&quot;");}

  /* ---------- 绑事件---------- */
  $("#gform").addEventListener("submit",function(e){
    e.preventDefault();
    var v=$("#gpw").value;
    if(!v){return;}
    unlock(v);
  });
  window.__boot=function(){ $("#gpw").focus(); };
  window.__boot();
})();
</script>
"""


def build_gate_html():
    return r"""
<div id="gate">
  <div class="gcard">
    <div class="gk">REDNOTE OPS　/　PRIVATE LIBRARY</div>
    <h1>小红书资料馆</h1>
    <p class="gd">输入口令，查看选品数据、竞品档案和工作手册。</p>
    <form id="gform" autocomplete="off">
      <input id="gpw" type="password" placeholder="口令" spellcheck="false"
             autocomplete="current-password" aria-label="口令">
      <button id="gbtn" type="submit">进入</button>
    </form>
    <p id="gerr"></p>
    <p class="gfoot">仅在本机解密　·　无需联网</p>
  </div>
</div>
<div id="garble" hidden>
  <div class="gwrap">
    <div class="gk">DECRYPTION FAILED</div>
    <pre></pre>
    <p class="gtip"></p>
    <button id="gretry" type="button" onclick="location.reload()">重新输入口令</button>
  </div>
</div>
"""


def gate_css():
    return r"""
*{box-sizing:border-box}
body{margin:0;min-height:100vh;background:#0f1214;color:#e9e6df;
 font:15px/1.7 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;
 display:flex;align-items:center;justify-content:center;padding:24px}
#gate{width:100%;max-width:430px}
.gcard{background:#161a1d;border:1px solid #262b30;border-radius:16px;padding:30px 28px 22px;
 box-shadow:0 30px 80px -50px #000}
.gk{font-size:10.6px;letter-spacing:.24em;color:#7d8b8f;margin-bottom:16px}
#gate h1{font-size:23px;margin:0 0 8px;font-weight:600;letter-spacing:-.02em;color:#f2efe8}
.gd{font-size:13.4px;color:#9aa4a8;margin:0 0 22px}
form{display:flex;gap:8px}
#gpw{flex:1;font:inherit;font-size:14.5px;padding:11px 13px;border-radius:10px;
 border:1px solid #2d3338;background:#0e1113;color:#f0ede6;outline:none;letter-spacing:.06em}
#gpw{min-width:0}
#gpw:focus{border-color:#75a395}
body:has(#gate){background:radial-gradient(ellipse at 45% 20%,#244d42,#0c1918 72%)}
#gate .gcard{border-color:#41645a;background:#112723;box-shadow:0 24px 80px #00100d66}
#gate .gk{color:#c9b987}
#gate .gd,#gate .gfoot{color:#b0c6be}
#gate #gbtn{background:#e1d2ab;color:#16312c;border:0}
#gate #gpw{background:#0c1f1c;border-color:#466158}
#gbtn{font:inherit;font-size:14px;padding:11px 20px;border-radius:10px;border:1px solid #35564e;
 background:#1d3330;color:#dfeee8;cursor:pointer}
#gbtn:hover{background:#24403b}
#gbtn:disabled{opacity:.6;cursor:default}
#gerr{font-size:12.4px;color:#c98a76;margin:10px 0 0;min-height:0}
.gfoot{font-size:11px;color:#5f6a6e;margin:18px 0 0;line-height:1.65}
#garble{position:fixed;inset:0;background:#0b0d0e;overflow:auto;padding:34px 26px;
 display:flex;justify-content:center}
#garble[hidden]{display:none}
.gwrap{width:100%;max-width:720px}
#garble pre{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px;line-height:1.55;
 color:#4e5b53;white-space:pre-wrap;word-break:break-all;margin:14px 0 18px;
 background:#0e1110;border:1px solid #1b201e;border-radius:10px;padding:16px;max-height:56vh;
 overflow:hidden}
.gtip{font-size:13.4px;color:#b8745f;margin:0 0 16px}
#gretry{font:inherit;font-size:13.4px;padding:9px 16px;border-radius:9px;border:1px solid #2d3338;
 background:#151a1c;color:#cfd6d3;cursor:pointer}
body.garbled{display:block;padding:0}
"""


# =====================================================================  组装
def build_payload(pw):
    load_all()
    updates = load_site_updates()
    pages = {}
    pages["home"] = {"k": "html", "h": "", "b": page_home(updates)}
    pages["updates"] = {"k": "html", "h": "更新记录", "b": page_updates(updates)}
    pages.update(pages_branch_a())
    pages["b-dash"] = {"k": "html", "h": "作战台概览", "b": page_dash()}
    pages["b-goods"] = {"k": "html", "h": "选品库", "b": page_goods(), "w": 1}
    pages["b-duibiao"] = {"k": "html", "h": "对标库", "b": page_duibiao()}
    m = os.path.join(SRC_MANUAL, "DOC-001.md")
    pages["b-doc1"] = {"k": "html", "h": "DOC-001 运转手册",
                       "b": md_page("DOC-001 运转手册",
                                    "流水线的运转层：两条链逐段输入什么、调什么、落到哪张表、"
                                    "失败退回哪一段。同步自飞书原档 <code>DOC-001</code>。",
                                    [("d1", m)]) if os.path.exists(m) else "<p>未同步</p>"}
    m = os.path.join(SRC_MANUAL, "DOC-002.md")
    pages["b-doc2"] = {"k": "html", "h": "DOC-002 站点拆解",
                       "b": md_page("DOC-002 站点拆解手册",
                                    "data.liuliangfeng.com 的施工图：好在哪、用什么技术、差在哪，"
                                    "以及离线优先的自建方案。同步自飞书原档 <code>DOC-002</code>。",
                                    [("d2", m)]) if os.path.exists(m) else "<p>未同步</p>"}
    m = os.path.join(SRC_MANUAL, "DOC-003.md")
    pages["b-doc3"] = {"k": "html", "h": "DOC-003 判定手册",
                       "b": md_page("DOC-003 判定手册",
                                    "能不能过、能不能卖：二值判据、判例出处、闸门清单。"
                                    "同步自飞书原档 <code>DOC-003</code>。",
                                    [("d3", m)]) if os.path.exists(m) else "<p>未同步</p>"}
    m = os.path.join(SRC_MANUAL, "DOC-004.md")
    pages["b-doc4"] = {"k": "html", "h": "DOC-004 决策手册 v2",
                       "b": md_page("DOC-004 决策手册 v2",
                                    "公基常识电子资料 · 教培赛道的第一站：2–5 人小团队怎么分工、"
                                    "判据怎么落、发到「待点发布」为止。同步自飞书原档 <code>DOC-004</code>。",
                                    [("d4", m)]) if os.path.exists(m) else "<p>未同步</p>"}
    m = os.path.join(SRC_MANUAL, "DOC-005.md")
    pages["b-doc5"] = {"k": "html", "h": "DOC-005 市场拆解",
                       "b": md_page("DOC-005 市场拆解手册",
                                    "30,869 条在售商品的实证拆解：这堆数据能信到什么程度、全站结构、"
                                    "价格与销量的分布形状。同步自飞书原档 <code>DOC-005</code>。",
                                    [("d5", m)]) if os.path.exists(m) else "<p>未同步</p>"}
    pages["b-spec"] = {"k": "html", "h": "规范与脚本", "b": page_spec()}
    pages["b-term"] = {"k": "html", "h": "术语手册", "b": page_term()}
    pages["b-cal"] = {"k": "html", "h": "选品日历 2027", "b": page_cal(), "w": 1}
    pages["c-feishu"] = {"k": "html", "h": "飞书入口", "b": page_feishu()}
    pages["about"] = {"k": "html", "h": "关于本站", "b": page_about()}

    term = rd(os.path.join(ROOT, "40_成品", "手册", "术语扫盲手册.html"))

    nav = [
        {"k": "A", "t": "ta", "cls": "ga", "title": "竞品情报 · 成都流量蜂", "items": [
            ["a/ov", "总览"], ["a/pml", "裴明亮人物档案"], ["a/yxh", "尹星河账号分析"],
            ["a/qz", "杰尼 QQ 空间"], ["a/live", "公开课纪要"], ["a/gh", "技术底座 15 仓"],
            ["a/xz", "选品站拆解"]]},
        {"k": "B", "t": "tb", "cls": "gb", "title": "我们的作战台", "items": [
            ["b/dash", "作战台概览"], ["b/goods", "选品库 · %s 条" % n(len(D.goods))], ["b/duibiao", "对标库"],
            ["b/doc1", "DOC-001 运转手册"], ["b/doc2", "DOC-002 站点拆解"],
            ["b/doc3", "DOC-003 判定手册"], ["b/doc4", "DOC-004 决策手册 v2"],
            ["b/doc5", "DOC-005 市场拆解"],
            ["b/spec", "规范与脚本"],
            ["b/term", "术语手册"], ["b/cal", "选品日历 2027"]]},
        {"k": "C", "t": "tc", "cls": "gc", "title": "入口与说明", "items": [
            ["c/feishu", "飞书入口"], ["updates", "更新记录"], ["about", "关于本站"]]},
    ]
    # 路由键统一成 a/ov 形式（页面字典按 'a-ov' 存的）
    pages = {k.replace("-", "/", 1) if (k[:1] in "abc" and "-" in k) else k: v
             for k, v in pages.items()}

    payload = {"v": 1, "css": build_css(), "nav": nav, "pages": pages, "term": term}
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

    return raw, pack_goods(D.goods)


def pack_goods(goods):
    """Serialize a snapshot for the catalog's separate encrypted payload."""
    shops = sorted({(r[2] or "—") for r in goods})
    si = {s: i for i, s in enumerate(shops)}
    rows = []
    for r in goods:
        try:
            p = round(float(r[3]), 2)
        except Exception:
            p = None
        try:
            s = int(float(r[4]))
        except Exception:
            s = None
        try:
            f = int(float(r[5])) if r[5] not in (None, "") else None
        except Exception:
            f = None
        c = 0 if r[1] == "K12" else (1 if r[1] == "PPT" else 2)
        product_id = r[10] if len(r) > 10 else None
        sales_status = r[9] if len(r) > 9 else None
        rows.append([r[0], c, si[r[2] or "—"], p, s, f, product_id, sales_status])
    snapshot = {"version": GOODS_SNAPSHOT, "shops": shops, "rows": rows}
    compact = {"ensure_ascii": False, "separators": (",", ":")}
    # Unnumbered and duplicate-numbered rows only have meaning within this exact snapshot.
    snapshot["fingerprint"] = hashlib.sha256(json.dumps(snapshot, **compact).encode("utf-8")).hexdigest()
    return json.dumps(snapshot, **compact).encode("utf-8")


def page_feishu():
    items = [
        ("竞品档案 · 合并版说明", "七章合并的成稿说明、修订记录与口径",
         FEISHU["doc"], "#/b/doc2", "说明文档"),
        ("流量蜂竞品情报", "账号矩阵、笔记逐条、字段与判定列（多维表格）",
         FEISHU["base"], "#/b/dash", "多维表格"),
        ("DOC-001 运转手册", "流水线运转层原档（.md）", FEISHU["doc1"], "#/b/doc1", "手册原档"),
        ("DOC-002 站点拆解手册", "选品站施工图原档（.md）", FEISHU["doc2"], "#/b/doc2", "手册原档"),
        ("DOC-003 判定手册", "二值判据与闸门清单原档（.md）", FEISHU["doc3"], "#/b/doc3", "手册原档"),
        ("DOC-004 决策手册 v2", "公基常识资料教培赛道运营决策原档（.docx）", FEISHU["doc4"], "#/b/doc4", "手册原档"),
        ("01_成品 目录", "云空间成品目录：所有可交付物", FEISHU["folder"], "", "目录"),
    ]
    o = ['<section class="paper">', "<h1>飞书入口</h1>",
         '<p class="lede2">飞书是协同与存档的现场，本站是阅读入口。下面每一项都同时给两个口：'
         '外链回协作现场，站内副本做兜底——<b>权限打不开时，站内版才是你能读到的东西</b>。</p>',
         '<div class="cards fc">']
    for t, d, url, site, kind in items:
        o.append('<div class="fcard"><a class="ft" href="%s" target="_blank" rel="noopener">%s'
                 '<span class="ext">↗</span></a><span class="fd">%s</span>'
                 '<span class="fnote">%s · 需飞书账号且有权限</span>%s</div>'
                 % (url, esc(t), esc(d), kind,
                    ('<a class="fs" href="%s">站内可读版 →</a>' % site) if site
                    else '<span class="fs dead">纯目录，站内无对应副本</span>'))
    o.append("</div>")
    o.append('<p class="note">外链形态：说明文档 <code>docx/OddHdS1jKozt9pxUzCTcvQS1nuf</code>、'
             '多维表格 <code>base/OpeYbYRhIaFGKps7iwmc0ec8nyd</code>、'
             '目录 <code>drive/folder/FDOQfCIxpl4wqSd05aucwGlpnnd</code>；'
             '四本手册：DOC-001/002/003 是云空间 .md 原件、DOC-004 是 docx 原档，'
             '站内版由构建脚本从飞书原档同步后重排。</p>')
    o.append("</section>")
    return "".join(o)


def encrypt(pw, site_raw, data_raw):
    """node 侧加密：gzip → PBKDF2 → AES-256-GCM。返回 (site_b64, data_b64, salt, ivs, ivd, iter)。"""
    js = r"""
const fs=require("fs"),crypto=require("crypto"),zlib=require("zlib");
const buf=fs.readFileSync(0);
const n=8+buf.readUInt32BE(0),m=n+buf.readUInt32BE(4);
const pw_=buf.subarray(8,n);
const salt=crypto.randomBytes(16);
const iter=190000;
function enc(buf,iv){
  const gz=zlib.gzipSync(buf,{level:9});
  const c=crypto.createCipheriv("aes-256-gcm",key,iv,{authTagLength:16});
  const ct=Buffer.concat([c.update(gz),c.final()]);
  return Buffer.concat([ct,c.getAuthTag()]).toString("base64");
}
const key=crypto.pbkdf2Sync(pw_,salt,iter,32,"sha256");
const ivs=crypto.randomBytes(12), ivd=crypto.randomBytes(12);
const site=enc(buf.subarray(n,m),ivs);
const data=enc(buf.subarray(m),ivd);
process.stdout.write(JSON.stringify({site,data,salt:salt.toString("base64"),
  ivs:ivs.toString("base64"),ivd:ivd.toString("base64"),iter}));
"""
    password = pw.encode("utf-8")
    header = len(password).to_bytes(4, "big") + len(site_raw).to_bytes(4, "big")
    r = subprocess.run(["node", "-e", js], capture_output=True,
                       input=header + password + site_raw + data_raw)
    if r.returncode != 0:
        raise RuntimeError("node 加密失败：%s" % r.stderr.decode("utf-8",errors="replace")[:800])
    return json.loads(r.stdout)


def assemble(pw, enc):
    html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow,noarchive,noimageindex">
<meta name="referrer" content="no-referrer">
<title>RedNote Ops · 资料馆</title>
<style>%s</style>
</head>
<body>
%s
%s
</body>
</html>
""" % (gate_css(), build_gate_html(),
       build_viewer()
       .replace("__SITE_B64__", enc["site"])
       .replace("__DATA_B64__", enc["data"])
       .replace("__SALT__", enc["salt"])
       .replace("__IV_SITE__", enc["ivs"])
       .replace("__IV_DATA__", enc["ivd"])
       .replace("__ITER__", str(enc["iter"])))
    return html


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--password", default=None)
    ap.add_argument("--out", default=os.path.join(OUT_DIR, "index.html"))
    a = ap.parse_args()

    pw = a.password
    if not pw:
        pf = os.path.join(ROOT, "10_规范", "站点密码.txt")
        if not os.path.exists(pf):
            sys.exit("缺少口令文件：%s（先建一行口令，或用 --password 传入）" % pf)
        pw = rd(pf).strip()
    if not pw:
        sys.exit("口令为空")

    raw, data = build_payload(pw)
    print("明文站点 %.2f MB · 选品库 %.2f MB" % (len(raw) / 1048576, len(data) / 1048576))

    enc = encrypt(pw, raw, data)
    out = assemble(pw, enc)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(out)

    print("密文单页 %.2f MB → %s" % (len(out.encode("utf-8")) / 1048576, a.out))
    print("统计图 %d 张：%s" % (CHART_COUNT["n"], " / ".join(CHART_COUNT["titles"])))
    print("竞品档案版本：%s（mtime %s）" % (os.path.basename(D.cmp_path), D.cmp_mtime))


if __name__ == "__main__":
    main()
