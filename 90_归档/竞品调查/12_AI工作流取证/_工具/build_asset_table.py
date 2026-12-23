# -*- coding: utf-8 -*-
"""由 repo_assets.json 生成《提示词与工作流资产表.md》。
用途判断/能抄什么为人工判读（依据各仓 SKILL.md 与 README），路径/行数/哈希取自扫描 JSON。
"""
import json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = json.load(open(os.path.join(BASE, "02_竞品仓库资产", "repo_assets.json"), encoding="utf-8"))

JUDGE = {
 "ai-content-image": ("AI 配图规划 Skill：公众号/小红书头图、正文插图、轮播图文；先读长期记忆再判平台，最终图只走 image_gen，不做网络搜图。",
   "配图触发词入口设计；长期记忆 memory.md 写法；「平台→画面→文字」的规划顺序。"),
 "ai-project-template": ("AI 协作工程模板：AGENTS.md 为唯一权威入口，CLAUDE/CODEX/GEMINI 各写角色细则；docs/templates 下任务/验收/评审/需求模板。",
   "多 agent 角色约定分层；任务模式声明（只梳理/修改等）；需求—验收—评审清单模板。"),
 "content-creator": ("内容创作全流程 Skill：选题/素材/大纲/写作/润色/Markdown 排版，覆盖小红书、公众号、短视频、朋友圈；12 篇 references 规范。",
   "选题到排版的流程拆分；分平台写作规范的文件结构。"),
 "feishu-xhs-field-shortcu": ("飞书多维表格字段捷径（TypeScript，src/index.ts 1075 行）：一键生成小红书笔记发布二维码，扫码在 APP 完成发布；非提示词资产。",
   "标题自动截 20 字、# 分隔标签解析、图文/视频字段映射；发布链路靠飞书捷径扫码。"),
 "jiaofu-ziliaobao-skill": ("教辅资料包 Skill（本批最重资产之一）：资料→AI 原创虚拟资料产品（Word 精排+PDF / A4 手写风笔记）；4 个 SKILL 入口、8 规范参考、15 提示词模板、24 版式模板 JSON、19 工作流脚本；脚本仅读取本地 .claude.json 的 mcpServers 配置接可选 PaddleOCR，非 MCP 服务端。",
   "资料包目录结构；主图/手写笔记/考点答题模板体系；取材/文风/视觉规范；检查词表与排版参数配置。"),
 "juguang-keyword-topic-planner": ("聚光关键词获客选题库 Skill：合并关键词表→选题库/HTML 报告/长期记忆；4 篇规范 + 1 脚本。",
   "关键词分层方法；选题评分规则；报告模板结构。"),
 "liuliangfeng-app-releases": ("Release 分发说明仓，仅 README 28 行；无可执行提示词资产。",
   "版本发布记录口径（无）。"),
 "my-site": ("个人静态站点（HTML/CSS/JS），非提示词资产。", "展示页，无可抄提示词流程。"),
 "ppt-skill-v3-codex-editable": ("PPT Skill v3（Codex 可编辑路线）：阶段 0–4 出图片版 PPT + 逐字稿/教案；29 规范参考、71 工作流脚本、1 Agent 配置、AGENTS 约定。",
   "阶段化 PPT 流水线；主控决策/防漂移/恢复协议；封面与图片风格提示词规范；QA/doctor 审查规则；动画编排脚本。"),
 "ppt-skill-v4-editable": ("PPT Skill v4（直出可编辑 PPTX 路线）：原生文字/形状/表格/图表，点击出答案、过渡动画、逐字稿教案；覆盖 K12、答辩/汇报、医护四类场景；16 规范、33 脚本、4 系统提示词。",
   "场景—版式—主题体系；内容 schema；反馈规则；动画/转场规范；模板模式。"),
 "secondary-knowledge-base": ("二创知识库/资料包 Skill：素材→知识库产品；11 规范 + 5 脚本 + Agent 配置；含版权与素材边界规范。",
   "阶段 0–1 素材接收与补充判断；PDF 排版/视觉系统；版权边界写法。"),
 "short-video-skill": ("短视频创作 Skill：口播文案/润色/改写/对标拆解/素材整合/爆款标题；2 规范 + Agent 配置。",
   "脚本—文案—标题流程；对标拆解框架。"),
 "xhs-notes-skill": ("小红书商品笔记 Skill：PPT/资料包→可发布笔记（封面+层图+标题+正文+10 标签），可传飞书表，或经「流量蜂 MCP」存工作台草稿箱；5 SKILL、17 规范、15 脚本、2 配置。",
   "资料/PPT 双路线笔记生成；标签三层结构；飞书四字段上传；MCP 草稿箱链路（查重→建草稿→传图→排序→回读）。"),
 "xhs-selection-platform": ("选品平台后端（310 个 py）：采集/评论/榜单/监控/选品/工作台；1 选品入口 SKILL、5 规范。提交者 yinsheng97613-stack（11 提交）+ yinsheng508-byte（6 提交）。",
   "选品评分方法；榜单监控口径；工作台任务状态机。平台后端源码非提示词资产。"),
 "xiaohongshu-xuanpin-skill": ("虚拟产品选品 Skill（三子技能：选品研究/调研/分析）：深度调研→五维评分→候选清单；4 规范。",
   "选品调研来源清单；评分维度；可搜索关键词包产出。"),
}

TYPE_ORDER = ["SKILL主控", "系统提示词", "Agent配置", "规范参考", "提示词模板",
              "版式模板JSON", "工作流源码", "配置词表", "README", "站点前端"]

lines = []
A = lines.append
A("# 提示词与工作流资产表 · 15 个竞品仓库镜像")
A("")
A("> 取证日：2026-12-23（CST）。镜像根目录：`D:\\RedNoteOps\\30_数据\\竞品仓库镜像\\`（15 仓，`_meta/inventory.csv`）。")
A("> 扫描口径：只读遍历，剔除 node_modules/.git/字体/效果图/输出产物；每条含路径、行数、SHA256 前 10 位、首段摘录。机读清单：`repo_assets.json`。")
A("")
A("## 归属判据（写准，不记在裴头上）")
A("")
A("- 15 仓远程均为 `github.com/yinsheng508-byte/*`（见 `_meta/clone.log`）。git 提交作者为尹胜一侧账号族：`yinxinhe`、`yinsheng508-byte`，邮箱 `yinsheng508@gmail.com`；`xhs-selection-platform` 另有 `yinsheng97613-stack`（邮箱 `yinsheng97613@gmail.com`）11 提交。")
A("- 按 08_客户端逆向结论：`yinsheng508@gmail.com` 对应开发者身份，与工商股东「尹胜」记 `probable`；`yinxinhe` 疑对应小红书号「尹星河 Ai 虚拟版」。**这些仓库是流量蜂工具链一侧提交，不是裴明亮提交；裴明亮为持股 19% 的股东之一（08 报告 §6）。**")
A("- 镜像仓内**未检出独立 MCP server 源码**：仅 `jiaofu-ziliaobao-skill/.skill/scripts/run.py` 读取本地 `.claude.json` 的 `mcpServers` 配置（可选 PaddleOCR）；`xhs-notes-skill` 的 `upload-workbench` 是 MCP **客户端**入口（调流量蜂工作台草稿箱）。自建 MCP 服务端 `127.0.0.1:17321` 的证据在客户端 asar，复用自 08，见 `./客户端AI链路复用.md`。")
A("")
A("## 一、仓库总览")
A("")
A("| 仓库 | HEAD | 提交作者（提交数） | 资产数 | 类型分布 |")
A("|---|---|---|---|---|")
for r in DATA["repos"]:
    auth = "；".join("%s×%d" % (a["name"], a["commits"]) for a in r["authors"] if "commits" in a)
    bt = "，".join("%s:%d" % (k, v) for k, v in sorted(r["by_type"].items(), key=lambda kv: -kv[1]))
    A("| `%s` | `%s` | %s | %d | %s |" % (r["repo"], r["head"][:8], auth, r["asset_count"], bt))
A("")
A("## 二、资产明细")
A("")

for r in DATA["repos"]:
    purpose, borrow = JUDGE[r["repo"]]
    A("### `%s`" % r["repo"])
    A("")
    A("- **用途判断**：%s" % purpose)
    A("- **能抄什么**：%s" % borrow)
    A("")
    A("| 文件路径 | 资产类型 | 行数 | SHA256(10) | 关键片段（首段摘录） |")
    A("|---|---|---|---|---|")
    assets = sorted(r["assets"], key=lambda a: (TYPE_ORDER.index(a["type"]) if a["type"] in TYPE_ORDER else 99, a["path"]))
    for a in assets:
        excerpt = a["excerpt"].replace("|", "\\|").replace("\n", " ")[:120]
        A("| `%s` | %s | %d | `%s` | %s |" % (a["path"], a["type"], a["lines"], a["sha256_10"], excerpt))
    A("")

A("## 三、MCP / 服务端源码核查记录")
A("")
A("| 仓库 | 依赖清单命中 | 源码命中 | 结论 |")
A("|---|---|---|---|")
for r in DATA["repos"]:
    notes = "；".join(r["mcp_notes"]) if r["mcp_notes"] else "无"
    concl = "无独立 MCP server" if not r["mcp_notes"] else "见备注（客户端配置读取 / 客户端入口，非服务端）"
    A("| `%s` | %s | — | %s |" % (r["repo"], notes, concl))
A("")
A("## 四、未取到 / 受限项")
A("")
A("- 各 Skill 的提示词原件、模板成品文件是否在仓内完整：以本表路径为准；仓外私域交付物（评论区「打 ppt 索取」类）公开侧取不到。")
A("- 仓库 license：`_meta/inventory.csv` 全部标 NONE；未发现授权文件。")
A("- `xhs-selection-platform` 310 个 py 为平台后端实现，本表仅按资产类型计数，未逐行审计；其选品评分口径见 `references/scoring-methodology.md`。")

out = os.path.join(BASE, "02_竞品仓库资产", "提示词与工作流资产表.md")
open(out, "w", encoding="utf-8").write("\n".join(lines))
print("->", out, "rows:", sum(r["asset_count"] for r in DATA["repos"]))
