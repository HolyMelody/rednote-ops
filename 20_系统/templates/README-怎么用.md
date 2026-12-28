# 排版模板使用说明（一变多 + 出片门禁）

本地模板与出片流水线，不接飞书、不写采集。写作者只填语义标签，样式由令牌与引擎接管。

## 一、目录结构

```
排版模板/
├── tokens.json            # 排版令牌（机器可读）：字体/字号阶梯/行距/页边距/栅格/色板/圆角/图标/封面栅格/组件令牌/变体预设
├── tokens.css             # 排版令牌（样式可读），与 tokens.json 取值一一对应，含用途注释与标准依据
├── content.schema.json     # 内容语义 Schema：块级标签、字段约束、版本与批次字段
├── content.json            # 样张内容（写作者入口）
├── content.showcase.json   # 五组件样张内容
├── build.py               # 渲染引擎：content.json + tokens → HTML（CSS Paged Media）→ PDF
├── score.py                # 评分器：100 分制五维，自动检查 + 人工清单，输出 score.json
├── components/             # DK 五组件可复用片段
│   ├── component-hero.html         # 1 主视觉页
│   ├── component-modules.html       # 2 模块并列页
│   ├── component-annotated.html     # 3 标注图页
│   ├── component-timeline.html      # 4 时间线页
│   └── component-compare.html       # 5 对照表页
├── assets/                 # 内嵌 SVG 素材
└── out/                    # 出片产物（PDF / HTML / score.json / 对照说明）
```

## 二、三步出片

### 第 1 步：填内容

编辑 `content.json`：只填语义块，不写样式。块级标签：

| 标签 | 用途 |
|---|---|
| `key_point` | 要点 |
| `pitfall` | 易错点（可带 wrong / correct） |
| `mnemonic` | 口诀 / 记忆句 |
| `example` | 举例（场景 + 结论） |
| `figure` | 插图（图注编号自动连续） |
| `table` | 表格（表注编号自动连续） |
| `question` | 题卡题干 |
| `answer` | 答案与解析 |
| `cite` | 引用条目（R-/C-/T-/K- 编号） |
| `summary` | 收束要点列表 |
| `hero` | 组件 1：主视觉页 |
| `modules` | 组件 2：模块并列页 |
| `annotated_figure` | 组件 3：标注图页 |
| `timeline` | 组件 4：时间线页 |
| `compare` | 组件 5：对照表页（单位行 + 表注） |

`meta` 必带字段：`title`、`batch_no`、`schema_version`、`content_version`、`data_version`、`rule_version`、`ai_status`（`human_only` / `ai_assisted` / `ai_reviewed`）。引用编号须能在 `../索引注册表.tsv` 中查到。

### 第 2 步：出 PDF

```bash
# 标准样张（信息图体 · 通用学段）
python3 build.py --content content.json --variant infographic --stage generic --out out/样张.pdf

# 三套版式
python3 build.py --content content.json --variant textbook    --out out/样张-教材体.pdf
python3 build.py --content content.json --variant infographic --out out/样张-信息图体.pdf
python3 build.py --content content.json --variant notebook    --out out/样张-手账体.pdf

# 五组件样张
python3 build.py --content content.showcase.json --variant infographic --out out/组件样张.pdf
```

引擎产物：同名 `.html`（CSS Paged Media，`@page` / 页眉书眉 / 页码 / `target-counter` 目录页码）+ `.pdf`。

### 第 3 步：打分过门

```bash
python3 score.py --content content.json --pdf out/样张.pdf --out out/score.json
```

终端输出五维得分、每条检查的依据与证据行、阈值结论；`score.json` 落盘同结构数据。

## 三、变体参数表

### 版式（--variant，三套，共用一套令牌）

| 取值 | 版式 | 口径 | 栅格 | 行距 | 留白 |
|---|---|---|---|---|---|
| `textbook` | 教材体 | 章扉页 + 习题页，层级清楚 | 单栏 | 正文行距 | 常规 |
| `infographic` | 信息图体 | DK 五组件为主，灰字拆 nuggets | 双栏令牌 | 正文行距 | 常规 |
| `notebook` | 手账体 | 单页一主题，批注块 + 贴纸位 | 单栏 | 松行距 | 大留白（上下左右 26mm） |

### 难度与篇幅（--level / --length，内控记录项）

| 参数 | 取值 | 口径 |
|---|---|---|
| `--level` | `常规` / `进阶` | 难度档，记录于封面与评分结果；版式不随难度跳档 |
| `--length` | `常规` / `精简` / `题卡` | 篇幅档，记录于封面与评分结果 |

### 学段（--stage，GB/T 18358-2009 学段字号参数化）

| 取值 | 适用 | 正文字号 | 字体档 | 依据 |
|---|---|---|---|---|
| `generic` | 通用 | 10.5pt（5 号） | sans | CY/T 120—2015 正文 5 号 |
| `k12-1-3` | 1–3 年级 | 16pt | kai（正楷） | GB/T 18358-2009，21P~16P 正楷 |
| `k12-2-4` | 2–4 年级 | 14pt | sans | GB/T 18358-2009，14P |
| `k12-5-9` | 5–9 年级与高中 | 12pt | serif（书宋） | GB/T 18358-2009，12P 书宋 |

## 四、自动检查与人工清单

### 评分维度（100 分制）

| 维度 | 分值 | 检查项 |
|---|---|---|
| ① 版式合规 | 25 | 字号阶梯与正文达标、页边距国标留白、行距区间、目录页码一致、无孤立标题、无空页 |
| ② 图文完整 | 20 | 配图密度、章节扉页、图注/表注编号连续、封面目录齐全 |
| ③ 内容正确 | 25 | cite 编号注册表可溯、题卡配比、版本四项对齐、人工抽检清单 |
| ④ 体例一致 | 15 | 标题不跳级、编号连续、标点全角、单位一致、段首缩进两汉字、术语统一 |
| ⑤ 卖相可读 | 15 | **人工**：封面、视觉密度、留白，三档判定 |

### 已自动化（score.py 回读 HTML / PDF / 注册表）

- 字号是否只取自令牌阶梯；正文是否 ≥10.5pt（CY/T 120—2015）。
- 页边距：订口 >20mm、天头/地脚/切口 >15mm（CY/T 120—2015）；边空 ≥7mm（CY/T 200—2019）；页码距切口 ≥5mm（CY/T 120）/ ≥3mm（CY/T 200）。
- 行距系数落在字号 50%–100%（clreq）；行距 ≥1.8mm（CY/T 120）。
- 目录页码与 PDF 实际起页逐页比对。
- 配图密度、扉页、图/表编号连续性、封面目录存在性。
- cite 编号与 `索引注册表.tsv` 比对；题答配比；版本四项语义版本格式。
- 标题层级、编号断号、半角标点夹用、单位行、段首缩进、术语命中。

### 必须人工（score.py 只出清单，不代判）

- ⑤ 卖相可读性三档判定：封面层级、密度与留白平衡、通读舒适度。
- ③ 抽检 10% 块的事实核对、引用准确性与表述质量（清单见 `score.json` 的 `manual_review_list`）。

### 阈值结论

- **≥90** 可上架；**75–89** 可发但记待改；**<75** 不出片。

## 五、令牌改动影响面

改 `tokens.json`（或 `tokens.css` 对齐值），不改内容文案：

| 改动令牌 | 影响面 | 不影响 |
|---|---|---|
| 字号阶梯 / 行距 | 全部正文块、标题、表格、题卡的字号与行高 | 文案、编号、引用关系 |
| 页边距 / 栅格 | 版心尺寸、页眉书眉与页码位置 | 内容顺序 |
| 色板（主色 / 易错 / 口诀 / 底色） | 封面色带、标题线、块侧边条、标签、表头、时间轴、目录页码 | 文案与编号 |
| 圆角 / 图标尺寸 | 卡片、标签、图标视觉 | 信息结构 |
| 封面栅格 | 封面标题、副标题、元信息排布 | 内页 |
| 组件令牌 | 对应组件的图高、侧栏宽、卡片宽、引线、贴纸位 | 其他组件 |

注意：内嵌 SVG 素材内部的 `stroke` / `fill` 属资产层，不随令牌自动切换；改主色后需同步改素材（见 `out/对照说明.md` 与已知不足）。

## 六、DK 三条版式机制

1. **图文共叙**：图与文是两条并行线索互相支撑，图不是配图。主视觉页、标注图页都要求图文各自承担信息量。
2. **模块化叙事**：正文旁挂独立小单元（简史 / 人物 / 档案），单元可单独抽换，不依赖正文长句连贯。
3. **灰字拆成 nuggets**：整页灰字拆成一口一块的非线性短块，每块承担单一信息，配承担信息量的图；对照组件与时间线卡片按此口径组织。

## 七、标准依据

- CY/T 120—2015《学术出版规范 图书版式》：https://www.nppa.gov.cn/xxgk/fdzdgknr/hybz/202210/P020221004608739011106.pdf
- CY/T 200—2019《书刊印刷通用设计规范》：https://www.nppa.gov.cn/xxgk/fdzdgknr/hybz/202210/P020221004608939949819.pdf
- GB/T 18358-2009《中小学教科书幅面尺寸及版面通用要求》：学段字号四类。
- W3C clreq《中文排版需求》：https://w3c.github.io/clreq/ （行距比例、段首缩进、避头尾与标点挤压）

标准未规定的项（阶梯层级数、题卡配比阈值、密度页数比等）在 score.py 中标注「内控」。
