#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成流水线章配图：11_工序分工图、12_token口径对比"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib import font_manager as fm

FONT = r"C:\Windows\Fonts\msyh.ttc"
fm.fontManager.addfont(FONT)
CN = fm.FontProperties(fname=FONT).get_name()
plt.rcParams["font.family"] = CN
plt.rcParams["axes.unicode_minus"] = False

OUT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(OUT, "..", "assets")
os.makedirs(OUT, exist_ok=True)

# 主执行者配色
C = {
    "脚本": "#2F6FB2",
    "AI": "#D9822B",
    "人": "#2E8B57",
    "平台": "#7A7A7A",
}

steps = [
    # (段, 序号, 名称, 主执行者)
    ("找货", "1", "选题\n聚光词→赛道", "脚本"),
    ("找货", "2", "对标拆解", "AI"),
    ("找货", "3", "采集与清洗", "脚本"),
    ("做货", "4", "AI 原创\n不侵权", "AI"),
    ("做货", "5", "排版成品化", "脚本"),
    ("做货", "6", "封面首图", "AI"),
    ("做货", "7", "文案标题", "AI"),
    ("卖货", "8", "多账号排期", "平台"),
    ("卖货", "9", "发布", "平台"),
    ("卖货", "10", "私域承接", "人"),
    ("收钱", "11", "发货履约", "人"),
    ("收钱", "12", "复盘淘汰", "人"),
]

H = 7.4
fig, ax = plt.subplots(figsize=(13.2, H * 0.8), dpi=200)
ax.set_xlim(0, 13.2)
ax.set_ylim(0, H)
ax.axis("off")

seg_x = {"找货": 0.35, "做货": 3.55, "卖货": 7.55, "收钱": 10.45}
seg_w = {"找货": 3.0, "做货": 3.8, "卖货": 2.7, "收钱": 2.5}

TOP = H - 0.32          # 段底色上边
BOT = 1.15              # 段底色下边
ROW = (TOP - BOT - 0.22) / 4.15   # 最多四行（做货段 4 道工序）
BOX_H = ROW * 0.80

# 段底色
for seg, x in seg_x.items():
    ax.add_patch(FancyBboxPatch((x, BOT), seg_w[seg], TOP - BOT,
                                boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc="#F4F6F8", ec="#D8DEE5", lw=0.8, zorder=0))
    ax.text(x + seg_w[seg] / 2, TOP + 0.26, seg, ha="center", va="center",
            fontsize=15, color="#33475B", weight="bold")

# 方框位置（自上而下）
pos = {}
for i, (seg, num, name, owner) in enumerate(steps):
    idx_in_seg = sum(1 for s in steps[:i] if s[0] == seg)
    x = seg_x[seg] + 0.12
    y = TOP - 0.22 - idx_in_seg * ROW
    pos[num] = (x, y)

for seg, num, name, owner in steps:
    x, y = pos[num]
    w = seg_w[seg] - 0.24
    h = BOX_H
    ax.add_patch(FancyBboxPatch((x, y - h), w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.07",
                                fc="white", ec=C[owner], lw=1.6, zorder=2))
    ax.add_patch(FancyBboxPatch((x, y - h), 0.13, h,
                                boxstyle="square,pad=0",
                                fc=C[owner], ec="none", zorder=3))
    ax.text(x + 0.24, y - 0.11, f"{num}. {name}", ha="left", va="top",
            fontsize=10.2, color="#1F2A36", linespacing=1.35, zorder=4)
    ax.text(x + w - 0.08, y - h + 0.07, owner, ha="right", va="bottom",
            fontsize=8.2, color=C[owner], zorder=4)

# 段内箭头
for seg in seg_x:
    nums = [n for s, n, _, _ in steps if s == seg]
    for a, b in zip(nums, nums[1:]):
        x1, y1 = pos[a]
        x2, y2 = pos[b]
        ax.add_patch(FancyArrowPatch((x1 + seg_w[seg] / 2 - 0.12, y1 - BOX_H - 0.02),
                                     (x2 + seg_w[seg] / 2 - 0.12, y2),
                                     arrowstyle="-|>", mutation_scale=12,
                                     color="#9AA7B4", lw=1.1, zorder=1))

# 段间箭头
mid = BOT + (TOP - BOT) / 2
for x0, x1 in [(3.42, 3.5), (7.42, 7.5), (10.32, 10.4)]:
    ax.add_patch(FancyArrowPatch((x0, mid), (x1, mid), arrowstyle="-|>",
                                 mutation_scale=16, color="#5B6B7B", lw=2))

# 图例
handles = [plt.Line2D([], [], marker="s", linestyle="", markersize=10,
                      color=C[k], label=v) for k, v in
           [("脚本", "脚本/工具：确定性、可复跑"),
            ("AI", "模型/AI：生成与判断"),
            ("平台", "平台/客户端：受外部约束"),
            ("人", "人：确认、审稿、成交、售后")]]
leg = ax.legend(handles=handles, loc="lower center", ncol=4, frameon=False,
                fontsize=9.2, bbox_to_anchor=(0.5, -0.02))
for t in leg.get_texts():
    t.set_color("#33475B")

ax.text(0.35, 0.22,
        "12 道工序，人只守三个位置：确认方案、审成品、拍发布。其余由脚本与模型跑。",
        fontsize=10.5, color="#5B6B7B")

fig.tight_layout()
p1 = os.path.join(OUT, "11_工序分工图.png")
fig.savefig(p1, bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---- 图 12：token 三口径 ----
labels = ["自述口径\n「每天 20 亿 token」", "产能上限推算\n30 份/人·天 × 10 人\n× 100 万 token",
          "实际出货兜底\n3 店/人 · 日 103 单\n≈ 20 件新品/天"]
vals = [20.0, 3.0, 0.2]
colors = ["#C0392B", "#E0A03A", "#2F6FB2"]

fig2, ax2 = plt.subplots(figsize=(9.6, 4.4), dpi=200)
bars = ax2.barh(range(len(vals))[::-1], vals, color=colors, height=0.52)
ax2.set_yticks(range(len(vals))[::-1])
ax2.set_yticklabels(labels, fontsize=10)
ax2.set_xlabel("亿 token / 天（对数刻度）", fontsize=10.5)
ax2.set_xscale("log")
ax2.set_xlim(0.1, 60)
for b, v in zip(bars, vals):
    ax2.text(v * 1.12, b.get_y() + b.get_height() / 2, f"{v:g} 亿", va="center",
             fontsize=11, color="#1F2A36", weight="bold")
ax2.grid(axis="x", ls=":", color="#D8DEE5")
ax2.set_axisbelow(True)
for s in ["top", "right"]:
    ax2.spines[s].set_visible(False)
ax2.set_title("同一个「20 亿 token/天」，按两种可核验口径反推：相差 6.7～100 倍",
              fontsize=12.5, color="#33475B", pad=12)
ax2.text(0.12, -0.32,
         "假设：一份成品（64 页资料或一份可编辑 PPT，含读素材、多轮改写、质检）约耗 100 万 token。"
         "自述值只出现在小红书简介，无第三方核验。",
         fontsize=9, color="#7A7A7A", transform=ax2.transAxes)
fig2.tight_layout()
p2 = os.path.join(OUT, "12_token口径对比.png")
fig2.savefig(p2, bbox_inches="tight", facecolor="white")
plt.close(fig2)

print(p1)
print(p2)
