# A 分区 · 站点技术穿透 —— data.liuliangfeng.com（流量蜂虚拟选品中心）

- 调查对象：`https://data.liuliangfeng.com`（站名「流量蜂虚拟选品中心」）
- 取证时间：2026-12-23 10:50–11:03 CST（北京时间）
- 取证边界：仅采集公开可读内容（HTML / JS / CSS / 响应头 / 证书 / 公开第三方元信息）；**未登录、未爆破、未抓取付费内容、未绕过任何登录态**。未登录时 `/api/v1/*` 全部返回 401 `LOGIN_REQUIRED`，属正常行为。
- 证据落盘：原始前端产物、响应头、crt.sh 快照存于同目录 `work_A/`（`index.html`、`assets/`、`crtsh.json`、`parent_index.html`）。
- 可信度档位：`confirmed`（官方/主体自述且可回读原文）／`probable`（多方二手一致，无一手原文）／`unverified`（单方传闻或推不出原文）。

---

## 1. 前端产物清单

### 1.1 index.html 结构（公开直读）

`index.html` 共 1064 字节，SPA 挂载点 `<div id="app">`，无内联业务脚本、无 meta description/keywords、无第三方统计脚本。

原文关键行（2026-12-23 10:50 CST，`https://data.liuliangfeng.com/`）：

```html
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="icon" type="image/png" href="/brand-logo.png">
<title>流量蜂虚拟选品中心</title>
<script type="module" crossorigin src="/assets/index-C4G7LAH8.js"></script>
<link rel="modulepreload" crossorigin href="/assets/runtime-core.esm-bundler-YmvM1XHZ.js">
<link rel="modulepreload" crossorigin href="/assets/runtime-dom.esm-bundler-SS4DATuk.js">
<link rel="modulepreload" crossorigin href="/assets/request-CrY9JU6o.js">
<link rel="modulepreload" crossorigin href="/assets/css-Dg_B2VPE.js">
<link rel="modulepreload" crossorigin href="/assets/format-oWudErjt.js">
<link rel="modulepreload" crossorigin href="/assets/QueryState-DKPxENS8.js">
<link rel="stylesheet" crossorigin href="/assets/css-cyJZB4WD.css">
<link rel="stylesheet" crossorigin href="/assets/QueryState-C6C-b8y3.css">
<link rel="stylesheet" crossorigin href="/assets/index-Bczaia5t.css">
</head><body><div id="app"></div></body>
```

〔来源：`https://data.liuliangfeng.com/`｜抓取时间 2026-12-23 10:50 CST｜原文直引：`<title>流量蜂虚拟选品中心</title>`；`<div id="app">`〕

### 1.2 资产清单（本地落盘后按文件统计，2026-12-23 10:52–10:56 CST）

入口 HTML 与 manifest 之外的懒加载 chunk 由 entry bundle 内 `__vite__mapDeps` 反解，两轮补齐后全部 22 个 JS/CSS 产物 + 1 个品牌图（`brand-logo.png`）。

| 文件 | 类型 | 字节 | 说明 |
|---|---|---:|---|
| `index-C4G7LAH8.js` | JS 入口 | 297,199 | 主应用、路由、页面组件、登录/收藏/提交逻辑 |
| `runtime-core.esm-bundler-YmvM1XHZ.js` | JS | 68,016 | Vue 3 运行时核心（runtime-core） |
| `runtime-dom.esm-bundler-SS4DATuk.js` | JS | 13,502 | Vue 3 运行时 DOM（runtime-dom） |
| `request-CrY9JU6o.js` | JS | 2,068 | 原生 fetch 封装：会话、dataset_id 透传、错误码映射 |
| `css-Dg_B2VPE.js` | JS | 21,678 | 样式/图标依赖 chunk |
| `format-oWudErjt.js` | JS | 2,097 | 数字/精度格式化工具 |
| `QueryState-DKPxENS8.js` | JS | 27,744 | 查询状态（筛选/排序/分页） |
| `chartTheme-CjbK9ojt.js` | JS | 440,027 | 图表库（ECharts + zrender 打包） |
| `OverviewCharts-D-FHgedv.js` | JS | 20,188 | 概览图表组件 |
| `TrendPanel-C1ALLnfM.js` | JS | 108,726 | 趋势面板组件 |
| `TrendHoverCard-BPLosh6s.js` | JS | 1,397 | 趋势悬浮卡 |
| `MonitorDetailDrawer-DooWv-Yo.js` | JS | 19,351 | 监控详情抽屉 |
| `MonitorDetailDrawer-Bi2NObPi.css` | CSS | 4,959 | 抽屉样式 |
| `ManagePage-ByAtLZ6g.js` | JS | 16,439 | 数据管理后台（运营视图） |
| `ManagePage-BKYLL9Gk.css` | CSS | 1,156 | 管理页样式 |
| `AddMonitorDialog-DUxujIi5.js` | JS | 5,243 | 添加监控弹窗（提交记录） |
| `MonitorSources-MIGEIZ4c.js` | JS | 1,513 | 来源信息子组件 |
| `ObservationHistory-9dCoLoy2.js` | JS | 1,805 | 观测历史子组件 |
| `css-cyJZB4WD.css` | CSS | 7,857 | 全局基础样式 |
| `QueryState-C6C-b8y3.css` | CSS | 21,051 | 查询状态样式 |
| `index-Bczaia5t.css` | CSS | 102,039 | 主样式表 |
| `rolldown-runtime-DK3Fl9T5.js` | JS | 158 | Rolldown 运行时桩 |
| `brand-logo.png` | 图片 | 508,158 | 站点图标/品牌图（HTML 内 favicon 引用） |

- JS/CSS 合计约 1.18 MB（不含品牌图）。〔来源：本地 `work_A/assets/` 文件清单｜抓取时间 2026-12-23 10:56 CST〕
- 静态资源响应头：`Cache-Control: public, max-age=31536000, immutable`，`ETag: "6af9736f-488ef"`，`Last-Modified: Sun, 15 Nov 2026 08:55:11 GMT`；HTML 为 `Cache-Control: no-cache`。〔来源：`https://data.liuliangfeng.com/assets/index-C4G7LAH8.js` HEAD｜2026-12-23 10:57 CST〕

### 1.3 框架 / 库指纹（bundle 内可读特征串；版本号被压缩剥离的均标注 unverified）

| 项 | 判定 | 依据字符串（bundle 原文） | 可信度 |
|---|---|---|---|
| Vue 主版本 | Vue 3 | chunk 名 `runtime-core.esm-bundler-*.js`、`runtime-dom.esm-bundler-*.js`，与 Vue 3 官方 `@vue/runtime-core` ESM bundler 产物命名一致；运行时核心/运行时 DOM 分包 | confirmed（主版本）；精确 semver **unverified**（bundle 内无 `version:"3.x.x"` 串） |
| 图表库 | ECharts（含 zrender） | chunk 内实例标记 `_echarts_instance_`；`echarts` 字符串出现 2 次；`CanvasPainter`、`CoordinateSystem`、矩阵/向量运算（zrender 内部数学）；440 KB 体积与 ECharts 打包体量吻合 | probable（库身份）；精确版本 **unverified**（无 semver 串） |
| 组件库 | Element Plus | 组件标签 `el-select`、`el-dialog`、`el-checkbox`、`el-checkbox-group`、`el-tooltip`、`el-tag`、`el-scrollbar`、`el-option`、`el-option-group`、`el-icon`、`el-select-menu`；文档引用 `https://element-plus.org/...` | probable；精确版本 **unverified** |
| 构建工具 | Vite + Rolldown（Rolldown 模式） | `rolldown-runtime-DK3Fl9T5.js` chunk；`vite:preloadError` 事件；`__vite__mapDeps` 懒加载映射；模块预加载链路为 Vite 构建产物 | confirmed（构建链路）；工具链精确版本 unverified |
| 路由 | vue-router（推断） | 模板内 `RouterLink` 组件被引用，路径含 `/goods`、`/shops`、`/login`、`/manage`、`/monitor`；minify 后库名不可见 | probable |
| HTTP 层 | 原生 fetch（无 axios） | `request-CrY9JU6o.js` 内 `fetch(i, {method:"GET", credentials:"same-origin", headers:{Accept:"application/json"}})`；无 axios 标记 | confirmed |
| 第三方统计/埋点 | 未检出 | bundle 与 HTML 内未检出 `51.la`、`hm.baidu`、`cnzz`、`umeng`、`gtag`、`googletag`、`sensorsdata`、`sentry` 等标记（父站首页 HTML 同样未检出） | confirmed（在已采集范围内） |
| CDN | 未使用外部 CDN | 全部 JS/CSS/图片同源 `/assets/`、`/brand-logo.png`；响应头无 `X-Cache`、`CF-Ray`、`X-Tencent-Cdn` 等 CDN 指纹 | confirmed |

〔来源：`work_A/assets/` 各 bundle 正则检索｜抓取时间 2026-12-23 11:00–11:02 CST｜特征串见 `runtime-core.esm-bundler-`、`_echarts_instance_`、`vite:preloadError`、`rolldown-runtime-`〕

### 1.4 部署指纹（响应头 / 证书 / CORS）

| 项 | 观测值 | 来源 |
|---|---|---|
| Web 服务器 | `Server: nginx`（版本号被掩码，未返回 `nginx/1.18.0` 这类版本串） | `https://data.liuliangfeng.com/` 响应头｜2026-12-23 10:50 CST |
| 上游/托管 | A 记录 `data.liuliangfeng.com → 1.117.60.101`；`ip-api.com` 归属 AS45090 Shenzhen Tencent Computer Systems（腾讯云）；区域标注 Shanghai（区域标签未二次复核） | DNS 解析 + `http://ip-api.com/json/1.117.60.101`｜2026-12-23 10:58 CST |
| 父域站点 | `liuliangfeng.com` / `www` → `110.40.201.89`，nginx/1.18.0 (Ubuntu)，`X-Powered-By: Next.js`，`x-nextjs-cache: HIT` | `https://liuliangfeng.com/` 响应头｜2026-12-23 10:59 CST |
| TLS 证书 | Subject `CN=data.liuliangfeng.com`；Issuer `CN=YR2, O=Let's Encrypt, C=US`；有效期 2026-12-17 20:58 → 2027-03-17 20:58；Serial `0566BADEA5C021568E12A3A7436D62660186`；Thumbprint `8D5AC326C6534277C3BC3832FDB763B8B49285FB` | SslStream 直连握手读取｜2026-12-23 10:57 CST |
| CORS | API 响应无 `Access-Control-Allow-Origin` 头；fetch 凭证 `credentials:"same-origin"`；站点为同源 SPA，未见跨域开放 | `https://data.liuliangfeng.com/api/v1/workbench/me`（带 `Origin: https://example.com`）｜2026-12-23 10:57 CST |
| 安全响应头 | `X-Content-Type-Options: nosniff`；未返回 HSTS、CSP、`X-Frame-Options`（父站有 HSTS `max-age=31536000; includeSubDomains`） | 数据站根响应头｜2026-12-23 10:57 CST |
| HTTP→HTTPS | 80 端口 `301 Moved Permanently` → `https://data.liuliangfeng.com/` | `http://data.liuliangfeng.com/`｜2026-12-23 10:57 CST |
| 页面更新时间 | HTML/JS/图片 `Last-Modified: 2026-11-15 08:55:11 GMT` | 静态资源响应头｜2026-12-23 10:57 CST |

---

## 2. 接口面全表（从 bundle 正则提取；未与实际响应比对）

### 2.1 通行规则（`request-CrY9JU6o.js` 原文）

- 端点白名单正则：`/^\/api\/v1\/[\w/:-]+$/`；非白名单抛 `INVALID_ENDPOINT`。
- 鉴权：`credentials:"same-origin"`（Cookie 会话），**未使用 Bearer/Token 头**；401 时派发 `workbench-session-expired` 事件（`/api/v1/workbench/me` 除外）。
- 数据集透传：白名单接口（`/api/v1/monitoring/*`、`/api/v1/workbench/overview`、`/api/v1/product-categories`）响应若带 `dataset_id`，前端缓存后以 `dataset_id` 查询参数回传。
- 会话/数据版错误：410 抛 `DATASET_EXPIRED`（"此数据版已失效，请点击加载当前版"）；其余错误码取服务端 `error.code`。
- 真实探测（2026-12-23 10:57 CST，未登录）：下列 8 个端点全部 `HTTP/1.1 401 Unauthorized`，body `{"error":{"code":"LOGIN_REQUIRED","message":"请先登录"}}`，无 CORS 头：

`/api/v1/product-categories`、`/api/v1/workbench/overview`、`/api/v1/workbench/me`、`/api/v1/workbench/dataset`、`/api/v1/monitoring/goods`、`/api/v1/workbench/favorites`、`/api/v1/workbench/submissions`、`/api/v1/workbench/manage/status`。

〔来源：`https://data.liuliangfeng.com/api/v1/workbench/me` 等｜抓取时间 2026-12-23 10:57 CST｜原文直引：`{"error":{"code":"LOGIN_REQUIRED","message":"请先登录"}}`〕

### 2.2 接口清单

#### workbench 域

| # | 方法 | 路径 | 入参（前端可见） | 前端引用的返回字段 | 备注 / 错误码 |
|---|---|---|---|---|---|
| W1 | GET | `/api/v1/workbench/me` | — | `browser_key` + 会话资料（`data_mode` 等） | 401 `LOGIN_REQUIRED`；会话校验 |
| W2 | POST | `/api/v1/workbench/login` | body `{learner_name, password, browser_key?}` | `browser_key` + 会话资料 | 错误码 `LOGIN_FAILED`（"密码不正确，请检查后重试"）；登录角色分「学员登录」「运营登录」 |
| W3 | POST | `/api/v1/workbench/logout` | — | — | 退出后跳 `/login` |
| W4 | GET | `/api/v1/workbench/overview` | `dataset_id` | `summary.goods.{total,active,updated_24h,comparable}`、`summary.shop.{total,active,updated_24h,comparable}`、`calculation_version`、`data_mode`、`items` | 概览卡片：本版商品/店铺、近 24 小时已更新、可比样本数 |
| W5 | GET | `/api/v1/workbench/dataset` | `dataset_id` | `dataset_id`、`publishedAt`、`dataCutoff`、`cohorts`、`published.{id,published_at}`、`source_name`、`source_revision`、`source_ref`、`source_task_id`、`source_access`、`source_type`、`calculation_version` | 数据版元数据；前端 5 分钟轮询一次 |
| W6 | GET | `/api/v1/product-categories` | `dataset_id` | `items[]`（类目列表） | 类目筛选下拉 |
| W7 | GET | `/api/v1/workbench/favorites` | `dataset_id`、`cursor`、`limit` | 收藏条目（`platform_id`、`is_favorite`、`target_type` 等） | 收藏列表；见 W8 写入 |
| W8 | POST | `/api/v1/workbench/favorites` | body `{target_type: "goods"\|"shop", platform_id, enabled}` | — | 收藏/取消收藏；`target_type` 由 `goods/shops` 映射为 `goods/shop` |
| W9 | GET | `/api/v1/workbench/submissions` | `kind`、`limit=50`、`stage=pending\|all`、`dataset_id`、`cursor` | `items[]`（`id`、`status`、`goods.status`、`shop.status`、`platform_id`、`link`、`created_at`、`last_seen_at`、`name`、`monitor_status`、`is_favorite`） | 提交/首采记录箱；状态 `pending / partial / completed / failed / duplicate` |
| W10 | POST | `/api/v1/workbench/submissions` | body `{link, idempotency_key}`（`crypto.randomUUID()`） | 提交记录对象（含 `goods{status}`、`shop{status}`） | 错误码 `IDEMPOTENCY_CONFLICT`（"链接已经改变，请重新编辑后再添加"）、`MONITOR_MANAGED_BY_OPERATOR`（"已暂停跟踪，请联系课程运营"）；前端有每日名额文案：「今天的10个添加名额已用完，明天00:00后可继续添加。」 |
| W11 | GET | `/api/v1/workbench/submissions/{id}` | 路径 `id` | 同 W9 记录结构 | 提交后轮询补全状态 |
| W12 | GET | `/api/v1/workbench/manage/catalog` | `kind`、`view`、`batch_id`、`search`、`offset` | 目录条目（管理后台视图） | 运营权限；未登录 401 |
| W13 | GET | `/api/v1/workbench/manage/imports` | `kind` | `items[]`（历史数据包） | 导入记录 |
| W14 | GET | `/api/v1/workbench/manage/imports/history` | — | 导入历史条目 | 同上 |
| W15 | GET | `/api/v1/workbench/manage/imports/jobs` | — | 导入任务条目 | 同上 |
| W16 | GET | `/api/v1/workbench/manage/status` | — | 后台/采集会话状态（`access.status`、`catalog`、`published`、`cohorts` 等） | 管理后台状态 |
| W17 | POST | `/api/v1/workbench/manage/{action}` | `enroll` body `{kind, batch_id?|ids[], request_id}`；`control` body `{kind, platform_id, action}`（`pause/resume/remove/skip-next` 类） | `enroll` 返回 `{added, already_active, shops_added, skipped[]}`；`control` 返回操作结果 | 动作枚举：`enroll`、`control`；管理后台写操作；错误码 `MANAGE_FAILED`、`MATCHER_NOT_FOUND` |
| W18 | GET | `/api/v1/workbench/manage/cohort/{id}` | 路径 `id` | 逐 ID 更新明细（cohorts） | 运营视图 |
| W19 | GET | `/api/v1/workbench/manage/trace/{id}/{platform_id}` | 路径 `id`、`platform_id` | 追踪记录 | 运营视图 |

#### monitoring 域

| # | 方法 | 路径 | 入参（前端可见） | 前端引用的返回字段 | 备注 |
|---|---|---|---|---|---|
| M1 | GET | `/api/v1/monitoring/{kind}` | `kind=goods\|shops`；`view=all\|growth\|low-fan\|mine\|favorites\|sales-7d`；`sort_by`（如 `current_sales`、`seven_day_*`）；`sort_direction=ascending\|asc\|desc`；`cursor`、`limit`、`search`、`range`、`granularity`、`dataset_id` | 列表条目字段见 §3.2 | 商品榜/店铺榜主列表 |
| M2 | GET | `/api/v1/monitoring/{kind}/{id}` | 路径 `kind`、`id`（`encodeURIComponent`） | 单条详情字段见 §3.2 | 详情抽屉 |
| M3 | GET | `/api/v1/monitoring/{kind}/{id}/trend` | `range`（如 `7d`）、`granularity=day` | 观测序列 `observations[]` + `growthPoint`，字段见 §3.2 | 趋势折线/日增估算 |
| M4 | GET | `/api/v1/monitoring/shops/{id}/goods` | `limit=50`、`cursor`、`sort_by`、`sort_direction` | 该店铺下商品条目（复用 M1 字段集） | 店铺详情内商品列表 |

### 2.3 错误码 / 状态码清单（bundle 内可读，按前端映射分组）

**A. HTTP 层（前端 `request` 模块）**：`INVALID_ENDPOINT`、`INVALID_RESPONSE`、`DATASET_EXPIRED`（410）、`HTTP_ERROR`、`TIMEOUT`、`NETWORK_ERROR`。

**B. 采集监控状态码（`monitor_status`，前端 `jb()` 映射表，共 31 个）**：

`MONITOR_ITEM_FROZEN`、`MONITOR_SESSION_REFRESH_FAILED`、`MONITOR_SESSION_EMPTY`、`MONITOR_IDENTITY_UNAVAILABLE`、`MONITOR_SESSION_RESTRICTED`、`MONITOR_ACCESS_BLOCKED`、`AUTH_REQUIRED`、`SECURITY_CHALLENGE`、`RATE_LIMITED`、`MONITOR_RATE_LIMITED`、`MONITOR_FETCH_TIMEOUT`、`MONITOR_FETCH_FAILED`、`MONITOR_HTTP_STATUS`、`MONITOR_UNKNOWN_BUSINESS_ERROR`、`MONITOR_BASELINE_MISSING`、`MONITOR_SHOP_FIELDS_INCOMPLETE`、`MONITOR_PARSE_CHANGED`、`MONITOR_SSR_STATE_MISSING`、`MONITOR_SSR_JSON_CHANGED`、`MONITOR_IDENTITY_MISMATCH`、`MONITOR_COMPONENT_CONFLICT`、`MONITOR_EVIDENCE_HASH_MISMATCH`、`MONITOR_TARGET_URL_MISMATCH`、`MONITOR_TARGET_TYPE_MISMATCH`、`MONITOR_REDIRECT_BLOCKED`、`MONITOR_REDIRECT_LIMIT`、`MONITOR_RESPONSE_TOO_LARGE`、`MONITOR_PARSE_BUDGET`、`MONITOR_INVALID_INPUT`、`MONITOR_BUDGET_EXHAUSTED`（"本轮采集额度已用完，更新等待后续排期"）、`MONITOR_WORKER_STOPPED`。

**C. 日增不可用原因码（`ineligible_reason` 映射表，共 17 个）**：

`SOURCE_UNCALIBRATED`、`SOURCE_CHANGED`、`POST_ANOMALY_BASELINE`、`APPROXIMATE_COUNTER`、`INTERVAL_TOO_LONG`、`ONLY_ONE_OBSERVATION`、`INTERVAL_TOO_SHORT`、`CALCULATION_PENDING`、`HISTORY_INPUT_ONLY`、`NO_VALID_SALES`、`SAMPLING_TIME_CONFLICT`、`NOT_MONITORED`、`BASELINE_ONLY`、`MIXED_PRECISION`、`APPROXIMATE_VERSION_MISMATCH`、`APPROXIMATE_UNCHANGED`、`SALES_DECREASE`。

**D. 提交/链接/通用业务码**：`LOGIN_REQUIRED`（服务端 401，"请先登录"）、`LOGIN_FAILED`、`INVALID_MONITOR_LINK`、`SHORT_LINK_UNAVAILABLE`、`MONITOR_MANAGED_BY_OPERATOR`、`IDEMPOTENCY_CONFLICT`、`REQUEST_FAILED`、`QUERY_FAILED`、`IMPORT_FAILED`、`MANAGE_FAILED`、`MATCHER_NOT_FOUND`、`FAILED`；提交记录状态枚举：`success`、`partial_success`、`failed`、`risk`、`unavailable`。另有前端内部导航码 `NAVIGATION_GUARD_REDIRECT`。

〔来源：`work_A/assets/index-C4G7LAH8.js`、`ManagePage-ByAtLZ6g.js`、`MonitorDetailDrawer-DooWv-Yo.js`、`TrendPanel-C1ALLnfM.js`｜抓取时间 2026-12-23 11:00–11:02 CST｜原文直引：`MONITOR_EVIDENCE_HASH_MISMATCH`、`MONITOR_BUDGET_EXHAUSTED`、`DATASET_EXPIRED`、`LOGIN_REQUIRED`、`APPROXIMATE_UNCHANGED`〕

> 注：前端代码只引用字段名与错误码；**未登录状态下无法读取真实响应**，字段表未与实际 JSON 比对，凡未在响应中见到的值均按前端引用记录。

---

## 3. 数据模型

### 3.1 workbench 域实体

**数据集（dataset，`/workbench/dataset`）**

| 字段 | 来源（前端引用） | 含义（推断处标注） |
|---|---|---|
| `dataset_id` | `dataset_id` | 数据版本/快照标识；前后端查询透传参数 |
| `publishedAt` / `dataCutoff` | 概览头部「本版发布于 …」「本版数据已超过36小时」 | 发布时间 / 数据截止时间 |
| `cohorts[]` | `cohorts[i].planned`、`cohorts[i].counts`；`/manage/cohort/{id}` | 样本批次/分组；`planned`=计划纳入数，`counts`=实际计数（推断） |
| `published.{id, published_at}` | 管理页「数据版 id / 发布时间」 | 已发布数据版元信息 |
| `source_name` / `source_revision` / `source_ref` / `source_task_id` / `source_access` / `source_type` | 管理页来源信息 | 采集数据包/任务来源溯源字段（推断） |
| `calculation_version` | 概览/趋势判断 | 计算口径版本号，见 §4 |
| `data_mode` | `data_mode === "collected"` | 数据模式（采集态标记，取值集合未登录不可见） |

**概览汇总（overview.summary）**

- `goods.total` / `goods.active` / `goods.updated_24h` / `goods.comparable`
- `shop.total` / `shop.active` / `shop.updated_24h` / `shop.comparable`
- 口径文案（前端原文）：「近24小时有采集更新 / 已收录数量」；「本轮合格整数样本 · 间隔大于6且不超过36小时」；「按实际间隔折算24小时日均」。

**类目（product-categories）**：`items[]`（类目名/标识，未登录不可见条目）。

**提交记录（submission）**：`id`、`status`、`target_type`（`goods`/`shop`）、`platform_id`、`link`、`created_at`、`last_seen_at`、`name`、`monitor_status`、`is_favorite`、`goods{status}`、`shop{status}`。

**收藏（favorite）**：`platform_id`、`target_type`、`enabled`、`is_favorite`。

### 3.2 monitoring 域实体（商品 / 店铺监控条目）

主键：`platform_id`（前端行 key 与收藏/详情跳转均用它）。

| 字段 | 类别 | 含义 / 口径（推断处标注） |
|---|---|---|
| `name` / `nickname` / `title` | 展示 | 商品/店铺名称、标题 |
| `cover_url` / `goods_url` / `url` | 链接 | 主图、小红书原页链接 |
| `category_name` | 分类 | 商品分类 |
| `current_sales` | 指标 | 当前累计销量（页面口径） |
| `current_fans` | 指标 | 当前粉丝数 |
| `current_price` | 指标 | 当前价格 |
| `sales_value` / `sales_text` / `sales_precision` | 销量 | 销量数值 / 页面展示文案 / 精度（`exact` 精确、`approximate` 概数；概数仅能确认档位，不能估算精确日增） |
| `sales_min` / `sales_max` | 销量区间 | 概数区间下界/上界 |
| `fans_min` / `fans_max` | 粉丝区间 | 概数区间 |
| `growth_min` / `growth_max` | 日增区间 | 估算日增区间 |
| `growth_is_fallback` | 口径 | 是否回退样本/旧样本标记（推断） |
| `rank` | 排序 | 榜单名次 |
| `collected` | 标记 | 是否已收藏 |
| `last_seen_at` / `latest_observed_at` | 时间 | 最近一次观测/记录时间 |
| `source_name` / `source_ref` / `source_revision` / `source_task_id` / `source_access` / `source_type` | 溯源 | 来源数据包/任务引用、修订号、接入状态；`source_type` 前端枚举 16 个：`collected_catalog`、`user_specified`、`goods_detail`、`manual_link`、`collection`、`goods_shop`、`user`、`condition`、`condition_filter`、`category`、`recommendation`、`shop_ssr`、`http_structured`、`browser_dom`、`app_capture`、`app_detail` |
| `estimated_daily_revenue` | 指标 | 预估日销售额（= 商品日增 × 当前价格，推断；前端文案「商品日增 × 当前价格」「销售额日增（预估）」） |
| `sales_fans_ratio` / `sales_fans_ratio_precision` | 派生指标 | 商品销量 ÷ 店铺粉丝数（粉销比）及其精度 |
| `seven_day_sales` / `seven_day_precision` | 7 日指标 | 近 7 天观测增长销量及其精度；首尾两天需有有效销量记录 |
| `pending_sales` | 状态 | 待补销量/待积累样本 |
| `shop_sales` / `shop_growth` / `shop_growth_precision` / `shop_sales_precision` / `shop_observed_at` | 店铺指标 | 店铺总销量、店铺日增及其精度/观测时间 |
| `monitor_status` | 状态 | 采集状态码，见 §2.3 |
| `ineligible_reason` | 口径 | 日增不可用原因（样本不足/间隔不足/概数等） |

**趋势观测点（observation，`/trend`）**：`observed_at`、`sales_value`、`sales_text`、`sales_precision`、`delta_value`（期间增量）、`estimated_24h_growth`（预估日增）、`input_precision`、`interval_hours`（观测间隔小时数）、`growthPoint`（日增合格样本点）、`estimated_daily_revenue`。

趋势口径文案（前端原文）：「两次有效记录相隔至少6小时」；「相邻记录间隔未超过6小时」；「近7天观测增长 · 实际间隔156—180小时 · 同来源整数」；「需要相隔156—180小时的同来源整数记录；缺少合格端点时等待积累，不用手机历史补齐」。

### 3.3 数据口径字段推断（`cohort_sha256` / `calculation_version`）

> 以下为基于 bundle 特征串的**推断**；`cohort_sha256` 字段名在前端 bundle 中**未出现**，其实际负载在登录墙后，未核实。

- **`calculation_version=monitor-growth-v3-unbounded-20261115`**
  - 依据字符串（bundle 原文）：`o.value?.calculation_version===`monitor-growth-v3-unbounded-20261115``；判断 `calculation_version?.startsWith(`monitor-growth-v3`)`。
  - 命名拆解（推断）：`monitor-growth`（监控增长域）· `v3`（计算口径大版本 3）· `unbounded`（间隔折算口径参数）· `20261115`（口径发布日期戳）。
  - 「unbounded」口径对照前端文案「按实际间隔折算24小时日均」「间隔大于6且不超过36小时」「156—180 小时同来源整数」等样本窗口规则：推断该版本对观测间隔做归一折算，而非限定固定 24h 窗口；日期戳为该口径发布日。
  - 可信度：命名结构 `confirmed`（串值可见）；口径参数语义 `probable`（依据 UI 文案推断）。

- **`cohort_sha256`**
  - 前端可见相关串：`cohorts[i].planned`、`cohorts[i].counts`、`/manage/cohort/{id}`、`MONITOR_EVIDENCE_HASH_MISMATCH`（"采集数据校验未通过，已停止写入"）、`source_revision`。
  - 推断（未核实）：`cohort` 为同一批纳入增长比较的样本集合；`sha256` 为该集合成员/来源的摘要哈希，用于数据版本一致性与溯源校验，避免跨批次混算。字段本体与取值登录后才能读取。

- **其他版本/格式串（非计算口径版本）**：`xhs-history-v1`、`xhs-catalog-job-v1`（导入数据包格式版本，出现在 `ManagePage` chunk）。

---

## 4. 计算版本号命名法（bundle 内全部 version 类串）

| 串值 | 出现位置 | 类别 | 迭代含义推断 |
|---|---|---|---|
| `monitor-growth-v3-unbounded-20261115` | overview/monitoring 响应引用 | 计算口径版本 | 见 §3.3；`v3` 为大版本，`unbounded` 为间隔折算口径，`20261115` 为日期戳 |
| `xhs-history-v1` | ManagePage chunk | 历史数据包格式 v1 | 导入包数据格式版本 |
| `xhs-catalog-job-v1` | ManagePage chunk | 目录导入任务格式 v1 | 导入任务包格式版本 |

- bundle 内**未发现** `monitor-growth-v1` / `v2` 或其他 `-v2-` 历史计算版本串；历史版本是否存在、迭代轨迹如何，登录后才能核实。〔来源：`work_A/assets/` 全量正则 `version` / `v1|v2|v3` / 日期戳串｜2026-12-23 11:01 CST〕

---

## 5. 域名与归属

### 5.1 域名注册（RDAP 公开记录）

- 域名：`LIULIANGFENG.COM`；注册商：DNSPod, Inc.（腾讯系，IANA Registrar ID 1697）；注册日期 2025-11-19 09:07:02Z；到期 2027-11-19 09:07:02Z；最近变更 2026-11-19 03:12:18Z；状态 `client transfer prohibited`、`client update prohibited`。
- NS：`chinchilla.dnspod.net`、`strike.dnspod.net`。
- 注册人姓名/邮箱被注册商隐私保护，RDAP 未返回。〔来源：`https://rdap.verisign.com/com/v1/domain/liuliangfeng.com`｜2026-12-23 10:58 CST｜原文：`"eventAction":"registration","eventDate":"2025-11-19T09:07:02Z"`；`"registrar":"DNSPod, Inc."`〕

### 5.2 DNS 与托管

| 记录 | 解析结果 | 归属（ip-api，未二次复核区域） |
|---|---|---|
| `data.liuliangfeng.com` | `1.117.60.101` | AS45090 腾讯云（深圳腾讯计算机系统有限公司） |
| `liuliangfeng.com` / `www.liuliangfeng.com` | `110.40.201.89` | AS45090 腾讯云 |

〔来源：本地 DNS 解析 + `http://ip-api.com/json/...`｜2026-12-23 10:58 CST〕

### 5.3 ICP 备案（第三方数据库记录，官方系统验证码未通过）

- 第三方记录（水滴信用，来源 `信用中国`）：主办单位 **成都流量蜂文化传媒有限公司**；主体备案号 **蜀ICP备2025174114号**；网站备案号 **蜀ICP备2025174114号-1**；域名 `liuliangfeng.com`；审核时间 2025-12-01；单位性质企业。
- 父站首页 HTML 页脚（一手可回读）：`<a ...>蜀ICP备2025174114号</a>`，与第三方备案号一致。
- 可信度：`probable`（备案号在父站页脚一手可见；主办单位名称来自第三方工商库，`beian.miit.gov.cn` 公共查询需验证码，未直读官方系统）。
- 〔来源：`https://shuidi.cn/company-dfc5c8f92fab382a408299107f7b8f01.html?from=doubao`｜2026-12-23 10:59 CST｜原文：「主体备案号：蜀ICP备2025174114号」「域名：liuliangfeng.com」；父站 `https://liuliangfeng.com/` 页脚 HTML 直引〕

### 5.4 证书透明度日志（crt.sh，2026-12-23 11:00 CST 快照）

本次快照 81 条记录，去重后覆盖以下域名（不含 `data.` 子域，见 §6）：

`liuliangfeng.com`、`www.liuliangfeng.com`、`ai.liuliangfeng.com`、`caiji.liuliangfeng.com`、`caiwu.liuliangfeng.com`、`cdn.liuliangfeng.com`、`cdnai.liuliangfeng.com`、`dl.caiji.liuliangfeng.com`、`hemiao.liuliangfeng.com`、`key.liuliangfeng.com`、`publish.liuliangfeng.com`、`xhsapi.liuliangfeng.com`。

证书签发方随时间轮换：Let's Encrypt R12/R13/R13/YR1/YR2、ZeroSSL、TrustAsia。〔来源：`https://crt.sh/?q=%25.liuliangfeng.com&output=json`｜快照存 `work_A/crtsh.json`｜2026-12-23 11:00 CST〕

> 子域用途仅按域名语义推断（`caiji`=采集、`xhsapi`=小红书 API、`publish`=发布后台、`caiwu`=财务、`cdn/cdnai`=静态资源），未访问这些站点本身，用途未核实。

### 5.5 robots / sitemap / favicon / 埋点

| 项 | 观测结果（2026-12-23 10:57 CST） |
|---|---|
| `robots.txt` | 不存在：请求返回 200、`text/html`、1064 字节 SPA 首页（nginx history fallback），无 robots 规则 |
| `sitemap.xml` | 同上，返回 SPA 首页，无站点地图 |
| `favicon.ico` | 同上；HTML 实际引用 `/brand-logo.png`（508,158 字节 PNG） |
| `/.well-known/security.txt` | 不存在（返回 SPA 首页） |
| 统计埋点 | 数据站 HTML、JS bundle、父站首页 HTML 均未检出 51.la / 百度统计 / CNZZ / 友盟 / GTag / 神策 / Sentry 等第三方标记 |

### 5.6 父站（营销站）公开文案摘录

- 标题：「流量蜂 - 小红书获客系统化咨询官网」；Next.js 站点，`X-Powered-By: Next.js`。
- meta description（原文）：「流量蜂为小红书商家提供 AI+运营方法论支持，提供虚拟电商培训与获客陪跑服务，并提供采集、发布、AI工作站等工具。」
- 联系方式：页脚微信 `gengxu04`（与数据站体验微信 `teaxh613` 不同）；OG 文案「帮助 1000+ 商家打造日增 100 客户的增长系统」——营销话术，规模数字 **unverified**。
- 〔来源：`https://liuliangfeng.com/`｜2026-12-23 10:59 CST｜HTML 直引〕

---

## 6. 登录墙后不可见部分（逐条：看不到什么、为什么看不到）

| # | 不可见内容 | 卡点原因 | 已尝试 |
|---|---|---|---|
| 1 | 商品/店铺榜单、概览、收藏、提交记录、类目、趋势等全部真实数据 | 未登录；`/api/v1/*` 统一 401 `LOGIN_REQUIRED`；按约束不绕过登录 | 8 个端点公开探测，均 401；前端字段表仅来自代码引用 |
| 2 | `cohort_sha256` 字段本体、数据集成员、批次明细、`source_revision` 等溯源负载 | 在 `/workbench/dataset`、`/manage/*` 响应内，登录后可见 | bundle 内未检索到该字段名；管理后台接口 401 |
| 3 | 付费/权限层级、会员等级、价格表、试用名额规则、用户/商家数量、样本量 | 数据站无公开定价页；账号体系为「学员/运营」密码登录；付费内容不可抓取 | 检索 bundle 无价格/会员/付费文案；未登录访问被拒 |
| 4 | 管理后台目录、导入包历史、采集任务状态、追踪记录、cohort 逐 ID 明细 | 运营视图，需运营权限；未登录 401 | `/manage/catalog`、`/imports`、`/imports/history`、`/imports/jobs`、`/status` 公开探测均 401 |
| 5 | Vue / ECharts / Element Plus 精确 semver | 压缩产物内版本串被剥离，bundle 无 `x.y.z` 串 | 全量正则 semver、`version` 属性、库名字符串检索；均未取到版本号 |
| 6 | 官方备案主体名直读 | `beian.miit.gov.cn` 公共查询需验证码；RDAP 注册人被隐私保护 | 第三方工商库交叉核对；父站页脚备案号一手可见 |
| 7 | `data.liuliangfeng.com` 在 CT 日志中的记录 | 本地证书 2026-12-17 签发，crt.sh 本次快照尚未收录（日志滞后） | 快照 81 条记录中未出现该子域；后续可复核 `https://crt.sh/?q=data.liuliangfeng.com` |
| 8 | 其他子站（`caiji`、`xhsapi`、`publish`、`caiwu`、`ai` 等）的技术与数据 | 本次范围限定数据站；未访问这些站点 | CT 日志仅做域名枚举，未抓取其页面/接口 |

---

## 7. 取证缺口与备注

1. 本档案所有接口字段、状态码、指标字段均来自前端 bundle 静态引用；**未与真实服务端响应比对**，登录后需以实际 JSON 复核字段名与取值。
2. 第三方归属/备案信息（企查查/水滴信用类）仅作线索，正式归档以工信部备案系统与工商登记为准。
3. 本次未进行任何登录尝试、密码爆破、越权访问或付费内容抓取；所有探测为公开只读请求。
