# -*- coding: utf-8 -*-
"""为线上发布版生成 320px 缩略图。"""
import os, sys, time
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8")

SRC = r"D:\RedNoteOps\40_成品\竞品档案\assets\img"
DST = r"C:\Users\xyh\tmp\archive_online\assets\img"
os.makedirs(DST, exist_ok=True)
MAX = 320
Q = 72
t0 = time.time()
files = [f for f in os.listdir(SRC) if f.lower().endswith(".jpg")]
done = skip = err = 0
total = 0
for f in files:
    s = os.path.join(SRC, f)
    d = os.path.join(DST, f)
    if os.path.exists(d) and os.path.getsize(d) > 0:
        skip += 1
        total += os.path.getsize(d)
        continue
    try:
        im = Image.open(s)
        im = im.convert("RGB")
        w, h = im.size
        if max(w, h) > MAX:
            r = MAX / max(w, h)
            im = im.resize((max(1, int(w * r)), max(1, int(h * r))), Image.LANCZOS)
        im.save(d, "JPEG", quality=Q, optimize=True, progressive=True)
        done += 1
        total += os.path.getsize(d)
    except Exception as e:
        err += 1
        print("ERR", f, e)
print(f"files={len(files)} new={done} skip={skip} err={err} "
      f"MB={total/1048576:.1f} secs={int(time.time()-t0)}")
