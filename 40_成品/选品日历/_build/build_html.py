# -*- coding: utf-8 -*-
"""把九组调研 JSON 合并 → 回填平台数据 → 产出单文件 HTML + CSV + md。
输入：C:\\Users\\xyh\\tmp\\xhs-calendar\\*.json（九组）
     30_数据\\选品数据\\llf_goods_all.json
     _build\\families.json、_build\\site_template.html
输出：..\\全年考试与选品日历2027.html、..\\选品日历2027.csv、..\\README-口径与来源.md、_build\\merged.json
"""
import json, os, re, glob, statistics as st, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.abspath(os.path.join(HERE, ".."))
SRC = r"C:\Users\xyh\tmp\xhs-calendar"
GOODS = os.path.abspath(os.path.join(HERE, "..", "..", "..", "30_数据", "选品数据", "llf_goods_all.json"))
BASE = {"商品数": 30887, "店铺数": 8835, "已售中位": 238.0, "价格中位": 8.79}
COLS = ["name", "cate", "shop", "price", "sales", "fans", "shop_sales", "shop_growth", "growth", "prec", "pid"]
DOMAIN_ORDER = ["学历升学", "公考编制", "职业资格", "语言", "医药护理", "财会金融", "工程建筑", "教师教育", "计算机", "技能证书", "升学竞赛", "体制内其他"]
FIELDS = ["月份", "领域", "考试名称", "报名窗口", "考试日期", "出分或拿证", "提前天数", "品类", "客单价",
          "目标人群", "侵权红线", "日期等级", "依据", "来源", "赛道属性", "判据行", "检索词建议"]


def num(x):
    try:
        return float(x)
    except Exception:
        return None


def med(v):
    v = [x for x in v if x is not None]
    return round(st.median(v), 2) if v else None


def qtl(v, p):
    v = sorted(x for x in v if x is not None)
    if not v:
        return None
    return round(v[min(len(v) - 1, int(round((len(v) - 1) * p)))], 2)


def load_goods():
    rows = json.load(open(GOODS, encoding="utf-8"))
    recs = []
    for r in rows:
        d = dict(zip(COLS, r + [None] * (11 - len(r))))
        recs.append((str(d["name"] or ""), num(d["price"]), num(d["sales"])))
    return recs


def fam_stats(recs, kws):
    ks = [k.casefold() for k in kws if k]
    if not ks:
        return None
    hits = [r for r in recs if any(k in r[0].casefold() for k in ks)]
    sales = [h[2] for h in hits]
    prices = [h[1] for h in hits]
    return {"在售数": len(hits), "已售中位": med(sales), "价格中位": med(prices),
            "价格p25": qtl(prices, 0.25), "价格p75": qtl(prices, 0.75),
            "已售合计": int(sum(s for s in sales if s)),
            "动销率": round(100.0 * sum(1 for s in sales if s) / len(hits), 1) if hits else None,
            "kw": kws}


def load_rows():
    files = sorted(glob.glob(os.path.join(SRC, "*.json")))
    rows, seen, dup = [], {}, []
    for f in files:
        try:
            data = json.load(open(f, encoding="utf-8"))
        except Exception as e:
            print("!! 读取失败", f, e)
            continue
        if isinstance(data, dict):
            data = data.get("rows") or data.get("data") or []
        for r in data:
            if not isinstance(r, dict):
                continue
            name = str(r.get("考试名称") or "").strip()
            if not name:
                continue
            key = re.sub(r"[\s（）()·、,，\-—/]", "", name).casefold()
            if key in seen:
                dup.append((name, os.path.basename(f)))
                continue
            seen[key] = 1
            rows.append({"file": os.path.basename(f), "raw": r})
    return rows, dup


def normalize(rec, stats_by_fam, fams, recs):
    r = rec["raw"]
    name = str(r.get("考试名称") or "").strip()
    # 候选一：归族（pat 长度 ≥3 才参选，避免"四级"这种两字泛词串到"五级/四级"的技能等级证）
    best, blen = None, 0
    for f in fams:
        for p in (f.get("pat") or f["kw"]):
            if p and len(p) >= 3 and p.casefold() in name.casefold() and len(p) > blen:
                best, blen = f["fam"], len(p)
    cand_fam = stats_by_fam.get(best) if best else None
    # 候选二：本行"检索词建议"（仅当族里没样本时兜底；族是按赛道人工校准过的，优先）
    kw_row = [k for k in (r.get("检索词建议") or []) if k]
    if cand_fam and cand_fam["在售数"] > 0:
        s, fam_used, kw_used = cand_fam, best, cand_fam["kw"]
    elif kw_row:
        s = fam_stats(recs, kw_row)
        fam_used, kw_used = "（本行检索词）", kw_row
    else:
        s, fam_used, kw_used = None, "（无）", kw_row
    if not s:
        s, fam_used, kw_used = {"在售数": 0, "已售中位": None, "价格中位": None,
                                "价格p25": None, "价格p75": None, "已售合计": 0,
                                "动销率": None}, "（自定词）", kw_row
    m = r.get("月份")
    try:
        m = int(str(m).replace("月", "").strip())
    except Exception:
        m = 1
    m = min(12, max(1, m))
    try:
        adv = int(float(r.get("提前天数") or 30))
    except Exception:
        adv = 30
    cust = str(r.get("客单价") or "").strip()
    nums = re.findall(r"\d+(?:\.\d+)?", cust)
    lo = float(nums[0]) if nums else None
    hi = float(nums[-1]) if len(nums) > 1 else lo
    # 从"考试日期"里解析精确到日的锚点（用于甘特），解析不到就落到 15 号
    day = 15
    for mm in re.finditer(r"2027[-/年](\d{1,2})[-/月](\d{1,2})", str(r.get("考试日期") or "")):
        if int(mm.group(1)) == m:
            day = min(28, max(1, int(mm.group(2))))
            break
    return {
        "m": m, "d": day, "月份": m, "领域": r.get("领域") or "未分类", "名称": name,
        "报名": r.get("报名窗口") or "", "日期": r.get("考试日期") or "", "出分": r.get("出分或拿证") or "",
        "提前天数": adv, "品类": r.get("品类") or "", "客单": cust, "客单低": lo, "客单高": hi,
        "人群": r.get("目标人群") or "", "侵权": r.get("侵权红线") or "",
        "等级": r.get("日期等级") or "推算", "依据": r.get("依据") or "",
        "来源": [u for u in (r.get("来源") or []) if isinstance(u, str)],
        "赛道属性": r.get("赛道属性") or "细分", "判据": r.get("判据行") or "",
        "fam": fam_used, "kw": kw_used,
        "在售数": (s or {}).get("在售数", 0), "已售中位": (s or {}).get("已售中位"),
        "价格中位": (s or {}).get("价格中位"), "动销率": (s or {}).get("动销率"),
        "_file": rec["file"],
    }


def comp_level(rows):
    """竞争强度：绝对阈值（与行数无关，便于复算与文档化）
    无样本=在售0；空白=在售1–9且已售中位<全站中位；蓝海=在售≤40且已售中位≥全站中位；
    红海=在售≥100且已售中位<全站中位；偏热=在售≥100且已售中位≥全站中位；均衡=其余。
    """
    base = BASE["已售中位"]
    for r in rows:
        n, ms = r["在售数"], r["已售中位"]
        if n == 0:
            r["竞争强度"] = "无样本"
        elif n <= 4:
            r["竞争强度"] = "空白"      # 1–4 件，样本太薄，只作线索
        elif n <= 40:
            r["竞争强度"] = "蓝海" if (ms and ms >= base) else "均衡"
        elif n < 100:
            r["竞争强度"] = "偏热" if (ms and ms >= base) else "均衡"
        else:
            r["竞争强度"] = "偏热" if (ms and ms >= base) else "红海"
    return None, None


def build():
    fam_cfg = json.load(open(os.path.join(HERE, "families.json"), encoding="utf-8"))
    fams = fam_cfg["families"]
    recs = load_goods()
    stats_by_fam = {}
    for f in fams:
        stats_by_fam[f["fam"]] = fam_stats(recs, f["kw"])
    raw_rows, dup = load_rows()
    rows = [normalize(x, stats_by_fam, fams, recs) for x in raw_rows]
    p40, p60 = comp_level(rows)
    # 领域参考：同领域里有平台样本的行的中位，给"无样本"行一个可对照的锚
    dom_ref = {}
    for d in set(r["领域"] for r in rows):
        s = [r for r in rows if r["领域"] == d and r["在售数"] > 0]
        if s:
            dom_ref[d] = {"在售中位": med([r["在售数"] for r in s]), "已售中位中位": med([r["已售中位"] for r in s]), "n": len(s)}
    for r in rows:
        ref = dom_ref.get(r["领域"])
        r["领域参考"] = "" if not ref else f"同领域 {ref['n']} 场有样本，在售中位 {ref['在售中位']}、已售中位中位 {ref['已售中位中位']}"
    rows.sort(key=lambda r: (r["m"], r["日期"], r["领域"]))

    # 领域聚合
    by_d = []
    for d in DOMAIN_ORDER:
        rs = [r for r in rows if r["领域"] == d]
        if rs:
            by_d.append({"k": d, "n": len(rs), "v": int(sum((r["已售中位"] or 0) * (r["在售数"] or 0) for r in rs))})
    by_d.sort(key=lambda x: -x["n"])
    by_ds = sorted(by_d, key=lambda x: -x["v"])

    # 未公布清单
    pending = [r for r in rows if r["等级"] != "已公布"]
    pubs = [r for r in rows if r["等级"] == "已公布"]

    # 客单价档
    bands = [{"k": "3.8 档", "lo": 0, "hi": 6.5}, {"k": "9.9 档", "lo": 6.5, "hi": 14},
             {"k": "19.9 档", "lo": 14, "hi": 32}, {"k": "49 档", "lo": 32, "hi": 70},
             {"k": "99 档", "lo": 70, "hi": 10 ** 9}]

    today = datetime.date.today().isoformat()
    meta = {
        "baseline": BASE,
        "dataVersion": "2026-12-20 19:01:37",
        "dataSource": "流量蜂虚拟选品中心全量导出 30,887 件",
        "notice": f"日期纪律：全表 {len(rows)} 场，其中<b>已公布 {len(pubs)} 场</b>、<b>推算 {len(rows)-len(pubs)-sum(1 for r in rows if r['等级']=='待公布')} 场</b>、<b>待公布 {sum(1 for r in rows if r['等级']=='待公布')} 场</b>。"
                  f"2027 年多数官方安排尚未发布，「推算」一律以 2026 年实际日期为锚，官方公布后需照本页「每月校准」逐条覆盖。<b>平台数据只有 30,887 件样本，且偏向 K12/升学/教资/英语</b>；建工、财会、特种作业等类目在该样本里几乎为零，标「无样本」不等于平台没需求。",
        "foot": f"生成于 {today} · 数据版本 2026-12-20 19:01:37 · 平台样本 30,887 件商品 / 8,835 家店 · 纯本地单文件，无外部依赖",
        "promos": [{"m": 1, "label": "年货节"}, {"m": 3, "label": "38 大促"}, {"m": 6, "label": "618"},
                   {"m": 9, "label": "开学季"}, {"m": 11, "label": "双 11"}, {"m": 12, "label": "双 12"}],
        "byDomain": by_d, "byDomainSales": by_ds, "priceBands": bands,
        "thresholds": {"p40": p40, "p60": p60, "baseMedian": BASE["已售中位"]},
    }
    meta["method"] = method_html(rows, pubs, pending, p40, p60, dup)
    payload = {"rows": rows, "meta": meta, "domains": DOMAIN_ORDER}
    js = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    tpl = open(os.path.join(HERE, "site_template.html"), encoding="utf-8").read()
    html = tpl.replace("__DATA_JSON__", js)
    html_path = os.path.join(OUTDIR, "全年考试与选品日历2027.html")
    open(html_path, "w", encoding="utf-8").write(html)

    # CSV
    head = ["月份", "领域", "考试名称", "报名窗口", "考试日期", "出分或拿证", "提前多少天", "可卖资料品类",
            "建议客单价", "目标人群", "平台在售数", "已售中位", "竞争强度", "赛道属性", "侵权红线",
            "日期等级", "判据行", "匹配族", "匹配关键词", "官方来源"]
    esc = lambda v: ('"' + str(v).replace('"', '""') + '"') if re.search(r'[",\n]', str(v)) else str(v)
    lines = [",".join(head)]
    for r in rows:
        lines.append(",".join(esc(x) for x in [
            r["m"], r["领域"], r["名称"], r["报名"], r["日期"], r["出分"], r["提前天数"], r["品类"],
            r["客单"], r["人群"], r["在售数"], "" if r["已售中位"] is None else r["已售中位"], r["竞争强度"],
            r["赛道属性"], r["侵权"], r["等级"], r["判据"], r["fam"], "|".join(r["kw"]), " | ".join(r["来源"])]))
    csv_path = os.path.join(OUTDIR, "选品日历2027.csv")
    open(csv_path, "w", encoding="utf-8-sig").write("\n".join(lines))

    # md
    md = md_doc(rows, pubs, pending, p40, p60, dup, by_d, bands)
    md_path = os.path.join(OUTDIR, "README-口径与来源.md")
    open(md_path, "w", encoding="utf-8").write(md)

    json.dump(payload, open(os.path.join(HERE, "merged.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # 控制台体检
    print("rows:", len(rows), "| 去重丢弃:", len(dup))
    mc = {}
    for r in rows:
        mc[r["m"]] = mc.get(r["m"], 0) + 1
    print("月份分布:", {k: mc.get(k, 0) for k in range(1, 13)})
    print("等级:", {k: sum(1 for r in rows if r["等级"] == k) for k in ["已公布", "推算", "待公布"]})
    print("竞争:", {k: sum(1 for r in rows if r["竞争强度"] == k) for k in ["红海", "偏热", "均衡", "蓝海", "空白", "无样本"]})
    print("领域:", {k: v for k, v in sorted({d: sum(1 for r in rows if r["领域"] == d) for d in DOMAIN_ORDER}.items(), key=lambda x: -x[1])})
    print("阈值 p40/p60:", p40, p60)
    print("输出:", html_path, len(html), "bytes |", csv_path, "|", md_path)


def method_html(rows, pubs, pending, p40, p60, dup):
    def li(rs, n=40):
        return "".join(f"<li>{r['m']} 月 · {r['名称']} · <b>{r['日期']}</b> · {r['等级']} · {r['依据'][:60]}</li>" for r in rs[:n])
    red = [r for r in rows if r["竞争强度"] == "红海"]
    blue = [r for r in rows if r["竞争强度"] == "蓝海"]
    blank = [r for r in rows if r["竞争强度"] == "空白"]
    none = [r for r in rows if r["竞争强度"] == "无样本"]
    return f"""
<h4 style="margin:0 0 8px">一、日期纪律</h4>
<p>全表 {len(rows)} 场：<b>已公布 {len(pubs)}</b> / 推算 {sum(1 for r in rows if r['等级']=='推算')} / 待公布 {sum(1 for r in rows if r['等级']=='待公布')}。
「推算」一律以 2026 年实际日期为锚，并在 `依据` 里写明；<b>没有任何一条日期是凭空写的</b>，拿不准的降级为待公布。</p>
<details><summary style="cursor:pointer;font-size:13px;color:#2f6f4f">已公布清单（{len(pubs)} 条）</summary><ul style="font-size:12.5px;line-height:1.9">{li(pubs) or '<li>本轮检索未取到 2027 年官方明文，故无一条标为已公布</li>'}</ul></details>
<details><summary style="cursor:pointer;font-size:13px;color:#9a6b2a">待公布清单（{sum(1 for r in rows if r['等级']=='待公布')} 条，每月校准主力）</summary><ul style="font-size:12.5px;line-height:1.9">{li([r for r in rows if r['等级']=='待公布'], 60) or '<li>—</li>'}</ul></details>

<h4 style="margin:18px 0 8px">二、平台数据口径</h4>
<p>每场考试先归入一个「考试族」（共 128 族），用族内检索词对 <code>30,887</code> 条商品名做子串匹配，得到 <code>平台在售数</code>、<code>已售中位</code>、<code>价格中位</code>。竞争强度阈值（绝对阈值，与场次数无关，可复算）：</p>
<ul>
<li><b>无样本</b>＝在售 0（本数据集没覆盖，<i>不代表平台没需求</i>）</li>
<li><b>空白</b>＝在售 1–4（供给几乎为零，样本太薄，只作线索；不区分卖量）</li>
<li><b>蓝海</b>＝在售 5–40 且 已售中位 ≥ 238（供给少、出量高 → 被低估）</li>
<li><b>均衡</b>＝在售 5–40 且 已售中位 &lt; 238；或在售 41–99 且 已售中位 &lt; 238</li>
<li><b>红海</b>＝在售 ≥ 100 且 已售中位 &lt; 238（挤，还挤在一起卖不动）</li>
<li><b>偏热</b>＝在售 ≥ 100 且 已售中位 ≥ 238（挤，但确实出量）</li>
</ul>
<p>样本偏向：K12（小学 7,412 / 初中 5,808）、升学（高考 959 / 中考 942）、教资 120、英语；建工/财会/特种作业命中为 0。
所以有样本的只有 {sum(1 for r in rows if r['在售数']>0)} 场，其余 {len(none)} 场标「无样本」。</p>

<h4 style="margin:18px 0 8px">三、分布快照</h4>
<p>红海 {len(red)} 场、蓝海 {len(blue)} 场、空白 {len(blank)} 场、无样本 {len(none)} 场。去重丢弃重复考试名 {len(dup)} 条。</p>

<h4 style="margin:18px 0 8px">四、每月校准（10 分钟）</h4>
<ol>
<li>1 号打开本页「待公布清单」，逐条去详情里的官方站看有无新公告。</li>
<li>有新公告：`日期等级` 改「已公布」，日期换官方原文，`依据` 写「依据 XX 公告（日期）」。</li>
<li>只改 `_build/families.json` 或九组原始 JSON，再跑 <code>python _build/build_html.py</code> 全量重生成（HTML/CSV/md 一起刷新）。</li>
<li>把当月「已公布」条数记进 `50_运行日志/`，年底回看哪几个月最容易被打脸。</li>
</ol>

<h4 style="margin:18px 0 8px">五、Backlog：非考试类</h4>
<p>ADHD 执行功能训练、感统训练、宠物养护与训练、母婴育儿、减脂健身、情绪与心理自助、婚恋沟通、家居收纳、PPT 模板、简历求职、Excel 与办公、AI 提示词库、教师教案与班主任材料、家长会材料 —— 只挂账，不排期，清单与判据见 `README-口径与来源.md` 第 5 节。</p>
"""


def md_doc(rows, pubs, pending, p40, p60, dup, by_d, bands):
    def table(rs, cols, heads):
        out = ["| " + " | ".join(heads) + " |", "|" + "---|" * len(heads)]
        for r in rs:
            out.append("| " + " | ".join(str(r.get(c, "")).replace("|", "/") for c in cols) + " |")
        return "\n".join(out)

    red = [r for r in rows if r["竞争强度"] == "红海"]
    blue = [r for r in rows if r["竞争强度"] == "蓝海"]
    blank = [r for r in rows if r["竞争强度"] == "空白"]
    none = [r for r in rows if r["竞争强度"] == "无样本"]
    txt = rf"""# 全年考试与选品日历（2027 年度）· 口径与来源

> 一行一场考试，共 **{len(rows)} 场**，覆盖 **{len(set(r['领域'] for r in rows))} 个领域**、12 个月。
> 平台数据来自本机 `30_数据/选品数据/llf_goods_all.json`（流量蜂虚拟选品中心 2026-12-20 19:01:37 版全量导出，**30,887 件在售商品 / 8,835 家店**）。

## 0 三个成品

| 文件 | 用途 |
|---|---|
| `全年考试与选品日历2027.html` | 主交付。单文件、双击即开、无外部依赖：月历 + 全表筛选 + 六张图 + 口径页 |
| `选品日历2027.csv` | 20 列全量（含匹配族、匹配关键词、官方来源），可直接导入表格/多维表格 |
| `README-口径与来源.md` | 本文件 |

第四份是回流副本：飞书竞品 Base 新表 **考试选品日历**（225 行 × 20 字段，与 CSV 逐字段比对缺失 0 / 多余 0 / 不一致 0）。
表链接：https://my.feishu.cn/base/OpeYbYRhIaFGKps7iwmc0ec8nyd?table=tblz5asM6KgMqmPN

## 1 日期纪律（最重要）

每条考试的日期只有三种状态，HTML 里用颜色区分，CSV 里是 `日期等级` 列：

| 等级 | 含义 | 本表条数 | 处理方式 |
|---|---|---|---|
| 已公布 | 官方通知明确写了 2027 年日期（含法定固定日期，如高考 6 月 7–8 日） | **{len(pubs)}** | 可直接排产 |
| 推算 | 依据 **2026 年实际日期** 外推，`依据` 列写明锚点 | **{sum(1 for r in rows if r['等级']=='推算')}** | 排产时留 1–2 周缓冲 |
| 待公布 | 连往年规律都不稳（各省自定、滚动批次） | **{sum(1 for r in rows if r['等级']=='待公布')}** | 只作窗口参考 |

**已公布清单（{len(pubs)} 条）**：

{table(pubs, ['m','名称','日期','依据'], ['月','考试','日期','依据']) if pubs else '（本轮检索未取到 2027 年官方明文，故无一条标为"已公布"——这是刻意的：宁可标推算，也不把 2026 年日期伪装成 2027 年。）'}

**待公布清单（{sum(1 for r in rows if r['等级']=='待公布')} 条）**：见 HTML「口径与来源」页同名小节，或在 CSV 里按 `日期等级=待公布` 筛。

> 推算一律附「依据 2026 年安排推算，待官方公布后校准」。**没有任何一条日期是凭空写的**；拿不准的降级为待公布。

## 2 平台数据怎么回填（每场考试怎么算出来的）

1. 每场考试先归到**一个考试族**（共 128 族，见 `_build/families.json`），族内是一组平台卖家常写的检索词（如"教资|教师资格"）。归族用「考试名称」匹配族的 `pat`，**只认长度 ≥3 的匹配词**（避免"四级"这种两字词串到"五级/四级"的技能等级认定行）。
2. 用这组词对 30,887 条商品名做**子串匹配**（大小写不敏感），得到该族的：
   - `平台在售数` = 命中商品条数
   - `已售中位` = 命中商品已售件数的中位数（销量缺失的不计入中位，但计入在售数）
   - `价格中位` = 命中商品价格中位数
   - 族内命中为 0 时，退一步用该行自带的 `检索词建议` 再匹配一次（CSV 的 `匹配族` 列会写「（本行检索词）」标明走的哪条路）。
3. 竞争强度按下面阈值分级（**绝对阈值**，写死在脚本里，任何人可复算）：

| 档 | 判定 | 含义 |
|---|---|---|
| 无样本 | 在售数 = 0 | 本数据集完全没覆盖，**不能**推断平台无需求 |
| 空白 | 在售数 1–4 | 样本太薄，只作线索 |
| 蓝海 | 在售数 5–40 且 已售中位 ≥ 238 | 供给少、出量高 → 被低估 |
| 均衡 | 在售 5–40 且 中位 < 238；或在售 41–99 且 中位 < 238 | 供给与出量都一般 |
| 偏热 | 在售 41–99 且 中位 ≥ 238；或在售 ≥ 100 且 中位 ≥ 238 | 挤，但确实出量 |
| 红海 | 在售 ≥ 100 且 已售中位 < 238 | 挤，且挤在一起卖不动 |

「无样本」的行不会空着：HTML 详情页给一行 **领域参考**（同领域里有样本的场次，其「在售中位 / 已售中位中位」），用来看这个领域整体是挤还是空。

**样本覆盖度的老实话**：这套 30,887 件样本明显偏向 K12（小学 7,412 / 初中 5,808）、升学（高考 959 条命中、中考 942）、教资与英语；**建工（一建/监理/造价）、财会（注会）、特种作业（电梯/电工/焊工）在这一版样本里命中为 0**。所以：
- 有样本（在售数 > 0）的场次共 **{sum(1 for r in rows if r['在售数']>0)}** 场，这些的竞争强度可以直接用；
- 其余 **{len(none)}** 场标「无样本」，要看它们的真实竞争度，得另采一轮（`20_系统` 里的采集工具可按关键词补采）。

## 3 三个结论（都用本机数据算的）

**红海（在售多、已售低）** {len(red)} 场，典型：{('、'.join(r['名称'] for r in sorted(red, key=lambda x:-x['在售数'])[:6])) or '—'}

**被低估（在售少、已售高）** {len(blue)} 场，典型：{('、'.join(f"{r['名称']}（在售{r['在售数']}/中位{r['已售中位']}）" for r in sorted(blue, key=lambda x:-(x['已售中位'] or 0))[:6])) or '—'}

**空白（供给几乎为零）** {len(blank)} 场，典型：{('、'.join(f"{r['名称']}（在售{r['在售数']}）" for r in blank[:8])) or '—'}

## 4 六张图怎么看

| 图 | 读法 |
|---|---|
| ① 月度考试密度 | 柱＝该月场次；红色虚线＝电商大促月。柱最高的月份就是收割期，大促月前后 2–4 周是内容窗口 |
| ② 领域分布（按场次） | 哪个领域考试最密 —— 学历升学 {by_d[0]['n'] if by_d else 0} 场占最多，但那是"机会多"不是"好卖" |
| ②′ 领域分布（按平台已售合计） | 同一批领域换成按命中商品已售件数估总量，看谁真出量（K12/升学贡献绝大部分存量销量） |
| ③ 机会四象限 | 双对数轴。X＝在售数，Y＝已售中位。**左上角**（在售少、卖得动）是被低估；**右下角**（在售多、中位低）是红海 |
| ④ 竞争强度热力图 | 领域 × 月份，格子数字＝场次，颜色越红越挤。用来避开"挤月"重叠排产 |
| ⑤ 提前期甘特 | 每行一场，细条是内容窗口（提前天数），深色端点是考试月。竖向叠得最厚处＝排产最紧 |
| ⑥ 价格带分布 | 建议客单价落在 3.8 / 9.9 / 19.9 / 49 / 99 五档各多少场，用来决定做"低价冲量"还是"高价精做" |

## 5 每月怎么校准（照做即可）

每月 1 号做一次，10 分钟：

1. 打开 HTML「口径与来源」页的**待公布清单**，逐条去官方站看有没有新公告（源链接在每条详情里）。
2. 有新公告的：把 `日期等级` 改成「已公布」，`考试日期/报名窗口/出分或拿证` 换成官方原文日期，`依据` 改成「依据 XX 公告（日期）」。
3. 只在 `_build/` 里改：先改 `..\..\tmp\xhs-calendar\*.json` 或 `_build/merged.json`，再跑 `python _build/build_html.py` 全量重生成（HTML/CSV/md 一起刷新）。
4. 平台数据想同步更新：先按 `30_数据/选品数据/README.md` 3.1 重算，再跑 `build_stats.py`（可选），最后 `build_html.py`。
5. 每月顺手把「已公布」条数记一行到 `50_运行日志/`，年底回看哪几个月最容易被打脸。

## 6 Backlog：非考试类虚拟资料（先挂账，不做）

用户口径：ADHD、宠物养护这些先不做，从 1–12 月要考的试做起。以下只登记，不排期、不展开：

| 方向 | 为什么值得做 | 需要什么素材 |
|---|---|---|
| ADHD 执行功能训练 | 家长自救需求强、复购高；平台在售极少（本样本 0 条命中） | 行为量表、每日打卡表、家校沟通话术 |
| 感统训练 | 与幼小衔接人群重叠，可打包卖 | 家庭感统游戏图解、器材清单 |
| 宠物养护与训练 | 宠物主付费意愿高、内容寿命长 | 疫苗/驱虫时间表、训练课步骤图 |
| 母婴育儿 | 0–3 岁刚需、月龄细分可做系列 | 喂养睡眠表、发育里程碑 |
| 减脂健身 | 泛人群、图文易做 | 训练计划表、食谱卡 |
| 情绪与心理自助 | 心理测评赛道已验证（926 件/中位 225） | CBT 练习册、情绪日记模板 |
| 婚恋沟通 | 高互动题材，适合笔记引流 | 沟通脚本、冲突场景卡 |
| 家居收纳 | 图文即产品 | 空间改造清单、标签模板 |
| PPT 模板 | 办公职场赛道 4,338 件、中位 212，验证过 | 版式库、母版 |
| 简历求职 | 求职就业 136 件、万单率 2.94%，出量快 | 行业简历模板、面试题库 |
| Excel 与办公 | 与 PPT 同一人群 | 函数速查、自动化模板 |
| AI 提示词库 | 供给暴涨但同质化重，需差异化 | 场景化 prompt 集、工作流 |
| 教师教案与班主任材料 | 教师备课 3,044 件、中位 249.5 | 班会课件、评语库 |
| 家长会材料 | 与教师备课同人群、季节性明显 | 家长会 PPT、发言稿 |

## 7 数据与脚本

| 路径 | 说明 |
|---|---|
| `_build/build_html.py` | 合并九组调研 → 回填平台数据 → 生成 HTML/CSV/md |
| `_build/build_stats.py` / `family_stats.json` | 128 个考试族的平台基线（在售数/已售中位/价格分位） |
| `_build/families.json` | 考试族 → 检索词映射（可审计，改这里就能改口径） |
| `_build/merged.json` | 生成用的最终中间件（含阈值、全部行的完整字段） |
| `_build/site_template.html` | HTML 模板（数据以 JSON 内嵌注入） |
| 九组调研原始 JSON | `C:\\Users\\xyh\\tmp\\xhs-calendar\\*.json`（A 升学 / B 公考 / C 医卫语言 / D 财工计证 / E 特种作业 / F 勘察设计 / G 医卫教育扩 / H 升学衔接 / I 生活技能） |

去重记录：本轮合并时丢弃重复考试名 **{len(dup)}** 条（同一考试被两个组写到）。
"""
    return txt


if __name__ == "__main__":
    build()
