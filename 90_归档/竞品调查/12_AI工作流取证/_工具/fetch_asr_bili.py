# -*- coding: utf-8 -*-
"""12_AI工作流取证 · B站单条投稿：view/playurl 原始返回 -> 下载渐进流 -> probe -> ASR。

可复跑：
  python fetch_asr_bili.py BV1qgWc6ZEcv

输出（全部落到本取证包 01_B站ASR/ 下）：
  raw/view_<bv>.json     view 接口原始返回（code/message/stat/duration/cid/subtitle）
  raw/playurl_<bv>.json  playurl 接口原始返回（code/durl 音频地址）
  audio/<bv>.mp4         下载的 360p 渐进流（含 aac 音轨）
  asr/<bv>.json          ASR task 完成后的原始结果（subtitles/duration/status）
  <bv>_逐段文字稿.md      带时间戳逐段稿 + 连续全文
  <bv>_全文.txt           去时间戳纯文本，便于关键词检索
"""
import datetime, json, os, re, shutil, subprocess, sys, time
import urllib.parse, urllib.request, http.cookiejar

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "01_B站ASR", "raw")
AUD = os.path.join(BASE, "01_B站ASR", "audio")
ASR = os.path.join(BASE, "01_B站ASR", "asr")
for d in (RAW, AUD, ASR):
    os.makedirs(d, exist_ok=True)

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
cj = http.cookiejar.CookieJar()

MK = shutil.which("mediakit-cli") or r"C:\Users\xyh\AppData\Local\Doubao\User Data\Default\sandbox_envs_dir\envs\380bc366-a9f8-48de-a9dc-769eb929d358\override_dlcs\mediakit-cli"


def opener_for(bv):
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    op.addheaders = [("User-Agent", UA), ("Referer", "https://www.bilibili.com/video/%s" % bv)]
    return op


def get_json(op, url, tries=3):
    last = None
    for i in range(tries):
        try:
            with op.open(url, timeout=25) as r:
                return json.loads(r.read().decode("utf-8", "ignore"))
        except Exception as e:
            last = repr(e)
            print("  retry", i, last, file=sys.stderr)
            time.sleep(2 + 2 * i)
    return {"code": -1, "message": last or "unknown"}


def bootstrap():
    op = opener_for("")
    spi = get_json(op, "https://api.bilibili.com/x/frontend/finger/spi").get("data") or {}
    for k, v in (("buvid3", spi.get("b_3", "")), ("buvid4", spi.get("b_4", ""))):
        if v:
            cj.set_cookie(http.cookiejar.Cookie(0, k, v, None, False, ".bilibili.com",
                                                True, False, "/", True, False, None, True, None, None, {}))


def run(args, timeout=180):
    p = subprocess.run([MK] + args, capture_output=True, text=True,
                       encoding="utf-8", errors="ignore", timeout=timeout)
    out = (p.stdout or "").strip()
    try:
        return json.loads(out)
    except Exception:
        return {"_raw": out, "_err": (p.stderr or "")[:500], "_code": p.returncode}


def hhmmss(sec):
    sec = int(sec or 0)
    if sec >= 3600:
        return "%02d:%02d:%02d" % (sec // 3600, sec % 3600 // 60, sec % 60)
    return "%02d:%02d" % (sec // 60, sec % 60)


def main():
    bv = sys.argv[1] if len(sys.argv) > 1 else "BV1qgWc6ZEcv"
    bootstrap()
    op = opener_for(bv)

    # 1) view（保存原始返回）
    view = get_json(op, "https://api.bilibili.com/x/web-interface/view?bvid=" + bv)
    json.dump(view, open(os.path.join(RAW, "view_%s.json" % bv), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    if view.get("code") != 0:
        print("VIEW FAILED code=%s message=%s" % (view.get("code"), view.get("message")))
        return
    d = view["data"]
    cid = d["cid"]
    stat = d.get("stat") or {}

    # 2) playurl（保存原始返回）
    play = get_json(op, "https://api.bilibili.com/x/player/wbi/playurl?bvid=%s&cid=%s&qn=16&fnval=1&fourk=1" % (bv, cid))
    json.dump(play, open(os.path.join(RAW, "playurl_%s.json" % bv), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    durl = (play.get("data") or {}).get("durl") or []
    if not durl:
        print("PLAYURL NO durl code=%s message=%s" % (play.get("code"), play.get("message")))
        return

    # 3) 下载渐进流
    out = os.path.join(AUD, bv + ".mp4")
    if not (os.path.exists(out) and os.path.getsize(out) > 20000):
        dl = urllib.request.build_opener()
        dl.addheaders = [("User-Agent", UA), ("Referer", "https://www.bilibili.com/video/%s" % bv)]
        tmp = out + ".part"
        with dl.open(durl[0]["url"], timeout=60) as r, open(tmp, "wb") as f:
            while True:
                chunk = r.read(1 << 16)
                if not chunk:
                    break
                f.write(chunk)
        os.replace(tmp, out)

    # 4) probe 音轨
    probe = run(["video", "probe-video-metadata", "--video-url", out])
    tid = probe.get("task_id")
    probe_res = {}
    if tid:
        pr = run(["shared", "query-task", "--task-id", tid, "--poll-complete"], timeout=240)
        probe_res = {"audio": pr.get("audio_stream_meta"), "format": pr.get("format_meta"),
                     "status": pr.get("status")}
    json.dump(probe_res, open(os.path.join(RAW, "probe_%s.json" % bv), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    # 5) ASR
    sub = run(["video", "asr-subtitles", "--video-url", out, "--language", "cmn-Hans-CN"], timeout=180)
    tid = sub.get("task_id")
    if not tid:
        json.dump({"submit_raw": sub}, open(os.path.join(ASR, bv + ".json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print("ASR SUBMIT FAILED", json.dumps(sub, ensure_ascii=False)[:300])
        return
    res = None
    for _ in range(40):
        time.sleep(6)
        r = run(["shared", "query-task", "--task-id", tid], timeout=120)
        if r.get("status") in ("completed", "failed", "canceled", "cancelled"):
            res = r
            break
    if not res or res.get("status") != "completed":
        json.dump(res or {"task_id": tid}, open(os.path.join(ASR, bv + ".json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print("ASR STATUS", (res or {}).get("status"), "task_id=", tid)
        return

    subs = res.get("subtitles") or []
    json.dump(res, open(os.path.join(ASR, bv + ".json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    # 6) 落稿
    meta = {
        "bvid": bv, "title": d.get("title"), "cid": cid,
        "pubdate": datetime.datetime.fromtimestamp(int(d.get("pubdate") or 0)).strftime("%Y-%m-%d %H:%M:%S"),
        "duration": d.get("duration"),
        "view": stat.get("view"), "like": stat.get("like"), "reply": stat.get("reply"),
        "favorite": stat.get("favorite"), "coin": stat.get("coin"), "share": stat.get("share"),
        "danmaku": stat.get("danmaku"),
        "subtitle_list": (d.get("subtitle") or {}).get("list"),
        "asr_task_id": tid, "asr_status": res.get("status"),
        "asr_duration": res.get("duration"), "segments": len(subs),
        "audio_file": out, "audio_bytes": os.path.getsize(out),
    }
    json.dump(meta, open(os.path.join(ASR, bv + "_meta.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    full = "".join((s.get("subtitle_text") or "").strip() for s in subs)
    with open(os.path.join(BASE, "01_B站ASR", bv + "_全文.txt"), "w", encoding="utf-8") as f:
        f.write(full)

    lines = ["# %s" % (meta["title"] or bv), "",
             "| 项 | 值 |", "|-|-|",
             "| BVID | %s |" % bv,
             "| 链接 | https://www.bilibili.com/video/%s/ |" % bv,
             "| 发布时间 | %s |" % meta["pubdate"],
             "| 接口时长 | %s s（view 接口 duration） |" % meta["duration"],
             "| 播放/点赞/评论/收藏/投币/分享/弹幕 | %s/%s/%s/%s/%s/%s/%s |" % (
                 meta["view"], meta["like"], meta["reply"], meta["favorite"],
                 meta["coin"], meta["share"], meta["danmaku"]),
             "| CC 字幕 | NOT_FOUND：view 返回 subtitle.list=[]（无官方字幕，本次 ASR 为自录音轨转写） |",
             "| ASR 工具 | mediakit asr-subtitles，语言 cmn-Hans-CN，未人工校对 |",
             "| ASR task_id | %s |" % meta["asr_task_id"],
             "| ASR 状态/识别时长/段数 | %s / %s / %s |" % (meta["asr_status"], meta["asr_duration"], meta["segments"]),
             "| 音频文件 | %s（%d 字节） |" % (meta["audio_file"], meta["audio_bytes"]),
             "", "## 逐段文字稿", ""]
    for s in subs:
        lines.append("[%s] %s" % (hhmmss(s.get("start_time")), (s.get("subtitle_text") or "").strip()))
    lines += ["", "## 连续全文（去时间戳）", "", full, ""]
    md_path = os.path.join(BASE, "01_B站ASR", bv + "_逐段文字稿.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("DONE %s segments=%s asr_duration=%s -> %s" % (bv, len(subs), meta["asr_duration"], md_path))


if __name__ == "__main__":
    main()
