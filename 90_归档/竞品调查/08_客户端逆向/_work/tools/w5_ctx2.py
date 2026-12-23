# -*- coding: utf-8 -*-
import io, os, re
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
MAIN = io.open(os.path.join(WORK, r"asar_A\out\main\index.js"), encoding="utf-8", errors="replace").read()

def show(kw, n=3, width=220):
    print(f"\n##### {kw} #####")
    for i in [m.start() for m in re.finditer(re.escape(kw), MAIN)][:n]:
        print("-"*80)
        print(MAIN[max(0,i-width):i+width].replace("\n"," "))

for kw in ["console.bitbrowser.net", "127.0.0.1:54345", "17321", "/mcp", "EventSource", "wss://", "WebSocket", "device-sessions", "newspic", "article-draft"]:
    show(kw)

# bitbrowser profile schema columns
print("\n##### bitbrowser_profiles CREATE #####")
i = MAIN.find("bitbrowser_profiles")
while i != -1:
    print(MAIN[max(0,i-120):i+400].replace("\n"," "))
    print("="*80)
    i = MAIN.find("bitbrowser_profiles", i+1)
