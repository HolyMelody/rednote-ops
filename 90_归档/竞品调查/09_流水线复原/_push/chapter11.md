## 十一、客户端与工具层：代码里证实了什么

这一章只写代码能证实的东西。两个 Mac 包都做了只读静态拆解，未运行：采集扩展取到本地 v2.6.1 包与商店 v2.1.0 的 manifest 快照；发布工作台取到 `Liuliangfeng-1.7.0-Mac-Apple-Silicon.dmg`（SHA256 以 `b7177a38` 开头、`acf9c8c1` 结尾，与官方校验一致），解包 `out/main/index.js`（1,836,530 字节）与 `out/preload/index.cjs`。结论按 `已确认（代码证据）` 与 `推测` 两档给。

### 11.1 采集助手（Chrome 扩展，商店 222 用户）

| 维度 | 代码里的事实 | 档位 |
|---|---|---|
| 注入范围 | v2.1.0 只匹配 `www.xiaohongshu.com`；v2.6.1 增加自有域 `ai.` / `staging-ai.` / `publish.liuliangfeng.com`，并声明第三方 AI 中转 `api.vectorengine.ai`、`www.dmxapi.cn` 与 `*.myqcloud.com`；**未注入** `creator.xiaohongshu.com` | 已确认 |
| 采集字段 | 16 个：url、title、content、tags、author、authorId、publishDate、noteType、likes、collects、comments、shares、coverImageUrl、imageUrls、videoUrl、captureTime；飞书映射 15 列 | 已确认 |
| 页面按钮 | 笔记详情页五个：复制笔记信息 / 同步飞书 / 下载笔记 / AI改写 / 提取文案；博主主页两个：复制博主信息 / 采集博主笔记 | 已确认 |
| 后台批量 | `inject-observer-hijack.js` 在 `document_start` 替换原生 `IntersectionObserver`，对 `.note-item` 等强制返回 `isIntersecting=true`，让后台标签页的懒加载媒体照常加载 | 已确认 |
| 同步去向 | 飞书多维表格 `POST /open-apis/bitable/v1/apps/{appToken}/tables/{tableId}/records/batch_create`；自有工作站 `ai.liuliangfeng.com/api/ingest` | 已确认 |
| 授权 | `key.liuliangfeng.com`，`APP_ID=caijizhushou`，微信验证码登录 `POST /api/wechat/login`（code + app_id + app_version + device_id），device_id 形如 `chrome_<时间戳>_<随机串>`，参与卡密绑定 | 已确认 |
| 账号态存放 | `chrome.storage.local` 的 `xhsAccounts` 直接存小红书 Cookie 数组（含 validationStatus、capturedAt），支持多账号切换 | 已确认 |
| 能不能发布 | **包内没有发布代码**：manifest 不匹配创作中心，grep 无 draft/compose/发布 POST，唯一调用的站内接口是只读的 `GET /api/sns/web/v1/user/selfinfo`。商店文案「扫码发布到小红书」在代码里找不到对应写入动作 | 已确认（否定） |

一句话：这个扩展是「采集 + 导出 + 同步飞书 + 把笔记和 Cookie 送进自有工作站改写」的工具，发布不在它身上。

### 11.2 发布工作台 1.7.0

| 维度 | 代码里的事实 | 档位 |
|---|---|---|
| 登录态 | 来自 BitBrowser 指纹浏览器里的真实网页登录：App 不内嵌登录页、不提供 cookie/token 粘贴框；平台会话不落地本机数据库，`platform_accounts` 表只有昵称/头像/稳定 ID，无 cookie 列 | 已确认 |
| 发布链路 | 「BitBrowser 本地接口 + CDP」混合：`127.0.0.1:54345/browser/open` 开窗 → 取 `/json/list` 的 webSocketDebuggerUrl → 主进程 WebSocket 建 CDP → `Page.navigate` / `DOM.setFileInputFiles` / `Input.insertText` / `Input.dispatchMouseEvent` 在真实创作中心页面上填表、传图、点发布 | 已确认 |
| 账号隔离 | 运营身份表↔BitBrowser 窗口一一绑定，窗口内可登多平台账号；窗口级执行锁 + 人工占位表防并发踩踏；全局并发 1–8，**同一窗口永远串行** | 已确认 |
| 节奏控制 | 只有固定退避（等锁 10 秒、报错 30 秒）与固定轮询（200/250/500/800ms），无 jitter、不指数增长；**没有**每日上限、随机间隔、拟人打字曲线、代理/IP 轮换、验证码自动过码 | 已确认（否定项） |
| 风控处理 | 靠页面文案正则识别 login_required / verify_required / risk_detected，识别到就置 `waiting_manual` 并保留窗口，转人工 | 已确认 |
| 反查重 | 图片只用 sharp 做旋转、白底 flatten、编码与裁剪缩放；**无水印、无 composite 贴图、无 EXIF 重写、无像素扰动**；文案侧本地不含任何大模型改写链路 | 已确认 |
| 后端 | 两组硬编码：授权 `key.liuliangfeng.com`（`/api/verify`、`/api/activate`，提交设备 ID + 授权密钥 + 微信昵称/微信号）、工作站 `ai.liuliangfeng.com`（设备会话 start/poll/revoke、公众号授权与草稿任务、素材上传）；另有本地 MCP 服务 `127.0.0.1:17321/mcp`，Bearer `lf_mcp_*`，供外部 AI Agent 调用 | 已确认 / 大概率 |
| 覆盖平台 | 小红书、抖音、视频号、公众号、B站五个（renderer 内置五个平台图标，各有页面常量） | 已确认 |
| 数据模型 | 本机 SQLite `liuliangfeng.sqlite3`，17 张表，含 publish_jobs / publish_targets / publish_attempts / schedule_plans / profile_execution_locks / bitbrowser_profiles / operation_identities | 已确认 |

### 11.3 三件工具各自能干到哪一步

| 工具 | 已确认能做的 | 已确认不能做的 | 对我们的意义 |
|---|---|---|---|
| 采集助手（扩展） | 小红书笔记单篇/博主全部/搜索批量采集、后台标签强制懒加载、多账号 Cookie 管理、同步飞书表、导入工作站改写 | 发布；直连任何大模型（模型路由在自有工作站后端） | 「采集→表→改写」这条链他们自己也是分段拼的，不是一体化 |
| 发布工作台（Mac） | BitBrowser 开窗 + CDP 填表发布五平台、窗口级串行与并发控制、公众号草稿走后端、失败重试与转人工 | 拟人化节奏、IP 轮换、验证码自动过、图片反查重 | 他们的「规模化」是排队排出来的，不是技术绕过去的 |
| AI 工作站（Web） | 笔记改写、视频文案提取、商品采集（积分制 100 商品≤100 积分，记录留 30 天） | 公开侧看不到模型路由与积分兑换口径 | 唯一能公开直开的一件，也是模型成本真正发生的地方 |

### 11.4 这层为什么是道具，不是收入

三件工具的用户量级摆在这里：采集扩展商店 222 用户、0 评分 0 评价；发布工作台与虚拟笔记工具要加微信才给，还要走授权激活（设备 ID + 授权密钥 + 微信号）；四件工具里只有 2 件公开可达（采集助手要关注公众号取验证码，AI 工作站可直接打开）。以这个量级，工具层不可能贡献收入。

它的真实作用是两件：一是私域漏斗的入口（关注公众号取验证码、加微信拿发布方案），二是「我们有技术」的信任道具——客户看到 Mac 客户端、指纹浏览器、五平台发布，签 3880 的手会快一些。

### 11.5 代码级补的三条软肋

1. **账号确实是租的**。发布工作台的登录态全部寄存在 BitBrowser 窗口里，平台一封号，窗口内那批账号一起失效，客户端连「把号养回来」的能力都没有。这与他们自述「今年 5 家店被封」是同一件事的两面。
2. **产能上限写在代码里，不在模型里**。并发 1–8、同一窗口永远串行、风控一识别就转人工——这三条决定了他们的日出单上限，也回过头印证第六章的结论：瓶颈在账号与发布端，不在 AI。20 亿 token/天 的说法在这个架构下没有任何落点。
3. **没有任何对抗性设计**。无水印、无像素扰动、无拟人节奏、无 IP 轮换，说明他们赌的是平台容错，不是对抗能力。天花板由平台政策决定，不由技术水平决定。
