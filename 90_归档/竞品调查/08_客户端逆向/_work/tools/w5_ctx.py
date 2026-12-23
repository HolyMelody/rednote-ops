# -*- coding: utf-8 -*-
import io, os, re
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
MAIN = io.open(os.path.join(WORK, r"asar_A\out\main\index.js"), encoding="utf-8", errors="replace").read()
REN  = io.open(os.path.join(WORK, r"asar_A\out\renderer\assets\index-DARTDyhO.js"), encoding="utf-8", errors="replace").read()

def show(src, kw, n=2, width=160):
    print(f"\n##### {kw} #####")
    idxs = [m.start() for m in re.finditer(re.escape(kw), src)][:n]
    for i in idxs:
        print("-"*80)
        print(src[max(0,i-width):i+width].replace("\n"," "))

for kw in ["粘贴", "Cookie", "Token", "token", "指纹"]:
    show(REN, kw, 3)

for kw in ["proxy", "fingerprint", "指纹", "timezone", "canvas", "extension"]:
    show(MAIN, kw, 2)

for kw in ["captcha", "slider", "滑块", "geetest", "验证码"]:
    show(MAIN, kw, 2)
