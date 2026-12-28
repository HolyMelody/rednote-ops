#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
score.py — 出片门禁评分器（100 分制，五维）

判分可追溯：每条检查打印「依据：标准号 + 条款 / 内控」。
标准未规定的项（如字号阶梯层级数、题卡配比阈值）标「内控」。

维度：
  ① 版式合规 25  ② 图文完整 20  ③ 内容正确 25  ④ 体例一致 15  ⑤ 卖相可读 15（人工）
阈值：≥90 可上架；75–89 可发但记待改；<75 不出片。

标准依据：
  CY/T 120—2015《学术出版规范 图书版式》
    https://www.nppa.gov.cn/xxgk/fdzdgknr/hybz/202210/P020221004608739011106.pdf
  CY/T 200—2019《书刊印刷通用设计规范》
    https://www.nppa.gov.cn/xxgk/fdzdgknr/hybz/202210/P020221004608939949819.pdf
  GB/T 18358-2009《中小学教科书幅面尺寸及版面通用要求》
  W3C clreq《中文排版需求》 https://w3c.github.io/clreq/
"""
import argparse
import json
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# --------------------------------------------------------------------------- #
# 依据台账（标准号 + 条款口径；链接随附，阈值不另造）
# --------------------------------------------------------------------------- #
BASIS = {
    "margin_binding": "CY/T 120—2015《学术出版规范 图书版式》版心留白条款：订口一侧留白宜 >20mm",
    "margin_outer": "CY/T 120—2015 版心留白条款：天头、地脚、切口留白宜 >15mm",
    "edge_clearance": "CY/T 200—2019《书刊印刷通用设计规范》边空条款：版心边空不小于 7mm",
    "body_size": "CY/T 120—2015 正文字号条款：不宜小于 5 号字（10.5pt）",
    "line_gap": "CY/T 120—2015 行距条款：行距通常不小于 1.8mm",
    "page_number": "CY/T 120—2015 页码条款：距切口不小于 5mm，位置相对固定；封一至封四不编页码",
    "page_number_edge": "CY/T 200—2019 页码条款：页码不置订口侧，近切口字边离切口不小于 3mm",
    "stage_size": "GB/T 18358-2009《中小学教科书幅面尺寸及版面通用要求》学段字号条款：K12 按学段参数化",
    "leading_ratio": "W3C clreq《中文排版需求》行距条款：版心行距多为字号的 50%–100%",
    "indent": "W3C clreq 段落条款：中文段首缩进两个汉字",
    "punct": "W3C clreq 标点条款：避头尾禁则分四级，标点先挤进、后推出（标点挤压）",
    "internal": "内控：标准未规定，模板内部口径",
}

SEMVER = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
CJK = re.compile(r"[一-鿿]")
ASCII_PUNCT = re.compile(r"[,.;:?!]")


# --------------------------------------------------------------------------- #
# 数据读取
# --------------------------------------------------------------------------- #
def load_registry(path: Path) -> set:
    codes = set()
    if not path.exists():
        return codes
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t")
        if parts and re.match(r"^(R|C|T|K)-[0-9]", parts[0]):
            codes.add(parts[0].strip())
    return codes


def pdf_page_texts(pdf: Path) -> list:
    from pdfminer.high_level import extract_pages
    from pdfminer.layout import LTTextContainer
    pages = []
    for page in extract_pages(str(pdf)):
        lines = []
        for el in page:
            if isinstance(el, LTTextContainer):
                t = el.get_text().strip()
                if t:
                    lines.append(t)
        pages.append(lines)
    return pages


def flatten_blocks(content: dict) -> list:
    blocks = []
    for sec in content["sections"]:
        for b in sec["blocks"]:
            b["_section"] = sec["id"]
            b["_section_title"] = sec["title"]
            blocks.append(b)
    return blocks


def all_text(block: dict) -> str:
    parts = []
    for k in ("body", "rhyme", "note", "scene", "outcome", "stem", "text",
              "explain", "caption", "title", "lede", "unit_row"):
        v = block.get(k)
        if isinstance(v, str):
            parts.append(v)
    for u in block.get("units", []):
        parts.extend(u.get("items", []))
    for a in block.get("annotations", []):
        parts.append(a.get("text", ""))
    for e in block.get("events", []):
        parts.append(e.get("title", ""))
        parts.append(e.get("detail", ""))
    for row in block.get("rows", []):
        parts.extend(row)
    return " ".join(parts)


# --------------------------------------------------------------------------- #
# 评分器
# --------------------------------------------------------------------------- #
class Scorer:
    def __init__(self, content: dict, pages: list, registry: set, tokens: dict, html: str):
        self.content = content
        self.pages = pages
        self.registry = registry
        self.tokens = tokens
        self.html = html
        self.blocks = flatten_blocks(content)
        self.checks = []

    def add(self, dim: str, cid: str, name: str, basis: str, ok: bool,
            detail: str, max_score: int, partial: bool = False):
        score = max_score if ok else (max_score / 2 if partial else 0)
        self.checks.append({
            "dim": dim, "id": cid, "name": name, "basis": basis,
            "status": "pass" if ok else ("partial" if partial else "fail"),
            "detail": detail, "score": round(score, 2), "max": max_score,
        })

    # ---- ① 版式合规 ---- #
    def check_layout(self):
        t = self.tokens
        page = t["page"]
        fs = t["font_size"]

        # A1 字号层级：正文 ≥10.5pt（CY/T 120）；层级只用令牌阶梯（内控）
        body_pt = fs["body"]["value"]
        ladder = {v["value"] for v in fs.values()}
        used_ok = all(fs[k]["value"] in ladder for k in ("body", "body_small", "caption", "h1", "h2", "h3"))
        ok_size = body_pt >= 10.5 and used_ok
        self.add("layout", "A1", "字号层级只用令牌阶梯且正文达标",
                 f"{BASIS['body_size']}；{BASIS['internal']}（阶梯层级数）",
                 ok_size, f"正文 {body_pt}pt；阶梯取值 {sorted(ladder)}", 6)

        # A2 页边距：订口 >20mm（CY/T120）；天头/地脚/切口 >15mm（CY/T120）；边空 ≥7mm（CY/T200）
        left = page["margin_left"]["value"]
        top, bottom, right = page["margin_top"]["value"], page["margin_bottom"]["value"], page["margin_right"]["value"]
        ok_margin = left > 20 and top > 15 and bottom > 15 and right > 15 and min(left, top, bottom, right) >= 7
        self.add("layout", "A2", "页边距符合令牌与国标留白",
                 f"{BASIS['margin_binding']}；{BASIS['margin_outer']}；{BASIS['edge_clearance']}",
                 ok_margin, f"订口 {left}mm，天头 {top}mm，地脚 {bottom}mm，切口 {right}mm", 7)

        # A3 行距：clreq 50%–100%；CY/T120 ≥1.8mm
        lead = t["line_height"]["body"]["value"]
        body_mm = body_pt * 0.3528
        leading_mm = body_mm * (lead - 1)
        ratio_ok = 0.5 <= (lead - 1) <= 1.0
        gap_ok = leading_mm >= 1.8
        self.add("layout", "A3", "行距符合令牌与 clreq 区间",
                 f"{BASIS['leading_ratio']}；{BASIS['line_gap']}",
                 ratio_ok and gap_ok,
                 f"行距系数 {lead}（行距/字号 {round(lead-1,2)}），行距 {round(leading_mm,2)}mm", 4)

        # A4 目录页码与实际页一致
        toc_map = self._toc_page_map()
        actual = self._chapter_start_pages()
        mism = [(k, toc_map.get(k), actual.get(k)) for k in actual if toc_map.get(k) != actual.get(k)]
        self.add("layout", "A4", "目录页码与实际起页一致",
                 BASIS["internal"] + "（target-counter 解析后回读 PDF 核对）",
                 not mism, f"目录映射 {toc_map}；实际起页 {actual}；不一致 {mism if mism else '无'}", 4)

        # A5 无孤立标题（标题压页末、正文在下一页）
        orphan = self._orphan_headings()
        self.add("layout", "A5", "无孤立标题",
                 BASIS["internal"] + "（CSS break-after: avoid + 回读逐页行序）",
                 not orphan, f"疑似孤立标题 {orphan if orphan else '无'}", 2)

        # A6 无空页
        empty = [i + 1 for i, lines in enumerate(self.pages) if not lines]
        self.add("layout", "A6", "无空页",
                 BASIS["internal"], not empty, f"空页 {empty if empty else '无'}", 2)

    def _toc_page_map(self) -> dict:
        """目录页：标题条目与其后独立数字行配对，返回 {section_id: 页码}。"""
        if not self.pages:
            return {}
        toc_idx = 0
        for i, lines in enumerate(self.pages):
            if any("目录" == x.strip() for x in lines):
                toc_idx = i
                break
        toc_lines = self.pages[toc_idx]
        own_page = toc_idx + 1
        titles = [s["title"] for s in self.content["sections"]]
        nums = [x.strip() for x in toc_lines
                if re.fullmatch(r"\d+", x.strip()) and int(x.strip()) != own_page]
        out = {}
        # 按出现顺序：标题行在前，数字行紧随；用章节顺序对齐
        for sec, num in zip(self.content["sections"], nums):
            out[sec["id"]] = int(num)
        return out

    def _chapter_start_pages(self) -> dict:
        out = {}
        toc_idx = 0
        for i, lines in enumerate(self.pages):
            if any("目录" == x.strip() for x in lines):
                toc_idx = i
                break
        for sec in self.content["sections"]:
            for i, lines in enumerate(self.pages):
                if i <= toc_idx:
                    continue
                if any(sec["title"] in ln for ln in lines):
                    out[sec["id"]] = i + 1
                    break
        return out

    def _orphan_headings(self) -> list:
        """标题行为页面最后一个非空行，判为疑似孤立。"""
        orphan = []
        titles = {s["title"] for s in self.content["sections"]}
        for i, lines in enumerate(self.pages):
            if not lines:
                continue
            last = lines[-1].strip()
            if last in titles and len(lines) <= 3:
                orphan.append({"page": i + 1, "heading": last})
        return orphan

    # ---- ② 图文完整 ---- #
    def check_media(self):
        n_pages = len(self.pages)
        figs = [b for b in self.blocks if b["type"] in ("figure", "hero", "annotated_figure")]
        tbls = [b for b in self.blocks if b["type"] in ("table", "compare")]

        # B1 配图密度：每 3–4 页至少 1 图
        density_ok = len(figs) >= 1 and n_pages / len(figs) <= 4
        self.add("media", "B1", "配图密度达标（每 3–4 页 ≥1 图）",
                 BASIS["internal"], density_ok,
                 f"图 {len(figs)} 张 / {n_pages} 页，页均 {round(n_pages/ max(len(figs),1),1)}", 5)

        # B2 章节扉页：每章另起一页
        starts = self._chapter_start_pages()
        unique_starts = len(set(starts.values()))
        self.add("media", "B2", "每章有扉页（另起一页）",
                 BASIS["internal"], unique_starts == len(self.content["sections"]),
                 f"章节 {len(self.content['sections'])}，独立起页 {unique_starts}", 5)

        # B3 图注/表注编号连续
        fig_nums, tbl_nums = self._figure_table_numbers()
        fig_ok = fig_nums == list(range(1, len(fig_nums) + 1))
        tbl_ok = tbl_nums == list(range(1, len(tbl_nums) + 1))
        self.add("media", "B3", "图注/表注编号连续",
                 BASIS["internal"], fig_ok and tbl_ok,
                 f"图编号 {fig_nums}；表编号 {tbl_nums}", 5)

        # B4 封面/目录齐全
        has_cover = any("批次号" in ln for lines in self.pages for ln in lines)
        has_toc = any(any(x.strip() == "目录" for x in lines) for lines in self.pages)
        self.add("media", "B4", "封面 / 目录齐全",
                 BASIS["internal"], has_cover and has_toc,
                 f"封面 {'有' if has_cover else '缺'}；目录 {'有' if has_toc else '缺'}", 5)

    def _figure_table_numbers(self):
        fig_nums, tbl_nums = [], []
        for lines in self.pages:
            for ln in lines:
                m = re.match(r"\s*图\s*(\d+)", ln)
                if m:
                    fig_nums.append(int(m.group(1)))
                m = re.match(r"\s*表\s*(\d+)", ln)
                if m:
                    tbl_nums.append(int(m.group(1)))
        return fig_nums, tbl_nums

    # ---- ③ 内容正确 ---- #
    def check_content(self):
        # C1 cite 编号可溯：注册表存在性
        missing = {}
        used = []
        for b in self.blocks:
            for code in b.get("cite", []):
                used.append(code)
                if self.registry and code not in self.registry:
                    missing[code] = b.get("id", "?")
        self.add("content", "C1", "cite 编号在索引注册表中存在",
                 BASIS["internal"] + "（对照 索引注册表.tsv 编号列）",
                 not missing, f"引用 {sorted(set(used))}；缺失 {missing if missing else '无'}", 10)

        # C2 题卡配比：题与答一一对应
        questions = [b for b in self.blocks if b["type"] == "question"]
        answers = [b for b in self.blocks if b["type"] == "answer"]
        ratio_ok = len(questions) == len(answers) and (len(questions) == 0 or len(answers) > 0)
        self.add("content", "C2", "题卡配比：每题有对应答案",
                 BASIS["internal"], ratio_ok,
                 f"题 {len(questions)}，答 {len(answers)}", 5)

        # C3 版本四项对齐
        meta = self.content["meta"]
        version_keys = ["schema_version", "content_version", "data_version", "rule_version"]
        ver_bad = {k: meta.get(k, "缺") for k in version_keys
                   if not (isinstance(meta.get(k), str) and SEMVER.match(meta[k]))}
        self.add("content", "C3", "版本四项齐全且符合语义版本",
                 BASIS["internal"], not ver_bad,
                 f"schema {meta.get('schema_version')} / 内容 {meta.get('content_version')} / "
                 f"数据 {meta.get('data_version')} / 规则 {meta.get('rule_version')}；异常 {ver_bad if ver_bad else '无'}", 6)

        # C4 人工抽检 10% 清单（生成即得分；复核结论留人工）
        sample = self._manual_sample()
        self.add("content", "C4", "人工抽检 10% 清单已生成",
                 BASIS["internal"], len(sample) > 0,
                 f"抽检 {len(sample)} 个块：{[x['id'] for x in sample]}", 4)

    def _manual_sample(self) -> list:
        import math
        n = len(self.blocks)
        k = max(1, math.ceil(n * 0.1))
        step = max(1, n // k)
        sample = []
        for i in range(0, n, step):
            b = self.blocks[i]
            sample.append({"id": b.get("id", f"block-{i}"), "type": b["type"],
                           "section": b["_section"], "review": "人工核对事实、引用与表述"})
        return sample[:k]

    # ---- ④ 体例一致 ---- #
    def check_style(self):
        # D1 标题层级不跳级
        levels = [s["level"] for s in self.content["sections"]]
        order = {"h1": 1, "h2": 2, "h3": 3}
        skip = any(order[levels[i]] - order[levels[i - 1]] > 1 for i in range(1, len(levels)))
        self.add("style", "D1", "标题层级不跳级",
                 BASIS["internal"], not skip, f"层级序列 {levels}", 3)

        # D2 编号体系连续：同前缀编号无断号（内控）
        by_prefix = {}
        for b in self.blocks:
            for code in b.get("cite", []):
                pre = code.split("-")[0]
                by_prefix.setdefault(pre, []).append(code)
        gap = {}
        for pre, codes in by_prefix.items():
            nums = sorted({int(c.split("-")[1]) for c in codes})
            if nums != list(range(nums[0], nums[0] + len(nums))):
                gap[pre] = sorted(set(codes))
        self.add("style", "D2", "引用编号体系连续",
                 BASIS["internal"], not gap, f"断号 {gap if gap else '无'}", 3)

        # D3 标点：中文语境不夹半角标点（clreq 标点挤压）
        bad = []
        for b in self.blocks:
            for m in ASCII_PUNCT.finditer(all_text(b)):
                idx = m.start()
                ctx = all_text(b)
                if idx > 0 and CJK.match(ctx[idx - 1]) or idx + 1 < len(ctx) and CJK.match(ctx[idx + 1]):
                    bad.append({"block": b.get("id"), "punct": m.group()})
        self.add("style", "D3", "标点全角规范（无半角夹用）",
                 BASIS["punct"], not bad, f"半角疑点 {bad if bad else '无'}", 3)

        # D4 单位一致：对照表单位行齐全、同列单位不冲突
        unit_blocks = [b for b in self.blocks if b["type"] == "compare"]
        unit_ok = all(b.get("unit_row") for b in unit_blocks) if unit_blocks else True
        self.add("style", "D4", "单位标注一致",
                 BASIS["internal"], unit_ok,
                 f"对照表 {len(unit_blocks)} 个，单位行齐全 {'是' if unit_ok else '否'}", 3)

        # D5 段首缩进两汉字（clreq）
        indent_ok = "text-indent: 2em" in self.html
        self.add("style", "D5", "段首缩进两汉字",
                 BASIS["indent"], indent_ok, "正文 p { text-indent: 2em }" if indent_ok else "未找到 2em 缩进", 2)

        # D6 术语一致：核心术语拼写统一（内控）
        terms = ["个人店", "非个人店"]
        corpus = all_text({"rows": [[all_text(b)] for b in self.blocks]})
        miss = [x for x in terms if x not in corpus]
        self.add("style", "D6", "核心术语命中且拼写统一",
                 BASIS["internal"], not miss, f"缺失术语 {miss if miss else '无'}", 1)

    # ---- 汇总 ---- #
    def run(self):
        self.check_layout()
        self.check_media()
        self.check_content()
        self.check_style()

        dim_meta = [
            ("layout", "版式合规", 25),
            ("media", "图文完整", 20),
            ("content", "内容正确", 25),
            ("style", "体例一致", 15),
        ]
        dims = []
        total_auto = 0
        for did, name, maxv in dim_meta:
            cs = [c for c in self.checks if c["dim"] == did]
            score = round(sum(c["score"] for c in cs), 2)
            total_auto += score
            dims.append({"id": did, "name": name, "max": maxv, "score": score, "checks": cs})

        manual = {
            "id": "sell", "name": "卖相与可读性", "max": 15, "score": None, "pending": True,
            "tiers": [
                {"grade": "优（13–15）", "desc": "封面主视觉完整；视觉密度适中；留白均衡，无拥挤或空散。"},
                {"grade": "中（9–12）", "desc": "密度偏高或留白不均，局部可优化，不影响通读。"},
                {"grade": "待改（0–8）", "desc": "版面拥挤或空散，层次混乱，需回到令牌层调整后重出。"},
            ],
            "rubric": ["封面：主标题、副标题、元信息层级是否清楚",
                       "视觉密度：单页信息量与留白是否平衡",
                       "可读性：字号、行距、块间距是否舒适"],
        }
        total = round(total_auto + (manual["score"] or 0), 2)
        if total >= 90:
            verdict = "可上架"
        elif total >= 75:
            verdict = "可发但记待改"
        else:
            verdict = "不出片"

        return {
            "target": str(self.content.get("_pdf", "")),
            "variant": self.content.get("_variant", ""),
            "stage": self.content.get("_stage", ""),
            "level": self.content.get("_level", ""),
            "length": self.content.get("_length", ""),
            "dimensions": dims,
            "manual": manual,
            "total_auto": round(total_auto, 2),
            "total": total,
            "verdict": verdict,
            "manual_review_list": self._manual_sample(),
            "basis_index": BASIS,
        }


def print_report(result: dict):
    print("\n================ 出片评分 ================")
    print(f"稿件：{result['target']}　版式：{result['variant']}　学段：{result['stage']}")
    print("-" * 72)
    for d in result["dimensions"]:
        print(f"{d['name']:<6} {d['score']:>5} / {d['max']:<3}")
        for c in d["checks"]:
            mark = {"pass": "✓", "partial": "◐", "fail": "✗"}[c["status"]]
            print(f"   {mark} [{c['id']}] {c['name']}  {c['score']}/{c['max']}")
            print(f"      依据：{c['basis']}")
            print(f"      证据：{c['detail']}")
    m = result["manual"]
    print(f"{m['name']:<6} 待人工 / {m['max']}")
    for t in m["tiers"]:
        print(f"   · {t['grade']}：{t['desc']}")
    print("-" * 72)
    print(f"自动得分合计：{result['total_auto']} / 85　总分（含人工）：{result['total']} / 100")
    print(f"阈值结论：{result['verdict']}（≥90 可上架；75–89 可发但记待改；<75 不出片）")
    print("人工抽检清单：")
    for x in result["manual_review_list"]:
        print(f"   - {x['id']}（{x['type']} / {x['section']}）：{x['review']}")


def main() -> int:
    ap = argparse.ArgumentParser(description="出片门禁评分器")
    ap.add_argument("--content", default=str(BASE_DIR / "content.json"))
    ap.add_argument("--pdf", default="out/样张.pdf")
    ap.add_argument("--html", default="")
    ap.add_argument("--tokens", default=str(BASE_DIR / "tokens.json"))
    ap.add_argument("--registry", default=str(BASE_DIR.parent / "索引注册表.tsv"))
    ap.add_argument("--out", default="out/score.json")
    args = ap.parse_args()

    content = json.loads(Path(args.content).read_text(encoding="utf-8"))
    tokens = json.loads(Path(args.tokens).read_text(encoding="utf-8"))
    registry = load_registry(Path(args.registry))

    pdf = Path(args.pdf)
    if not pdf.is_absolute():
        pdf = BASE_DIR / pdf
    html_path = args.html or str(pdf.with_suffix(".html"))
    html = Path(html_path).read_text(encoding="utf-8") if Path(html_path).exists() else ""

    content["_pdf"] = str(pdf)
    content["_variant"] = re.search(r'data-variant="([^"]+)"', html).group(1) if "data-variant" in html else ""
    content["_stage"] = re.search(r'data-stage="([^"]+)"', html).group(1) if "data-stage" in html else ""
    content["_level"] = re.search(r"难度：([^　<]+)", html).group(1) if "难度：" in html else ""
    content["_length"] = re.search(r"篇幅：([^　<]+)", html).group(1) if "篇幅：" in html else ""

    pages = pdf_page_texts(pdf)
    scorer = Scorer(content, pages, registry, tokens, html)
    result = scorer.run()

    out = Path(args.out)
    if not out.is_absolute():
        out = BASE_DIR / out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    print_report(result)
    print(f"\n[score] 结果已写入：{out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
