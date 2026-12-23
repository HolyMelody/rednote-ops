# -*- coding: utf-8 -*-
import json, io, os
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
data = json.load(io.open(os.path.join(WORK, "W5_发布工作台.json"), encoding="utf-8"))

CONF = {"confirmed":"已确认（代码证据）","probable":"大概率（证据指向，含部分推断）","推测":"推测（未见直接代码）"}
lines = []
A = lines.append

A("# W5 静态拆解报告：流量蜂矩阵发布工作台 1.7.0")
A("")
A("- 安装包：Liuliangfeng-1.7.0-Mac-Apple-Silicon.dmg（SHA256 b7177a38…acf9c8c1，与官方校验一致）")
A("- 解包范围：asar_A，入口 `out/main/index.js`（1,836,530 字节，打包单文件）、`out/preload/index.cjs`（15,195 字节）、`out/renderer/assets/index-DARTDyhO.js`（1,259,665 字节）")
A("- 方式：只读静态分析，未运行（arm64 Electron）。偏移量为 minified 主文件内字符偏移。")
A("- 依赖：@hono/node-server 1.19.17、@modelcontextprotocol/hono 2.0.0、@modelcontextprotocol/server 2.0.0、better-sqlite3 13.0.3、hono 4.11.4、sharp 0.35.3、zod 4.2.1")
A("- 覆盖平台：小红书、抖音、视频号、公众号、B站（renderer 内置五个平台图标）")
A("")
A("## 结论速览")
A("")
A("| 问题 | 结论 | 置信度 |")
A("|---|---|---|")
for ans in data["answers"]:
    short = ans["conclusion"].split("。")[0] + "。"
    A(f"| {ans['q']} | {short} | {CONF[ans['confidence']]} |")
A("")

for ans in data["answers"]:
    A(f"## {ans['q']} — {CONF[ans['confidence']]}")
    A("")
    A("**结论**")
    A("")
    A(ans["conclusion"])
    A("")
    A("**证据表**")
    A("")
    A("| # | 文件 | 定位 | 原文片段 |")
    A("|---|---|---|---|")
    for i, e in enumerate(ans["evidence"], 1):
        snip = e["snippet"].replace("|", "\\|").replace("\n", " ")
        A(f"| {i} | `{e['file']}` | {e['locator']} | `{snip}` |")
    A("")

A("## 域名与 URL 清单")
A("")
A("| 主机 | 角色 / 路径 | 证据定位 |")
A("|---|---|---|")
for d in data["domains"]:
    A(f"| `{d['host']}` | {d['role']} | {d['evidence']} |")
A("")

A("## 数据模型表（SQLite：<userData>/data/liuliangfeng.sqlite3）")
A("")
for t in data["tables"]:
    A(f"### {t['name']}")
    A("")
    A(f"- 用途：{t['purpose']}")
    A("- 列：")
    for c in t["columns"]:
        A(f"  - `{c}`")
    A("")

A("## IPC 通道清单（preload contextBridge 暴露面）")
A("")
A("共 %d 个通道，按命名空间分组：" % len(data["ipc_channels"]))
A("")
groups = {}
for ch in data["ipc_channels"]:
    ns = ch.split(":")[0]
    groups.setdefault(ns, []).append(ch)
for ns, chans in groups.items():
    A(f"**{ns}**：" + "、".join(f"`{c}`" for c in chans))
    A("")

A("## 风控信号词（页面状态识别 → 转人工）")
A("")
A("| 平台 | 状态 | 正则 / 文案 | 定位 |")
A("|---|---|---|---|")
for r in data["risk_signals"]:
    A(f"| {r['platform']} | `{r['state']}` | `{r['regex']}` | {r['locator']} |")
A("")

A("## 未发现项（dead ends）")
A("")
for d in data["dead_ends"]:
    A(f"- {d}")
A("")

A("## 说法与实现对照（界面文案 vs 代码实际）")
A("")
A("| 界面 / 宣传说法 | 代码实际 | 对照结论 |")
A("|---|---|---|")
A("| 「登录状态会保持」「一个窗口对应一个运营身份」 | 会话存放在 BitBrowser 窗口内，本机库只存识别摘要；窗口删除即丢登录态 | 一致：隔离依赖 BitBrowser，不在 Electron 会话层 |")
A("| 「全局并发 1–8，同一窗口永远串行」 | profile_execution_locks 锁 + manual_reservations 占位，并发按窗口计数 | 一致 |")
A("| 「平台出现风险验证，请在窗口中处理后重试」 | 识别 verify_required / risk_detected 后置 needs_manual，不自动过码 | 一致：无内置破解，转人工 |")
A("| 「MCP 密钥 / AI 工作站连接」 | 本地 127.0.0.1:17321 Streamable HTTP，Bearer lf_mcp_*；工作站令牌 safeStorage 加密存 app_settings | 一致；MCP 只服务本地 AI Agent |")
A("| 「公众号草稿同步」 | 公众号账号授权与草稿任务走 ai.liuliangfeng.com 后端，不在浏览器投稿 | 与其他四平台的 CDP 网页链路不同，属混合架构 |")
A("| 素材「上传 / 裁剪」 | sharp 仅做归一化、裁剪、缩放压缩；无水印 / EXIF 改写 / 像素扰动 | 文案未宣称去重，代码也未实现去重 |")
A("")

md_path = os.path.join(WORK, "W5_发布工作台.md")
io.open(md_path, "w", encoding="utf-8").write("\n".join(lines))
print("MD written:", md_path, os.path.getsize(md_path))
