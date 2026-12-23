# 选品数据（小红书虚拟资料市场 · 本地正本）

> 一句话：这是**流量蜂虚拟选品中心 2026-12-20 19:01:37 版全量前台导出**的落库结果，以及在此基础上自己分赛道、算价带、算单件产出得到的统计与图。
> 口径红线：**非实时、非官方**；GMV 是"价格 × 已售"的粗估量级，只用于结构判断，**不做金额核算**；本目录不出网、不做对外榜单。

- 数据版本：`2026-12-20 19:01:37`（站点自报）
- 落库/导出时间：`2026-12-23 09:27`
- 从云主机搬运到本机：`2026-12-23 13:4x`（原交付短链已 404，改从云主机原件直取；详见下"来源与存活核查"）

---

## 一、文件清单（口径 / 行数 / 生成脚本）

### 1. 原始导出（不入库，只在本机与 251 冷备）

| 文件 | 大小 | 行数 | 列（顺序即数组下标） | 说明 |
|---|---|---|---|---|
| `llf_goods_all.json` | 5,985,213 B | **30,887** | `0 name, 1 cate, 2 shop, 3 price, 4 sales, 5 fans, 6 shop_sales, 7 shop_growth, 8 growth, 9 prec, 10 pid` | 前台全量商品导出，**未清洗**。`cate` 是平台分类（大量"未归类"） |
| `llf_shops_all.json` | 691,817 B | **8,835** | `0 name, 1 shop_sales, 2 fans, 3 growth, 4 id` | 店铺维度导出：粉丝、店铺累计已售、店铺日增 |
| `fetch.json` | 49,938 B | — | JSON：`ok/identity/data/citations` | 交付文档（手册）在飞书 docx 的取回原文；`data.document._citation.url` = `https://my.feishu.cn/docx/PSLPdp86ZoVlb4xxS2hcPPNjnFe` |

**列口径细则**（这几条决定了后面所有数）：

- 销量：前台文本直接折算，`万 × 10000`、`千 × 1000`；**不用评论数推算、不对区间取中值**。
- `growth`（日增）= 两次采样的销量差 `Δ × 24 / 真实间隔小时数`；采样间隔不均时只作参考（站点日增榜顶部有覆盖率提示：有日增值 30,247 / 30,887 = 97.93%）。
- `prec`（销量精度）：`exact` 30,616 / `approximate` 237 / `missing` 34 → 精确覆盖 99.12%。
- 旧版 v3 系列的采样窗口约束（6–36h 日前点、156–180h 周端点、异常分段不可跨段配对）来自竞品工作台口径，本数据集为单次导出，不涉及跨段配对。

### 2. 统计产物（入库，小文件）

| 文件 | 大小 | 行数/条目 | 生成脚本 | 口径 |
|---|---|---|---|---|
| `stats.json` | 25,483 B | 顶层 11 块（`总览/赛道/价带/形态/销量集中度/店铺集中度/同款竞争/粉丝分层/素人爆款/日增/标题特征占比%`） | `脚本\stats2.py`（`stats.py` 是前一版，键更少） | **虚拟商品口径**：30,887 剔除 18 条实物 → **30,869 商品 / 8,795 店**。赛道 16、价带 11、形态 8 |
| `赛道TOP10.csv` | 22,609 B | 1 表头 + **158 行**（16 赛道 × 约 10，尾部队列不足十的赛道按实际给） | `脚本\stats2.py` L106 | 列：`赛道,商品名,价格,已售,店铺,粉丝,形态,日增`。每赛道按已售降序取前 10 |
| `extras.json` | 8,985 B | 14 个专题表 | ⚠️ **生成脚本未随目录保存（NOT_FOUND）**，见下"缺口" | 键：`价格钉子TOP15`、`各赛道单件产出`、`各赛道动销率`、`K12三学段`、`动销`、`价格>=100元构成`、`≥100元商品数/GMV占比`、`<10元商品数/GMV占比`、`销量>=10000构成`、`头部店粉丝>10万商品`、`素人<1000粉商品`、`各赛道TOP3` |
| `选品站统计.json` | 4,625 B | 15 个顶层块 | `选品站统计.py`（**纯标准库**，不依赖 pandas） | 另一套独立复算：商品/店铺/价格/已售/GMV 粗估/日增/销量精度/分类字段/粉销比/店铺/关键词粗分/TOP 商品/TOP 店铺 |
| `图\01…12*.png` | 共 1.34 MB | 12 张 | `脚本\charts.py`（读 `labeled_v.pkl` + `stats.json`，160 dpi） | 01 价带与GMV / 02 单件产出 / 03 赛道供给 / 04 赛道气泡 / 05 销量帕累托 / 06 价格分布 / 07 粉丝分层 / 08 粉丝销量散点 / 09 店铺集中度 / 10 同款竞争 / 11 日增榜 / 12 标题特征 |

### 3. 文档

| 文件 | 大小 | 是什么 |
|---|---|---|
| `手册-小红书虚拟资料市场拆解.md` | 28,621 B | 交付正文（与飞书 docx `PSLPdp86ZoVlb4xxS2hcPPNjnFe` 同源），含附录 B 复算命令 |
| `选品站数据总结.md` | 10,076 B | 离线站的字段、校验与口径摘要（与站点 `结果摘要.md` 互补） |

### 4. 中间件（**未随迁，可重生成**）

`labeled.pkl`（6,410,927 B）、`labeled_v.pkl`（8,721,619 B）是 pandas pickle，属流水线中间产物：`label3.py` 产出 `labeled.pkl`，`stats2.py` 顺手写出 `labeled_v.pkl`。**不进仓库、也不必搬**——按下面第 3 节跑一遍就回来。

---

## 二、本目录的几个硬数字（便于核对是否搬对）

| 指标 | 值 |
|---|---|
| 商品行数 / 店铺行数 | 30,887 / 8,835（原始） · 30,869 / 8,795（虚拟口径） |
| GMV 粗估 | **470,744,922.68 元**（≈4.71 亿） |
| 累计已售 | **23,080,635** 件 |
| 价格中位 / 均值 / p10 / p90 | 8.79 / 18.33 / 3.0 / 29.8 元 |
| 销量中位 / 均值 | 238 / 743.88 |
| 销量集中度 | Top1% 22.65% · Top5% 46.21% · Top10% 59.88% · Top20% 74.46% · Top50% 91.78% |
| 店铺集中度 | CR10 5.00% · CR50 14.92% · CR100 22.15%；单店最多在售 131 件，中位 2 件 |
| 同款竞争 | 389 组 / 涉及 854 件 / 占虚拟商品 2.77%；组内价差倍数中位 1.27×、销量最高最低比中位 1.99×、最多 7 店同款 |
| 精度覆盖 | exact 30,616 · approximate 237 · missing 34（99.12%） |

> 这三处数字必须对得上：`stats.json` 的 `总览`、站点首页概览卡片、`选品站统计.json`。任一处不同就说明搬错版本了。

---

## 三、怎么复算

### 3.1 只要数字（本机已实测通过，无需 pandas）

`选品站统计.py` 是纯标准库实现，只要 python3：

```powershell
# 原件里 BASE/OUT 写的是云主机绝对路径，本机跑先改这两行（其余不动）
$s = Get-Content 'D:\RedNoteOps\30_数据\选品数据\选品站统计.py' -Raw
$s = $s.Replace('BASE = "/home/user/Doubao/chats/38461477659367170/交付/选品数据分析/数据"', 'BASE = r"D:\RedNoteOps\30_数据\选品数据"')
$s = $s.Replace('OUT = "/home/user/Doubao/chats/38461477659367170/交付/选品站统计.json"', 'OUT = r"C:\Users\xyh\tmp\选品站统计_复算.json"')
Set-Content "$env:TEMP\选品站统计_复算.py" $s -Encoding UTF8
python "$env:TEMP\选品站统计_复算.py"
```

**2026-12-23 实测**：输出 78 个叶子键与原件**逐个相等**（商品数 30887 / 店铺数 8835 / GMV 粗估 470744922.68 / 价格中位 8.79 / 已售合计 23080635 全部一致），仅缩进与编码导致字节数 4,625 → 4,876，内容零差异。

### 3.2 要重算 stats / 图 / 站（需 pandas + numpy + matplotlib）

脚本按 **cwd = 原 `选品数据分析/` 目录**写相对路径（`数据/llf_goods_all.json`、`labeled.pkl`、`图/xx.png`），所以本机复算要还原这个目录约定：

```powershell
cd D:\RedNoteOps\30_数据\选品数据
New-Item -ItemType Directory 数据 -Force | Out-Null
Copy-Item llf_goods_all.json, llf_shops_all.json 数据\
Copy-Item 脚本\*.py .            # 脚本按 cwd 找 数据\ 与 图\
python label3.py                  # → labeled.pkl（最新标注版；label.py→label2.py 是历史迭代）
python stats2.py                  # → stats.json + 赛道TOP10.csv + labeled_v.pkl
New-Item -ItemType Directory 图 -Force | Out-Null
python charts.py                  # → 图\01…12*.png
```

两个已知坑：

1. `charts.py` 第 6 行把中文字体写死为 Linux 路径 `/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc`。在 Windows 上要改成 `C:\Windows\Fonts\msyh.ttc`（或注释掉 `fm.fontManager.addfont` 那一行并改 `font.family`），否则中文变方框。
2. 本机 python 3.13 目前**没装** pandas/numpy/matplotlib（实测 `ModuleNotFoundError`），所以 3.2 这条链**本轮未在本机执行**（状态：NOT RUN）；3.1 已实测。

### 3.3 站点重建

`40_成品\选品站\build.py` 读两份原始 JSON + `labeled_v.pkl` 生成 `data/{meta,agg,shops,goods}.js`。它默认 `SRC = ../选品数据分析`，在 Windows 路径下要改成 `..\..\30_数据\选品数据`（`build.py` 第 21–23 行）。**本轮未执行**（依赖 3.2 的 pkl）；现成的 `data/*.js` 是云主机上构建好、随包搬过来并通过校验的直接产物。

---

## 四、来源与存活核查（为什么是"搬"而不是"下载"）

- 用户给的两条云端短链，2026-12-23 用 `curl -sIL` 实测**均已失效**：
  - `https://aka.doubaocdn.com/s/LcKvn99o8N` → `HTTP/1.1 404 Not Found`
  - `https://aka.doubaocdn.com/s/rboLqsCSli` → `HTTP/1.1 404 Not Found`
- 云主机 vm 上原件齐全（`/home/user/Doubao/chats/38461477659367170/交付/选品数据分析/` + `选品站Demo_v2.zip`），因此走"原件直取"，**不存在 NOT_FOUND 需要重生成的情况**。
- 搬运方式：云主机侧上传取 URL → 本机 `curl -L` 下载 → 逐文件比对字节数（33 个文件全部一致，例如 `llf_goods_all.json` 5,985,213 B、`选品站Demo_v2.zip` 2,395,231 B）。

## 五、缺口（诚实记账）

| 项 | 状态 | 说明 / 最小补救 |
|---|---|---|
| `extras.json` 的生成脚本 | **NOT_FOUND** | 当初是临时分析脚本产出，未落盘。最小重生成：在 `stats2.py` 末尾按键名逐块补算（`价格>=100元`、`<10元`、`销量>=10000`、`各赛道TOP3` 都可直接从 `labeled_v.pkl` 用 groupby 得出），或直接把 `extras.json` 当只读结果引用 |
| 原始抓取/导出脚本 | 不在本目录 | 前台全量导出这一步没有留存脚本；从 `llf_goods_all.json` 开始的一切都可复算 |
| 3.2 复算链 | **NOT RUN** | 本机缺 pandas/numpy/matplotlib，且 `charts.py` 字体路径写死 Linux |
| `labeled*.pkl` | 未随迁 | 中间件，按 3.2 两条命令重生成 |
