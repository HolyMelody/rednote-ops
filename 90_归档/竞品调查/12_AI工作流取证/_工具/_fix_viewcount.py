# -*- coding: utf-8 -*-
"""次视频播放数双口径标注：168（截图时刻）/ 169（接口回读，2026-12-23）。"""
import io

TARGETS = [
    r"D:\RedNoteOps\40_成品\人物档案\裴明亮人物档案.md",
    r"D:\RedNoteOps\40_成品\人物档案\裴明亮人物档案.html",
]
PAIRS = [
    ("播放 168 / 赞 6 / 藏 3", "播放 168（截图时刻）/ 169（接口回读）/ 赞 6 / 藏 3"),
    ("播放 168，标题与小红书", "播放 168（截图时刻）/ 169（接口回读），标题与小红书"),
]

for p in TARGETS:
    with io.open(p, encoding="utf-8") as f:
        t = f.read()
    b = t
    for old, new in PAIRS:
        t = t.replace(old, new)
    if t != b:
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print(p, "changed" if t != b else "no change")
