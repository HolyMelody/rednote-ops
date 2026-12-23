# -*- coding: utf-8 -*-
import json, os, shutil, csv, datetime

BASE = r"D:\RedNoteOps\30_数据\人物素材\账号人物"
P = os.path.join(BASE, "裴同学聊AI")
DEST = os.path.join(BASE, "裴明亮")
ARCH = r"D:\RedNoteOps\90_归档\竞品调查\04_小红书\_抓取\notes_detail"

os.makedirs(os.path.join(DEST, "raw"), exist_ok=True)
os.makedirs(os.path.join(DEST, "comments"), exist_ok=True)
os.makedirs(os.path.join(DEST, "_probe"), exist_ok=True)

cards = json.load(open(os.path.join(P, "_probe", "cards79_tokens_20261223.json"), encoding="utf-8"))
order = [c["noteId"] for c in cards["cards"]]
tok = {c["noteId"]: c.get("xsecToken") for c in cards["cards"]}

notes = {}
src_new = os.path.join(P, "raw")
for f in os.listdir(src_new):
    if f.startswith("note_") and f.endswith(".json"):
        d = json.load(open(os.path.join(src_new, f), encoding="utf-8"))
        notes[d.get("noteId")] = d
copied = 0
if os.path.isdir(ARCH):
    for f in os.listdir(ARCH):
        if not f.endswith(".json"):
            continue
        try:
            st = json.load(open(os.path.join(ARCH, f), encoding="utf-8"))
            m = (st.get("note") or {}).get("noteDetailMap") or {}
            for nid, v in m.items():
                nn = (v or {}).get("note")
                if nn and nn.get("noteId") and nn["noteId"] not in notes:
                    notes[nn["noteId"]] = nn
                    copied += 1
        except Exception as e:
            print("skip", f, e)

# 写入 raw（统一）
for nid, d in notes.items():
    json.dump(d, open(os.path.join(DEST, "raw", "note_%s.json" % nid), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

def ts_to_date(ms):
    if not ms:
        return ""
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d")

manifest = []
rows = []
n = 0
for nid in order:
    d = notes.get(nid)
    if not d:
        continue
    n += 1
    it = d.get("interactInfo") or {}
    vid = d.get("video") or {}
    dur = ""
    try:
        c = vid.get("capa", {}).get("duration")
        if c:
            dur = int(c)
    except Exception:
        pass
    imgs = d.get("imageList") or []
    typ = "video" if d.get("type") == "video" else "normal"
    tags = [t.get("name") for t in (d.get("tagList") or []) if t.get("name")]
    manifest.append({
        "id": nid,
        "type": typ,
        "title": d.get("title") or "",
        "time": d.get("time"),
        "desc": d.get("desc") or "",
        "tags": tags,
        "inter": {
            "likes": it.get("likedCount", ""),
            "collects": it.get("collectedCount", ""),
            "comments": it.get("commentCount", ""),
            "shares": it.get("shareCount", ""),
        },
        "ip": (d.get("ipLocation") or ""),
    })
    rows.append([
        n, nid, ts_to_date(d.get("time")), "视频" if typ == "video" else "图文",
        (d.get("title") or "").replace("\n", " "),
        it.get("likedCount", ""), it.get("collectedCount", ""), it.get("commentCount", ""),
        it.get("shareCount", ""), len(imgs), dur, "", 0,
        "https://www.xiaohongshu.com/explore/" + nid,
    ])

rows.sort(key=lambda r: r[2], reverse=True)
for i, r in enumerate(rows, 1):
    r[0] = i

json.dump(manifest, open(os.path.join(DEST, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

with open(os.path.join(DEST, "index.csv"), "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["序号", "note_id", "发布日期", "类型", "标题", "点赞", "收藏", "评论", "转发",
                "图片数", "视频时长(秒)", "口播字数", "评论抓取数", "链接"])
    w.writerows(rows)

# 搬运 probe 证据
for f in ["cards79_tokens_20261223.json", "fav_raw_20261223.json", "missing49.json"]:
    s = os.path.join(P, "_probe", f)
    if os.path.exists(s):
        shutil.copy2(s, os.path.join(DEST, "_probe", f))

print("raw_files", len(os.listdir(os.path.join(DEST, "raw"))))
print("manifest", len(manifest), "index_rows", len(rows), "copied_from_archive", copied)
print("date_range", rows[-1][2], rows[0][2])
durs = [r[10] for r in rows if r[10] != ""]
print("video_count", len(durs), "dur_sum", sum(durs))
