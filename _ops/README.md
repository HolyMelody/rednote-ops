# _ops · 工位状态（机器读，人可看）

这个目录不是文档，是**状态**。任何 AI 或人接手这个项目，先在这里看"做到哪、东西在哪、卡在哪"，不要从聊天记录里翻。

| 文件 | 是什么 |
|---|---|
| `building.json` | 楼：project_id / 名称 / 握手 token / 负责人 / 根路径 |
| `rooms/<房号>.json` | 房：一任务一房，含进度、当前动作、产物（绝对路径 + bytes + sha256）、证据（出处 + 摘录 + 取回时间）、质量分、卡点、事件流 |
| `示例输出.txt` | 2026-12-23 首次实跑 `room.py list` 的原样输出 |

房号规则：楼层=阶段，`1xx` 采集 / `2xx` 生产 / `3xx` 核对 / `4xx` 发布交付。

命令（任一台装着 Python 3 的机器都行，无第三方依赖）：

```bash
python C:\Users\xyh\Doubao\skills\ops-room\room.py list            # 全部房间一张表
python C:\Users\xyh\Doubao\skills\ops-room\room.py stale --minutes 30
python C:\Users\xyh\Doubao\skills\ops-room\room.py claim --goal "<目标>" --stage 2 --agent "<模型@机器>"
python C:\Users\xyh\Doubao\skills\ops-room\schema\validate.py D:\RedNoteOps   # 核对格式
```

纪律：一任务一房、一房一 AI、房只写自己目录；质量分自分不算结论（`review_score` 才作数）；凡称"实测"必须带 evidence；凭据（webhook / cookie / 密码）**永远不进这个目录**——它要进 git。

协议全文见 `C:\Users\xyh\Doubao\skills\ops-room\SKILL.md`。
