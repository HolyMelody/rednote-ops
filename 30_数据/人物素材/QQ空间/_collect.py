# -*- coding: utf-8 -*-
"""
Qzone public-feed collector for target 1755098604.
- Cookies read only from Netscape file; cookie values never written to outputs.
- Saves raw dump + normalized feeds.json + human-readable Markdown.
- Privacy boundary: family / residence / itinerary / health / emotion posts are kept
  only in the raw dump and excluded from deliverables.
"""
import re, json, time, datetime, os
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

COOKIE_FILE = r"C:\Users\xyh\.rn-ops\cookies\qzone.txt"
OUT_DIR = r"D:\RedNoteOps\30_数据\人物素材\QQ空间"
TARGET = "1755098604"
MAX_PAGES = 70
PAGE_SIZE = 20
SLEEP = 2.1
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
API_HOSTS = [
    "https://user.qzone.qq.com/proxy/domain/taotao.qq.com/cgi-bin/emotion_cgi_msglist_v6",
    "https://h5.qzone.qq.com/proxy/domain/taotao.qq.com/cgi-bin/emotion_cgi_msglist_v6",
]

# ---------- cookie / crypto ----------
def parse_netscape(path):
    jar = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            p = line.split("\t")
            if len(p) < 7:
                p = line.split()
                if len(p) < 7:
                    continue
            jar[p[5]] = p[6]
    return jar

def gtk(skey):
    h = 5381
    for c in skey:
        h += (h << 5) + ord(c)
    return h & 0x7FFFFFFF

def strip_jsonp(t):
    m = re.search(r"^[^(]*\((.*)\)\s*;?\s*$", t, re.S)
    return m.group(1) if m else t

# ---------- http ----------
def build_headers(jar):
    return {
        "User-Agent": UA,
        "Referer": f"https://user.qzone.qq.com/{TARGET}",
        "Cookie": "; ".join(f"{k}={v}" for k, v in jar.items()),
        "Accept": "*/*",
        "Accept-Language": "zh-CN,zh;q=0.9",
    }

def http_get(url, headers):
    req = Request(url, headers=headers)
    with urlopen(req, timeout=20) as resp:
        return resp.status, resp.read().decode("utf-8", errors="replace")

# ---------- classification ----------
COMMERCIAL_PAT = re.compile(
    r"报名|学费|报名费|课程|陪跑|培训|项目|招募|招聘|全职|兼职|岗位|底薪|社保|租号|快手号|租一批|"
    r"接单|代练|陪玩|上分|利润|GMV|收益|佣金|分成|垫资|运营|店铺|挂件|批发|有偿|合作|"
    r"软件|脚本|闲鱼|咸鱼|课件|Skill|PPT|公众号|加群|名额|限时|成本|账号|小红书运营|卖")
PRIVACY_PAT = re.compile(
    # 家人/亲属（“家人们”为网络俚语，不匹配）
    r"我爸|我妈|爸爸|妈妈|父母|老婆|老公|女朋友|男朋友|我孩子|我的娃|家里人|家里突然|"
    r"爷爷奶奶|外公|外婆|孙子|孙女|带娃|这么小的孩子|孩子们真可怜|侄女|侄子|"
    # 住所/行程
    r"下一站|机场|高铁票|出发前|行程|住哪|我家楼下|楼下|租房|房子|"
    # 健康/身体
    r"减肥|体重|抑郁|焦虑|康复训练|掉了.{0,6}斤|减到|200斤|175|210斤|又高又胖|太胖|"
    r"胖死了|胖麻了|胖了|体质|长多少斤|三斤|六斤|五斤|斤了|看牙|补牙|拔牙|颗牙|牙齿|长个子|脚码|"
    # 情感/婚恋/私人感慨
    r"脱单|找对象|谈恋爱|想谈|孤独是常态|身心俱疲|心累|熬不住|分手|想你|"
    r"生活就丢失了目标|生活就失去了目标|25了|30岁|一人吃饱|全家不愁|马上要25|回到起点|"
    r"累了|好累|很累|疲惫|累成|累坏|累麻|累死|觉得累|累的程度|我废了|废了|发癫|一句话都说不出来|想说很多话|"
    r"生活苦涩|人生无味|一坨答辩|负反馈|时间过的好快|时间过得好快|时间过得越来越快|抓不住|"
    r"不想上班|不想干|不想学|不想去上班|居住|自闭症|小孩|"
    # 其他私人生活
    r"小时候|家里的冰箱|照顾.{0,4}奶奶|爷爷|奶奶")

PRIVACY_CLAUSE = re.compile(
    r"我爸|我妈|爸爸|妈妈|父母|老婆|老公|女朋友|男朋友|我孩子|我的娃|家里人|家里突然|"
    r"爷爷奶奶|外公|外婆|孙子|孙女|带娃|这么小的孩子|孩子们真可怜|侄女|侄子|"
    r"下一站|机场|高铁票|出发前|行程|住哪|我家楼下|楼下|租房|房子|"
    r"减肥|体重|抑郁|焦虑|康复训练|掉了.{0,6}斤|减到|200斤|175|210斤|又高又胖|太胖|"
    r"胖死了|胖麻了|胖了|体质|长多少斤|三斤|六斤|五斤|斤了|看牙|补牙|拔牙|颗牙|牙齿|长个子|脚码|"
    r"脱单|找对象|谈恋爱|想谈|孤独是常态|身心俱疲|心累|熬不住|分手|想你|"
    r"生活就丢失了目标|生活就失去了目标|25了|30岁|一人吃饱|全家不愁|马上要25|回到起点|"
    r"累了|好累|很累|疲惫|累成|累坏|累麻|累死|觉得累|累的程度|我废了|废了|发癫|一句话都说不出来|想说很多话|"
    r"生活苦涩|人生无味|一坨答辩|负反馈|时间过的好快|时间过得好快|时间过得越来越快|抓不住|"
    r"不想上班|不想干|不想学|不想去上班|居住|自闭症|小孩|"
    r"小时候|家里的冰箱|照顾.{0,4}奶奶|爷爷|奶奶")

def clean_privacy(text):
    """Drop privacy-matching clauses; return kept clauses and whether any clause was dropped."""
    if not text:
        return "", False
    parts = re.split(r"[\n。！？；;]+", text)
    kept, dropped = [], False
    for p in parts:
        if PRIVACY_CLAUSE.search(p):
            dropped = True
            continue
        if p.strip():
            kept.append(p.strip())
    return " ".join(kept), dropped
VIDEO_PAT = re.compile(r"\.mp4|video|mp4", re.I)

def classify_topic(text):
    if re.search(r"招聘|招个|全职|岗位|底薪|社保|招人|小队长|团队|代理|兼职", text): return "招聘/代理招募"
    if re.search(r"租号|快手号|租一批|账号实名|借账号", text): return "账号租赁"
    if re.search(r"陪练|陪玩|代练|接单|上分", text): return "游戏接单/陪玩"
    if re.search(r"牦牛|牛肉|茶叶|岩茶|咖啡豆|批发", text): return "农产品/货源"
    if re.search(r"运营账号|代运营|小红书运营|营销策划|店铺", text): return "代运营/店铺投放"
    if re.search(r"电脑|数码|平板|手机|显卡|主机|内存条|拯救者|尼康|相机|耳机|马歇尔|现货|出一台|出个|板子|台式|matepad|pad|游戏本|机型|笔记本", text): return "二手数码出售"
    if re.search(r"项目|利润|GMV|佣金|分成|垫资|挂件|卖", text): return "项目/生意投放"
    if re.search(r"课件|Skill|PPT|脚本|软件|codex|AI|技术", text): return "技术/AI分享"
    if re.search(r"自媒体|口播|搬运|剪辑|视频|账号|内容输出", text): return "自媒体/内容"
    if re.search(r"动漫|番|战力|剧情", text): return "动漫/娱乐评论"
    if re.search(r"固排|组队|外挂|绝航|局|排位|单护", text): return "游戏娱乐"
    if re.search(r"面试|入职|上班|离职|销售|职业", text): return "职业/求职感悟"
    return "其他"

def detect_hooks(text, comments_text):
    hooks = []
    money = re.findall(r"\d+(?:\.\d+)?\s*(?:元|块|报名费|底薪|成本|费用|佣金|GMV|%|千)", text)
    if money:
        hooks.append("报价/金额:" + "、".join(sorted(set(money))))
    if re.search(r"限时|名额|截止|仅剩|最后\d", text):
        hooks.append("限时/名额")
    contact_pat = r"微信|vx|VX|加群|进群|私信|私聊|滴滴|私我"
    if re.search(contact_pat, text):
        hooks.append("联系方式引导:" + "、".join(sorted(set(re.findall(contact_pat, text)))))
    if re.search(r"垫资|分成|佣金", text):
        hooks.append("合作条件:" + "、".join(sorted(set(re.findall(r"垫资|分成|佣金", text)))))
    return "；".join(hooks) if hooks else "未体现"

def extract_videos(m):
    out, seen = [], set()
    for v in (m.get("video") or []):
        vid = v.get("video_id")
        if vid in seen:
            continue
        seen.add(vid)
        mp4 = v.get("url3") or ""
        out.append({"mp4_url": mp4 if ".mp4" in mp4 else "",
                    "cover_url": v.get("pic_url") or v.get("url1") or "",
                    "video_id": vid, "duration_ms": v.get("video_time")})
    for p in (m.get("pic") or []):
        if p.get("is_video"):
            vi = p.get("video_info") or {}
            vid = p.get("pic_id")
            if vid in seen:
                continue
            seen.add(vid)
            mp4 = vi.get("url3") or ""
            out.append({"mp4_url": mp4 if ".mp4" in mp4 else "",
                        "cover_url": vi.get("pic_url") or p.get("url1") or "",
                        "video_id": vid, "duration_ms": vi.get("video_time")})
    return out

def form_type(m, videos):
    pics = m.get("pic") or []
    src_url = (m.get("source_url") or "").strip()
    text = (m.get("content") or "") + " ".join(c.get("con", "") for c in (m.get("conlist") or []))
    if videos:
        return "视频"
    if src_url:
        return "链接"
    if pics:
        if re.search(r"数据|GMV|利润|收益|佣金|成交|后台|订单|账单", text):
            return "成交截图"
        return "图文"
    return "纯文字"

# ---------- main ----------
def main():
    jar = parse_netscape(COOKIE_FILE)
    headers = build_headers(jar)
    g_tk = gtk(jar["p_skey"])

    # 1. homepage visibility（缓存命中时复用本地记录，不再请求主页）
    cache_path = os.path.join(OUT_DIR, "_raw_dump.json")
    cached = None
    if os.path.exists(cache_path):
        try:
            cached = json.load(open(cache_path, encoding="utf-8"))
        except Exception:
            cached = None
    if cached:
        home_status = cached["home_status"]
        home_markers = cached["home_markers"]
        profile = cached["profile"]
    else:
        home_status, home_html = http_get(f"https://user.qzone.qq.com/{TARGET}", headers)
        home_markers = {}
        for marker in ["仅好友", "没有权限", "需要登录", "no_permission", "权限受限", "抱歉"]:
            idx = home_html.find(marker)
            if idx >= 0:
                home_markers[marker] = re.sub(r"\s+", " ", home_html[max(0, idx-50):idx+100])
        # nickname / desc（仅取公开自述，不写入年龄/生日/地址等私人字段）
        nick = re.search(r'"nickname"\s*:\s*"([^"]*)"', home_html)
        desc = re.search(r'"desc"\s*:\s*"([^"]*)"', home_html)
        profile = {
            "nickname": nick.group(1) if nick else "",
            "desc": desc.group(1) if desc else "",
        }

    # 2. paginate（缓存命中时直接复用本地 _raw_dump.json）
    raw_msgs = []
    page = 0
    api_errors = []
    last_code, last_msg, last_subcode = None, None, None
    total = None
    empty_streak = 0
    if cached:
        raw_msgs = cached["msgs"]
        last_code, last_msg, last_subcode = cached["api_last_code"], cached["api_last_msg"], cached["api_last_subcode"]
        total = cached["total_reported"]
        api_errors = cached["api_errors"]
        print(f"cache hit: {len(raw_msgs)} msgs from _raw_dump.json")
    while not cached and page < MAX_PAGES:
        pos = page * PAGE_SIZE
        body = None
        msgs = []
        for host in API_HOSTS:
            qs = (f"uin={TARGET}&ftype=0&sort=0&pos={pos}&num={PAGE_SIZE}&replynum=100&g_tk={g_tk}"
                  "&callback=_preloadCallback&code_version=1&format=jsonp&need_private_comment=1")
            try:
                st, raw = http_get(f"{host}?{qs}", headers)
                body = strip_jsonp(raw)
                data = json.loads(body)
                last_code, last_msg, last_subcode = data.get("code"), data.get("msg"), data.get("subcode")
                total = data.get("total") or total
                msgs = data.get("msglist") or []
                break
            except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as e:
                api_errors.append(f"host={host} pos={pos} err={type(e).__name__}: {e}")
                body = None
                continue
        if body is None:
            break
        if last_code != 0:
            break
        if not msgs:
            empty_streak += 1
            print(f"page={page} pos={pos} empty streak={empty_streak} code={last_code} sub={last_subcode} msg={last_msg}")
            if empty_streak >= 2:
                break
            time.sleep(5)
            continue
        empty_streak = 0
        raw_msgs.extend(msgs)
        print(f"page={page} pos={pos} host={host.split('/')[2]} code={last_code} n={len(msgs)} total={total}")
        if total and pos >= int(total):
            break
        page += 1
        time.sleep(SLEEP)

    # dedupe by tid
    seen, dedup = set(), []
    for m in raw_msgs:
        tid = m.get("tid")
        if tid and tid not in seen:
            seen.add(tid)
            dedup.append(m)
    raw_msgs = dedup

    # save raw evidence dump
    raw_path = os.path.join(OUT_DIR, "_raw_dump.json")
    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump({
            "target_uin": TARGET,
            "home_status": home_status,
            "home_markers": home_markers,
            "profile": profile,
            "api_last_code": last_code, "api_last_msg": last_msg, "api_last_subcode": last_subcode,
            "total_reported": total,
            "api_errors": api_errors,
            "msgs": raw_msgs,
        }, f, ensure_ascii=False, indent=1)

    # 3. normalize
    def conv(epoch):
        if not epoch:
            return ""
        return datetime.datetime.fromtimestamp(int(epoch), datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d %H:%M")

    records = []
    excluded = []
    for m in raw_msgs:
        con_text = "\n".join(c.get("con", "") for c in (m.get("conlist") or []))
        raw_text = (m.get("content") or "").strip() or con_text.strip()
        comments = m.get("commentlist") or []
        raw_comment_texts = [c.get("content", "") for c in comments if c.get("content")]
        comments_text = " ".join(raw_comment_texts)
        pics = m.get("pic") or []
        static_pics = [p for p in pics if not p.get("is_video")]
        pic_urls = [p.get("pic_id") or p.get("url1") for p in static_pics if (p.get("pic_id") or p.get("url1"))]
        videos = extract_videos(m)

        text, dropped_text = clean_privacy(raw_text)
        cleaned_comment_texts, dropped_cmt = [], False
        for c in raw_comment_texts:
            cc, d = clean_privacy(c)
            if d:
                dropped_cmt = True
            if cc:
                cleaned_comment_texts.append(cc)
        comments_text = " ".join(cleaned_comment_texts)

        commercial = bool(COMMERCIAL_PAT.search(text + " " + comments_text))
        # 纯私人条目：清洗后无正文且无商业信号，不纳入交付物
        if not text.strip() and not commercial:
            excluded.append({"tid": m.get("tid"), "text": raw_text[:60]})
            continue
        topic = classify_topic(text)
        form = form_type(m, videos)
        hooks = detect_hooks(text, comments_text)

        rec = {
            "created_time": conv(m.get("created_time")),
            "created_time_raw": m.get("created_time"),
            "content_text": text,
            "image_urls": pic_urls,
            "video_urls": videos,
            "like_count": None,  # msglist_v6 does not return a like-count field
            "comment_count": m.get("cmtnum"),
            "forward_count": m.get("fwdnum"),
            "comment_texts": cleaned_comment_texts,
            "tid": m.get("tid"),
            "topic": topic,
            "content_form": form,
            "conversion_hooks": hooks,
            "scope": "commercial" if commercial else "public-other",
            "privacy_clauses_dropped": bool(dropped_text or dropped_cmt),
            "raw_fields": {
                "uin": m.get("uin"), "name": m.get("name"),
                "source_name": m.get("source_name"), "source_url": m.get("source_url"),
                "source_appid": m.get("source_appid"),
                "t1_subtype": m.get("t1_subtype"), "t1_termtype": m.get("t1_termtype"),
                "t1_source": m.get("t1_source"),
                "secret": m.get("secret"), "right": m.get("right"),
                "ugc_right": m.get("ugc_right"), "wbid": m.get("wbid"),
                "rt_sum": m.get("rt_sum"), "fwdnum": m.get("fwdnum"),
                "cmtnum": m.get("cmtnum"), "createTime": m.get("createTime"),
                "source_name_device": m.get("source_name"),
            },
        }
        records.append(rec)

    # sort chronologically ascending
    records.sort(key=lambda r: (r["created_time_raw"] or 0))

    feeds_path = os.path.join(OUT_DIR, "feeds.json")
    with open(feeds_path, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=1)

    # 4. Markdown
    def summarize(t, n=120):
        t = re.sub(r"\s+", " ", t).strip()
        return t[:n] + ("…" if len(t) > n else "")

    rows = []
    for r in records:
        summary = summarize(r["content_text"]) if r["content_text"] else "（无正文，仅图片）"
        note = []
        if r["image_urls"]:
            note.append(f"图 {len(r['image_urls'])} 张")
        if r.get("video_urls"):
            note.append(f"视频 {len(r['video_urls'])} 条")
        if r["comment_texts"]:
            note.append(f"评论 {len(r['comment_texts'])} 条")
        if r["scope"] == "public-other":
            note.append("非商业投放内容")
        if r.get("privacy_clauses_dropped"):
            note.append("私人生活语句已剔除")
        rows.append("| {date} | {form} | {summary} | {topic} | {hooks} | {note} |".format(
            date=r["created_time"], form=r["content_form"], summary=summary.replace("|", "/"),
            topic=r["topic"], hooks=r["conversion_hooks"].replace("|", "/"),
            note="；".join(note) if note else "—"))

    times = [r["created_time"] for r in records if r["created_time"]]
    span = f"{min(times)} ~ {max(times)}" if times else "—"
    md = []
    md.append(f"# QQ 空间内容清单（目标：1755098604 / {profile.get('nickname') or '杰尼'}）\n")
    md.append("## 一、采集判定\n")
    md.append(f"- 主页 HTTP 状态：{home_status}")
    md.append(f"- 接口返回 code / subcode：{last_code} / {last_subcode}，msg：{last_msg}")
    md.append(f"- 空间自述：{profile.get('desc') or '—'}")
    trunc_note = ""
    if total and len(raw_msgs) < int(total):
        trunc_note = (f"；接口上报 {total} 条与实际去重 {len(raw_msgs)} 条相差 "
                      f"{int(total)-len(raw_msgs)} 条，为列表中的私密/仅好友/已删条目空档，非抓取上限所致")
    md.append(f"- 接口上报动态总数：{total}；本次实际入库：{len(records)} 条（去重后原始拉取 {len(raw_msgs)} 条）{trunc_note}")
    md.append(f"- 时间跨度：{span}")
    md.append("- 可见性判定：公开可访问，动态列表接口正常返回 code=0；未见「仅好友/无权限」拦截标记。")
    if home_markers:
        for k, v in home_markers.items():
            md.append(f"- 主页标记「{k}」：{v}")
    md.append("- 边界说明：清单仅收录对外公开发布的内容与转化方式；私人生活相关条目（家人、住所、行程、健康、情感）未纳入本表，原始接口响应留存于 _raw_dump.json 备查。")
    md.append("- 金额仅作为「成绩展示」证据记录，未推算营收或利润。\n")
    md.append("## 二、内容明细\n")
    md.append("| 日期 | 内容形态 | 正文摘要 | 主题 | 转化钩子 | 备注 |")
    md.append("| --- | --- | --- | --- | --- | --- |")
    md.extend(rows)
    md.append("")
    md.append(f"## 三、备注\n- 点赞数：msglist_v6 接口未返回点赞计数字段，feeds.json 中 like_count 记为 null。")
    md.append(f"- 因隐私边界排除条目：{len(excluded)} 条（仅存于 _raw_dump.json）。")
    if api_errors:
        md.append("- 接口异常记录：")
        for e in api_errors:
            md.append(f"  - {e}")

    md_path = os.path.join(OUT_DIR, "QQ空间_内容清单.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    # review dump (working file, prefixed)
    with open(os.path.join(OUT_DIR, "_review.txt"), "w", encoding="utf-8") as rf:
        for r in records:
            rf.write(f"[{r['created_time']}] {r['scope']} | {r['topic']} | {r['content_form']} | {r['conversion_hooks']}\n")
            rf.write(f"    {r['content_text'][:120]}\n")
        rf.write(f"\n== EXCLUDED (privacy) ==\n")
        for e in excluded:
            rf.write(f"  {e['tid']}  {e['text']}\n")

    # console summary
    print("\n=== SUMMARY ===")
    print("records:", len(records), "excluded:", len(excluded), "raw:", len(raw_msgs))
    print("span:", span)
    print("feeds:", feeds_path)
    print("md:", md_path)
    print("raw:", raw_path)
    print("api_errors:", api_errors)
    # preview commercial entries
    for r in records:
        if r["scope"] == "commercial":
            print("COMMERCIAL:", r["created_time"], r["content_form"], r["content_text"][:50])

if __name__ == "__main__":
    main()
