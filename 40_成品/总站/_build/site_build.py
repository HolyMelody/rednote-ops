# -*- coding: utf-8 -*-
"""总站构建脚本 —— 把今天全部产物收进一个加密单页站。

用法：
    python site_build.py                 # 口令取 D:\\RedNoteOps\\10_规范\\站点密码.txt
    python site_build.py --password XXX  # 临时覆盖（不落盘、不入库）

产物：
    40_成品\\总站\\index.html      密文整站（唯一对外文件）
    40_成品\\总站\\_build\\site.plain.html   明文构建件（不入库，仅供本地核查）

架构：明文只放"阅读器"（解密 + 导航 + 表格渲染），所有正文、图表、数据、
样式全部进密文；数据块单独一段密文，进选品库才解密。
"""
import argparse
import base64
import csv
import gzip
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import svglib as S      # noqa: E402
import md2html as M     # noqa: E402

ROOT = r"D:\RedNoteOps"
OUT_DIR = os.path.join(ROOT, "40_成品", "总站")
SRC_MANUAL = os.path.join(OUT_DIR, "_src", "manuals")

FEISHU = {
    "doc": "https://my.feishu.cn/docx/OddHdS1jKozt9pxUzCTcvQS1nuf",
    "base": "https://my.feishu.cn/base/OpeYbYRhIaFGKps7iwmc0ec8nyd",
    "folder": "https://my.feishu.cn/drive/folder/FDOQfCIxpl4wqSd05aucwGlpnnd",
    "doc1": "https://my.feishu.cn/file/KzJvbdbC3oEljIxf1LKcOftGnjh",
    "doc2": "https://my.feishu.cn/file/FlE9b6MI2ou8aSx3FOQcIqk6nth",
    "doc3": "https://my.feishu.cn/file/KzOCbXvYZoFV0vx7kFwcySuon8b",
    "doc4": "https://my.feishu.cn/docx/BJbadnnjCok1JYxyeyHc2Zvcnzf",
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
    return chart(S.placeholder(
        "对标池 · 待入库",
        "自营方向 30,888 条里挑出的对标池尚未建表（多维表格 OpeYbYRhIaFGKps7iwmc0ec8nyd 现有为竞品字段），此处留位，不画假线。",
        cap="口径：本图不取数。对标池依赖多维表格新增「对标」字段，截至 2026-12-23 未建，"
            "故只留空位、不画任何估计线；字段建好后由本图直接读表渲染。"),
        "对标池（待入库）")


# =====================================================================  页面
def page_home():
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
        ("b-goods", "选品库 · 30,888 条", "全量商品明细，进页面才解密；可搜索、可排序、可分页", "3.3 MB"),
        ("b-duibiao", "对标库", "自家对标池：谁值得跟、跟哪一格（当前待入库）", "占位"),
        ("b-doc1", "DOC-001 运转手册", "两条链逐段可跑：输入、工具、落表、回退", "88 KB"),
        ("b-doc2", "DOC-002 站点拆解", "离线优先的自建方案与突破点", "36 KB"),
        ("b-doc3", "DOC-003 判定手册", "能不能过、能不能卖：二值判据与闸门清单", "144 KB"),
        ("b-doc4", "DOC-004 决策手册 v2", "公基常识资料 2–5 人小团队：教培赛道怎么跑、发到哪一步停", "141 KB"),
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

    return ("""
<section class="hero">
  <div class="kick">小红书虚拟资料 · 竞品情报与自营作战台 · 基线 2026-12-23</div>
  <h1>HolyMelody · RedNote Ops</h1>
  <p class="lede">今天所有产物收进同一个入口：左边一条目录，右边一篇正文，地址栏 hash 直达。
  台前卖课的是裴明亮，照同一套模板批量做号的是尹星河，技术底座在
  <code>yinsheng508-byte</code> 名下 15 个仓库；我们自己的线是 30,888 条选品库、
  225 场考试日历和四本手册。整站单一文件、AES-GCM 密文，口令对才出字。</p>
  <div class="pills">
    <span class="pill">2 扇门 · 19 条路由</span>
    <span class="pill">15 张统计图（内联 SVG）</span>
    <span class="pill">30,888 条选品库按需解密</span>
    <span class="pill">零 CDN · 离线可用</span>
  </div>
</section>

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
""" % (cards(A, "ac"), cards(B, "bc"), "".join(fo)))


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
  <p>整站是<b>一个 HTML 文件</b>：正文、图表、样式、30,888 条明细全部在密文里，
  源码看不到一个字的内容。浏览器端用原生 WebCrypto 解密——
  PBKDF2-SHA256（190,000 次迭代）派生密钥，AES-256-GCM 认证加密，密文经 gzip 压缩。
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
  <p class="note">数据版本 2026-12-20 19:01:37（站点自报），导出 2026-12-23；非实时、非官方。
  GMV 是「价格 × 已售」的粗估量级，只做结构判断，不做金额核算。</p>
</section>
""" % (k, charts_dash())


def page_goods():
    d1 = D.stats1
    return """
<section class="paper wide">
  <h1>选品库 · 30,888 条</h1>
  <p class="lede2">这一页的明细是<b>单独一段密文</b>：进页面才解密，首页不背这 3.3 MB。
  表里是前台全量导出的原始行，未清洗。</p>
  <div class="callout"><b>字段口径：</b>商品名 / 平台分类（K12、PPT、未归类）/
  店铺 / 价格（元）/ 已售（前台文本折算，万×10000）/ 店铺粉丝。
  销量精度：exact 30,616、approximate 237、missing 34（精确覆盖 99.12%%）。</div>
  %s
  <div id="gwrap"><div id="gstat" class="gstat">未解密</div>
    <div class="gtools">
      <input id="gq" type="search" placeholder="搜商品名 / 店铺名" autocomplete="off">
      <select id="gc"><option value="-1">全部分类</option><option value="0">K12</option>
        <option value="1">PPT</option><option value="2">未归类</option></select>
      <select id="gs"><option value="4">按已售降序</option><option value="3">按价格降序</option>
        <option value="5">按粉丝升序</option></select>
    </div>
    <div class="tw"><table class="gtable"><thead><tr><th style="width:46%%">商品名</th>
      <th>分类</th><th>店铺</th><th class="r">价格</th><th class="r">已售</th><th class="r">粉丝</th></tr></thead>
      <tbody id="gbody"></tbody></table></div>
    <div class="gpager"><button id="gprev">上一页</button><span id="ginfo"></span>
      <button id="gnext">下一页</button></div>
  </div>
</section>
""" % S.kpi_strip([
        (n(d1["商品数"]), "全量行数"),
        (n(d1["店铺数"]), "店铺数"),
        ("%.2f 元" % d1["价格"]["中位"], "价格中位"),
        (n(d1["已售"]["≥1000"]), "已售 ≥1,000 的行"),
    ])


def page_duibiao():
    return """
<section class="paper">
  <h1>对标库</h1>
  <p class="lede2">自家线的对标池：从 30,888 条里挑出「值得跟」的那几十件，
  逐件挂上判定结论（能不能卖、卡在哪、跟哪一格）。</p>
  @@CHART@@
  <h2>为什么现在是占位</h2>
  <p>对标池依赖两件事同时成立：判定手册的判据已经定稿（已完成，见 DOC-003），
  以及多维表格里建了对应的字段（账号、商品、类目、单价、已售、我方能不能做、卡点）。
  后者截至 2026-12-23 还是竞品字段表，没建对标字段。此处不画假数据。</p>
  <h2>建起来之后这一页会有什么</h2>
  <ul>
    <li>对标池件数 × 类目分布 × 单价带的四象限：跟哪一格最省力。</li>
    <li>与竞品同款的价格/销量对照（同款竞争 389 组、涉及 854 件，占虚拟商品 2.77%）。</li>
    <li>每件的判定结论回链 DOC-003 的具体条款号，可回原文。</li>
  </ul>
</section>
""".replace("@@CHART@@", chart_duibiao())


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
                    ("02_生产结构.md", "p02"), ("03_竞品情报作业.md", "p03")):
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
    ]
    rows = "".join('<tr><td><code>%s</code></td><td>%s</td><td class="r">%s</td></tr>'
                   % (esc(a), esc(b), esc(c)) for a, b, c in scripts)
    table = ('<h2>脚本清单</h2><div class="tw"><table class="md"><thead><tr><th>路径</th>'
             '<th>做什么</th><th class="r">入库</th></tr></thead><tbody>%s</tbody></table></div>'
             % rows)
    body = md_page("规范与脚本", "四份作业规范是这套系统的「法」：判定指标、正本规则、生产结构、"
                   "竞品情报作业口径。下面是可复算脚本清单——每一条都能自己跑一遍。", files)
    head, sep, tail = body.rpartition("</section>")
    return head + table + sep + tail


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
@media print{
  nav.drawer,header.top,.gtools,.gpager{display:none}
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
      +'<div class="brand">HolyMelody <i>·</i> RedNote Ops</div>'
      +'<div class="crumb" id="crumb"></div></header>'
      +'<nav class="drawer" id="drawer"></nav><div class="scrim" id="scrim"></div>'
      +'<main><div class="page" id="view"></div></main>';
    buildNav();
    window.addEventListener("hashchange",route);
    $("#bg").onclick=function(){document.body.classList.toggle("nav-open");};
    $("#scrim").onclick=function(){document.body.classList.remove("nav-open");};
    document.addEventListener("keydown",function(e){
      if(e.key==="Escape")document.body.classList.remove("nav-open");});
    route();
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

  function findPage(id){ return PL.pages[id] || PL.pages["home"]; }

  function route(){
    var id=(location.hash||"").replace(/^#\/?/,"") || "home";
    if(!PL.pages[id]) id="home";
    var p=findPage(id), v=$("#view");
    v.className="page"+(p.w?" wide":"");
    document.body.classList.remove("nav-open");
    Array.prototype.forEach.call(document.querySelectorAll("#drawer a"),function(a){
      a.classList.toggle("on",a.dataset.id===id);});
    $("#crumb").innerHTML=p.h? "<b>"+p.h+"</b>" : "";
    document.title=(p.h?p.h+" · ":"")+"HolyMelody · RedNote Ops";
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
      var kn=id.replace(/\//g,"-");
      if(kn==="b-goods") goods();
      if(kn==="b-term") term();
    }
    window.scrollTo({top:0,behavior:"auto"});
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
  var gB=null,gPage=0,gSeen=[],gPS=60;
  async function goods(){
    var stat=$("#gstat");
    if(!GDT){
      stat.textContent="正在解密选品库（30,888 行，单独密文）…";
      try{
        var txt=await open(key,DATA,IVD);
        GDT=JSON.parse(txt);
        stat.textContent="已解密："+GDT.rows.length.toLocaleString()+" 行 · "
          +GDT.shops.length.toLocaleString()+" 家店";
      }catch(e){
        stat.textContent="选品库解密失败："+e.message;
        return;
      }
    }
    if(!gB){
      $("#gq").oninput=function(){gPage=0;renderGoods();};
      $("#gc").onchange=function(){gPage=0;renderGoods();};
      $("#gs").onchange=function(){gPage=0;renderGoods();};
      $("#gprev").onclick=function(){if(gPage>0){gPage--;renderGoods();}};
      $("#gnext").onclick=function(){gPage++;renderGoods();};
    }
    gB=1; renderGoods();
  }
  function renderGoods(){
    var q=($("#gq").value||"").trim().toLowerCase();
    var c=parseInt($("#gc").value,10), so=parseInt($("#gs").value,10);
    var rows=GDT.rows, shops=GDT.shops;
    if(q||c>=0){
      var f=[];
      for(var i=0;i<rows.length;i++){
        var r=rows[i];
        if(c>=0 && r[1]!==c) continue;
        if(q && (r[0].toLowerCase().indexOf(q)<0 &&
                 (shops[r[2]]||"").toLowerCase().indexOf(q)<0)) continue;
        f.push(r);
      }
      gSeen=f;
    }else{ gSeen=rows; }
    var arr=gSeen;
    if(so===4) arr=arr.slice().sort(function(a,b){return (b[4]||0)-(a[4]||0);});
    if(so===3) arr=arr.slice().sort(function(a,b){return (b[3]||0)-(a[3]||0);});
    if(so===5) arr=arr.slice().sort(function(a,b){return (a[5]||0)-(b[5]||0);});
    var tot=arr.length, pn=Math.max(1,Math.ceil(tot/gPS));
    if(gPage>pn-1) gPage=pn-1;
    var st=gPage*gPS, h=[];
    for(var j=st;j<Math.min(st+gPS,tot);j++){
      var r=arr[j], cn=["K12","PPT","未归类"][r[1]]||"—";
      h.push('<tr><td>'+esc(r[0])+'</td><td>'+cn+'</td><td>'+esc(shops[r[2]]||"—")
        +'</td><td class="r">'+(r[3]==null?"—":r[3].toFixed(2))+'</td><td class="r">'
        +(r[4]||0).toLocaleString()+'</td><td class="r">'
        +(r[5]==null?"—":r[5].toLocaleString())+'</td></tr>');
    }
    $("#gbody").innerHTML=h.join("");
    $("#ginfo").textContent=(st+1)+"–"+Math.min(st+gPS,tot)+" / "+tot.toLocaleString()
      +" · 第 "+(gPage+1)+" / "+pn+" 页";
    $("#gprev").disabled=gPage<=0; $("#gnext").disabled=gPage>=pn-1;
    $("#gstat").textContent="共 "+tot.toLocaleString()+" 行"
      +(gSeen.length!==GDT.rows.length?"（已筛选）":"");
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
    <div class="gk">RESTRICTED · 2026-12-23</div>
    <h1>HolyMelody · RedNote Ops</h1>
    <p class="gd">竞品情报与自营作战台。整站单一密文，口令对才解得出字。</p>
    <form id="gform" autocomplete="off">
      <input id="gpw" type="password" placeholder="口令" spellcheck="false"
             autocomplete="current-password" aria-label="口令">
      <button id="gbtn" type="submit">进入</button>
    </form>
    <p id="gerr"></p>
    <p class="gfoot">AES-256-GCM · PBKDF2-SHA256 / 190,000 · 解密全在本地完成，不上传任何内容</p>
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
#gpw:focus{border-color:#4b6b62}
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
    pages = {}
    pages["home"] = {"k": "html", "h": "", "b": page_home()}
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
            ["b/dash", "作战台概览"], ["b/goods", "选品库 · 30,888 条"], ["b/duibiao", "对标库"],
            ["b/doc1", "DOC-001 运转手册"], ["b/doc2", "DOC-002 站点拆解"],
            ["b/doc3", "DOC-003 判定手册"], ["b/doc4", "DOC-004 决策手册 v2"],
            ["b/spec", "规范与脚本"],
            ["b/term", "术语手册"], ["b/cal", "选品日历 2027"]]},
        {"k": "C", "t": "tc", "cls": "gc", "title": "入口与说明", "items": [
            ["c/feishu", "飞书入口"], ["about", "关于本站"]]},
    ]
    # 路由键统一成 a/ov 形式（页面字典按 'a-ov' 存的）
    pages = {k.replace("-", "/", 1) if (k[:1] in "abc" and "-" in k) else k: v
             for k, v in pages.items()}

    payload = {"v": 1, "css": build_css(), "nav": nav, "pages": pages, "term": term}
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

    # 选品库单独密文
    shops = sorted({(r[2] or "—") for r in D.goods})
    si = {s: i for i, s in enumerate(shops)}
    rows = []
    for r in D.goods:
        try:
            p = round(float(r[3]), 2)
        except Exception:
            p = None
        try:
            s = int(float(r[4]))
        except Exception:
            s = 0
        try:
            f = int(float(r[5])) if r[5] not in (None, "") else None
        except Exception:
            f = None
        c = 0 if r[1] == "K12" else (1 if r[1] == "PPT" else 2)
        rows.append([r[0], c, si[r[2] or "—"], p, s, f])
    data = json.dumps({"shops": shops, "rows": rows}, ensure_ascii=False,
                      separators=(",", ":")).encode("utf-8")
    return raw, data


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
    tmp = tempfile.mkdtemp(prefix="rnops-")
    pj = os.path.join(tmp, "site.json")
    dj = os.path.join(tmp, "data.bin")
    with open(pj, "wb") as f:
        f.write(site_raw)
    with open(dj, "wb") as f:
        f.write(data_raw)
    js = r"""
const fs=require("fs"),crypto=require("crypto"),zlib=require("zlib");
const [,,pj,dj,pw,iterS]=process.argv;
const pw_=Buffer.from(pw,"utf8");
const salt=crypto.randomBytes(16);
const iter=parseInt(iterS,10);
function enc(buf,iv){
  const gz=zlib.gzipSync(buf,{level:9});
  const c=crypto.createCipheriv("aes-256-gcm",key,iv,{authTagLength:16});
  const ct=Buffer.concat([c.update(gz),c.final()]);
  return Buffer.concat([ct,c.getAuthTag()]).toString("base64");
}
const key=crypto.pbkdf2Sync(pw_,salt,iter,32,"sha256");
const ivs=crypto.randomBytes(12), ivd=crypto.randomBytes(12);
const site=enc(fs.readFileSync(pj),ivs);
const data=enc(fs.readFileSync(dj),ivd);
process.stdout.write(JSON.stringify({site,data,salt:salt.toString("base64"),
  ivs:ivs.toString("base64"),ivd:ivd.toString("base64"),iter}));
"""
    jf = os.path.join(tmp, "enc.js")
    with open(jf, "w", encoding="utf-8") as f:
        f.write(js)
    r = subprocess.run(["node", jf, pj, dj, pw, "190000"],
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError("node 加密失败：%s" % (r.stderr or "")[:800])
    return json.loads(r.stdout)


def assemble(pw, enc):
    html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow,noarchive,noimageindex">
<meta name="referrer" content="no-referrer">
<title>HolyMelody · RedNote Ops</title>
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

    # 本地核查件：不加密，直接可开（不入库）
    dbg = assemble("__PLAIN__", {
        "site": base64.b64encode(raw).decode(),
        "data": base64.b64encode(data).decode(),
        "salt": base64.b64encode(b"0" * 16).decode(),
        "ivs": base64.b64encode(b"0" * 12).decode(),
        "ivd": base64.b64encode(b"0" * 12).decode(),
        "iter": 190000}).replace(
        'id="gpw" type="password"', 'id="gpw" type="text"')
    p = os.path.join(OUT_DIR, "_build", "site.plain.html")
    with open(p, "w", encoding="utf-8") as f:
        f.write(dbg)

    enc = encrypt(pw, raw, data)
    out = assemble(pw, enc)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(out)

    print("密文单页 %.2f MB → %s" % (len(out.encode("utf-8")) / 1048576, a.out))
    print("统计图 %d 张：%s" % (CHART_COUNT["n"], " / ".join(CHART_COUNT["titles"])))
    print("竞品档案版本：%s（mtime %s）" % (os.path.basename(D.cmp_path), D.cmp_mtime))


if __name__ == "__main__":
    main()
