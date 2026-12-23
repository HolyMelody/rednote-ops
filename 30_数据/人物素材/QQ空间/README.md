# QQ 空间（1755098604 / 杰尼）采集说明

## 口径

- 接口上报：1254 条；实际去重拉取：1222 条；入库：**1112 条**（110 条因隐私边界未列入交付物，原文仍在 `_raw_dump.json`）
- 时间跨度：**2018-05-13 ~ 2026-12-14**
- 差的 32 条（1254 − 1222）是列表里的私密 / 仅好友 / 已删条目空档，不是抓取上限造成的
- 点赞数：`emotion_cgi_msglist_v6` 不返回点赞字段，`feeds.json` 中 `like_count` 恒为 null

## 文件

| 文件 | 用途 |
|---|---|
| `_raw_dump.json` | 原始接口响应（含隐私条目原文），备份见 `_raw_dump.before_older.json` |
| `_older_fetch.json` | 补抓段（pos 980–1254）原始响应 |
| `feeds.json` | 归一化后 1112 条结构化记录 |
| `QQ空间_内容清单.md` | 人读清单，年度分布与主题分类 |
| `_review.txt` | 快速浏览用工作文件（含被隐私排除的条目摘要） |
| `_collect.py` | 主采集 + 归一化 + 出清单，缓存命中时只重算不重抓 |
| `_merge_older.py` | 把补抓段并入 `_raw_dump.json` 后再跑 `_collect.py` |
| `_receiver.py` | 本机回传端点（见下） |

## 通路（2026-12-23 实测）

1. 文件型 cookie（`C:\Users\xyh\.rn-ops\cookies\qzone.txt`）会失效，探测 `pos=0` 也返回 `code -3000 / subcode -4001`。**失效时不要反复重试，直接走第 2 步。**
2. 让用户在豆包客户端内置浏览器里登录 `https://user.qzone.qq.com/1755098604`，用 `omni_device_use` 接管该 tab（`browser-operator` skill）。
3. 在页面内同源 `fetch` 调 `https://user.qzone.qq.com/proxy/domain/taotao.qq.com/cgi-bin/emotion_cgi_msglist_v6`，`credentials: 'include'` 自动带 cookie；`g_tk` 由 `document.cookie` 里的 `p_skey` 现场算（`h=5381; h += (h<<5)+code`）。该 `p_skey` 不在 HttpOnly 里，页面可见。
4. 数据从页面回本机：起 `_receiver.py`（127.0.0.1:18765，接收 POST、逐次从头覆盖写 `_older_fetch.json`），页面 `fetch` POST `JSON.stringify(window.__Q)`，`Content-Type: text/plain` 避免预检。
5. 合并：`python _merge_older.py` → `python _collect.py`。

## 踩过的坑

- `handle_request()` 只服务一个连接，`Test-NetConnection` 这类探活会把它消耗掉，随后页面 fetch 报 `Failed to fetch`。改用 `serve_forever()`，并且不要拿 TCP 探活确认启动。
- `_collect.py` 一旦存在 `_raw_dump.json` 就走缓存分支，不会重抓；补抓必须先把新数据并进缓存文件。
- 页面内分页请求 `replynum=0` 可显著压小响应（不拉评论），补历史段够用。
