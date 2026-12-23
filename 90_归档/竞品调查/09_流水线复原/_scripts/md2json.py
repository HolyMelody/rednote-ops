# -*- coding: utf-8 -*-
"""把 12 行工序表转成机读 json 底稿"""
import json, csv, io, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "_push", "table.md")

lines = [l.rstrip("\n") for l in open(SRC, encoding="utf-8") if l.strip()]
rows = []
for line in lines[2:]:
    cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
    if len(cells) != 8:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
    rows.append({
        "seq": int(cells[0]),
        "step": cells[1],
        "input": cells[2],
        "tool_or_model": cells[3],
        "output_and_naming": cells[4],
        "evidence": cells[5],
        "our_alternative": cells[6],
        "blocker": cells[7],
    })

payload = {
    "title": "流量蜂端到端流水线复原 · 12 道工序",
    "baseline_date": "2026-12-23",
    "source_doc": "https://my.feishu.cn/docx/QrU0dKyLvoAejbxKPkqcURVUnpf",
    "doc_section": "六、流水线复原（6.1 端到端工序表）",
    "field_spec": ["seq", "step", "input", "tool_or_model", "output_and_naming", "evidence", "our_alternative", "blocker"],
    "steps": rows,
    "three_questions": {
        "capacity_bottleneck": {
            "answer": "瓶颈在账号与发布端，不在 AI 生成端",
            "numbers": {
                "single_shop_monthly_gmv_yuan": 12333,
                "twenty_shops_monthly_gmv_yuan": 246660,
                "ops_headcount_derived": 6.67,
                "daily_orders": 103,
                "avg_order_value_yuan": 11.94,
                "claimed_tokens_per_day": "20 亿",
                "token_overstatement_factor": "6.67~100 倍",
                "note_sample_rate_pct": 37.97,
                "account_sample_rate_pct": 45.65,
            },
            "note": "42 篇为采样（92 篇发布），裴号 30/79=38%；20 亿/天 在 1–8 并发、窗口串行的架构下无落点",
        },
        "real_barrier_vs_grunt": {
            "barriers": ["内容与话术（不可复制）", "流程拆解与 AI 调度（skill 化）", "选题有数据源（聚光取词）"],
            "grunt": ["采集抓包与去重", "PPT 排版与封面批量出图", "多平台发布排程", "客服与私域跟进"],
        },
        "minimal_five_steps": [
            "选题：站内搜索词 + 千帆榜词，落本地关键词库",
            "对标：在售<100 蓝海、粉丝<2000、近 7 天笔记≥30 赞 三条筛子",
            "原创：三阶段 + 八条红线（知识不编、每块有出处、填充率≥80%）",
            "排版封面：模板化出片，封面 3:4、主图 3 张",
            "发布履约：先手动发布 + 表内台账，跑通再谈自动化",
        ],
    },
    "sources": {
        "mirror_root": "D:/RedNoteOps/30_数据/竞品仓库镜像/",
        "wechat_articles": "D:/RedNoteOps/90_归档/竞品调查/03_公众号抓取/正文/001…004*.md",
        "client_reverse": "D:/RedNoteOps/90_归档/竞品调查/08_客户端逆向/_work/",
        "company_and_email": "D:/RedNoteOps/90_归档/竞品调查/10_公司与邮箱/公司与邮箱.md",
        "calendar": "D:/RedNoteOps/40_成品/选品日历/",
    },
}

out = os.path.join(BASE, "流水线复原.json")
json.dump(payload, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(out, len(rows), "steps")
