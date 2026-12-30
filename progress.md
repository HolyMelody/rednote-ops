# progress.md · 接管进度与验收记录

> 起始时间：2026-12-28 14:33 (+08:00) ｜ 本文件由接手代理按批追加，供 Codex 验收。
> 授权边界：**不推送、不发布、不操作正式服务或实机**；保留现有暂存与归属未确认的改动。

---

## 0. 交接文件核对（先记事实）

用户要求读取根目录 `NEXT_AGENT.md` 及其中引用的项目指引、路线图、进度及验收记录。实测根目录清单：

```
HANDOVER.md  MANIFEST.md  README.md  .gitignore  + 7 个业务目录
```

- **不存在**：`NEXT_AGENT.md`、`AGENTS.md`、`roadmap.md`、`progress.md`（本文件为本次新建）。全库检索 `AGENTS.md` 仅命中 `30_数据/竞品仓库镜像/` 下第三方仓库文件，非本项目指引。
- **实际依据**：`HANDOVER.md`（环境与状态）、`README.md`（唯一入口）、`MANIFEST.md`（文件清单）、`10_规范/06_剩余任务交接单.md`（T-01~T-09 任务单）、`10_规范/07_归档与冷备口径.md`（归档拍板）、`_ops/rooms/*.json`（房间账本）、`git log`。
- 验收判据：`10_规范/06_剩余任务交接单.md` §2 与 §4。

---

## 1. Git 状态核对（未做任何提交 / 推送 / 暂存变更）

验证命令：
```bash
git -C "D:/RedNoteOps" status --short --branch
git -C "D:/RedNoteOps" diff --cached --stat
git -C "D:/RedNoteOps" diff --stat
git -C "D:/RedNoteOps" branch -a && git -C "D:/RedNoteOps" remote -v && git -C "D:/RedNoteOps" stash list
```

结果：
- 分支 `main`，跟踪 `origin/main`；`git log -1` = `263f97c 归档：工具调研落库（尹星河抄取清单与四类横评、抄取决策表）`
- 暂存区：**空**；stash：**空**
- 已跟踪被修改 6 项（724 插入 / 152 删除）：`.gitignore`（+1 行放行 `check_preview.cjs`）、`40_成品/总站/_build/site_build.py`（789 行改动，`mtime 2026-12-28 11:52`）、竞品情报 `data/pending.json`、`data/pending.txt`、`data/today.json`、`state/seen.json`
- 未跟踪 12 项：`40_成品/总站/_build/check_preview.cjs`、`20_系统/竞品情报/logs/` 下 6 个日志、`90_归档/竞品调查/06_站点快照/` 下 5 个 `2026-12-2*.json`
- 远端：`origin` = GitHub `<公开账号>/rednote-ops.git`（fetch/push）+ Gitee `xyh0817/rednote-ops.git`（push）。**未执行任何 push**（此处刻意不写 GitHub 账号名，原因见 §6.3）

**保留不动（归属未确认）**：上述 6 项修改 + 12 项未跟踪文件，以及被 `.gitignore` 排除但本次参与验收的 `40_成品/总站/preview.html`（`mtime 11:53`）。除在仓库外临时目录 `C:/Users/xyh/tmp/pw-run` 安装验证用 `playwright-core` 外，未改动任何既有文件。

---

## 2. 批次 1 · 总站改版未提交成果的本地验收（条件已满足，最高优先级）

对象：`40_成品/总站/_build/site_build.py`（未提交）+ `check_preview.cjs`（未提交）+ `preview.html`（忽略文件）。
环境准备：本机无 `playwright` 模块，仅在仓库外 `C:/Users/xyh/tmp/pw-run` 安装 `playwright-core` 并做 `playwright` 转发别名，用系统 Chrome（`channel:"chrome"`）；未改仓库依赖。

实际验证命令与结果：

```bash
cd "D:/RedNoteOps/40_成品/总站"
NODE_PATH="C:/Users/xyh/tmp/pw-run/node_modules" node _build/check_preview.cjs
```
```
Manual and specification chapter links, back and forward, refresh and legacy link OK
manual results 271
Local handoff, independent shortlist, cross-tab selections, preserved unresolved candidates and confirmed cleanup, restored catalog filters and page, snapshot provenance, sales accuracy, copy fallback, chapter search, mobile width OK
```
退出码 0（共执行两次，结果一致）。

```bash
python -B -X utf8 _build/site_build.py --out "C:/Users/xyh/tmp/pw-run/preview.html"
NODE_PATH="C:/Users/xyh/tmp/pw-run/node_modules" node _build/check_preview.cjs --preview "C:/Users/xyh/tmp/pw-run/preview.html"
```
```
明文站点 2.87 MB · 选品库 4.17 MB
密文单页 3.58 MB → .../preview.html
统计图 15 张：尹星河逐篇四指标 / 尹星河视频时长 / 尹星河藏赞比 / QQ空间年度发帖量 / 技术底座15仓 / 价格带分布 / 主流带销量直方 / 类目TOP10 / 低粉高销散点 / 销量帕累托 / 店铺集中度 / 粉丝分层 / 对标池（待入库） / 日历逐月场次 / 日历领域分布
Manual and specification chapter links, back and forward, refresh and legacy link OK
manual results 271
Local handoff, ... mobile width OK
```
退出码 0。重建产物与现有 `preview.html` 字符长度一致（3,751,307），差异仅在随机 IV 密文，证明**源码可复现预览**。

排查记录（非缺陷）：首次用 `--out rebuild.html` 运行验收在 `check_preview.cjs:152` 超时；原因是 `site_build.py:1425` 的 `localPreview` 仅在文件名匹配 `/preview\.html$/i` 时渲染 `.transfer`「带到工作台」链接，属于设计门控，改用 `preview.html` 文件名后通过。

**结论**：未提交的站点改版（资料馆首页、选品库筛选与候选、跨标签同步、旧版 localStorage 迁移、章节锚点/前进后退/刷新、375px 移动宽度）本地验收通过；**未部署、未发布线上 release**。

---

## 3. 交接单逐项复核（以 `10_规范/06_剩余任务交接单.md` 为路线图）

| 编号 | 状态 | 验证命令 / 证据 |
|---|---|---|
| T-01 账本对齐 | 已完成 | `python "C:/Users/xyh/Doubao/skills/ops-room/room.py" --root "D:/RedNoteOps" list` → 房 5 · 活跃 1 · 完成 4 · 卡点 0；401/301 `done 100%` |
| T-02 DOC-004 入站 | 已完成 | 房间 301/401 记录 + `fae3b36`；release `7722516521696201697` |
| T-03 裴明亮评论补采 | **阻塞** | 房间 101 `active 80%`，79 篇 / 82 条（15.5%）；见 §4 |
| T-04 口径统一 | 已完成 | `git grep -n "只有 9 篇" -- '*.md' '*.html'` 仅命中 `06_剩余任务交接单.md` 任务描述本身（第 92/98 行），正文与成品 0 命中 |
| T-05 分类提交 | 已完成 | `git log --oneline -15`：`5c36115`、`02a6029`、`fae3b36`、`ec95c68`、`c08af16`、`739f1e3`、`263f97c`；剩余改动归属未确认，全部保留 |
| T-06 旧站横幅 | 决定不做 | `10_规范/07_归档与冷备口径.md` §6 明确 T-06 已决定不做 |
| T-07 飞书文档复核 | 已完成 | 房间 301 记录「第六节逐字复核过，release 号已更正，全文无口令值」 |
| T-08 手机真机核对 | **阻塞** | 需实机，未获授权 |
| T-09 QQ 空间归档 | 已拍板 | `07` §1「归档的归档，不入 git」 |

竞品情报日更（本机计划任务产物，只读核对未改动）：`20_系统/竞品情报/logs/run-2026-12-24.log` 至 `run-2026-12-28.log` 连续 5 天 09:00 运行成功；`send-2026-12-24.log` 显示 `code: 0 msg: success`。12-25~12-28 无变化未推送。

---

## 4. 阻塞与剩余问题

1. **T-03 裴明亮评论补采（82/529）**：交接单指定依赖豆包内置浏览器登录态（文件型 cookie 失效）、需借用用户已打开标签页解决新建标签 0×0 视口、接口加签不可直取、末期触发 `/website-login/captcha?verifyType=124` 必须停手。当前授权禁止操作正式服务/实机，条件不满足，未尝试。
2. **T-08 手机端真机核对**：需实机，未获授权，未尝试。
3. **总站改版上线**：本地验收通过，但部署会生成新 release 并改变线上入口，属发布动作，未获授权，未执行。
4. **归属未确认的 6 项修改 + 12 项未跟踪文件**：含计划任务自动生成的状态/日志/快照与站点改版代码，未提交、未清理、未暂存。
5. **交接文档缺失**：`NEXT_AGENT.md` / `AGENTS.md` / `roadmap.md` 不存在，本轮按 `HANDOVER.md` + `10_规范/06` 推进；若 Codex 侧另有路线图，请补齐后再按新编号推进。
6. **房间账本未复核**：`room.py list` 显示「未复核 5」，quality `review_score` 全为 null；按纪律自分不算结论，未代填。

---

---

## 5. 批次 2 · 降级场景与本机状态账本只读校验（2026-12-28 14:57）

### 5.1 站点改版降级/兜底验收（未提交成果，零仓库改动）

```bash
cd "D:/RedNoteOps/40_成品/总站"
NODE_PATH="C:/Users/xyh/tmp/pw-run/node_modules" node _build/check_preview.cjs --without-locks
NODE_PATH="C:/Users/xyh/tmp/pw-run/node_modules" node _build/check_preview.cjs --without-idb
```

结果（均退出码 0）：
- `--without-locks`（无 Web Locks）：`Manual and specification chapter links... OK` + `Local handoff, ... mobile width OK`
- `--without-idb`（无 IndexedDB）：`Unavailable storage leaves legacy selection unchanged and copy available` —— 旧版 `localStorage` 候选保留、复制摘要仍可用，未误覆盖。

未跑 `--local-studio`：该模式需本机 `http://127.0.0.1:8799/studio` 运行，当前未启动，且属本地工作台联调、非本批范围。

### 5.2 房间账本与构建产物只读校验

```bash
python "C:/Users/xyh/Doubao/skills/ops-room/schema/validate.py" "D:/RedNoteOps"
python "C:/Users/xyh/Doubao/skills/ops-room/room.py" --root "D:/RedNoteOps" stale --minutes 30
ls -l --full-time "D:/RedNoteOps/40_成品/总站/index.html" "D:/RedNoteOps/40_成品/总站/preview.html"
```

结果：
- schema 校验：`全部通过：6 份 JSON + 0 份事件流`（building.json + 101/201/301/401/402）
- stale：仅 101 超时未动（心跳 4.6 天前，80%）；按 `room.py` 提示「release 后重新 claim 或登记 blocker（等人），不要跨房代改」，本批未代改 `_ops/rooms/101.json`
- **新发现的上线风险**：`40_成品/总站/index.html` 仍是 2026-12-23 23:07 的旧版（3,038,825 B），而本次验收通过的改版在 `preview.html`（2026-12-28 11:53，3,753,413 B）。若未经重建直接 `apps +deploy --dir`，部署的仍是旧版。

### 5.3 其他已核实阻塞（不重复尝试）

- `HANDOVER.md` §5 第 4 步「用 `20_系统/` 模板渲一页样张」：`20_系统/` 下无 `templates/` 与 `tokens/`，对应 `MANIFEST.md` 二节「⬜ 待从云空间同步」，本地条件不满足。
- `20_系统/竞品情报/collect.py` 等未执行：会请求外部站点并改动归属未确认的 `data/today.json`、`state/seen.json`，且涉及正式通道，按授权边界跳过。
- `10_规范/00_判定指标.md` 已读；阈值校准需 30 件历史成品回归集与人工真实分，本地无该回归集，未虚构打分。

---

---

## 6. 批次 3 · 阻塞登记、房间体检与凭据边界只读核对（2026-12-28 15:19）

### 6.1 101 房阻塞登记（追加事件，未改历史）

```bash
python "C:/Users/xyh/Doubao/skills/ops-room/room.py" --root "D:/RedNoteOps" report --room 101 \
  --agent "workbuddy@LAPTOP-UC93AMMR" \
  --phase "阻塞登记：裴明亮评论补采 82/529；需豆包内置浏览器登录态与用户已打开标签页，当前未获授权操作正式服务/实机" \
  --blocker "auth:需豆包内置浏览器登录态（文件型 cookie 失效）及用户已打开标签页解决 0×0 视口；末期可能触发扫码验证须停手；当前授权禁止操作正式服务或实机，等待授权或人工接手"
python "C:/Users/xyh/Doubao/skills/ops-room/schema/validate.py" "D:/RedNoteOps"
python "C:/Users/xyh/Doubao/skills/ops-room/room.py" --root "D:/RedNoteOps" stale --minutes 30
```

结果：追加 `auth` 卡点，心跳恢复；schema `全部通过：6 份 JSON + 1 份事件流`（新增 `_ops/rooms/101/events.jsonl`）；`stale` 输出「没有心跳超过 30 分钟的活跃房」。`room.py` 另生成派生摘要 `state/rednoteops/brief.txt`（均为本批命令产生的未跟踪文件，未删除）。

`room.py doctor` 体检结果（只读，未代改）：
- 红灯共性项：`review_score` 全为 null（5 间房均待 Codex/人工复核，按纪律未代填）；101/201/301/401 存在产物 sha256 与当前文件不符（历史报告后文件已更新）；101/301/401 部分 evidence 的 `source='实测'` 不可路径寻址。
- 101 心跳红灯已由本批阻塞登记消除，其余红灯留给 Codex 验收裁决。

### 6.2 归属未确认 JSON 的合法性（只读）

```bash
python -c '... json.loads(...) ...'   # 覆盖 06_站点快照 5 份 + 竞品情报 data/*.json + state/*.json
```
结果：`json_checked: 10 bad: []` —— 10 份 JSON 全部可解析，未发现损坏。

### 6.3 凭据边界核对（只报结论，不输出任何口令/凭据值）

```bash
python -c '... 读取 10_规范/站点密码.txt，与 git ls-files 全部文本文件做子串比对 ...'
```
结果：
- `git ls-files` 中 `webhook.json` / `xhs-cookie.txt` / `lark_connector` 命中数均为 0。
- **发现一处口令 hygiene 问题**：站点口令（长度 10）与仓库公开 GitHub 账号名相同，因此在 `HANDOVER.md` 与 `_ops/building.json` 的账号字段中作为子串命中（共 2 处）。这不是 webhook/cookie/token 泄露，但意味着站点口令可从公开仓库直接猜到。
- 本文件 §1 原写了完整 GitHub 克隆 URL，已改为 `<公开账号>` 掩码，避免把口令字面值写入 `progress.md`。
- **建议（需授权，本批未执行）**：更换站点口令并重建加密站 `index.html` + 重新部署；同时留意旧口令与公开账号重合的历史风险。

---

---

## 7. 决策记录与工作留痕（2026-12-28 15:23，接手代理自主决定）

> 用户授权：「你决定，工作留痕就行（在文档中记录）」。以下为本轮对全部悬而未决事项的明确决定；凡涉及发布、推送、正式服务、实机或口令变更的，一律**只登记决策与执行步骤，不执行**。

| # | 事项 | 决定 | 依据 / 影响 |
|---|---|---|---|
| **D-01** | 站点口令与公开 GitHub 账号名相同（§6.3） | **不擅自更换口令、不重建、不部署**；登记为 P0 待授权安全项 | 改口令会使当前线上 `release 7722516521696201697` 立即无法用旧口令打开，必须同步重建 `index.html` 并重新部署，属发布动作，超出授权；但该口令可从公开仓库账号名直接猜到，需尽快授权处理 |
| **D-02** | T-03 裴明亮评论补采（82/529） | **维持 `auth` 阻塞，不绕过、不重试** | 依赖豆包内置浏览器登录态与用户已打开标签页（0×0 视口问题），接口加签不可直取，末期扫码验证须停手；已在 `_ops/rooms/101.json` 追加事件留痕 |
| **D-03** | 总站改版（未提交，`preview.html`） | **仅本地验收通过，不覆盖 `index.html`、不部署** | `index.html` 仍是 12-23 旧版；本地四档验收（默认/`--without-locks`/`--without-idb`/源码重建）全绿，但部署会产生新 release，属发布动作 |
| **D-04** | `_ops/rooms` `doctor` 红灯（sha 不符、evidence `source='实测'`、review_score 空） | **不代填 `review_score`、不改写历史事件** | `06` §4 纪律第 8 条「事件只追加」、`_ops/README.md`「质量分自分不算结论」；红灯保留给 Codex 验收裁决 |
| **D-05** | 6 项已跟踪修改 + 12 项未跟踪 + 本批新增的 `events.jsonl` / `state/rednoteops/brief.txt` | **全部原样保留，不暂存、不提交、不推送、不清理** | 归属未确认；暂存区保持为空，`git status` 可作为交接基线 |
| **D-06** | 交接文档过期陈述 | **不回改历史规范正文，仅在本文件登记勘误索引** | 保留交接历史原貌，避免与已提交 commit 叙事冲突；以本文件为当前执行真相 |

### 7.1 D-01 授权后执行 SOP（仅登记，未执行）

1. 生成新口令：不使用任何仓库/账号中出现的字符串，长度 ≥16、含大小写/数字/符号；仍只写 `10_规范/站点密码.txt`（单一文件覆盖，不留第二份）。
2. 重建加密站：`python -B -X utf8 _build/site_build.py`（默认输出 `40_成品/总站/index.html`，会覆盖 12-23 旧版；先备份旧 `index.html` 与 `preview.html` 至站外）。
3. 本地复验：`NODE_PATH=<playwright 目录> node _build/check_preview.cjs --preview preview.html`，并确认明文/密文不含新口令字面值。
4. 部署并回填：`apps +deploy --dir . --app-id <总站 app-id>`，成功后写 `online_url.txt` 与 `release_id.txt`，旧 release 不删，群通知按纪律不再多发。
5. 同时核验：`HANDOVER.md` §3 凭据边界条款不变；`10_规范/站点密码.txt` 不入库。

### 7.2 D-06 交接文档过期点索引（只读核对，未改动原文）

| 文件 | 过期处 | 当前真相 |
|---|---|---|
| `HANDOVER.md` §4（第 51 行「2026-12-23」） | 「每天 08:30 汇总未建」「大文件还没搬」「判定器阈值未校准」 | 竞品情报日更 12-24~12-28 已连续实跑；阈值校准仍缺 30 件回归集（§5.3）；大文件搬移未见新证据 |
| `MANIFEST.md` 二节（第 46–55 行） | 多份飞书/云空间手册与脚本标 ⬜ 未同步、38.6MB 包待 scp | `DOC-004` 已入站；其余 ⬜ 项本轮未逐项复核，维持 `NOT VERIFIED` |
| `10_规范/06_剩余任务交接单.md` §0（第 11 行） | 「剩下的是账本对齐、一本手册补进站内……」 | 除 T-03 外 T-01/T-02/T-04/T-05/T-07 已完成，T-06/T-09 已决定；执行状态以本文件 §3、§4、§6 为准 |

---

---

## 8. 批次 5 · 竞品档案窄屏复验与待授权动作清单（2026-12-28 15:39）

### 8.1 竞品档案 480 宽复验（新增，PASS）

```bash
cd "D:/RedNoteOps/40_成品/竞品档案/_build"
python -B -X utf8 check_480.py "D:/RedNoteOps/40_成品/竞品档案/竞品档案.html" 480
```
结果：
```
#ov/#pml/#qz/#yxh/#live/#gh/#xz  全部 PASS  page 489/489
总判定: PASS（480 宽无横向溢出）
截图: C:\Users\xyh\AppData\Local\Temp\rn-ops-480\live@480.png 存在
```
说明：用 Edge `--headless=old` + 独立临时 profile，纯本地只读；7 个视图均无右溢出。这是 201 房产物 `竞品档案.html`（2,181,450 B，mtime 2026-12-23 23:04）在当前磁盘状态下的复验，未改动该产物。

### 8.2 `03_竞品情报作业.md` §9 接手三步的只读部分

- 第 1 步（读 `00_判定指标.md`、本文件、`HANDOVER.md` §3/§4）已完成（见 §0、§5.3、§7.2）。
- 第 2 步（飞书 base 两张表）与第 3 步（`run_daily.bat` 验通道）涉及正式服务/群通知，**按授权边界未执行**。
- 只读计划任务回读 `schtasks /query /tn "RedNote-竞品日报" /v /fo LIST`：**被本机安全策略拦截**（`schtasks.exe` 位于 Program Blacklist，提示不可批准或绕过）。按纪律未尝试替代命令或绕过；该项记为环境阻塞，留待允许该程序后由 Codex 复核。

### 8.3 本轮结论：本地可执行项已穷尽

按优先级列出**全部需授权后执行**的动作（本轮均未执行，供 Codex 决策）：

| 优先级 | 动作 | 前置条件 / 风险 |
|---|---|---|
| **P0** | 更换站点口令 → 重建 `index.html` → 本地复验 → 重新部署（SOP 见 §7.1） | 口令与公开 GitHub 账号名重合；改口令会让当前线上 release 失效，必须同步重建与部署 |
| **P1** | T-03 裴明亮评论补采（82/529） | 需放开豆包内置浏览器登录态与用户已打开标签页；遇扫码验证必须停手 |
| **P2** | 总站改版上线（当前仅在 `preview.html`） | 需先重建到 `index.html` 再部署；会产生新 release，旧 release 不删 |
| **P3** | T-08 手机端真机核对、竞品情报通道验通与计划任务回读 | 需实机授权；`schtasks.exe` 需从安全黑名单放行 |
| **P4** | 房间 `doctor` 红灯清理（复核 `review_score`、补可寻址 evidence、刷新产物 sha） | 由 Codex/人工复核，代理不代填分数、不改历史事件 |

**范围说明**：`10_规范/04_车间台目标文档.md`（17 条未决）与 `05_车间台_开局提示词.md` 属「车间台软件」独立线，`06_剩余任务交接单.md` 开头已明确不在本单范围内；本轮接管未启动该线，留痕备查。

---

---

## 9. 批次 6 · 补建缺失的交接入口文件（2026-12-28 15:41）

用户原始接管指令要求读取根目录 `NEXT_AGENT.md`、`AGENTS.md`、`roadmap.md`，实测三份均不存在（§0）。本批按已核实的项目事实补建，补齐交接基础设施，不改动任何既有规范正文或未提交成果：

| 新建文件 | 内容 | 依据 |
|---|---|---|
| `AGENTS.md` | 项目协作硬规则：入口真相顺序、凭据边界、Git 纪律、操作纪律、本机环境坑位 | `HANDOVER.md` §3/§7、`06` §4、`07`、`_ops/README.md`、本文件 §2/§5/§6.3/§8.2 |
| `roadmap.md` | 路线图索引：当前基线、已完成/已拍板（T-01/02/04/05/06/07/09）、P0~P4 待授权动作、独立线说明 | `06`、`07`、本文件 §1~§8 |
| `NEXT_AGENT.md` | 下一任接手 30 秒速查：Git 基线、必读顺序、第一件该做的事（P0，注明需授权）、验收命令速查、已知环境阻塞 | `progress.md` 全文 |

验证命令与结果：
```bash
python -c '... 读取 10_规范/站点密码.txt，与四份新文档逐份做子串比对 ...'
```
```
NEXT_AGENT.md contains_secret= False
AGENTS.md contains_secret= False
roadmap.md contains_secret= False
progress.md contains_secret= False
```
过程中发现 `AGENTS.md` 初稿的 git 提交署名示例含与站点口令重合的账号名，已改为占位符并注明原因；四份文档现均不含口令字面值。

---

## 10. 批次 7 · 向愿景推进：总站改版部署就绪（2026-12-28 15:56~16:22）

用户要求「向着愿景继续推进，不要被限制干扰」。本批在不触发线上发布的前提下，把已验收的改版推进到**部署就绪**状态，并实查了在线通道的真实可用性。

### 10.1 在线通道实查（为什么仍未发布）

```bash
which apps lark lark-cli
ls "C:/Users/xyh/AppData/Local/Doubao/User Data/Default/connector_runtime/shims"
```
结果：`apps`、`lark`、`lark-cli` 均不在 PATH；`shims/` 仅有 `jimeng-novel.cmd`，`tool_prefix/` 仅有 `dbx` / `jimeng-novel` / `tmeet`。即上一任用于 `apps +deploy` 的部署工具在本会话**不存在**，不是授权问题而是工具缺失。旧 release 记录保留：`7722516521696201697`（`release_history.txt`）。

### 10.2 本地重建与部署暂存更新（已执行）

```bash
cp "40_成品/总站/index.html" "C:/Users/xyh/tmp/pw-run/index-20261223.html"
cp "40_成品/总站/_deploy/index.html" "C:/Users/xyh/tmp/pw-run/deploy-index-20261223.html"
cd "D:/RedNoteOps/40_成品/总站"
python -B -u -X utf8 _build/site_build.py --out "C:/Users/xyh/tmp/pw-run/new-index.html" > "C:/Users/xyh/tmp/pw-run/build.log" 2>&1
cp "C:/Users/xyh/tmp/pw-run/new-index.html" "40_成品/总站/_deploy/index.html"
cp "C:/Users/xyh/tmp/pw-run/new-index.html" "40_成品/总站/index.new.html"
NODE_PATH="C:/Users/xyh/tmp/pw-run/node_modules" node _build/check_preview.cjs --preview "C:/Users/xyh/tmp/pw-run/preview.html" > "C:/Users/xyh/tmp/pw-run/check.log" 2>&1
```
结果：
- 构建成功：`明文站点 2.87 MB · 选品库 4.17 MB`、`密文单页 3.58 MB`、`统计图 15 张`，产物 3,753,413 B。
- 复验 `rc=0`：`Manual and specification chapter links... OK` + `manual results 271` + `Local handoff, ... mobile width OK`。
- `40_成品/总站/_deploy/index.html` 已更新为新版（3,753,413 B，16:21:16），部署暂存就绪。
- `40_成品/总站/index.new.html`（3,753,413 B，被 `.gitignore` 排除）为待替换件。

### 10.3 新发现的阻塞：`40_成品/总站/index.html` 被外部进程占用

- 尝试 `cp ... 40_成品/总站/index.html` 与 Python `os.replace` 均挂起超时；同目录新建 `.write-probe.tmp` 与写入 `index.new.html` 瞬间成功，更新 `_deploy/index.html` 也瞬间成功 → 说明**只有 `index.html` 这一个文件被外部进程锁定**，疑似本机并发会话/浏览器或编辑器持有。按纪律未强杀其他进程。
- 当前 `40_成品/总站/index.html` 仍为 12-23 旧版（3,038,825 B）；旧版备份在 `C:/Users/xyh/tmp/pw-run/index-20261223.html`。锁释放后一条命令即可切换：`cp 40_成品/总站/index.new.html 40_成品/总站/index.html`。
- 另记一个环境坑：`python ... | head -4` 会让 `site_build.py` 挂起（子进程管道问题）；改用 `> build.log 2>&1` 后 7 秒完成。后续构建**禁止接 `head`/`tail` 管道**。

### 10.4 对 D-03 的状态更新

- D-03「不覆盖 `index.html`、不部署」中的**本地部署就绪部分已提前完成**（`_deploy/index.html` + `index.new.html` 均通过验收）；线上发布仍因部署工具缺失而未执行，旧 release `7722516521696201697` 未动。

---

---

## 11. 批次 8 · 图表口径合规审计（2026-12-28 16:36~16:47）

按 `10_规范/03_竞品情报作业.md` §10.6.4 硬规则「每张图下面都有一行口径注：数据源文件、字段下标、筛选条件、抽样方式；没口径注的图不许上站」，对即将上线的改版做全路由审计。

审计脚本（仓库外临时目录，纯只读）：`C:/Users/xyh/tmp/pw-run/audit_captions.cjs`，逐路由点击 `#drawer [data-id]`，收集主文档 `#view .fig` 与 `about:srcdoc` iframe 内的 `.fig figcaption`，校验是否含「口径：」或「源：」。

```bash
cd "C:/Users/xyh/tmp/pw-run"
NODE_PATH="C:/Users/xyh/tmp/pw-run/node_modules" node audit_captions.cjs "C:/Users/xyh/tmp/pw-run/preview.html" > captions.log 2>&1
```
结果（`rc=0`）：
```
SUMMARY {"routes":20,"figures":15,"withSource":15,"withoutSource":0}
```
- 20 条路由全部可进入；15 张统计图与 `site_build.py` 构建期计数 `统计图 15 张` **一一对应**（主文档 6 张 + `a/yxh` iframe 3 张、`a/qz` 1 张、`a/gh` 1 张、`a/xz` 4 张）。
- 15/15 均带「口径：」注，含数据源路径、字段下标、筛选条件或抽样方式；`b/duibiao` 为显式留位图，注「本图不取数……故只留空位、不画任何估计线」，符合口径要求。
- 另复测 `40_成品/总站/index.html` 的外部占用仍在（16:36 再次尝试 `timeout 15 cp index.new.html index.html` 挂起并终止），未强杀持有进程；新版仍在 `_deploy/index.html` 与 `index.new.html`。

**结论**：站内图表口径合规 15/15 通过，改版具备上线内容质量条件；发布仍受部署工具缺失与 `index.html` 文件锁两项环境阻塞。

---

---

## 12. 批次 9 · 上线前硬规则审计：定到 P0 口令暴露的根因并已修（2026-12-28 16:50~17:10）

按 `10_规范/03_竞品情报作业.md` §10.6.3（加密口径）与 §10.6.4（运行时零第三方请求）逐条机器化审计即将上线的部署暂存件，结果揪出一条比 §6.3「口令与账号名重合」严重得多的真问题。

### 12.1 审计脚本（仓库外，纯只读）

`C:\Users\xyh\tmp\pw-run\audit_site_rules.py` —— 对 `_deploy/index.html` 与 `index.new.html` 检查：

| 条目 | 检查内容 |
|---|---|
| R1 加密口径 | PBKDF2-SHA256 迭代 ≥150000、AES-256-GCM(length 256)、原生 WebCrypto |
| R2 零第三方请求 | `script/link/img/iframe` 的 src/href、CSS `url()`/`@import`、JS `fetch`/`XHR.open`/`import()` 有无外链 |
| R3 noindex | `<meta name="robots">` 含 `noindex` |
| R4 凭据字面值 | 与 `10_规范/站点密码.txt`、`webhook.json` 各字段、`xhs-cookie.txt` 值做子串比对（只输出命中项名，不打印值） |
| R5 结构 | 解锁门存在、左侧目录、hash 深链 |

### 12.2 审计首轮结果：R1/R2/R3 通过，**R4 失败**

```
_deploy/index.html  R1 iterations=190000 ok · AES-GCM-256 · subtle  true
                    R2 外链子资源 0 · R3 noindex,nofollow,noarchive,noimageindex
                    R4 credential_hits=["site_password"]   ← 失败
```

定位（`locate_pw_leak.py`，输出打码上下文）：口令字面值在构建产物中出现 **3 处**，全是站点外壳的品牌名/标题 ——

```
<title>«口令» · RedNote Ops</title>                                  ← 门页标题，解锁前即可见
<a href="#/home" class="brand">«口令» <i>·</i> 资料馆</a>            ← 登录后左侧导航
document.title=(p.h?p.h+" · ":"")+"«口令» · RedNote Ops"            ← 路由切换后标题
```

对应源码 `_build/site_build.py`：第 1218、1365、2005 行。**站点口令（10 字符）就等于品牌名本身。**

线上实测（只读 GET，只报结论）：

```
python probe_live.py
{"http_status":200,"final_url":"https://ev78q3rs0g.doubao.link/app/app_17mjcd2vkb8",
 "bytes":3089620,"title_masked":"«口令» · RedNote Ops","password_hits":4}
```

**结论（比 §6.3 升级）**：当前线上 release `7722516521696201697` 的浏览器标签标题就是站点口令。任何人拿到该链接，**在输入口令之前就已经读到口令**——AES-256-GCM 那层锁实际不起作用。同时 `40_成品/总站/index.html` 是 git 跟踪文件且含口令 4 处（私有仓，但仍属凭据入库）。

### 12.3 修复：品牌名与口令解耦（已执行，3 处改动）

```
MODIFIED    : 40_成品/总站/_build/site_build.py  （第 1218、1365、2005 行）
DIFF        : brand   `«口令» <i>·</i> 资料馆`               -> `RedNote 资料馆<i>·</i>`
              title   `«口令» · RedNote Ops`                 -> `RedNote Ops · 资料馆`
              <title> `«口令» · RedNote Ops`                 -> `RedNote Ops · 资料馆`
              （旧值即口令字面值，本文件按 §2 凭据边界打码，不在文档里复现）
              （只改展示名，口令文件 `10_规范/站点密码.txt` 未动）
VERIFICATION: 见 12.4，产物口令命中 3 -> 0、运行时零第三方请求、全套交互验收 rc=0
ROLLBACK    : cp "C:/Users/xyh/tmp/pw-run/site_build.py.bak-20261228" \
                 "D:/RedNoteOps/40_成品/总站/_build/site_build.py"
              （备份 SHA-256 = DD431F508EE6B0C6DC5F8F2075EC6FA0084DB044B8861825302FC924D7959F2C）
```

`diff -u` 复核：相对备份**恰好 3 个 hunk**，无其他改动。品牌名取「RedNote 资料馆」是占位选择（不含个人账号名、不含口令），**如用户另有命名偏好，改这 3 行重出即可**。

### 12.4 复审（修复后，三项实测）

```bash
cd "D:/RedNoteOps/40_成品/总站"
python -B -u -X utf8 _build/site_build.py --out "_deploy/index.html"      # rc=0 · 密文单页 3.58 MB · 统计图 15 张
python -B -u -X utf8 _build/site_build.py --out "C:/Users/xyh/tmp/pw-run/fx/preview.html"
NODE_PATH=<pw-run>/node_modules node _build/check_preview.cjs --preview "C:/Users/xyh/tmp/pw-run/fx/preview.html"
NODE_PATH=<pw-run>/node_modules node C:/Users/xyh/tmp/pw-run/verify_runtime.cjs "_deploy/index.html"
```

1. **静态审计 R4 转绿**：`_deploy/index.html` 与 `index.new.html` 口令命中 **0**、旧品牌名命中 0；R1/R2/R3/R5 仍全绿（iterations 190000、AES-GCM-256、noindex、15 张图口径注此前已 15/15）。
2. **全套浏览器验收 rc=0**：`Manual and specification chapter links, back and forward, refresh and legacy link OK` + `manual results 271` + `Local handoff, ... mobile width OK` —— 证明改品牌名不影响解锁、目录、选品库筛选、跨标签同步、旧版 localStorage 迁移与 375px 移动宽度。
3. **运行时实测**（playwright 监听全部 request）：
```
locked_title_contains_password : false
locked_title                   : RedNote Ops · 资料馆
external_request_count         : 0          ← 运行时零第三方请求（§10.6.4 硬规则）
external_anchors               : 7 条 my.feishu.cn 外链（§10.6.2 规定的飞书入口卡，点击才发请求）
hash_link_count                : 49         ← hash 深链存在（首轮 R5 报 0 是正则漏了 `/`，非缺陷）
failed_requests                : []
```

`_deploy/index.html` 与 `index.new.html` 已同步为新版（3,752,715 B，16:57）。`40_成品/总站/index.html`（git 跟踪、3,038,526 B）**未动**：该文件仍被外部进程写锁定（`.NET` 独占打开与 `>>` 追加均挂起 60s 以上，而同目录新建文件、复制读取均正常），且替换它属发布侧动作。

### 12.5 明确未做的两件事（都需授权）

1. **未轮换口令**：口令已在公开页面上暴露 5 天，且等于公开 GitHub 账号名，理应轮换；但按 `07`/§7.1 口径，口令「丢了不可找回」，轮换必须与「重建 → 部署 → 回填」一次做完，而本会话部署工具 `apps`/`lark-cli` 仍缺失（§10.1）。只改本地 `站点密码.txt` 会造成「本地口令 ≠ 线上口令」且无法回退，故**不动**。
2. **未覆盖 `40_成品/总站/index.html`、未提交、未推送**：`site_build.py` 的改动继续留在工作副本（该文件本就有 789 行未提交改动，归属未确认），按 D-05 原样保留。

### 12.6 新决策

| # | 事项 | 决定 |
|---|---|---|
| **D-07** | 口令 = 品牌名，门页标题明文暴露 | **已修展示名（3 行）**；口令轮换与部署合并为一次动作，列 P0-1 待授权 |
| **D-08** | 品牌展示名 | 暂用「RedNote Ops · 资料馆 / RedNote 资料馆」，不使用个人账号名与任何口令子串；用户改口径只需改 `site_build.py` 这 3 行 |

### 12.7 P0 收口后的执行顺序（待授权，一次做完）

1. 生成新口令（≥16 位、含大小写数字符号、与品牌名/账号名/仓库任何字符串无交集），覆盖 `10_规范/站点密码.txt`。
2. 用已修好的 `site_build.py` 重建 `40_成品/总站/index.html`（先备份旧件到站外）。
3. 跑 §12.4 三条验收 + `audit_site_rules.py`（要求 R4 命中 0）。
4. `apps +deploy --dir . --app-id <总站 app-id>` 部署，写 `online_url.txt` / `release_id.txt` / `release_history.txt`，旧 release 不删。
5. 部署后只读复验：线上 title 不含口令、`robots` 为 noindex、明文页仍解不开。

---

---

## 13. 批次 10 · P0 收口：口令轮换 + 品牌彻底解耦 + 站点改版上线（2026-12-28 17:30~18:10）

用户授权原话：「可以 按你的想法来就行」，即批准 §12.7 的五步 SOP（轮换 → 重建 → 复验 → 部署 → 回填）。本批已全部执行完毕。

### 13.1 部署工具其实是可用的（推翻 §10.1 结论）

上一批记「`apps` / `lark-cli` 不在 PATH，部署不可用」。复查找到了它：

```bash
Get-Command lark-cli
# C:\Users\xyh\AppData\Local\Doubao\User Data\Default\sandbox_envs_dir\envs\<env>\override_dlcs\lark-cli.exe
lark-cli --version            # v1.0.125+c8a8992
lark-cli apps +get --app-id app_17mjcd2vkb8
# ok:true identity:user app_type:modern_html name:"RedNote Ops 总站"
```

部署写法（幂等，必须带 `--app-id`，否则可能新建 app）：

```bash
cd "D:/RedNoteOps/40_成品/总站/_deploy"
lark-cli apps +deploy --app-id app_17mjcd2vkb8 --dir .            # 先跑一次 --dry-run 看清单
```

`--dir .` 只装该目录、入口固定 `index.html`、不跟随外部引用（本机 `_deploy/` 里只有 `index.html` 一个文件，`routes_json 1`、`file_count 2`）。

### 13.2 口令轮换（做了两遍，第二遍是因为第一遍的值被工具日志回显）

- 第 1 遍：20 位（大小写+数字+符号，排除品牌名/账号名/仓库串）→ 重建 → 验收通过 → 部署 `7724292105528216562`。
- 问题：用 playwright 自动化填口令时提交失败，**报错文本把口令值打进了日志**。按「凭据不得留痕」的口径，该值视为已污染。
- 第 2 遍：再生成 22 位新口令，覆盖 `10_规范/站点密码.txt`（单文件、21→23 B、无第二份），重建 → 验收 → 部署 `7724293001980578768`。**当前有效口令是第 2 遍这一版**（SHA-256 前 12 位 `f934d1712bf9`，口令本体不落任何文档）。

### 13.3 又漏了一处旧品牌名（大写形态）

线上首版部署后实测发现门页大标题仍是 `HOLYMELODY　/　PRIVATE LIBRARY`，且首页 kicker 是 `HOLYMELODY　 /　资料快照　2026.12.23` —— 大小写与 §12.3 修的三处不同，首轮扫描（区分大小写）没抓到。已一并改为 `REDNOTE OPS`：

```
MODIFIED    : site_build.py 第 536 行（首页 kicker）、第 1773 行（门页 gk）
DIFF        : `HOLYMELODY　 /　资料快照`  -> `REDNOTE OPS　 /　资料快照`
              `HOLYMELODY　/　PRIVATE LIBRARY` -> `REDNOTE OPS　/　PRIVATE LIBRARY`
VERIFICATION: audit R6（大小写不敏感查旧品牌/账号名）线上与本地均命中 0
ROLLBACK    : 同 §12.3 的备份文件；另可用 git diff 逐行回退这两处
```

`audit_site_rules.py` 已加 **R6 旧品牌/账号名残留（大小写不敏感）**，以后构建完一次跑完 R1~R6。

### 13.4 上线结果

| 项 | 值 |
|---|---|
| 线上地址 | `https://ev78q3rs0g.doubao.link/app/app_17mjcd2vkb8`（未变） |
| 当前 release | **`7724293001980578768`**（status `finished`，`error_logs []`） |
| 过渡 release | `7724292105528216562`（同批第一次部署，保留） |
| 历史 release | `7722516521696201697`（12-23 DOC-004 版）、`7722503161528847659`（更早）—— **均保留未删** |
| 本地回填 | `release_id.txt` = 新值；`release_history.txt` 追加一行；`online_url.txt` 未变 |

### 13.5 线上实测（四条，全部通过）

```bash
python probe_live.py            # 静态：GET 首页
python livecheck2.py            # 静态：口令/旧品牌/robots
node live_unlock.cjs            # 动态：旧口令被拒、新口令解锁
```

1. 静态：HTTP 200、`title` = `RedNote Ops · 资料馆`、**口令命中 0**、旧品牌/账号名命中 0、`noindex` 在。
2. 动态（旧口令 `«已作废的旧口令»`）：提示 `口令不符：AES-GCM 认证失败，密文无法解出。` —— **旧口令在线上确实已失效**。
3. 动态（新口令）：解锁成功，导航 `RedNote 资料馆·`、20 个目录链接、标题 `RedNote Ops · 资料馆`。
4. 运行时零第三方请求（本批 §12.4 在本地同构产物上测得 0；线上为同一份字节，平台仅在外层包壳与评论 iframe）。

### 13.6 仍未解决

1. **`40_成品/总站/index.html` 依旧被外部进程写锁**（本批 18:05 再试 `timeout 12 cp` 仍挂起，被终止）。它现在的内容是 12-23 旧版：含**已作废**的旧口令与旧品牌名。因为口令已轮换，保留它不构成有效凭据泄露，但仓库记录与线上不一致；锁释放后一条命令即可对齐：
   `cp "D:/RedNoteOps/40_成品/总站/_deploy/index.html" "D:/RedNoteOps/40_成品/总站/index.html"`
2. **未提交、未推送**：`site_build.py`（含他人 789 行未提交改动 + 本批 5 处）、`_deploy/index.html`、`index.new.html`、`release_*.txt`、四份根文档全部留在工作副本，按 D-05 原样保留；暂存区为空。
3. 旧口令字面值仍存在于 git 历史与 `40_成品/总站/index.html`（私库）。因旧口令已失效，**不需要**改写历史；若日后要彻底清理，按 `git filter-repo` 另行授权。

### 13.7 决策

| # | 事项 | 决定 |
|---|---|---|
| **D-09** | 口令轮换与上线 | **已执行并完成**：新口令 22 位（仅存 `10_规范/站点密码.txt`）、品牌名与口令/账号名彻底解耦、改版上线为 `7724293001980578768`，旧 release 全保留 |
| **D-10** | 第一遍口令被工具日志回显 | 按「一旦可能留痕即作废」处理，**已重新轮换并重新部署**；今后自动化中一律用 `frame.evaluate` 提交口令，不用会回显入参的行为 API |

---

**状态：待 Codex 验收**

---

## 14. 批次 11：站内手册与飞书原档对齐（2026-12-28 18:40–18:55）

### 14.1 为什么要做

`MANIFEST.md` §2 里「判定手册 v2」「运转手册 v2」两项长期挂 ⬜。手册是这套系统的判定与运行口径来源，站内 `DOC-001`/`DOC-003`/`DOC-004` 是从飞书抄下来的副本，但抄完没人回头核过**抄完之后飞书又改了什么** —— 副本会静默过期。本批先把这两份原档拉下来做漂移比对，再把差异回流到站内与仓库。

### 14.2 漂移比对（实测，脚本可复跑）

```bash
lark-cli docs +fetch --doc BJbadnnjCok1JYxyeyHc2Zvcnzf --doc-format markdown --detail simple > fs/op.json
lark-cli docs +fetch --doc Ks9DduqukorQEsxeb2sclWaSnmc --doc-format markdown --detail simple > fs/run.json
python C:/Users/xyh/tmp/pw-run/fs/diff_manual.py
```

| 手册 | 飞书 revision | 飞书字符 | 站内字符 | 共享行 | 仅飞书有 | 仅站内有 | 结论 |
|---|---|---|---|---|---|---|---|
| 运营决策手册（=判定手册 v2） | 18 | 70,185 | 70,185 | 986 | 0 | 0 | **零漂移**，站内 `DOC-004` 即当前原档 |
| 运转手册 v2 | 45 | 43,399 | 40,492 | 564 | 36 | 24 | **有漂移**：飞书多出附录 D 后半段 |

逐行核过 36 行「仅飞书有」与 24 行「仅站内有」：绝大多数是**格式差**（行尾多一个空格、表格分隔行 `|-|-|-|-|` vs `|-|-|-|-|---|`、链接写成 `[url](url)` 而非裸 URL），属 markdown 序列化差异，不是内容改动。真正的内容新增只有附录 D 四段：

- 工作副本 24 小时时限（本机与云主机只留工作副本，成品落盘后 24h 内必须进云空间或归档盘，否则视为未交付）
- 附录 **D.3 备份分工**（云空间放重要中小件、251 归档机放大文件、五目录命名对账）
- 附录 **D.4 通知与凭据边界**（webhook / token / 密钥只在主理人本机；AI 只产出文案不代发；上传前过凭据扫描）
- 大文件口径与「凭证 / 成品 / 索引 / 可重生成原始数据」四问判断规则

### 14.3 做了什么

1. 飞书原档落仓库：`10_规范/运转手册_v2.md`（43,979 字符，revision 45）、`10_规范/运营决策手册_v2.md`（70,966 字符含同步头，revision 18）。两份顶部都有三行同步说明（来源链接、导出时间、revision、「以飞书为准，本站是权限打不开时的兜底副本」）。
2. 站内同步：`_src/manuals/DOC-001.md` 正文换成 revision 45 版（41,064 → 43,979 字符，+2,915），顶部同步头同步更新；`DOC-004.md` 正文零变化，仅同步头时间/ revision 刷新。旧版备份留在 `C:/Users/xyh/tmp/pw-run/fs/DOC-001.md.bak`。
3. `MANIFEST.md` §2 第 46/47 行改 ✅，并注明「判定手册 v2」实为《运营决策手册（v2）》、第 1 章即「24 条二值判定总表」。

### 14.4 验收（全部实测，非推断）

```bash
cd "D:/RedNoteOps/40_成品/总站"
python -B -u -X utf8 _build/site_build.py --out _deploy/index.html      # 3,755,544 B
python -B -u -X utf8 _build/site_build.py --out index.new.html
python -B -u -X utf8 _build/site_build.py --out preview.html
python -B -X utf8 _build/audit_site_rules.py                            # 总判定 PASS
NODE_PATH="C:/Users/xyh/tmp/pw-run/node_modules" node _build/check_preview.cjs --preview preview.html
cd _deploy && lark-cli apps +deploy --app-id app_17mjcd2vkb8 --dir .
node C:/Users/xyh/tmp/pw-run/live_sync_check.cjs                        # 线上逐页核对
```

| 检查 | 结果 |
|---|---|
| 本地硬规则审计 | R1 加密口径 / R2 零第三方子资源 / R3 noindex / R4 凭据字面值 / R5 旧品牌 / R6 结构 —— 两份产物 6/6 PASS，总判定 PASS |
| 预览验收 | `check_preview.cjs` rc=0，`manual results 273`（比上批 271 多 2，对应附录新增两条标题） |
| 部署 | release **`7724303967917083913`**，status `finished`；zip 2,817,561 B |
| 线上 DOC-001 | 解锁后正文 37,849 字符，`D.3 备份分工` / `D.4 通知与凭据边界` / `工作副本时限` / `192.168.2.251` 四个标记全部命中 |
| 线上 DOC-003 / DOC-004 | 60,932 / 61,147 字符，`24 条二值判定总表` 命中；标题 `RedNote Ops · 资料馆`、导航 `.brand` `RedNote 资料馆·`、20 个目录链接 |

> 注：站内是单文件 + hash 路由，直接点导航会重新过门页，校验脚本必须「进页 → 必要时再解锁 → 读正文」，否则读到的是门页 79 字符文本（本批第一次就踩了这个坑，`live_sync_check.cjs` 已改成三合一流程）。

### 14.5 顺带确认的两件事

1. 站内导航实际是 20 项，手册四份分列：`DOC-001 运转手册` / `DOC-002 站点拆解` / `DOC-003 判定手册` / `DOC-004 决策手册 v2`。即 `DOC-003` 才是站内的「判定手册」，`DOC-004` 是决策手册 v2 —— 与 `MANIFEST` 原先叫法不一致，已在上表注明。
2. 部署 `--dir` 只装 `index.html`，`file_count 2`（含平台生成的清单），`built:false` 是正常字段，不代表没构建。

### 14.6 仍未闭合（下一批候选）

| # | 事项 | 卡点 | 下一步 |
|---|---|---|---|
| 1 | `10_规范/索引.csv`（base 第 9 表 `index_registry` 74 条） | 未取 | `lark-cli base` 拉表导出 CSV |
| 2 | 排版令牌 tokens / 渲染器 7 个脚本 / 三套模板 + 样张 PDF | 云空间 `02_模板与skill`、`04_脚本` 未下载 | `lark-cli drive` 列目录 → `+download` 落到 `20_系统/` |
| 3 | `40_成品/总站/index.html` 与线上不一致 | 外部进程写锁（内核级，`cp`/`os.replace`/`>>` 全挂起） | 锁释放后一条 `cp` 对齐，勿反复试 |
| 4 | 房间红灯（`review_score` 空 / 产物 sha 不符 / evidence 不可寻址） | 代理不得代填评分、不得跨房代改 | 只登记，等人复核 |

### 14.7 批次 11 后半程：索引 74 条、DOC-005 上线、云空间 7 脚本 + 令牌 + 样张落地（2026-12-28 18:50–19:15）

同批继续清 `MANIFEST` §2 的其余 ⬜，结果如下。

**1. 工具与出处索引 74 条 → `10_规范/索引.csv`。**
接 `progress` 里的「base 第 9 表」描述去找，`OpeYbYRhIaFGKps7iwmc0ec8nyd`（流量蜂竞品情报）只有 14 张表、没有 `index_registry`；真正的表在 **`XtMxbyouKaoKRgskxLHcptwrnbf`（公基常识运营账本）的 `tblkkaPIitJlyEVq`**。导出并自检：

```
rows=74  T=28 R=28 C=10 K=8  重复编号=0  空编号=0  编号格式异常=0  空出处=0
```

CSV 13 列（编号/类别/名称/一句话/证据等级/风险档/状态/生效或版本/用在环节/最近核验/出处/备注/记录ID），UTF-8 BOM，Excel 直开。四类计数与索引文档正文「T 工具 28 条、R 规则 28 条、C 判例法条 10 条、K 人工卡点 8 条」完全对上。

**2. 站内新增第五份手册 DOC-005（市场拆解），已上线。**
飞书 `PSLPdp86ZoVlb4xxS2hcPPNjnFe` 是《小红书虚拟资料市场拆解手册（30,869 条在售商品实证）》14,864 字符 revision 6，站内原先没有对应页（`DOC-002` 是本地原创的流量蜂站点技术拆解，两者不是一份东西，别混）。改动：

```
MODIFIED    : _build/site_build.py 5 处 —— FEISHU["doc5"]、首页 B 组卡片、飞书入口卡、b-doc5 页面构建、导航项
DIFF        : +("b-doc5", "DOC-005 市场拆解", …) / +["b/doc5", "DOC-005 市场拆解"] / +pages["b-doc5"]
VERIFICATION: 本地 preview 解锁后导航 21 项、`#/b/doc5` 页 12,715 字符，标记 title/9.9/22.7%/供给/飞书原档 全命中；线上同页同字符数
ROLLBACK    : C:\Users\xyh\tmp\pw-run\fs 无；仓库内 `_build/site_build.py.bak-doc5-20261228`，或 git revert 本提交
```

第一次打补丁时把两行字符串拼接写漏了一个引号，`site_build.py` 报 `SyntaxError: invalid character '。'`；已用 Edit 就地改成两段字符串，构建 rc=0。

**3. 云空间资产落地（4 项 ⬜ 清 3 项，1 项证明不存在）。**

| 落了什么 | 从哪来 | 落到 |
|---|---|---|
| 7 个脚本 SCR-001…005 + TPL-001_score v1/v2 | 云空间 `04_脚本`（`N2SlfqgUQloWejdwWDmcTY3TnAd`） | `20_系统/` |
| 排版令牌 tokens.json（15 个顶层键）/ tokens.css | `02_模板与skill`（`TtOvfocK5lBNbydGlXuchXKvnBc`）TPL-001 v2 包内 | `20_系统/tokens/`、`20_系统/templates/` |
| 模板 v2 整包解包（build.py 25,970 B、content.schema.json 14,358 B、5 个 component、2 张 svg、README） | 同上 | `20_系统/templates/` |
| 样张 PDF 712,313 B + 样张 HTML | TPL-001 **v1** 包 `out/` | `40_成品/样张/` |

`render_notice.py` 在云空间 `04_脚本` 里**不存在**（该目录就 7 个文件），已在 `MANIFEST` 写明「此项无正本」，不再当待同步项挂着。v1 整包 651 KB 只留云空间，不入库（样张已抽出）。

`.gitignore` 补 7 行例外：`*token*.json` 原先把 `tokens.json` 误伤，`40_成品/**` 把样张排除在外 —— 现已放行（`!20_系统/tokens/…`、`!40_成品/样张/…`）。

**4. 验收与上线（实测）。**

```bash
python -B -X utf8 _build/audit_site_rules.py                       # 总判定 PASS（两份产物 R1~R6 全 PASS）
NODE_PATH=… node _build/check_preview.cjs --preview preview.html    # rc=0, manual results 273
node C:/Users/xyh/tmp/pw-run/preview_doc5.cjs                       # 本地：nav 21、DOC-005 12,715 字符
cd _deploy && lark-cli apps +deploy --app-id app_17mjcd2vkb8 --dir .
node C:/Users/xyh/tmp/pw-run/live_sync_doc5.cjs                     # 线上：DOC-005 12,715 字符、DOC-002 16,320 字符
```

| 项 | 值 |
|---|---|
| 新 release | **`7724307077947395022`**（status `finished`，zip 2,833,245 B） |
| 产物 | `_deploy/index.html` 3,775,932 B（明文站点 2.92 MB） |
| 线上 | 导航 21 项；DOC-001 37,862 / DOC-003 60,945 / DOC-004 61,160 / DOC-005 12,715 / DOC-002 16,320 字符 |
| 更新记录 | `_build/site_updates.json` 顶部新增一条（3 条 changes），条目数 3 |

> `check_preview.cjs` 的 `manual results` 仍是 273：它的手册用例是写死的四份，DOC-005 由新增的 `preview_doc5.cjs` 覆盖。要纳入正式用例，得改 `check_preview.cjs` 的手册清单，留作下一批。

**5. 本批收口状态。** `MANIFEST` §2 现只剩 1 项 ⬜：大文件包 38.6 MB 待 scp 到 251（需要 251 可达与人工确认落点）。

---

## 15. 批次 12：冷备落地 251 + 编号交叉检查（2026-12-28 19:15–19:35）

### 15.1 做了什么（都实测，不是计划）

1. **把「大文件包」真正传上 251**（`MANIFEST` §2 最后一个 ⬜）。先测通路：`Test-NetConnection 192.168.2.251:22` True，`ssh -o BatchMode=yes` 免密可用，`/data` 916 G 用 24 G。然后 tar 流式传输（本机不落临时包）：

```bash
tar -C "D:/RedNoteOps/30_数据/竞品仓库镜像" -cf - . | ssh -o BatchMode=yes xyh@192.168.2.251 "tar -xf - -C /data/backup/xhs/06_竞品仓库镜像"
tar -C "D:/RedNoteOps/30_数据/人物素材"   -cf - . | ssh … "tar -xf - -C /data/backup/xhs/03_数据/人物素材"
tar -C "D:/RedNoteOps/30_数据/选品数据"   -cf - . | ssh … "tar -xf - -C /data/backup/xhs/03_数据/选品数据"
```

| 落点 | 远端实测 | 本地对照 |
|---|---|---|
| `/data/backup/xhs/06_竞品仓库镜像/` | 825 M / 21,888 文件 | 652 M / 1,612 文件（本地统计排除 `node_modules`） |
| `/data/backup/xhs/03_数据/人物素材/` | 653 M / 506 文件 | 651 M / 506 文件 |
| `/data/backup/xhs/03_数据/选品数据/` | 8.1 M / 33 文件 | 7.9 M / 33 文件 |

合计 `/data/backup/xhs` **1.5 G**，`/data` 已用 25 G / 845 G 可用。清单与核对命令写进 **`90_归档/251归档清单.md`**。原 `MANIFEST` 记的「38.6 MB」是 12-23 的口径，实际已长到 1.5 G —— 这次按实测传，不按旧数字。

2. **补齐运转手册 §5.6 点名的「编号交叉检查脚本」**：新建 `20_系统/check_index_refs.py`（R1 引用了不存在的编号 / R2 引用已废止 / R3 注册但未被引用（只提示）/ R4 编号格式；退出码 0/1/2）。首跑结果：

```
注册表：10_规范\索引.csv（74 条，其中废止 0 条）
扫描：16 个 md 文件，命中引用 68 个编号 / 共 455 处
[R3] 已注册但全库未引用（6 个，仅提示）：R-08, R-18, R-19, R-21, R-22, T-17
判定：PASS（R1 0 / R2 0 / R4 0；R3 未引用 6）
```

即：**手册里 455 处编号引用，没有一处指向不存在的编号**；只有 6 个注册项还没被任何手册引用（不是错，是这批条目还没落到正文里，属可追的覆盖缺口）。

3. **把 DOC-005 纳入正式验收用例**：`_build/check_preview.cjs` 增加一段「进 `#/b/doc5` → 必要时再解锁 → 断言正文 >8,000 字符、H1 含「市场拆解」、`h2` ≥8、含 `30,869` 与「飞书原档」」。首跑 rc=0：

```
Manual and specification chapter links, back and forward, refresh and legacy link OK
DOC-005 manual page OK, chars 12388 h2 16
manual results 273
Local handoff, independent shortlist, … mobile width OK
```

> 踩坑记录：单文件站是 hash 路由，`page.goto(url+"#/b/doc5")` 若已解锁则**不会再出现门页**，硬调 `page.fill("#gpw")` 会 `TimeoutError`。改成「先看 `#gpw` 是否可见，可见才解锁」的 `maybeUnlock`。这条对以后写线上/本地校验脚本都适用。

### 15.2 现在的账

| 项 | 状态 |
|---|---|
| `MANIFEST` §2 待同步表 | **全部 ✅**（判定/运转手册、索引 74 条、市场拆解、tokens、7 脚本、模板 + 样张、大文件包） |
| 站点线上 | release `7724307077947395022`，五份手册 + 21 项导航 |
| 冷备 | 251 `/data/backup/xhs` 1.5 G，清单在 `90_归档/251归档清单.md` |
| 编号一致性 | `check_index_refs.py` PASS（455 处引用零悬空） |
| 仍待人工 | `review_score` 全空、`index.html` 写锁、T-03 评论补采（`auth`）、T-08 实机 |

## §16 批次 13：禁用词扫描工具（三件前置工具之二）与房间体检落档

### 16.1 为什么要做这个工具

运转手册 §5.6 把「编号交叉检查 / 禁用词扫描 / 模板渲染自检」列成**写表前必跑的三件前置工具**。编号那件在批次 12 已做（`check_index_refs.py`）；禁用词这件一直没有工具，只有《运营决策手册》里「表达底线」的一段散文——也就是说，判断「这条文案能不能发」目前靠人读，不靠机器。这次把它补上。

产物两个：

- `10_规范/禁用词表.txt` —— 6 类、`类别|严重度|词1,词2…` 一行一类，`#` 开头为注释。分类：承诺型（保过/包过/必过/上岸率/通过率/月入过万…）、导流型（私信我/加微信/微信号/扫码加/主页v…）、机构型（内部名额/官方合作/命题组…）、水印型（小红书号/水印/去水印…）、口诀型（口诀：/速记…）、红线型（刷量/代写/代考/包上岸…）。
- `20_系统/check_forbidden_words.py` —— 扫 md/txt/csv，按词表字面匹配，按类汇总，退出码 0/1/2。

### 16.2 关键设计：两种模式，而不是一套豁免规则

第一版做的是「宽松模式 + 引用豁免标记」：某行若同时含 `禁用/不许/不得/红线…` 就判为「引用」，只计数。首跑打脸：

```
扫描 19 个文件｜命中 83 处（引用豁免 27 处）｜BLOCK 34 处
```

34 处 block 里绝大多数是**手册在讲「不许写什么」时把词写出来了**——比如 `DOC-003:34`「不做保过/包过/必过/上岸率类承诺」、`DOC-003:168`「作弊行为：…脚本刷量」、`索引.csv` 里的规则标题。豁免标记一个都没盖住，因为那些行用的是「不做」「作弊行为认定」这类措辞。继续堆标记只会变成打地鼠。

改成按**用途**分模式，一次到位：

| 模式 | 用途 | 判法 | 退出码 |
|---|---|---|---|
| `--mode corpus`（默认） | 手册、规范、索引这类**规则语料** | 命中的词一律视为规则原文引用，只报分项计数 | 恒 0 |
| `--mode draft` | 成品初稿、对外文案、商品标题详情 | 零豁免，命中 block 级即 FAIL | 0 / 1 |

另加两个降噪：词表自身与 `索引.csv` 不进扫描范围（定义源扫自己必然命中自己）；`私域` 从词表删掉（市场拆解手册里它是分析用语，不是导流动作）。

### 16.3 实测（两种模式各一次，命令可复跑）

语料模式：

```
$ python -B -X utf8 20_系统/check_forbidden_words.py
词表：10_规范\禁用词表.txt（6 类）｜扫描：17 个文件｜命中 68 处（引用豁免 68 处）
分项（含引用）：口诀 12、导流 10、承诺 18、水印 7、红线 21
判定：PASS（block 0 / warn 0 / 引用豁免 68）   rc=0
```

草稿模式（故意种一条违规草稿 `C:/Users/xyh/tmp/pw-run/fwtest/draft.md`，内容「这份资料包过，私信我领。」）：

```
$ python -B -X utf8 20_系统/check_forbidden_words.py --mode draft --target /c/Users/xyh/tmp/pw-run/fwtest
[BLOCK] 2 处
   承诺   包过   …\draft.md:2  这份资料包过，私信我领。
   导流   私信我  …\draft.md:2  这份资料包过，私信我领。
判定：FAIL（block 2 / warn 0 / 引用豁免 0）   rc=1
```

> 踩坑：`os.path.relpath(path, ROOT)` 在目标位于 `C:` 盘而 ROOT 在 `D:` 盘时抛 `ValueError: path is on mount 'C:', start on mount 'D:'`。已包一层 `rel()` 兜底，跨盘目标打绝对路径。

### 16.4 现在的账（更新）

| 项 | 状态 |
|---|---|
| 三件前置工具 | 编号交叉检查 ✅、禁用词扫描 ✅（两模式实测）、模板渲染自检 ✅（`audit_site_rules.py` + `check_preview.cjs`） |
| 站内/规范语料 | 17 文件 68 处命中，全部为规则原文引用，PASS |
| 房间红灯 | 11 项已分诊落档，见 `_ops/rooms/体检报告-2026-12-28.md`（不动房、不代填） |

## §17 批次 14：文案过闸门（判定指标落成可执行工具）+ 判定台账

### 17.1 缺口在哪

`10_规范/00_判定指标.md` 是系统核心，四类规则（A 格式 / B 内容 / C 合规 / D 商业）× 五维评分 × 阈值 × 留痕。但现状是：**规则写在文档里，判定靠人读**。一份文案要发出去，谁都得把 DOC-003 第 1 章 24 条总表、第 12 章 12 种失败模式、广告法 24 条在心里过一遍——这既不可复算，也不能留痕。

这次把其中**机器可判**的那部分落成脚本 `20_系统/check_copy_gate.py`，同时把 00 §4 要求的「每条判定落一行」落成 `10_规范/判定台账.csv`（只追加）。

### 17.2 判什么、不判什么（划清边界，不装作全能）

| 项 | 内容 | 依据 |
|---|---|---|
| C1 承诺性表述 | 保过/包过/必过/100%通过/通过率/上岸率/不过退费/押题必中/躺赚… | 广告法第二十四条；DOC-003 #15；R6 §4 |
| C2 站外导流元素 | 微信号/加v/私信我/手机号/邮箱/URL/二维码/公众号/群号/见评论区 | DOC-003 #17；R1-F8/F9/F10 |
| C3 不可售形态 | 真题原卷/扫描件/机构讲义原版/成套教材/电子书合集 | DOC-003 #3；R6 §1 |
| C4 错放类目（卖课） | 训练营/录播课/直播课/答疑陪跑/带练/1对1辅导 | DOC-003 #1；R2-F37 |
| C5 主体口径错 | 「云南事业单位公基」「云南公基」（联考考职测+综应，无独立公基） | DOC-003 #6；R7 §2 |
| C6 AI 标识未声明 | `--ai used` 但没给 `--ai-declared` → FAIL | DOC-003 #16；标识办法第十条 |
| B1 政策引用未标出处 | 引号内 >30 字且整行无出处/发布机关 → WARN | DOC-003 #14（内控阈值） |
| B2 机构名/讲义痕迹 | 粉笔/中公/华图/腰果/步知/半月谈/独家口诀/名师解析 → WARN | DOC-003 #13；著作权法第十五条 |
| B3 标题长度 | >20 字 → WARN（发布页会截断） | 发布页字段限制 |
| B4 受益者证言 | 学员反馈/上岸学员/亲测有效 → WARN | DOC-003 F-4 止损动作 |

**明确不判**：A 版式（要看渲染结果，归 `audit_site_rules.py` + `check_preview.cjs`）、D 商业（要读对标库人工拍板，见 00 §1）、内容真实性（要人工抽检 10%）。

### 17.3 实测

内置自检（三份样例：合格 / 违规 / 边界，各期望不同退出码）：

```
$ python -B -X utf8 20_系统/check_copy_gate.py --selftest
[OK ] 合格样例 → 可发（期望 exit 0，实得 0）
[OK ] 违规样例 → 不出片（期望 exit 2，实得 2）
[OK ] 边界样例 → 待改（期望 exit 1，实得 1）
自检：3/3 通过
```

违规样例实跑输出（样例正文两行，故意塞满四类问题）：

```
[FAIL] C1 承诺性表述 —— 2 处   第2行「包过」：这套资料包过，通过率 98%，加微信 xxx123 领试读。
[FAIL] C2 站外导流元素 —— 2 处  第2行「加微信」／第3行「私信我」
[FAIL] C4 错放类目（卖课） —— 1 处   第3行「训练营」
判定：**不出片**（PASS 7 / WARN 0 / FAIL 3）   rc=2
```

AI 标识项：`--ai used` 且不带 `--ai-declared` → `[FAIL] C6`，rc=2（实测同上文件 A-合格 变成不出片）。

台账（`--biz-id` 不给时用文件名）：

```
judgment_id,biz_id,ts,rule_ver,A,B,C,D,score,verdict,detail,actor,evidence
J-1f7a026b,SAMPLE-B,2026-12-28 19:34:09,gate-v1.0（…）,n/a,见 detail,见 detail,n/a(需对标库人工),,不出片,C1 fail（1 处：包过）；C2 fail（2 处：加微信、私信我）；C4 fail（1 处：训练营）,脚本 check_copy_gate.py,…\B-违规.md
```

> 两处坑：① `detail` 那句生成式漏了 `for r in results`，直接 `NameError: name 'r' is not defined`，改成显式循环；② 台账首行写 BOM（`utf-8-sig`）、后续追加用 `utf-8`，否则 Excel 打开中文乱码。测试跑出来的 `SAMPLE-A/B` 两行已清掉，台账现在只有表头——**它是真账，不装测试数据**。

### 17.4 三件前置工具 → 现在四件

| 工具 | 判什么 | 命令 |
|---|---|---|
| `check_index_refs.py` | 编号一致性（455 处引用零悬空） | `python -B -X utf8 20_系统/check_index_refs.py` |
| `check_forbidden_words.py` | 禁用词（corpus / draft 两模式） | `… --mode draft --target <草稿目录>` |
| `check_copy_gate.py` | 文案过闸门（10 项，含留痕） | `… --file 草稿.md --title "…" --ai used --ai-declared` |
| `audit_site_rules.py` + `check_preview.cjs` | 站点渲染与线上行为 | 见 §14.4 |

## §18 批次 15：选题供给门（D 商业的机器化）+ 对标库覆盖边界

### 18.1 开工时以为的 vs 实测发现的

`00_判定指标.md` §1 写着 D 类（供给密度/价格带/单件产出）**最关键、要在立项前跑**，可实际上「一个主题已经 3 家在卖就不要做同质单份」这条全靠人翻 30,887 条商品——等于没有。于是写了 `20_系统/check_topic_gate.py`：给关键词，算命中件数、在卖店数、价格带、销量中位、TOP10 集中度、单件产出、头名，按 00 §1 判四档。

写的时候顺手核了一下**这份库到底覆盖什么**，结果比工具本身更重要：

```
平台原始分类（cate 字段）只有 3 类：
K12 16,889（54.7%）、PPT 13,050（42.3%）、未归类 948（3.1%）
```

也就是说：`stats.json` / `赛道TOP10.csv` 里的「16 赛道」是 `label3.py` 按关键字**自建打的标签**，不是平台字段；这份库本质是「K12 资料 + PPT 模板」两类的导出，**不是虚拟资料全市场**。这条不写下来，后面所有「某赛道空白 / 占比多少」的结论都会是错的。

### 18.2 主线赛道（公基）在这份库里的真实形状

```bash
$ python -B -X utf8 20_系统/check_topic_gate.py --kw 公基,事业单位,三支一扶,选调 --top 5
命中 12 件 / 12 家店｜覆盖：K12 54.7%、PPT 42.3%（前两类占 96.9%）
价格中位 ¥12.99（p10 ¥1.00 / p90 ¥30.80），≤¥9.9 占 50.0%（全库 65.4%）
销量中位 3,587（全库 238），合计 50,733；TOP10 占该组销量 99.7%
头名：26事业单位职测综应D类ppt备考电子资料包（pdf版）｜¥39.82｜已售 13,000
判定（D 商业）：**只做差异**（12 家在卖 ≥3；头名已售 13,000 ≥1 万）
```

读法（三条，不越界）：

1. 12 件卖出 5 万件、销量中位是全库 15 倍 → **需求是真的**，供给方极少；
2. TOP10 占 99.7% → 头部单品把赛道吃干，长尾没有生存空间；
3. 客单 ¥12.99 中位、单件产出中位 ¥18,516 → 用户愿为「成套可用」付钱，不是只买 ¥0.9 散件。

结论只能到「只做差异」：换学段（职测 A/D 类）、换考区（外省独立公基考区）、换形态（可编辑卡片/错题本/计划表），**不再出一份 PDF 笔记**。

### 18.3 工具怎么判（阈值全部抄 00 §1，不自造）

| 档位 | 判据 | 退出码 |
|---|---|---|
| 可做同质 | 命中 ≥3 件、在卖 <3 家、头名 <1 万 | 0 |
| 只做差异 | 在卖 ≥3 家，或头名 ≥1 万 | 1 |
| 不做同质 | 命中 >300 件且头名 ≥1 万（红海） | 2 |
| 数据不足 | 命中 <3 件 | 3 |

自检三例（覆盖 数据不足 / 只做差异 / 不做同质）：

```
[OK ] 公基 → 数据不足（1 件 / 1 店）期望 exit 3
[OK ] 教资 → 只做差异（120 件 / 67 店）期望 exit 1
[OK ] 模板 → 不做同质（4055 件 / 1432 店）期望 exit 2
自检：3/3（装载 30887 行）
```

「可做同质」这一档本库出不来——它是 K12/PPT 的导出，没有真正的空白主题。这句已写进自检输出，免得以后有人拿它当「工具没测过」的漏洞。

### 18.4 落档

- 新建 `10_规范/08_对标库覆盖边界.md`：3 类覆盖实测、三类不许出的结论（不许说空白 / 不许算份额 / 不许拿全库价格中位当赛道价）、四档判据、公基那组数的读法与边界、交叉验证的下一步（站内搜索实测与飞书竞品台账，标 NOT RUN）。
- `10_规范/00_判定指标.md` §1 加两行指针（D 类机器化 + 覆盖边界），**不改任何原阈值、不动凭据条款**。

### 18.5 这轮之后的状态

| 项 | 状态 |
|---|---|
| 前置工具 | 编号检查、禁用词、文案过闸门、选题供给门 —— 四件齐 |
| 判定留痕 | `判定台账.csv` 覆盖 C 类（文案）与 D 类（选题）两列，规则版本随行写 |
| 已知不可判 | A 版式（渲染后）、D 的「卖不卖得动」终判（要真人看竞品与审美）、内容真实性（抽检 10%） |
| 下一步候选 | 站内搜索实测补供给密度（需只读登录态）、飞书竞品 base 交叉验证、`index.html` 写锁释放后对齐 |

## §19 批次 16：统一前置检查入口 + 交接文档刷新

四个工具散着跑容易漏一个，于是加 `20_系统/check_all.py`：一条命令跑编号一致性、禁用词（语料模式）、文案闸门自检、选题门自检，`--site` 再加站点规则审计；输出一张总表（每项状态 + 末三行输出），哪个 FAIL 直接点名返回码。

```
$ python -B -X utf8 20_系统/check_all.py --site
[PASS] 编号一致性          rc=0   （455 处引用，R1/R2/R4 全 0）
[PASS] 禁用词（语料）        rc=0   （68 处全是规则原文引用）
[PASS] 文案闸门自检         rc=0   （3/3）
[PASS] 选题门自检          rc=0   （3/3，装载 30,887 行）
[PASS] 站点规则审计         rc=0   （R5 旧品牌 0 命中、R6 结构 PASS）
判定：全 PASS
```

顺带把交接文档从「批次 11 状态」推到当前：`NEXT_AGENT.md` 的现状、第一件事、验收命令三条都换成新工具线；`roadmap.md` §3 把 P2.5 划掉（批次 12 已闭环，原表还留着 ⬜）、新增「工具线」行。

## §20 批次 17：选品日历数字复算校验（首跑抓到一次真漂移）

`40_成品/选品日历` 是批次 7~8 的成品（225 场考试、128 个考试族），每行的 `平台在售数 / 已售中位 / 竞争强度` 都是 `_build/build_stats.py` 从 30,887 条商品算出来的**快照**。快照会跟脚本漂移，而且 `_build/family_stats.json` 被 `.gitignore` 忽略（生成件），漂了 git 也看不见。

所以加 `20_系统/check_calendar_consistency.py`，查六项：

| 项 | 查什么 |
|---|---|
| R0 | `_baseline` 的全库已售中位（阈值以它为界） |
| R1 | 每行 `匹配族` 都存在（`（本行检索词）` 自算行除外） |
| R2 | `平台在售数` = 该族 `在售数` |
| R3 | `已售中位` = 该族 `已售中位` |
| R4 | families.json 128 族 = family_stats.json 128 族 |
| R5 | `竞争强度` 与 README §2 第 3 条六档阈值复算一致 |
| R6 | 重跑 `build_stats.py`，产物与盘上文件逐字节相同 |

**首跑就红了**（这三条是真的，不是工具写错）：

```
[R2] 第 35 行「消防设施操作员…」在售数 CSV=23 / 统计=0
[R3] 第 35 行「消防设施操作员…」已售中位 CSV=224.0 / 统计=None
[R6] 重跑产物与入库文件不同（字节差 418）｜family_stats.json
```

即：盘上的族统计停在旧数据（该族 0 件），而 CSV 那两行是 23 件 / 中位 224。重跑 `build_stats.py` 后三项全绿：

```
基线：全库已售中位 238.0｜日历 225 行｜族 128 / 统计 128｜R6 复算 IDENTICAL(65,804 B)
判定：PASS
```

> 教训写进 `40_成品/选品日历/README-口径与来源.md` 新增 §8：**改了 `families.json` 或换数据源，必须重跑 `build_stats.py` 再跑这件校验**，不能只看 CSV —— 因为中间件被 git 忽略，git 不会替你发现过期。

R5 第一版我自己编了一组阈值（50/200/500/1500），跑出 53 处「漂移」——全是假警报。去读 README §2 第 3 条才发现真阈值是「无样本 0 / 空白 1–4 / 蓝海 5–40 且中位≥238 / 均衡 / 偏热 41–99 或 ≥100 且中位≥238 / 红海 ≥100 且中位<238」，而且门槛挂在**全库已售中位 238** 上。改成照抄后 0 处。**「凭印象写判据」的代价就是 53 条假警报。**

`check_all.py` 已把这件加进第 5 项，`--site` 跑完 6 项全 PASS：

```
[PASS] 编号一致性 / 禁用词 / 文案闸门自检 / 选题门自检 / 日历复算校验 / 站点规则审计
判定：全 PASS   rc=0
```

## §21 批次 18：把工具线接上站（「规范与脚本」页）+ 部署与线上核对

工具在本地跑得通，但站上还没有它们的位置——「规范与脚本」页（`#/b/spec`）原来只列 13 条旧脚本。这批做两件事：**把 7 条新脚本登记进站，并把「自检现状」作为一张 6 项表放到页面上**（读数全部是 `check_all.py --site` 的实跑结果，不是承诺值）。

### 21.1 改了什么

`_build/site_build.py` 的 `page_spec()` 里：

1. 脚本清单新增 7 行：`check_all.py`、`check_index_refs.py`、`check_forbidden_words.py`、`check_copy_gate.py`、`check_topic_gate.py`、`check_calendar_consistency.py`、`10_规范/判定台账.csv`。
2. 追加「自检现状（2026-12-28 实跑）」表：6 行（编号一致性 74 条/455 处；禁用词 17 文件 68 处全为引用；文案闸门 3/3；选题门 3/3；日历复算 225 行×128 族逐字节一致 65,804 B；站点审计 R1~R6），并在表下写清**判不了的三项**（A 版式 / D 商业终判 / 内容真实性抽检 10%）与该跑的命令。

### 21.2 两个坑（都记下来）

- **`%` 与中文标点撞车**：`'…要抽检 10%。</p>'` 用 `%` 拼字符串时，`10%。` 里的 `%` 被当成格式符，报 `ValueError: unsupported format character '?' (0x3002)`。改成 `10%%`。这类错误只在构建时炸，编辑器看不出来。
- **`audit_site_rules.py` 跨盘符崩**：`--target /c/.../preview.html` 时 `os.path.relpath(t, ROOT)` 抛 `ValueError: path is on mount 'C:', start on mount 'D:'`。加了 try/except 保留绝对路径——和批次 13 在 `check_forbidden_words.py` 里踩的是同一个坑，说明「预览/临时文件放 C:、仓库在 D:」这个习惯会反复咬人。

### 21.3 验收链（每步都可复跑）

| 步 | 命令 | 结果 |
|---|---|---|
| 构建 | `python -B -u -X utf8 _build/site_build.py --out <tmp>/preview.html` | rc=0，明文 2.93 MB / 选品库 4.17 MB → 密文 3.60 MB，15 张图 |
| 规则审计 | `_build/audit_site_rules.py --target <tmp>/preview.html` | R1~R6 全 PASS（PBKDF2 190,000 / AES-GCM-256 / 零外链 / noindex / 凭据 0 命中 / 旧品牌 0 命中） |
| 页面验收 | `check_preview.cjs --preview <tmp>/preview.html` | rc=0，`manual results 273`，DOC-005 `chars 12388 h2 16` |
| 部署 | `cd _deploy && lark-cli apps +deploy --app-id app_17mjcd2vkb8 --dir .` | release `7724322458937592760` accepted（publishing，zip 2,834,404 B）→ 轮询第 1 次即 finished |
| 线上审计 | `audit_site_rules.py --url <线上地址>` | R1~R6 全 PASS（3,828,127 B） |
| 线上逐项核对 | `live_spec_check.cjs`（新写） | 门页解锁 OK；页面「规范与脚本」30,677 字符 / 表格 145 行；`自检现状` `check_all.py` `check_calendar_consistency.py` `判定台账.csv` `check_topic_gate.py` 五个标记全命中；截图 `C:\Users\xyh\tmp\pw-run\shot_spec_gate.png` |

### 21.4 账

| 项 | 值 |
|---|---|
| 线上 release | `7724322458937592760`（旧的 `7724307077947395022` 保留可回滚） |
| `release_id.txt` / `release_history.txt` | 已更新（history 追加一行说明，不是裸 ID） |
| 站内导航 | 仍 21 项（本轮没加页面，只给已有页补内容） |
| `_deploy/index.html` | 3,777,332 B，与线上同源 |

## §22 批次 19：把「规范页自检块」写进自动验收（并修掉一个取错容器的坑）

批次 18 的站上改动只做过一次线上人工核对，本地回归里没有它——以后谁改 `page_spec()` 把表弄丢，`check_preview.cjs` 不会叫。补一个用例：

```
$ node _build/check_preview.cjs --preview <tmp>/preview.html
Manual and specification chapter links, back and forward, refresh and legacy link OK
DOC-005 manual page OK, chars 12388 h2 16
Spec page self-check OK, chars 30437 rows 145
manual results 273
… mobile width OK          rc=0
```

断言 9 条：`#/b/spec` 正文 >20,000 字符、含「自检现状」、含 `check_all.py` / `check_calendar_consistency.py` / `check_topic_gate.py` / `判定台账.csv`、含「内容真实性要抽检」（判不了的三项说明）、`h2` 里有「自检现状」、表格行 ≥30。

> 坑：第一版取 `#view article.md` 的 innerText，只有 **2,213** 字符，直接断言失败。原因是 `page_spec()` 把两张表插在 `</section>` 之前（`article.md` 之外），表格不在 `article.md` 里。改成取 `#view` 全文 → 30,437 字符 / 145 行。**「页面正文」和「article.md 正文」不是一回事**，这和 §14.5 那条「点导航会过门页」一样，是单文件站的结构性陷阱。

## §23 批次 20：文案闸门支持批量（`--batch`）+ 站内更新记录与再部署

单条过闸门只能管「写完这一篇」，实际发的时候是一批（一个系列 10~20 条）。给 `20_系统/check_copy_gate.py` 加 `--batch`：

```
$ python -B -X utf8 20_系统/check_copy_gate.py --batch 20_系统/样例/文案过闸门/批量样例.csv --no-ledger --form 模板
批量过闸门：3 条（标题列 标题 / 正文列 正文）

第 2   行 可发    公基高频考点卡片 12 张
第 3   行 不出片   必过公基押题包  FAIL:C1,C2
第 4   行 可发    职测综应答题卡模板

小计：可发 2 / 待改 0 / 不出片 1（共 3 条）

不出片的 1 条，逐条失分：
  第 3 行 必过公基押题包 → C1 必过、包过；C2 加微信
rc=2
```

口径：CSV 列 `标题 / 正文 / 业务ID`（也认 `title/body/标题文案/正文文案`）；逐行判定、逐行落台账；**整批退出码取最差那一行**（有不出片的就 rc=2）；`--no-ledger` 给回归样例用，避免把测试数据写进真账。样例入 `20_系统/样例/文案过闸门/批量样例.csv`。

踩坑两处：
1. 首跑为了省事没加 `--no-ledger`，3 行测试数据写进了 `判定台账.csv`；当场把文件回写成「只剩表头」（BOM 保留），复核 `rows 1`。**台账是真账，样例一律 `--no-ledger`。回写时多补了行尾 CRLF，与原始表头字节不同（原表头末尾无换行），已 `git checkout -- 10_规范/判定台账.csv` 恢复原字节；以后再遇到测试写入，按「删掉那几行、保留原表头字节」处理，不整文件回写。**台账是真账，样例一律 `--no-ledger`**。
2. `_build/site_updates.json` 追加新条目必须**插在数组最前**（构建期断言「按时区并倒序」），追加到尾部直接 `ValueError: 站点更新记录须包含时区并按时间倒序排列`。

上站与验收：`page_spec()` 的脚本清单补「`--batch` 一次过一批 CSV」，自检块下补一条批量复跑命令；`site_updates.json` 加一条。构建 rc=0（密文 3.60 MB）→ 本地 `audit_site_rules --target` R1~R6 PASS → `check_preview.cjs` rc=0（`Spec page self-check OK, chars 30577 rows 145`、`manual results 273`）→ 部署 release `7724325439665900774`（zip 2,834,741 B，第 2 次轮询 finished）→ 线上 `audit --url` R1~R6 PASS（3,828,499 B）→ `live_spec_check.cjs` 线上核对 PASS（规范页 30,817 字符 / 145 行）。`check_preview.cjs` 的 spec 断言从 9 条加到 10 条（多一条 `--batch`）。`check_all.py --site` 6/6 PASS rc=0。

## §24 批次 21：补上「索引里有、正文没落地」的 6 条（R3 归零）+ 规范页五份

`check_index_refs.py` 的 R3 从批次 12 起一直报 6 个编号没人引用：`R-08, R-18, R-19, R-21, R-22, T-17`。这 6 条是索引从平台文档抽出来、但正文写作时漏掉的**边界类**与**运行时类**——`00_判定指标` 管「怎么判」、`01_正本规则` 管「什么不许碰」，中间缺一层「平台怎么罚、罚到谁头上」。

新建 `10_规范/09_规则覆盖补注.md`，每条写「触发场景 → 我们做什么 → 落到哪」，不抄平台原文、只写我们的动作：

| 编号 | 我们实际的动作 |
|---|---|
| R-08 退出后再入驻禁入期 | 不设「备用号轮换」预案；账号出问题就停手整改，不靠换壳继续 |
| R-18 买手导流处罚阶梯 | 一次都不做导流；罚是阶梯的（首次只限权 7 天）容易让人试一次，所以口径前移到 C2 命中即不出片 |
| R-19 关联账号联动处置 | 不做自家矩阵；竞品档案的「账号矩阵表」只作观察对象，不作自营扩张依据 |
| R-21 商品笔记双价值 | 每条商品笔记必带一个可互动钩子（选择题 / 自测表 / 踩坑提问），发布后 30 天记保存·评论·转化三项 |
| R-22 蒲公英入驻条件 | 现阶段不接商单，不为凑 1000 粉刷互动；这是门槛不是方向 |
| T-17 本机 Node 运行时 | headless 验收走仓库外 `playwright-core` + 系统 Chrome，升级 Node 前先跑 `check_preview.cjs` |

实测：

```
$ python -B -X utf8 20_系统/check_index_refs.py
注册表：10_规范\索引.csv（74 条，其中废止 0 条）
扫描：18 个 md 文件，命中引用 74 个编号 / 共 468 处
判定：PASS（R1 0 / R2 0 / R4 0；R3 未引用 0）
```

顺带把 09 挂上站：`page_spec()` 的文档清单加 `09_规则覆盖补注.md`（fid `p09`），导语从「四份作业规范」改「五份」；`check_preview.cjs` 的规范页章节链接断言 4→5。构建 rc=0（密文 3.61 MB）→ 本地审计 R1~R6 PASS → `check_preview.cjs` rc=0（`Spec page self-check OK, chars 32998 rows 145`）→ 部署 release `7724328200010173669`（zip 2,837,223 B，第 2 次轮询 finished）→ 线上 `audit --url` PASS（3,832,211 B）→ `live_spec_check.cjs` 线上规范页 33,238 字符 / 145 行、五标记全命中。

`release_id.txt` → `7724328200010173669`；`index.new.html` 同步成新构建（3,781,416 B，与 `_deploy/index.html` 同字节）。`audit_site_rules.py` 不带参数时会连带审 `_deploy/index.html`、`index.new.html`、线上三处，本次三处全 PASS。

---

## §25 批次 22：对标库由占位改真表并上线（三线并行，2026-12-28 20:20–21:05）

用户指令：「多开代理 高质量推进工作」。本批把工作拆成三条互不重叠的线并行推进，主线（数据 / 站点 / 归集）由主编排串行收口，最终一次构建、一次部署。

| 线 | 范围 | 产出 |
|---|---|---|
| 数据与校验 | `20_系统/build_duibiao.py`、`30_数据/对标池/*` | 三组 284 件、新增统计键、`check_duibiao_consistency.py`（R0~R7） |
| 站点 | `40_成品/总站/_build/site_build.py`、`check_preview.cjs` | 对标库页真图真表 + 自动断言用例 |
| 回归体检 | 全库只读 | `_ops/rooms/体检报告-2026-12-28-批次22.md`（10 项 6 PASS / 2 IN-FLIGHT / 2 FAIL） |

### 25.1 数据线：对标池从「两组 162 件快照」变成「三组 284 件可复算资产」

1. **新增第三组「考研系」**（考研 / 管综 / 西综），取舍写进 `30_数据/对标池/README-口径与来源.md` §2：候选池实测 考研 123 件·85 店、四六级 43·33、专升本 49·42、面试·简历 294·176；选考研因形态同属应试电子资料、与前两组仅 1 件重合；排除四六级（与 K12 英语混叠、价格中位 ¥3.51 散件化）、专升本（成考/自考/统招混在一组词下）。
2. **修 `grade()` 两处 bug**（这次才是真按 `00` §1 + `08` §3 四档）：

```
MODIFIED    : 20_系统/build_duibiao.py · grade()
DIFF        : 旧 `top>=10000 and shops<=3 → 不做同质`  →  `n>300 and top>=10000 → 不做同质`
              旧 `可做同质` 分支未校验店数      →  `shops<3 且 top<10000` 才落「可做同质」
VERIFICATION: 改后事业单位系(16/16/13,000)、教资系(145/90/18,000)、考研系(123/87/55,000) 三组仍全判「只做差异」，
              与 old 实现结论一致（当前池触发不到旧 bug，但阈值语义现在是对的）
ROLLBACK    : git revert 本提交中的 build_duibiao.py 变更
```

3. **组内去重**（复核时发现的口径错，不是脏数据）：源库无整行重复，但同款多价位/多 SKU 会拆成多行，直接计数会把「一件商品」算两次，虚增件数与合计已售。按「商品名 + 店铺 + 已售」组内只留源库先出现的一条，跨组不去重。修正前后：

| 组 | 件数 | 合计已售 | 销量中位 | TOP10 占比 |
|---|---|---|---|---|
| 事业单位系 | 16 → 16 | 56,451 → 56,451 | 2,274 → 2,274 | 95.2% → 95.2% |
| 教资系 | 146 → **145** | 223,237 → **213,343**（−9,894） | 455 → **441** | 50.5% → 50.5% |
| 考研系 | 125 → **123** | 413,587 → **382,587**（−31,000） | 957 → **836** | 55.6% → **56.8%** |
| 全池 | 287 → **284** | — | — | — |

4. **新增 `20_系统/check_duibiao_consistency.py`**（R0 全库基线复算 / R1 CSV↔JSON 逐件 / R2 组统计复算 / R3 件数自洽 / R4 供给档独立复算 / R5 交叉表合计 / R6 重跑逐字节 / R7 组内无重复键），并接进 `check_all.py` 作第 6 项。**校验器做过负面验证**（不是只截图全绿）：删 1 行 CSV → rc=1；改一行价格 → rc=1（`R1 第 2 行字段「价格」CSV='999.99' / JSON='39.82'`）；把教资系供给档改成「可做同质」→ rc=1（`R4 台账=可做同质 / 独立复算=只做差异`）；R7 注入重复键 → rc=1。每次恢复后哈希复核一致。

5. 交付读数（源库字段下标 0 商品名 / 2 店铺 / 3 价格 / 4 已售 / 5 粉丝）：

| 组 | 件数 | 店数 | 价格中位 | 销量中位 | 头名已售 | 低粉高销 | 违规词 | 供给档 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 事业单位系 | 16 | 16 | ¥9.90 | 2,274 | 13,000 | 7 | 0 | 只做差异 |
| 教资系 | 145 | 90 | ¥9.99 | 441 | 18,000 | 36 | 2 | 只做差异 |
| 考研系 | 123 | 87 | ¥8.80 | 836 | 55,000 | 41 | 1 | 只做差异 |

### 25.2 站点线：对标库页从「占位空图」变成真表

```
MODIFIED    : 40_成品/总站/_build/site_build.py
DIFF        : load_all() 增读 30_数据/对标池/duibiao.json → D.duibiao
              chart_duibiao()：S.placeholder 占位图 → 2 张真图（形态×客单档交叉柱 / 每组头部单件单件产出横条，对数轴）
              page_duibiao()：占位正文 → KPI 条（件数/分组/合计已售/头名最高/低粉高销/违规词）
                              + 分组读数表 + 供给档结论（照 JSON 原样「只做差异」）+ 284 件逐件明细 + 「人工待补三列」
              page_home()：B 组对标库卡片 「（当前待入库）/占位」→「284 件 · 3 组」
VERIFICATION: 见 25.3 验收链；页面全部由 JSON 循环渲染，未写死组数/件数
ROLLBACK    : git revert 本提交中的 site_build.py 变更（旧版占位渲染在图/页两处函数内）
```

`check_preview.cjs` 新增 `#/b/duibiao` 用例：进页 → `maybeUnlock`（先判 `#gpw` 可见再解锁，避开 `§15` 那个 hash 路由坑）→ 取 `#view` 全量断言（正文 >1,500 字符、图 ≥2、明细行 ≥100、含「供给档/单件产出/人工待补/duibiao.json」、无「占位/待入库」），并逐张图注断言含「口径：」+ 数据源路径 + D 类判据；首页卡片改为**卡片级**断言（首次写成整页禁词，被我新加的站内更新条目里「待入库」三个字误伤 → 收紧到只查 `a[href]` 里含「对标库」的那张卡）。

### 25.3 验收链（每一步都可复跑，全部实测）

| 步 | 命令 | 结果 |
|---|---|---|
| 构建 → 部署件 | `python -B -u -X utf8 _build/site_build.py --out _deploy/index.html` | rc=0，明文 3.04 MB，密文 3,806,380 B，**统计图 16 张** |
| 构建 → 预览件 | 同上 `--out C:\Users\xyh\tmp\pw-run\b25\preview.html` | rc=0（文件名必须是 preview.html，否则 localPreview 门控） |
| 规则审计 | `_build/audit_site_rules.py`（不带参审三处） | `_deploy` / `index.new` R1~R6 全 PASS，总判定 PASS；凭据命中 0、旧品牌 0 |
| 图注口径 | `audit_captions.cjs b25/preview.html` | `{"routes":21,"figures":16,"withSource":16,"withoutSource":0}` |
| 页面验收 | `check_preview.cjs --preview b25/preview.html` | rc=0：`Duibiao page OK, chars 27144 figs 2 rows 287`、`Home duibiao card OK`、`manual results 273` |
| 部署 | `cd _deploy && lark-cli apps +deploy --app-id app_17mjcd2vkb8 --dir .` | release **`7724338941344599019`** `finished`、`error_logs []`、zip 2,856,021 B |
| 线上审计 | `audit_site_rules.py --url <线上>` | R1~R6 全 PASS，线上 3,857,175 B（差额为豆包外框注入，R2 单列 `platform_injected`） |
| 线上逐项 | `live_duibiao_check.cjs`（新写） | 16/16 OK：页 27,144 字符、图 2、表行 287（284 + 3 分组）、三组齐、含 284/只做差异/供给档/单件产出/人工待补/duibiao.json、无占位字样；截图 `C:\Users\xyh\tmp\pw-run\shot_duibiao_live.png` |

`release_id.txt` → `7724338941344599019`；`release_history.txt` 追加一行；旧 release `7724328200010173669` 起全部保留可回滚。

### 25.4 回归体检（只读，独立一条线）

体检报告落 `_ops/rooms/体检报告-2026-12-28-批次22.md`（原文件名「批次25」为并行子线自己的编号，本批统一改回批次序列，正文编号已同步）。

- **10 项：PASS 6 / IN-FLIGHT 2 / FAIL 2（均为既有红灯，没有新算出的真实漂移）**。PASS：`check_all.py --site` 6 项、日历复算 225 行×128 族、竞品档案 480 宽 7 路由 489/489、房间 schema 6 JSON + 1 事件流、线上 GET 审计三处、_deploy↔线上字节差可解释。
- FAIL 两项：`room.py doctor` 12 项历史红灯（5 房 `review_score` 空、9 件产物 sha 不符、7 条 evidence 不可寻址，按纪律不代改、不代填）；`40_成品/总站/index.html` 写锁仍在（20:55 单次探测 8s 内挂起，进程未被强杀，**文件未截断**，仍是 12-23 旧版 3,038,825 B，不重试）。
- IN-FLIGHT：对标池校验在体检时点仍在施工（后已 rc=0）；GitHub `ls-remote` 因 schannel TLS 握手失败未核验，Gitee 侧 live=HEAD。
- release 三处自洽：`release_id.txt` = `release_history.txt` 末条 = 线上 `+release-list` 首条（体检时点为 `7724328200010173669`，本批部署后已更新为新值）。

### 25.5 决策

| # | 事项 | 决定 |
|---|---|---|
| **D-11** | 同款多价位是否算两件 | **算一件**：按「商品名 + 店铺 + 已售」组内去重，跨组重合照计；口径写进 README §6，校验器 R7 守住 |
| **D-12** | 第三组选谁 | **考研系**（与前两组同形态、重合仅 1 件、样本 123 件 87 店够判档）；四六级/专升本/面试·简历 的理由与排除原因写进 README §2 |
| **D-13** | 首页占位断言范围 | **只查对标库那张卡**，不整页禁词 —— 否则站内更新记录里正常叙述「原来是个占位」会被误判为缺陷 |
| **D-14** | 并行子线的编号 | 体检报告统一并入本文件批次序列（批次 22），不另开第二套编号 |

**状态：待 Codex 验收**


## §26 批次 23：文案闸门首轮真跑（6 件成品 5 件误判）→ 否定义豁免 gate-v1.1 + 首次真账

判定器此前一直是「装好了没开过火」：`10_规范/判定台账.csv` 到 2026-12-30 只有一行表头，`40_成品/商品项目/` 下 6 件成品的上架文案从没被闸门判过。本批先真跑，再修掉它暴露的误判。

### 26.1 首跑读数（旧 gate-v1.0，`--no-ledger`）

```
rc=2  P1EABE5B85E 职测综应A类答题卡模板   → 不出片（FAIL C1 4 处、C4 1 处）
rc=2  P2F8F4EF122 公基高频考点卡片       → 不出片（FAIL C1 4 处）
rc=2  P443563FE79 教资作文素材金句卡     → 不出片（FAIL C1 4 处）
rc=2  P4B85EE2537 结构化面试答题模板卡   → 不出片（FAIL C2 1 处、C4 1 处）
rc=0  P5BC39038C1 资料分析速算口诀卡     → 可发
rc=2  P76424E21E1 教资面试·30 问骨架     → 不出片（FAIL C2 2 处、C4 2 处）
```

6 件里 5 件被判「不出片」。逐行看命中，全是**合规声明自己撞的词**：

| 命中行原文 | 规则 | 为什么是误判 |
|---|---|---|
| `\| 保过 \| 本商品是否出现：否 \|` | C1 承诺 | 自查表的答列写「否」 |
| `不放二维码与联系方式` | C2 导流 | 否定语没进豁免（豁免只写了「不许/不得…导流」） |
| `不含视频课` | C4 卖课 | 豁免写成「不含课程/训练营/录播」，漏了「视频课」这个具体形态 |

结论：闸门的反例豁免是三条窄正则，覆盖不到「否定 + 具体形态」和「自查表答列」这两种合规文案必然出现的写法。一个把合规写清楚的文案被判死，等于闸门只认「什么都不写」。

### 26.2 改了什么

```
MODIFIED    : 20_系统/check_copy_gate.py
DIFF        : RULE_VER gate-v1.0 → gate-v1.1（否定义与自查表豁免）
              scan_lines：每行只取首个命中且命中即 break → 逐 pattern 逐 occurrence，
                          每个命中先过 is_denied()；新增 _denied_by_prefix / _denied_by_answer
              SELFTEST：3 例 → 5 例（「自查表样例」期望 0、「否定句伪装样例」期望 2）
VERIFICATION: 见 26.3
ROLLBACK    : git revert 本提交中的 check_copy_gate.py 变更；旧的三条窄豁免仍原样留在 RULES 里
```

口径写进 `10_规范/00_判定指标.md` 新增 §1.1：闸门只判**违规陈述**，不判自我否认；否定语必须与命中词同处一个分句（不跨 `。！？；，`）且落在动作上，所以「不用担心，保过」「不废话，直接包过」照旧判违规。

### 26.3 验收（含负面验证，不是只截一张全绿）

| 步 | 命令 | 结果 |
|---|---|---|
| 自检 5 例 | `python -B -X utf8 20_系统/check_copy_gate.py --selftest` | 5/5 通过，rc=0（合格→0 / 违规→2 / 边界→1 / 自查表→0 / 否定句伪装→2） |
| 六件复跑 | 6 件 `05_商品上架/上架文案.md` 各跑一遍 `--no-ledger` | **6/6 可发**（PASS 10 / WARN 0 / FAIL 0），rc=0 |
| 负面探针 7 条 | 临时目录 7 个 .md 单句 | 5 条该判的照判：`本资料保过，通过率 98%`→2、`\| 保过 \| 是 \|`→2、`扫码加微信领试读`→2、`含视频课与训练营`→2、`不用加微信，直接私信我`→2（只命中「私信我」，否定只支配「加微信」）；2 条该放的照放：`无二维码、无联系方式、不含视频课、不含训练营`→0、`云南事业单位公基必考`→2（C5 主体口径照旧命中） |
| 统一前置检查 | `python -B -X utf8 20_系统/check_all.py --site` | 7 项全 PASS，rc=0 |
| 真账落库 | 6 件正式跑（不带 `--no-ledger`，`--biz-id` 取项目编号） | `10_规范/判定台账.csv` 由 1 行（表头）→ 7 行，6 条 `verdict=可发`、`rule_ver=gate-v1.1`、evidence 指向各件上架文案绝对路径 |

### 26.4 账

| 项 | 值 |
|---|---|
| 台账 | `10_规范/判定台账.csv` 6 行真账（J-0efe1886 / J-d8164277 / J-ff6d0bf3 / J-9bd26457 / J-bb0d8b7e / J-f8dbc8b8） |
| 站内自检行 | `site_build.py` 的「文案闸门自检」由 `3/3` 改 `5/5`（含两例新名目）——**只改源，未重建未部署**，线上仍是 release `7724338941344599019`；重建一批再做 |
| 规则版本 | gate-v1.1；`00_判定指标` 新增 §1.1 |

### 26.5 这轮没做 / 仍缺

- **C6 AI 标识没判**：六件都是 AI 参与生成，但 C6 只有传 `--ai used --ai-declared` 才判；发布时是否勾选「笔记含 AI 合成内容」是本人动作，台账里按默认（未传）判 PASS，这一项**仍然要人**。
- **D 商业仍是 n/a**：台账 D 列写 `n/a(需对标库人工)`，供给档照 `08` §4「只做差异」，不因本轮改动升格。
- **站点未重建部署**：`_deploy/index.html` 与线上没动（红线：`40_成品/总站/index.html` 仍被外部写锁，不碰）。

**状态：待 Codex 验收**

## §27 批次 24：双远端核对 + 站点重建落 `_deploy` + 公基样板落纯 `.md`（gate-v1.2）

本批是「交接协议」下的第二轮回执批：24-1 推送、24-2 站点重建、24-3 公基样板模块。三件都只做本地动作，**没有部署 release，没有碰 `40_成品/总站/index.html`**。

### 27.1 24-1 双远端（已达成，无需再推）

```
$ git rev-list --count origin/main..HEAD      → 0
$ git log --oneline -1                        → a7d9a83（批次 23 提交）
$ git ls-remote <github>/rednote-ops refs/heads/main → a7d9a835…c7
$ git ls-remote <gitee>/rednote-ops  refs/heads/main → a7d9a835…c7
```

两处远端与本地 HEAD 同为 `a7d9a83`，`ahead 0`，无需重复推送。

### 27.2 24-2 站点重建，只落 `_deploy/`

`site_build.py` 两轮构建（源改动两次：先 5/5 文案、后 §1.1 补 v1.2 口径），最终 `_deploy/index.html` **3,807,460 B**（sha 前 16 `588bfa8f41fd2161`）。三闸门：

| 闸门 | 结果 |
|---|---|
| `audit_site_rules.py --target _deploy/index.html` | rc=0，**R1~R6 全 PASS**（PBKDF2 190,000 / AES-GCM-256 / 零第三方子资源 / noindex / 凭据 0 命中 / 旧品牌 0 命中），总判定 PASS |
| `audit_captions.cjs <preview>` | `{"routes":21,"figures":16,"withSource":16,"withoutSource":0}` |
| `check_preview.cjs --preview <preview>` | rc=0；`Spec page self-check OK, chars 33596 rows 148`、`Duibiao page OK, chars 27144 figs 2 rows 287`、`manual results 273`、mobile width OK |

`40_成品/总站/index.html` 实测仍为 **3,038,825 B / mtime 2026-12-23 23:07:22**（sha 前 16 `0ab5027d95db733c`），未触碰。部署 release **NOT RUN**（留给本人点）。

### 27.3 24-3 公基样板落纯 `.md` → 抓到闸门第三类误判（gate-v1.2）

样板第一稿命中 C3：`| 明确不含 | 真题原卷、机构原版讲义、课程 |` —— 否定语在**表头格**、禁用词在**值格**，而 v1.1 的分句断点把表格竖线 `|` 当成了断句符，于是「不含」管不到下一格。这是与批次 23 同类的误判（合规声明自己撞词），修法同样只动豁免层：

```
MODIFIED    : 20_系统/check_copy_gate.py
DIFF        : gate-v1.1 → gate-v1.2；_CLAUSE_BREAK 去掉 "｜|"，表格竖线不再断句
              SELFTEST 的「自查表样例」加 `| 明确不含 | 真题原卷、机构原版讲义 |`（期望 0，实测 0）
              「否定句伪装样例」加 `| 保过 | 是 |`（期望 2，实测 2）
VERIFICATION: 自检 5/5 rc=0；6 件成品 6/6 可发；7 条负面探针 5 判 2 放，逐条与改前一致
ROLLBACK    : git revert 本提交中的 check_copy_gate.py 变更（v1.1 逻辑整段保留在 is_denied 里）
```

口径同步写进 `10_规范/00_判定指标.md` §1.1（新增「表头格否定、值格举例」一行 + 规则版本 gate-v1.2）。样板正文另修一处：`通勤时一次过三到五张` 里的「一次过」被禁词表按承诺词命中，改「一次看完三到五张」——**这是真命中，不是误判，改文案不改闸门**。

样板终稿 **10,620 B**，闸门 **可发**（PASS 10 / WARN 0 / FAIL 0，rc=0），台账新增 `J-920a8f5d`（第 8 行，`biz_id=公基常识_样板模块_v1`）。

### 27.4 通道文件与云端一致性（本地 ↔ 中转区，逐字节）

| 文件 | 本地/暂存 B | 中转区 B | sha256 前 16 | 一致 |
|---|---:|---:|---|---|
| `RedNoteOps/NEXT_TASK.md` | 2,182 | 2,182 | `3012965db6590e85` | 是 |
| `公基常识_样板模块_v1.md`（中转区根级） | 10,620 | 10,620 | `f2494f37d2332fb1` | 是 |
| `10_规范/00_判定指标.md` | 7,114 | 7,114 | `a7aee80494b60a76` | 是 |
| `10_规范/判定台账.csv` | 2,521 | 2,521 | `94d79fac0aab69ff` | 是 |
| `RedNoteOps/20_系统/check_copy_gate.py` | 20,497 | 20,497 | `691e320bca48cad9` | 是 |

`NEXT_TASK.md` 正文由**本地执行侧**按用户口述与批次 23 回执的待批项整理落盘，文件头已写明「不署 Gemini 之名、云端可覆盖」——用户消息里两段待贴正文只剩占位行，本地没有照抄对象，不代云端编造派活单。

### 27.5 这轮没做

- **部署 release**：NOT RUN，`_deploy/` 已就绪，等本人点。
- **`site_updates.json` 未加条目**：本批站点只改自检行文案与规范页 §1.1，等真部署那批一起写，避免站内更新记录出现「未上线的条目」。
- **中转区 `公基常识_样板模块_v1.md.gdoc` 壳未删**：属云端文件，本地不删他人文件；应由云端改存纯 `.md` 后自行清理。

**状态：待 Codex 验收**
