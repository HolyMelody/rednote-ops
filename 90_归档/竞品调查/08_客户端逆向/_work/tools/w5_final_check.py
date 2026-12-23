# -*- coding: utf-8 -*-
import io, os, re, json
WORK = r"D:\RedNoteOps\90_归档\竞品调查\08_客户端逆向\_work"
p = os.path.join(WORK, "W5_发布工作台.json")
d = json.load(io.open(p, encoding="utf-8"))

# schema check
top = {"partition","package","answers","domains","tables","ipc_channels","risk_signals","dead_ends"}
assert set(d.keys()) == top, set(d.keys()) ^ top
for a in d["answers"]:
    assert set(a.keys()) == {"q","conclusion","confidence","evidence"}, a.keys()
    assert a["confidence"] in ("confirmed","probable","推测")
    for e in a["evidence"]:
        assert set(e.keys()) == {"file","locator","snippet"}, e.keys()
for t in d["tables"]:
    assert set(t.keys()) == {"name","columns","purpose"}, t.keys()
for x in d["domains"]:
    assert set(x.keys()) == {"host","role","evidence"}, x.keys()
for r in d["risk_signals"]:
    assert set(r.keys()) == {"platform","state","regex","locator"}, r.keys()

# md typo check
md = io.open(os.path.join(WORK, "W5_发布工作台.md"), encoding="utf-8").read()
assert "指纹指纹" not in md
print("JSON schema OK; MD bytes:", len(md.encode("utf-8")))
print("answers:", [(a["q"], a["confidence"], len(a["evidence"])) for a in d["answers"]])
print("domains:", [x["host"] for x in d["domains"]])
print("tables:", [t["name"] for t in d["tables"]])
# risk signals platforms
print("risk:", [(r["platform"], r["state"]) for r in d["risk_signals"]])
