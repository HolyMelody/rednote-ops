# -*- coding: utf-8 -*-
import io, os, re
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
MAIN = io.open(os.path.join(WORK, r"asar_A\out\main\index.js"), encoding="utf-8", errors="replace").read()
for tok in ["device-sessions/${encodeURIComponent(deviceCode)}", "device-sessions/revoke",
            "wechat-official/accounts", "newspic-draft-jobs", "wechat-official/auth/start", "/api/desktop/assets"]:
    idxs = [m.start() for m in re.finditer(re.escape(tok), MAIN)]
    print(tok, idxs)
