# -*- coding: utf-8 -*-
"""把三份成品档案合并为一份单页 HTML（总览 + 裴明亮 + QQ空间 + 尹星河）。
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

BARS = "".join(
    f'<div class="bar"><span class="bv">{yc[y]}</span>'
    f'<div class="bb" style="height:{max(6, round(yc[y]/ymax*120))}px"></div>'
    f'<span class="by">{y}</span></div>'
    for y in years[::-1])

OV = f"""
<section class="ov-hero">
  <div class="kicker">竞品档案 · 合并版 · 基线 2026-12-23</div>
  <h1>一个人，三条面：<em>销售面 / 矩阵面 / 十年个人史</em></h1>
  <p class="lede">这三份档案原本是三个独立产物，合起来才看得清整条生产线：
  台前卖课的是<b>裴明亮</b>（小红书「裴同学聊AI」），照同一套模板批量复制的是<b>尹星河</b>，
  而 QQ 空间里 1112 条说说，是他 2018 年高三到 2026 年破产负债的完整时间轴。
  技术底座不在两人手里——15 个 GitHub 仓库全部归属 <b>yinsheng508-byte</b>（尹胜）。</p>
  <div class="pills">
    <span class="pill">3 份成品合并为 1 页</span>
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
      <tr><td>技术底座</td><td>尹胜 · yinsheng508-byte</td><td>15 个仓，2025-09→2026-12 持续更新</td></tr>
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
    <h2>三份档案怎么用</h2>
    <table class="t t2">
      <tr><th>档案</th><th>解决什么问题</th></tr>
      <tr><td><a href="#pml">裴明亮人物档案</a></td><td>他是谁、怎么说话、怎么写选题、AI 工作流长什么样（十节，AI 章占 32%）</td></tr>
      <tr><td><a href="#qz">杰尼 QQ 空间</a></td><td>十年时间轴：升学、深圳、离职、创业、破产，可查具体某天的原话</td></tr>
      <tr><td><a href="#yxh">尹星河账号分析</a></td><td>模板怎么被复制、8 篇笔记与 8 支口播稿的逐条拆解</td></tr>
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
@media (max-width:820px){
  .grid2,.grid3{grid-template-columns:1fr}
  .ov-hero h1{font-size:22px}
  :root{--top-h:50px}
  .topmeta{display:none}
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
  function mountPml(){
    if (mounted.pml) return; mounted.pml = true;
    mountTpl('t-pml','f-pml');
  }
  function mountYxh(){
    if (mounted.yxh) return; mounted.yxh = true;
    mountTpl('t-yxh','f-yxh');
  }
  function mountTpl(tplId, frameId){
    const tpl = document.getElementById(tplId);
    const f = document.getElementById(frameId);
    if (!tpl || !f) return;
    const doc = '<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">' +
      '<meta name="viewport" content="width=device-width,initial-scale=1">' +
      '<style>html,body{margin:0;padding:0;overflow-x:hidden}</style></head><body>' +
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
    window.scrollTo({top:0, behavior:'instant' in window ? 'instant' : 'auto'});
  }
  function route(){
    const id = (location.hash || '#ov').slice(1);
    show(['ov','pml','qz','yxh'].indexOf(id) >= 0 ? id : 'ov');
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
<title>RedNote 竞品档案 · 裴同学矩阵 · 三档合并 2026-12-23</title>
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
  </nav>
  <div class="topmeta">基线 2026-12-23 · 3 份合并</div>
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
    <iframe class="frame" id="f-yxh" title="尹星河账号分析"></iframe>
  </section>
</main>

<template id="t-pml">__PML__</template>
<template id="t-yxh">__YXH__</template>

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
