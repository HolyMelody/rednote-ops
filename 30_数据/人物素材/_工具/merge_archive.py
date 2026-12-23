#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""三线合一：朋友圈 + QQ空间 + 知乎 → 《对外内容与营销节奏档案》。

统一列：日期 / 平台 / 内容形态 / 主题 / 转化钩子 / 报价信息 / 有无成绩展示 / 备注

输入
  30_数据/人物素材/朋友圈/朋友圈营销节奏.json      （58 条，人工精修）
  30_数据/人物素材/QQ空间/feeds.json               （取 scope=commercial 的条目）
  90_归档/竞品调查/07_知乎/answers.json|articles.json|profile.json （有则并入）

输出
  30_数据/人物素材/对外内容与营销节奏档案.md / .json
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

BASE = Path(r"D:\RedNoteOps\30_数据\人物素材")
ZHIHU = Path(r"D:\RedNoteOps\90_归档\竞品调查\07_知乎")
OUT_MD = BASE / "对外内容与营销节奏档案.md"
OUT_JSON = BASE / "对外内容与营销节奏档案.json"

PRICE = re.compile(r"(?:[¥￥]\s*(\d+(?:\.\d+)?))|(\d+(?:\.\d+)?)\s*(?:元|块)")
PROOF = re.compile(r"(\d+(?:\.\d+)?)\s*(?:万|w|W)\s*(?:单|GMV|gmv|销售额)?|GMV|gmv|销售额|营业额|\d+\s*单")
HOOK = re.compile(r"微信|私聊|私信|滴滴|戳我|加我|扫码|公众号|星球|社群|进群|训练营|陪跑|报名|课程|咨询")


def norm_form(f: str) -> str:
    """把各平台五花八门的形态标签收敛成 7 类，便于统计。"""
    f = f or ""
    if "直播" in f:
        return "直播提示"
    if "成交" in f or "后台" in f or "收款" in f:
        return "成绩截图"
    if "价目" in f:
        return "价目表"
    if "视频" in f:
        return "视频"
    if "卡片" in f:
        return "链接卡片"
    if "图" in f:
        return "图文"
    return "纯文字"


def clip(s: str, n: int = 70) -> str:
    s = re.sub(r"\s+", " ", s or "").strip()
    return s[:n] + ("…" if len(s) > n else "")


def price_of(text: str) -> str:
    hits = [m.group(1) or m.group(2) for m in PRICE.finditer(text or "")]
    return "、".join(dict.fromkeys(hits)) + " 元" if hits else "—"


def proof_of(text: str) -> str:
    m = PROOF.search(text or "")
    return f"命中「{m.group(0).strip()}」" if m else "—"


def hook_of(text: str, given: str = "") -> str:
    if given and given not in ("未体现", "", None):
        return given
    m = HOOK.search(text or "")
    return f"命中「{m.group(0)}」" if m else "—"


def load_moments() -> list[dict]:
    p = BASE / "朋友圈" / "朋友圈营销节奏.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    rows = []
    for r in data["records"]:
        rows.append({
            "date": r["date"], "platform": "朋友圈", "form": r["form"],
            "topic": r["topic"], "hook": r["hook"], "price": r["price"],
            "proof": r["proof"], "note": r["note"],
        })
    return rows


BIZ_TOPICS = {"项目/生意投放", "代运营/店铺投放", "技术/AI分享", "自媒体/内容", "招聘/代理招募", "账号租赁"}
BIZ_KW = re.compile(r"虚拟资料|AI|小红书|训练营|陪跑|课程|知识付费|变现|店铺|选品|PPT|课件|教辅|流量|招生|学员|私域|公众号|代理")


def load_qzone() -> tuple[list[dict], dict]:
    """QQ空间只并入与生意主线相关的条目。

    902 条全量明细在 QQ空间/QQ空间_内容清单.md。这里剔除的是
    二手数码出售、农产品/货源、游戏接单、求职感悟这类个人交易与生活条目——
    它们不是「对外投放」，混进来只会稀释营销节奏。
    """
    p = BASE / "QQ空间" / "feeds.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    rows, dropped = [], Counter()
    for r in data:
        if r.get("scope") != "commercial":
            dropped["非商业"] += 1
            continue
        text = r.get("content_text", "")
        topic = r.get("topic") or "其他"
        if topic not in BIZ_TOPICS and not BIZ_KW.search(text):
            dropped[topic] += 1
            continue
        note_bits = []
        if r.get("comment_count"):
            note_bits.append(f"评论 {r['comment_count']}")
        if r.get("forward_count"):
            note_bits.append(f"转发 {r['forward_count']}")
        if r.get("privacy_clauses_dropped"):
            note_bits.append("原帖含私人语句已按句剔除")
        rows.append({
            "date": (r.get("created_time") or "")[:10],
            "platform": "QQ空间",
            "form": r.get("content_form") or "—",
            "topic": topic,
            "hook": hook_of(text, r.get("conversion_hooks")),
            "price": price_of(text),
            "proof": proof_of(text),
            "note": clip(text, 60) + ("｜" + " / ".join(note_bits) if note_bits else ""),
        })
    stat = {
        "全量条数": len(data),
        "入库条数": len(rows),
        "剔除": dict(dropped.most_common()),
        "年份分布": dict(sorted(Counter((r.get("created_time") or "")[:4] for r in data).items())),
    }
    return rows, stat


def load_zhihu() -> tuple[list[dict], dict, dict]:
    """只有人工核验通过（verified.json: {"confirmed": true}）才并入正文行。

    知乎这条线 2026-12-23 的核验结论是 NO_MATCH：四个关键词搜到的候选
    （杰尼龟、东京画廊从业者、流量蜂暴、裴同学在职场等）均非其本人，
    因此默认不并入，只记录为什么没并。
    """
    rows: list[dict] = []
    verified = ZHIHU / "verified.json"
    ok = False
    if verified.exists():
        try:
            ok = bool(json.loads(verified.read_text(encoding="utf-8")).get("confirmed"))
        except json.JSONDecodeError:
            ok = False

    summary = {}
    sp = ZHIHU / "search_log_summary.json"
    if sp.exists():
        try:
            summary = json.loads(sp.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            summary = {}

    stat = {"status": "MERGED" if ok else "NO_MATCH", "summary": summary}
    if not ok:
        stat.update({"answer": 0, "article": 0})
        return rows, stat, {}

    profile = {}
    pf = ZHIHU / "profile.json"
    if pf.exists():
        try:
            profile = json.loads(pf.read_text(encoding="utf-8")) or {}
        except json.JSONDecodeError:
            profile = {}
    for kind, fn, form in (("answer", "answers.json", "回答"), ("article", "articles.json", "文章")):
        f = ZHIHU / fn
        if not f.exists():
            stat[kind] = 0
            continue
        try:
            arr = json.loads(f.read_text(encoding="utf-8")) or []
        except json.JSONDecodeError:
            arr = []
        stat[kind] = len(arr)
        for a in arr:
            body = a.get("content") or ""
            title = a.get("title") or a.get("question") or ""
            rows.append({
                "date": (a.get("created_time") or "")[:10],
                "platform": "知乎",
                "form": form,
                "topic": clip(title, 50) or "（无标题）",
                "hook": hook_of(body),
                "price": price_of(body),
                "proof": proof_of(body),
                "note": clip(body, 60),
            })
    return rows, stat, profile


def main() -> None:
    m_rows = load_moments()
    q_rows, q_stat = load_qzone()
    z_rows, z_stat, z_profile = load_zhihu()

    rows = m_rows + q_rows + z_rows
    for r in rows:
        r["form_raw"] = r["form"]
        r["form"] = norm_form(r["form"])
    rows.sort(key=lambda r: r["date"], reverse=True)

    stat = {
        "总条数": len(rows),
        "分平台": dict(Counter(r["platform"] for r in rows)),
        "分形态": dict(Counter(r["form"] for r in rows).most_common()),
        "带转化钩子": sum(1 for r in rows if r["hook"] not in ("—", "无", "无（战略宣示）")),
        "带报价": sum(1 for r in rows if r["price"] != "—"),
        "带成绩展示": sum(1 for r in rows if r["proof"] != "—"),
        "朋友圈月度": dict(sorted(Counter(r["date"][:7] for r in m_rows).items())),
        "QQ空间": q_stat,
        "知乎": z_stat,
    }

    OUT_JSON.write_text(json.dumps({
        "meta": {
            "标题": "对外内容与营销节奏档案",
            "对象": "裴同学（裴明亮）/ 杰尼 / QQ 1755098604 / 品牌「AI原创虚拟产品」",
            "口径": "只收对外投放与公开表达：发什么题、什么形态、什么钩子、什么报价、有无成绩展示。私人生活不采集。",
            "金额口径": "所有 GMV、销售额、单量均为其本人在平台上的自述或截图，未经审计，只能当线索，不得当作营收或利润。",
            "数据来源": "朋友圈 18 帧截图 OCR（2026-06-29~12-22，仅最近半年可见）；QQ空间公开动态（2021-08-21~2026-12-14）；知乎公开主页与内容。",
        },
        "stat": stat, "profile": z_profile, "rows": rows,
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    L = []
    A = L.append
    A("# 对外内容与营销节奏档案")
    A("")
    A("对象：**裴同学**（本名裴明亮／QQ 昵称「杰尼」／QQ 1755098604），主营小红书虚拟资料与 AI 原创产品，"
      "对外卖训练营、陪跑与课程。")
    A("")
    A("> **口径**：只收「对外投放与公开表达」——发什么题、什么形态、什么转化钩子、什么报价、有没有成绩展示。")
    A("> 私人生活（家人、住所、行程、健康、情感、宠物、天气、八卦）不采集、不推断、不评断。")
    A("> **金额**：所有 GMV / 销售额 / 单量都是他本人的自述或截图，未经审计，只能当线索，不能当营收或利润。")
    A("")
    A("## 一、三平台分工（先看这张）")
    A("")
    A("| 平台 | 时间跨度 | 条数 | 在这盘生意里的角色 |")
    A("|-|-|-|-|")
    A(f"| 朋友圈 | 2026-06-29 ~ 2026-12-22（仅最近半年可见） | {len(m_rows)} | **主阵地**：招生、直播预告、成绩物料、私域承接 |")
    A(f"| QQ空间 | 2021-08-21 ~ 2026-12-14 | {q_stat['入库条数']} 条主线 / 全量 {q_stat['全量条数']} | **老阵地**：早期起号期内容存档，2024 年后逐年减量 |")
    if z_stat.get("status") == "MERGED":
        A(f"| 知乎 | 见 07_知乎/search_log.json | {z_stat.get('answer', 0)} 回答 + {z_stat.get('article', 0)} 文章 | **公开表达**：长文背书，为私域导流 |")
    else:
        A("| 知乎 | — | **0**（未认定本人账号） | **查无此人**：四个关键词的候选均经人工排除 |")
    A("")
    A(f"QQ空间年份分布（全量 {q_stat['全量条数']} 条）："
      + "、".join(f"{k} 年 {v} 条" for k, v in q_stat["年份分布"].items()) + "。")
    A("")
    A("这条分布本身就是结论：**2021–2023 是 QQ 空间的活跃期（年均 180–240 条），2024 年后逐年下降"
      "（2025 年 114 条、2026 年到 12-14 只有 53 条）**，内容重心整体迁到了朋友圈。"
      "做竞品跟踪时，QQ 空间仍有参考价值的是 2021–2023 的早期内容（他当时怎么讲、怎么起号），"
      "而当下节奏只看朋友圈。")
    A("")
    if z_stat.get("status") != "MERGED":
        summ = z_stat.get("summary") or {}
        vc = summ.get("verdict_counts") or {}
        A("### 知乎：查无此人（负结论，也是结论）")
        A("")
        A(f"入口实测：**RISK_BLOCKED {vc.get('RISK_BLOCKED', 8)} 条**（4 个关键词的 html 搜索页全部 403）、"
          f"**HIT {vc.get('HIT', 8)} 条**（API 搜索 200，共 {len(summ.get('rejected_candidates') or [])} 个候选逐条排除）、"
          "NO_RESULT 0、AUTH_INVALID 0。")
        A("")
        A("")
        A("四个关键词（裴明亮 / 杰尼 / 流量蜂 / 裴同学）在知乎都没有找到可以认定为他本人的账号：")
        A("")
        A("- **html 搜索页全部 403**，响应 body 带 `zh-zse-ck` 风控标记 —— 这是被风控拦了，不是没结果。")
        A("- **API 搜索（people / content）返回了候选**，但逐个核验后都不是他：")
        A("  - 「杰尼」→ `sun-kai-wen-28`（简介「东京传统艺术画廊从业者」）、`zhang-ban-dong`（「杰尼龟」，宝可梦梗号）；")
        A("  - 「裴明亮」→ 若干同名号（`pei-ming-liang-24/41/66/74/84` 等），回答数 0、粉丝 0–20，属空号；")
        A("  - 「流量蜂」→「流量蜂暴-董先生」「流量蜂巢铺」，业务对不上；")
        A("  - 「裴同学」→「裴同学在职场」（公众号：裴同学在职场），做职场干货，不是 AI 虚拟产品。")
        A("- 结论口径是 **NO_MATCH（查无此人）**，不是 NO_RESULT（确实没有结果），也不是 AUTH_INVALID（登录态失效）。")
        A("- 限制：知乎 API 需要 x-zst-81/82 签名，本次未做签名逆向；html 搜索被 403。所以只能做到"
          "「候选筛查 + 人工排除」，**不能断言他在知乎一定没有账号**。")
        A("- 原始数据留档在 `90_归档/竞品调查/07_知乎/`，里面那份 235 条回答来自「杰尼龟」等无关账号，"
          "已改名为 `_false_positive_杰尼龟_answers.json`，**任何地方都不得引用为他的内容**。")
        A("")
    A("## 二、节奏统计")
    A("")
    A(f"- 合计 **{stat['总条数']}** 条：{ '、'.join(f'{k} {v} 条' for k, v in stat['分平台'].items()) }。")
    A(f"- 带转化钩子 {stat['带转化钩子']} 条，带报价 {stat['带报价']} 条，带成绩/数据展示 {stat['带成绩展示']} 条。")
    A(f"- 形态分布：{ '、'.join(f'{k} {v}' for k, v in list(stat['分形态'].items())[:8]) }。")
    A(f"- 朋友圈月度条数：{ '、'.join(f'{k} {v}' for k, v in stat['朋友圈月度'].items()) }（12 月只到 22 日）。")
    A("")
    A("**最值得注意的一条曲线**：朋友圈月更从 6 月的 1 条涨到 11 月的 20 条、12 月前 22 天 18 条。"
      "不是「一直很勤」，而是**从 9 月开始加速、11 月进入日更级**——这个转折点对应直播与训练营的常态化。")
    A("")
    A("## 三、全量清单")
    A("")
    A("| 日期 | 平台 | 内容形态 | 主题 | 转化钩子 | 报价信息 | 有无成绩展示 | 备注 |")
    A("|-|-|-|-|-|-|-|-|")
    for r in rows:
        A(f"| {r['date']} | {r['platform']} | {r['form']} | {r['topic']} | {r['hook']} | {r['price']} | {r['proof']} | {r['note']} |")
    A("")
    A(f"> QQ 空间全量 {q_stat['全量条数']} 条明细见 `QQ空间/QQ空间_内容清单.md`。本表只并入与生意主线相关的 {q_stat['入库条数']} 条；"
      f"其余按类型剔除：{ '、'.join(f'{k} {v} 条' for k, v in (q_stat.get('剔除') or {}).items()) }"
      "——二手数码、农产品、游戏接单、求职感悟这些是个人交易与生活，不是对外投放，混进来只会稀释节奏。")
    A("")
    # 把朋友圈专章（训练营节奏 / 限流证据 / 风险表态）整段搬进来
    f_md = BASE / "朋友圈" / "朋友圈营销节奏_2026-06至2026-12.md"
    if f_md.exists():
        txt = f_md.read_text(encoding="utf-8")
        i = txt.find("## 三、专章一")
        j = txt.find("## 六、可复用的三个动作")
        if i != -1 and j != -1:
            A("## 四、朋友圈专章（训练营节奏 / 私域限流 / 风险表态）")
            A("")
            A(txt[i:j].replace("## 三、专章一", "### 4.1 训练营与陪跑的开班节奏")
                              .replace("## 四、专章二", "### 4.2 加好友与私域承接的限流证据")
                              .replace("## 五、专章三", "### 4.3 对抄袭、封号、法院传票的公开表态")
                              .strip())
            A("")
    A("## 五、转化链路（三平台合并后的完整漏斗）")
    A("")
    A("```")
    A("公开内容（朋友圈/知乎/小红书/X）")
    A("   ↓  案例拆解：单价 × 单量 × 时长 三段式（9.9 元卖 25 万、49 元 5 个月 40 万、1.99 元 6.4 万单）")
    A("免费钩子（基础教程 / 公开课 / 案例拆解直播）")
    A("   ↓  进群（AI原创小红书虚拟公开课）")
    A("私域（微信好友，单号单日限 200+，每小时放一批；按头像筛人）")
    A("   ↓  私域直播（600 人在线）")
    A("付费（训练营 76→200 人 / 陪跑 5.0 / 课程）")
    A("   ↓")
    A("成绩回流（后台截图 3.7 万·3100 单 → 变成下一轮招生素材）")
    A("```")
    A("")
    A("闭环的关键不在前端流量，而在**最后一步回流**：学员后台数据 → 朋友圈成绩物料 → 下一期招生。"
      "这也是为什么他的转发素材几乎全是后台截图而不是聊天记录。")
    A("")
    A("## 六、可照抄的三件事 / 不要照抄的两件事")
    A("")
    A("**可以照抄**")
    A("1. **案例拆解三段式**：产品单价 → 卖了多少 → 用多久。三个数字缺一不可，少一个就没有说服力。")
    A("2. **目标阶梯**：每次只公开一个差一点点的目标（30→50 在线、2000→3000 粉），制造「下一集」。")
    A("3. **负评转选题**：「投流成本太高」这类质疑单发一条统一解释，把评论区问题变成第二天主帖。")
    A("")
    A("**不要照抄**")
    A("1. **吹到被平台注意到的量级**：「一天消耗不了一亿 token 别跟我说话」这类表达，短期涨粉、长期招风险。")
    A("2. **灰色扩张**：11-06 公开「租一批快手号，按月租，一个人可以注册两个」——这类操作会把账号体系暴露在封禁面上，"
      "他本人 11-17 就在担心「怕号给封了」。")
    A("")
    A("---")
    A("")
    A("生成脚本：`_工具/build_moments_archive.py`（朋友圈）＋ 本脚本；原始 OCR 块 `_raw/ocr_cache/blocks.json`；"
      "截图原件在 `C:\\Users\\xyh\\.rn-ops\\moments\\`，不入库。")

    OUT_MD.write_text("\n".join(L), encoding="utf-8")
    print(f"写出 {len(rows)} 行 -> {OUT_MD}")
    print(json.dumps(stat, ensure_ascii=False, indent=1)[:1200])


if __name__ == "__main__":
    main()
