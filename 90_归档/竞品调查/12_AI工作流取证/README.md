# 12_AI工作流取证 · 取证包索引与复核说明

> 章节用途：《裴明亮人物档案》「他怎么用 AI」章证据包。
> 取证日：2026-12-23（CST）。对象身份：裴明亮（对外「裴同学」），B 站真号 mid 400287229「裴同学聊赚钱」（身份已由用户亲验，本包不重复比对）。
> 纪律：AI 相关结论一律四件套——动作 + 工具 + 证据（文件名/URL）+ 日期；无证据的进「推测」小节并标注；引用原话带日期；取不到照写「取不到」，不估算。

## 一、交付清单（绝对路径）

### 1. B 站全额 ASR（两条投稿，本人侧一手证据）

| 产物 | 路径 |
|---|---|
| 主视频逐段稿（带时间戳） | `D:\RedNoteOps\90_归档\竞品调查\11_B站真号\BV1qgWc6ZEcv_ASR.md` |
| 主视频流程拆解表 | `D:\RedNoteOps\90_归档\竞品调查\11_B站真号\BV1qgWc6ZEcv_操作步骤拆解.md` |
| 次视频逐段稿 | `D:\RedNoteOps\90_归档\竞品调查\11_B站真号\BV1XkJC6wEZ4_ASR.md` |
| 主视频机读 ASR 段稿 / 全文 | `D:\RedNoteOps\90_归档\竞品调查\12_AI工作流取证\01_B站ASR\asr\BV1qgWc6ZEcv.json`、`BV1qgWc6ZEcv_meta.json`、`..\BV1qgWc6ZEcv_逐段文字稿.md`、`..\BV1qgWc6ZEcv_全文.txt` |
| 次视频机读 ASR 段稿 / 全文 | `D:\RedNoteOps\90_归档\竞品调查\12_AI工作流取证\01_B站ASR\asr\BV1XkJC6wEZ4.json`、`BV1XkJC6wEZ4_meta.json`、`..\BV1XkJC6wEZ4_逐段文字稿.md`、`..\BV1XkJC6wEZ4_全文.txt` |
| 原始接口返回 / 音频 / probe | `D:\RedNoteOps\90_归档\竞品调查\12_AI工作流取证\01_B站ASR\raw\`（view / playurl / probe JSON）、`audio\*.mp4` |

- 主视频：`BV1qgWc6ZEcv`《保姆级教程，教会你如何用Codex生成一份高质量PPT》，2026-10-13 11:29:08，接口时长 830s，cid 42697231269；stat：view 7215 / like 113 / reply 64 / favorite 399 / coin 51 / share 22 / danmaku 5。**收藏率 5.5%（399/7215）、点赞率 1.6%（113/7215）**。
- 次视频：`BV1XkJC6wEZ4`《AI原创产品案例：卖1.99的头像，卖了6.4万单》，2026-10-15 11:59:24，接口时长 **409s**（6:49），cid 42755031277；stat：view 169 / like 6 / favorite 3。该条为头像店铺拆解口播，**不是本人工作流演示**。
- 两条官方 CC 字幕均 NOT_FOUND（view 返回 `subtitle.list=[]`），转写全部来自自录音轨 ASR（mediakit-cli `asr-subtitles`，语言 `cmn-Hans-CN`，未人工校对）。

### 2. 竞品仓库提示词与工作流资产表

| 产物 | 路径 |
|---|---|
| 资产表（678 条资产行） | `D:\RedNoteOps\90_归档\竞品调查\12_AI工作流取证\02_竞品仓库资产\提示词与工作流资产表.md` |
| 机读清单（路径/行数/哈希/摘录/作者） | `D:\RedNoteOps\90_归档\竞品调查\12_AI工作流取证\02_竞品仓库资产\repo_assets.json` |

- 扫描根：`D:\RedNoteOps\30_数据\竞品仓库镜像\`（15 仓）。列：仓库 / 文件路径 / 资产类型 / 关键片段 / 用途判断 / 能抄什么。
- **归属判据**：15 仓远程均为 `github.com/yinsheng508-byte/*`；提交作者为尹胜一侧账号族 `yinxinhe` / `yinsheng508-byte`（邮箱 `yinsheng508@gmail.com`）；`xhs-selection-platform` 另有 `yinsheng97613-stack`（`yinsheng97613@gmail.com`）11 提交。这些仓是流量蜂工具链一侧提交，**不是裴明亮提交**；裴为持股 19% 股东之一（08 报告 §6）。
- 镜像仓内**未检出独立 MCP server 源码**；仅一处读取本地 `.claude.json` 的 mcpServers 配置、一处 MCP 客户端入口。自建 MCP 服务端证据在客户端 asar，见第 4 项。

### 3. 四平台关键词回扫

| 产物 | 路径 |
|---|---|
| 原文摘录（按平台分列，逐条带日期/文件/命中词/逐字片段） | `D:\RedNoteOps\90_归档\竞品调查\12_AI工作流取证\03_跨平台关键词回扫\四平台AI相关原文摘录.md` |
| 机读命中结果 | `D:\RedNoteOps\90_归档\竞品调查\12_AI工作流取证\03_跨平台关键词回扫\rescan_hits.json` |

- 关键词集：codex / chatgpt / claude / gemini / cursor / antigravity / mcp / token / skill / 提示词 / prompt / 工作流 / 自动化 / 智能体 / agent / 一键 / 批量 / deepseek / 即梦 / 豆包 / 千问 / gpt / 数字人 / 模型 / ai。

### 4. 客户端 AI 链路（复用 08，未重跑 asar）

| 产物 | 路径 |
|---|---|
| 链路复用一页 | `D:\RedNoteOps\90_归档\竞品调查\12_AI工作流取证\客户端AI链路复用.md` |

- 复用自 `D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\`（`流量蜂客户端逆向与AI流水线拆解.md`、`_work\W5_发布工作台.md`）；要点：本地 MCP `127.0.0.1:17321`（Bearer `lf_mcp_*`，`/mcp`，仅暴露 `publisher.*`）、BitBrowser `127.0.0.1:54345` + CDP 发布、飞书字段捷径幂等键 `requestId + idempotencyKey`、风控识别 `verify_required / risk_detected` → `waiting_manual` 转人工。

### 5. 工具脚本（可复跑，只读扫描）

`D:\RedNoteOps\90_归档\竞品调查\12_AI工作流取证\_工具\`：
`fetch_asr_bili.py`（view/playurl 拉取 + 下载 + probe + ASR 落稿，参数为 bv）、`rescan_keywords.py`（四平台回扫）、`scan_repo_assets.py`（仓资产只读遍历）、`build_asset_table.py`（资产表生成，内置人工判读字典）、`build_excerpt_md.py`（摘录 md 生成）；运行日志 `fetch_asr_run.log`、`fetch_asr_run2.log`。

## 二、计数口径（可回到源文件）

| 平台 | 源条目数 | AI 命中 | 说明 |
|---|---|---|---|
| 公众号 | articles.json 7 条；有全文 4 篇 | 4 | id 5/6/7 正文 NOT_FOUND（见下） |
| 小红书 | notes.json 42 条；详情文件 40 份 | 25 | 2 条缺详情，仅标题/标签/摘要可扫 |
| QQ 空间 | feeds.json 902 条 | 9 | 归档清单另有「技术/AI分享」类目 12 行，其中 4 条为 2026 年前生活工作动态、与 AI 无关；两套口径并存 |
| 朋友圈 | 营销节奏.json 59 条 OCR | 21 | 2026-12-23 新增一条已入档 |
| **合计** | — | **59** | missing 3（公众号正文取不到） |

仓库资产：15 仓，678 条资产行（SKILL主控 / 系统提示词 / Agent配置 / 规范参考 / 提示词模板 / 版式模板JSON / 工作流源码 / 配置词表 / 站点前端 / README）。

## 三、ASR 覆盖率

| 视频 | 接口时长 | 识别时长 | 差额 | 段数 | task_id | 音频字节 |
|---|---|---|---|---|---|---|
| BV1qgWc6ZEcv | 830s | 818.337s | 约 11.7s（开场/结尾静音段） | 412 | `amk-tool-asr-subtitles-2874465445378` | 16,946,762 |
| BV1XkJC6wEZ4 | 409s | 402.03s | 约 7s（首尾静音段） | 260 | `amk-tool-asr-subtitles-3010862832130` | 9,872,463 |

- 无音轨分离/转写失败记录；差额为静音段，非丢句。ASR 未人工校对，同音误写对照见拆解 md 第三节（`workbody/walkbody`、中转站生图模型「以 major 二点五」等工具名存疑，公开侧取不到，不估算）。

## 四、NOT_FOUND / 取不到项（留痕）

1. 公众号 id 5《小红书×AI 虚拟产品｜团队月GMV20w…》、id 6《AI原创产品案例：卖结构化面试资料…》、id 7（10 月 21 日卡片，标题未展开）：正文 NOT_FOUND（源文件无文本/接口未返回，httpStatus=None）。
2. 小红书 `69492138000000001b022c36`、`694900a1000000000d035f75`：详情文件缺失，正文 NOT_FOUND。
3. 视频内提示词全文、Skill 文件本体：视频未公开附件，评论区「打 ppt 索取」属私域引流，公开侧取不到。
4. 朋友圈后台截图销售额/订单数字：翻拍模糊不可读，未逐项核读。
5. 服务端账号表、AI 工作站模型路由、采集客户与发布客户是否同一表：08 已标未闭环，本包不补结论。

## 五、口径差异留痕

- 朋友圈：任务简报写 58 条，实际记录 **59 条**（2026-12-23 新增一条已入档），按实数 59 记。
- 次视频时长：简报写 349 秒，原始 view JSON 为 **409s**（6:49），按接口实数记录，差异留痕。
- 公众号：articles.json 7 条，其中全文 4 篇。
- 作废对象（不得作为行为证据引用）：B 站 UID 125931368「热心的裴同学」（IP 山东，签名 PeiJingbobo，非本人）；其 41 份文字稿仅可作反面样本提及。

## 六、推荐入章证据（「他怎么用 AI」章前 5 条，动作 + 工具 + 证据 + 日期）

1. **2026-10-13 · B 站唯一公开口述工作流**：用自制 PPT Skill + 提示词跑 Codex 五阶段 PPT 生产线（提取信息→页面规划→定风格→批量出图+逐字稿/教案→可编辑）；封面/全套图走中转站生图，省 Codex token；可编辑不用 AI、走 WPS 转换后再让 Codex 统一字体。证据：`11_B站真号\BV1qgWc6ZEcv_操作步骤拆解.md`（视频 `BV1qgWc6ZEcv`，ASR 未人工校对，存疑词见拆解第三节）。
2. **2026-10-13 · 工具型内容结构（比率论点）**：同条收藏 399 / 播放 7,215＝**收藏率 5.5%**，点赞 113＝**点赞率 1.6%**；收藏远高于点赞，说明受众行为是「存下来照着做」，不是「点个赞」。证据：`12_AI工作流取证\01_B站ASR\asr\BV1qgWc6ZEcv_meta.json`（stat 字段）。
3. **2026-12-21 · 自研 Skill 进批量产能**：运营小伙伴用自研 PPT Skill 批量制作职场类 PPT 模板（自研工具→批量产品的产能证据）。证据：`03_跨平台关键词回扫\四平台AI相关原文摘录.md` 朋友圈 frame-000，源 `朋友圈\朋友圈营销节奏.json`。
4. **2026-12-22 · 两个 Skill 的自述定义**：把两年做资料、做笔记的经验整理成两个 Skill（一个做资料和商品图，一个把资料变成小红书图文笔记），「Skill 可以理解成一套写给 AI 的操作说明」。证据：摘录 md 公众号-02，源 `03_公众号抓取\正文\002-一份只卖了几单的资料，让我们收到了法院传票.md`。
5. **2026-12-23 · 日常工具：AI IDE**：朋友圈工位照显示器为 Google Antigravity（AI IDE），非 VS Code；AI 编程工具对他是工作台而非辅助插件。证据：`人物素材\朋友圈\2026-12-23_寒假教辅新店1.3万.md`（左下工位照，用户亲认），摘录 md 第五节补录。

> 佐证（不入前五）：2026-07-08 朋友圈 frame-016「自研 codex 课件 Skill，卡点是 PPT 排版要一小时」；2026-11-03 朋友圈 frame-010「自研剪视频 Skill，口播 7 分钟剪完」；15 仓资产表记录工具链一侧的 Skill/规范/提示词模板（归属尹胜一侧，不记裴头）；客户端本地 MCP `127.0.0.1:17321` 复用自 08。

## 七、可复现命令

```powershell
# B 站 ASR（参数 bv；先 view 取 cid/playurl，再下载 aac，再调 mediakit-cli asr-subtitles）
python "D:\RedNoteOps\90_归档\竞品调查\12_AI工作流取证\_工具\fetch_asr_bili.py" BV1qgWc6ZEcv
python "D:\RedNoteOps\90_归档\竞品调查\12_AI工作流取证\_工具\fetch_asr_bili.py" BV1XkJC6wEZ4

# 四平台关键词回扫（只读）
python "D:\RedNoteOps\90_归档\竞品调查\12_AI工作流取证\_工具\rescan_keywords.py"

# 仓库资产扫描 + 资产表/摘录生成
python "D:\RedNoteOps\90_归档\竞品调查\12_AI工作流取证\_工具\scan_repo_assets.py"
python "D:\RedNoteOps\90_归档\竞品调查\12_AI工作流取证\_工具\build_asset_table.py"
python "D:\RedNoteOps\90_归档\竞品调查\12_AI工作流取证\_工具\build_excerpt_md.py"
```

- 取数通道：本机 Windows 住宅 IP 可通 `relation/stat`、`web-interface/card`、`wbi/acc/info`、`view`；`space/wbi/arc/search` 撞 `-799 请求过于频繁`（隔几分钟重试）；云主机 IP 上这些接口全返 `-352 风控`，**不用云主机重试**。
