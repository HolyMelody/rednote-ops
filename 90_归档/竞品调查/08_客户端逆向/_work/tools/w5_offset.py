# -*- coding: utf-8 -*-
import io, os, re, json
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
MAIN = io.open(os.path.join(WORK, r"asar_A\out\main\index.js"), encoding="utf-8", errors="replace").read()
d = json.load(io.open(os.path.join(WORK, "W5_发布工作台.json"), encoding="utf-8"))

# 1) function-name existence check
names = ["PlatformAccountLoginBindingService", "AiWorkstationClient", "KeyLicenseClient",
         "BitBrowserService", "DEFAULT_LOCK_BACKOFF_MS", "DEFAULT_ERROR_BACKOFF_MS",
         "AI_MCP_DEFAULT_PORT", "isXhsImageUploadUrl", "detectDouyinPageState",
         "detectXhsAccount", "getDouyinImageUploadRetryAttempt", "SAFE_STORAGE_PREFIX"]
for n in names:
    print(f"{n}: {MAIN.count(n)}")

# 2) offset plausibility: for each main evidence with offset, check a token from snippet within +-4000
print("\n--- offset check ---")
for ans in d["answers"]:
    for e in ans["evidence"]:
        if "index.js" not in e["file"]:
            continue
        m = re.search(r"offset\s+(\d+)", e["locator"])
        if not m:
            continue
        off = int(m.group(1))
        # token: longest quoted-ish word in snippet
        toks = [t for t in re.findall(r"[A-Za-z_][A-Za-z0-9_/.]{5,}", e["snippet"]) if not t.startswith("http")]
        near = MAIN[max(0, off-4000):off+4000]
        hits = [t for t in toks[:4] if t in near]
        print(f"{ans['q']:14s} off={off:>8d} tokens={hits}")
