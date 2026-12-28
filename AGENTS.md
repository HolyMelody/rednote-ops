# AGENTS.md · 项目协作硬规则（2026-12-28 接管补建）

> 性质：从 `HANDOVER.md` §3/§7、`10_规范/06_剩余任务交接单.md` §4、`10_规范/07_归档与冷备口径.md`、`_ops/README.md` 提炼，**不新增未经确认的规则**。
> 任何 AI 或人接手 `D:/RedNoteOps` 前先读本文件；与 `progress.md` 冲突时，以 `progress.md` 记录的当前执行真相为准。

---

## 1. 入口与真相顺序

1. `progress.md` —— 当前执行真相、验收命令与结果、待授权动作、决策记录（最新）
2. `NEXT_AGENT.md` —— 下一任接手 30 秒速查
3. `roadmap.md` —— 任务与优先级总表
4. `HANDOVER.md` —— 环境、凭据边界、历史状态（2026-12-23 快照，部分已过期）
5. `README.md` / `MANIFEST.md` —— 系统说明与文件清单
6. `10_规范/00_判定指标.md` —— 系统核心（判定标准）
7. `10_规范/06_剩余任务交接单.md`、`07_归档与冷备口径.md` —— 任务单与归档拍板

---

## 2. 凭据边界（最高优先级）

| 东西 | 只许存在 | 绝对禁止 |
|---|---|---|
| 群机器人 webhook | `C:\Users\xyh\.rn-ops\webhook.json` | 进仓库、文档、表格、云空间、聊天、交付物 |
| 小红书登录 cookie | `C:\Users\xyh\.rn-ops\xhs-cookie.txt`（Netscape 格式） | 同上；过期先删旧文件再重新导出覆盖，不许两份并存 |
| 飞书 token / cookie | 平台凭据库 | 同上 |
| 251 的 sudo 密码 | 本机命令与 `~/.sudopw` | 进入任何会被分发的文件 |
| 站点口令 | `10_规范/站点密码.txt` | 不入库、不进飞书、不进群、不进截图、不贴聊天、不写进任何新文档 |

**注意（2026-12-28 实测）**：站点口令与公开 GitHub 账号名相同，因此仓库历史文档中的账号名处会命中该口令子串；新写任何文档时不要复制完整 GitHub 克隆 URL 或账号名。更换口令的方案与 SOP 见 `progress.md` §7.1（待授权）。

**站点外壳硬规则（2026-12-28 批次 9 血案后立）**：门页的 `<title>`、导航 `.brand`、`document.title` **一律不得**使用口令字面值、个人账号名或其子串——口令写在 title 里等于把锁挂在门上却不锁。每次跑完 `site_build.py` 必须过一次闸门：

```
cd 40_成品/总站 && python -B -X utf8 _build/audit_site_rules.py            # R1~R6，要求「总判定：PASS」
python -B -X utf8 _build/audit_site_rules.py --target <线上地址>            # 部署后复核同一套规则
```

`R1` 加密口径（PBKDF2≥150000/AES-256-GCM/原生 WebCrypto）、`R2` 运行时零第三方子资源、`R3` noindex、`R4` 凭据字面值、`R5` 旧品牌与账号名、`R6` 结构。线上模式会把豆包外框注入的子资源单列为 `platform_injected`，不算违规。

发通知只走 `pwsh -File C:\Users\xyh\.rn-ops\notify.ps1 -Text "内容" -Level ok|info|alert`，调用方永远看不到 URL。

---

## 3. Git 纪律

- 提交署名：`git -c user.name='<仓库提交署名账号>' -c user.email='<提交邮箱>' commit`（具体值见 `06_剩余任务交接单.md` §4 第 2 条；此处刻意不展开，因署名账号与站点口令重合，见 §2 注意）
- **禁止 `git add .` / `git add -A`**：会把 `90_归档/竞品仓库镜像/`（15 个第三方仓）和一次性探针一起吞进仓库。逐路径 `git add <path>`。
- `.gitignore` 白名单顺序敏感：`40_成品/总站/` 等是「先整体排除、再逐项放行」结构，改动前先读文件头注释。
- **未经授权不推送、不发布、不暂存、不提交归属未确认的改动**；接手时先 `git status --short --branch` 与 `git diff --cached --stat` 记录基线，原样保留。

---

## 4. 操作纪律

1. **事件只追加**：`_ops/rooms/*.json` 与 `events.jsonl` 中已发生的事件不许改、不许删；改判 = 追加一条并注明原因。
2. **质量分自分不算结论**：`self_score` 由代理填，`review_score` 只能由人/Codex 复核后填，代理不得代填。
3. **数字要有出处**：凡写「实测」，必须给可回读的路径或命令；没跑过的标 `NOT RUN`。
4. **不自动发小红书**（平台红线）；**发布永远人工批准**；不自动操作正式服务、群通知、线上部署或实机，除非明确授权。
5. **不要跨房代改**：房间超时按 `room.py stale` 提示，要么 release 后重新 claim，要么登记 blocker（等人）。
6. **只读采集纪律**：竞品账号采集全程不点赞/收藏/关注/评论/私信/下单，单次请求间隔 ≥5 秒；遇 `/website-login/captcha?verifyType=124` 立即停手，不许绕过。
7. **别碰**：`app_17mj49jm38v` 旧站（历史快照）；用户的飞书群（不再多发）；`10_规范/01_正本规则.md` 的凭据边界条款。
8. **大件归档**：见 `07_归档与冷备口径.md`；仓库只装「文字与可复算的东西」，QQ 空间 2011 张原图与竞品仓镜像刻意不入库。

---

## 5. 本机环境注意（2026-12-28 实测）

- 本机 `node` 无全局 `playwright` 模块；站点验收可用仓库外临时目录安装 `playwright-core` 并做 `playwright` 转发，以 `NODE_PATH` 指向、复用系统 Chrome (`channel:"chrome"`)。具体命令见 `progress.md` §2、§5.1。
- `site_build.py` 的 `localPreview` 仅在输出文件名匹配 `/preview\.html$/i` 时渲染 `.transfer`「带到工作台」链接；验收必须输出到名为 `preview.html` 的文件。
- `schtasks.exe` 被本机安全策略 Program Blacklist 拦截且不可绕过；不要尝试替代命令或绕过，按阻塞登记。
- `20_系统/` 下暂无 `templates/` 与 `tokens/`（云空间未同步），无法在本地渲样张。
- `apps` / `lark-cli` 未在默认 PATH 中，但**部署是可用的**：`lark-cli` 位于 `%LOCALAPPDATA%\Doubao\User Data\Default\sandbox_envs_dir\envs\<env>\override_dlcs\lark-cli.exe`（直接 `lark-cli` 可调用，v1.0.125）。部署写法：`cd 40_成品/总站/_deploy && lark-cli apps +deploy --app-id app_17mjcd2vkb8 --dir .`（先加 `--dry-run` 看清单；不带 `--app-id` 可能新建 app）。见 `progress.md` §13.1。
- `40_成品/总站/index.html` 长期被外部进程写锁，`cp`/`os.replace`/`>>` 均内核级挂起（`timeout` 也杀不掉），**不要反复试**；新版一律先落 `_deploy/index.html` 与 `index.new.html` 再部署，见 `progress.md` §10.3、§13.6。
- 运行 `site_build.py` 时不要接 `head`/`tail` 管道，会挂起；用 `> build.log 2>&1` 重定向。- Python 内联 `-c` 在 PowerShell 下易因引号/编码出错；复杂逻辑先写成 `.py` 文件再跑（不要写进仓库根目录，优先临时目录）。
