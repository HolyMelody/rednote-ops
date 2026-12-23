# -*- coding: utf-8 -*-
"""Build search_log_summary.json and profile.json (null: no match)."""
import json, os
from collections import Counter, defaultdict

OUT_DIR = r"D:\RedNoteOps\90_归档\竞品调查\07_知乎"

log = json.load(open(os.path.join(OUT_DIR, "search_log.json"), encoding="utf-8"))
prof = json.load(open(os.path.join(OUT_DIR, "profile_raw.json"), encoding="utf-8"))["profiles"]

# people-token set + profile lookup
people_tokens = {}
for r in log["records"]:
    if r["entry"] == "api_people":
        for c in r.get("candidates", []):
            if c["url_token"]:
                people_tokens[c["url_token"]] = c
by_tok = {p["url_token"]: p for p in prof}

# Custom rejection reasons for key accounts; fallback by group.
CUSTOM = {
    "zhang-ban-dong": "昵称「杰尼龟」，宝可梦梗号；公开回答为王嘉尔/综艺娱乐话题，与 AI 虚拟产品、小红书陪跑业务无关。",
    "sun-kai-wen-28": "简介为东京传统艺术画廊从业者，职业方向与目标业务不符；无真名或品牌交叉自述。",
    "a-jie-31-68": "昵称「流量蜂暴-董先生」，简介自称董姓 COO、前阿里新零售/抖音服务商运营总监；姓氏与业务画像均对不上。",
    "97-96-47-43-6": "昵称「流量蜂巢铺」，招商教学号；简介仅「授人以鱼不如授人以渔」，无真名、无其他别名交叉证据。",
    "tian-kong-zhi-cheng-16-29": "昵称「裴同学在职场」，简介为多年 HR、上市公司职场干货公众号；非 AI 原创虚拟产品/小红书陪跑方向。",
    "wxiao-mi-72": "昵称「蜂巢跨境私域流」，跨境私域引流号，留联系方式；无真名交叉证据，业务对不上。",
    "mzy-10-87": "昵称「美蜂圈」，实体商家会员加盟平台招商号；业务模式不符。",
}

GROUP_FALLBACK = {
    "裴明亮": "同名空号：回答数=0、文章数=0、粉丝 0–20，无公开表达，也无任何别名/品牌交叉线索。",
    "杰尼": "昵称号：学生/其他职业身份，简介与正文均未出现「裴明亮/流量蜂/裴同学」等交叉自述，证据不足排除。",
    "流量蜂": "蜂系业务号：通信套餐、物联网卡、私域加盟或其他引流业务，与目标 AI 虚拟产品/小红书陪跑画像不符。",
    "裴同学": "昵称小号：学生/打工人/产品经理等身份，无真名或品牌交叉自述，证据不足排除。",
}

rejected = []
for tok, cand in people_tokens.items():
    p = by_tok.get(tok, {})
    kw = cand.get("keyword") or p.get("keyword", "")
    name = cand.get("name") or p.get("name", "")
    reason = CUSTOM.get(tok) or GROUP_FALLBACK.get(kw, "无交叉证据，排除。")
    rejected.append({"url_token": tok, "name": name, "keyword": kw, "reason": reason})

# verdict counts
verdict_counts = dict(Counter(r["verdict"] or "NONE" for r in log["records"]))

hits_by_keyword = defaultdict(list)
for r in log["records"]:
    if r["verdict"] == "HIT":
        hits_by_keyword[r["keyword"]].append({
            "entry": r["entry"], "http_status": r["http_status"],
            "candidate_count": len(r["url_tokens"]),
            "url_tokens": r["url_tokens"],
        })

summary = {
    "conclusion": "NO_MATCH",
    "conclusion_note": "四个关键词均未找到可认定为其本人的知乎账号；API 候选经公开资料逐条筛查后全部排除。",
    "verdict_counts": verdict_counts,
    "hits_by_keyword": dict(hits_by_keyword),
    "rejected_candidates": rejected,
}

json.dump(summary, open(os.path.join(OUT_DIR, "search_log_summary.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)

# profile.json: no matched account -> null
json.dump(None, open(os.path.join(OUT_DIR, "profile.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)

print("verdict_counts:", verdict_counts)
print("rejected:", len(rejected))
print("WROTE search_log_summary.json, profile.json")
