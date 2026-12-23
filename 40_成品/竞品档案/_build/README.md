# 竞品档案合并版 · 复跑说明

## 生成
```bash
python merge_build.py "D:\RedNoteOps\40_成品\竞品档案"                 # 本地全图版（assets/img 为 720px 原图，硬链接接自 QQ空间档案）
python thumb_build.py                                                  # 生成 320px 缩略图到 %TEMP%\archive_online\assets\img
python merge_build.py "C:\Users\xyh\tmp\archive_online" "assets/img/"   # 线上发布版
```
发布：在该目录把产物复制为 index.html，`lark-cli apps +deploy --dir . --app-id app_17mj49jm38v`
（单文件 `--file-path` 会受 200 文件引用上限限制，2011 张图必须走 `--dir`）

## 数据源
- `30_数据/人物素材/QQ空间/feeds.json`（1112 条）
- `40_成品/人物档案/裴明亮人物档案.html`、`尹星河账号分析.html`（作为 template 内联进 iframe srcdoc）
- `40_成品/QQ空间档案/assets/img/`（2011 张 720px 图）

## 结构
单文件 + hash 路由四分区：总览 / 裴明亮 / QQ空间 / 尹星河。
裴明亮与尹星河用 iframe srcdoc 隔离样式；QQ空间为服务端渲染的静态卡片 + 前端显隐筛选（保证发布爬虫能抓到 2011 张图）。
