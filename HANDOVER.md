# 交接书（换机器 / 换 AI 必读）

> 目的：**任何人（或任何 AI）拿到这台机器的访问权，读完这一份就能接着跑，不需要问人。**
> 上一任交接时间：2026-12-23

---

## 1. 三十秒判断"我现在在哪一台"

```powershell
hostname                      # LAPTOP-UC93AMMR = 本机 Windows
Test-Path D:\RedNoteOps       # True = 系统盘在这台
ssh -o BatchMode=yes -o ConnectTimeout=5 xyh@192.168.2.251 hostname   # debian-laptop = 仓库在线
```

三种结果对应三种动作：
- 本机 → 直接干活，产物落 `D:\RedNoteOps\`
- 新装的机器 → 先 `git clone` 本仓库到 `D:\RedNoteOps`，再往下读第 3 节
- 只有云主机 → **不要在这里建仓库**，它是临时的，干完就走

---

## 2. 三台机器的固定事实

| 项 | 值 |
|---|---|
| 本机 | `LAPTOP-UC93AMMR`，Windows，shell 用 PowerShell 7，Git Bash 在 `C:\Program Files\Git\bin\bash.exe` |
| 仓库机 | `xyh@192.168.2.251`（内网）/ `100.82.170.93`（Tailscale），Debian 13，`/data` 916G 剩 860G，SSH 密钥免密已生效 |
| 仓库机禁忌 | 不跑重活（2 核 4G）；不在 `/data` 上 `rsync --delete`；不动系统盘 `/dev/sdb` |
| 远程通道 | 本机有 `C:\Users\xyh\bin\r`：命令必须落成脚本文件再执行，禁止在命令行里拼多层引号 |
| 云主机 | 由平台分配，临时；不存长期文件 |
| 飞书身份 | 附加账号 `lark_connector`，`lark-cli` 已装 |

---

## 3. 凭据边界（**最重要的一节**）

| 东西 | 只许存在 | 绝对禁止 |
|---|---|---|
| 群机器人 webhook | `C:\Users\xyh\.rn-ops\webhook.json` | 进仓库、进文档、进表格、进云空间、进聊天 |
| 小红书登录 cookie | `C:\Users\xyh\.rn-ops\xhs-cookie.txt`（Netscape 格式） | 进仓库、进文档、进表格、进日志正文、进任何交付物；过期就删除旧文件后重新登录导出覆盖，不许两份并存 |
| 飞书 token / cookie | 平台凭据库 | 同上 |
| 251 的 sudo 密码 | 本机命令与 `~/.sudopw` | 写进任何会被分发的文件 |

**发通知只走一个口**：`pwsh -File C:\Users\xyh\.rn-ops\notify.ps1 -Text "内容" -Level ok|info|alert`。脚本自己读 webhook，调用方永远看不到 URL。

如果 webhook 泄露：在群里删掉该机器人重建一个，把新地址写回 `webhook.json`，其他任何文件都不用改。

---

## 4. 当前真实状态（2026-12-23，逐条可核）

### 已经通了

| 能力 | 证据 |
|---|---|
| 飞书云文档读写 | 4 份手册已建（判定 / 运转 / 索引 / 市场拆解） |
| 多维表格读写 | 10 张表，新增 `outputs`(tbl7HdpbAUhaDa3p) 与 `artifact_registry`(27 条，sha256 回读一致) |
| 云空间归档 | 根目录「小红书自动化」+ 五个子目录，14 件成品 / 7 个脚本已上传 |
| 群通知 | 群 `RedNote Ops`(oc_24af5fa65e55f72facfc641116f4e1a6)，自定义机器人 webhook 实测 code=0；base 自动化 `wkfg3RXPAsVad2q6` 出片通知已实跑 |
| 排版渲染 | tokens + 语义 schema(15 类块) + WeasyPrint，同一份 content.json 出教材体/信息图体/手账体，目录页码回读一致 |
| 判定打分 | 自动 20 项满分 85/100 → 判定"可发但记待改"；剩 15 分必须人工 |
| 选品数据 | 全量 30,887 商品 / 8,835 店铺，离线 Demo 0.67–0.95s 加载，zip 2.30MB |
| 备份落点 | `/data/backup/xhs/{01_成品,02_模板与skill,03_数据,04_脚本,05_归档}` 已建 |
| 竞品情报日更 | 流水线 `20_系统\竞品情报\`（collect→compose→send→mark）本机实跑通过：2026-12-23 两次实发均 `code=0 msg=success`，去重与状态自愈验证通过；计划任务 `RedNote-竞品日报` Ready，Next Run Time 2026/12/24 09:00（Limited，仅交互登录时运行）。**该通道回显不含 message_id**，验收以 code/msg + 群内可见为准 |

### 没通 / 没验

| 缺口 | 现状 | 下一步 |
|---|---|---|
| 每天 08:30 汇总（资料线） | **未建**。base 内自动化做不了（计数要多次取 recordNum，"失败告警"没有记录来源） | 本机计划任务调 `notify.ps1`，脚本只出文案。注：竞品情报那条线已按 09:00 建好，见上一节 |
| 大文件上 251 | 落点已建，**数据还没搬**（38.6MB 打包已就绪） | 从云空间下载 → `scp` 到对应目录 → `du -sb` 对账 |
| 判定器规则包 | 四类规则已写，**阈值未校准**（K12 规则包阈值待定） | 用已有 30 单跑回归，定阈值 |
| 非 AI 用户操作面 | 无界面，仍靠人看脚本 | topic sheet → 成品 + 判定报告，中间不暴露 json |
| T-25 网盘自动发货细则 | 未核实 | 查类目官方能力原文 |
| 建群后拉人 | 未做（用户自己拉） | — |

---

## 5. 接手第一小时该做的事

1. 读 `10_规范/00_判定指标.md`（这是系统的核心，不是附录）；
2. 打开飞书 base 看 `outputs` 表，确认最近一条记录的状态；
3. 跑一次通知器自检：`pwsh -File C:\Users\xyh\.rn-ops\notify.ps1 -Text "新机器接管自检"`，群里能看到就说明通道在；
4. 用 `D:\RedNoteOps\20_系统\` 里的模板渲一页样张，确认渲染链没坏；
5. 再决定要不要动 `30_数据`。

---

## 6. 新电脑接管：三条命令 + 两件手工

```powershell
# 1) 取回系统（私有库，需 GitHub 账号 HolyMelody 的凭据）
gh repo clone HolyMelody/rednote-ops D:\RedNoteOps
#    没有 gh：git clone https://github.com/HolyMelody/rednote-ops.git D:\RedNoteOps
#    国内网络需代理：git config --global http.proxy http://127.0.0.1:7890

# 2) 重建通知通道（webhook 不在仓库里，必须重取）
#    在桌面端飞书群 RedNote Ops → 设置 → 群机器人 → 自定义机器人 → 复制地址
#    写入 C:\Users\xyh\.rn-ops\webhook.json（字段见本文件第 3 节）
pwsh -File C:\Users\xyh\.rn-ops\notify.ps1 -Text "新电脑接管自检" -Level ok

# 3) 恢复大件（可选，先确认 251 在线）
ssh -o BatchMode=yes xyh@192.168.2.251 hostname
scp -r xyh@192.168.2.251:/data/backup/xhs/03_数据 D:\RedNoteOps\30_数据\
```

两件必须人工确认的事：
1. **飞书身份**：新机器上 `lark-cli` 要重新授权（附加账号 `lark_connector`），否则读写文档/表格全废；
2. **代理端口**：本机代理在 `127.0.0.1:7890`，新机器端口若不同，改 `git config --global http.proxy`。

克隆完之后，按第 5 节"接手第一小时"的顺序走一遍，就算接管完成。

---

## 7. 不要做的事

- 不要把 webhook / token 写进任何交付物；
- 不要自动发小红书（平台红线，只会封号）；
- 不要在 251 上跑批量任务；
- 不要用会话目录（`C:\...\chats\...`）当长期存放；
- 不要为了"更先进"引入 n8n 等编排层，除非已手工跑通 3 单。
