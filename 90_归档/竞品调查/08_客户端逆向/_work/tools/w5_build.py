# -*- coding: utf-8 -*-
import json, io, os

WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
MAIN = r"out\main\index.js"
PRELOAD = r"out\preload\index.cjs"
REN = r"out\renderer\assets\index-DARTDyhO.js"

# ---------- IPC channels (from preload/index.cjs) ----------
ipc = [
 "app:health","app:getPaths","app:openPath","app:chooseStorageRoot","app:readLogs","app:exportLogs","app:clearLogs",
 "db:getStatus",
 "draft:create","draft:list","draft:get","draft:save","draft:copy","draft:delete",
 "draft:previewBatchAction","draft:submitBatchAction","draft:getBatchAction","draft:listBatchActions","draft:resumeBatchPublish",
 "media:selectImages","media:selectVideo","media:selectCoverImage","media:saveWechatCover","media:statFiles",
 "media:registerFiles","media:registerVideo","media:registerCoverImage","media:getPreviewUrl","media:checkPaths",
 "media:deleteAsset","media:updateCrop",
 "bitbrowser:getConfig","bitbrowser:saveConfig","bitbrowser:health","bitbrowser:listProfiles",
 "bitbrowser:manualAddProfile","bitbrowser:importVerifiedProfile","bitbrowser:openProfile","bitbrowser:cdpSmoke",
 "bitbrowser:inspectProfile","bitbrowser:deleteLocalProfile","bitbrowser:ignoreProfile","bitbrowser:restoreIgnoredProfile",
 "bitbrowser:readiness",
 "identity:list","identity:create","identity:update","identity:delete",
 "platformAccount:list","platformAccount:create","platformAccount:update","platformAccount:detect",
 "platformAccount:detectIdentity","platformAccount:detectAll","platformAccount:startLoginBinding",
 "platformAccount:startRelogin","platformAccount:completeLoginBinding","platformAccount:cancelLoginBinding",
 "platformAccount:delete","platformAccount:openLoginPage",
 "publish:preflight","publish:createJob","publish:listJobs","publish:getJob","publish:startJob","publish:enqueueJob",
 "publish:confirmTarget","publish:failTarget","publish:skipTarget","publish:continueTarget","publish:retryTarget",
 "publish:resumeTarget","publish:cancelJob","publish:getEvidence","publish:openEvidence","publish:viewFixtureWindow",
 "publish:hideHistoryJob","publish:progressChanged",
 "schedule:create","schedule:list","schedule:get","schedule:updateTime","schedule:updateConfig","schedule:cancel",
 "schedule:ignore","schedule:dispatchNow",
 "settings:get","settings:set",
 "aiMcp:getSettings","aiMcp:saveSettings","aiMcp:copyEndpoint","aiMcp:copyConnectionInstruction","aiMcp:resetKey",
 "aiWorkstation:getConnection","aiWorkstation:startDeviceSession","aiWorkstation:pollDeviceSession",
 "aiWorkstation:checkConnection","aiWorkstation:revoke",
 "desktopLicense:getStatus","desktopLicense:refresh","desktopLicense:redeem",
 "wechatOfficial:startAuth","wechatOfficial:listAccounts","wechatOfficial:bindIdentityAccount",
 "wechatOfficial:unbindIdentityAccount","wechatOfficial:deleteAccount","wechatOfficial:createArticleDraftJob",
 "wechatOfficial:getArticleDraftJob",
 "window:minimize","window:maximizeToggle","window:close",
]

# ---------- domains ----------
domains = [
 {"host":"127.0.0.1:54345","role":"BitBrowser 本地开放接口（默认），路径 /browser/list、/browser/open、/browser/ports","evidence":f"{MAIN} offset 50050 / 271529 / 271658 / 271782"},
 {"host":"127.0.0.1:17321","role":"内置本地 MCP Streamable HTTP 服务（默认端口 /mcp，Bearer lf_mcp_*），供外部 AI Agent 调用","evidence":f"{MAIN} offset 161308 附近 AI_MCP_DEFAULT_PORT=17321"},
 {"host":"ai.liuliangfeng.com","role":"AI 工作站私有后端：设备会话、公众号授权与草稿任务、素材上传","evidence":f"{MAIN} offset 78346"},
 {"host":"key.liuliangfeng.com","role":"软件授权激活后端：/api/verify、/api/activate","evidence":f"{MAIN} offset 1729082"},
 {"host":"console.bitbrowser.net","role":"BitBrowser 云端控制台 URL（仅用于识别已打开标签是否为控制台，带 id 参数）","evidence":f"{MAIN} offset 309015 / 313696"},
 {"host":"creator.xiaohongshu.com","role":"小红书创作中心：/new/home、/publish/publish、/publish/publish?from=homepage&target=video","evidence":f"{MAIN} offset 353181"},
 {"host":"ros-upload.xiaohongshu.com","role":"小红书图片上传 CDN，路径 /spectrum/（兼容 ros-upload-dN.xhscdn.com）","evidence":f"{MAIN} offset 619422"},
 {"host":"edith.xiaohongshu.com","role":"小红书 Web API 域；仅通过 CDP 网络监听观察 /web_api/sns/capa/postgw/query_transcode 作为转码完成信号，客户端不主动打该接口","evidence":f"{MAIN} offset 915155"},
 {"host":"www.xiaohongshu.com","role":"小红书主站（账号主页识别备用域）","evidence":f"{MAIN} offset 328610"},
 {"host":"creator.douyin.com","role":"抖音创作者中心：/creator-micro/home、/creator-micro/content/upload、/creator-micro/content/publish、/creator-micro/content/manage","evidence":f"{MAIN} offset 345633"},
 {"host":"www.douyin.com","role":"抖音主站（账号主页识别备用域）","evidence":f"{MAIN} offset 328610"},
 {"host":"member.bilibili.com","role":"B站创作中心：/platform/home、/platform/upload/video/frame、/york/videoup、/platform/upload-manager/article","evidence":f"{MAIN} offset 357850 / 358331"},
 {"host":"t.bilibili.com","role":"B站动态发布页","evidence":f"{MAIN} offset 357850"},
 {"host":"space.bilibili.com","role":"B站个人空间（账号主页识别）","evidence":f"{MAIN} offset 328610"},
 {"host":"www.bilibili.com","role":"B站主站（识别备用域）","evidence":f"{MAIN} offset 1286825"},
 {"host":"channels.weixin.qq.com","role":"视频号助手：/platform","evidence":f"{MAIN} offset 674831"},
 {"host":"mp.weixin.qq.com","role":"微信公众号后台（账号识别域；草稿任务实际走 ai.liuliangfeng.com 后端）","evidence":f"{MAIN} offset 1286825"},
]

# ---------- tables ----------
tables = [
 {"name":"app_metadata","columns":["key TEXT PRIMARY KEY","value TEXT NOT NULL","createdAt TEXT","updatedAt TEXT"],"purpose":"应用元数据键值表"},
 {"name":"app_settings","columns":["key TEXT PRIMARY KEY","value TEXT NOT NULL","createdAt TEXT","updatedAt TEXT"],"purpose":"本地设置与加密凭据存放：bitbrowser.localApiUrl / bitbrowser.apiKeyEncrypted / bitbrowser.lastHealth / aiMcp.config / aiMcp.keySecret / aiWorkstation.desktopSessionTokenEncrypted / aiWorkstation.desktopMeta / system.settings"},
 {"name":"schema_migrations","columns":["id TEXT PRIMARY KEY","name TEXT","appliedAt TEXT"],"purpose":"SQLite 迁移记录"},
 {"name":"drafts","columns":["id TEXT PRIMARY KEY","title TEXT","body TEXT","personalNote TEXT","tagsRaw TEXT","tagsJson TEXT","contentMode TEXT（迁移列）","status TEXT","locked INTEGER","coverImageId TEXT","scheduleId TEXT","deletedAt TEXT","createdAt TEXT","updatedAt TEXT"],"purpose":"图文/视频草稿主表"},
 {"name":"media_assets","columns":["id TEXT PRIMARY KEY","draftId TEXT","type TEXT","absolutePath TEXT","filename TEXT","extension TEXT","sizeBytes INTEGER","sortOrder INTEGER","exists INTEGER","lastCheckedAt TEXT","derivedFromAssetId TEXT","cropMetaJson TEXT","generatedFileStatus TEXT","originalAbsolutePath TEXT（迁移列）","storageKey TEXT（迁移列）","storageMode TEXT（迁移列）","purpose TEXT（迁移列）","deletedAt TEXT","createdAt TEXT","updatedAt TEXT"],"purpose":"草稿素材（图/视频/封面）本地登记"},
 {"name":"platform_overrides","columns":["id TEXT PRIMARY KEY","draftId TEXT","platform TEXT","enabled INTEGER","title TEXT","body TEXT","tagsRaw TEXT","tagsJson TEXT","coverImageId TEXT","wechatCoverSource TEXT（迁移列）","deletedAt TEXT","createdAt TEXT","updatedAt TEXT"],"purpose":"按平台覆盖标题/正文/标签/封面"},
 {"name":"bitbrowser_profiles","columns":["id TEXT PRIMARY KEY","bitProfileId TEXT","displayName TEXT","source TEXT","status TEXT","boundIdentityId TEXT","httpEndpoint TEXT","wsEndpoint TEXT","lastOpenedAt TEXT","lastCdpCheckedAt TEXT","lastError TEXT","apiUpdatedAt TEXT","remoteStatus TEXT（迁移列）","runtimeStatus TEXT（迁移列）","debugPort INTEGER（迁移列）","importMethod TEXT（迁移列）","lastRemoteCheckedAt TEXT（迁移列）","lastRuntimeCheckedAt TEXT（迁移列）","ignoredAt TEXT（迁移列）","ignoredReason TEXT（迁移列）","lastObservedUrl TEXT（迁移列）","lastObservedTitle TEXT（迁移列）","lastObservedTabCount INTEGER（迁移列）","lastObservedPlatform TEXT（迁移列）","lastObservedAt TEXT（迁移列）","lastWindowCheckResult TEXT（迁移列）","lastWindowCheckMessage TEXT（迁移列）","lastVerifiedDetectorVersion TEXT（迁移列）","deletedAt TEXT","createdAt TEXT","updatedAt TEXT"],"purpose":"BitBrowser 窗口本地台账：窗口与运营身份绑定关系、CDP 端点与运行态"},
 {"name":"operation_identities","columns":["id TEXT PRIMARY KEY","name TEXT","groupName TEXT","bitProfileId TEXT","enabled INTEGER","deletedAt TEXT","createdAt TEXT","updatedAt TEXT"],"purpose":"运营身份（一个身份绑定一个 BitBrowser 窗口，窗口内可登多平台账号）"},
 {"name":"platform_accounts","columns":["id TEXT PRIMARY KEY","identityId TEXT","platform TEXT","displayName TEXT","status TEXT","bindingConfidence TEXT","avatarUrl TEXT","avatarHash TEXT","stableId TEXT","profileUrl TEXT","detectorVersion TEXT","lastDetectedAt TEXT","lastDetectionResult TEXT（迁移列）","wechatOfficialBindingSource TEXT（迁移列）","boundBitProfileId TEXT（迁移列）","lastVerifiedBitProfileId TEXT（迁移列）","platformMetadataJson TEXT（迁移列）","deletedAt TEXT","createdAt TEXT","updatedAt TEXT"],"purpose":"平台账号台账；不保存 cookie/token，只存识别摘要（昵称/头像哈希/稳定 ID/主页 URL）"},
 {"name":"publish_jobs","columns":["id TEXT PRIMARY KEY","draftId TEXT","titleSnapshot TEXT","contentHash TEXT","status TEXT","publishMode TEXT","executionMode TEXT","runMode TEXT","targetCount INTEGER","completedCount INTEGER","queueSource TEXT（迁移列）","contentMode TEXT（迁移列）","createdAt TEXT","startedAt TEXT","finishedAt TEXT","cancelledAt TEXT","errorCode TEXT","errorMessage TEXT"],"purpose":"发布任务主表"},
 {"name":"publish_targets","columns":["id TEXT PRIMARY KEY","jobId TEXT","draftId TEXT","platform TEXT","operationIdentityId TEXT","bitProfileId TEXT","platformAccountId TEXT","status TEXT","statusDetail TEXT","currentStep TEXT","attemptCount INTEGER","publishMode TEXT","executionMode TEXT","dryRun INTEGER","manualReservationId TEXT","lastEvidenceId TEXT","lastErrorCode TEXT","lastErrorMessage TEXT","contentMode TEXT（迁移列）","tagPolicy TEXT（迁移列）","progressJson TEXT（迁移列）","createdAt TEXT","startedAt TEXT","finishedAt TEXT"],"purpose":"任务在各平台账号上的执行目标"},
 {"name":"publish_attempts","columns":["id TEXT PRIMARY KEY","targetId TEXT","jobId TEXT","attemptNo INTEGER","status TEXT","executionMode TEXT","dryRun INTEGER","resultKind TEXT","startedAt TEXT","finishedAt TEXT","runnerId TEXT","stepsJson TEXT","errorCode TEXT","errorMessage TEXT","evidenceJson TEXT"],"purpose":"目标级重试记录，attemptNo 递增，留存步骤与证据 JSON"},
 {"name":"profile_execution_locks","columns":["profileId TEXT PRIMARY KEY","ownerTargetId TEXT","ownerAttemptId TEXT","runnerId TEXT","acquiredAt TEXT","heartbeatAt TEXT","expiresAt TEXT"],"purpose":"窗口执行锁，防止同一 BitBrowser 窗口并发操作（含心跳与租约过期）"},
 {"name":"manual_reservations","columns":["id TEXT PRIMARY KEY","profileId TEXT","ownerTargetId TEXT","reason TEXT","createdAt TEXT","expiresAt TEXT","releasedAt TEXT","releaseReason TEXT"],"purpose":"人工处理占位：目标转人工期间占用窗口"},
 {"name":"publish_evidence","columns":["id TEXT PRIMARY KEY","jobId TEXT","targetId TEXT","attemptId TEXT","type TEXT CHECK(type IN ('screenshot','log','dom_snapshot','error'))","filePath TEXT","summary TEXT","createdAt TEXT"],"purpose":"发布证据：截图/日志/DOM 快照/错误记录"},
 {"name":"schedule_plans","columns":["id TEXT PRIMARY KEY","draftId TEXT","titleSnapshot TEXT","targetSnapshotJson TEXT","platformsJson TEXT","publishMode TEXT","scheduledAt TEXT","status TEXT","jobId TEXT","contentMode TEXT（迁移列）","deletedAt TEXT","createdAt TEXT","updatedAt TEXT"],"purpose":"本地定时发布计划与派发状态；timezone 仅出现在请求 zod schema，未作为 DB 列落库"},
 {"name":"draft_action_batches","columns":["id TEXT PRIMARY KEY","requestId TEXT UNIQUE","requestFingerprint TEXT","previewId TEXT UNIQUE","action TEXT CHECK(action IN ('delete','publish'))","configJson TEXT","status TEXT CHECK(status IN ('processing','finished','interrupted'))","createdAt TEXT","updatedAt TEXT"],"purpose":"草稿批量动作（预览/提交/恢复）批次"},
 {"name":"draft_action_batch_items","columns":["batchId TEXT","draftId TEXT","orderIndex INTEGER","title TEXT","contentMode TEXT","expectedRevision TEXT","expectedMaterialSignature TEXT","status TEXT CHECK(status IN ('pending','job_created','enqueued','deleted','already_absent','failed','interrupted'))","jobId TEXT","errorCode TEXT","errorMessage TEXT","updatedAt TEXT","PRIMARY KEY(batchId,draftId)"],"purpose":"批量动作明细与内容指纹校验"},
]

risk_signals = [
 {"platform":"抖音","state":"login_required","regex":"/扫码登录|验证码登录|密码登录|请输入手机号|请输入验证码|登录即代表/","locator":f"{MAIN} offset 343803 detectDouyinPageState"},
 {"platform":"抖音","state":"verify_required","regex":"/安全验证|实名验证|请完成验证|滑块|管理员微信|验证码/","locator":f"{MAIN} offset 343906"},
 {"platform":"抖音","state":"risk_detected","regex":"/风险|违规|限制|账号异常|处罚|封禁/","locator":f"{MAIN} offset 343987"},
 {"platform":"小红书","state":"login_required","regex":"/登录|扫码|手机号|验证码登录/（且无账号证据）","locator":f"{MAIN} offset 351745"},
 {"platform":"小红书","state":"verify_required","regex":"/安全验证|滑块|请完成验证|验证码(?!登录)/","locator":f"{MAIN} offset 351968"},
 {"platform":"小红书","state":"risk_detected","regex":"/账号异常|账号存在风险|存在安全风险|访问受限|发布受限|功能受限|操作受限|因违规|违规处罚|暂时无法发布|无法发布|内容违规|操作频繁/","locator":f"{MAIN} offset 351977"},
 {"platform":"B站","state":"LOGIN_REQUIRED","regex":"/扫码登录|密码登录|短信登录/","locator":f"{MAIN} offset 622266"},
 {"platform":"B站","state":"VERIFY_REQUIRED","regex":"/短信验证|验证码|安全验证|动态使用规范/","locator":f"{MAIN} offset 622266"},
 {"platform":"B站","state":"RISK_DETECTED","regex":"/操作频繁|账号异常|访问受限/","locator":f"{MAIN} offset 622327"},
 {"platform":"视频号/公众号","state":"needs_manual","regex":"/验证码|接收短信验证码|获取验证码|安全验证|实名验证|滑块|风险|违规|限制|账号异常/","locator":f"{MAIN} offset 720763"},
 {"platform":"通用弹窗","state":"verification_modal / risk_modal","regex":"verification_modal: 安全验证|实名验证|管理员微信|验证码|滑块|请完成验证|扫码确认；risk_modal: 风险|违规|限制|账号异常|处罚|封禁|能力不可用","locator":f"{MAIN} offset 747083"},
]

answers = [
 {
  "q":"login",
  "conclusion":"登录态来自 BitBrowser 指纹浏览器内的真实网页登录：App 不内嵌登录页、不提供 cookie/token 粘贴框。流程为「运营身份 → 绑定的 BitBrowser 窗口 → 打开平台创作中心/登录页 → 用户在该窗口手动完成登录 → CDP 读取页面 DOM 识别账号昵称/头像/稳定 ID」。平台会话本身不落地本机数据库；本机只存识别摘要（platform_accounts 表，无 cookie/token 列）。本机保存的凭据只有三类，均经 Electron safeStorage 加密后写入 SQLite 的 app_settings 表，前缀 safeStorage:v1:，加密不可用时回退明文前缀 plain:v1:：① MCP 访问密钥 lf_mcp_*；② BitBrowser 本地接口 API Token（可选）；③ AI 工作站桌面会话令牌。多账号隔离由 BitBrowser 窗口（profile）承担：一个 operation_identity 绑定一个 bitProfileId，一个窗口内可登多个平台账号；platform_accounts 以 (identityId, platform) 唯一索引归属。未发现 Electron session/partition 层面的账号隔离代码（无 session.defaultSession、session.fromPartition、partition、cookies.set/get 调用）。",
  "confidence":"confirmed",
  "evidence":[
   {"file":PRELOAD,"locator":"platformAccount.startLoginBinding / startRelogin / completeLoginBinding / openLoginPage；bitbrowser.openProfile / cdpSmoke","snippet":"platformAccountStartLoginBinding: \"platformAccount:startLoginBinding\", platformAccountStartRelogin: \"platformAccount:startRelogin\", ... bitbrowserOpenProfile: \"bitbrowser:openProfile\", bitbrowserCdpSmoke: \"bitbrowser:cdpSmoke\""},
   {"file":MAIN,"locator":"offset 991300 PlatformAccountLoginBindingService.startLoginBinding","snippet":"async startLoginBinding(input) { const identity = this.dependencies.identityRepository.getIdentityOrThrow(input.identityId); const target = PLATFORM_ACCOUNT_DETECTION_TARGETS[input.platform]; ..."},
   {"file":MAIN,"locator":"offset 993596 登录绑定成功提示","snippet":"status: \"started\", message: `已打开 ${identity.name} 的真实 BitBrowser 窗口，并跳转到${target.label}登录 / 创作者中心页面。请完成登录后再开始检测。`"},
   {"file":MAIN,"locator":"offset 969018 detectXhsAccount（CDP 采集 DOM 事实识别账号）","snippet":"await adapter.waitForAccountStableCandidate(controller, ...); const probe = await adapter.collectReadonlyFacts(controller, {...}); return { detection: adapter.detectAccount(probe.facts, account), pageState: probe.pageState, detectUrl: adapter.accountHomeUrl ...};"},
   {"file":MAIN,"locator":"offset 191219 platform_accounts 建表（迁移 202608220006）","snippet":"CREATE TABLE IF NOT EXISTS platform_accounts ( id TEXT PRIMARY KEY, identityId TEXT NOT NULL, platform TEXT CHECK(platform IN ('xhs','douyin','channels','wechat')), displayName TEXT, status TEXT, bindingConfidence TEXT, avatarUrl TEXT, avatarHash TEXT, stableId TEXT, profileUrl TEXT, ... ) —— 无 cookie / token / session 列。"},
   {"file":MAIN,"locator":"offset 169395 / 172440 safeStorage 封装；1052342 工作站会话令牌","snippet":"SAFE_STORAGE_PREFIX = \"safeStorage:v1:\"; PLAINTEXT_FALLBACK_PREFIX = \"plain:v1:\"; ... desktopSessionTokenEncrypted: \"aiWorkstation.desktopSessionTokenEncrypted\""},
   {"file":MAIN,"locator":"定向检索：session.defaultSession / session.fromPartition / partition / cookies.set / cookies.get 命中数均为 0","snippet":"grep 结果：session.defaultSession=0, session.fromPartition=0, partition:=0, .cookies.set/get/remove/flush=0, webContents.session=0。"},
   {"file":REN,"locator":"账号绑定说明文案；访问令牌可选字段","snippet":"一个比特窗口对应一个运营身份；窗口内可以登录多个平台账号。 / 可选；仅在比特窗口开启访问令牌时填写。 / 不会清理比特窗口 Cookie。"},
  ],
 },
 {
  "q":"publish",
  "conclusion":"发布走「BitBrowser 本地开放接口 + CDP 直连网页自动化」混合链路，不是官方开放接口封装，也不是 Electron 内嵌脚本注入：① 通过本地 HTTP 接口 http://127.0.0.1:54345 的 /browser/open 打开对应指纹窗口；② 从 /json/list（或 /json/new?<url>）取该标签的 webSocketDebuggerUrl；③ 主进程 WebSocket 建 CDP 传输，用 Page.navigate / Runtime.evaluate / DOM.querySelector(All) / DOM.setFileInputFiles / Input.insertText / Input.dispatchMouseEvent 在真实创作中心页面上完成填表、传图、点发布。客户端不直接 fetch 小红书 /api/sns/web 之类私有接口：全包仅有的一处 sns 路径是对 edith.xiaohongshu.com/web_api/sns/capa/postgw/query_transcode 的网络监听，用来判断视频转码完成。公众号（wechat）例外：账号授权与草稿任务走 ai.liuliangfeng.com 私有后端（OAuth 授权链接 + article/newspic 草稿任务轮询），不在浏览器里投稿。",
  "confidence":"confirmed",
  "evidence":[
   {"file":MAIN,"locator":"offset 271529 / 271658 / 271782 BitBrowser 本地接口路径","snippet":"listProfiles: ... this.post(\"/browser/list\", ...); openProfile: ... this.post(\"/browser/open\", ...); listOpenPorts: ... this.post(\"/browser/ports\", ...)"},
   {"file":MAIN,"locator":"offset 50050 默认本地地址","snippet":"const DEFAULT_BITBROWSER_LOCAL_API_URL = \"http://127.0.0.1:54345\";"},
   {"file":MAIN,"locator":"offset 614753 / 616000 CDP WebSocket 传输","snippet":"const socket = new WebSocketCtor(wsEndpoint); ... socket.send(JSON.stringify({ id: id2, method, params: params ?? {} }));"},
   {"file":MAIN,"locator":"offset 554588 Page.navigate；562120 DOM.setFileInputFiles；578041 Input.insertText；592662 Runtime.evaluate","snippet":"await transport.send(\"Page.navigate\", { url }); ... await this.send(\"DOM.setFileInputFiles\", { nodeId, files }); ... await this.send(\"Input.insertText\", { text: chunk }); ... await this.send(`Runtime.evaluate`, { expression: ... })"},
   {"file":MAIN,"locator":"offset 353181 小红书页面常量","snippet":"XHS_CREATOR_HOME_URL = \"https://creator.xiaohongshu.com/new/home\"; XHS_PUBLISH_URL = \"https://creator.xiaohongshu.com/publish/publish\"; XHS_VIDEO_PUBLISH_URL = \"https://creator.xiaohongshu.com/publish/publish?from=homepage&target=video\";"},
   {"file":MAIN,"locator":"offset 345633 抖音页面常量","snippet":"DOUYIN_CREATOR_HOME_URL = \"https://creator.douyin.com/creator-micro/home\"; DOUYIN_UPLOAD_URL = \"https://creator.douyin.com/creator-micro/content/upload\";"},
   {"file":MAIN,"locator":"offset 357850 / 358331 B站页面常量","snippet":"BILIBILI_DYNAMIC_URL = \"https://t.bilibili.com/\"; BILIBILI_VIDEO_URL = \"https://member.bilibili.com/platform/upload/video/frame\"; ... [\"/platform/upload/video/frame\", \"/york/videoup\"]"},
   {"file":MAIN,"locator":"offset 915155 仅监听转码接口，不主动调用","snippet":"url.hostname === \"edith.xiaohongshu.com\" && url.pathname === \"/web_api/sns/capa/postgw/query_transcode\" && entry.startTime >= ... && entry.responseStatus >= 200 ..."},
   {"file":MAIN,"locator":"offset 619422 上传域判定","snippet":"url.hostname === \"ros-upload.xiaohongshu.com\" || /^ros-upload(?:-d\\d+)?\\.xhscdn\\.com$/u.test(url.hostname); ... url.pathname.startsWith(\"/spectrum/\")"},
   {"file":MAIN,"locator":"offset 1047000 公众号草稿任务走后端","snippet":"this.requestJson(\"/api/desktop/wechat-official/article-draft-jobs\", ...); ... \"/api/desktop/wechat-official/newspic-draft-jobs\""},
   {"file":MAIN,"locator":"fetch 调用清点（7 处）","snippet":"① BitBrowser 本地 POST；② 健康检查 GET；③ CDP fetchJson(/json/version,/json/list)；④ AiWorkstationClient /api/desktop/*；⑤ MCP handler.fetch；⑥ KeyLicenseClient /api/verify|/api/activate；⑦ net.fetch 静态资源。无一处直连平台发布接口。"},
  ],
 },
 {
  "q":"isolation",
  "conclusion":"账号隔离模型：运营身份（operation_identities）↔ BitBrowser 窗口（bitbrowser_profiles.bitProfileId）一一绑定，平台账号挂在身份下；同一 BitBrowser 窗口永远串行执行（全局并发 1–8，并发只按窗口计数），窗口级执行锁表 profile_execution_locks + 人工占位表 manual_reservations 防并发踩踏。隔离手段完全外包给 BitBrowser 指纹浏览器：桌面端代码内未发现代理配置字段、UA 改写、时区改写、canvas/webgl 伪装（代码里出现的 canvas/webgl/fingerprint 字样均为页面内封面缩略图哈希比对，不是设备指纹伪造）。代理/UA/时区/指纹的实际配置只能在 BitBrowser 客户端侧完成，本工作台不读取也不下发这些参数。",
  "confidence":"confirmed",
  "evidence":[
   {"file":MAIN,"locator":"operation_identities 建表；bitbrowser_profiles.boundIdentityId 唯一索引","snippet":"operation_identities(id, name, groupName, bitProfileId, enabled ...); CREATE UNIQUE INDEX ... bitbrowser_profiles_bound_identity_active_uidx ON bitbrowser_profiles (boundIdentityId) WHERE deletedAt IS NULL AND boundIdentityId IS NOT NULL;"},
   {"file":MAIN,"locator":"offset 1539325 / 1539597 并发控制","snippet":"const concurrency = Math.max(1, Math.min(settings.globalConcurrency, 8)); ... if (isWebPlatform(target.platform) && (target.executionMode === \"platform\" || target.bitProfileId)) ..."},
   {"file":REN,"locator":"并发文案","snippet":"全局并发数必须在 1-8 之间；同一比特窗口仍永远串行。 / 只统计执行中的比特窗口；同一个窗口永远串行，待处理 / 待人工不占并发。"},
   {"file":MAIN,"locator":"定向检索：proxy 字段 0、userAgent 0、timezoneId 0、partition 0","snippet":"proxy[A-Za-z]*: =0; userAgent =0; timezoneId =0; partition: =0。proxy 仅出现在日志脱敏正则 proxyPassword/proxy_password 中。"},
   {"file":MAIN,"locator":"offset 654361 / 860888 页面内封面哈希（非指纹伪装）","snippet":"const canvases=Array.from(dialogs[0].querySelectorAll('canvas'))... pixels=canvas.getContext('2d').getImageData(...); let hash=2166136261... —— 用于确认封面图是否被替换，不是设备指纹。"},
   {"file":MAIN,"locator":"offset 284617 打开窗口后回写 http/ws 端点","snippet":"this.db.prepare(UPDATE bitbrowser_profiles SET httpEndpoint=?, wsEndpoint=?, debugPort=?, status=?, runtimeStatus=?...)"},
  ],
 },
 {
  "q":"ratelimit",
  "conclusion":"节奏控制只有固定轮询间隔与两级固定退避，没有拟人化节奏套件：① 任务级退避：等待锁 10 秒、执行报错 30 秒固定退避（无 jitter、不指数增长）；② 页面等待轮询 200/250/500/800ms 固定间隔；③ 逐字输入 delayMs 可选（Input.insertText 按字切片 + sleep），鼠标悬停 120ms、鼠标移动延迟可选；④ 目标级重试：publish:retryTarget 人工/AI 触发重入队，attemptNo 递增，抖音图文上传有专属重试判定。未发现：每日/每号发布上限、随机发布间隔、拟人打字速度曲线、滚动/随机点击等模拟人工动作、代理/IP 轮换、验证码/滑块/极验自动过码。风控识别做的是「页面状态识别 → 转人工」：识别到登录态失效、安全验证/滑块、账号异常/风险/违规/封禁/操作频繁等文案后，目标置为 waiting_manual/needs_manual 并保留窗口，不自动破解验证。",
  "confidence":"confirmed",
  "evidence":[
   {"file":MAIN,"locator":"offset 1307305 deferJob；DEFAULT_LOCK_BACKOFF_MS=1e4 / DEFAULT_ERROR_BACKOFF_MS=3e4","snippet":"const delayMs = reason === \"waiting_lock\" ? this.getLockBackoffMs() : this.getErrorBackoffMs(); ... getLockBackoffMs() { return Math.max(100, this.options.lockBackoffMs ?? DEFAULT_LOCK_BACKOFF_MS); }"},
   {"file":MAIN,"locator":"offset 559231 / 570468 / 572621 固定轮询","snippet":"waitForExpression(expression, timeoutMs = 1e4, intervalMs = 250); ... await sleep$4(200); ... await sleep$4(50);"},
   {"file":MAIN,"locator":"offset 577861 逐字输入延迟；580413 鼠标移动延迟；583989 悬停 120ms","snippet":"async insertText(value, delayMs = 0) { const chunks = delayMs > 0 ? Array.from(value) : [value]; ... await sleep$4(delayMs); } ... await sleep$4(120);"},
   {"file":MAIN,"locator":"offset 343803 抖音页面状态机","snippet":"if (/扫码登录|验证码登录|密码登录|请输入手机号|请输入验证码|登录即代表/u.test(text)) return \"login_required\"; if (/安全验证|实名验证|请完成验证|滑块|管理员微信|验证码/u.test(text)) return \"verify_required\"; if (/风险|违规|限制|账号异常|处罚|封禁/u.test(text)) return \"risk_detected\";"},
   {"file":MAIN,"locator":"offset 351968 小红书阻断文案","snippet":"/安全验证|滑块|请完成验证|验证码(?!登录)/u.test(blockingText) → verify_required; /账号异常|账号存在风险|存在安全风险|访问受限|发布受限|功能受限|操作受限|因违规|违规处罚|暂时无法发布|无法发布|内容违规|操作频繁/u.test(...) → risk_detected"},
   {"file":MAIN,"locator":"offset 622266 B站弹窗识别","snippet":"if(/扫码登录|密码登录|短信登录/.test(t))return 'LOGIN_REQUIRED';if(/短信验证|验证码|安全验证|动态使用规范/.test(t))return 'VERIFY_REQUIRED';if(/操作频繁|账号异常|访问受限/.test(t))return 'RISK_DETECTED';"},
   {"file":MAIN,"locator":"offset 1036090 / 1081030 重试通道（人工与 AI 两个入口）","snippet":"await desktopLicenseService.assertCanUseProtectedFeature(\"publish.retryTarget\"); return publishService.retryTarget(input, (jobId) => publishDispatcher.enqueueJob({ jobId, source: \"human\" }));"},
   {"file":MAIN,"locator":"offset 430756 getDouyinImageUploadRetryAttempt（抖音图文上传专属重试判定）","snippet":"function getDouyinImageUploadRetryAttempt(target, attempts) { if (target.platform !== \"douyin\" || target.contentMode !== \"image_text\" || target.executionMode !== \"platform\") return; const lastAttempt = attempts.at(-1); if (lastAttempt?.status !== \"failed\" || lastAttempt.errorCode !== \"UPLOAD_FAILED\" || lastAttempt.resultKind !== \"failed_before_manual\") return; ..."},
   {"file":MAIN,"locator":"未发现项检索：dailyLimit / maxPerDay / 每日 / 每天 / jitter / 代理 / 指纹伪装 / 滑块破解 / captcha solver 命中 0","snippet":"dailyLimit=0, maxPerDay=0, 每日=0, 每天=0, jitter=0; 验证码/滑块仅出现在状态识别正则，无求解器调用。"},
  ],
 },
 {
  "q":"dedup",
  "conclusion":"图片侧只做格式归一与裁剪缩放，不做反查重：sharp 用于读取元数据、EXIF 方向旋转、白底 flatten、PNG/JPEG 编码、封面裁剪与按宽度缩放压缩；未发现水印、composite 贴图、EXIF 重写、像素级扰动/哈希随机化。文案侧本地不含任何大模型改写链路：未发现本地 LLM/远端模型调用、改写 prompt、标题/正文随机化或同义词替换（代码中 model/prompt 字样属于 MCP 协议资源与 DB schema 命名，不是文案生成）。标签层唯一的「去重」是提交前校验标签去重与长度。内容差异化生产依赖外部（另一产品或 AI 工作站侧），本工作台只搬运已写好的标题/正文/素材。",
  "confidence":"confirmed",
  "evidence":[
   {"file":MAIN,"locator":"offset 498729 图片归一化（sharp）","snippet":"const { default: sharp } = await import(\"sharp\"); const metadata = await sharp(file.absolutePath).metadata(); bytes = await sharp(file.absolutePath).rotate().flatten({ background: \"#ffffff\" }).png().toBuffer();"},
   {"file":MAIN,"locator":"offset 1504182 正文图按宽缩放 JPEG；1505140 封面裁剪缩放","snippet":"sharp(input.sourcePath,...).rotate().resize({ width: input.maxWidth, withoutEnlargement: true }).flatten(...).jpeg({ mozjpeg: true, quality: input.quality })...; .extract({...}).resize(input.outputWidth, input.outputHeight, { fit: \"fill\" }).jpeg({ quality: 90 })"},
   {"file":MAIN,"locator":"未发现项：watermark=0, composite=0, exif=0, ensureExif=0, rewrite=0, 改写=0, 去重(除标签校验)=1","snippet":"watermark: 0; composite: 0; exif: 0; rewrite: 0; 改写: 0; 去重: 1（BILIBILI_TAGS_INVALID 校验文案「去重标签」）。"},
   {"file":MAIN,"locator":"offset 1314391 标签去重校验","snippet":"tags.length > 10 || f.tags.some((t) => t.length > 20))) issues.push(issue(\"BILIBILI_TAGS_INVALID\", \"B站视频需要1–10个去重标签，单标签最多20个UTF-16单元。\"));"},
   {"file":MAIN,"locator":"prompt/model 命中性质核对","snippet":"prompt: 31 处均为 MCP prompts/list、registerPrompt 与资源命名；model: 14 处均为 DB model/schema 命名，无模型端点、无改写 prompt 字符串。"},
  ],
 },
 {
  "q":"shared_backend",
  "conclusion":"本客户端硬编码的后端只有两组：授权服务 key.liuliangfeng.com（/api/verify、/api/activate，提交设备 ID、授权密钥、微信昵称/微信号）与 AI 工作站 ai.liuliangfeng.com（设备会话 device-sessions 起始/轮询/吊销、公众号授权与草稿任务、素材上传 /api/desktop/assets）。账号池不经过后端集中托管：平台账号台账在本机 SQLite，会话在 BitBrowser 窗口；后端只存设备会话令牌与公众号授权绑定元数据。本包内未发现与「虚拟笔记工具 2.1.0」「Chrome 扩展 流量蜂小红书采集助手」共享账号池或共用采集域名的代码：renderer/main 中 采集=0、插件=0、账号池/accountPool/syncAccounts=0；中文「扩展」0 命中，英文 extension 79 处均为素材文件扩展名 schema 字段与 chrome-extension:// URL 判定。两者是否在服务端共享同一账号体系，仅凭本客户端包无法确认（dead end）。",
  "confidence":"probable",
  "evidence":[
   {"file":MAIN,"locator":"offset 1729082 授权服务常量与端点","snippet":"const KEY_LICENSE_DEFAULT_BASE_URL = \"https://key.liuliangfeng.com\"; const DESKTOP_LICENSE_APP_ID = \"liuliangfeng_publisher_desktop\"; ... verify: POST /api/verify; activate: POST /api/activate"},
   {"file":MAIN,"locator":"offset 78346 工作站默认地址","snippet":"const AI_WORKSTATION_DEFAULT_BASE_URL = \"https://ai.liuliangfeng.com\"; const AI_WORKSTATION_BASE_URL_SOURCES = [\"default\", \"custom\"];"},
   {"file":MAIN,"locator":"offset 1044610 / 1045183 / 1045610 设备会话","snippet":"/api/desktop/device-sessions/start; GET /api/desktop/device-sessions/{deviceCode}; /api/desktop/device-sessions/revoke"},
   {"file":MAIN,"locator":"公众号后端端点","snippet":"/api/desktop/wechat-official/auth/start; /api/desktop/wechat-official/accounts; /api/desktop/wechat-official/article-draft-jobs; /api/desktop/wechat-official/newspic-draft-jobs; /api/desktop/assets"},
   {"file":MAIN,"locator":"定向检索：共享账号池关键词 0 命中","snippet":"采集: 0; 插件: 0; 账号池: 0; accountPool: 0; syncAccounts: 0; 中文「扩展」: 0; extension: 79（素材文件扩展名 zod/DB 字段、日志过滤器、chrome-extension:// URL 判定）。"},
   {"file":REN,"locator":"renderer 主机清单（除 w3.org/react.dev 外仅一个后端）","snippet":"renderer 主机仅 ai.liuliangfeng.com ×1、react.dev、www.w3.org；key.liuliangfeng.com 不出现在 renderer，只在 main 进程授权客户端。"},
  ],
 },
]

dead_ends = [
 "未发现 cookie/token 粘贴登录 UI：renderer 中 cookie 仅 1 处解释性文案，无输入框与解析逻辑；main 无 cookies.set/get 调用。",
 "未发现代理配置：代码内无 proxy 字段下发，代理只能在 BitBrowser 侧配置。",
 "未发现设备指纹伪装：UA/时区/canvas/webgl 均不在桌面端改写；canvas 哈希仅用于封面比对。",
 "未发现水印、EXIF 重写、像素扰动、图片哈希随机化。",
 "未发现文案 AI 改写：无模型端点、无改写 prompt、无标题/正文随机化。",
 "未发现每日/每号发布上限与随机发布间隔配置；无拟人滚动/随机点击动作。",
 "未发现验证码/滑块/极验自动求解：识别到验证态即转人工。",
 "未发现直连小红书/抖音私有发布接口（/api/sns/web 等）；平台动作全部经 CDP 在网页内完成。",
 "未发现与采集助手扩展、虚拟笔记工具共享账号池的代码证据；服务端是否共池需另取后端或扩展包验证。",
 "本地 MCP 服务虽内置 hono/@modelcontextprotocol 依赖，但对外只暴露 publisher.* 工具给本地 AI Agent，不是面向平台的接口通道。",
]

package = {
 "name":"liuliangfeng-desktop",
 "productName":"流量蜂矩阵发布工作台",
 "version":"1.7.0",
 "main":MAIN,
 "type":"module",
 "dependencies":{
  "@hono/node-server":"1.19.17","@modelcontextprotocol/hono":"2.0.0","@modelcontextprotocol/server":"2.0.0",
  "better-sqlite3":"13.0.3","hono":"4.11.4","sharp":"0.35.3","zod":"4.2.1"
 },
 "platforms":["xhs 小红书","douyin 抖音","channels 视频号","wechat 公众号","bilibili B站"],
 "dbPath":"<userData>/data/liuliangfeng.sqlite3（better-sqlite3，可由 storage-root.json 改根目录）",
 "entryFiles":[MAIN, PRELOAD, REN],
}

result = {
 "partition":"W5",
 "package":package,
 "answers":answers,
 "domains":domains,
 "tables":tables,
 "ipc_channels":ipc,
 "risk_signals":risk_signals,
 "dead_ends":dead_ends,
}

json_path = os.path.join(WORK, "W5_发布工作台.json")
io.open(json_path, "w", encoding="utf-8").write(json.dumps(result, ensure_ascii=False, indent=2))
print("JSON written:", json_path, os.path.getsize(json_path))
