# -*- coding: utf-8 -*-
import io, os, re
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
MAIN = io.open(os.path.join(WORK, r"asar_A\out\main\index.js"), encoding="utf-8", errors="replace").read()

for kw in ["www.xiaohongshu.com", "www.douyin.com", "www.bilibili.com", "xhscdn.com",
           "ros-upload", "edith.xiaohongshu.com", "console.bitbrowser.net", "bitbrowser.net",
           "http://"]:
    idxs = [m.start() for m in re.finditer(re.escape(kw), MAIN)]
    print(f"\n##### {kw} ({len(idxs)}) #####")
    for i in idxs[:4]:
        print("-"*70)
        print(MAIN[max(0,i-150):i+180].replace("\n"," "))
