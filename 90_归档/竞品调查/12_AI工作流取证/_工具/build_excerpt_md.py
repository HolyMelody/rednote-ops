# -*- coding: utf-8 -*-
"""由 rescan_hits.json 生成《四平台AI相关原文摘录.md》。
每条带：平台 + 日期 + 文件名/条目ID + 命中词 + 原文逐字片段。
另补一条人工复核的工位照编辑器证据（Antigravity，用户亲认 2026-12-23）。
"""
import json, os, datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = json.load(open(os.path.join(BASE, "03_跨平台关键词回扫", "rescan_hits.json"), encoding="utf-8"))

PLAT_ORDER = ["公众号", "小红书", "QQ空间", "朋友圈"]
PLAT_TITLE = {
    "公众号": "一、公众号（4 篇全文，articles.json 共 7 条，3 条正文 NOT_FOUND）",
    "小红书": "二、小红书（notes.json 42 条；详情文件 40 份，2 条仅标题/标签可扫）",
    "QQ空间": "三、QQ 空间（feeds.json 902 条）",
    "朋友圈": "四、朋友圈（营销节奏.json 59 条 OCR 记录）",
}

L = []
A = L.append
A("# 四平台 AI 相关原文摘录")
A("")
A("> 取证日：2026-12-23（CST）。回扫工具：`_工具/rescan_keywords.py`；机读命中：`rescan_hits.json`。")
A("> 关键词集：codex / chatgpt / claude / gemini / cursor / antigravity / mcp / token / skill / 提示词 / prompt / 工作流 / 自动化 / 智能体 / agent / 一键 / 批量 / deepseek / 即梦 / 豆包 / 千问 / gpt / 数字人 / 模型 / ai。")
A("> 口径：片段为原文逐字截取（… 表示前后有省略）；金额、单量均为本人自述，非审计数据。账号归属按 notes.json 的 account 字段标注。")
A("")
A("## 命中统计（按平台）")
A("")
A("| 平台 | 命中条数 | 源条目数 |")
A("|---|---|---|")
SC = DATA["source_counts"]
src_map = {"公众号": SC["公众号_articles"], "小红书": SC["小红书_notes"],
           "QQ空间": SC["QQ空间_feeds"], "朋友圈": SC["朋友圈_records"]}
for p in PLAT_ORDER:
    A("| %s | %d | %d |" % (p, DATA["hit_counts_by_platform"].get(p, 0), src_map[p]))
A("")

for p in PLAT_ORDER:
    A("## %s" % PLAT_TITLE[p])
    A("")
    hits = [h for h in DATA["hits"] if h["platform"] == p]
    if not hits:
        A("（无命中）")
        A("")
        continue
    for i, h in enumerate(hits, 1):
        A("### %s-%02d · %s" % (p, i, h["date"] or "无日期"))
        A("")
        A("- **条目/文件**：`%s`%s" % (h["source_file"], ("（" + h["entry_id"] + "）") if h["entry_id"] else ""))
        if h.get("note"):
            A("- **备注**：%s" % h["note"])
        A("- **命中词**：%s" % "、".join(h["keywords"]))
        A("- **原文逐字**：> %s" % h["excerpt"].replace("\n", " "))
        A("")

# 人工复核补录：2026-12-23 工位照编辑器（Antigravity）
A("## 五、人工复核补录（关键词未直接命中，证据来自截图 OCR 复核）")
A("")
A("### 朋友圈-补录 · 2026-12-23 · 工位照编辑器：Google Antigravity（AI IDE）")
A("")
A("- **条目/文件**：`人物素材\\朋友圈\\2026-12-23_寒假教辅新店1.3万.md`（原图 `2026-12-23\\2026-12-23_寒假教辅新店1.3万.webp`，SHA256 `423466700BAAD5608150818CEBF2F94E41A7A45CAB7DF53B7B677A93A52DA0E3`）")
A("- **备注**：左下工位照显示器为 **Google Antigravity（AI IDE）** 编辑器界面，旁为小红书页面；**非 VS Code**（2026-12-23 用户亲自辨认）。")
A("- **判读**：这不是画面细节——说明他日常就住在 AI IDE 里写活儿，AI 编程工具对他是工作台而非辅助插件。此条归入「他怎么用 AI」章的工具清单。")
A("- **原文逐字（OCR 复核）**：> 「这段时间，团队也快把教辅类产品做完了，接下来准备把重心放到PPT赛道上。」")
A("")

A("## 六、NOT_FOUND / 取不到项")
A("")
for m in DATA["missing"]:
    A("- **[%s] %s**（ID `%s`）：%s" % (m["platform"], m["title"], m["entry_id"], m["reason"]))
A("- **小红书**：2 条笔记无详情文件（`69492138000000001b022c36`、`694900a1000000000d035f75`），仅 notes.json 标题/标签/摘要可扫，正文 NOT_FOUND。")
A("- **QQ 空间**：现有档案「技术/AI分享」类目 12 条（`QQ空间_内容清单.md`），其中 4 条为 2026 年前的工作生活动态、与 AI 工具无关；关键词命中 9 条已在第三节列出，两套口径并存，不互相替代。")
A("- **朋友圈**：59 条为 OCR 记录，后台截图中的销售额/订单数字翻拍模糊、不可读，未逐项核读。")

out = os.path.join(BASE, "03_跨平台关键词回扫", "四平台AI相关原文摘录.md")
open(out, "w", encoding="utf-8").write("\n".join(L))
print("->", out, "hits:", DATA["total_hits"])
