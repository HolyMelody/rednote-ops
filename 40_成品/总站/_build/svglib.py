# -*- coding: utf-8 -*-
"""离线内联 SVG 图表库 —— 零外部依赖，构建期内联，随 HTML 一起被加密。

设计约束（写死在代码里，改图别改这里）：
  1. 只输出 <svg>，不引任何 CDN / 字体 / JS 运行时；viewBox + 100% 宽度自适应。
  2. 每张图必须带一行口径注（数据源文件 + 统计方式），由 fig() 统一包 <figcaption>。
  3. 文字全部走 textLength 之外的估算宽度做避让，不依赖浏览器测量。
"""
import math

INK = "#1b1f23"
INK2 = "#525a63"
MUTED = "#8d949c"
LINE = "#e4e2dd"
GRID = "#eeecE8"

PALETTE = {
    "ink": "#2b3239",
    "zhu": "#9c4a37",       # 朱砂（竞品门）
    "qing": "#2f5d55",      # 深青（自有门）
    "dai": "#4b5b6b",       # 黛
    "cha": "#a8956b",       # 茶
    "zhe": "#8a6a5b",       # 赭
    "hui": "#9aa1a8",
}


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def fmt(n, unit=""):
    """人类可读数字：1.2万 / 3.4亿 / 1,234。"""
    if n is None:
        return "—"
    if isinstance(n, str):
        return n
    a = abs(n)
    if unit == "%":
        return ("%.1f" % n).rstrip("0").rstrip(".") + "%"
    if a >= 1e8:
        v = n / 1e8
        return ("%.2f" % v).rstrip("0").rstrip(".") + "亿"
    if a >= 1e4:
        v = n / 1e4
        s = ("%.1f" % v).rstrip("0").rstrip(".")
        return s + "万"
    if isinstance(n, float) and n != int(n):
        return ("%.2f" % n).rstrip("0").rstrip(".")
    return "{:,}".format(int(round(n)))


def est_w(s, fs):
    """粗略估宽：中文按 1.0em，西文按 0.56em。"""
    w = 0.0
    for ch in str(s):
        w += fs * (1.0 if ord(ch) > 0x2E80 else 0.56)
    return w


def _fig_open(W, H):
    return ('<svg viewBox="0 0 %d %d" width="100%%" height="auto" '
            'preserveAspectRatio="xMidYMid meet" role="img" '
            'xmlns="http://www.w3.org/2000/svg" class="chart">' % (W, H))


def fig(svg, caption, note=None):
    """包一张图 + 口径注。caption 是图题，note 是口径（数据源 + 统计方式）。"""
    out = ['<figure class="fig">']
    out.append(svg)
    if caption or note:
        out.append('<figcaption>')
        if caption:
            out.append('<b>%s</b>' % esc(caption))
        if note:
            out.append('<span class="cal">%s</span>' % note)
        out.append('</figcaption>')
    out.append('</figure>')
    return "".join(out)


def _axis_y(vals, n=4, log=False):
    """给一组值算 y 轴顶部与刻度。"""
    vmax = max([v for v in vals if v is not None] or [1])
    if vmax <= 0:
        vmax = 1
    return vmax


def _ticks(vmax, n=4):
    if vmax <= 0:
        vmax = 1
    raw = vmax / float(n)
    mag = 10 ** math.floor(math.log10(raw)) if raw > 0 else 1
    for m in (1, 2, 2.5, 5, 10):
        step = m * mag
        if step * n >= vmax:
            break
    top = step * n
    return top, [step * i for i in range(n + 1)]


# ---------------------------------------------------------------- 分组柱 / 单系列柱
def bars(labels, series, caption, note, unit="", W=980, h=None, rotate=None,
         value_labels=True, colors=None, gap=0.28, ymin=0, legend=True):
    """series = [{"name":..,"color":..,"values":[..]}, ...]；单系列时不画图例。"""
    n = len(labels)
    m = len(series)
    h = h or 380
    ml, mr, mt, mb = 66, 22, 30, (58 if rotate is None and max(est_w(l, 11) for l in labels) > 60 else 32)
    if rotate is None:
        rotate = 0 if max(est_w(l, 11) for l in labels) <= 60 else -34
    if rotate:
        mb = 92
    if legend and m > 1:
        mt = 46
    PW, PH = W - ml - mr, h - mt - mb
    allv = [v for s in series for v in s["values"] if v is not None]
    top, ticks = _ticks(max(allv + [ymin]))
    def y(v):
        return mt + PH - (v - ymin) / float(top - ymin or 1) * PH
    o = [_fig_open(W, h)]
    # 网格
    for t in ticks:
        yy = y(t)
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1"/>'
                 % (ml, yy, ml + PW, yy, GRID))
        o.append('<text x="%.1f" y="%.1f" font-size="10.5" fill="%s" text-anchor="end">%s%s</text>'
                 % (ml - 8, yy + 3.5, MUTED, fmt(t), esc(unit)))
    slot = PW / float(n)
    bw = slot * (1 - gap) / m
    for i, lab in enumerate(labels):
        x0 = ml + slot * i + slot * gap / 2
        for j, s in enumerate(series):
            v = s["values"][i]
            if v is None:
                continue
            col = (colors[j] if colors else s.get("color")) or PALETTE["ink"]
            yy = y(v)
            bh = max(mt + PH - yy, 0.8)
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" rx="1.5"/>'
                     % (x0 + bw * j, yy, max(bw - 1.2, 1), bh, col))
            if value_labels and n * m <= 26:
                o.append('<text x="%.1f" y="%.1f" font-size="10" fill="%s" text-anchor="middle">%s</text>'
                         % (x0 + bw * j + bw / 2, yy - 5, INK2, fmt(v)))
        cx = x0 + slot * (1 - gap) / 2
        if rotate:
            o.append('<text x="%.1f" y="%.1f" font-size="11" fill="%s" text-anchor="end" '
                     'transform="rotate(%d %.1f %.1f)">%s</text>'
                     % (cx, mt + PH + 14, INK2, rotate, cx, mt + PH + 14, esc(lab)))
        else:
            o.append('<text x="%.1f" y="%.1f" font-size="11" fill="%s" text-anchor="middle">%s</text>'
                     % (cx, mt + PH + 17, INK2, esc(lab)))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.2"/>'
             % (ml, mt + PH, ml + PW, mt + PH, "#cfccc6"))
    if legend and m > 1:
        lx = ml
        for j, s in enumerate(series):
            col = (colors[j] if colors else s.get("color")) or PALETTE["ink"]
            o.append('<rect x="%.1f" y="14" width="10" height="10" rx="2" fill="%s"/>' % (lx, col))
            o.append('<text x="%.1f" y="23" font-size="11" fill="%s">%s</text>' % (lx + 15, INK2, esc(s["name"])))
            lx += 24 + est_w(s["name"], 11)
    o.append("</svg>")
    return fig("".join(o), caption, note)


# ---------------------------------------------------------------- 横向条形（单系列 / 双系列双轴）
def bars_h(labels, series, caption, note, unit="", W=980, rowh=30, value_labels=True,
           log_x=False, xmax=None):
    m = len(series)
    n = len(labels)
    ml = min(230, max(90, max(est_w(l, 11.5) for l in labels) + 14))
    mt, mb, mr = (44 if m > 1 else 16), 34, 60
    h = mt + mb + n * rowh
    PW, PH = W - ml - mr, n * rowh
    allv = [v for s in series for v in s["values"] if v]
    if log_x:
        vmax = xmax or max(allv)
        def x(v):
            if not v or v <= 0:
                return ml
            return ml + (math.log10(v) / math.log10(vmax)) * PW
        ticks = [1, 10, 100, 1000, 10000, 100000]
        ticks = [t for t in ticks if t <= vmax * 1.2]
    else:
        top, ticks = _ticks(xmax or max(allv))
        def x(v):
            return ml + v / float(top) * PW
    o = [_fig_open(W, h)]
    for t in ticks:
        xx = x(t)
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1"/>'
                 % (xx, mt, xx, mt + PH, GRID))
        o.append('<text x="%.1f" y="%.1f" font-size="10.5" fill="%s" text-anchor="middle">%s</text>'
                 % (xx, mt + PH + 15, MUTED, fmt(t)))
    sh = rowh * (0.62 if m > 1 else 0.56) / m
    for i, lab in enumerate(labels):
        yb = mt + i * rowh
        for j, s in enumerate(series):
            v = s["values"][i]
            if not v:
                continue
            col = s.get("color") or PALETTE["ink"]
            yy = yb + rowh * 0.16 + sh * j
            w = max(x(v) - ml, 1.2)
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" rx="1.5"/>'
                     % (ml, yy, w, sh - 1.2, col))
            if value_labels:
                o.append('<text x="%.1f" y="%.1f" font-size="10.2" fill="%s">%s</text>'
                         % (ml + w + 5, yy + sh - 4, INK2, fmt(v)))
        o.append('<text x="%.1f" y="%.1f" font-size="11.2" fill="%s" text-anchor="end">%s</text>'
                 % (ml - 9, yb + rowh * 0.58 + 4, INK, esc(lab)))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.2"/>'
             % (ml, mt, ml, mt + PH, "#cfccc6"))
    if m > 1:
        lx = ml
        for s in series:
            o.append('<rect x="%.1f" y="14" width="10" height="10" rx="2" fill="%s"/>'
                     % (lx, s.get("color") or PALETTE["ink"]))
            o.append('<text x="%.1f" y="23" font-size="11" fill="%s">%s</text>'
                     % (lx + 15, INK2, esc(s["name"])))
            lx += 24 + est_w(s["name"], 11)
    o.append("</svg>")
    return fig("".join(o), caption, note)


# ---------------------------------------------------------------- 折线
def line(labels, series, caption, note, unit="", W=980, h=330, log_y=False, area=False):
    ml, mr, mt, mb = 68, 26, 44, 52
    PW, PH = W - ml - mr, h - mt - mb
    allv = [v for s in series for v in s["values"] if v is not None]
    if log_y:
        vmax = max(allv)
        def y(v):
            return mt + PH - (math.log10(max(v, 1)) / math.log10(vmax)) * PH
        ticks = [t for t in (1, 10, 30, 100, 300, 1000) if t <= vmax * 1.1]
    else:
        top, ticks = _ticks(max(allv))
        def y(v):
            return mt + PH - v / float(top) * PH
    n = len(labels)
    def x(i):
        return ml + (PW / float(n - 1) * i if n > 1 else PW / 2)
    o = [_fig_open(W, h)]
    for t in ticks:
        yy = y(t)
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1"/>'
                 % (ml, yy, ml + PW, yy, GRID))
        o.append('<text x="%.1f" y="%.1f" font-size="10.5" fill="%s" text-anchor="end">%s</text>'
                 % (ml - 8, yy + 3.5, MUTED, fmt(t)))
    for i, lab in enumerate(labels):
        o.append('<text x="%.1f" y="%.1f" font-size="10.6" fill="%s" text-anchor="middle">%s</text>'
                 % (x(i), mt + PH + 17, INK2, esc(lab)))
    for s in series:
        col = s.get("color") or PALETTE["ink"]
        pts = " ".join("%.1f,%.1f" % (x(i), y(v)) for i, v in enumerate(s["values"]) if v is not None)
        if area and len(s["values"]) > 1:
            o.append('<polygon points="%.1f,%.1f %s %.1f,%.1f" fill="%s" opacity="0.10"/>'
                     % (x(0), mt + PH, pts, x(n - 1), mt + PH, col))
        o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2" '
                 'stroke-linejoin="round" stroke-linecap="round"/>' % (pts, col))
        for i, v in enumerate(s["values"]):
            if v is None:
                continue
            o.append('<circle cx="%.1f" cy="%.1f" r="3.1" fill="#fff" stroke="%s" stroke-width="1.8"/>'
                     % (x(i), y(v), col))
            o.append('<text x="%.1f" y="%.1f" font-size="10.2" fill="%s" text-anchor="middle">%s</text>'
                     % (x(i), y(v) - 9, INK2, fmt(v)))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.2"/>'
             % (ml, mt + PH, ml + PW, mt + PH, "#cfccc6"))
    if len(series) > 1:
        lx = ml
        for s in series:
            col = s.get("color") or PALETTE["ink"]
            o.append('<rect x="%.1f" y="14" width="10" height="10" rx="2" fill="%s"/>' % (lx, col))
            o.append('<text x="%.1f" y="23" font-size="11" fill="%s">%s</text>' % (lx + 15, INK2, esc(s["name"])))
            lx += 24 + est_w(s["name"], 11)
    o.append("</svg>")
    return fig("".join(o), caption, note)


# ---------------------------------------------------------------- 散点（x 粉丝 / y 已售，双对数）
def scatter(points, hi, caption, note, xlab="店铺粉丝", ylab="已售件数",
            W=980, h=470, hi_label=None):
    ml, mr, mt, mb = 72, 26, 26, 58
    PW, PH = W - ml - mr, h - mt - mb
    allp = points + hi
    xs = [p[0] for p in allp if p[0] and p[0] > 0]
    ys = [p[1] for p in allp if p[1] and p[1] > 0]
    xmin_, xmax_ = min(xs), max(xs)
    ymin_, ymax_ = min(ys), max(ys)
    lx0, lx1 = math.log10(max(xmin_, 1)), math.log10(max(xmax_, 1))
    ly0, ly1 = math.log10(max(ymin_, 1)), math.log10(max(ymax_, 1))
    def X(v):
        return ml + (math.log10(max(v, 1)) - lx0) / (lx1 - lx0 or 1) * PW
    def Y(v):
        return mt + PH - (math.log10(max(v, 1)) - ly0) / (ly1 - ly0 or 1) * PH
    o = [_fig_open(W, h)]
    xt = [1, 10, 100, 1000, 10000, 100000, 1000000]
    yt = [1, 10, 100, 1000, 10000, 100000]
    for t in xt:
        if lx0 <= math.log10(t) <= lx1:
            o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1"/>'
                     % (X(t), mt, X(t), mt + PH, GRID))
            o.append('<text x="%.1f" y="%.1f" font-size="10.5" fill="%s" text-anchor="middle">%s</text>'
                     % (X(t), mt + PH + 16, MUTED, fmt(t)))
    for t in yt:
        if ly0 <= math.log10(t) <= ly1:
            o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1"/>'
                     % (ml, Y(t), ml + PW, Y(t), GRID))
            o.append('<text x="%.1f" y="%.1f" font-size="10.5" fill="%s" text-anchor="end">%s</text>'
                     % (ml - 8, Y(t) + 3.5, MUTED, fmt(t)))
    # 千件线
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1" stroke-dasharray="4 4"/>'
             % (ml, Y(1000), ml + PW, Y(1000), PALETTE["zhu"]))
    o.append('<text x="%.1f" y="%.1f" font-size="10.4" fill="%s">已售 1,000 件</text>'
             % (ml + 6, Y(1000) - 6, PALETTE["zhu"]))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1" stroke-dasharray="4 4"/>'
             % (X(1000), mt, X(1000), mt + PH, PALETTE["zhu"]))
    o.append('<text x="%.1f" y="%.1f" font-size="10.4" fill="%s" text-anchor="middle">1,000 粉</text>'
             % (X(1000), mt + 12, PALETTE["zhu"]))
    for p in points:
        if p[0] and p[1] and p[0] > 0 and p[1] > 0:
            o.append('<circle cx="%.1f" cy="%.1f" r="1.9" fill="%s" opacity="0.42"/>'
                     % (X(p[0]), Y(p[1]), PALETTE["dai"]))
    for p in hi:
        o.append('<circle cx="%.1f" cy="%.1f" r="3.4" fill="%s" opacity="0.95"/>'
                 % (X(p[0]), Y(p[1]), PALETTE["zhu"]))
    o.append('<text x="%.1f" y="%.1f" font-size="11" fill="%s" text-anchor="middle">%s</text>'
             % (ml + PW / 2, h - 12, INK2, esc(xlab)))
    o.append('<text x="14" y="%.1f" font-size="11" fill="%s" text-anchor="middle" '
             'transform="rotate(-90 14 %.1f)">%s</text>'
             % (mt + PH / 2, INK2, mt + PH / 2, esc(ylab)))
    if hi_label:
        o.append('<rect x="%.1f" y="10" width="9" height="9" rx="4.5" fill="%s"/>' % (ml, PALETTE["zhu"]))
        o.append('<text x="%.1f" y="18" font-size="10.8" fill="%s">%s</text>' % (ml + 14, INK2, esc(hi_label)))
    o.append("</svg>")
    return fig("".join(o), caption, note)


# ---------------------------------------------------------------- 直方（可双系列叠柱）
def hist(bins, series, caption, note, unit="件", W=980, h=340):
    labels = [b[0] for b in bins]
    return bars(labels, series, caption, note, unit=unit, W=W, h=h,
                rotate=0 if max(est_w(l, 11) for l in labels) <= 40 else -30,
                value_labels=True, gap=0.18)


# ---------------------------------------------------------------- 双 y 轴：竖向分组柱
def bars2ax(labels, left, right, caption, note, lname, rname,
            lfmt=None, rfmt=None, W=980, h=390, rotate=None):
    """left/right = {"values":[..],"color":..}；左轴柱在左、右轴柱在右。"""
    n = len(labels)
    if rotate is None:
        rotate = 0 if max(est_w(l, 11) for l in labels) <= 44 else -30
    ml, mr, mt, mb = 66, 66, 52, (78 if rotate else 40)
    PW, PH = W - ml - mr, h - mt - mb
    ltop, lticks = _ticks(max(left["values"]))
    rtop, rticks = _ticks(max(right["values"]))
    def LY(v):
        return mt + PH - v / float(ltop) * PH
    def RY(v):
        return mt + PH - v / float(rtop) * PH
    o = [_fig_open(W, h)]
    for t in lticks:
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1"/>'
                 % (ml, LY(t), ml + PW, LY(t), GRID))
        o.append('<text x="%.1f" y="%.1f" font-size="10.5" fill="%s" text-anchor="end">%s</text>'
                 % (ml - 8, LY(t) + 3.5, MUTED, (lfmt or fmt)(t)))
    for t in rticks:
        o.append('<text x="%.1f" y="%.1f" font-size="10.5" fill="%s" text-anchor="start">%s</text>'
                 % (ml + PW + 8, RY(t) + 3.5, MUTED, (rfmt or fmt)(t)))
    slot = PW / float(n)
    bw = slot * 0.30
    for i, lab in enumerate(labels):
        cx = ml + slot * i + slot / 2
        lv, rv = left["values"][i], right["values"][i]
        if lv:
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" rx="1.5"/>'
                     % (cx - bw - 1, LY(lv), bw, max(mt + PH - LY(lv), 1), left["color"]))
            o.append('<text x="%.1f" y="%.1f" font-size="9.6" fill="%s" text-anchor="middle">%s</text>'
                     % (cx - bw / 2 - 1, LY(lv) - 4, INK2, (lfmt or fmt)(lv)))
        if rv:
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" rx="1.5"/>'
                     % (cx + 1, RY(rv), bw, max(mt + PH - RY(rv), 1), right["color"]))
            o.append('<text x="%.1f" y="%.1f" font-size="9.6" fill="%s" text-anchor="middle">%s</text>'
                     % (cx + bw / 2 + 1, RY(rv) - 4, INK2, (rfmt or fmt)(rv)))
        if rotate:
            o.append('<text x="%.1f" y="%.1f" font-size="11" fill="%s" text-anchor="end" '
                     'transform="rotate(%d %.1f %.1f)">%s</text>'
                     % (cx, mt + PH + 13, INK2, rotate, cx, mt + PH + 13, esc(lab)))
        else:
            o.append('<text x="%.1f" y="%.1f" font-size="10.6" fill="%s" text-anchor="middle">%s</text>'
                     % (cx, mt + PH + 16, INK2, esc(lab)))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.2"/>'
             % (ml, mt + PH, ml + PW, mt + PH, "#cfccc6"))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.2"/>'
             % (ml + PW, mt, ml + PW, mt + PH, "#cfccc6"))
    o.append('<rect x="%.1f" y="14" width="10" height="10" rx="2" fill="%s"/>' % (ml, left["color"]))
    o.append('<text x="%.1f" y="23" font-size="11" fill="%s">%s（左轴）</text>' % (ml + 15, INK2, esc(lname)))
    lx = ml + 34 + est_w(lname + "（左轴）", 11)
    o.append('<rect x="%.1f" y="14" width="10" height="10" rx="2" fill="%s"/>' % (lx, right["color"]))
    o.append('<text x="%.1f" y="23" font-size="11" fill="%s">%s（右轴）</text>'
             % (lx + 15, INK2, esc(rname)))
    o.append("</svg>")
    return fig("".join(o), caption, note)


# ---------------------------------------------------------------- 双 y 轴：横向条形
def bars_h_dual(labels, left, right, caption, note, lname, rname,
                W=980, rowh=30, log_left=True, lfmt=None, rfmt=None):
    n = len(labels)
    ml = min(300, max(120, max(est_w(l, 11.4) for l in labels) + 14))
    mt, mb, mr = 46, 36, 72
    h = mt + mb + n * rowh
    PW, PH = W - ml - mr, n * rowh
    lmax = max(left["values"] + [1])
    rmax = max(right["values"] + [1])
    if log_left:
        denom = math.log10(max(lmax, 10))
        def LX(v):
            return ml + (math.log10(max(v, 1)) / denom) * PW if v else ml
    else:
        def LX(v):
            return ml + v / float(lmax) * PW
    def RX(v):
        return ml + v / float(rmax) * PW
    o = [_fig_open(W, h)]
    if log_left:
        xt = [t for t in (1, 10, 100, 1000, 10000) if t <= max(lmax, 10) * 1.1]
        for t in xt:
            o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1"/>'
                     % (LX(t), mt, LX(t), mt + PH, GRID))
            o.append('<text x="%.1f" y="%.1f" font-size="10" fill="%s" text-anchor="middle">%s</text>'
                     % (LX(t), mt + PH + 15, MUTED, fmt(t)))
    else:
        _, ts = _ticks(lmax)
        for t in ts:
            o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1"/>'
                     % (LX(t), mt, LX(t), mt + PH, GRID))
            o.append('<text x="%.1f" y="%.1f" font-size="10" fill="%s" text-anchor="middle">%s</text>'
                     % (LX(t), mt + PH + 15, MUTED, fmt(t)))
    sh = rowh * 0.30
    for i, lab in enumerate(labels):
        yb = mt + i * rowh
        lv, rv = left["values"][i], right["values"][i]
        y1 = yb + rowh * 0.50 - sh - 1
        y2 = yb + rowh * 0.50 + 1
        if lv:
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" rx="1.5"/>'
                     % (ml, y1, max(LX(lv) - ml, 1), sh, left["color"]))
            o.append('<text x="%.1f" y="%.1f" font-size="9.6" fill="%s">%s</text>'
                     % (LX(lv) + 4, y1 + sh - 3, INK2, (lfmt or fmt)(lv)))
        if rv:
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" rx="1.5"/>'
                     % (ml, y2, max(RX(rv) - ml, 1), sh, right["color"]))
            o.append('<text x="%.1f" y="%.1f" font-size="9.6" fill="%s">%s</text>'
                     % (RX(rv) + 4, y2 + sh - 3, INK2, (rfmt or fmt)(rv)))
        o.append('<text x="%.1f" y="%.1f" font-size="11" fill="%s" text-anchor="end">%s</text>'
                 % (ml - 9, yb + rowh * 0.62, INK, esc(lab)))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.2"/>'
             % (ml, mt, ml, mt + PH, "#cfccc6"))
    o.append('<rect x="%.1f" y="14" width="10" height="10" rx="2" fill="%s"/>' % (ml, left["color"]))
    o.append('<text x="%.1f" y="23" font-size="11" fill="%s">%s%s</text>'
             % (ml + 15, INK2, esc(lname), "（对数刻度）" if log_left else ""))
    lx = ml + 30 + est_w(lname + "（对数刻度）", 11)
    o.append('<rect x="%.1f" y="14" width="10" height="10" rx="2" fill="%s"/>' % (lx, right["color"]))
    o.append('<text x="%.1f" y="23" font-size="11" fill="%s">%s</text>' % (lx + 15, INK2, esc(rname)))
    o.append("</svg>")
    return fig("".join(o), caption, note)


def kpi_strip(items):
    """一排 KPI 数字条（不是图，但承担首页信息密度）。"""
    o = ['<div class="kstrip">']
    for it in items:
        o.append('<div class="kcell"><b>%s</b><span>%s</span></div>' % (esc(it[0]), esc(it[1])))
    o.append('</div>')
    return "".join(o)


def placeholder(title, msg, W=980, h=210, cap=None):
    """数据未入库时的占位图（明确标注，不画假线）。cap 为口径注。"""
    o = [_fig_open(W, h)]
    o.append('<rect x="1" y="1" width="%d" height="%d" fill="#faf9f6" stroke="%s" '
             'stroke-dasharray="6 5" rx="6"/>' % (W - 2, h - 2, "#d9d6cf"))
    o.append('<text x="%.1f" y="%.1f" font-size="15" fill="%s" text-anchor="middle">%s</text>'
             % (W / 2, h / 2 - 6, MUTED, esc(title)))
    o.append('<text x="%.1f" y="%.1f" font-size="12" fill="%s" text-anchor="middle">%s</text>'
             % (W / 2, h / 2 + 18, MUTED, esc(msg)))
    o.append("</svg>")
    return fig("".join(o), None, cap)
