# 客户端 AI 链路复用（复用自 08_客户端逆向，未重跑）

> **来源标记**：本页结论全部复用自 `D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\`（asar 静态拆解已于 2026-12-23 完成，本轮不重跑、不重新解包）。
> **主要底稿**：`流量蜂客户端逆向与AI流水线拆解.md`、`_work\W5_发布工作台.md`（+ 同名 `.json`）。
> **取证日**：2026-12-23（CST）。口径：`confirmed`＝代码/原文直接写明；`probable`＝证据指向未闭环。
> **适用章节**：人物档案「他怎么用 AI」——工具链侧证据（客户端 / MCP / 发布链路），不替代本人 B 站口述与朋友圈自述。

## 一、链路一页纸

```
本地 AI Agent ──MCP(Streamable HTTP, 127.0.0.1:17321, Bearer lf_mcp_*)──> 发布工作台 Electron
                                                                      │
                          BitBrowser 本地接口 127.0.0.1:54345 /browser/open 开窗
                                                                      │
                          CDP WebSocket：Page.navigate / Runtime.evaluate / DOM.* / Input.*
                                                                      │
                          真实创作中心页面填表 → 传图 → 点发布（不直连平台私有接口）
                                                                      │
                          风控状态识别 → verify_required / risk_detected → waiting_manual 转人工
```

## 二、分项结论（动作 + 工具 + 证据 + 日期）

### 1. 自建本地 MCP 服务端 —— `confirmed`

- **动作**：发布工作台内置一个本地 MCP server，供外部本地 AI Agent 调度发布任务；对外只暴露 `publisher.*` 工具，**不是面向平台的接口通道**。
- **工具**：`liuliangfeng-desktop` 1.7.0，依赖 `@hono/node-server`、`@modelcontextprotocol/server`、`better-sqlite3`、`sharp`、`zod`。
- **证据**：
  - `out\main\index.js` offset 161308 附近：`AI_MCP_DEFAULT_PORT=17321`；本地地址 `http://127.0.0.1:17321`，Streamable HTTP，路径 `/mcp`，Bearer 前缀 `lf_mcp_*`（W5 底稿 §端口表 / L136、L547）。
  - MCP 通道工具：`aiMcp:getSettings`、`aiMcp:saveSettings`、`aiMcp:copyEndpoint`、`aiMcp:copyConnectionInstruction`、`aiMcp:resetKey`（W5 L501）。
  - 密钥存放：本机 `safeStorage` 加密（前缀 `safeStorage:v1:`，不可用回退 `plain:v1:`）；工作台令牌 `aiWorkstation.desktopSessionTokenEncrypted` 同样加密存 app_settings（W5 L166）。
  - 代码性质核对：包内 31 处 `prompt` 全是 MCP 协议资源名（`prompts/list`、`registerPrompt`），14 处 `model` 全是数据库 schema 命名；**无模型端点、无改写 prompt 字符串**（08 报告 Q5 / L99）。
- **日期**：底稿取证 2026-12-23。

### 2. BitBrowser 开窗 + CDP 网页发布 —— `confirmed`

- **动作**：发布走「BitBrowser 本地开放接口 + CDP 直连网页自动化」混合链路；不是官方开放接口封装，也不是 Electron 内嵌脚本注入。
- **工具/链路**：
  1. `POST http://127.0.0.1:54345/browser/open`（BitBrowser 默认端口）打开绑定好的指纹窗口；
  2. `GET /json/list`（或 `/json/new?<url>`）取该标签页 `webSocketDebuggerUrl`；
  3. 主进程建 WebSocket 做 CDP 传输，用 `Page.navigate` / `Runtime.evaluate` / `DOM.querySelector(All)` / `DOM.setFileInputFiles` / `Input.insertText` / `Input.dispatchMouseEvent` 在**真实创作中心页面**填表、传图、点发布。
- **证据**：`out\main\index.js` offset 50050（`DEFAULT_BITBROWSER_LOCAL_API_URL`）、271529/271658/271782（本地接口路径）、614753/616000（CDP WebSocket 传输）（W5 L49–51、L53）。
- **边界**：全包唯一 `sns` 路径是监听 `edith.xiaohongshu.com/web_api/sns/capa/postgw/query_transcode` 判断视频转码完成（只观察、不调用）；**不直连小红书/抖音/B 站私有发布接口**。公众号是例外：账号授权与图文草稿走自家后端 `ai.liuliangfeng.com`（OAuth + `article-draft-jobs` / `newspic-draft-jobs` 轮询），不在浏览器投稿（08 报告 Q2 / L57、L67）。
- **登录态**：App 不内嵌登录页、不提供 cookie/token 粘贴框；登录发生在 BitBrowser 窗口内的真实网页，用户手动完成后 App 通过 CDP 读 DOM 识别昵称/头像/稳定 ID 落库；`platform_accounts` 表只有展示字段，**无 cookie/token/session 列**（08 报告 Q1 / L43–47）。
- **日期**：底稿取证 2026-12-23。

### 3. 多账号隔离模型 —— `confirmed`

- **动作**：三层模型 + 一把锁。
  - `operation_identities`（运营身份）↔ `bitbrowser_profiles.bitProfileId`（指纹窗口）一一绑定（唯一索引 `bitbrowser_profiles_bound_identity_active_uidx`），平台账号挂在身份下。
  - 同一指纹窗口永远串行：全局并发可设 1–8，并发只按窗口计数；窗口级执行锁 `profile_execution_locks` + 人工占位 `manual_reservations`。
  - 指纹/代理/UA/时区/canvas/webgl 伪装全部外包给 BitBrowser：桌面端代码 `proxy*` 字段 0 处、`userAgent` 0 处、`timezoneId` 0 处、`partition` 0 处。
- **证据**：W5 L71–76、L243–256、L391、L403；建表迁移 `202608220006`（08 报告 Q3 / L73–75）。
- **日期**：底稿取证 2026-12-23。

### 4. 幂等键与入库状态机 —— `confirmed`

- **动作**：内容按篇入飞书多维表格，字段固定，一篇一记录、可幂等、状态可追。
- **工具/链路**：飞书字段捷径 `publish.liuliangfeng.com/api`，`requestId + idempotencyKey`，状态 `PENDING / PUBLISHED`（08 报告 §5 S6 / L160）。
- **证据**：08 报告流水线九步表 S6；`_work\W5_发布工作台.md` 工作台任务状态相关段落。
- **日期**：底稿取证 2026-12-23。

### 5. 风控处理：状态识别 → 转人工，不破解 —— `confirmed`

- **动作**：识别到验证态/风险态后置 `waiting_manual` 并保留窗口让人处理；**未发现**验证码/滑块/极验自动求解，无代理 IP 轮换，无拟人打字曲线/随机滚动点击。
- **信号词**：
  - `安全验证 | 滑块 | 请完成验证 | 验证码` → `verify_required`；
  - `账号异常 | 账号存在风险 | 访问受限 | 发布受限 | 内容违规 | 操作频繁` → `risk_detected`。
  - 抖音、小红书、B 站三套页面各有独立状态正则。
- **节奏控制**（有，但非「模拟人工」）：等锁 10 秒、报错 30 秒固定退避（无 jitter、不指数增长）；页面等待轮询 200/250/500/800ms；逐字输入 `delayMs` 可选；目标级重试 `publish:retryTarget`，`attemptNo` 递增（08 报告 Q4 / L84–91）。
- **日期**：底稿取证 2026-12-23。

### 6. 后端两组硬编码服务 —— `confirmed`

- **授权**：`key.liuliangfeng.com`，`/api/verify`、`/api/activate`，提交 `device_id / app_id / app_version / wechat_id / wechat_nickname`；卡密格式 `HT-XXXX-XXXX-XXXX`，设备 MD5 绑定 + 微信验证码。三产品三个 app_id：发布端 `liuliangfeng_publisher_desktop`、采集扩展 `caijizhushou`、笔记工具 `biji_tool`，同一授权主机、同一账号池。
- **AI 工作站**：`ai.liuliangfeng.com`，`/api/desktop/device-sessions/{start,poll,revoke}`、公众号授权与草稿任务、素材上传 `/api/desktop/assets`。
- **证据**：08 报告 Q6 / L107–110；W5 底稿后端清单。
- **日期**：底稿取证 2026-12-23。

### 7. 内容侧去重结论（与「他怎么用 AI」直接相关）—— `confirmed`

- **动作/结论**：图片只做格式归一与裁剪缩放（sharp：EXIF 方向旋转、白底 flatten、PNG/JPEG 编码、封面 extract+resize、正文图按宽缩放 mozjpeg），**不做反查重**；未发现水印、`composite` 贴图、EXIF 重写、像素扰动/哈希随机化。
- **文案侧**：无本地/远端模型调用、无改写 prompt、无标题正文随机化；唯一「去重」是提交前标签去重与长度校验。
- **判读**：内容差异化生产不在发布端，在上游（笔记 Skill + AI 工作站）；发布端只负责把已写好的东西搬上去（08 报告 Q5 / L95–102）。

## 三、与本人 AI 工作流的衔接（推测与已证分开）

- **已证（代码侧）**：工具链含本地 MCP、CDP 发布、飞书幂等入库、风控转人工；客户端本身不跑模型、不藏改写提示词。
- **已证（本人侧，另档）**：B 站 `BV1qgWc6ZEcv`（2026-10-13）口述其 Codex + 中转站生图的 PPT 生产线；朋友圈 2026-12-23 工位照显示其日常使用 Google Antigravity（AI IDE）。证据见 `../11_B站真号/BV1qgWc6ZEcv_操作步骤拆解.md` 与 `03_跨平台关键词回扫/四平台AI相关原文摘录.md` 第五节。
- **推测（标 `推测`，证据未闭环）**：客户端 MCP/工作台与本人口述的 PPT 生产线是否同一套在跑、AI 工作站上游模型具体接哪家，公开侧取不到服务端配置；不在本页下结论。

## 四、复用边界与未闭环

1. 本页不重复 08 的取证过程；需要代码 offset 与建表细节，回 `08_客户端逆向\_work\W5_发布工作台.md` 与 `流量蜂客户端逆向与AI流水线拆解.md` 查阅。
2. 服务端账号表、AI 工作站模型路由、采集客户与发布客户是否同一表：08 已标未闭环（见 08 §9 dead ends），本页不补结论。
3. 采集扩展商店本体 CRX 当年未取到，扩展结论基于同家族 v2.6.1 分发包；差异以 08 §1 为准。
