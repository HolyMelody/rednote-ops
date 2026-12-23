# -*- coding: utf-8 -*-
"""Write NOT_FOUND.md from real search_log records."""
import json, os

OUT_DIR = r"D:\RedNoteOps\90_归档\竞品调查\07_知乎"
log = json.load(open(os.path.join(OUT_DIR, "search_log.json"), encoding="utf-8"))
recs = log["records"]

from collections import Counter
counts = Counter(r["verdict"] or "NONE" for r in recs)

ENTRY_LABEL = {
    "html_people": "HTML 人物搜索",
    "html_content": "HTML 内容搜索",
    "api_people": "API 人物搜索",
    "api_content": "API 内容搜索",
}

lines = []
lines.append("# 知乎竞品账号检索 — 未命中说明（NOT_FOUND）\n")
lines.append("## 一、结论\n")
lines.append("**NO_MATCH**：四个关键词（裴明亮、杰尼、流量蜂、裴同学）均未检索到可认定为其本人的知乎账号。\n")
lines.append("本结论不是 NO_RESULT（并非“知乎上完全没有相关内容”），也不是 AUTH_INVALID（登录态未失效）；"
             "而是 API 返回的候选经公开资料逐条筛查后，全部为同名人、梗号、其他职业或其他业务账号，"
             "没有任何一条具备真名、昵称、品牌三者可核验的交叉证据。\n")

lines.append("## 二、检索入口与真实 HTTP 状态\n")
lines.append("| 关键词 | 入口 | HTTP 状态 | verdict | 候选数 | 备注 |")
lines.append("|---|---|---|---|---|---|")
for r in recs:
    note = ""
    if r["verdict"] == "RISK_BLOCKED":
        note = "html 挑战页，body 带 zh-zse-ck 风控标记"
    elif r["verdict"] == "HIT":
        note = "API 200 返回候选，经人工核验排除"
    lines.append(f"| {r['keyword']} | {ENTRY_LABEL[r['entry']]}（{r['entry']}） "
                 f"| {r['http_status']} | {r['verdict']} | {len(r['url_tokens'])} | {note} |")

lines.append("\n## 三、verdict 分布\n")
lines.append(f"- RISK_BLOCKED：**{counts.get('RISK_BLOCKED', 0)}** 条 —— 全部为 HTML 搜索页（html_people / html_content），"
             f"HTTP 403，返回 zh-zse-ck 风控挑战页，未尝试绕过。")
lines.append(f"- HIT：**{counts.get('HIT', 0)}** 条 —— 全部为 API 搜索（api_people / api_content），HTTP 200；"
             f"返回的候选经公开资料核验为同名人/无关账号，已逐条排除（见 search_log_summary.json 的 rejected_candidates）。")
lines.append(f"- NO_RESULT：**{counts.get('NO_RESULT', 0)}** 条。")
lines.append(f"- AUTH_INVALID：**{counts.get('AUTH_INVALID', 0)}** 条。\n")

lines.append("## 四、为什么不是他（排除判据）\n")
lines.append("### 1. 裴明亮（真名线索）")
lines.append("- people 搜索返回 7 个同名账号（pei-ming-liang-24 / 41 / 66 / 74 / 84、63-92-79-93、pei-li-zhong）。")
lines.append("- 公开资料：回答数=0、文章数=0、粉丝 0–20，均为空号/沉睡号，无公开表达，也无「杰尼」「流量蜂」「裴同学」等别名或品牌交叉线索。不能算命中。\n")

lines.append("### 2. 杰尼（QQ 昵称线索）")
lines.append("- `zhang-ban-dong`（昵称「杰尼龟」）：宝可梦梗号，公开回答集中在王嘉尔、综艺娱乐话题，与目标业务无关。")
lines.append("- `sun-kai-wen-28`（昵称「杰尼」）：简介为东京传统艺术画廊从业者，职业方向不符，无真名交叉自述。")
lines.append("- 其余「杰尼/杰尼杰尼」昵称号：学生、芯片设计、生物医学工程、高校学生等身份，简介与正文均未出现真名或品牌交叉自述，证据不足排除。\n")

lines.append("### 3. 流量蜂（业务/品牌线索）")
lines.append("- `a-jie-31-68`（昵称「流量蜂暴-董先生」）：简介自称董姓 COO、前阿里新零售运营总监、前抖音 top1 服务商运营总监；姓氏与业务画像均对不上。")
lines.append("- `97-96-47-43-6`（昵称「流量蜂巢铺」）：招商教学号，简介仅「授人以鱼不如授人以渔」，无真名、无别名交叉证据。")
lines.append("- 其余蜂系账号：通信套餐、物联网卡、私域加盟、跨境引流等业务，与 AI 原创虚拟产品/小红书陪跑画像不符。\n")

lines.append("### 4. 裴同学（昵称线索）")
lines.append("- `tian-kong-zhi-cheng-16-29`（昵称「裴同学在职场」）：简介为多年 HR、上市公司职场干货公众号，方向是职场/团队管理，非 AI 虚拟产品、小红书陪跑。")
lines.append("- 其余「裴同学」小号：高中生、打工人、产品经理、大学生（金融工程）等身份，无真名或品牌交叉自述，证据不足排除。\n")

lines.append("## 五、检索限制说明\n")
lines.append("- 知乎 API 普遍要求 x-zst-81 / x-zst-82 等签名头；本次**未做签名逆向**，未伪造签名。")
lines.append("- HTML 搜索页被风控 403（zh-zse-ck 挑战页），未换 UA、未换 IP、未绕过验证码。")
lines.append("- 因此本次能做到的范围是：**API 候选筛查 + 公开资料人工排除**；无法据此确认对方是否在知乎开设过账号，也无法排除其使用未被这四个关键词覆盖的昵称/笔名活动。")
lines.append("- 本次仅采集公开表达内容；未采集、未推断私人生活信息，未作性格或私德评断。\n")

lines.append("## 六、产物清单\n")
lines.append("- `search_log.json`：四关键词 × 四入口的逐条请求记录（状态码、body_head_300、verdict、verdict_reason、候选 url_token）。")
lines.append("- `search_log_summary.json`：verdict_counts、hits_by_keyword、rejected_candidates 汇总。")
lines.append("- `profile.json`：未命中，记为 null。")
lines.append("- `answers.json` / `articles.json`：未命中，空数组。")
lines.append("- `_false_positive_杰尼龟_answers.json` / `_false_positive_articles.json`：筛查阶段误挂在无关账号名下的原始备查数据，**已确认非目标本人**，不并入正式档案。")

open(os.path.join(OUT_DIR, "NOT_FOUND.md"), "w", encoding="utf-8").write("\n".join(lines))
print("WROTE NOT_FOUND.md")
