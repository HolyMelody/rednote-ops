# -*- coding: utf-8 -*-
"""选题库：41 条 B站标题 + 42 条小红书笔记标题的词频、主题分布与母题换皮次数。"""
import json, os, re, collections

BILI = r"D:\RedNoteOps\30_数据\人物素材\_raw\bili_videos_raw.json"
XHS = r"D:\RedNoteOps\90_归档\竞品调查\04_小红书\notes.json"
OUT_MD = r"D:\RedNoteOps\30_数据\人物素材\选题库_词频与主题分布.md"
OUT_JSON = r"D:\RedNoteOps\30_数据\人物素材\_raw\选题库.json"

bili = json.load(open(BILI, encoding="utf-8"))["videos"]
xhs = json.load(open(XHS, encoding="utf-8"))["notes"]

items = []
for v in bili:
    items.append({"平台": "B站", "title": v["title"], "date": v["created"], "bvid": v.get("bvid"), "play": v.get("play")})
for n in xhs:
    items.append({"平台": "小红书", "title": n["title"], "date": n.get("publish_date"), "account": n.get("account"), "likes": n.get("likes"), "type": n.get("type")})

STOP = set("的了和是在我你他她它我们你们大家一个这个那个什么怎么为什么可以就是还是不是有没有自己觉得真的其实已经因为所以但是如果这样那样".split())
STOP |= {"视频", "分享", "一次", "今天", "现在"}

def grams(t):
    zh = re.sub(r"[^\u4e00-\u9fa5]+", " ", t)
    out = []
    for seg in zh.split():
        for n in (2, 3, 4):
            for i in range(len(seg) - n + 1):
                g = seg[i:i + n]
                if g in STOP:
                    continue
                out.append(g)
    return out

counter = collections.Counter()
for it in items:
    counter.update(set(grams(it["title"])))
top_grams = [(g, c) for g, c in counter.most_common(120) if c >= 2][:45]

def bucket(t):
    if "双字幕" in t or "中配" in t:
        return "计算机基础课（搬运+中配）"
    if "打卡网站" in t or "Flask" in t:
        return "项目实战（Flask 打卡网站）"
    if "Arduino" in t or "LED" in t or "星轨" in t or "延时" in t:
        return "硬件与拍摄"
    if "鬼畜" in t or "Flash" in t or "猫和老鼠" in t:
        return "鬼畜/动画"
    if any(k in t for k in ["AI", "Agent", "MCP", "DeepSeek", "Harness", "Codex", "Claude", "大模型"]):
        return "AI 工具与概念"
    if any(k in t for k in ["Go", "NodeJS", "JS", "Python", "C语言", "类型", "NativeScript", "Vue", "Electron", "后端", "前端"]):
        return "编程语言与技术栈"
    if any(k in t for k in ["卖", "单", "资料", "选品", "副业", "变现", "笔记", "涨粉", "虚拟", "PPT", "模板", "测试"]):
        return "虚拟资料与变现选题"
    if any(k in t for k in ["失业", "Fullstack", "就业", "路线", "善后", "学习"]):
        return "职业与成长"
    return "生活与其他"

for it in items:
    it["主题"] = bucket(it["title"])

buckets = collections.OrderedDict()
for it in items:
    buckets.setdefault(it["主题"], []).append(it)

# 母题换皮：括号系列
series = collections.Counter()
for it in items:
    m = re.match(r"^[【\[]([^】\]]+)[】\]]", it["title"])
    if m:
        series[m.group(1)] += 1

# 小红书「X 卖了 N 单」句式
sell_pattern = [it for it in items if re.search(r"卖了|卖\d|单|杀疯", it["title"])]

lines = []
lines.append("# 选题库：83 条标题的词频、主题分布与母题换皮\n")
lines.append("> 数据：B站 41 条投稿标题（2020-12 ~ 2026-12）＋ 小红书 42 条笔记标题（3 个号，2025-12 ~ 2026-12）。共 %d 条。\n" % len(items))
lines.append("## 一、主题分布\n")
lines.append("| 主题 | 条数 | 占比 | 代表标题 |")
lines.append("|-|-|-|-|")
for k, v in sorted(buckets.items(), key=lambda x: -len(x[1])):
    ex = "；".join(x["title"][:28] for x in v[:3])
    lines.append("| %s | %d | %.0f%% | %s |" % (k, len(v), 100.0 * len(v) / len(items), ex))
lines.append("")
lines.append("## 二、母题换皮\n")
lines.append("### 括号系列（B站）\n")
lines.append("| 系列名 | 次数 |")
lines.append("|-|-|")
for k, c in series.most_common():
    lines.append("| %s | %d |" % (k, c))
lines.append("")
lines.append("### 「卖了 N 单」句式（小红书，共 %d 条）\n" % len(sell_pattern))
for it in sell_pattern:
    lines.append("- [%s] %s（%s，赞 %s）" % (it["平台"], it["title"], it.get("date"), it.get("likes", it.get("play"))))
lines.append("")
lines.append("## 三、高频词（2–4 字 n-gram，出现 ≥2 次）\n")
lines.append("| 词 | 次数 |")
lines.append("|-|-|")
for g, c in top_grams:
    lines.append("| %s | %d |" % (g, c))
lines.append("")
lines.append("## 四、逐条清单\n")
lines.append("| 平台 | 日期 | 主题 | 标题 |")
lines.append("|-|-|-|-|")
for it in sorted(items, key=lambda x: str(x.get("date")), reverse=True):
    d = it.get("date")
    if isinstance(d, int):
        import datetime
        d = datetime.datetime.fromtimestamp(d).strftime("%Y-%m-%d")
    lines.append("| %s | %s | %s | %s |" % (it["平台"], d, it["主题"], it["title"]))

os.makedirs(os.path.dirname(OUT_MD), exist_ok=True)
open(OUT_MD, "w", encoding="utf-8").write("\n".join(lines) + "\n")
json.dump({"items": items, "buckets": {k: len(v) for k, v in buckets.items()}, "series": series.most_common(), "top_grams": top_grams},
          open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("items", len(items))
for k, v in sorted(buckets.items(), key=lambda x: -len(x[1])):
    print("%-24s %d" % (k, len(v)))
print("series", series.most_common())
print("sell", len(sell_pattern))
print("saved", OUT_MD)
