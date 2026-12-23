# 流量蜂：客户端逆向 + AI 流水线拆解（08_客户端逆向）

> 取证日：2026-12-23（CST）。对象：成都流量蜂文化传媒有限公司的工具链——Mac 端「矩阵发布工作台 1.7.0」「虚拟笔记工具 2.1.0」、Chrome 扩展「流量蜂小红书采集助手」、站点 data/ai/publish/key/caiji.liuliangfeng.com、公众号「裴同学玩AI」。
> 方法：**只做静态分析**。解包 → 读 Info.plist/manifest/package.json → 读 asar 内主进程与渲染层代码 → 提字符串/域名/建表语句/IPC 通道。**未运行任何程序、未加载扩展、未登录、未绕过任何授权校验、未提取任何真实凭据**（报告中出现的 token/cookie 一律打码）。
> 口径：`confirmed`＝代码/原文直接写明；`probable`＝证据指向但未闭环；`推测`＝仅线索。
> 本文件是人读版。机读版：`流量蜂客户端逆向与AI流水线拆解.json`。分区底稿在 `_work\W1…W6`。

---

## 0. 一句话结论

他们不是"接口党"，也不是"网页脚本"，而是**用指纹浏览器（BitBrowser）当账号容器、用 CDP 当手、在真实创作中心页面上逐个账号排队点发布**；内容侧把"资料→多篇笔记→模板出图→飞书入库→扫码/客户端发布"做成了一条半自动产线，AI 只吃掉了排版与初稿这段机械工时。**没有"反封号算法"，他们躲风控靠的是"一账号一指纹窗口 + 同窗口绝对串行 + 遇到验证就转人工"。**

---

## 1. 取证清单与完整性

| 目标 | 文件 | 大小 / 哈希 | 状态 |
|---|---|---|---|
| 矩阵发布工作台 1.7.0 | `_dl\Liuliangfeng-1.7.0-Mac-Apple-Silicon.dmg` | 143,313,505 B；SHA256 `b7177a3802b341f542e958b212d289d955171c559dfea1eb72279c04acf9c8c1` | ✅ 与官方 `SHA256SUMS.txt` 一致 |
| 虚拟笔记工具 2.1.0 | `_dl\liuliangfeng-virtual-note-tool-2.1.0-arm64.dmg` | 282,521,228 B；SHA256 `f3f974e7311a811fba514cdc0b977cf99727b5ea3bf2103231c5e3dfd1fb862c` | ✅ 与官方 `SHA256SUMS.txt` 一致 |
| Chrome 扩展 2.1.0 | 商店本体 CRX 境内全部镜像未取到（详见 `_work\W4_扩展拆解.md` §8 死路清单）；改以同家族分发包 `desktop_v2.6.1.zip`（405,296 B，34 条目，明文可读）为代码证据 | — | ⚠️ 版本不同，差异已逐项标注 |

下载量（GitHub API，2026-12-23 读取）：虚拟笔记工具 **185 次**，发布工作台 **32 次**，SHA256SUMS 9 次。发布渠道只有一个 Release：`macos-tools-2026.09.11`，**只有 Apple Silicon 版，没有 Windows 版**。

解包与工具：
- 解 dmg：`7z x`（7-Zip 21.03 可直接读 HFS 卷）→ `_work\extract_A`、`_work\extract_B`
- 解 asar：自写只读解析器 `_work\tools\unasar.py`（按 header pickle 定位数据段）→ `_work\asar_A`（1,191 文件 / 17.8 MB）、`_work\asar_B`（5,096 文件 / 31.1 MB）

两个包的骨架（`package.json` 原文）：

| 包 | name | 关键依赖 | 说明 |
|---|---|---|---|
| 发布工作台 | `liuliangfeng-desktop` 1.7.0 | `@hono/node-server`、`@modelcontextprotocol/server`、`better-sqlite3`、`sharp`、`zod` | Electron + 内置本地 HTTP + **内置 MCP server** + SQLite 台账 |
| 笔记工具 | `scene-image-tool-desktop` 2.1.0，author `yinxinhe` | `@hyzyla/pdfium`、`skia-canvas`、`sharp`、`font-list`、`archiver`、`@simonwep/pickr` | PDF 解析 → canvas 套模板 → 出图 → 打包上传 |

---

## 2. 六个问题（每条标置信度）

### Q1 登录态从哪来 —— `confirmed`

**结论**：App **不内嵌登录页、不提供 cookie/token 粘贴框**。登录发生在 **BitBrowser 指纹浏览器窗口里的真实网页**：App 用本地接口 `http://127.0.0.1:54345`（BitBrowser 默认端口）打开绑定好的指纹窗口 → 跳到对应平台创作中心/登录页 → 用户在那个窗口里自己登录 → App 通过 CDP 读页面 DOM，识别账号昵称/头像/稳定 ID 并落库。

平台会话**不落在 App 自己的数据库里**：`platform_accounts` 表只有 `displayName / avatarUrl / avatarHash / stableId / profileUrl`，**没有 cookie / token / session 列**。本机只加密存三样东西（`electron safeStorage`，前缀 `safeStorage:v1:`，不可用时回退 `plain:v1:`）：MCP 访问密钥 `lf_mcp_*`、BitBrowser 本地 API Token（可选）、AI 工作站设备会话令牌。

证据：`out\main\index.js` @991300 `PlatformAccountLoginBindingService.startLoginBinding`；提示原文「已打开 {身份名} 的真实 BitBrowser 窗口，并跳转到{平台}登录 / 创作者中心页面。请完成登录后再开始检测。」；`platform_accounts` 建表迁移 `202608220006`；定向检索 `session.fromPartition`、`partition:`、`cookies.get/set`、`webContents.session` 命中均为 **0**。

### Q2 发布走哪条路 —— `confirmed`

**结论**：**BitBrowser 本地接口 + CDP 直连网页自动化**的混合链路，不是官方开放接口封装，也不是 Electron 内嵌脚本注入：

1. `POST /browser/open`（127.0.0.1:54345）打开对应指纹窗口；
2. `GET /json/list`（或 `/json/new?<url>`）拿到该标签页的 `webSocketDebuggerUrl`；
3. 主进程建 WebSocket 做 CDP 传输，用 `Page.navigate` / `Runtime.evaluate` / `DOM.querySelector(All)` / `DOM.setFileInputFiles` / `Input.insertText` / `Input.dispatchMouseEvent` 在**真实创作中心页面**上填表、传图、点发布。

**不直连平台私有接口**：全包唯一出现 `sns` 路径的地方，是监听 `edith.xiaohongshu.com/web_api/sns/capa/postgw/query_transcode` 判断视频转码是否完成（只观察、不调用）。**公众号是例外**：账号授权与图文草稿走自家后端 `ai.liuliangfeng.com`（OAuth 授权 + `article-draft-jobs` / `newspic-draft-jobs` 轮询），不是在浏览器里投稿。

覆盖五个平台（renderer 里同时打包了五个平台 logo）：

| 平台 | 页面入口（代码常量） |
|---|---|
| 小红书 | `creator.xiaohongshu.com/new/home`、`/publish/publish`、`/publish/publish?...target=video`；图片上传 `ros-upload.xiaohongshu.com/spectrum/` |
| 抖音 | `creator.douyin.com/creator-micro/home`、`/content/upload`、`/content/publish`、`/content/manage` |
| B 站 | `member.bilibili.com/platform/upload/video/frame`、`/york/videoup`、`/upload-manager/article`；动态 `t.bilibili.com` |
| 视频号 | `channels.weixin.qq.com/platform` |
| 公众号 | 走 `ai.liuliangfeng.com/api/desktop/wechat-official/*` 草稿任务，非页面投稿 |

### Q3 多账号怎么隔离 —— `confirmed`

**结论**：三层模型 + 一把锁。

- `operation_identities`（运营身份）↔ `bitbrowser_profiles.bitProfileId`（指纹窗口）**一一绑定**（唯一索引 `bitbrowser_profiles_bound_identity_active_uidx`），平台账号挂在身份下（`platform_accounts` 以 `(identityId, platform)` 唯一）。
- **同一个指纹窗口永远串行**：全局并发可设 1–8，但"并发只按窗口计数"；窗口级执行锁 `profile_execution_locks` + 人工占位 `manual_reservations` 防并发踩踏。界面原文：「全局并发数必须在 1-8 之间；同一比特窗口仍永远串行。」
- **指纹/代理/UA/时区/canvas/webgl 的伪装全部外包给 BitBrowser**：桌面端代码里 `proxy*` 字段 0 处、`userAgent` 0 处、`timezoneId` 0 处、`partition` 0 处。代码里出现的 canvas/webgl 字样是"封面图是否被替换"的像素哈希比对（FNV），不是设备指纹伪造。

一句话：**他们自己不做隔离，只做"排队 + 锁"；隔离能力是买比特浏览器买来的。**

### Q4 频率与风控 —— `confirmed`

**结论**：有节奏控制，但**不是"模拟人工"那一套**。

有的：
- 任务级固定退避：等锁 **10 秒**、执行报错 **30 秒**（`DEFAULT_LOCK_BACKOFF_MS=1e4` / `DEFAULT_ERROR_BACKOFF_MS=3e4`），无 jitter、不指数增长；
- 页面等待轮询固定 200 / 250 / 500 / 800 ms；
- 逐字输入 `delayMs` 可选（`Input.insertText` 按字切片 + sleep），鼠标悬停 120 ms、鼠标移动延迟可选；
- 目标级重试：`publish:retryTarget` 人工或 AI 触发重入队，`attemptNo` 递增；抖音图文上传有专属重试判定。

**没发现的（全部 0 命中）**：每日/每号发布上限、随机发布间隔、拟人打字速度曲线、随机滚动/点击、代理 IP 轮换、验证码/滑块自动过码。

风控处理是**"状态识别 → 转人工"**，不是破解：识别到 `安全验证|滑块|请完成验证|验证码` → `verify_required`；`账号异常|账号存在风险|访问受限|发布受限|内容违规|操作频繁` → `risk_detected`；置 `waiting_manual` 并**保留窗口让人来**。抖音、小红书、B站三套页面各有独立的状态正则。

### Q5 内容去重 —— `confirmed`（结论是"基本没有"）

**结论**：**图片只做格式归一与裁剪缩放，不做反查重；文案侧本地没有任何改写链路。**

- `sharp` 的用途：读元数据、按 EXIF 方向旋转、白底 `flatten`、PNG/JPEG 编码、封面 `extract+resize(fit:fill)`、正文图按宽度缩放（`mozjpeg`）。
- **未发现**：水印、`composite` 贴图、EXIF 重写、像素级扰动/哈希随机化。
- 文案侧：无本地/远端模型调用、无改写 prompt、无标题正文随机化；代码里 31 处 `prompt` 全是 MCP 协议资源名，14 处 `model` 全是数据库 schema 命名。
- 唯一的"去重"是提交前校验标签去重与长度（`BILIBILI_TAGS_INVALID`）。

**换句话说：内容的差异化生产不在发布端，在上游（笔记 Skill + AI 工作站）。发布端只负责"把已经写好的东西搬上去"。** 这一点很关键，也是它和"搬运号"的分水岭。

### Q6 三个产品是否共用账号池与后端 —— `confirmed`（共用授权池）/ `probable`（共用数据面）

硬编码后端只有两组：
- **授权**：`key.liuliangfeng.com`，`/api/verify`、`/api/activate`，提交 `device_id / app_id / app_version / wechat_id / wechat_nickname`，卡密格式 `HT-XXXX-XXXX-XXXX`。发布端 `app_id=liuliangfeng_publisher_desktop`，采集扩展 `app_id=caijizhushou`，**同一套卡密 + 设备绑定 + 微信验证码** → 同一账号池。
- **AI 工作站**：`ai.liuliangfeng.com`，`/api/desktop/device-sessions/{start,poll,revoke}`、公众号授权与草稿任务、素材上传 `/api/desktop/assets`。

数据面：采集扩展 → `base-api.feishu.cn` / `base-api.larksuite.com`（多维表格 `records/batch_create`）→ AI 工作站（`prenote.limyai.com` 为 v2.1.0 时代的 AI 后端「推舟AI」，v2.6.1 迁到 `ai.liuliangfeng.com`）→ 发布端读内容再发。**采集端与发布端之间靠飞书表/AI 工作站中转，不是直连共享一个账号池数据库。** 发布端包内 `账号池/accountPool/syncAccounts/采集` 命中 0。

⚠️ 一处需要点名：**扩展商店文案写的「扫码发布到小红书」在包内没有代码依据**——manifest 声明了 `publish.liuliangfeng.com` 权限，但 JS 里对该域零引用；扩展对小红书只调只读的 `GET /api/sns/web/v1/user/selfinfo`（校验当前账号）。判定：**扩展 = 采集 + 导出 + 同步飞书 + 导入 AI 工作站改写；发布 = 客户端与飞书字段捷径的事**（降级为推测的只是"扫码发布"这条 UI 承诺）。

---

## 3. Chrome 扩展「流量蜂小红书采集助手」要点

- 版本 2.1.0 / MV3 / 约 790 KiB / crxsoso 收录 **222 用户、0 评价**、10 个月前更新；开发者邮箱 `yinsheng508@gmail.com`，作者署名 `yinsheng508`。
- 注入页面：小红书笔记详情、博主主页、搜索/关键词页；向详情页塞四个按钮——**复制 / 同步 / 下载 / AI 改写**。
- 采集字段：标题、正文、话题标签、博主、发布时间、赞藏评分享、图文/视频类型、封面与图片/视频直链、原链 → CSV 导出或直接写飞书多维表格。
- 消息协议：`chrome.runtime.onMessage` + `window.postMessage` 桥接 `ai.liuliangfeng.com` 页面（把小红书 Cookie 同步进 AI 工作站的 BetterAuth 会话，用于"导入笔记"与"视频文案任务"）。
- 另有 `inject-observer-hijack.js`（页面 XHR/fetch 观察钩子）——**这是它能拿到平台返回结构化数据的真正原因**，也是它比通用爬虫稳的地方。
- 第三方 AI 中转域 `api.vectorengine.ai`、`www.dmxapi.cn` 只在 manifest 声明，包内 JS 未直连（说明作者试过多家中转，最终用自建工作站）。

---

## 4. 虚拟笔记工具 2.1.0（出图端）——`confirmed`

一句话：**它是"文档/图片 → 套模板批量出图 → 回写飞书多维表格"的本地生产端，不是设计工具。**

- **输入解析**：`@hyzyla/pdfium` 把 PDF **整页栅格化成位图**，不抽文本框/形状/母版——所以公众号里说的"PPT 原生可编辑"不在这条链上（那是另一条 PPT Skill 路线，两个 Skill 分工）。应用名 `scene-image-tool-desktop`（"场景图工具"）也说明定位是出图不是排版。
- **模板系统**：两套、共 **14 个模板**——`compose`（场景合成）6 套 + `puzzle`（拼图课件）8 套；支持内置模板与用户自建，模板里有占位符/字体/颜色/边距的 schema，变量按字段绑定进版式。
- **出图管线**：`skia-canvas` 绘制 → **强制 PNG 导出**；批量并发默认 **1、封顶 3**，**无逐条重试**。
- **去重痕迹**：**未发现**加水印/去水印、EXIF 改写、像素扰动、亮度色彩随机调整、文案 AI 改写。→ 与发布端结论一致：**这条产线整体没有"反查重"设计，个性靠模板与内容本身，不靠扰动**。
- **账号**：授权走 `key.liuliangfeng.com`，**`app_id=biji_tool`**，设备 MD5 绑定，微信验证码登录（休眠）；全包**不调** `ai.liuliangfeng.com`。
- **三产品三个 app_id，同一台授权主机**：

| 产品 | app_id | 同主机 |
|---|---|---|
| 矩阵发布工作台 | `liuliangfeng_publisher_desktop` | key.liuliangfeng.com |
| 虚拟笔记工具 | `biji_tool` | key.liuliangfeng.com |
| 采集扩展 | `caijizhushou` | key.liuliangfeng.com |

→ 授权层是**一个池子按产品分 app_id**（卖卡密/开权限都在这台机器上），数据面各自为政。这也解释了他们的商业形态：**卡密授权 + 多产品打包赠送**（公众号里"赠送 1 年"就是这么发的）。
- 遗留：`archiver` 在依赖里但应用代码未见接线（打包上传路径存疑）；服务端账号表结构不可见。

---

## 5. AI 流水线：他们是怎么把这条线搭起来的

九步全链（每步的证据在 `_work\W3_AI流水线.md`，此处只留骨架与判据）：

| 步 | 做什么 | 载体 | 人/机 | 这一步的判据 | 我方能否复刻 |
|---|---|---|---|---|---|
| S1 | 选题：盯赛道日增、低粉高销、千帆榜单、档期 | data 选品中心（增长榜/日增榜/7天榜/低粉高销）+ 关键词选题 Skill | 机采 / **人选** | 有可观测的日增信号、档期匹配、客单价 10–20 元 | 有条件（本地只读采样可做） |
| S2 | 素材：关键词/博主/单篇三入口采集 + 3–5 份对标拆解 | 采集扩展 + AI 工作站 + 飞书表 | 机采 / 人核 | 字段齐全可回溯原链；采集节奏控在 100–200 条/次 | 有条件 |
| S3 | 成稿：资料 → 多篇不同版式 → 标题/正文/标签 → 自检 | 笔记 Skill、教辅资料包 Skill、PPT Skill | **机（大头）** | 标题正文标签齐、术语教材版本不错、不与爆款雷同 | **能** |
| S4 | 出图：PPT/PDF 丢进去自动套模板、做场景图、批量出图 | 虚拟笔记工具 2.1.0 | 机 | 封面不撞教材书皮、文字原生可编辑、10 图/篇 | **能** |
| S5 | 去重与合规：查题目/文字/配图来源与授权、AI 补写单列人核 | **人工**（飞书表审核后才存稿） | 人 | 出处/授权/二次加工三项台账齐备 | 能（但**这是他们自己失守的环节**） |
| S6 | 入库排期：按篇存飞书多维表格，字段固定 | 飞书字段捷径（`publish.liuliangfeng.com/api`，`requestId + idempotencyKey`，状态 `PENDING/PUBLISHED`） | 半自动 | 一篇一记录、可幂等、状态可追 | 有条件 |
| S7 | 发布：手机扫码 或 客户端多平台多号排队 | 飞书捷径二维码 / 矩阵工作台 / 商品笔记插件 | 半自动 | 上架成功、商品挂链、评论钩子就位 | 部分不能（见第 7 节） |
| S8 | 回收：日增/7 天增量/粉销比、投流止损 | data 监控面板（两次有效记录相隔 ≥6h 才折算日增） | 机采 / 人判 | 指标口径一致、可复算、结论回流选品库 | **能（最该补）** |
| S9 | 变现：公众号长文 → 扫码进私域 → 公开课群 → 陪跑成交 | 公众号 + 私域微信（`gengxu04` / `teaxh613` / `xhtea613`） | 人 | 备注词分流可追、承诺不越合规线 | 结构可借 |

三条横向结论（来自 W3，已复核）：

1. **真正省人力的是 S3–S6 这段"成稿—出图—入库—扫码"**，不是采集也不是封面。他们自己的口径：笔记以前实习生一天 30 篇，现在一份 PPT 1–2 小时出 30 篇；AI 跑 21 分钟出 5 篇 ×10 图。旧法是"招实习生稿定设计里一张张拖图"。
2. **最容易崩的是 S5 + S7**：他们自己已经崩过——一份只卖了几单的资料收到法院传票、今年陆续 5 家店被封、教材类侵权通知。平台侧原话"套用同一份模板换几个关键词…依然可能被判同质化"。
3. **只抄三步**：① 选品监控的时间序列与入榜规则；② 笔记 Skill 化生产线（人工只留审核与事实核对）；③ 飞书多维表格当内容正本 + 发布状态追踪。

**这条流水线真正的"核"是什么**：不是某个模型或某个提示词，而是**把"一篇笔记"拆成了可复用的中间物**——资料包（商品图）、版式模板、飞书一行记录、一个带状态的任务。中间物一旦标准化，人只需要做两件机器做不了的事：**选题判断**与**事实/授权核对**。他们的工程投入（MCP server、CDP 自动填表、指纹窗口排队、幂等发布任务）全都在守护这条中间物管道，而不是在"变得更像人"。

---

## 6. 附：主体、人物与那个邮箱（回答问题 1、3）

**邮箱 `yinsheng508@gmail.com`（`confirmed` 两条）**
1. GitHub 账号 `yinsheng508-byte`（id 226522152，2025-08-14 注册，15 个公开仓库）的提交作者邮箱：`author-email:` 检索命中 51 条提交、11 个仓库，署名 `yinxinhe` 46 条 / `yinsheng508-byte` 5 条，跨 2025-09-01→2026-12-02。
2. Chrome 应用店「流量蜂小红书采集助手」的**开发者联系邮箱**，作者名 `yinsheng508`（官方商店页 + crxsoso 镜像两处字段一致）。

**查不到的部分**：npm / PyPI / crates.io / Docker Hub / Gitee / Gravatar / Keybase 全部空命中；搜索引擎对邮箱精确串 0 命中；域名 whois 被 DNSPod 隐私代理挡掉；`crt.sh` 当时 502。**这个邮箱只对应这一个开发者身份，背后自然人没有实名同页记录**——提交署名 `yinxinhe`（疑对应小红书号「尹星河 Ai 虚拟版」）与工商登记股东「尹胜」拼音不同，账号↔尹胜只能记 `probable`，与裴明亮账号簇无任何交叉字符串。

**主体（`confirmed`，聚合口径已标注）**
- 成都流量蜂文化传媒有限公司，统一社会信用代码 `91510100MAED2K3K2D`，成立 2025-03-11，注册资本 100 万，**实缴 1.8005 万**，**2025 年报参保 0 人**，注册地成都高新区吉庆四路 188 号 1 栋 1 单元 6 层 603 号，登记机关成都高新区市场监管局。
- 股权：**杨豪 51%（法定代表人/董事/实控人）**、尹胜 30%（`probable`，一手页本轮打码）、裴明亮 19%。主要人员仅登记杨豪一人。—— 这条纠正了旧结论里"杨豪仅是工商影子"的说法。
- 知识产权：聚合口径商标 0 / 软著 0 / 专利 0（官方库有验证码未直读）；同名「流量蜂」商标属广州大狼蜂、杭州混沌文化，与本公司无绑定证据。
- 备案：蜀ICP备2025174114号-1（liuliangfeng.com，2025-12-01）；公安备案 川公网安备51011402001007（仅采集站页脚）。
- 子域（CT 日志新补 7 个）：`data` `ai` `caiji` `key` `publish` `xhsapi` `cdn` `cdnai` `dl.caiji` `hemiao`（何苗摄影工作台）`caiwu`（内部财务台「教育公司内部财务收入、支出、学员服务」）。**`caiwu` 这个子域是很硬的旁证：他们内部确实按"教育公司"在记账。**
- 在招：BOSS 直聘仅 1 个「小红书电商运营」岗（成都新都区，发布人「杨先生·创始人」），**无技术岗**；扩展 222 用户、两包共 217 次下载、15 个仓库 1 个 Release。→ 结论：**股东 + 少量兼职的微型班子，不是成建制团队**；客户端做得这么重，说明技术是极少数人（很可能就是 `yinxinhe` 一人）在做。
- 收款：公开只有三档明码价——官网 3880 元/年、19800 元/3 个月陪跑、公众号 4580 元/半年；AI 站走积分制。**公开站点无微信/支付宝商户号，无有赞/小鹅通/知识星球等第三方成交链接**，用户协议写明"以咨询确认与签署订单为准"——成交全在私域微信。
- 第二增长点候选（法律绑定均未核实）：`limyai.com`「微绿流量宝」公众号运营 SaaS（99/月、299/月、企业定制）、`hemiao` 摄影工具、自营店群。

---

## 7. Windows 半自动版：能不能复刻，哪里一碰就炸

### 7.1 技术上能复刻的（按性价比排序）

| 环节 | 复刻方式 | 难度 | 风险 |
|---|---|---|---|
| 素材采集 | 扩展/脚本读页面 + 观察 XHR（学它的 `inject-observer`），落本地 SQLite / 飞书表 | 低 | 低（单账号只读） |
| 选品监控与入榜规则 | 本地定时快照 + 日增/7 天增量/粉销比按"两次有效记录间隔 ≥6h"折算 | 低 | 无（只读公开数据） |
| 成稿 | 资料 → 多版式 → 标题/正文/标签 → 自检，接第三方大模型 | 中 | 低 |
| 出图 | pdfium 解析 → canvas 套模板 → sharp 导出（就是笔记工具那条链，Windows 上等价实现更简单：pdfium/pymupdf + PIL/skia + 模板 JSON） | 中 | 低（模板与素材版权自负） |
| 入库排期 | 飞书多维表格当内容正本，字段固定 + 幂等键 + 状态机 | 低 | 无 |
| 发布前预演 | 本地 fixture 页面演练填表（他们客户端里就有 `fixture_url_allowed / fixture_contract_checked` 这套 dry-run） | 中 | 无 |
| 最后一步发布 | **Electron/Playwright 接管一个你自己真实登录的 Chrome/Edge（`--remote-debugging-port` + 独立 `--user-data-dir`），把标题/正文/图片填好，停在"发布"按钮前** | 中 | **可控**（人在环） |

### 7.2 一碰就踩红线的（不建议做）

1. **无人值守批量发布**：这正是他们客户端的形态（CDP 自动点发布 + n 个指纹窗口排队）。在今天的平台规则下，多账号自动化发布属明确的批量营销行为，账号关联识别一旦命中是连坐——他们自己已经付出 5 家店被封 + 传票的代价。
2. **直调平台私有接口**（`/api/sns/web/*`）：需要 `x-s`/`x-t` 签名，本质是绕过前端风控；而且签名算法会变，维护成本高于收益。
3. **伪造设备指纹 / 买指纹浏览器做规模化矩阵**：这是把"隔离"变成"伪装"，法律与平台风险都上一个量级。**一个真实的人、一台真实的机器、一个真实登录态**，不做指纹伪造，才守得住。
4. **囤号租号、批量注册、代运营他人账号**。
5. **搬运换皮**：他们自己在公众号里已经承认走不通（"换个字体、调个顺序、换张封面拿去卖，跟以前直接搬运有什么区别"）。

### 7.3 我方建议形态（半自动，人在环）

```
选题/监控(自动) → 素材采集(自动, 单账号只读) → 成稿(自动) → 出图(自动, 模板化)
→ 合规台账(人工必过: 出处/授权/二次加工) → 飞书表入库(自动, 幂等+状态机)
→ 排期(自动) → 打开真实浏览器填好全部字段(自动) → 【人点发布】(人工)
→ 数据回收(自动, 每 6h 快照) → 复盘回流选品库
```

产品形态就用 Electron 套壳复用网页端会话，Windows 上一套即可；**不碰 CDP 自动提交、不碰指纹伪造**。这条线的价值不在"发得快"，在于**把一篇笔记的边际成本压到接近零，同时把合规判断留给人**——这也是他们唯一没守住、并且已经吃过官司的那一环。

---

## 8. 证据索引

| 主题 | 底稿 | 关键定位 |
|---|---|---|
| 发布通道 / 登录态 / 隔离 / 节奏 / 去重 / 共用后端 | `_work\W5_发布工作台.md`（41 KB）+ `.json` | main/index.js offset 50050、271529、353181、554588、1307305、1539325 |
| 扩展权限 / 域名 / 消息协议 / AI 改写 | `_work\W4_扩展拆解.md` + `.json` | manifest.json、background.js、utils/api-client.js |
| 流水线九步 | `_work\W3_AI流水线.md` + `.json` | 步骤表 + 三条横向结论 + 自述/行为对照 |
| 邮箱足迹 | `_work\W1_邮箱足迹.md` + `.json` | facts F1–F18、dead_ends D1–D8 |
| 主体 / 备案 / 用人 / 收口 | `_work\W2_主体深挖.md` + `.json` | 工商表、CT 子域表、定价表、纠正 7 项 |
| 出图端 | `_work\W6_笔记工具.md` + `.json` | 待补 |

## 9. 未闭环（dead ends，不许当结论用）

1. 扩展 2.1.0 商店本体 CRX 未取到（clients2 被墙、crxsoso 下载接口走 JS、zzzmh/crx4chrome 未收录）——代码结论基于同家族 v2.6.1 分发包，差异已标。
2. 服务端是否把"采集客户"与"发布客户"并同一账号表，只有 `key.liuliangfeng.com` 这一层是共用的，更深一层不可见。
3. 商标/软著/专利只有聚合口径 0，官方库有验证码未直读。
4. 尹胜 30% 持股本轮一手页打码，记 `probable`。
5. 其矩阵真实账号规模不可核验（自述 20 多家店 / 100+ 操盘手，公开侧 0 条可核实学员或店铺痕迹）。
