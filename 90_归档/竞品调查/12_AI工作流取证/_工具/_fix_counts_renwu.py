# -*- coding: utf-8 -*-
"""把人物档案成品里的过期计数同步到 2026-12-23 最新口径（朋友圈 59 / 对外 109 / 12 月 19 / rev 34）。"""
import io, sys

TARGETS = [
    r"D:\RedNoteOps\40_成品\人物档案\裴明亮人物档案.md",
    r"D:\RedNoteOps\40_成品\人物档案\裴明亮人物档案.html",
]

PAIRS = [
    ("58 条朋友圈高频收尾", "59 条朋友圈高频收尾"),
    ("朋友圈 58 条，6 月底起", "朋友圈 59 条，6 月底起"),
    ("revision 33", "revision 34"),
    ("108 条总表：朋友圈 58 + QQ 空间主线 50", "109 条总表：朋友圈 59 + QQ 空间主线 50"),
    ("朋友圈 58 条（2026-06-29 ~ 2026-12-22）；月度 6 月 1 / 7 月 4 / 8 月 1 / 9 月 5 / 10 月 9 / 11 月 20 / 12 月 18",
     "朋友圈 59 条（2026-06-29 ~ 2026-12-23）；月度 6 月 1 / 7 月 4 / 8 月 1 / 9 月 5 / 10 月 9 / 11 月 20 / 12 月 19"),
    ("朋友圈 2026-06-29 ~ 2026-12-22 共 58 条", "朋友圈 2026-06-29 ~ 2026-12-23 共 59 条"),
]

for path in TARGETS:
    with io.open(path, encoding="utf-8") as f:
        text = f.read()
    before = text
    hits = []
    for old, new in PAIRS:
        n = text.count(old)
        if n:
            hits.append((old[:24], n))
            text = text.replace(old, new)
    if text != before:
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    print(path, "->", hits if hits else "no change")
