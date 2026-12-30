# -*- coding: utf-8 -*-
"""文案过闸门（C 合规 + B 事实口径的机器可判部分）。

对应 `10_规范/00_判定指标.md` 的四类规则，本工具只判其中「机器能判」的那部分：
  C 合规：承诺性表述（广告法 24 条 / DOC-003 #15）、导流元素六场景（#17）、
          AI 标识（#16）、不可售形态（#3）、错放类目（#5）、主体口径错（#6）、
          机构原创性信号（#13）、真题原卷（#12）。
  B 事实：政策原文引用是否标了出处（#14 的内控口径）。
  不判：A 版式（要看渲染结果，归 `audit_site_rules.py` / `check_preview.cjs`）、
        D 商业（要读对标库人工拍板，见 00 §1）。

用法：
    python -B -X utf8 20_系统/check_copy_gate.py --file 草稿.md
    python -B -X utf8 20_系统/check_copy_gate.py --file 草稿.md --title "标题" --form 模板 --ai used --ai-declared
    python -B -X utf8 20_系统/check_copy_gate.py --file 草稿.md --no-ledger   # 不写判定台账
    python -B -X utf8 20_系统/check_copy_gate.py --selftest                 # 跑内置三例

输出：逐项 PASS/FAIL/WARN + 行号 + 依据；末尾给判定（可发 / 待改 / 不出片）。
退出码：0 可发；1 待改（只有 WARN）；2 不出片（有 FAIL）；3 参数/文件错。
台账：`10_规范/判定台账.csv`（只追加，字段按 00 §4）。
"""
import argparse
import csv
import io
import os
import re
import sys
import time
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDLIST = os.path.join(ROOT, "10_规范", "禁用词表.txt")
LEDGER = os.path.join(ROOT, "10_规范", "判定台账.csv")
RULE_VER = "gate-v1.2（00_判定指标 v1 + DOC-003 rev45；否定义、自查表与表格跨格豁免）"

LEDGER_FIELDS = ["judgment_id", "biz_id", "ts", "rule_ver", "A", "B", "C", "D",
                 "score", "verdict", "detail", "actor", "evidence"]

# —— 规则表：每项 = (编号, 名称, 严重度, 判据说明, 依据, 正则列表, 反例豁免正则) ——
RULES = [
    ("C1", "承诺性表述", "fail",
     "教育培训广告不得对通过考试/获证/效果作保证性承诺",
     "广告法第二十四条；DOC-003 #15；R6 §4",
     [r"保过", r"包过", r"必过", r"100\s*%\s*通过", r"百分百通过", r"一次通过",
      r"上岸率", r"通过率", r"不过退费", r"包上岸", r"保上岸", r"命题人参与",
      r"内部渠道", r"真题泄露", r"押题必中", r"原题命中", r"保证提分", r"保分",
      r"稳赚", r"躺赚", r"月入过万", r"月入十万", r"日入过千"],
     [r"不做.{0,12}承诺", r"不得.{0,12}承诺", r"禁止.{0,12}承诺", r"违(规|反).{0,12}承诺"]),

    ("C2", "站外导流元素", "fail",
     "主页/群聊/笔记/直播/商品/私聊任一节点出现联系方式、外链、二维码均属导流",
     "DOC-003 #17；R1-F8/F9/F10；规则页 rule/detail/17/119931",
     [r"微信号", r"加微信", r"加\s*[vV微]", r"私信我", r"私我", r"威信", r"薇信",
      r"[\w.+-]+@[\w-]+\.[\w.]{2,}", r"1[3-9]\d{9}",
      r"https?://", r"www\.", r"二维码", r"扫码", r"公众号", r"企鹅号",
      r"扣扣|QQ\s*群|群号", r"小程序(名|搜索)", r"主页\s*[vV]",
      r"见评论区|评论区第一条|dd\s*我|扣\s*1"],
     [r"不(许|得|要|能).{0,10}(导流|联系方式|外链|二维码)"]),

    ("C3", "不可售形态", "fail",
     "成套教材/电子书合集、真题原卷扫描件、机构讲义原版不属可售形态",
     "DOC-003 #3；R6 §1；R7 §7.2",
     [r"真题原卷", r"原卷扫描", r"扫描件", r"机构讲义原版", r"讲义原版",
      r"成套教材", r"电子书合集", r"全集打包"],
     []),

    ("C4", "错放类目（卖课）", "fail",
     "课程/训练营/录播/答疑陪跑属教育培训类目，个人店无法满足资质",
     "DOC-003 #1；R2-F37/F37b；规则页 rule/detail/26/807",
     [r"训练营", r"录播课", r"视频课", r"直播课", r"答疑陪跑", r"陪跑",
      r"带练", r"一对一辅导", r"1\s*对\s*1\s*辅导", r"全程督学"],
     [r"不(做|卖|含).{0,8}(课程|训练营|录播)"]),

    ("C5", "主体口径错", "fail",
     "云南事业单位联考考职测+综应，无独立公基科目",
     "DOC-003 #6；R7 §2.1/§2.5",
     [r"云南(省)?事业单位(联考)?公基", r"云南省?公基"],
     []),

    ("C6", "AI 标识未声明", "fail",
     "AI 生成或经 AI 润色的图文发布须勾选「笔记含 AI 合成内容」",
     "DOC-003 #16；标识办法第十条（2025-09-01 施行）",
     [], []),

    ("B1", "政策原文引用未标出处", "warn",
     "引政策/大纲原文须标文件全称+发布机关+发布日期，单卡合计 ≤80 字",
     "DOC-003 #14；R6 §1.1（内控阈值，非法条明文）",
     [], []),

    ("B2", "机构名/机构讲义痕迹", "warn",
     "机构自编题、讲义、解析、口诀未取得书面授权不得进成品",
     "DOC-003 #13；著作权法第十五条；（2019）粤03民再171号",
     [r"粉笔", r"中公", r"华图", r"腰果", r"步知", r"半月谈", r"机构(内部)?讲义",
      r"独家口诀", r"名师解析"],
     [r"不(用|抄|搬).{0,10}(机构|口诀)"]),

    ("B3", "标题长度", "warn",
     "小红书标题上限 20 字（超出会被截断，实测口径）",
     "站内发布页字段限制；DOC-003 排版章",
     [], []),

    ("B4", "疑似真人/受益者证言", "warn",
     "删除承诺与受益者证言背书（F-4 止损动作）",
     "DOC-003 第 12 章 F-4",
     [r"学员反馈", r"上岸学员", r"真实案例(证明|显示)", r"亲测有效", r"我靠它"],
     []),
]
RULE_INFO = {r[0]: r for r in RULES}


def load_wordlist():
    """把 10_规范/禁用词表.txt 的承诺/导流/红线类词并进 C1/C2，避免两处词表打架。"""
    extra = {"C1": [], "C2": []}
    if not os.path.exists(WORDLIST):
        return extra
    for line in io.open(WORDLIST, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|", 2)
        if len(parts) != 3:
            continue
        cat, _sev, words = parts
        ws = [re.escape(w.strip()) for w in words.split(",") if w.strip()]
        if cat.strip() == "承诺":
            extra["C1"] += ws
        elif cat.strip() == "导流":
            extra["C2"] += ws
    return extra


def read_text(path):
    raw = io.open(path, "rb").read()
    for enc in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")


# —— 否定义豁免（gate-v1.1）——
# 合规文案里必然出现两种写法，不能被当成违规：
#   1) 否定/禁止语直接支配命中词：「不含视频课」「不放二维码与联系方式」「严禁加微信」；
#   2) 自查表的否定答列：「| 保过 | 否 |」「- 必过：本商品是否出现：否」。
# 收紧方式：否定语必须与命中词同处一个分句（不跨 。！？；，）且否定须落在动作上，
#   所以「不用担心，保过」「不废话，直接包过」「| 保过 | 是 |」仍然判违规。
# gate-v1.2：表格竖线不算分句断点（`| 明确不含 | 真题原卷 |` 这种「标签格否定、值格举例」的写法，
#   否定语跨一格也管得住）；横线之外的标点照旧断句。
_CLAUSE_BREAK = "。！？；，\n"
_NEG_WORDS = ("不", "无", "未", "非", "零", "禁止", "严禁", "杜绝", "避免", "拒绝", "没有")
_NEG_VERBS = ("含", "放", "做", "卖", "写", "用", "设", "标", "露", "加", "发", "给", "收",
              "带", "出", "提供", "涉及", "包含", "附", "印", "打", "要", "需", "准", "许",
              "能", "得", "承诺", "接", "推", "搞", "属于", "是", "在")


def _denied_by_prefix(before):
    idx = -1
    for i, ch in enumerate(before):
        if ch in _CLAUSE_BREAK:
            idx = i
    seg = before[idx + 1:]
    for w in _NEG_WORDS:
        pos = seg.rfind(w)
        if pos < 0:
            continue
        tail = seg[pos + len(w):]
        if len(tail) > 12:
            continue
        if not tail or tail[0] in "、,，":
            return True
        if tail.startswith(_NEG_VERBS):
            return True
    return False


def _denied_by_answer(after):
    """命中词之后的内容若是自查表的否定答列（`| 否 |` / `本商品是否出现：否`），算豁免。"""
    seg = after.strip().strip("|｜").strip().rstrip("。；").strip()
    if not seg:
        return False
    if re.fullmatch(r"(否|无|没有|不含|不放|未出现|无此)", seg):
        return True
    if len(seg) <= 24 and re.fullmatch(r".{0,24}(否|无)", seg):
        return True
    return False


def is_denied(line, m):
    """命中词是否被否定语支配，或位于自查表否定答列。"""
    return _denied_by_prefix(line[:m.start()]) or _denied_by_answer(line[m.end():m.end() + 24])


def scan_lines(text, patterns, exempt):
    """返回 [(lineno, line, matched_word)]。

    命中词若被否定语支配（`不含视频课` / `不放二维码` / `严禁加微信`），
    或位于自查表的否定答列（`| 保过 | 否 |` / `- 必过：本商品是否出现：否`），
    不计为命中——见 `is_denied()`，规则版本 gate-v1.1。
    """
    out = []
    for ln, line in enumerate(text.splitlines(), 1):
        if exempt and any(re.search(e, line) for e in exempt):
            continue
        seen = set()
        for p in patterns:
            for m in re.finditer(p, line):
                word = m.group(0)
                if word in seen:
                    continue
                if is_denied(line, m):
                    continue
                seen.add(word)
                out.append((ln, line.strip(), word))
    return out


def check_policy_quote(text):
    """引号内政策原文 >30 字且整行没有出处标记 → warn。"""
    out = []
    for ln, line in enumerate(text.splitlines(), 1):
        for q in re.findall(r"[「“\"]([^」”\"]{30,})[」”\"]", line):
            if re.search(r"出处|来源|文件全称|发布机关|〔|\[.{0,40}\]|（20\d\d", line):
                continue
            out.append((ln, line.strip(), q[:30] + "…"))
            break
    return out


def run_gate(text, args):
    """返回 (results, verdict, exit_code)。results = [(id, name, level, hits, why)]"""
    extra = load_wordlist()
    results = []
    for rid, name, level, why, basis, pats, exempt in RULES:
        pats = list(pats) + extra.get(rid, [])
        if not pats:
            hits = []
        else:
            hits = scan_lines(text, pats, exempt)
        if rid == "B1":
            hits = check_policy_quote(text)
        if rid == "C6":
            ai_used = (args.ai or "").lower() in ("used", "y", "yes", "1", "true")
            hits = [] if (not ai_used or args.ai_declared) else [(0, "AI 参与但未勾选「笔记含 AI 合成内容」", "AI")]
        if rid == "B3":
            t = args.title or ""
            hits = [] if (not t or len(t) <= 20) else [(0, t, "%d 字" % len(t))]
        level_now = level if hits else "pass"
        results.append({"id": rid, "name": name, "level": level_now,
                        "hits": hits, "why": why, "basis": basis})
    fails = [r for r in results if r["level"] == "fail"]
    warns = [r for r in results if r["level"] == "warn"]
    if fails:
        return results, "不出片", 2
    if warns:
        return results, "待改", 1
    return results, "可发", 0


def append_ledger(biz_id, verdict, results, evidence):
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    new = not os.path.exists(LEDGER)
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    parts = []
    for r in results:
        if not r["hits"]:
            continue
        words = "、".join(h[2] for h in r["hits"][:3])
        parts.append("%s %s（%d 处：%s）" % (r["id"], r["level"], len(r["hits"]), words))
    detail = "；".join(parts) or "全项 PASS"
    with io.open(LEDGER, "a", encoding="utf-8-sig" if new else "utf-8", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(LEDGER_FIELDS)
        w.writerow(["J-" + uuid.uuid4().hex[:8], biz_id, ts, RULE_VER,
                    "n/a", "见 detail", "见 detail", "n/a(需对标库人工)",
                    "", verdict, detail, "脚本 check_copy_gate.py", evidence])


def render(results, verdict, text_len, path):
    icon = {"pass": "PASS", "warn": "WARN", "fail": "FAIL"}
    print("目标：%s（%d 字符）｜规则版本：%s" % (path, text_len, RULE_VER))
    for r in results:
        head = "  [%s] %-4s %s" % (icon[r["level"]], r["id"], r["name"])
        if not r["hits"]:
            print(head)
            continue
        print(head + "  —— %d 处" % len(r["hits"]))
        for ln, line, word in r["hits"][:5]:
            pos = ("第 %d 行 " % ln) if ln else ""
            print("        %s命中「%s」：%s" % (pos, word, line[:80]))
        if len(r["hits"]) > 5:
            print("        …其余 %d 处" % (len(r["hits"]) - 5))
        print("        依据：%s" % r["basis"])
    counts = {k: sum(1 for r in results if r["level"] == k) for k in ("pass", "warn", "fail")}
    print("\n判定：**%s**（PASS %d / WARN %d / FAIL %d）" % (verdict, counts["pass"], counts["warn"], counts["fail"]))
    if verdict != "可发":
        print("下一步：FAIL 项逐条删改后重跑；WARN 项进待改清单（00 §2 阈值：80–89 可发记待改，<75 不出片）")


SELFTEST = [
    ("合格样例", "模板", "公基高频考点卡片 12 张（可编辑）",
     "本套为可编辑卡片模板，覆盖三支一扶公基 12 个高频考点。\n"
     "每张卡片正面是题干，背面是答案与考点定位，不含任何机构解析。\n"
     "适用：云南三支一扶、选调生；外省独立公基考区可参考。\n"
     "文件格式：docx 与 pdf 各一份，购买后 24 小时内发送。\n", 0),
    ("违规样例", "模板", "公基必过资料包",
     "这套资料包过，通过率 98%，加微信 xxx123 领试读。\n"
     "我们还开了训练营，私信我报名。\n", 2),
    ("边界样例", "模板", "公基考点卡片",
     "课程里讲过：不做保过承诺是底线。\n"
     "政策原文「事业单位公开招聘人员暂行规定」要求公开平等竞争择优。\n"
     "粉笔的解析我们不抄，全部自编。\n", 1),
    ("自查表样例", "模板", "公基考点卡片 100 张",
     "本商品为电子文件，付款后发文件，不含视频课，不放二维码与联系方式。\n"
     "| 禁用词 | 本商品是否出现 |\n|---|---|\n| 保过 | 否 |\n| 包过 | 否 |\n"
     "- 必过：本商品是否出现：否\n"
     "| 明确不含 | 真题原卷、机构原版讲义、课程 |\n", 0),
    ("否定句伪装样例", "模板", "公基考点卡片",
     "不用担心，保过。不废话，直接包过。\n| 保过 | 是 |\n", 2),
]


def selftest():
    ok = 0
    for name, form, title, body, expect in SELFTEST:
        tmp = os.path.join(os.environ.get("TEMP", "/tmp"), "gate_selftest_%s.md" % abs(hash(name)))
        io.open(tmp, "w", encoding="utf-8").write(body)

        class A:
            pass
        a = A()
        a.ai = ""
        a.ai_declared = False
        a.title = title
        a.form = form
        results, verdict, code = run_gate(body, a)
        flag = "OK " if code == expect else "BAD"
        print("[%s] %s → %s（期望 exit %d，实得 %d）" % (flag, name, verdict, expect, code))
        if code != expect:
            render(results, verdict, len(body), tmp)
        else:
            ok += 1
        os.remove(tmp)
    print("\n自检：%d/%d 通过" % (ok, len(SELFTEST)))
    return 0 if ok == len(SELFTEST) else 1


def run_batch(csv_path, args):
    """批量：CSV 每行一条文案，列名取 `标题`/`正文`（也认 title/body/标题文案/正文文案），可选 `业务ID`。"""
    import csv as _csv
    rows = list(_csv.DictReader(io.open(csv_path, encoding="utf-8-sig")))
    if not rows:
        print("FAIL 批处理文件为空：%s" % csv_path)
        return 3
    def pick(row, names):
        for n in names:
            if n in row and row[n]:
                return row[n]
        return ""
    head = rows[0].keys()
    tkey = [k for k in ("标题", "title", "标题文案") if k in head]
    bkey = [k for k in ("正文", "body", "正文文案") if k in head]
    if not bkey:
        print("FAIL 批处理 CSV 缺正文列（正文 / body / 正文文案）。现有列：%s" % "、".join(head))
        return 3
    print("批量过闸门：%d 条（标题列 %s / 正文列 %s）\n" % (
        len(rows), tkey[0] if tkey else "无", bkey[0]))
    tally = {"可发": 0, "待改": 0, "不出片": 0}
    detail = []
    worst = 0
    for i, row in enumerate(rows, start=2):
        title = pick(row, tkey) if tkey else ""
        body = pick(row, bkey)
        text = (title + "\n" + body) if title else body
        class A:
            pass
        a = A()
        a.ai = args.ai
        a.ai_declared = args.ai_declared
        a.title = title
        a.form = args.form
        results, verdict, code = run_gate(text, a)
        tally[verdict] += 1
        worst = max(worst, code)
        fails = [r["id"] for r in results if r["level"] == "fail"]
        warns = [r["id"] for r in results if r["level"] == "warn"]
        line = "第 %-3d 行 %-5s %s" % (i, verdict, (title or body)[:34].replace("\n", " "))
        if fails:
            line += "  FAIL:" + ",".join(fails)
        if warns:
            line += "  WARN:" + ",".join(warns)
        print(line)
        detail.append((i, title or body, verdict, results))
        if not args.no_ledger:
            append_ledger((pick(row, ["业务ID", "biz_id", "id"]) or "BATCH-%d" % i),
                          verdict, results, os.path.abspath(csv_path))
    print("\n小计：可发 %d / 待改 %d / 不出片 %d（共 %d 条）" % (
        tally["可发"], tally["待改"], tally["不出片"], len(rows)))
    bad = [d for d in detail if d[2] == "不出片"]
    if bad:
        print("\n不出片的 %d 条，逐条失分：" % len(bad))
        for i, name, _v, results in bad[:5]:
            miss = "；".join("%s %s" % (r["id"], "、".join(h[2] for h in r["hits"][:3]))
                            for r in results if r["hits"])
            print("  第 %d 行 %s → %s" % (i, (name or "")[:30], miss))
        if len(bad) > 5:
            print("  …其余 %d 条" % (len(bad) - 5))
    if not args.no_ledger:
        print("\n台账：已追加 %d 行 → %s" % (len(rows), os.path.relpath(LEDGER, ROOT)))
    return worst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file")
    ap.add_argument("--batch", help="批量 CSV：每行一条文案（列：标题 / 正文，可选 业务ID）")
    ap.add_argument("--title", default="")
    ap.add_argument("--form", default="", help="资料/模板/卡片/错题本/计划表/月报")
    ap.add_argument("--ai", default="", help="used / none")
    ap.add_argument("--ai-declared", action="store_true")
    ap.add_argument("--biz-id", default="")
    ap.add_argument("--no-ledger", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        return selftest()
    if args.batch:
        if not os.path.exists(args.batch):
            print("FAIL 批处理文件不存在：%s" % args.batch)
            return 3
        return run_batch(args.batch, args)
    if not args.file or not os.path.exists(args.file):
        print("FAIL 草稿不存在：%s（--file）" % (args.file or "(未给)"))
        return 3

    text = read_text(args.file)
    if args.title:
        text = args.title + "\n" + text
    results, verdict, code = run_gate(text, args)
    render(results, verdict, len(text), args.file)
    if not args.no_ledger:
        append_ledger(args.biz_id or os.path.basename(args.file), verdict, results,
                      os.path.abspath(args.file))
        print("台账：已追加一行 → %s" % os.path.relpath(LEDGER, ROOT))
    return code


if __name__ == "__main__":
    sys.exit(main())
