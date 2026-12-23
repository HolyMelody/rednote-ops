# -*- coding: utf-8 -*-
"""把四份成品档案合并为一份单页 HTML（总览 + 裴明亮 + QQ空间 + 尹星河 + 选品站拆解）。
用法: python merge_build.py <输出目录> <img_rel_prefix>
  img_rel_prefix 默认 assets/img/
"""
import json, os, re, sys, shutil, io

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"D:\RedNoteOps"
QZ = os.path.join(ROOT, "40_成品", "QQ空间档案")
PML = os.path.join(ROOT, "40_成品", "人物档案", "裴明亮人物档案.html")
YXH = os.path.join(ROOT, "40_成品", "人物档案", "尹星河账号分析.html")
FEEDS = os.path.join(ROOT, "30_数据", "人物素材", "QQ空间", "feeds.json")
MANI = os.path.join(QZ, "assets", "img_manifest.json")
XZSRC = os.path.join(ROOT, "40_成品", "竞品档案", "_src", "选品站拆解报告.html")

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "40_成品", "竞品档案")
IMGREL = sys.argv[2] if len(sys.argv) > 2 else "assets/img/"

EMO = re.compile(r"\[em\]e?\d+\[/em\]")
rec = json.load(open(FEEDS, encoding="utf-8"))
mani = json.load(open(MANI, encoding="utf-8"))
ok = {it["name"] for it in mani["items"] if not it["status"].startswith("FAIL")}

posts = []
for r in rec:
    tid = r.get("tid") or ""
    text = EMO.sub("", (r.get("content_text") or "").replace("\r", " ")).strip()
    text = re.sub(r"[ \t]{2,}", " ", text)
    imgs = [f"{IMGREL}{tid[-10:]}_{i:02d}.jpg"
            for i in range(len(r.get("image_urls") or []))
            if f"{tid[-10:]}_{i:02d}.jpg" in ok]
    vids = [{"cover": v.get("cover_url") or "", "mp4": v.get("mp4_url") or "",
             "dur": v.get("duration_ms") or 0} for v in (r.get("video_urls") or [])]
    cmts = [c for c in (r.get("comment_texts") or []) if c and c.strip()]
    if not text and not imgs and not vids:
        continue
    posts.append({"t": r.get("created_time") or "", "y": (r.get("created_time") or "")[:4],
                  "tp": r.get("topic") or "其他", "fm": r.get("content_form") or "",
                  "tx": text, "im": imgs, "vd": vids,
                  "cn": max(int(r.get("comment_count") or 0), len(cmts)),
                  "fn": r.get("forward_count") or 0, "cm": cmts[:6]})

posts.sort(key=lambda p: p["t"], reverse=True)
years = sorted({p["y"] for p in posts}, reverse=True)
topics = sorted({p["tp"] for p in posts})
total_img = sum(len(p["im"]) for p in posts)

ESC = lambda s: (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                 .replace('"', "&quot;"))

def fmt_time(t):
    try:
        d, hm = t.split(" ")
        y, m, dd = d.split("-")
        return f"{int(m)}月{int(dd)}日 {hm}"
    except Exception:
        return t

def card_html(p, avatar):
    o = []
    o.append(f'<article class="post" data-y="{p["y"]}" data-tp="{ESC(p["tp"])}" '
             f'data-h="{p["y"]}" data-hay="{ESC((p["tx"] + " " + " ".join(p["cm"]) + " " + p["tp"]).lower())}">')
    o.append('<div class="hd"><img class="ava" src="' + avatar + '" alt="" loading="lazy">'
             '<div class="who-line"><div class="nm">杰尼</div><div class="tm">' + fmt_time(p["t"]))
    if p["fm"]:
        o.append('<span class="fm">' + ESC(p["fm"]) + '</span>')
    o.append('</div></div></div>')
    if p["tx"]:
        cls = "tx clamp" if len(p["tx"]) > 260 else "tx"
        o.append(f'<div class="{cls}">{ESC(p["tx"])}</div>')
        if len(p["tx"]) > 260:
            o.append('<span class="more">展开全文</span>')
    if p["im"]:
        n = min(len(p["im"]), 9)
        o.append('<div class="imgs n%d">' % (3 if n >= 3 else n))
        for src in p["im"][:9]:
            o.append(f'<img src="{src}" alt="" loading="lazy">')
        o.append('</div>')
    if p["vd"]:
        o.append('<div class="vids">')
        for v in p["vd"]:
            sec = round(int(float(v["dur"] or 0)) / 1000)
            label = f"▶ {sec//60}:{sec%60:02d}" if sec else "▶ 视频"
            href = f' href="{ESC(v["mp4"])}" target="_blank" rel="noopener"' if v["mp4"] else ""
            cover = f'<img src="{ESC(v["cover"])}" alt="" loading="lazy">' if v["cover"] else ""
            o.append(f'<a class="vid"{href}>{cover}<span>{label}</span></a>')
        o.append('</div>')
    if p["cm"]:
        o.append('<div class="cms">')
        for c in p["cm"]:
            t = c[:160] + "…" if len(c) > 160 else c
            o.append('<div class="cm"><b>评论</b><span class="dot">·</span>' + ESC(t) + '</div>')
        if p["cn"] > len(p["cm"]):
            o.append('<div class="cm" style="color:#9aa0a6">还有 %d 条评论未收录'
                     '（QQ 接口只回部分）</div>' % (p["cn"] - len(p["cm"])))
        o.append('</div>')
    o.append(f'<div class="ft"><span>评论 <em>{p["cn"] or 0}</em></span>'
             f'<span>转发 <em>{p["fn"] or 0}</em></span></div>')
    o.append('</article>')
    return "".join(o)

_feed = []
_last = None
for _p in posts:
    if _p["y"] != _last:
        _feed.append(f'<div class="yr" id="hy{_p["y"]}">{_p["y"]} 年</div>')
        _last = _p["y"]
    _feed.append(card_html(_p, "__AVATAR__"))
FEED_HTML = "".join(_feed)

# 年度分布
from collections import Counter
yc = Counter(p["y"] for p in posts)
ymax = max(yc.values()) if yc else 1

def pml_doc():
    return open(PML, encoding="utf-8").read()

def yxh_doc():
    return open(YXH, encoding="utf-8").read()

def xz_doc():
    """选品站拆解报告：取 <style> + body 内容，顺手把「八、没拿到」挪到最后一节。"""
    src = open(XZSRC, encoding="utf-8").read()
    styles = "".join(re.findall(r"<style[^>]*>.*?</style>", src, re.S))
    m = re.search(r"<body[^>]*>(.*)</body>", src, re.S)
    inner = m.group(1).strip()
    if inner.endswith("</div>"):
        inner = inner[:-6].rstrip()            # 去掉 .wrap 的收尾
    i8, i9 = inner.find("<h2>八、"), inner.find("<h2>九、")
    if -1 < i9 < i8:
        # 源文件里「九、能直接抄的 20 件」写在「八、没拿到」前面，读起来断线。
        # 位置不动，只把编号对调：抄 20 件 → 八，没拿到 → 九（缺口留最后）。
        inner = (inner.replace("九、按你现在", "八、按你现在", 1)
                      .replace("八、没拿到", "九、没拿到", 1))
    elif 0 <= i8 < i9:
        blk9 = inner[i9:].replace("九、按你现在", "八、按你现在", 1)
        blk8 = inner[i8:i9].replace("八、没拿到", "九、没拿到", 1)
        inner = inner[:i8] + blk9 + blk8
    return styles + "\n<style>" + XZ_FIX + "</style>\n" + inner + "\n</div>"

# 报告原本给桌面做，7 列表格在手机宽度会被 body{overflow-x:hidden} 切掉右手边，
# 这里只加一条：窄屏时让卡片自己横向滚，表格给最小宽度。
XZ_FIX = """
html,body{overflow-x:hidden}
@media (max-width:700px){
  .wrap{padding:16px 12px 44px}
  .card{padding:12px 12px;margin:12px 0}
  table{font-size:12.5px}
  th,td{padding:6px 5px}
  td.nm{max-width:none}
  h1{font-size:19px}
  h2{font-size:16px;margin:18px 0 8px}
  .kpi{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
  .kpi div{padding:10px}
  .kpi b{font-size:20px}
}
"""

# ---------------------------------------------------------------- 尹星河量化带
import csv
YXHDIR = os.path.join(ROOT, "30_数据", "人物素材", "账号人物", "尹星河")
PROFILE_LIKE_COLLECT = 22689   # 主页口径：获赞与收藏

def yxh_rows():
    rows = []
    with open(os.path.join(YXHDIR, "index.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rows.append({
                "id": r["note_id"], "d": r["发布日期"], "type": r["类型"],
                "t": r["标题"], "like": int(r["点赞"]), "col": int(r["收藏"]),
                "cm": int(r["评论"]), "fw": int(r["转发"]),
                "img": int(r["图片数"] or 0), "dur": int(r["视频时长(秒)"] or 0),
                "words": int(r["口播字数"] or 0), "crawled": int(r["评论抓取数"] or 0),
                "url": r["链接"]})
    rows.sort(key=lambda x: (x["d"], x["id"]))
    return rows

def yxh_band():
    rows = yxh_rows()
    vids = [x for x in rows if x["type"] == "视频"]
    dur = sum(x["dur"] for x in vids)
    words = sum(x["words"] for x in vids)
    like = sum(x["like"] for x in rows); col = sum(x["col"] for x in rows)
    cmt = sum(x["cm"] for x in rows); fw = sum(x["fw"] for x in rows)
    cov = round((like + col) / PROFILE_LIKE_COLLECT * 100)
    per_min = round(words / dur * 60) if dur else 0
    span = f"{rows[0]['d']} → {rows[-1]['d']}"
    from collections import Counter
    dupe = {t: n for t, n in Counter(x["t"] for x in rows).items() if n > 1}
    tr = ['<tr><th>日期</th><th>标题</th><th>类型</th><th>赞</th><th>藏</th>'
          '<th>评</th><th>转</th><th>时长</th><th>藏/赞</th></tr>']
    for x in rows:
        ratio = round(x["col"] / x["like"], 2) if x["like"] else 0
        t = x["t"] if len(x["t"]) <= 26 else x["t"][:25] + "…"
        mark = ' ★' if x["t"] in dupe else ''
        tr.append(
            f'<tr><td>{x["d"][5:]}</td><td class="tt">{ESC(t)}{mark}</td>'
            f'<td>{x["type"]}</td><td class="n">{x["like"]:,}</td><td class="n">{x["col"]:,}</td>'
            f'<td class="n">{x["cm"]}</td><td class="n">{x["fw"]}</td>'
            f'<td class="n">{str(x["dur"]) + "s" if x["dur"] else "—"}</td>'
            f'<td class="n">{ratio}</td></tr>')
    top = sorted(rows, key=lambda x: -x["like"])[:3]
    top_html = "".join(
        f'<li><b>{x["like"]:,} 赞 / {x["col"]:,} 藏 / {x["fw"]} 转</b>　{x["t"][:30]}</li>'
        for x in top)

    return f"""
<section class="card">
  <h2>先看数：公开 9 篇 / 10 条卡，8 支视频，6 分钟是标准长度</h2>
  <div class="grid4">
    <div class="kpi"><b>{len(rows)} 条卡</b><span>公开 9 篇（含 12-09 双发）· {span}</span></div>
    <div class="kpi"><b>{len(vids)} 视频 / {len(rows)-len(vids)} 图文</b><span>视频占八成，图文只是试水</span></div>
    <div class="kpi"><b>{round(dur/len(vids)/60,1)} 分钟</b><span>均长（最短 {min(x['dur'] for x in vids)}s，最长 {max(x['dur'] for x in vids)}s）</span></div>
    <div class="kpi"><b>{per_min} 字/分</b><span>口播语速（{words:,} 字 ÷ {dur:,} 秒）</span></div>
  </div>
  <p class="note">样本合计 赞 {like:,} / 藏 {col:,} / 评 {cmt} / 转 {fw:,}；收藏是点赞的
  <b>{round(col/like,2)} 倍</b>——不是娱乐内容，是「先存下来、回头照做」的工具内容。
  主页口径「获赞与收藏」{PROFILE_LIKE_COLLECT:,}，这 {len(rows)} 条卡合计 {like + col:,}，
  覆盖 <b>{cov}%</b>；差的约 {PROFILE_LIKE_COLLECT - like - col:,} 赞不是「没抓到的笔记」，
  是<b>已删 / 已隐藏笔记的累计赞藏</b>——小红书的「获赞与收藏」是累计值，笔记删了也不清零。</p>
  <p class="note fix"><b>修正（2026-12-23，登录态复核；含一次勘误）</b>：上一版这句写的是「他视频挺多、
  我们只分析到 10 篇，还有 1 万赞落在没抓到的笔记里」——<b>这是错的，作废</b>。
  带小红书登录态直接打开他主页实测：页面计数显示「笔记 · 9」（这是<b>收藏计数</b>），滚到底一共 10 张卡
  （含 2026-12-09 那对同标题双发），没有「加载更多」，也没有被折叠的笔记。
  <b>勘误（同日晚二次核）</b>：上一版据此写成「公开笔记共 9 篇」，那句也错了——9 是收藏数，不是笔记数。
  正确口径：<b>公开 10 篇 / 独立内容 9 条</b>（<code>6b1914d3</code> 与 <code>6b19209b</code> 为同一支视频重发）。
  本页这 10 条已经是<b>全覆盖</b>，缺的那部分赞藏只能来自他自己删掉或设为仅自己可见的笔记。</p>

</section>

<section class="card">
  <h2>逐篇账（★ = 同日同标题双发）</h2>
  <table class="t tx"><tbody>{''.join(tr)}</tbody></table>
  <p class="note">双发是最容易被漏掉的手艺：2026-12-09 同一天把同一条内容发了两遍，标题只差一个感叹号，
  结果 <b>132 赞 vs 1,195 赞</b>——二次投放不是浪费，是拿平台流量做 A/B。
  而 10-19 那两篇图文（AI 做 PPT）只有 20 / 12 赞，他的流量全部押在「别人的销量数字」这类视频上。</p>
</section>

<section class="grid2">
  <div class="card">
    <h2>三支最能打的视频</h2>
    <ul class="no">{top_html}</ul>
    <p class="note">共同点：第一句就是别人的成交数字（26 万单 / 28 万单 / 2.3 万单），
    主语不是「我教你」，是「别人已经赚到了」。先给结果，再拆过程。</p>
  </div>
  <div class="card">
    <h2>口播骨架（8 支一致）</h2>
    <ol class="no2">
      <li>开场 3 秒报数：「X 块钱卖了 N 万单」</li>
      <li>30 秒内交代这品是什么、卖给谁</li>
      <li>中段只拆三件事：封面怎么写、标题怎么起、评论怎么挂</li>
      <li>结尾一句「选品站我放这儿了」——所有视频都往同一个站导</li>
    </ol>
    <p class="note">6 分钟只讲一件事、不切话题；这是 10 篇做到 4,801 粉的结构性原因。</p>
  </div>
</section>
"""

# ---------------------------------------------------------------- 公开课纪要
LIVE_URL = "https://bs4ionu4kb.feishu.cn/minutes/obcn92q4839936jn46akk545"

# (时间戳, 章节标题, 一句话) —— 逐节正文可在妙记原页回读
LIVE_CH = [
    ("00:00:01", "AI 结合小红书的打法探索及团队业务介绍", "打法分两层：AI 做产品、AI 赋能运营；月均自营 GMV 约 20 万，累计服务千余名学员。"),
    ("00:04:15", "我们从大学资料到 AI 虚拟业务的创业经历", "大学复习资料公众号起步 → 实物电商 / 茶叶投流 / 虚拟资料，做出三种做品方式：老品升级、老需求新体验、散资料打包成体系。"),
    ("00:53:26", "虚拟产品分层及 AI 升级优化交付形式思路", "三层形态：9.9–29.9 元文档（最易被盗版）→ 可实时更新的知识库 → 工具网站；AI 只改交付形式与视觉，不动原有内容。"),
    ("00:55:10", "AI 生成资料包知识库产品实操方法讲解", "三类交付：腾讯艾玛知识库、飞书知识库（可实时更新）、单个 PDF（定价灵活）；AI 用在排版与重组，不让它凭空编陌生领域知识。"),
    ("01:22:56", "AI 全流程制作 PPT 的方法与落地实操", "两种 AI 做 PPT 方案与适用场景、转可编辑的低成本工具、全链路自动产出 PPT 及配套物料的 skill 搭建。"),
    ("01:47:02", "无代码用 AI 开发工具及虚拟产品玩法分享", "自研的扫码发布捷径、自动套版工具、AI 改写工作台；小红书是当下推虚拟产品最适配的平台。"),
    ("02:01:38", "运营核心流程及 AI 有效结合方法梳理", "闭环五步：选品 → 做笔记 → 冷启动 → 投流 → 复盘；「多上品大于多发笔记、发得早大于发得多」；AI 只提效，不保销量。"),
    ("02:04:16", "选赛道核心是找可竞争的软柿子对标", "不拍脑袋选赛道；先在大类里找已赚钱、可打赢的同行对标，学甚至复刻以提升确定性。"),
    ("02:07:45", "小红书虚拟产品 AI 辅助选品实操方法讲解", "虚拟品吃搜索流量，提前 15–30 天布局攒权重；选品看需求、竞争、入场时机三件。"),
    ("02:23:50", "搜索类品小红书笔记制作及 AI 自动化流程分享", "笔记三件：关键词可搜到、封面能点、内容能转化；喂爆款参考图给 AI 批量出图文，再经飞书多维表格对接多平台草稿箱。"),
    ("02:36:11", "讲解小红书开店及项目核心运营要点", "选项目四件：需求选品、产品搞定交付、内容引流、运营稳流；粉丝 / 注册时长 / 类目门槛都有对应办法。"),
    ("02:40:13", "电商起店完整流程及起步核心原则讲解", "起店八步：选赛道 → 建选品池测品 → AI 产出差异化品上架 → 发笔记 → 投流 → 留优弃劣循环；自然流也能起量。"),
    ("02:46:20", "AI 赋能小红书虚拟项目陪跑介绍", "成败里产品只占两三成，运营核心是投流、发笔记、铺长尾词；大多数人卡在信息差、工具、思路与心态。"),
    ("02:51:43", "AI 相关训练营及陪跑服务交付内容说明", "交付物：AI 原创产品制作 + AI 辅助运营 + 单店月余破万 GMV 打法 + 自研工具；一对一咨询、远程配环境；周期半年。"),
    ("02:55:03", "小红书相关课程介绍及常见问题答疑", "1980 训练营与 4580 陪跑两档的交付、时长、权限差异；新课三天后开；同步答实名、补单、IP 隔离、保证金。"),
    ("03:05:10", "账号双开导流及电子资源类目相关问题闲聊", "确认手机双开小红书可行；认为平台管不了导流网盘；电子资源类目被取消即失去资格。"),
    ("03:06:23", "说明陪跑学员情况及升级补差价规则", "（该节纪要正文为空，仅标题可回读）"),
    ("03:18:14", "AI 工具使用经验及相关付费陪跑项目说明", "workbody 内置大模型生图；工具优先级：Claude → 反重力 / Gemini；吐槽 CodeX；国产工具几乎不花钱。"),
    ("03:26:23", "探讨实体电商与虚拟电商的价值及定价逻辑", "反驳「实体理应比虚拟更高端更贵」；虚拟电商上限更高，理应卖更贵。"),
    ("03:28:13", "陪跑服务结束后仍可向我咨询问题", "官方规则只写半年，但只要不是代劳，事后仍可问——还在问说明还在做。"),
    ("03:29:15", "讲盗版课内容滞后及自身培训与店铺业务情况", "自家课程两年持续更新，市面盗版课都是两年前的；当前重心做店铺，培训继续做。"),
    ("03:31:22", "分享 K12 过往从业经验及 AI 赋能新机会", "K12 是优质赛道；新机会是用 AI 把旧资料做精致后二次售卖，头部店可到百万级。"),
    ("03:36:59", "虚拟资料业务放大路径及 K12 领域机会分析", "月销破万要先找卡点；复制同品开新店增幅极低，延伸品类不必开新店；私域联系方式塞进课件或网盘包。"),
    ("03:41:53", "讨论大学生期末相关业务与时事热点类项目问题", "期末资料太内卷且全年只卖一两个月；时事热点带新闻属性易违规，都不推荐。"),
    ("03:43:45", "课程相关安排及 AI 工具等业务内容说明", "19–20 号开 AI 原创虚拟产品训练营，含线下心法课；线下课附赠半年线上陪跑，高价意在控量；后续每月 8–9 场直播。"),
]

def live_doc():
    ch = "".join(
        f'<tr><td class="n">{t}</td><td class="lh">{ESC(a)}</td><td>{ESC(b)}</td></tr>'
        for t, a, b in LIVE_CH)
    return f"""
<section class="ov-hero" style="padding-top:22px">
  <div class="kicker">公开课纪要 · 飞书妙记 · 2026-11-16 · 03:49:46</div>
  <h1>3 小时 49 分公开课，<em>他把「卖虚拟资料」讲成了一条流水线</em></h1>
  <p class="lede">这场《AI 虚拟公开课》是流量风传媒的公开直播，飞书妙记上挂着完整智能纪要 + 章节纪要，
  <b>无需登录即可回读原文</b>：<a href="{LIVE_URL}" target="_blank" rel="noopener">分钟纪要 obcn92q48…545</a>。
  它一次补齐了此前只能靠外部转述的三件事：三块业务怎么分工、虚拟产品怎么分层交付、以及一份此前从未露面的中间价（1980）。</p>
  <div class="pills">
    <span class="pill">主办自述「流量风传媒」</span>
    <span class="pill">主讲 尹胜</span>
    <span class="pill">{len(LIVE_CH)} 条带时间戳分节，可逐节回读</span>
    <span class="pill">价目 1980 / 4580 / 9888（9980）</span>
  </div>
  <p class="note">主体对齐：妙记里自述的主体是「流量风传媒」，我方档案里的工商主体是「成都流量蜂」——
  同一套价目、同一批人（尹胜主讲、成都新都区、抖音/小红书矩阵店），<span class="tag j">判断</span>为同一团队的对外称呼差异，
  尚未取得工商层面的直证，不升格为事实。</p>
</section>

<section class="grid2">
  <div class="card">
    <h2>三块业务：钱从哪三个口进来</h2>
    <table class="t t2">
      <tr><th>业务</th><th>是什么</th></tr>
      <tr><td>AI 自营小红书店铺</td><td>自己开店卖虚拟品，月均自营 GMV 约 20 万（口径：主讲自述）</td></tr>
      <tr><td>虚拟陪跑 / 培训</td><td>训练营 + 一对一陪跑，累计服务千余名学员</td></tr>
      <tr><td>运营工具开发</td><td>扫码发布捷径、自动套版、AI 改写工作台，学员可直接用</td></tr>
    </table>
    <p class="note"><span class="tag f">事实</span>妙记智能纪要原文。
    这三块与我方总览页「销售面 / 矩阵面 / 技术底座」是同一件事的两种说法：台前卖课、底下开店、工具兜底。</p>
  </div>

  <div class="card">
    <h2>四类虚拟产品 × 四种交付</h2>
    <table class="t t2">
      <tr><th>品类</th><th>交付与门槛</th></tr>
      <tr><td>知识教程型</td><td>Word / PDF / PPT：知识库、课件、讲义、题库、复习资料包。门槛最低，靠网盘链接交付，最容易被盗版、最容易陷进低价战</td></tr>
      <tr><td>工具型</td><td>情绪向（桌面宠物、恋爱模拟器、趣味测试）+ 实用向（快捷指令、台账、打卡）。AI 已把技术门槛抹平</td></tr>
      <tr><td>素材能力型</td><td>PPT 模板、字体、提示词包、AI Agent——可反复复用</td></tr>
      <tr><td>服务型</td><td>定制、知识库代搭、督学、求职陪跑、训练营陪跑。客单价最高，信任门槛也最高</td></tr>
    </table>
    <p class="note"><span class="tag f">事实</span>四类产品、四种交付形式（文档 / 知识库 / 工具 / 服务）在纪要里是分开讲的，
    合并成一张表只为看清「同一批资料，换交付形式就换了价格带」。</p>
  </div>
</section>

<section class="card">
  <h2>价目阶梯：1980 是新露出来的一档，4580 没变</h2>
  <table class="t pr">
    <tr><th>档位</th><th>价格</th><th>周期与交付</th><th>来源与口径</th></tr>
    <tr><td>训练营</td><td class="n">1,980</td><td>直播课 + 大群答疑，服务接近 2 个月；工具可用 2–3 个月；覆盖 AI 做品 + 基础运营</td><td>公开课 02:55 / 03:18 <span class="tag f">事实</span><b>此前未见</b></td></tr>
    <tr><td>深度陪跑</td><td class="n">4,580</td><td>一对一答疑，半年；工具半年到一年；含全部运营内容 + 远程协助配 AI 工具</td><td>公开课 + 公众号旧报价 <span class="tag f">事实</span><b>同一档，未变</b></td></tr>
    <tr><td>线下课</td><td class="n">9,888</td><td>到公司现场学一周，手把手实操，含半年线上陪跑权益</td><td>智能纪要 <span class="tag f">事实</span><b>此前未见</b></td></tr>
    <tr><td>成都线下（一周）</td><td class="n">9,980</td><td>章节纪要里另报「成都线下手把手一周 9,980 元」，可解决 Cloud 风控问题</td><td>章节 03:26 <span class="tag f">事实</span></td></tr>
    <tr><td>官网自学年费</td><td class="n">3,880</td><td>年课，自学向；全课 3 小时 49 分<b>一次没提</b></td><td>官网 SERVICES <span class="tag f">事实</span>（2026-12-23 抓取）</td></tr>
    <tr><td>团队获客陪跑</td><td class="n">19,800</td><td>3 个月，团队向；同样全程未提</td><td>官网 <span class="tag f">事实</span>（2026-12-23 抓取）</td></tr>
  </table>
  <p class="note"><b>怎么读这张表</b>（旧报价 3880 / 4580 与新拿到的 1980 / 4580 / 9888 / 9980 对齐）：
  ①<b>4580 是唯一没动过的档</b>——公众号旧报价与公开课报价完全一致，说明它是主推引流价，也是价格锚；
  ②<b>1980 是新露出的入口档</b>，只给 2 个月、只给大群答疑，比官网自学年费 3,880 便宜近一半，但周期砍掉八成——
  这是把公域直播间的流量用最低门槛收进私域的手段，不是降价；③<b>3,880 / 19,800 全程没提</b>，
  仍在官网，属「不看直播也会自己找上门」的自学与团队咨询入口，公开课不碰，避免和 1,980 互相打架；
  ④<b>9,888 与 9,980 差 92 元</b>，一个说「含半年线上陪跑」、一个只说「成都线下手把手一周」，
  <span class="tag j">判断</span>为同一件线下交付的两种口径（含不含售后 / 控量档与常规档），纪要没有讲清，不硬合并。</p>
</section>

<section class="grid2">
  <div class="card">
    <h2>他亲口给的风控口径（原文可回读）</h2>
    <ul class="no">
      <li>「扫码官方接口发布笔记<b>不会被风控</b>」</li>
      <li>「<b>一卡一机一号是谣言</b>」——那是灰黑产对抗平台的说法，普通虚拟店不需要 IP 隔离</li>
      <li>「网盘导流没有风险」，平台既没网盘权限也不会人工核查；电子资源类目被取消即失去资格</li>
      <li>虚拟与实物<b>不要放同一个店</b>；补单要模拟真人搜索下单；非法出版物是红线</li>
      <li>封号与个人号 / 企业号无关，建议注册个人号</li>
    </ul>
    <p class="note"><span class="tag j">判断</span>「扫码官方接口发布」这条与我们在他 GitHub 仓里看到的
    feishu-xhs 字段捷径（飞书多维表格扫码即发）是同一套做法——他讲的风控口径，是他工具链的事实描述，不是空话。</p>
  </div>

  <div class="card">
    <h2>三句能直接拿走的运营硬话</h2>
    <ul class="no">
      <li><b>多上品 &gt; 多发笔记</b>；<b>发得早 &gt; 发得多</b>——宽度优先于频次</li>
      <li><b>笔记本质是搜索广告</b>：关键词覆盖、封面点击率、产品展示清晰，三件缺一不可</li>
      <li><b>投流只要能花得出去就一定赚钱</b>；自然流也能起量，投流只是拉开差距</li>
    </ul>
    <p class="note">前两句与尹星河 8 支视频的封面 / 口播公式完全同构（先给销量数字、只讲一件事），
    说明这是团队级的写法，不是个人手感。<span class="tag j">判断</span></p>
  </div>
</section>

<section class="card">
  <h2>章节纪要：{len(LIVE_CH)} 节，按讲述顺序（可逐节回读）</h2>
  <table class="t lv"><tbody>{ch}</tbody></table>
  <p class="note">时间戳为妙记原页章节起点，03:43:45 之后是收尾答疑；单节正文点标题所在页面即可展开。</p>
</section>

<section class="card">
  <h2>我们取什么、不取什么</h2>
  <div class="grid3">
    <div class="mini">
      <div class="tag f">取</div>
      <h3>交付形式升级</h3>
      <p>同一份资料，文档 → 知识库 → 工具，价格带就往上走一层。我们做 3.8–12.9 元的资料，也能靠「可更新」这一条脱离纯低价战。</p>
    </div>
    <div class="mini">
      <div class="tag f">取</div>
      <h3>品的宽度优先</h3>
      <p>「多上品大于多发笔记」直接对应我们的选品池：30,888 件里 18,936 件落在 3.8–12.9 元，宽度是现成的。</p>
    </div>
    <div class="mini">
      <div class="tag s">不取</div>
      <h3>陪跑、线下课、补单</h3>
      <p>训练营 / 陪跑 / 线下课是他的现金流不是我们的手艺；补单、双开导流、导流网盘那套不搬进我们的流程。</p>
    </div>
  </div>
</section>
"""

# ---------------------------------------------------------------- 技术底座
REPOS = json.load(open(os.path.join(ROOT, "40_成品", "竞品档案", "_src", "repos.json"),
                       encoding="utf-8"))

def gh_doc():
    rs = REPOS["repos"]
    order = ["选品", "生产", "发布", "底座"]
    byx = {k: [r for r in rs if r["group"] == k] for k in order}
    yn = sum(1 for r in rs if "yinxinhe" in r["author"])
    total_files = sum(r["files"] for r in rs)
    total_cm = sum(r["commits"] for r in rs)
    first = min(r["first"] for r in rs); last = max(r["last"] for r in rs)

    rows = []
    for k in order:
        for r in byx[k]:
            rows.append(
                f'<tr><td><code>{r["name"]}</code></td><td>{r["role"]}</td>'
                f'<td class="n">{r["files"]:,}</td><td class="n">{r["commits"]}</td>'
                f'<td>{r["first"][2:]}→{r["last"][2:]}</td></tr>')
    table = ('<table class="t gh"><tbody><tr><th>仓库</th><th>它是干什么的</th>'
             '<th>文件</th><th>提交</th><th>首末提交</th></tr>' + "".join(rows) + "</tbody></table>")

    label = {"选品": ("① 选品", "先知道什么好卖"),
             "生产": ("② 生产", "把资料变成可发布的成品"),
             "发布": ("③ 发布", "一键进飞书 / 矩阵工作台"),
             "底座": ("④ 底座", "规范与模板，让 AI 不失忆")}
    pipes = []
    for k in order:
        items = "".join(f'<li><code>{r["name"]}</code></li>' for r in byx[k])
        pipes.append(f'<div class="step"><div class="sh">{label[k][0]}</div>'
                     f'<div class="sd">{label[k][1]}</div><ul>{items}</ul></div>')

    return f"""
<section class="ov-hero" style="padding-top:22px">
  <div class="kicker">技术底座 · GitHub yinsheng508-byte · 全量 15 仓</div>
  <h1>他的流水线不在小红书里，<em>在这 15 个仓库里</em></h1>
  <p class="lede">这台「一个人的公司」真正的资产不是 4,801 粉，是这套从选品到发布的工具链：
  {total_files:,} 个文件、{total_cm} 次提交，{first} 起持续更新到 {last}。
  每个仓的 README 都是写给学员的——有 Mac / Windows 双端安装脚本、有「Code → Download ZIP 点这里」，
  说明这套东西本身就是课程交付物的一部分。</p>
  <div class="pills">
    <span class="pill">15 仓 · 4 条流水线</span>
    <span class="pill">提交作者名 yinxinhe</span>
    <span class="pill">邮箱 yinsheng508@gmail.com</span>
    <span class="pill">公开可 clone，无 licence</span>
  </div>
</section>

<section class="card">
  <h2>身份证据链：为什么说这账号是尹星河的</h2>
  <table class="t t3">
    <tr><th>证据</th><th>内容</th><th>强度</th></tr>
    <tr><td>提交作者名</td><td>{yn}/{len(rs)} 个仓的 commit 作者是 <code>yinxinhe</code>（尹星河拼音），邮箱 <code>yinsheng508@gmail.com</code></td><td><span class="tag f">事实</span>git log 可复现</td></tr>
    <tr><td>账号与邮箱</td><td>账号名 <code>yinsheng508-byte</code> 与邮箱同源；另 5 仓作者名写作 <code>yinsheng508-byte</code>，同一邮箱</td><td><span class="tag f">事实</span></td></tr>
    <tr><td>业务对得上</td><td>仓里做的是小红书选品采集、笔记生成、矩阵发布——正是他简介写的「小红书虚拟 3 年 · 团队 10 人」</td><td><span class="tag j">判断</span>行为一致</td></tr>
    <tr><td>与「尹胜」的关系</td><td>成都流量蜂股东里有「尹胜 30%」，与账号前缀 yinsheng 同音；但提交名是 yinxinhe，同一人两张皮还是两个人上下游，未取到直证</td><td><span class="tag s">推断</span>未升格</td></tr>
  </table>
  <p class="note">这条是对早期档案的修正：原先记「技术底座 = 尹胜」，现在有 commit 作者名这一级硬锚点，
  应改为「账号与主力提交 = 尹星河」；「尹胜」只保留在工商层面。</p>
</section>

<section class="card">
  <h2>四条流水线，一条不缺</h2>
  <div class="pipe">{''.join(pipes)}</div>
  <p class="note">他卖的不是「一个资料包」，是「资料包 → 笔记 → 发布 → 追踪」整条链路。
  学员买课能免费领源码，领到的就是这套流水线；课程只是把流水线讲一遍。</p>
</section>

<section class="card">
  <h2>15 个仓逐个看</h2>
  {table}
  <p class="note">文件数含依赖目录（如 feishu-xhs-field-shortcu 的 2 万文件），不代表手写规模；
  提交数与时间跨度更能说明维护强度：PPT 两仓合计 18 次提交、跨 4 个月。</p>
</section>

<section class="grid2">
  <div class="card">
    <h2>三个能搬过来的做法</h2>
    <ul class="no">
      <li><b>把 Skill 当产品交付</b>：一个能力一个仓、一份 README、一套双端安装脚本，
      学员照 README 就能跑——比卖教程轻，比卖软件稳。</li>
      <li><b>发布入口塞进飞书</b>：多维表格字段捷径 + 扫码即发，不会命令行的人也能产出。
      我们自己已经在用飞书多维表格，这条路是通的。</li>
      <li><b>AGENTS.md 唯一入口</b>：ai-project-template 那句「AI 每次启动都失忆」，
      正是我们 RedNoteOps 踩过、也用 MANIFEST/HANDOVER 解决过的同一问题。</li>
    </ul>
  </div>
  <div class="card">
    <h2>两条不碰</h2>
    <ul class="no">
      <li><b>不复制代码</b>：15 仓都无 licence，只有「公开可 clone」的事实；学结构、学 README 写法，
      不把别人的 py 文件搬进我们仓库。</li>
      <li><b>不做「工具 + 陪跑」捆绑</b>：他的现金流在陪跑，我们的边界仍是 3.8–12.9 元资料走量。</li>
    </ul>
    <p class="note">取证口径：全部来自公开仓库的 git 历史与 README，镜像在
    <code>30_数据/竞品仓库镜像</code>，仓清单见 <code>_src/repos.json</code>。</p>
  </div>
</section>
"""

BARS = "".join(
    f'<div class="bar"><span class="bv">{yc[y]}</span>'
    f'<div class="bb" style="height:{max(6, round(yc[y]/ymax*120))}px"></div>'
    f'<span class="by">{y}</span></div>'
    for y in years[::-1])

OV = f"""
<section class="ov-hero">
  <div class="kicker">竞品档案 · 合并版 · 基线 2026-12-23</div>
  <h1>一个人，三条面：<em>销售面 / 矩阵面 / 十年个人史</em></h1>
  <p class="lede">这几份档案原本是各自的独立产物，合起来才看得清整条生产线：
  台前卖课的是<b>裴明亮</b>（小红书「裴同学聊AI」），照同一套模板批量复制的是<b>尹星河</b>，
  而 QQ 空间里 1112 条说说，是他 2018 年高三到 2026 年破产负债的完整时间轴。
  技术底座不在台前——15 个 GitHub 仓库全在 <b>yinsheng508-byte</b> 名下，提交作者名 <b>yinxinhe</b>，也就是尹星河本人。
  最后补进来的一章是 2026-11-16 那场 <b>3 小时 49 分公开课</b>：他把这条流水线连着价目表讲了一遍
  （1,980 训练营 → 4,580 陪跑 → 9,888 线下 → 官网 19,800 团队档）。</p>
  <div class="pills">
    <span class="pill">4 份成品 + 3 章新写，合成 1 页</span>
    <span class="pill">1112 条说说 · {total_img} 张图</span>
    <span class="pill">30,888 商品 / 8,840 店铺</span>
    <span class="pill">证据三级：事实 / 判断 / 推断</span>
  </div>
</section>

<section class="grid2">
  <div class="card">
    <h2>结构：谁在台前，谁在底下</h2>
    <table class="t t3">
      <tr><th>角色</th><th>人 / 主体</th><th>占位</th></tr>
      <tr><td>台前销售面</td><td>裴明亮 · 小红书「裴同学聊AI」8,653 粉</td><td>出镜、卖课、陪跑</td></tr>
      <tr><td>矩阵复制面</td><td>尹星河 · 4,801 粉 / 赞藏 22,689</td><td>同模板批量做号</td></tr>
      <tr><td>技术底座</td><td>尹星河（提交名 yinxinhe）· yinsheng508-byte</td><td>15 个仓，2025-09→2026-12 持续更新</td></tr>
      <tr><td>持股与出资</td><td>成都流量蜂 91510100MAED2K3K2D</td><td>杨豪 51 / 尹胜 30 / 裴明亮 19</td></tr>
      <tr><td>资产厚度</td><td>注册资本 100 万，实缴 1.8005 万</td><td>2025 年报参保 0 人</td></tr>
    </table>
    <p class="note">读法：实缴 1.8 万、参保 0 人，说明这门生意不靠固定资产与雇员，
    靠<b>课程 + 陪跑 + 卖工具</b>变现。我们只取它的手艺，不取它的商业模式。</p>
  </div>

  <div class="card">
    <h2>QQ 空间年度分布（1112 条）</h2>
    <div class="bars">{BARS}</div>
    <p class="note">峰值在 2023（240 条）——深圳上班、转正背业绩那一年；
    2018 只有 5 条，是高三真实空白，不是没抓到。</p>
  </div>
</section>

<section class="card">
  <h2>三条能直接抄的手艺</h2>
  <div class="grid3">
    <div class="mini">
      <div class="tag f">事实</div>
      <h3>封面公式</h3>
      <p>「X 元的东西卖了 N 万单」+ No.01–07 连续编号。尹星河 8/8 篇一致，
      连分集编号都不换写法。换品类只要换两个数字。</p>
    </div>
    <div class="mini">
      <div class="tag f">事实</div>
      <h3>口播双锚点</h3>
      <p>开场 8/8 是「哈喽我是星河」；8/8 结尾索要免费选品网站；
      置顶评论 8/8 是「进群领🆓ai教程资料」——连「领」写成「伶」都一样。</p>
    </div>
    <div class="mini">
      <div class="tag j">判断</div>
      <h3>选品池在哪</h3>
      <p>站内 30,888 件里，标题命中教育/考证词 7,502 件；3.8–12.9 元 18,936 件占 61.3%，
      累计已售 1,219 万。我们的 887 经济学 / 考研资料正好落在这个池子。</p>
    </div>
  </div>
</section>

<section class="grid2">
  <div class="card">
    <h2>我们的边界（不碰的四件）</h2>
    <ul class="no">
      <li>不做训练营、不做陪跑——那是他的现金流，不是我们的手艺</li>
      <li>不复刻对外售卖的榜单站、不自建采集站上线</li>
      <li>不劝人建群，不把私域那套搬进自己的流程</li>
      <li>不做「打他」的动作：只学、只吃 3.8–12.9 元这一小口</li>
    </ul>
  </div>
  <div class="card">
    <h2>六章怎么用</h2>
    <table class="t t2">
      <tr><th>章节</th><th>解决什么问题</th></tr>
      <tr><td><a href="#pml">裴明亮人物档案</a></td><td>他是谁、怎么说话、怎么写选题、AI 工作流长什么样（十节，AI 章占 32%）</td></tr>
      <tr><td><a href="#qz">杰尼 QQ 空间</a></td><td>十年时间轴：升学、深圳、离职、创业、破产，可查具体某天的原话</td></tr>
      <tr><td><a href="#yxh">尹星河账号分析</a></td><td>公开 9 篇（10 条卡）全覆盖逐篇账、8 支视频 6 分钟口径、口播骨架、同日双发的 A/B</td></tr>
      <tr><td><a href="#live">AI 虚拟公开课纪要</a></td><td>3 小时 49 分公开课全文要点：三块业务、四类产品四种交付、价目阶梯 1980 / 4580 / 9888、他亲口给的风控口径</td></tr>
      <tr><td><a href="#gh">技术底座 15 仓</a></td><td>选品 → 生产 → 发布 → 底座四条流水线，逐个仓看，附身份证据链</td></tr>
      <tr><td><a href="#xz">选品站拆解</a></td><td>3 万件商品的价格带、类目、爆款、店铺结构，以及能直接抄的 20 件</td></tr>
    </table>
    <p class="note">色块含义：<span class="tag f">事实</span> 原文可回读 ·
    <span class="tag j">判断</span> 我方推断 · <span class="tag s">推断</span> 弱证据，未升格。</p>
  </div>
</section>
"""

CSS_SHELL = """
:root{
  --ink:#1a1c1f; --ink2:#454b53; --muted:#8b929b; --line:#e7e9ec; --bg:#f4f5f7;
  --card:#fff; --accent:#2f5d8a; --accent2:#0b6cbf; --top-h:56px;
}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{background:var(--bg);color:var(--ink);font:15px/1.75 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;-webkit-font-smoothing:antialiased;overflow-x:hidden}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.topbar{position:sticky;top:0;z-index:60;height:var(--top-h);background:rgba(255,255,255,.94);
  backdrop-filter:saturate(180%) blur(10px);border-bottom:1px solid var(--line);display:flex;align-items:center;gap:18px;padding:0 18px}
.brand{font-weight:700;font-size:15px;letter-spacing:.3px;white-space:nowrap}
.brand em{font-style:normal;color:var(--accent2)}
.tabs{display:flex;gap:4px;overflow-x:auto;scrollbar-width:none}
.tabs::-webkit-scrollbar{display:none}
.tabs a{padding:5px 12px;border-radius:8px;font-size:13.5px;color:var(--ink2);white-space:nowrap}
.tabs a:hover{background:#f0f2f5;text-decoration:none}
.tabs a.on{background:#eaf1f9;color:var(--accent2);font-weight:600}
.topmeta{margin-left:auto;font-size:11.5px;color:var(--muted);white-space:nowrap}
main{padding-bottom:70px}
.view{display:none}
.view.on{display:block}
.ov-hero{max-width:980px;margin:0 auto;padding:38px 18px 6px}
.kicker{font-size:12px;letter-spacing:1.2px;color:var(--muted);text-transform:uppercase}
.ov-hero h1{font-size:27px;line-height:1.4;margin:10px 0 12px;font-weight:700}
.ov-hero h1 em{font-style:normal;color:var(--accent)}
.lede{font-size:15px;color:var(--ink2);max-width:820px}
.pills{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}
.pill{font-size:12px;color:#54606d;background:#fff;border:1px solid var(--line);border-radius:14px;padding:3px 11px}
.grid2{max-width:980px;margin:14px auto;padding:0 18px;display:grid;grid-template-columns:1fr 1fr;gap:14px}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px 20px}
.card h2{font-size:16px;margin:0 0 12px;font-weight:700}
.card h3{font-size:14.5px;margin:6px 0 6px}
.card p{margin:8px 0 0}
.mini{background:#fafbfc;border:1px solid #eef0f3;border-radius:10px;padding:12px 13px}
.mini p{font-size:13.5px;color:var(--ink2);line-height:1.7}
table.t{width:100%;border-collapse:collapse;font-size:14px;table-layout:fixed}
table.t th{text-align:left;color:var(--muted);font-weight:500;font-size:12px;padding:6px 8px;border-bottom:1px solid var(--line)}
table.t td{padding:8px;border-bottom:1px solid #f1f3f5;vertical-align:top;color:var(--ink2);word-break:break-word}
table.t.t3 th:nth-child(1),table.t.t3 td:nth-child(1){width:19%}
table.t.t3 th:nth-child(2),table.t.t3 td:nth-child(2){width:46%}
table.t.t3 th:nth-child(3),table.t.t3 td:nth-child(3){width:35%}
table.t.t2 th:nth-child(1),table.t.t2 td:nth-child(1){width:38%}
table.t tr:last-child td{border-bottom:none}
.note{font-size:12.5px;color:var(--muted);margin-top:12px}
.note.fix{background:#fff8e8;border-left:3px solid #d99b32;border-radius:4px;padding:8px 11px;color:#6b5324;font-size:12.8px}
.note.fix b{color:#8a5c00}
.tag{display:inline-block;font-size:11px;padding:1px 6px;border-radius:4px;margin-right:4px;line-height:16px}
.tag.f{background:#eaf6ef;color:#1a7f4b}
.tag.j{background:#fdf3e3;color:#b26a00}
.tag.s{background:#f2ecfb;color:#6d3fb5}
ul.no{margin:0;padding-left:18px;font-size:13.5px;color:var(--ink2)}
ul.no li{margin:7px 0}
.bars{display:flex;align-items:flex-end;gap:7px;height:165px;padding-top:6px}
.bar{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:3px;min-width:0}
.bv{font-size:10.5px;color:var(--muted)}
.bb{width:100%;max-width:34px;background:linear-gradient(180deg,#7fb0dd,#2f5d8a);border-radius:3px 3px 0 0}
.by{font-size:10.5px;color:var(--muted)}
iframe.frame{width:100%;border:0;display:block;background:#fff}
/* 新增：量化带 / 技术底座 */
.grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:2px 0 4px}
.kpi{background:#fafbfc;border:1px solid #eef0f3;border-radius:10px;padding:11px 12px}
.kpi b{display:block;font-size:17px;line-height:1.3;color:#1a1c1f}
.kpi span{font-size:11.5px;color:var(--muted);display:block;margin-top:3px;line-height:1.5}
table.t.tx{font-size:12.5px}
table.t.tx th:nth-child(1),table.t.tx td:nth-child(1){width:52px}
table.t.tx th:nth-child(2),table.t.tx td:nth-child(2){width:auto}
table.t.tx th:nth-child(3),table.t.tx td:nth-child(3){width:46px}
table.t .n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
table.t .tt{color:#1a1c1f}
table.t.gh{font-size:12.5px}
table.t.gh th:nth-child(1),table.t.gh td:nth-child(1){width:208px}
table.t.gh th:nth-child(3),table.t.gh td:nth-child(3){width:56px}
table.t.gh th:nth-child(4),table.t.gh td:nth-child(4){width:46px}
table.t.gh th:nth-child(5),table.t.gh td:nth-child(5){width:96px}
table.t code,td code{font-size:11.5px;background:#f2f4f7;border-radius:4px;padding:1px 5px;word-break:break-all}
table.t.pr th:nth-child(1),table.t.pr td:nth-child(1){width:120px}
table.t.pr th:nth-child(2),table.t.pr td:nth-child(2){width:72px}
table.t.pr th:nth-child(4),table.t.pr td:nth-child(4){width:168px}
table.t.lv{font-size:12.5px}
table.t.lv th:nth-child(1),table.t.lv td:nth-child(1){width:64px}
table.t.lv th:nth-child(2),table.t.lv td:nth-child(2){width:38%}
table.t.lv .lh{color:#1a1c1f}
.pipe{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.step{background:#fafbfc;border:1px solid #eef0f3;border-radius:10px;padding:11px 12px}
.step .sh{font-weight:700;font-size:13.5px;color:var(--accent)}
.step .sd{font-size:11.5px;color:var(--muted);margin:2px 0 6px}
.step ul{margin:0;padding-left:15px;font-size:12px;color:var(--ink2)}
.step li{margin:3px 0;word-break:break-all}
ul.no2{margin:0;padding-left:20px;font-size:13.5px;color:var(--ink2)}
ul.no2 li{margin:6px 0}
@media (max-width:820px){
  .grid2,.grid3,.grid4,.pipe{grid-template-columns:1fr}
  .grid4{grid-template-columns:repeat(2,1fr)}
  .ov-hero h1{font-size:22px}
  :root{--top-h:50px}
  .topmeta{display:none}
}
@media (max-width:700px){
  /* 宽表在手机上改成竖排卡片，避免挤成一列字 */
  table.t.tx th:nth-child(6),table.t.tx td:nth-child(6),
  table.t.tx th:nth-child(7),table.t.tx td:nth-child(7),
  table.t.tx th:nth-child(8),table.t.tx td:nth-child(8){display:none}
  table.t.tx{font-size:12px}
  table.t.tx th:nth-child(1),table.t.tx td:nth-child(1){width:58px;white-space:nowrap;font-size:11.5px}
  table.t.tx th:nth-child(3),table.t.tx td:nth-child(3){width:40px}
  table.t.t3 tr:first-child,table.t.gh tr:first-child{display:none}
  table.t.t3 tr,table.t.gh tr{display:block;padding:9px 0;border-bottom:1px solid #f1f3f5}
  table.t.t3 td,table.t.gh td{display:block;width:auto!important;padding:1px 6px;border:0}
  table.t.t3 td:first-child,table.t.gh td:first-child{font-weight:600;color:var(--ink);font-size:13px}
  table.t.gh td:nth-child(3),table.t.gh td:nth-child(4),table.t.gh td:nth-child(5){
    display:inline-block;width:auto!important;font-size:11.5px;color:var(--muted);padding-right:8px}
  table.t.gh td:nth-child(3):before{content:"文件 "}
  table.t.gh td:nth-child(4):before{content:"· 提交 "}
  table.t.gh td:nth-child(5):before{content:"· "}
  /* 公开课：章节表 / 价目表同样竖排，价目第一眼先看钱 */
  table.t.lv tr:first-child,table.t.pr tr:first-child{display:none}
  table.t.lv tr,table.t.pr tr{display:block;padding:9px 0;border-bottom:1px solid #f1f3f5}
  table.t.lv td,table.t.pr td{display:block;width:auto!important;padding:1px 6px;border:0}
  table.t.lv td:nth-child(1),table.t.pr td:nth-child(1){font-size:11.5px;color:var(--accent2);font-weight:600}
  table.t.lv td:nth-child(2){font-weight:600;color:var(--ink);font-size:13px}
  table.t.lv td:nth-child(3),table.t.pr td:nth-child(3),table.t.pr td:nth-child(4){font-size:12.5px;color:var(--ink2)}
  table.t.pr td:nth-child(2){display:inline-block;width:auto!important;text-align:left;font-size:16px;font-weight:700;color:var(--ink)}
  table.t.pr td:nth-child(2):before{content:"¥ "}
}
"""

CSS_QZ = """
#s-qz{background:#edeef0}
#s-qz *{box-sizing:border-box}
#s-qz .qz-nav{position:sticky;top:var(--top-h);z-index:30;background:linear-gradient(180deg,#0b6cbf,#0a63ad);
  color:#fff;padding:9px 16px;display:flex;align-items:baseline;gap:10px;box-shadow:0 1px 6px rgba(0,0,0,.12)}
#s-qz .qz-nav .logo{font-size:16px;font-weight:700;letter-spacing:.5px}
#s-qz .qz-nav .who{font-size:12.5px;opacity:.9}
#s-qz .qz-nav .spacer{flex:1}
#s-qz .qz-nav .meta{font-size:11.5px;opacity:.85}
#s-qz .filters{position:sticky;top:calc(var(--top-h) + 38px);z-index:29;background:#fff;border-bottom:1px solid #e6e8eb;
  padding:8px 14px 9px;display:flex;flex-wrap:wrap;gap:7px;align-items:center}
#s-qz .chip{border:1px solid #dfe3e8;background:#fff;color:#5a6470;border-radius:14px;padding:2px 11px;font-size:12.5px;cursor:pointer;line-height:19px}
#s-qz .chip:hover{border-color:#b9c6d6}
#s-qz .chip.on{background:#0b6cbf;border-color:#0b6cbf;color:#fff}
#s-qz .filters select,#s-qz .filters input{font:12.5px/1.6 inherit;color:#4a4a4a;border:1px solid #dfe3e8;border-radius:14px;padding:3px 10px;background:#fff;outline:none}
#s-qz .filters input{width:150px}
#s-qz .filters input:focus{border-color:#0b6cbf}
#s-qz .count{margin-left:auto;font-size:12px;color:#9aa0a6}
#s-qz .feed{max-width:640px;margin:0 auto;padding:10px 0 60px;font-size:15px;line-height:1.72;color:#222}
#s-qz .yr{margin:14px 12px 8px;font-size:13px;color:#7b848f;font-weight:600;display:flex;align-items:center;gap:8px}
#s-qz .yr:after{content:"";flex:1;height:1px;background:#e6e8eb}
#s-qz .post{background:#fff;border-top:1px solid #e6e8eb;padding:14px 16px 12px}
#s-qz .post:last-child{border-bottom:1px solid #e6e8eb}
#s-qz .hd{display:flex;gap:10px;align-items:flex-start}
#s-qz .ava{width:42px;height:42px;border-radius:50%;flex:none;object-fit:cover;background:#dfe6ee}
#s-qz .ava-fb{width:42px;height:42px;border-radius:50%;flex:none;background:#0b6cbf;color:#fff;font-size:17px;display:flex;align-items:center;justify-content:center}
#s-qz .who-line{flex:1;min-width:0}
#s-qz .nm{color:#576b95;font-weight:600;font-size:14.5px}
#s-qz .tm{color:#9aa0a6;font-size:12px;margin-top:1px}
#s-qz .fm{font-size:11px;color:#8a94a0;border:1px solid #e3e7ec;border-radius:3px;padding:0 5px;margin-left:6px;vertical-align:1px}
#s-qz .tx{margin:9px 0 0;color:#222;white-space:pre-wrap;word-break:break-word;font-size:15px;line-height:1.75}
#s-qz .tx.clamp{display:-webkit-box;-webkit-line-clamp:8;-webkit-box-orient:vertical;overflow:hidden}
#s-qz .more{display:inline-block;margin-top:4px;font-size:12.5px;color:#576b95;cursor:pointer}
#s-qz .imgs{margin-top:9px;display:grid;gap:4px}
#s-qz .imgs.n1{grid-template-columns:minmax(0,320px)}
#s-qz .imgs.n2{grid-template-columns:repeat(2,minmax(0,1fr));max-width:420px}
#s-qz .imgs.n3{grid-template-columns:repeat(3,minmax(0,1fr))}
#s-qz .imgs.n4{grid-template-columns:repeat(2,minmax(0,1fr));max-width:420px}
#s-qz .imgs img{width:100%;aspect-ratio:1/1;object-fit:cover;border-radius:3px;cursor:zoom-in;background:#eef1f4;display:block}
#s-qz .imgs.n1 img{aspect-ratio:auto;max-height:400px;object-fit:contain;background:#f2f4f6}
#s-qz .vids{margin-top:9px;display:flex;flex-wrap:wrap;gap:6px}
#s-qz .vid{position:relative;width:170px;aspect-ratio:16/10;border-radius:4px;overflow:hidden;background:#111;color:#fff;font-size:12px;display:flex;align-items:center;justify-content:center;text-decoration:none}
#s-qz .vid img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.75}
#s-qz .vid span{position:relative;z-index:1;background:rgba(0,0,0,.45);border-radius:12px;padding:1px 8px}
#s-qz .cms{margin-top:10px;background:#f6f7f9;border-radius:4px;padding:8px 10px}
#s-qz .cm{font-size:13px;color:#4a4a4a;line-height:1.6;padding:2px 0;word-break:break-word}
#s-qz .cm b{color:#576b95;font-weight:500}
#s-qz .cm .dot{color:#c9ced6;margin:0 5px}
#s-qz .ft{margin-top:10px;padding-top:8px;border-top:1px solid #f0f1f3;display:flex;justify-content:flex-end;gap:14px;color:#9aa0a6;font-size:12px}
#s-qz .ft em{font-style:normal;color:#7b848f}
#qz-lb{position:fixed;inset:0;z-index:200;background:rgba(0,0,0,.9);display:none;align-items:center;justify-content:center;padding:20px}
#qz-lb.on{display:flex}
#qz-lb img{max-width:100%;max-height:100%;object-fit:contain;border-radius:2px}
#qz-lb .hint{position:absolute;bottom:16px;color:#bbb;font-size:12px}
#s-qz .empty{padding:40px 16px;text-align:center;color:#9aa0a6;font-size:13px}
@media (max-width:520px){
  #s-qz .filters input{width:110px}
  #s-qz .qz-nav .meta{display:none}
}
"""

JS_QZ = """
(function(){
  const feed = document.getElementById('qz-feed');
  const countEl = document.getElementById('qz-count');
  const yearsBox = document.getElementById('qz-years');
  const topicSel = document.getElementById('qz-topic');
  const cards = Array.prototype.slice.call(feed.querySelectorAll('.post'));
  const heads = Array.prototype.slice.call(feed.querySelectorAll('.yr'));
  const PAGE = 80;
  let state = {year:'all', topic:'all', q:'', limit:PAGE};

  const years = [], topics = [];
  cards.forEach(function(c){
    if (years.indexOf(c.dataset.y) < 0) years.push(c.dataset.y);
    if (topics.indexOf(c.dataset.tp) < 0) topics.push(c.dataset.tp);
  });
  years.forEach(function(y){
    const b = document.createElement('button');
    b.className='chip'; b.dataset.y=y; b.textContent=y; yearsBox.appendChild(b);
  });
  topics.forEach(function(t){
    const o = document.createElement('option'); o.value=t; o.textContent=t; topicSel.appendChild(o);
  });

  function match(c){
    if (state.year !== 'all' && c.dataset.y !== state.year) return false;
    if (state.topic !== 'all' && c.dataset.tp !== state.topic) return false;
    if (state.q && c.dataset.hay.indexOf(state.q.toLowerCase()) < 0) return false;
    return true;
  }
  let lastMatched = 0;
  function apply(){
    let matched = 0, shown = 0;
    const visYear = {};
    cards.forEach(function(c){ c.style.display = 'none'; });
    heads.forEach(function(h){ h.style.display = 'none'; });
    cards.forEach(function(c){
      if (!match(c)) return;
      matched++;
      if (shown < state.limit){ shown++; c.style.display = ''; visYear[c.dataset.y] = 1; }
    });
    lastMatched = matched;
    heads.forEach(function(h){
      if (visYear[h.id.slice(2)]) h.style.display = '';
    });
    countEl.textContent = '筛出 ' + matched + ' / ' + cards.length + ' 条';
    if (!matched) feed.innerHTML = '<div class="empty">没有符合条件的说说</div>';
  }

  yearsBox.addEventListener('click', function(e){
    const b = e.target.closest('.chip[data-y]');
    if (!b) return;
    yearsBox.querySelectorAll('.chip').forEach(function(x){ x.classList.remove('on'); });
    b.classList.add('on');
    state.year = b.dataset.y; state.limit = PAGE; apply();
  });
  topicSel.onchange = function(){ state.topic = topicSel.value; state.limit = PAGE; apply(); };
  let tmr;
  document.getElementById('qz-q').oninput = function(e){
    clearTimeout(tmr);
    tmr = setTimeout(function(){ state.q = e.target.value.trim(); state.limit = PAGE; apply(); }, 180);
  };

  const lb = document.getElementById('qz-lb');
  function openLb(src){
    let im = lb.querySelector('img');
    if (!im){ im = document.createElement('img'); lb.insertBefore(im, lb.firstChild); }
    im.src = src; lb.classList.add('on');
  }
  function closeLb(){
    lb.classList.remove('on');
    const im = lb.querySelector('img');
    if (im) im.remove();
  }
  feed.addEventListener('click', function(e){
    const more = e.target.closest('.more');
    if (more){
      const tx = more.previousElementSibling;
      if (tx && tx.classList.contains('tx')){
        tx.classList.toggle('clamp');
        more.textContent = tx.classList.contains('clamp') ? '展开全文' : '收起';
      }
      return;
    }
    if (e.target.tagName === 'IMG' && e.target.closest('.imgs')){ openLb(e.target.src); }
  });
  lb.onclick = closeLb;
  document.addEventListener('keydown', function(e){ if (e.key === 'Escape') closeLb(); });

  let ticking = false;
  window.addEventListener('scroll', function(){
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function(){
      ticking = false;
      if (state.limit >= lastMatched) return;
      if (window.scrollY + window.innerHeight >= document.body.scrollHeight - 900){
        state.limit += PAGE; apply();
      }
    });
  }, {passive:true});

  apply();
})();
"""

JS_SHELL = """
(function(){
  const tabs = Array.prototype.slice.call(document.querySelectorAll('.tabs a'));
  const views = Array.prototype.slice.call(document.querySelectorAll('.view'));
  const mounted = {};
  // 被 iframe 吃进来的两份报告是按桌面排版的，自己那套 CSS 里没有窄屏分支：
  // 480 宽时 9 列的表会被 overflow-x:hidden 直接切掉右手边。这里统一注入一条，
  // 让宽表在自己的滚动容器里横向滚（数据能拿到），图片不撑破。
  const NARROW = '@media (max-width:700px){' +
    'table{display:block;max-width:100%!important;overflow-x:auto;-webkit-overflow-scrolling:touch}' +
    'img,video{max-width:100%!important;height:auto!important}' +
    'pre{overflow-x:auto}code{word-break:break-word}' +
    '.wrap,.container{max-width:100%!important}}';
  function mountPml(){
    if (mounted.pml) return; mounted.pml = true;
    mountTpl('t-pml','f-pml', NARROW);
  }
  function mountYxh(){
    if (mounted.yxh) return; mounted.yxh = true;
    mountTpl('t-yxh','f-yxh', NARROW);
  }
  function mountXz(){
    if (mounted.xz) return; mounted.xz = true;
    mountTpl('t-xz','f-xz');
  }
  function mountTpl(tplId, frameId, fix){
    const tpl = document.getElementById(tplId);
    const f = document.getElementById(frameId);
    if (!tpl || !f) return;
    const doc = '<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">' +
      '<meta name="viewport" content="width=device-width,initial-scale=1">' +
      '<style>html,body{margin:0;padding:0;overflow-x:hidden}' + (fix || '') + '</style></head><body>' +
      tpl.innerHTML + '</body></html>';
    f.srcdoc = doc;
    f.addEventListener('load', function(){
      const fit = function(){
        try {
          const d = f.contentDocument;
          if (!d || !d.body) return;
          const h = Math.max(d.body.scrollHeight, d.documentElement.scrollHeight);
          if (h > 50) f.style.height = (h + 6) + 'px';
        } catch(e){}
      };
      fit(); setTimeout(fit, 260); setTimeout(fit, 900); setTimeout(fit, 2400);
      try { new ResizeObserver(fit).observe(f.contentDocument.body); } catch(e){}
    });
  }
  function show(id){
    views.forEach(function(v){ v.classList.toggle('on', v.id === 'v-' + id); });
    tabs.forEach(function(a){ a.classList.toggle('on', a.dataset.t === id); });
    if (id === 'pml') mountPml();
    if (id === 'yxh') mountYxh();
    if (id === 'xz') mountXz();
    window.scrollTo({top:0, behavior:'instant' in window ? 'instant' : 'auto'});
  }
  function route(){
    const id = (location.hash || '#ov').slice(1);
    show(['ov','pml','qz','yxh','live','gh','xz'].indexOf(id) >= 0 ? id : 'ov');
  }
  tabs.forEach(function(a){ a.onclick = function(e){ e.preventDefault(); location.hash = a.dataset.t; }; });
  window.addEventListener('hashchange', route);
  route();
})();
"""

HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>RedNote 竞品档案 · 裴同学矩阵 · 六档合并 2026-12-23</title>
<style>__CSS_SHELL__</style>
<style>__CSS_QZ__</style>
</head>
<body>

<header class="topbar">
  <div class="brand">RedNote <em>竞品档案</em></div>
  <nav class="tabs">
    <a href="#ov" data-t="ov" class="on"><span>总览</span></a>
    <a href="#pml" data-t="pml"><span>裴明亮人物档案</span></a>
    <a href="#qz" data-t="qz"><span>杰尼 QQ 空间</span></a>
    <a href="#yxh" data-t="yxh"><span>尹星河账号分析</span></a>
    <a href="#live" data-t="live"><span>公开课纪要</span></a>
    <a href="#gh" data-t="gh"><span>技术底座 15 仓</span></a>
    <a href="#xz" data-t="xz"><span>选品站拆解</span></a>
  </nav>
  <div class="topmeta">基线 2026-12-23 · 4 份成品 + 3 章新写</div>
</header>

<main>
  <section id="v-ov" class="view on">__OV__</section>

  <section id="v-pml" class="view">
    <iframe class="frame" id="f-pml" title="裴明亮人物档案"></iframe>
  </section>

  <section id="v-qz" class="view">
    <div id="s-qz">
      <div class="qz-nav">
        <span class="logo">QQ空间</span>
        <span class="who">杰尼 · 1755098604</span>
        <span class="spacer"></span>
        <span class="meta">__SPAN__ · 说说 __NPOSTS__ 条 · 图 __NIMG__ 张</span>
      </div>
      <div class="filters">
        <span id="qz-years"><button class="chip on" data-y="all">全部</button></span>
        <select id="qz-topic"><option value="all">全部主题</option></select>
        <input id="qz-q" type="search" placeholder="搜正文 / 评论">
        <span class="count" id="qz-count"></span>
      </div>
      <div class="feed" id="qz-feed">__FEED__</div>
    </div>
    <div id="qz-lb"><div class="hint">点击任意处或按 Esc 关闭</div></div>
  </section>

  <section id="v-yxh" class="view">
    __YXHB__
    <iframe class="frame" id="f-yxh" title="尹星河账号分析"></iframe>
  </section>

  <section id="v-live" class="view">__LIVE__</section>

  <section id="v-gh" class="view">__GH__</section>

  <section id="v-xz" class="view">
    <iframe class="frame" id="f-xz" title="流量蜂选品站拆解"></iframe>
  </section>
</main>

<template id="t-pml">__PML__</template>
<template id="t-yxh">__YXH__</template>
<template id="t-xz">__XZ__</template>

<script>__JS_SHELL__</script>
<script>__JS_QZ__</script>
</body>
</html>
"""

out_html = (HTML
            .replace("__CSS_SHELL__", CSS_SHELL)
            .replace("__CSS_QZ__", CSS_QZ)
            .replace("__OV__", OV)
            .replace("__SPAN__", f"{posts[-1]['t'][:10]} 至 {posts[0]['t'][:10]}")
            .replace("__NPOSTS__", str(len(posts)))
            .replace("__NIMG__", str(total_img))
            .replace("__PML__", pml_doc())
            .replace("__YXH__", yxh_doc())
            .replace("__XZ__", xz_doc())
            .replace("__YXHB__", yxh_band())
            .replace("__LIVE__", live_doc())
            .replace("__GH__", gh_doc())
            .replace("__JS_SHELL__", JS_SHELL)
            .replace("__FEED__", FEED_HTML.replace("__AVATAR__", IMGREL.replace("img/", "") + "avatar.jpg"))
            .replace("__JS_QZ__", JS_QZ))

os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.join(OUT, "assets", "img"), exist_ok=True)
path = os.path.join(OUT, "竞品档案.html")
open(path, "w", encoding="utf-8").write(out_html)

# 复制小资源
src_assets = os.path.join(ROOT, "40_成品", "人物档案", "assets")
for f in os.listdir(src_assets):
    shutil.copy2(os.path.join(src_assets, f), os.path.join(OUT, "assets", f))
shutil.copy2(os.path.join(QZ, "assets", "avatar.jpg"), os.path.join(OUT, "assets", "avatar.jpg"))

print("posts", len(posts), "imgs", total_img, "html_kb", round(len(out_html) / 1024),
      "->", path)



