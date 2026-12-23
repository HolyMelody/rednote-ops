# 流量蜂竞品日报 · 运行说明

流水线目录：`D:\RedNoteOps\20_系统\竞品情报\`
定时任务：`RedNote-竞品日报`，每日 09:00 自动运行。

## 一、怎么手动跑

在文件资源管理器双击 `run_daily.bat`，或在命令行执行：

```
cmd /c "D:\RedNoteOps\20_系统\竞品情报\run_daily.bat"
```

执行顺序：采集（collect.py）→ 合成正文（compose.py）→ 发送（send.ps1）→ 记录已推送（compose.py --mark）。

退出码口径：

| 退出码 | 含义 |
|---|---|
| 0 | 正常结束；有变化已推送，或今日无变化未推送 |
| 3 | 今日无变化，跳过发送（由 compose 产出，bat 据此跳过 send） |
| 1 | 采集、合成或发送失败，失败原因见日志 |

分步手动调试（解释器：`C:\Users\xyh\AppData\Local\Programs\Python\Python313\python.exe`）：

```
python.exe collect.py    # 产出 data/today.json
python.exe compose.py    # 有内容写 data/pending.txt，退出 0；无内容退出 3
powershell -NoProfile -ExecutionPolicy Bypass -File send.ps1
python.exe compose.py --mark   # 发送成功后登记去重状态
```

## 二、怎么看日志

日志目录：`D:\RedNoteOps\20_系统\竞品情报\logs\`

| 文件 | 内容 |
|---|---|
| `run-YYYY-MM-DD.log` | 每日运行轨迹：采集条目数、合成结果、无变化记录、去重登记 |
| `send-YYYY-MM-DD.log` | 发送成功记录：通道回显 JSON、code 与 msg |
| `fail-YYYY-MM-DD.log` | 发送失败记录：退出码、回显内容；出现即说明当日未送达 |
| `state-repair.log` | 状态文件损坏自愈记录：备份路径与重建动作 |

去重状态：`state\seen.json`（已推送条目，key 为 `来源:id`）；招聘基线：`state\job-baseline.json`。今日清单：`data\today.json`。站点快照：`D:\RedNoteOps\90_归档\竞品调查\06_站点快照\YYYY-MM-DD.json`。

## 三、怎么停

暂停每日自动推送（不删代码与状态）：

```
schtasks /Change /TN "RedNote-竞品日报" /DISABLE
```

恢复：

```
schtasks /Change /TN "RedNote-竞品日报" /ENABLE
```

彻底删除计划任务：

```
schtasks /Delete /TN "RedNote-竞品日报" /F
```

手动中断：任务管理器结束对应 `cmd.exe` / `powershell.exe` 进程即可；当日已推送的条目已在 `seen.json` 登记，重跑不会重复发送。
