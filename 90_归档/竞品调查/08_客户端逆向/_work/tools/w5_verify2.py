# -*- coding: utf-8 -*-
import io, os, re
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
MAIN = io.open(os.path.join(WORK, r"asar_A\out\main\index.js"), encoding="utf-8", errors="replace").read()
REN  = io.open(os.path.join(WORK, r"asar_A\out\renderer\assets\index-DARTDyhO.js"), encoding="utf-8", errors="replace").read()

print("=== renderer liuliangfeng refs ===")
for m in re.finditer(r"[A-Za-z0-9.-]*liuliangfeng\.com", REN):
    print(m.start(), m.group(0))
print("renderer ai.liuliangfeng.com:", REN.count("ai.liuliangfeng.com"))
print("renderer key.liuliangfeng.com:", REN.count("key.liuliangfeng.com"))

print("\n=== main counts ===")
for kw in ["prompt", "model", "dailyLimit", "maxPerDay", "每日", "每天", "jitter", "代理", "指纹", "extension", "采集", "插件", "账号池", "accountPool", "syncAccounts"]:
    print(kw, MAIN.count(kw))

i = MAIN.find("getDouyinImageUploadRetryAttempt")
print("\ngetDouyinImageUploadRetryAttempt @", i)
print(MAIN[i-120:i+420].replace("\n"," "))

# prompt context sample
p = MAIN.find("prompts/list")
print("\nprompts/list @", p, MAIN[p-100:p+160].replace("\n"," "))
