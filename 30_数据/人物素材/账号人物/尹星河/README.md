# 尹星河 Ai 虚拟版 — 采集数据集说明

- 平台：小红书
- 昵称：尹星河 Ai 虚拟版 ｜ 小红书号 `95666669420` ｜ user_id `67cc1aec000000000601e2b9`
- 主页入口 token：`ABMCum0WHHwo3uzyRHVF26IY0Bq6_ZxMwfVIi8rT59m64=`
- 采集时间：2026-12-23（主页 4,801 粉 / 关注 7 / 获赞与收藏 22,689）
- 采集方式：豆包客户端内置浏览器（`omni_device_use`, `browserId:'bib'`）扫码登录后接管，逐篇 `goto` 笔记页读 SSR `window.__INITIAL_STATE__`；不经任何第三方接口、不落 cookie 到文件
- 合规：全部为公开可见内容；不含私信、粉丝列表、真实身份与联系方式；不对外分发、不上线、不售卖

## 目录结构

```
raw/            SSR 原始件（未改写，可直接回读核对）
  profile.json                主页 SSR（含 10 条 noteCard、每篇独立 xsecToken）
  note_<noteId>.json          笔记详情 SSR（10 份，含标题/正文/时间/tagList/interactInfo/imageList/video）
manifest.json   清洗后的逐篇清单（10 条数组，字段见下）
index.csv       10 行汇总表（序号/note_id/发布日期/类型/标题/点赞/收藏/评论/转发/图片数/视频时长/口播字数/评论抓取数/链接）
notes/          每篇一份可读 markdown（01…10，编号按发布日期排序）
  正文 + 口播文字稿 + 该篇评论表
comments/       c_<noteId>.json（10 份，纯数组，共 136 条）
asr/            tasks.tsv（提交台账） + <ts>_<id>.json（原始任务结果） + <ts>_<id>.txt（带 [mm:ss] 的逐句稿）
media/video/    <ts>_<id>.mp4（11 个文件 = 8 支视频的 EF5 档 + 3 支 EF4 带音轨档 _av.mp4）
media/img/      <noteId>_NN.webp（20 张；去 imageView2 后缀取到的原图）
build_dataset.js      由 raw/ + comments/ + asr/ 重建 index.csv、notes/*.md
fetch_asr.sh          提交 ASR 任务（mediakit-cli video asr-subtitles）
run_asr.sh            轮询取回结果并写 .txt
dl.txt / dl_img.txt / dl_av.txt  当时的下载直链台账（已过期，仅作追溯）
```

## manifest.json 字段

| 字段 | 含义 |
|---|---|
| `id` / `type` | note_id / `normal`(图文) 或 `video` |
| `title` / `desc` | 标题 / 正文原文（含话题标签行） |
| `time` | 发布时间（epoch ms，已按 Asia/Shanghai 还原为日期写入 index.csv） |
| `tags` | 话题（从正文 `#` 与 tagList 合并） |
| `inter` | 点赞 / 收藏 / 评论 / 转发（采集时点活数） |
| `ip` | 笔记 IP 属地 |
| `masterUrl` | 视频直链（EF5 档；已签名、已过期） |
| `images` | 图片原图 url 列表（顺序即图序） |

## 口径与已知缺口（不要当成采集失败）

1. **评论 177 / 233**：笔记页声明 233 条，实得 177 条（2026-12-23 二次采集，登录态下点开「展开 N 条回复」后重新滚到底；首轮为 136 条）。仍有三篇没吃满——`6ae9cf5f` 42/61、`6af88cc0` 46/81、`6b19209b` 51/53（该篇二次采集只渲染出 20 条，未覆盖首轮结果，保留首轮较全的一份）。网页端没有「加载更多」按钮，滚到底即停，差额为楼中楼与风控前的懒加载缺口。凡引用评论量，写「可见 177 条，占声明 233 的 76%」，并注明采集日。
2. **EF5 档无音轨**：首轮按 stream 键序取 masterUrl，`6ae5bf2b` / `6ae9cf5f` / `6af88cc0` 三条下到的是纯视频档，probe 的 `audio_stream_meta` 全 0，ASR 报 `InvalidParameter.MissingMediaStream`；扫描 MP4 box 确认无 `soun`/`mp4a`。改用同一条 note 里另一个 **EF4（HEVC + AAC 64kbps）** 档，存为 `*_av.mp4` 后三条全部转写成功。故 video 目录里同一 note 的两个文件是不同清晰度档，不是重复。
3. **笔记计数一致**：主页计数 10 篇 = SSR noteCard 10 条 = 详情抓取 10 份，无缺口。
4. **`6b1914d3` 与 `6b19209b` 是同一支视频重发**（标题一字之差、正文为空、mp4 字节数同为 16,892,341），做数据分析时不要当两条独立内容。
5. **写「实测」时的取数点**：一切数字以本目录 `manifest.json` / `index.csv` 为唯一来源；主页粉丝/获赞是活数，随日期变化，引用须带采集日期。

## 2026-12-23 二次补采（登录态，仅补数据，不改页面）

- 主页复读：`4,802 粉 / 关注 7 / 获赞与收藏 22,689`，笔记 tab 仍为 10 篇（SSR noteCard 10 条，无第 11 篇）。首轮把右上「笔记・9」读成公开笔记数，实为**收藏**计数，此处更正。
- 逐篇 xsecToken 重取一遍存 `_probe/cards_tokens_20261223.json`（10 条，含 noteId + 带 token 的 card href）。
- 评论：`6ae9cf5f` 23→42、`6af88cc0` 24→46，合集目录由 136 条增至 177 条；原始二次采集件在 `_probe/comments_*_20261223.json`（含 declared / visible 字段），已按 `uid+正文+日期` 去重并入 `comments/c_*.json`，`index.csv` 的「评论抓取数」同步回写。
- **关注列表 7 人：未取到。** 三条路径全部撞墙——① 主页「7 关注」框点击无响应（AX 里是 `box` 不是链接）；② `/user/profile/<uid>/follow` 命中客户端路由，落 404（`noteId=follow`，页面「你访问的页面不见了」）；③ `m.xiaohongshu.com/user/profile/<uid>` 在桌面 UA 下不渲染（`window.innerHeight=0`、`document.body` 为空，JS 无法接管）。网页端不存在他人关注/粉丝列表的入口。
- **粉丝列表：未取到。** 同上，PC 端仅展示数字 `4,802`。
- 备注：二次采集末尾小红书对当前登录态弹出「请使用小红书 APP 扫码验证身份」风控页，后续页面操作即止，未尝试任何绕过。

## 重建方法

```
node build_dataset.js          # 由 raw/ + comments/ + asr/ 重算 index.csv 与 notes/*.md
bash fetch_asr.sh              # 重新提交 ASR（需 mediakit-cli 与有效直链）
```

媒体直链会过期。要重下：从 `raw/note_*.json` 取 `video.media.stream.*.masterUrl` 与 `imageList[].urlDefault`，图片原图 = 去掉 `?imageView2/...` 后缀的 url（CDN 的 `!nd_dft_...` 后缀必须保留，否则 403）。
