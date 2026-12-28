#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build.py — 排版模板渲染引擎（HTML + CSS Paged Media → PDF）

职责边界：
- 读 content.json（语义 schema）+ tokens.json（排版令牌），不碰文案内容；
- 生成带 @page / 页眉书眉 / 页码 / target-counter 目录的 HTML；
- 调 WeasyPrint 出 PDF。
- 样式差异只走 --variant（教材体/信息图体/手账体）与 --stage（学段字号，GB/T 18358-2009）。

标准依据：
- CY/T 120—2015《学术出版规范 图书版式》
- CY/T 200—2019《书刊印刷通用设计规范》
- GB/T 18358-2009《中小学教科书幅面尺寸及版面通用要求》
- W3C clreq《中文排版需求》https://w3c.github.io/clreq/
"""
import argparse
import html
import json
import re
import sys
from pathlib import Path

try:
    import jsonschema
except ImportError:
    jsonschema = None

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_TOKENS = BASE_DIR / "tokens.json"
DEFAULT_SCHEMA = BASE_DIR / "content.schema.json"
DEFAULT_CONTENT = BASE_DIR / "content.json"
DEFAULT_REGISTRY = BASE_DIR.parent / "索引注册表.tsv"

VARIANTS = ("textbook", "infographic", "notebook")
STAGES = ("generic", "k12-1-3", "k12-2-4", "k12-5-9")


# --------------------------------------------------------------------------- #
# 令牌解析
# --------------------------------------------------------------------------- #
def load_tokens(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def resolve_overrides(tokens: dict, variant: str, stage: str) -> dict:
    """把 variant / stage 覆盖折进扁平令牌表；返回 {dotted.path: value}。"""
    flat = {}
    cats = ("font_family", "font_size", "line_height", "page", "grid",
            "color", "radius", "icon", "cover_grid")

    def walk(node, prefix):
        if isinstance(node, dict) and "value" not in node:
            for k, v in node.items():
                walk(v, f"{prefix}.{k}")
        else:
            flat[prefix] = node

    for c in cats:
        walk(tokens.get(c, {}), c)

    var = tokens["variants"][variant]
    for key, alias in var.get("override", {}).items():
        if isinstance(alias, str):
            cat = key.rsplit(".", 1)[0]
            candidate = f"{cat}.{alias}"
            flat[key] = flat[candidate] if candidate in flat else {"value": alias}
        elif isinstance(alias, dict):
            flat[key] = alias
        else:
            flat[key] = {"value": alias}

    stage_preset = tokens["stage_presets"][stage]
    flat["font_size.body"] = {"value": stage_preset["body_pt"], "unit": "pt"}
    flat["font_family.body"] = {"value": stage_preset["font"]}
    return flat


def css_custom_props(flat: dict) -> str:
    """由 tokens.json 生成 :root 自定义属性（令牌唯一来源，tokens.css 与之对齐）。"""
    lines = [":root {"]
    alias_map = {"sans": "var(--font-sans)", "serif": "var(--font-serif)",
                 "kai": "var(--font-kai)", "mono": "var(--font-mono)"}
    for dotted, val in flat.items():
        if not isinstance(val, dict):
            continue
        name = "--" + dotted.replace(".", "-")
        unit = val.get("unit", "")
        v = val.get("value")
        if isinstance(v, str) and v in alias_map:
            v = alias_map[v]
        lines.append(f"  {name}: {v}{unit};")
    lines.append("}")
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# 校验
# --------------------------------------------------------------------------- #
def validate_content(content: dict, schema: dict) -> list:
    if jsonschema is None:
        return ["jsonschema 未安装，跳过 schema 校验（NOT RUN）"]
    validator = jsonschema.Draft7Validator(schema)
    errs = sorted(validator.iter_errors(content), key=lambda e: e.path)
    return [f"{list(e.path)}: {e.message}" for e in errs]


# --------------------------------------------------------------------------- #
# HTML 渲染
# --------------------------------------------------------------------------- #
def esc(s) -> str:
    return html.escape(str(s), quote=True)


def read_inline_svg(image_path: str) -> str:
    p = Path(image_path)
    if not p.is_absolute():
        p = BASE_DIR / p
    if not p.exists():
        return f'<div class="missing-image">缺图：{esc(image_path)}</div>'
    return p.read_text(encoding="utf-8")


def render_cite_chips(cite: list) -> str:
    if not cite:
        return ""
    chips = " ".join(f'<span class="cite-chip">{esc(c)}</span>' for c in cite)
    return f'<div class="cite-line">{chips}</div>'


class Renderer:
    def __init__(self, content: dict, flat: dict, base_dir: Path):
        self.content = content
        self.flat = flat
        self.base_dir = base_dir
        self.fig_no = 0
        self.tbl_no = 0

    # ---- 块级分发 ---- #
    def render_block(self, block: dict) -> str:
        t = block["type"]
        fn = {
            "key_point": self.render_key_point,
            "pitfall": self.render_pitfall,
            "mnemonic": self.render_mnemonic,
            "example": self.render_example,
            "figure": self.render_figure,
            "table": self.render_table,
            "question": self.render_question,
            "answer": self.render_answer,
            "cite": self.render_cite,
            "summary": self.render_summary,
            "hero": self.render_hero,
            "modules": self.render_modules,
            "annotated_figure": self.render_annotated,
            "timeline": self.render_timeline,
            "compare": self.render_compare,
        }.get(t)
        if fn is None:
            return f'<div class="missing-block">未知块类型：{esc(t)}</div>'
        return fn(block)

    def render_key_point(self, b: dict) -> str:
        head = f'<div class="block-head">要点</div>' if b.get("heading") is None else (
            f'<div class="block-head">{esc(b["heading"])}</div>')
        return (f'<section class="block key_point">{head}'
                f'<p>{esc(b["body"])}</p>{render_cite_chips(b.get("cite", []))}</section>')

    def render_pitfall(self, b: dict) -> str:
        head = f'<div class="block-head">易错</div>' if not b.get("heading") else (
            f'<div class="block-head">{esc(b["heading"])}</div>')
        extra = ""
        if b.get("wrong"):
            extra += f'<p class="pf-wrong">✕ {esc(b["wrong"])}</p>'
        if b.get("correct"):
            extra += f'<p class="pf-correct">✓ {esc(b["correct"])}</p>'
        return (f'<section class="block pitfall">{head}<p>{esc(b["body"])}</p>{extra}'
                f'{render_cite_chips(b.get("cite", []))}</section>')

    def render_mnemonic(self, b: dict) -> str:
        head = f'<div class="block-head">口诀</div>' if not b.get("heading") else (
            f'<div class="block-head">{esc(b["heading"])}</div>')
        note = f'<p class="mem-note">{esc(b["note"])}</p>' if b.get("note") else ""
        return (f'<section class="block mnemonic">{head}'
                f'<p class="mem-rhyme">{esc(b["rhyme"])}</p>{note}'
                f'{render_cite_chips(b.get("cite", []))}</section>')

    def render_example(self, b: dict) -> str:
        head = f'<div class="block-head">举例</div>' if not b.get("heading") else (
            f'<div class="block-head">{esc(b["heading"])}</div>')
        return (f'<section class="block example">{head}'
                f'<p><span class="tag">场景</span> {esc(b["scene"])}</p>'
                f'<p><span class="tag">结论</span> {esc(b["outcome"])}</p>'
                f'{render_cite_chips(b.get("cite", []))}</section>')

    def _caption(self, kind: str, caption: str) -> str:
        if kind == "fig":
            self.fig_no += 1
            num = f"图 {self.fig_no}"
        else:
            self.tbl_no += 1
            num = f"表 {self.tbl_no}"
        return f'<figcaption class="caption">{esc(num)}　{esc(caption)}</figcaption>'

    def render_figure(self, b: dict) -> str:
        svg = read_inline_svg(b["image"])
        return (f'<figure class="figure">{svg}{self._caption("fig", b["caption"])}'
                f'{render_cite_chips(b.get("cite", []))}</figure>')

    def render_table(self, b: dict) -> str:
        head = "".join(f"<th>{esc(h)}</th>" for h in b["headers"])
        rows = ""
        for row in b["rows"]:
            cells = "".join(f"<td>{esc(c)}</td>" for c in row)
            rows += f"<tr>{cells}</tr>"
        note = f'<p class="table-note">{esc(b["note"])}</p>' if b.get("note") else ""
        return (f'<figure class="table-block">{self._caption("tbl", b["caption"])}'
                f'<table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>{note}'
                f'{render_cite_chips(b.get("cite", []))}</figure>')

    def render_question(self, b: dict) -> str:
        opts = ""
        for i, opt in enumerate(b.get("options", [])):
            opts += f'<li>{esc(opt)}</li>'
        diff = f'<span class="diff">{esc(b.get("difficulty", ""))}</span>' if b.get("difficulty") else ""
        return (f'<section class="block question"><div class="block-head">题 {diff}</div>'
                f'<p>{esc(b["stem"])}</p><ol class="options">{opts}</ol></section>')

    def render_answer(self, b: dict) -> str:
        explain = f'<p class="ans-explain">{esc(b["explain"])}</p>' if b.get("explain") else ""
        return (f'<section class="block answer"><div class="block-head">答案</div>'
                f'<p class="ans-text">{esc(b["text"])}</p>{explain}'
                f'{render_cite_chips(b.get("cite", []))}</section>')

    def render_cite(self, b: dict) -> str:
        note = f' — {esc(b["note"])}' if b.get("note") else ""
        return (f'<p class="cite-ref"><span class="cite-chip">{esc(b["code"])}</span> '
                f'{esc(b["label"])}{note}</p>')

    def render_summary(self, b: dict) -> str:
        head = f'<div class="block-head">{esc(b["heading"])}</div>' if b.get("heading") else ""
        items = "".join(f"<li>{esc(p)}</li>" for p in b["points"])
        return f'<section class="block summary">{head}<ul>{items}</ul></section>'

    # ---- DK 五组件 ---- #
    def render_hero(self, b: dict) -> str:
        svg = read_inline_svg(b["image"])
        title = f'<div class="hero-title">{esc(b["title"])}</div>' if b.get("title") else ""
        lede = f'<div class="hero-lede">{esc(b["lede"])}</div>' if b.get("lede") else ""
        return (f'<figure class="hero">{svg}<div class="hero-band">{title}{lede}</div>'
                f'{self._caption("fig", b["caption"])}</figure>')

    def render_modules(self, b: dict) -> str:
        units = ""
        for u in b.get("units", []):
            label = f'<div class="unit-label">{esc(u["label"])}</div>' if u.get("label") else ""
            items = "".join(f"<li>{esc(i)}</li>" for i in u.get("items", []))
            units += (f'<aside class="module-unit">{label}'
                      f'<div class="unit-title">{esc(u["title"])}</div><ul>{items}</ul></aside>')
        head = f'<div class="block-head">{esc(b["heading"])}</div>' if b.get("heading") else ""
        return f'<section class="modules">{head}<div class="module-sidebar">{units}</div></section>'

    def render_annotated(self, b: dict) -> str:
        svg = read_inline_svg(b["image"])
        ann = ""
        for a in b.get("annotations", []):
            ann += (f'<li><span class="ann-label">{esc(a["label"])}</span> '
                    f'{esc(a["text"])}</li>')
        legend = ""
        if b.get("legend"):
            rows = "".join(f"<tr><td>{esc(x['term'])}</td><td>{esc(x['desc'])}</td></tr>"
                           for x in b["legend"])
            legend = f'<table class="legend"><tbody>{rows}</tbody></table>'
        return (f'<figure class="annotated">{svg}<ol class="ann-list">{ann}</ol>{legend}'
                f'{self._caption("fig", b["caption"])}</figure>')

    def render_timeline(self, b: dict) -> str:
        cards = ""
        for e in b.get("events", []):
            cards += (f'<div class="tl-card"><div class="tl-year">{esc(e["year"])}</div>'
                      f'<div class="tl-title">{esc(e["title"])}</div>'
                      f'<div class="tl-detail">{esc(e["detail"])}</div></div>')
        head = f'<div class="block-head">{esc(b["heading"])}</div>' if b.get("heading") else ""
        return f'<section class="timeline">{head}<div class="tl-axis">{cards}</div></section>'

    def render_compare(self, b: dict) -> str:
        head = "".join(f"<th>{esc(h)}</th>" for h in b["headers"])
        rows = ""
        for row in b["rows"]:
            cells = "".join(f"<td>{esc(c)}</td>" for c in row)
            rows += f"<tr>{cells}</tr>"
        unit = f'<p class="compare-unit">{esc(b["unit_row"])}</p>' if b.get("unit_row") else ""
        note = f'<p class="table-note">{esc(b["note"])}</p>' if b.get("note") else ""
        return (f'<figure class="table-block compare">{self._caption("tbl", b["caption"])}'
                f'{unit}<table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>{note}'
                f'{render_cite_chips(b.get("cite", []))}</figure>')


def render_html(content: dict, flat: dict, variant: str, stage: str,
                level: str = "常规", length: str = "常规") -> str:
    meta = content["meta"]
    r = Renderer(content, flat, BASE_DIR)

    # 封面
    cover = f"""
    <section class="page-cover">
      <div class="cover-band"></div>
      <div class="cover-title-block">
        <div class="cover-series">{esc(meta.get('series', ''))}</div>
        <h1 class="cover-title">{esc(meta['title'])}</h1>
        <div class="cover-rule"></div>
        <div class="cover-subtitle">{esc(meta.get('subtitle', ''))}</div>
      </div>
      <div class="cover-meta">
        <div class="meta-row">批次号：{esc(meta['batch_no'])}</div>
        <div class="meta-row">schema {esc(meta['schema_version'])} · 内容 {esc(meta['content_version'])}
          · 数据 {esc(meta['data_version'])} · 规则 {esc(meta['rule_version'])}</div>
        <div class="meta-row">AI 状态：{esc(meta['ai_status'])}　成稿：{esc(meta.get('created_at', ''))}</div>
        <div class="meta-row muted">版式：{esc(variant)}　学段：{esc(stage)}　难度：{esc(level)}　篇幅：{esc(length)}</div>
      </div>
    </section>"""

    # 目录（target-counter 自动带页码）
    toc_entries = ""
    for sec in content["sections"]:
        toc_entries += (
            f'<li class="toc-entry"><a class="toc-link" href="#{esc(sec["id"])}">{esc(sec["title"])}</a>'
            f'<span class="toc-dot"></span><a class="toc-page" href="#{esc(sec["id"])}"></a></li>')
    toc = f"""
    <section class="page-toc">
      <h1 class="toc-title">目录</h1>
      <ul class="toc-list">{toc_entries}</ul>
    </section>"""

    # 正文（单栏流式；grid.columns 令牌保留，多栏流排在已知限制内）
    body_secs = ""
    for sec in content["sections"]:
        rendered = "".join(r.render_block(b) for b in sec["blocks"])
        body_secs += (f'<section class="chapter" id="{esc(sec["id"])}">'
                      f'<h1 class="chapter-title">{esc(sec["title"])}</h1>'
                      f'<div class="chapter-col">{rendered}</div></section>')

    css = ENGINE_CSS + "\n" + css_custom_props(flat)
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>{esc(meta['title'])}</title>
<style>{css}</style></head>
<body data-variant="{esc(variant)}" data-stage="{esc(stage)}">
{cover}
{toc}
{body_secs}
</body></html>"""


# --------------------------------------------------------------------------- #
# 引擎样式（组件样式只引用令牌变量，不写死视觉取值）
# --------------------------------------------------------------------------- #
ENGINE_CSS = r"""
/* ---- 页面与书眉（CY/T 120：书眉置于版心与上切口之间；封面不编页码） ---- */
@page {
  size: var(--page-size);
  margin: var(--margin-top) var(--margin-right) var(--margin-bottom) var(--margin-left);
  @top-left { content: var(--meta-series); font-size: var(--size-footer); color: var(--color-muted); }
  @top-right { content: var(--meta-title); font-size: var(--size-footer); color: var(--color-muted); }
  @bottom-right { content: counter(page); font-size: var(--size-footer); color: var(--color-ink-soft);
    margin-right: var(--page-number-outer-offset); }
}
@page cover {
  @top-left { content: none; } @top-right { content: none; } @bottom-right { content: none; }
}
.page-cover { page: cover; break-after: page; }
.page-toc { break-after: page; }

/* ---- 基础 ---- */
* { box-sizing: border-box; }
body { font-family: var(--font-sans); color: var(--color-ink); font-size: var(--size-body);
  line-height: var(--leading-body); margin: 0; }
p { margin: 0 0 0.5em 0; text-indent: 2em; }
h1, h2, h3 { line-height: var(--leading-heading); break-after: avoid; }
.block, figure, .module-unit, .tl-card { break-inside: avoid; }

/* ---- 封面 ---- */
.page-cover { position: relative; height: 257mm; }
.cover-band { height: var(--cover-band-height); background: var(--color-accent);
  border-radius: 0 0 var(--radius-lg) 0; }
.cover-title-block { position: absolute; top: var(--cover-title-top); left: 0; right: 0; padding: 0 20mm; }
.cover-series { font-size: var(--size-cover-subtitle); color: var(--color-muted); margin-bottom: 6mm; }
.cover-title { font-size: var(--size-cover-title); margin: 0 0 4mm 0; }
.cover-rule { width: 40mm; height: var(--cover-accent-rule); background: var(--color-accent); margin: 0 0 5mm 0; }
.cover-subtitle { font-family: var(--font-serif); font-size: var(--size-cover-subtitle); color: var(--color-ink-soft); }
.cover-meta { position: absolute; bottom: var(--cover-meta-bottom); left: 20mm; right: 20mm;
  font-size: var(--size-body-small); color: var(--color-ink-soft); }
.meta-row { margin: 1.5mm 0; }
.meta-row.muted { color: var(--color-muted); }

/* ---- 目录（target-counter 自动页码） ---- */
.page-toc { break-after: page; }
.toc-title { font-size: var(--size-h1); margin: 0 0 8mm 0; }
.toc-list { list-style: none; padding: 0; }
.toc-entry { display: flex; align-items: baseline; font-size: var(--size-toc);
  margin: 3mm 0; border-bottom: 1px dotted var(--color-line); padding-bottom: 1.5mm; }
.toc-link { color: var(--color-ink); text-decoration: none; }
.toc-dot { flex: 1; }
.toc-page::after { content: target-counter(attr(href url), page); color: var(--color-accent);
  font-family: var(--font-mono); }

/* ---- 章节 ---- */
.chapter { break-before: page; }
.chapter-col { min-width: 0; }
.chapter-title { font-size: var(--size-h1); border-bottom: 2px solid var(--color-accent);
  padding-bottom: 2mm; margin: 0 0 var(--block-gap) 0; }

/* ---- 语义块 ---- */
.block { border-radius: var(--radius-md); padding: 4mm 5mm; margin-bottom: var(--block-gap); }
.block-head { font-weight: 700; font-size: var(--size-h3); margin-bottom: 2mm; }
.key_point { background: var(--color-accent-soft); border-left: 3px solid var(--color-accent); }
.pitfall { background: var(--color-warn-soft); border-left: 3px solid var(--color-warn); }
.pf-wrong { color: var(--color-warn); }
.pf-correct { color: var(--color-note); }
.mnemonic { background: var(--color-note-soft); border-left: 3px solid var(--color-note); }
.mem-rhyme { font-family: var(--font-kai); font-size: var(--size-h3); text-indent: 0; }
.mem-note { color: var(--color-ink-soft); }
.example { background: var(--color-paper); border: 1px solid var(--color-line); }
.tag { font-weight: 700; color: var(--color-accent); }
.cite-line { margin-top: 2mm; }
.cite-chip { display: inline-block; font-family: var(--font-mono); font-size: var(--size-caption);
  color: var(--color-accent); border: 1px solid var(--color-line); border-radius: var(--radius-sm);
  padding: 0.5mm 2mm; margin-right: 1.5mm; }
.question .options { margin: 2mm 0 0 6mm; }
.answer { background: var(--color-accent-soft); }
.ans-text { font-weight: 700; text-indent: 0; }
.ans-explain { color: var(--color-ink-soft); }
.cite-ref { font-size: var(--size-caption); color: var(--color-ink-soft); text-indent: 0; }
.summary ul { margin: 0; padding-left: 6mm; }
.summary li { margin: 1.5mm 0; }
.diff { font-weight: 400; color: var(--color-muted); }

/* ---- 图表 ---- */
.figure, .table-block { margin-bottom: var(--block-gap); }
.figure svg, .hero svg, .annotated svg { width: 100%; height: auto; }
.caption { text-align: center; font-size: var(--size-caption); color: var(--color-ink-soft);
  margin-top: 2mm; text-indent: 0; }
.table-block table { width: 100%; border-collapse: collapse; font-size: var(--size-body-small);
  line-height: var(--leading-tight); }
.table-block th { background: var(--color-accent-soft); border: 1px solid var(--color-line);
  padding: 2mm 3mm; text-align: left; }
.table-block td { border: 1px solid var(--color-line); padding: 2mm 3mm; }
.table-note, .compare-unit { font-size: var(--size-caption); color: var(--color-ink-soft);
  text-indent: 0; margin-top: 2mm; }

/* ---- 组件 1：主视觉页 ---- */
.hero svg { height: var(--hero-image-height); }
.hero-band { position: relative; background: var(--color-paper); padding: 3mm 0; }
.hero-title { font-size: var(--size-h2); font-weight: 700; }
.hero-lede { font-size: var(--size-body-small); color: var(--color-ink-soft); }

/* ---- 组件 2：模块并列页 ---- */
.modules { display: flex; gap: var(--grid-gutter); }
.module-sidebar { width: var(--modules-sidebar-width); flex: none; display: flex;
  flex-direction: column; gap: var(--modules-unit-gap); }
.module-unit { border: 1px solid var(--color-line); border-radius: var(--radius-md); padding: 3mm 4mm; }
.unit-label { font-size: var(--size-caption); color: var(--color-muted); }
.unit-title { font-weight: 700; margin: 1mm 0 2mm 0; }
.module-unit ul { margin: 0; padding-left: 5mm; }

/* ---- 组件 3：标注图页 ---- */
.ann-list { margin: 3mm 0; padding-left: 6mm; }
.ann-label { font-family: var(--font-mono); color: var(--color-accent); }
.legend { width: 100%; border-collapse: collapse; font-size: var(--size-body-small); }
.legend td { border-top: 1px solid var(--color-line); padding: 2mm 3mm; }

/* ---- 组件 4：时间线页 ---- */
.tl-axis { border-left: var(--timeline-axis-width) solid var(--timeline-axis-color);
  padding-left: 8mm; }
.tl-card { width: var(--timeline-card-width); margin-bottom: var(--timeline-card-gap); }
.tl-year { font-family: var(--font-mono); font-size: var(--size-caption); color: var(--color-accent); }
.tl-title { font-weight: 700; }
.tl-detail { font-size: var(--size-body-small); color: var(--color-ink-soft); }

/* ---- 组件 5：对照表页 ---- */
.compare th:first-child, .compare td:first-child { width: var(--compare-first-col); }
"""


# --------------------------------------------------------------------------- #
# 入口
# --------------------------------------------------------------------------- #
def main() -> int:
    ap = argparse.ArgumentParser(description="排版模板渲染引擎")
    ap.add_argument("--content", default=str(DEFAULT_CONTENT))
    ap.add_argument("--tokens", default=str(DEFAULT_TOKENS))
    ap.add_argument("--schema", default=str(DEFAULT_SCHEMA))
    ap.add_argument("--variant", choices=VARIANTS, default="infographic",
                    help="版式：textbook 教材体 / infographic 信息图体 / notebook 手账体")
    ap.add_argument("--stage", choices=STAGES, default="generic",
                    help="学段：generic / k12-1-3 / k12-2-4 / k12-5-9（GB/T 18358-2009）")
    ap.add_argument("--level", choices=("常规", "进阶"), default="常规",
                    help="难度档（内控，记录于封面与评分结果）")
    ap.add_argument("--length", choices=("常规", "精简", "题卡"), default="常规",
                    help="篇幅档（内控，记录于封面与评分结果）")
    ap.add_argument("--out", default="out/样张.pdf")
    ap.add_argument("--html-out", default="")
    ap.add_argument("--registry", default=str(DEFAULT_REGISTRY))
    args = ap.parse_args()

    tokens = load_tokens(Path(args.tokens))
    content = json.loads(Path(args.content).read_text(encoding="utf-8"))
    schema = json.loads(Path(args.schema).read_text(encoding="utf-8"))

    errs = validate_content(content, schema)
    if errs:
        print("[schema 校验未过]")
        for e in errs:
            print(" -", e)
        return 2

    flat = resolve_overrides(tokens, args.variant, args.stage)
    # 注入封面元信息供 @page 使用
    flat["meta-series"] = {"value": content["meta"].get("series", "")}
    flat["meta-title"] = {"value": content["meta"].get("title", "")}

    html_str = render_html(content, flat, args.variant, args.stage, args.level, args.length)

    out_pdf = Path(args.out)
    if not out_pdf.is_absolute():
        out_pdf = BASE_DIR / out_pdf
    out_pdf.parent.mkdir(parents=True, exist_ok=True)

    html_out = args.html_out or str(out_pdf.with_suffix(".html"))
    Path(html_out).write_text(html_str, encoding="utf-8")

    from weasyprint import HTML
    HTML(string=html_str, base_url=str(BASE_DIR)).write_pdf(str(out_pdf))

    # 页数（pdfminer，不依赖 pymupdf）
    pages = 0
    try:
        from pdfminer.high_level import extract_text
        from pdfminer.pdfparser import PDFParser
        from pdfminer.pdfdocument import PDFDocument
        with open(out_pdf, "rb") as f:
            doc = PDFDocument(PDFParser(f))
            pages = len(list(doc.catalog.get("Pages", {}).resolve().get("Kids", []))) if doc.catalog else 0
    except Exception as e:  # noqa: BLE001
        print(f"[页数统计失败] {e}")

    print(f"[build] variant={args.variant} stage={args.stage}")
    print(f"[build] HTML: {html_out}")
    print(f"[build] PDF : {out_pdf}（约 {pages} 页）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
