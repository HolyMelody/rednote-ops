# NEXT_AGENT.md · 下一任接手速查（2026-12-28 接管补建）

> 本文件由接手代理按已核实的项目事实补建。原根目录无此文件；**先读 `progress.md`，再读本文件**。
> 授权边界默认：**不推送、不发布、不操作正式服务或实机；保留现有暂存与归属未确认的改动**。

---

## 1. 三十秒判断现状

```bash
git -C "D:/RedNoteOps" status --short --branch
git -C "D:/RedNoteOps" diff --cached --stat
```

- 分支 `main`，最新提交见 `git log --oneline -1`（已推 GitHub `HolyMelody/rednote-ops` 与 Gitee `xyh0817/rednote-ops`）；**工作树干净**，暂存区为空。
- 线上站点 release **`7724338941344599019`**（对标库页已由占位改成三组 284 件真表 + 五份手册 + 「规范与脚本」自检工具清单）。旧 release `7724328200010173669` 起全部保留可回滚。
- **不要 `git add .`**（会吞 `90_归档/竞品仓库镜像/` 15 个第三方仓），逐路径 `git add`。
- **一条命令体检全部前置检查**：`python -B -X utf8 20_系统/check_all.py --site`（编号一致性 / 禁用词 / 文案闸门自检 / 选题门自检 / 日历复算 / 对标池一致性 / 站点规则审计；全 PASS 时 rc=0）。

## 2. 必读顺序

1. `progress.md` —— 批次 1~5 的实测命令与结果、D-01~D-06 决策、P0~P4 待授权清单（**当前真相**）
2. `AGENTS.md` —— 凭据边界、Git 纪律、操作纪律、本机环境坑位
3. `roadmap.md` —— 已完成 / 待授权优先级
4. `HANDOVER.md` —— 环境与历史状态（12-23 快照，部分过期，勘误见 `progress.md` §7.2）
5. `10_规范/00_判定指标.md`（系统核心）、`06_剩余任务交接单.md`、`07_归档与冷备口径.md`

## 3. 第一件该做的事

按 `roadmap.md` §3：**P0-1（口令轮换 + 品牌解耦 + 上线）已闭环**，**手册与云空间同步也已闭环**（`progress.md` §14）：站内五份手册（DOC-001…005）与飞书原档对齐、`10_规范/索引.csv` 74 条、`20_系统/` 补齐 7 个脚本 + tokens + 模板 v2 + 样张 PDF。

现在能做且不越权的事，按性价比排：

1. **该干活了就出片**：判定工具已齐（`check_all.py` 一条命令全跑 7 项）。写一份文案/成品前先过 `check_copy_gate.py --mode draft`（`check_forbidden_words.py --mode draft` 是它的底层词表），定选题前先过 `check_topic_gate.py` 与 `20_系统/build_duibiao.py` 的组读数。判定会追加进 `10_规范/判定台账.csv`。
   - 2026-12-30 批次 23 已给闸门开过火：6 件已成品的上架文案首轮 5 件被判「不出片」全是误判（自查表答列 / `不含视频课` / `不放二维码`），已修成 **gate-v1.1 否定义与自查表豁免**，6/6 复跑「可发」，台账落了 6 行真账。**别把这 6 件当未判定重跑一批同样的账**；下一件要判的是新写的文案或新项目。
2. **`40_成品/总站/index.html` 与线上对齐**（外部写锁仍在，2026-12-28 20:55 单次探测 8s 挂起、文件未被截断；锁释放后 `cp _deploy/index.html index.html`，**不要反复试**）。
3. **房间红灯**：`room.py doctor` 的 `review_score` 空必须人来填，代理**不得代填**；sha 不符与 evidence 不可寻址可查不可跨房代改。分诊已落 `_ops/rooms/体检报告-2026-12-28.md` 与本批 `体检报告-2026-12-28-批次22.md`。
4. T-03 评论补采（101 房登记 `auth` 阻塞）、T-08 手机核对（实机）。
5. 供给密度交叉验证：`10_规范/08_对标库覆盖边界.md` §5 三条仍标 NOT RUN；§6 是对标池（三组 284 件）的落地口径，判档结论一律「只做差异」。

验收口径：站点改版后依次跑 `audit_site_rules.py`（R1~R6）→ `audit_captions.cjs`（图必须带口径注）→ `check_preview.cjs`（含 DOC-005 与对标库用例）→ 部署 → 线上逐页核对（`progress.md` §14.4、§25.3 有完整命令）。

## 4. 本地验收命令速查（不触发发布/正式服务）

```bash
# 前置检查一把跑（推荐第一条）
cd "D:/RedNoteOps"
python -B -X utf8 20_系统/check_all.py --site          # 7 项，全 PASS 时 rc=0

# 单件
python -B -X utf8 20_系统/check_index_refs.py            # 编号一致性
python -B -X utf8 20_系统/check_forbidden_words.py       # 禁用词（--mode draft 扫成品初稿）
python -B -X utf8 20_系统/check_copy_gate.py --selftest  # 文案闸门 3/3
python -B -X utf8 20_系统/check_copy_gate.py --batch 20_系统/样例/文案过闸门/批量样例.csv --no-ledger  # 批量：可发 2 / 不出片 1，rc=2
python -B -X utf8 20_系统/check_topic_gate.py --kw 公基,事业单位,三支一扶,选调
python -B -X utf8 20_系统/build_duibiao.py               # 对标池建表（三组 284 件，产物落 30_数据/对标池）
python -B -X utf8 20_系统/check_duibiao_consistency.py   # 对标池一致性 R0~R7（含重跑逐字节）

# 站点改版验收（需本机 Chrome；playwright 装在仓库外临时目录，详见 progress.md §2）
cd "D:/RedNoteOps/40_成品/总站"
NODE_PATH="<仓库外 playwright 目录>" node _build/check_preview.cjs
NODE_PATH="<仓库外 playwright 目录>" node _build/check_preview.cjs --without-locks
NODE_PATH="<仓库外 playwright 目录>" node _build/check_preview.cjs --without-idb
python -B -X utf8 _build/site_build.py --out "<临时目录>/preview.html"

# 竞品档案 480 宽
cd "D:/RedNoteOps/40_成品/竞品档案/_build"
python -B -X utf8 check_480.py "D:/RedNoteOps/40_成品/竞品档案/竞品档案.html" 480

# 房间账本
python "C:/Users/xyh/Doubao/skills/ops-room/schema/validate.py" "D:/RedNoteOps"
python "C:/Users/xyh/Doubao/skills/ops-room/room.py" --root "D:/RedNoteOps" list
python "C:/Users/xyh/Doubao/skills/ops-room/room.py" --root "D:/RedNoteOps" doctor
```

## 5. 已知环境阻塞（别重复踩）

- `schtasks.exe` 被本机安全策略 Program Blacklist 拦截，不可绕过；不要换命令尝试。
- `site_build.py` 的 `localPreview` 只对文件名 `preview.html` 生效；输出到其他名字会缺 `.transfer` 链接而验收失败。
- `20_系统/` 现有 `templates/`（TPL-001 v2 解包）、`tokens/`（tokens.json 15 键）、7 个云空间脚本与 `40_成品/样张/样张.pdf`；渲染样张可直接跑 `20_系统/templates/build.py`。仍缺的是 `render_notice.py`（云空间 `04_脚本` 里就没有，不是没下）。竞品情报 `run_daily.bat` 会请求外部站点并推群，未授权不要跑。
- `lark-cli` **可用**（`sandbox_envs_dir\envs\<env>\override_dlcs\lark-cli.exe`，v1.0.125）：部署为 `cd 40_成品/总站/_deploy && lark-cli apps +deploy --app-id app_17mjcd2vkb8 --dir .`；`+get / +release-get / +release-list` 只读排障同样可用。见 `progress.md` §13.1。
- `40_成品/总站/index.html` 长期被外部进程写锁，`cp`/`os.replace`/`>>` 都会内核级挂起（`timeout` 也杀不掉），**不要反复试**；新版一律落 `_deploy/index.html`。见 `progress.md` §10.3、§13.6。
- 运行 `site_build.py` 时**不要接 `head`/`tail` 管道**（会导致子进程管道挂起），改为重定向到日志文件。
- 每批完成后把实际命令、结果、剩余问题追加到 `progress.md`，末尾标「待 Codex 验收」。
