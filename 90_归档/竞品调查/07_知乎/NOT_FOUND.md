# 知乎竞品账号检索 — 未命中说明（NOT_FOUND）

## 一、结论

**NO_MATCH**：四个关键词（裴明亮、杰尼、流量蜂、裴同学）均未检索到可认定为其本人的知乎账号。

本结论不是 NO_RESULT（并非“知乎上完全没有相关内容”），也不是 AUTH_INVALID（登录态未失效）；而是 API 返回的候选经公开资料逐条筛查后，全部为同名人、梗号、其他职业或其他业务账号，没有任何一条具备真名、昵称、品牌三者可核验的交叉证据。

## 二、检索入口与真实 HTTP 状态

| 关键词 | 入口 | HTTP 状态 | verdict | 候选数 | 备注 |
|---|---|---|---|---|---|
| 裴明亮 | HTML 人物搜索（html_people） | 403 | RISK_BLOCKED | 0 | html 挑战页，body 带 zh-zse-ck 风控标记 |
| 裴明亮 | HTML 内容搜索（html_content） | 403 | RISK_BLOCKED | 0 | html 挑战页，body 带 zh-zse-ck 风控标记 |
| 裴明亮 | API 人物搜索（api_people） | 200 | HIT | 7 | API 200 返回候选，经人工核验排除 |
| 裴明亮 | API 内容搜索（api_content） | 200 | HIT | 9 | API 200 返回候选，经人工核验排除 |
| 杰尼 | HTML 人物搜索（html_people） | 403 | RISK_BLOCKED | 0 | html 挑战页，body 带 zh-zse-ck 风控标记 |
| 杰尼 | HTML 内容搜索（html_content） | 403 | RISK_BLOCKED | 0 | html 挑战页，body 带 zh-zse-ck 风控标记 |
| 杰尼 | API 人物搜索（api_people） | 200 | HIT | 20 | API 200 返回候选，经人工核验排除 |
| 杰尼 | API 内容搜索（api_content） | 200 | HIT | 9 | API 200 返回候选，经人工核验排除 |
| 流量蜂 | HTML 人物搜索（html_people） | 403 | RISK_BLOCKED | 0 | html 挑战页，body 带 zh-zse-ck 风控标记 |
| 流量蜂 | HTML 内容搜索（html_content） | 403 | RISK_BLOCKED | 0 | html 挑战页，body 带 zh-zse-ck 风控标记 |
| 流量蜂 | API 人物搜索（api_people） | 200 | HIT | 13 | API 200 返回候选，经人工核验排除 |
| 流量蜂 | API 内容搜索（api_content） | 200 | HIT | 17 | API 200 返回候选，经人工核验排除 |
| 裴同学 | HTML 人物搜索（html_people） | 403 | RISK_BLOCKED | 0 | html 挑战页，body 带 zh-zse-ck 风控标记 |
| 裴同学 | HTML 内容搜索（html_content） | 403 | RISK_BLOCKED | 0 | html 挑战页，body 带 zh-zse-ck 风控标记 |
| 裴同学 | API 人物搜索（api_people） | 200 | HIT | 20 | API 200 返回候选，经人工核验排除 |
| 裴同学 | API 内容搜索（api_content） | 200 | HIT | 16 | API 200 返回候选，经人工核验排除 |

## 三、verdict 分布

- RISK_BLOCKED：**8** 条 —— 全部为 HTML 搜索页（html_people / html_content），HTTP 403，返回 zh-zse-ck 风控挑战页，未尝试绕过。
- HIT：**8** 条 —— 全部为 API 搜索（api_people / api_content），HTTP 200；返回的候选经公开资料核验为同名人/无关账号，已逐条排除（见 search_log_summary.json 的 rejected_candidates）。
- NO_RESULT：**0** 条。
- AUTH_INVALID：**0** 条。

## 四、为什么不是他（排除判据）

### 1. 裴明亮（真名线索）
- people 搜索返回 7 个同名账号（pei-ming-liang-24 / 41 / 66 / 74 / 84、63-92-79-93、pei-li-zhong）。
- 公开资料：回答数=0、文章数=0、粉丝 0–20，均为空号/沉睡号，无公开表达，也无「杰尼」「流量蜂」「裴同学」等别名或品牌交叉线索。不能算命中。

### 2. 杰尼（QQ 昵称线索）
- `zhang-ban-dong`（昵称「杰尼龟」）：宝可梦梗号，公开回答集中在王嘉尔、综艺娱乐话题，与目标业务无关。
- `sun-kai-wen-28`（昵称「杰尼」）：简介为东京传统艺术画廊从业者，职业方向不符，无真名交叉自述。
- 其余「杰尼/杰尼杰尼」昵称号：学生、芯片设计、生物医学工程、高校学生等身份，简介与正文均未出现真名或品牌交叉自述，证据不足排除。

### 3. 流量蜂（业务/品牌线索）
- `a-jie-31-68`（昵称「流量蜂暴-董先生」）：简介自称董姓 COO、前阿里新零售运营总监、前抖音 top1 服务商运营总监；姓氏与业务画像均对不上。
- `97-96-47-43-6`（昵称「流量蜂巢铺」）：招商教学号，简介仅「授人以鱼不如授人以渔」，无真名、无别名交叉证据。
- 其余蜂系账号：通信套餐、物联网卡、私域加盟、跨境引流等业务，与 AI 原创虚拟产品/小红书陪跑画像不符。

### 4. 裴同学（昵称线索）
- `tian-kong-zhi-cheng-16-29`（昵称「裴同学在职场」）：简介为多年 HR、上市公司职场干货公众号，方向是职场/团队管理，非 AI 虚拟产品、小红书陪跑。
- 其余「裴同学」小号：高中生、打工人、产品经理、大学生（金融工程）等身份，无真名或品牌交叉自述，证据不足排除。

## 五、检索限制说明

- 知乎 API 普遍要求 x-zst-81 / x-zst-82 等签名头；本次**未做签名逆向**，未伪造签名。
- HTML 搜索页被风控 403（zh-zse-ck 挑战页），未换 UA、未换 IP、未绕过验证码。
- 因此本次能做到的范围是：**API 候选筛查 + 公开资料人工排除**；无法据此确认对方是否在知乎开设过账号，也无法排除其使用未被这四个关键词覆盖的昵称/笔名活动。
- 本次仅采集公开表达内容；未采集、未推断私人生活信息，未作性格或私德评断。

## 六、产物清单

- `search_log.json`：四关键词 × 四入口的逐条请求记录（状态码、body_head_300、verdict、verdict_reason、候选 url_token）。
- `search_log_summary.json`：verdict_counts、hits_by_keyword、rejected_candidates 汇总。
- `profile.json`：未命中，记为 null。
- `answers.json` / `articles.json`：未命中，空数组。
- `_false_positive_杰尼龟_answers.json` / `_false_positive_articles.json`：筛查阶段误挂在无关账号名下的原始备查数据，**已确认非目标本人**，不并入正式档案。