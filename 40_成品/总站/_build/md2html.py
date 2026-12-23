# -*- coding: utf-8 -*-
"""极简 Markdown → HTML（只为站内可读版服务，不求全）。

覆盖：标题（带 GitHub 风格锚点，供目录跳转）、段落、粗斜体、行内码、链接、
无序/有序列表（含两层缩进与任务框）、引用块、GFM 表格（含对齐）、围栏代码、分隔线。
不覆盖：脚注、公式、HTML 块内嵌 markdown。
"""
import re
import html

CHK_EMPTY = "☐"
CHK_DONE = "☑"


def esc(s):
    return html.escape(s, quote=False)


def slug(t):
    t = re.sub(r"<[^>]+>", "", t)
    t = t.strip().lower()
    t = re.sub(r"[^\w\u4e00-\u9fff \-]", "", t)
    t = t.replace(" ", "-")
    t = re.sub(r"-{2,}", "-", t)
    return t.strip("-")


def inline(s):
    """行内标记。顺序：先占位行内码，再处理加粗/斜体/链接。"""
    codes = []

    def keep(m):
        codes.append(m.group(1))
        return "\x00%d\x00" % (len(codes) - 1)

    s = re.sub(r"`([^`]+)`", keep, s)
    s = esc(s)
    s = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)[^)]*\)",
               r'<img src="\2" alt="\1" loading="lazy">', s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)[^)]*\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*\*(.+?)\*\*\*", r"<b><i>\1</i></b>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<i>\1</i>", s)
    s = re.sub(r"~~(.+?)~~", r"<s>\1</s>", s)
    s = s.replace("\\*", "*").replace("\\_", "_")
    s = re.sub(r"\x00(\d+)\x00", lambda m: "<code>%s</code>" % esc(codes[int(m.group(1))]), s)
    return s


def _table(lines, i):
    rows = []
    while i < len(lines) and lines[i].strip().startswith("|"):
        rows.append(lines[i].strip())
        i += 1
    if len(rows) < 2:
        return None, i
    def cells(r):
        r = r.strip()
        if r.startswith("|"):
            r = r[1:]
        if r.endswith("|"):
            r = r[:-1]
        return [c.strip() for c in r.split("|")]
    head = cells(rows[0])
    aligns = []
    for c in cells(rows[1]):
        c = c.strip()
        if c.startswith(":") and c.endswith(":"):
            aligns.append("center")
        elif c.endswith(":"):
            aligns.append("right")
        else:
            aligns.append("left")
    out = ['<div class="tw"><table class="md"><thead><tr>']
    for k, c in enumerate(head):
        al = aligns[k] if k < len(aligns) else "left"
        out.append('<th style="text-align:%s">%s</th>' % (al, inline(c)))
    out.append("</tr></thead><tbody>")
    for r in rows[2:]:
        cs = cells(r)
        out.append("<tr>")
        for k, c in enumerate(cs):
            al = aligns[k] if k < len(aligns) else "left"
            out.append('<td style="text-align:%s">%s</td>' % (al, inline(c)))
        out.append("</tr>")
    out.append("</tbody></table></div>")
    return "".join(out), i


def _list(lines, i, base_indent):
    ordered = bool(re.match(r"^\s*\d+[.)]\s+", lines[i]))
    tag = "ol" if ordered else "ul"
    out = ["<%s>" % tag]
    n = len(lines)
    while i < n:
        ln = lines[i]
        if not ln.strip():
            nxt = i + 1
            while nxt < n and not lines[nxt].strip():
                nxt += 1
            if nxt < n and re.match(r"^\s*(?:[-*+]|\d+[.)])\s+", lines[nxt]) and \
               (len(lines[nxt]) - len(lines[nxt].lstrip())) >= base_indent:
                i = nxt
                continue
            break
        m = re.match(r"^(\s*)(?:[-*+]|\d+[.)])\s+(.*)$", ln)
        if not m:
            break
        ind = len(m.group(1))
        if ind < base_indent:
            break
        body = m.group(2)
        if ind > base_indent + 1:      # 子列表
            sub, i = _list(lines, i, ind)
            out[-1] = out[-1] if out[-1].startswith("<li") else out[-1]
            out.append(sub)
            continue
        chk = ""
        mb = re.match(r"^\[([ xX])\]\s*(.*)$", body)
        if mb:
            chk = '<span class="chk">%s</span> ' % (CHK_DONE if mb.group(1).lower() == "x" else CHK_EMPTY)
            body = mb.group(2)
        i += 1
        # 续行
        while i < n and lines[i].strip() and not re.match(r"^\s*(?:[-*+]|\d+[.)])\s+", lines[i]) \
                and (len(lines[i]) - len(lines[i].lstrip())) > base_indent:
            body += " " + lines[i].strip()
            i += 1
        out.append("<li>%s%s</li>" % (chk, inline(body)))
    out.append("</%s>" % tag)
    return "".join(out), i


def render(md, start_id=1):
    md = md.replace("\r\n", "\n").replace("\r", "\n")
    lines = md.split("\n")
    out = []
    i, n = 0, len(lines)
    while i < n:
        ln = lines[i]
        s = ln.strip()
        if not s:
            i += 1
            continue
        # 围栏代码
        mf = re.match(r"^\s*```(\w*)\s*$", ln)
        if mf:
            i += 1
            buf = []
            while i < n and not re.match(r"^\s*```\s*$", lines[i]):
                buf.append(lines[i])
                i += 1
            i += 1
            out.append('<pre class="code"><code>%s</code></pre>' % esc("\n".join(buf)))
            continue
        # 分隔线
        if re.match(r"^\s*([-*_])\1{2,}\s*$", ln):
            out.append("<hr>")
            i += 1
            continue
        # 标题
        mh = re.match(r"^(#{1,6})\s+(.*)$", ln)
        if mh:
            lv = len(mh.group(1))
            txt = mh.group(2).strip()
            sid = slug(txt)
            out.append('<h%d id="%s">%s</h%d>' % (lv, sid, inline(txt), lv))
            i += 1
            continue
        # 表格
        if s.startswith("|") and i + 1 < n and re.match(r"^\s*\|[\s:|-]+\|?\s*$", lines[i + 1]):
            t, i = _table(lines, i)
            if t:
                out.append(t)
            continue
        # 引用
        if s.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append('<blockquote>%s</blockquote>' % render("\n".join(buf)))
            continue
        # 列表
        if re.match(r"^\s*(?:[-*+]|\d+[.)])\s+", ln):
            ind = len(ln) - len(ln.lstrip())
            t, i = _list(lines, i, ind)
            out.append(t)
            continue
        # 段落
        buf = [s]
        i += 1
        while i < n and lines[i].strip() and not re.match(
                r"^\s*(?:#{1,6}\s|[-*+]\s|\d+[.)]\s|>|\||```)", lines[i]):
            buf.append(lines[i].strip())
            i += 1
        para = " ".join(buf)
        para = re.sub(r" {2,}$", "<br>", para)
        out.append("<p>%s</p>" % inline(para))
    return "\n".join(out)
