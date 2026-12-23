# E 分区：三名股东与品牌账号足迹（可点开版）

> 调查对象：成都流量蜂文化传媒有限公司（91510100MAED2K3K2D，2025-03-11 成立，成都高新区）的三名自然人股东——杨豪 51%（法定代表人、董事）、尹胜 30%、裴明亮 19%——以及本公司/品牌在各平台的账号与技术产出。
> 取证时间：2026-12-23 11:41–12:08 CST。只采公开网页与公开 API；未登录、未付费、未绕验证码、未抓付费内容、未发消息、未注册。
> 隐私边界：不采集、不记录手机号、身份证号、住址、家庭成员、私人聊天记录；工商页出现联系电话只记「留有联系电话（不转录）」；扩展开发者邮箱只记打码形式。
> 同名不绑定：必须有显式交叉证据（同页同时出现姓名与品牌、账号自述含公司名、同一邮箱前缀、实名署名等）才判「同一人」；仅姓名或拼音相似一律记「同名，无绑定证据」。
> 可信度：`confirmed` 公开一手可回读｜`probable` 链条未闭环但方向明确｜`unverified` 无交叉证据或不可回读。
> 配套机读文件：`E_股东与账号足迹.json`。分区底稿（含逐平台检索记录与同名排除清单）：E1 杨豪、E2 尹胜、E3 裴明亮。

---

## 一、结论速览

1. **三个人呈现三种完全不同的足迹形态。** 杨豪只有工商影子，网上找不到任何内容型账号；尹胜是全公司唯一有工具账号的人（Chrome 商店开发者 `yinsheng508`＋GitHub `yinsheng508-byte`，15 个公开仓库）；裴明亮有一整套技术账号簇，但与流量蜂之间**零交叉链接**。〔来源：见二、三、四节各自条目｜2026-12-23〕
2. **杨豪：5 家跨省个体/小微主体的法定代表人，但在本公司之外不具备公开股权。** 除本公司 51% 外，瑾佰雅书店（成都金牛，2022-03-23）、乐束百货店（海口美兰，2022-11-23）、膀莱雄信息咨询服务部（阳江阳东，2025-02-28）、建盛百货店（龙岩连城，2021-07-07，已注销）均只显示法定代表人身份、未显示持股。官网、data 站、ai 站、采集助手隐私政策、key 后台公开页均未出现他的姓名、头像或个人账号。〔来源：https://www.aiqicha.com/person?personId=e7fc08c02bc5e6b66f4bbea4d20328e5 ｜ 2026-12-23 11:42〕
3. **尹胜：品牌工具链的实际发布者。** Chrome 应用店「流量蜂小红书采集助手」开发者署名为 `yinsheng508`；GitHub 账号 `yinsheng508-byte`（id 226522152）名下 15 个公开仓库，其中 `liuliangfeng-app-releases` 的 README 标题即「流量蜂工具下载」，放出「流量蜂矩阵发布工作台 1.7.0」「流量蜂虚拟笔记工具 2.1.0」两个 Mac（Apple Silicon）dmg。**归属判 probable，不升 confirmed**（缺实名声明与工商字段交叉）。〔来源：https://github.com/yinsheng508-byte/liuliangfeng-app-releases ｜ 2026-12-23 11:57；https://chrome-stats.com/d/anglfaefjceecjicpddeidjdfdmpgeac ｜ 2026-12-23 11:55〕
4. **该账号名下不只是安装包，还有选品平台源码。** `xhs-selection-platform` 仓库自述「小红书采集、商品与店铺持续监控、销量计算及选品工作台源码」，Python，2026-10-20 创建，6 star、1 fork。其仓库名与 data 站健康检查返回的 `service=xhs-selection-platform`、`version=0.1.0` 同名同版本号 —— 两处独立证据指向同一个产品。〔来源：https://api.github.com/search/repositories?q=user%3Ayinsheng508-byte ｜ 2026-12-23 12:05；A 分区：https://data.liuliangfeng.com/api/v1/health ｜ 2026-12-23 11:00〕
5. **裴明亮：技术账号簇内部成立，跨到公司则断链。** B 站「热心的裴同学」（UID 125931368）签名即 GitHub 登录名 `PeiJingbobo`；GitHub 资料页 blog 指向 polarbear666.top；TangoForge 产品站页脚链回 `PeiJingbobo/TangoForge`。但 GitHub/B 站/TangoForge/aispeak.wiki 内检索「裴明亮／裴同学／流量蜂／liuliangfeng／小红书／虚拟资料／教辅／成都／公众号」**全部 0 命中**，GitHub 资料页 location 标「China Shandong Liaocheng」。〔来源：https://space.bilibili.com/125931368/ ｜ 2026-12-23 11:45；https://api.github.com/users/PeiJingbobo ｜ 2026-12-23 11:41〕
6. **公众号「裴同学玩AI」仍是 probable。** 依据只有「股东唯一姓裴」＋对外称呼「裴同学」，公众号正文与主体在公开渠道 0 篇可回读（搜狗微信验证码）。〔来源：https://www.aiqicha.com/person?personId=adb9709da1bd38a622f576705791f4bc ｜ 2026-12-23 11:42〕
7. **品牌没有 B 站/抖音/知乎/CSDN 官方号。** 逐平台检索未见以「流量蜂／liuliangfeng」命名的可回读官方账号；官网首页外链只有备案系统与本站，社交入口全部落在三个微信号上。Gitee 侧无镜像（命中的 3 个仓库属同名自然人「刘良峰」的课程作业）。〔来源：https://liuliangfeng.com/ ｜ 2026-12-23 11:42；https://search.gitee.com/?q=liuliangfeng&type=repository ｜ 2026-12-23 11:44〕

---

## 二、杨豪（51%，法定代表人、董事）

### 2.1 工商足迹

| 主体 | 成立时间 | 地区 | 状态 | 职务 | 公开页股权 |
|---|---|---|---|---|---|
| 成都流量蜂文化传媒有限公司 | 2025-03-11 | 成都高新区 | 开业 | 法定代表人、董事 | 51%（认缴 51 万，实缴 1.8005 万） |
| 金牛区瑾佰雅书店 | 2022-03-23 | 成都金牛 | 开业 | 法定代表人 | 未显示 |
| 海口美兰乐束百货店 | 2022-11-23 | 海口美兰 | 开业 | 法定代表人 | 最终收益股份 0% |
| 阳江市阳东区膀莱雄信息咨询服务部（个体工商户） | 2025-02-28 | 阳江阳东 | 开业 | 法定代表人 | 未显示 |
| 连城县建盛百货店 | 2021-07-07 | 龙岩连城 | 注销 | 法定代表人 | 未显示 |

来源：https://www.aiqicha.com/person?personId=e7fc08c02bc5e6b66f4bbea4d20328e5 ｜ 2026-12-23 11:42；https://m.qixin.com/shareholders/a9fab263-1f65-4904-9af3-2cad554b1e77 ｜ 2026-12-23 11:43。

> 四家跨省个体/小微主体均只挂法定代表人、不显示持股，且与流量蜂无地址、域名、商标交叉（各详情页命中百度安全验证，明细未读）。这一形态更像电商集群里的名义法人位，但公开材料不足以断言，记 probable 观察项，不作结论。

### 2.2 平台账号

| 平台 | 结果 | 绑定 |
|---|---|---|
| 抖音 / 小红书 / 知乎 / 快手 / 贴吧 / 豆瓣 / CSDN / 掘金 / 即刻 / X / 视频号 | 未检索到与本公司相关的账号 | 否 |
| 微博 | 同名「KEYI_杨豪」（贵州，歌手，2015-07 加入）为不同人 | 否（判为不同人）https://www.sina.cn/media/5656377939 |
| B 站 | 命中的均为歌手 MV、校园十佳歌手、直播录屏存档、小说虚构角色 | 否 |
| GitHub | 用户检索「杨豪」返回 0 条 | 否 https://api.github.com/search/users?q=%E6%9D%A8%E8%B1%AA |
| Gitee | 约 38 条同名用户/仓库，均为课程练习与商城复刻 | 否 https://gitee.com/search?type=user&q=%E6%9D%A8%E8%B1%AA |

### 2.3 唯一带名字的对外身份

BOSS 直聘「小红书电商运营」岗位由「杨先生 · 成都流量蜂文化传媒 · 创始人」发布（岗位已关闭），岗位正文未写全名，工商信息栏标「法定代表人：杨豪」。→ 发布人即杨豪记 probable。〔来源：https://m.zhipin.com/job_detail/387ff546b5ee35af03F62du_FFtT.html ｜ 2026-12-23 11:43〕

**结论：公司对外不露他的脸。** 官网「关于流量蜂」只写「团队核心成员均为批量运营过 100+ 账号的操盘手」，不具名；留资全是品牌微信号（gengxu04 / teaxh613 / xhtea613）。

---

## 三、尹胜（30%）与 `yinsheng508` 账号族

### 3.1 归属判据

| 档位 | 是否 | 依据 |
|---|---|---|
| confirmed | 否 | 无任何页面把 handle 与「尹胜」实名写在一起；GitHub 主页无姓名、无邮箱、无简介；提交作者只显示登录名 |
| **probable** | **是** | ① 两个 handle 同名 `yinsheng508`（GitHub `yinsheng508-byte`、商店 `yinsheng508`）；② 发布物绝对归属流量蜂（矩阵发布工作台、虚拟笔记工具、采集助手）；③ 扩展主机权限含 `key.liuliangfeng.com`，客服微信 xhtea613，官网 liuliangfeng.com，与品牌公开留资一致；④ 「yinsheng」可对应尹胜/尹生/应升/殷胜，handle 不唯一，故不能升 confirmed |
| unverified | 否 | 产品归属有直引，不是索引缺失 |
| 判为不同人 | 否 | 无任何反证 |

### 3.2 Chrome 扩展（开发者 `yinsheng508`）

| 字段 | 内容 |
|---|---|
| 扩展 | 流量蜂小红书采集助手，ID `anglfaefjceecjicpddeidjdfdmpgeac` |
| 开发者 | `yinsheng508`；开发者邮箱第三方页打码显示为 `yi*****@gmail.com`（不转录） |
| 版本/时间 | 2.1.0；创建与最后更新 2026-02-15 |
| 用户数 | 198（2026-11-21 快照）／222（2026-12-22 快照），两口径不合并 |
| 主机权限 | `*.xiaohongshu.com`、`*.xhscdn.com`、`*.xhscdn.net`、`base-api.feishu.cn`、`base-api.larksuite.com`、`key.liuliangfeng.com`、`prenote.limyai.com` |
| 链接 | https://chromewebstore.google.com/detail/流量蜂小红书采集助手/anglfaefjceecjicpddeidjdfdmpgeac ｜ https://chrome-stats.com/d/anglfaefjceecjicpddeidjdfdmpgeac ｜ https://www.crxsoso.com/webstore/detail/anglfaefjceecjicpddeidjdfdmpgeac |

### 3.3 GitHub `yinsheng508-byte` 名下 15 个公开仓库（按最近推送排序）

| # | 仓库 | 最近推送 | 自述 | 与业务的关系 |
|---|---|---|---|---|
| 1 | [xhs-selection-platform](https://github.com/yinsheng508-byte/xhs-selection-platform) | 2026-12-08 | 小红书采集、商品与店铺持续监控、销量计算及选品工作台源码 | **核心产品源码**；Python；6 star、1 fork；创建 2026-10-20 |
| 2 | [ppt-skill-v4-editable](https://github.com/yinsheng508-byte/ppt-skill-v4-editable) | 2026-12-03 | PPT Skill 直出版：AI 直出可编辑 PPT（K12 课件/答辩/述职/医护），带点击动画、逐字稿与教案 | 教辅线的生产工具 |
| 3 | [ppt-skill-v3-codex-editable](https://github.com/yinsheng508-byte/ppt-skill-v3-codex-editable) | 2026-12-02 | Chinese AI PPT Codex Skill package with editable PowerPoint workflow | 同上（上一代） |
| 4 | [xhs-notes-skill](https://github.com/yinsheng508-byte/xhs-notes-skill) | 2026-11-30 | 小红书笔记 AI Skill：把 PPT 或教辅资料包做成可直接发布的小红书商品笔记，并上传飞书/流量蜂工作台 | 内容生产链 |
| 5 | [jiaofu-ziliaobao-skill](https://github.com/yinsheng508-byte/jiaofu-ziliaobao-skill) | 2026-11-25 | 教辅资料包 AI Skill：把参考资料和电子课本整合升级成 Word 精排 + PDF 或手写风笔记 | 教辅品类 |
| 6 | [liuliangfeng-app-releases](https://github.com/yinsheng508-byte/liuliangfeng-app-releases) | 2026-11-07 | 流量蜂矩阵发布工作台与虚拟笔记工具的 Mac 安装包、安装说明 | **品牌发布仓**：README 标题「流量蜂工具下载」，列 1.7.0 / 2.1.0 两个 dmg |
| 7 | [secondary-knowledge-base](https://github.com/yinsheng508-byte/secondary-knowledge-base) | 2026-09-09 | Project-embedded Codex skill for secondary knowledge-base production | 知识库生产 |
| 8 | [content-creator](https://github.com/yinsheng508-byte/content-creator) | 2026-07-14 | Public Codex Skill for multi-channel content creation | 内容创作 |
| 9 | [xiaohongshu-xuanpin-skill](https://github.com/yinsheng508-byte/xiaohongshu-xuanpin-skill) | 2026-07-08 | （描述为空） | 名称指向小红书选品 |
| 10 | [short-video-skill](https://github.com/yinsheng508-byte/short-video-skill) | 2026-07-07 | 短视频口播文案与爆款标题创作 Codex Skill | 短视频线 |
| 11 | [ai-content-image](https://github.com/yinsheng508-byte/ai-content-image) | 2026-07-02 | 面向公众号和小红书内容创作的 AI 配图 Codex skill | 配图 |
| 12 | [juguang-keyword-topic-planner](https://github.com/yinsheng508-byte/juguang-keyword-topic-planner) | 2026-06-30 | 小红书聚光关键词获客选题库规划 Codex Skill | 投放选题 |
| 13 | [ai-project-template](https://github.com/yinsheng508-byte/ai-project-template) | 2026-06-19 | （描述为空） | 未明 |
| 14 | [feishu-xhs-field-shortcu](https://github.com/yinsheng508-byte/feishu-xhs-field-shortcu) | 2026-04-21 | 飞书多维表格字段捷径 - 小红书扫码发布 | 发布链路 |
| 15 | [my-site](https://github.com/yinsheng508-byte/my-site) | 2025-09-01 | my-site（超简静态网站模板） | 无业务关联 |

来源：https://api.github.com/search/repositories?q=user%3Ayinsheng508-byte ｜ 2026-12-23 12:05；仓库列表 https://github.com/yinsheng508-byte?tab=repositories ｜ 2026-12-23 11:56。15 个仓库均非 fork。

### 3.4 品牌发布仓细节

README 原文标题「流量蜂工具下载」，适用「Mac · Apple 芯片（M 系列）」，清单为「流量蜂矩阵发布工作台 1.7.0」与「流量蜂虚拟笔记工具 2.1.0」，两个 dmg 文件名分别是 `Liuliangfeng-1.7.0-Mac-Apple-Silicon.dmg`、`liuliangfeng-virtual-note-tool-2.1.0.202609201250-arm64.dmg`；Release 标签 `macos-tools-2026.09.11`。
〔来源：https://github.com/yinsheng508-byte/liuliangfeng-app-releases ｜ 2026-12-23 11:57；https://github.com/yinsheng508-byte/liuliangfeng-app-releases/releases/tag/macos-tools-2026.09.11 ｜ 2026-12-23 11:56〕

### 3.5 卡点

提交作者真实姓名/邮箱、仓库创建时间、开发者名下其他扩展、两个 handle 之间的同页互证 —— 均被 API 403 / JS 渲染 / 邮箱打码挡住，未取得。见 E2 分区卡点表。

---

## 四、裴明亮（19%）与技术账号簇

### 4.1 归属判据

| 账号/资产 | URL | 页面可见字段 | 归属 |
|---|---|---|---|
| B 站「热心的裴同学」 | https://space.bilibili.com/125931368/ | 签名 `PeiJingbobo`；等级 6；无官方认证；视频 41、专栏 20、收藏夹 4、动态 106、相册 86；生日 04-16 | unverified（与股东） |
| GitHub `PeiJingbobo` | https://github.com/PeiJingbobo | location「China Shandong Liaocheng」；blog polarbear666.top；16 个公开仓库；created 2018-09-23；无实名/公司/邮箱 | unverified（与股东） |
| 仓库 `TangoForge` | https://github.com/PeiJingbobo/TangoForge | Go；GPL-3.0；唯一贡献者 199 commits；created 2026-08-08；star 1 | unverified（与股东）；项目事实 confirmed |
| 产品站 | https://tangoforge.pei.cool/ | 「TangoForge｜AI 协作任务看板」；页脚「© 2026 TangoForge. 面向 Vibe Coding 的本地任务协作中间件」；外链仅 GitHub 仓库与 Release | unverified（站点单向链回 GitHub） |
| 词条站 | https://aispeak.wiki/ | 「AISPEAK.WIKI · 工程黑话词典」；数据仓 `PeiJingbobo/aispeak-content`；无作者署名 | unverified |
| 个人博客 | https://polarbear666.top/ | 域名 NXDOMAIN、RDAP 404、HTTP 502，历史内容不可回读 | unverified（链路已断） |
| 域名 | pei.cool | RDAP 注册 2020-05-03、到期 2029-05-03，注册人信息隐藏；子域含 tangoforge、frp、1panel 等 | 不能登记到自然人 |
| 公众号 | 裴同学玩AI | 公开渠道 0 篇可回读；主体需微信内查看 | probable（人设） |
| 知识星球「裴同学」 | https://wx.zsxq.com/group/1824528822 | 生财有术公开索引入口；成员帖在付费墙后 | unverified |
| 成电官方 B 站视频 | https://www.bilibili.com/video/BV1j64y1M7JB/ | 简介直引「（V豆短视频：裴明亮）（B站编辑：王鹏霖）」，2020-04-23 | probable（关联股东）；学历未核实 |

### 4.2 为什么不能并进来

- 代码/正文检索：`liuliangfeng`、`流量蜂`、`裴同学`、`裴明亮` 在 `PeiJingbobo` 名下仓库 total_count 均为 0；README/Issue/PR/提交信息同类 0 命中。
- 内容侧：B 站 7 条已核验视频（2017 首个 Flash 动画 → 2020 打卡网站自制 → 2021 星轨延时 → 2026 AI 中文配音译制 / 声音克隆 / TangoForge）与 20 条专栏（Python/Flask/Scrapy/Vue/Android 笔记）里，没有一条涉及小红书选品、教辅、虚拟资料或获客咨询。
- 地域：GitHub 资料页标山东聊城；本公司及股东工商足迹在成都。
- 结论：**簇内同一人成立，跨簇与股东同一人 unverified，不合并。**

### 4.3 B 站可核验投稿（7 条）

| 日期 | 标题 | 链接 |
|---|---|---|
| 2017-07-13 | 我的第一个Flash动画 | https://www.bilibili.com/video/BV1zx411q7zM/ |
| 2020-04-29 | 【打卡网站自制】今天把资料卡和个人主页搞 | https://www.bilibili.com/video/BV1JC4y1W76D/ |
| 2020-05-01 | 【打卡网站自制】今天搞了个创建活动的功能 | https://www.bilibili.com/video/BV1yV411d7u7/ |
| 2021-08-03 | 拿手机拍摄一次星轨延时（红米k30pro 蹲点俩小时） | https://www.bilibili.com/video/BV1qo4y1S7SW/ |
| 2026-04-11 | 【双字幕/中配】09指令与程序：计算机科学速成课程#8 | https://www.bilibili.com/video/BV1YWDkBeEHx/ |
| 2026-06-30 | 【热心的裴同学】最新视频来袭（AI 声音克隆） | https://www.bilibili.com/video/BV1j5KZ66E5M/ |
| 2026-08-15 | Go + Electron + MCP：我打造了一个让 AI Agent 原生协作的任务看板 | https://www.bilibili.com/video/BV1sUg36vEYt/ |

来源：逐页回读 2026-12-23 11:45–11:53。其余 34 条投稿接口被风控（412 / -799），未枚举。

---

## 五、品牌侧账号总表（公司口径）

| 类型 | 出处 | 可点链接 | 可见事实 |
|---|---|---|---|
| 官网 | Next.js | https://liuliangfeng.com/ | 「流量蜂传媒 · 小红书获客系统化咨询」；3880/年、19800/3 个月；页脚蜀ICP备2025174114号；无社交链接，仅微信 gengxu04 |
| 数据站 | Vue3 SPA | https://data.liuliangfeng.com/ | 选品中心；未登录 `/api/v1/*` 返回 LOGIN_REQUIRED；留资微信 teaxh613 |
| AI 站 | Web 工具集 | https://ai.liuliangfeng.com/ | AI 改写、视频文案提取、商品采集、/ai-img、/guides |
| 采集助手 | Chrome 扩展 | 见 3.2 | 开发者 `yinsheng508` |
| 桌面端 | GitHub Release | 见 3.4 | Mac Apple Silicon 专属（矩阵发布工作台、虚拟笔记工具） |
| 代码仓 | GitHub | https://github.com/yinsheng508-byte | 15 个公开仓库，见 3.3 |
| 招聘 | BOSS 直聘 | https://m.zhipin.com/companys/c36810554711cddd0nR529q1GVU~.html | 「0–20 人、未融资」；岗位「小红书电商运营」由「杨先生·创始人」发布 |
| 私域 | 官网/数据站/隐私政策 | — | gengxu04（备注 AI 工作流）、teaxh613、xhtea613 |
| 公众号 | 品牌自有号 | 未检索到 | 公开渠道未见以「流量蜂」命名的可回读公众号；已知公众号「裴同学玩AI」属裴明亮人设链 |
| Gitee / 抖音 / 知乎 / CSDN / 掘金 / 微博 / 贴吧 / 豆瓣 / 知识星球 | 逐平台检索 | — | 均未检索到品牌官方账号 |

---

## 六、交叉发现：源码与线上服务同名

| 证据 | 内容 | 来源 |
|---|---|---|
| 线上健康检查 | `service=xhs-selection-platform`、`version=0.1.0`、`database=xhs_workbench` | A 分区：https://data.liuliangfeng.com/api/v1/health ｜ 2026-12-23 11:00 |
| GitHub 仓库 | `yinsheng508-byte/xhs-selection-platform`，「小红书采集、商品与店铺持续监控、销量计算及选品工作台源码」，Python，6 star | https://api.github.com/search/repositories?q=user%3Ayinsheng508-byte ｜ 2026-12-23 12:05 |

两条独立来源同名同版本号，指向同一产品：**data 站的选品平台源码可能已公开挂在 GitHub 上**。判 probable（仓库无 license、无公开部署说明，不能确认就是线上同一份构建）。

---

## 七、卡点清单

| 目标 | 卡点 | 已尝试 |
|---|---|---|
| 尹胜「关联 4 家」明细 | 企查查自然人页登录墙（需手机号＋短信） | 启信宝股东页、水滴公司页、爱企查合作伙伴页 |
| 杨豪 4 家个体主体详情 | 爱企查详情页百度安全验证 | 自然人页清单、聚合站交叉读取 |
| GitHub 提交作者真实姓名/邮箱 | API 403、HTML commits 仅显示登录名 | 仓库 commits 页、atom 流、单提交页 |
| 开发者名下其他扩展 | 商店列表 JS 渲染；chrome-stats 作者页 403 | 商店详情内嵌 JSON、crxsoso |
| 公众号「裴同学玩AI」正文与主体 | 搜狗微信验证码；需微信内查看 | 通用检索 |
| B 站 41 条投稿全量、动态 106、收藏夹 4 | 接口风控 412/-799、动态 -352 | 空间 SSR、navnum、article 接口 |
| 小红书/抖音/视频号店铺与账号主体 | 站内数据不在公开网页索引 | 公开检索、平台搜索外壳 |
| polarbear666.top 正文 | 域名已失效（NXDOMAIN/502） | DNS、RDAP、crt.sh |

---

## 八、来源索引

1. 爱企查·杨豪：https://www.aiqicha.com/person?personId=e7fc08c02bc5e6b66f4bbea4d20328e5
2. 爱企查·裴明亮：https://www.aiqicha.com/person?personId=adb9709da1bd38a622f576705791f4bc
3. 启信宝·股东信息：https://m.qixin.com/shareholders/a9fab263-1f65-4904-9af3-2cad554b1e77
4. 企查查·公司页：https://m.qcc.com/firm/5d0380461e39488dbcc3387bf7045c7e.html
5. 水滴信用·公司页：https://shuidi.cn/company-dfc5c8f92fab382a408299107f7b8f01.html?from=doubao
6. BOSS 直聘·公司页/岗位页：https://m.zhipin.com/companys/c36810554711cddd0nR529q1GVU~.html ｜ https://m.zhipin.com/job_detail/387ff546b5ee35af03F62du_FFtT.html
7. GitHub·账号 `yinsheng508-byte`：https://github.com/yinsheng508-byte （仓库列表 ?tab=repositories）
8. GitHub·品牌发布仓：https://github.com/yinsheng508-byte/liuliangfeng-app-releases
9. GitHub·选品平台源码：https://github.com/yinsheng508-byte/xhs-selection-platform
10. GitHub 检索 API：https://api.github.com/search/repositories?q=liuliangfeng ｜ https://api.github.com/search/repositories?q=user%3Ayinsheng508-byte
11. Chrome 应用店：https://chromewebstore.google.com/detail/流量蜂小红书采集助手/anglfaefjceecjicpddeidjdfdmpgeac
12. Chrome-Stats：https://chrome-stats.com/d/anglfaefjceecjicpddeidjdfdmpgeac ｜ Crx搜搜：https://www.crxsoso.com/webstore/detail/anglfaefjceecjicpddeidjdfdmpgeac
13. B 站·热心的裴同学：https://space.bilibili.com/125931368/
14. GitHub·PeiJingbobo：https://github.com/PeiJingbobo ｜ TangoForge：https://github.com/PeiJingbobo/TangoForge
15. TangoForge 产品站：https://tangoforge.pei.cool/
16. AISPEAK：https://aispeak.wiki/ ｜ https://github.com/PeiJingbobo/aispeak-content
17. 成电官方视频：https://www.bilibili.com/video/BV1j64y1M7JB/
18. 生财有术公开索引：https://wx.zsxq.com/group/1824528822
19. 案例聚合（二手）：https://airadar.com.cn/sidehustle/82258151152822852.html ｜ https://jingxuan-fuye.pages.dev/cases/scys-82258151152822852/
20. Gitee 检索：https://search.gitee.com/?q=liuliangfeng&type=repository ｜ https://gitee.com/search?type=user&q=%E6%9D%A8%E8%B1%AA
21. 官网/子站：https://liuliangfeng.com/ ｜ https://data.liuliangfeng.com/ ｜ https://ai.liuliangfeng.com/ ｜ https://caiji.liuliangfeng.com/privacy/ ｜ https://key.liuliangfeng.com/

*本文件只记录公开足迹，不做人身评价；标 unverified 的条目不得作为事实对外引用。*
