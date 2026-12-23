# -*- coding: utf-8 -*-
import io, os, re, json
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
MAIN = io.open(os.path.join(WORK, r"asar_A\out\main\index.js"), encoding="utf-8", errors="replace").read()
d = json.load(io.open(os.path.join(WORK, "W5_发布工作台.json"), encoding="utf-8")) if False else None

# build fresh from build module source? Instead parse current JSON after regen later. Here hardcode token map from locators.
checks = [
 ("login#2", 991300, "startLoginBinding"),
 ("login#3", 993596, "已打开"),
 ("login#4", 969018, "collectReadonlyFacts"),
 ("login#6", 169395, "SAFE_STORAGE_PREFIX"),
 ("login#6b", 172440, "PLAINTEXT_FALLBACK_PREFIX"),
 ("login#6c", 1052342, "desktopSessionTokenEncrypted"),
 ("pub#1", 271529, "/browser/list"),
 ("pub#1b", 271658, "/browser/open"),
 ("pub#1c", 271782, "/browser/ports"),
 ("pub#3", 614753, "WebSocketCtor"),
 ("pub#4a", 554588, "Page.navigate"),
 ("pub#4b", 562120, "DOM.setFileInputFiles"),
 ("pub#4c", 578041, "Input.insertText"),
 ("pub#4d", 592662, "Runtime.evaluate"),
 ("pub#5", 353181, "XHS_CREATOR_HOME_URL"),
 ("pub#6", 345633, "DOUYIN_CREATOR_HOME_URL"),
 ("pub#7", 357850, "BILIBILI_DYNAMIC_URL"),
 ("pub#8", 915155, "query_transcode"),
 ("pub#9", 619422, "isXhsImageUploadUrl"),
 ("pub#10", 1047000, "article-draft-jobs"),
 ("iso#2", 1539325, "globalConcurrency"),
 ("iso#5", 654361, "getImageData"),
 ("iso#6", 284617, "updateOpenResult"),
 ("rate#1", 1307305, "DEFAULT_LOCK_BACKOFF_MS"),
 ("rate#2", 559231, "waitForExpression"),
 ("rate#3", 577861, "insertText"),
 ("rate#4", 343803, "detectDouyinPageState"),
 ("rate#5", 351968, "verify_required"),
 ("rate#6", 622266, "geetest_panel"),
 ("rate#7", 1036090, "retryTarget"),
 ("dedup#1", 498729, "flatten"),
 ("dedup#2", 1504182, "renderWechatInlineImageJpeg"),
 ("dedup#4", 1314391, "BILIBILI_TAGS_INVALID"),
 ("be#1", 1729082, "KEY_LICENSE_DEFAULT_BASE_URL"),
 ("be#2", 78346, "AI_WORKSTATION_DEFAULT_BASE_URL"),
 ("be#3", 1044610, "device-sessions/start"),
]
for label, off, tok in checks:
    idxs = [m.start() for m in re.finditer(re.escape(tok), MAIN)]
    if not idxs:
        print(f"{label:10s} cited={off:>8d}  TOKEN NOT FOUND: {tok}")
        continue
    nearest = min(idxs, key=lambda x: abs(x-off))
    delta = nearest - off
    flag = "OK" if abs(delta) <= 3000 else "*** OFF ***"
    print(f"{label:10s} cited={off:>8d} nearest={nearest:>8d} delta={delta:>+7d} {flag}  {tok}")
