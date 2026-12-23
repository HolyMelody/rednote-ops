# -*- coding: utf-8 -*-
"""B站视频批量转写：下载 -> 探测音轨 -> ASR -> 落 md + json。

用法:
  python bili_batch.py --tag batchA --bvids BV1htU5zcEMW,BV1sUg36vEYt
  python bili_batch.py --tag batchA --listfile D:\\...\\batchA.txt
"""
import argparse, datetime, json, os, re, shutil, subprocess, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bili_dl

ROOT = r"D:\RedNoteOps\30_数据\人物素材"
OUT_MD = os.path.join(ROOT, "视频文字稿", "B站")
RAW_ASR = os.path.join(ROOT, "_raw", "asr")
for d in (OUT_MD, RAW_ASR):
    os.makedirs(d, exist_ok=True)

MK = shutil.which("mediakit-cli") or r"C:\Users\xyh\AppData\Local\Doubao\User Data\Default\sandbox_envs_dir\envs\380bc366-a9f8-48de-a9dc-769eb929d358\override_dlcs\mediakit-cli"

def run(args, timeout=180):
    p = subprocess.run([MK] + args, capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=timeout)
    out = (p.stdout or "").strip()
    try:
        return json.loads(out)
    except Exception:
        return {"_raw": out, "_err": (p.stderr or "")[:500], "_code": p.returncode}

def safe_name(s, limit=60):
    s = re.sub(r'[\\/:*?"<>|\r\n\t]', "_", s).strip()
    s = re.sub(r"\s+", " ", s)
    return s[:limit].rstrip("._ ")

def hhmmss(sec):
    sec = int(sec or 0)
    return "%02d:%02d:%02d" % (sec // 3600, sec % 3600 // 60, sec % 60) if sec >= 3600 else "%02d:%02d" % (sec // 60, sec % 60)

def stamp(t):
    return datetime.datetime.fromtimestamp(int(t)).strftime("%Y-%m-%d")

def one(bv):
    """返回 dict 结果"""
    d, path = bili_dl.fetch(bv)
    stat = d.get("stat") or {}
    meta = {
        "bvid": bv, "title": d.get("title"), "desc": (d.get("desc") or "").strip(),
        "pubdate": stamp(d.get("pubdate") or 0), "duration": d.get("duration"),
        "view": stat.get("view"), "like": stat.get("like"), "reply": stat.get("reply"),
        "favorite": stat.get("favorite"), "danmaku": stat.get("danmaku"),
        "url": "https://www.bilibili.com/video/" + bv,
        "cid": d.get("cid"),
    }
    # 1) 探测音轨
    probe = run(["video", "probe-video-metadata", "--video-url", path])
    tid = probe.get("task_id")
    audio_ok = False
    if tid:
        pr = run(["shared", "query-task", "--task-id", tid, "--poll-complete"], timeout=240)
        audio_ok = bool(pr.get("audio_stream_meta"))
        meta["probe"] = {"audio": pr.get("audio_stream_meta"), "format": pr.get("format_meta")}
    if not audio_ok:
        meta["status"] = "no-audio"
        return meta
    # 2) ASR
    sub = run(["video", "asr-subtitles", "--video-url", path, "--language", "cmn-Hans-CN"], timeout=180)
    tid = sub.get("task_id")
    if not tid:
        meta["status"] = "submit-failed"; meta["submit_raw"] = sub; return meta
    res = None
    for i in range(40):
        time.sleep(6)
        r = run(["shared", "query-task", "--task-id", tid], timeout=120)
        st = r.get("status")
        if st in ("completed", "failed", "canceled", "cancelled"):
            res = r; break
    if not res or res.get("status") != "completed":
        meta["status"] = "asr-" + str((res or {}).get("status")); meta["task_id"] = tid; return meta
    subs = res.get("subtitles") or []
    meta["status"] = "ok"
    meta["asr_duration"] = res.get("duration")
    meta["segments"] = len(subs)
    meta["task_id"] = tid
    json.dump(res, open(os.path.join(RAW_ASR, bv + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # 3) 落 md
    lines = ["# " + (meta["title"] or bv), "",
             "| 项 | 值 |", "|-|-|",
             "| 平台 | B站 · 热心的裴同学（UID 125931368） |",
             "| 链接 | %s |" % meta["url"],
             "| 发布时间 | %s |" % meta["pubdate"],
             "| 时长 | %s |" % hhmmss(meta["duration"]),
             "| 播放 / 点赞 / 评论 / 收藏 / 弹幕 | %s / %s / %s / %s / %s |" % (meta["view"], meta["like"], meta["reply"], meta["favorite"], meta["danmaku"]),
             "| 抓取方式 | 官方 web 接口 view + playurl（360p 渐进流，实测含 aac 音轨） |",
             "| 转写工具 | mediakit asr-subtitles（cmn-Hans-CN，自动断句，未人工校对） |",
             "| 转写时间 | %s |" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
             ""]
    if meta.get("desc"):
        lines += ["## 原视频简介（原文）", "", meta["desc"], ""]
    lines += ["## 逐段文字稿", ""]
    for s in subs:
        lines.append("[%s] %s" % (hhmmss(s.get("start_time")), (s.get("subtitle_text") or "").strip()))
    lines += ["", "## 连续文本（去时间戳，便于检索与引用）", "", "".join((s.get("subtitle_text") or "").strip() for s in subs), ""]
    fn = "%s-%s.md" % (meta["pubdate"], safe_name(meta["title"] or bv))
    with open(os.path.join(OUT_MD, fn), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    meta["md"] = os.path.join(OUT_MD, fn)
    return meta

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--bvids", default="")
    ap.add_argument("--listfile", default="")
    a = ap.parse_args()
    bvs = [x.strip() for x in (a.bvids or "").split(",") if x.strip()]
    if a.listfile:
        bvs += [x.strip() for x in open(a.listfile, encoding="utf-8").read().split() if x.strip()]
    bili_dl.bootstrap()
    done = []
    for i, bv in enumerate(bvs, 1):
        print("[%d/%d] %s ..." % (i, len(bvs), bv), flush=True)
        try:
            m = one(bv)
        except Exception as e:
            m = {"bvid": bv, "status": "error", "error": repr(e)}
        print("   ->", m.get("status"), m.get("title", "")[:40], m.get("md", ""), flush=True)
        done.append(m)
    out = os.path.join(RAW_ASR, "batch_%s.json" % a.tag)
    json.dump(done, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ok = sum(1 for m in done if m.get("status") == "ok")
    print("DONE %d/%d ok -> %s" % (ok, len(done), out))

if __name__ == "__main__":
    main()
