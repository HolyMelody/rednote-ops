/* 选品数据本地参考站 · 离线静态前端（无外网依赖） */
"use strict";

const $ = (s) => document.querySelector(s);
const fmt = (n) => (n == null || isNaN(n)) ? "—" : Number(n).toLocaleString("zh-CN");
const fmt2 = (n) => (n == null || isNaN(n)) ? "—" : Number(n).toFixed(2);
const fmtPct = (x) => (x == null ? "—" : x.toFixed(2) + "%");

// 商品记录列：0 name,1 cate,2 stage,3 shop,4 price,5 sales,6 fans,7 growth,8 pid
const G = GOODS;
const S = SHOPS;
const A = AGG;

const state = {
  goods: { kw: "", pMin: "", pMax: "", sMin: "", sMax: "", cate: "", stage: "",
           sortCol: "sales", sortDir: -1, page: 1, pageSize: 50 },
  shops: { kw: "", lowFan: false, sortCol: "sales", sortDir: -1, page: 1, pageSize: 50 },
  dailyTop: 50,
};

/* ---------- 通用小工具 ---------- */
function med(arr) {
  const v = arr.filter((x) => x != null).slice().sort((a, b) => a - b);
  if (!v.length) return null;
  return v[Math.floor((v.length - 1) / 2)];
}
function quantile(arr, p) {
  const v = arr.filter((x) => x != null).slice().sort((a, b) => a - b);
  if (!v.length) return null;
  return v[Math.min(v.length - 1, Math.floor((v.length - 1) * p))];
}

function escHtml(s) {
  return String(s == null ? "" : s).replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function exportCSV(rows, headers, keys) {
  const esc = (v) => {
    v = v == null ? "" : String(v);
    return /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v;
  };
  const lines = [headers.map(esc).join(",")];
  rows.forEach((r) => lines.push(keys.map((k) => esc(r[k])).join(",")));
  const blob = new Blob(["﻿" + lines.join("\n")], { type: "text/csv;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "选品数据_筛选结果.csv";
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
}

/* ---------- 标签页切换 ---------- */
$("#tabs").addEventListener("click", (e) => {
  const btn = e.target.closest("button");
  if (!btn) return;
  document.querySelectorAll("#tabs button").forEach((b) => b.classList.remove("active"));
  btn.classList.add("active");
  document.querySelectorAll("section.panel").forEach((p) => p.classList.remove("active"));
  $("#" + btn.dataset.panel).classList.add("active");
  render(btn.dataset.panel);
});

function render(panel) {
  ({ overview: renderOverview, goods: renderGoods, shops: renderShops,
     stages: renderStages, price: renderPriceGmv, scatter: renderScatter,
     daily: renderDaily, same: renderSame, quality: renderQuality }[panel])();
}

/* ---------- 概览 ---------- */
function renderOverview() {
  const m = META;
  const el = $("#overview");
  el.innerHTML = `
    <div class="cards">
      <div class="card"><div class="label">商品总数</div><div class="value">${fmt(m.goods_n)}</div><div class="hint">条在售商品（全量导出）</div></div>
      <div class="card"><div class="label">店铺总数</div><div class="value">${fmt(m.shops_n)}</div><div class="hint">家店铺（全量导出）</div></div>
      <div class="card"><div class="label">GMV 粗估</div><div class="value">${(m.gmv / 1e8).toFixed(2)} 亿</div><div class="hint">价格 × 已售累计口径，量级参考</div></div>
      <div class="card"><div class="label">累计已售</div><div class="value">${fmt(m.sales_total)}</div><div class="hint">件；单品中位 ${fmt(m.sales_median)}</div></div>
      <div class="card"><div class="label">价格中位</div><div class="value">¥${fmt2(m.price_median)}</div><div class="hint">全站价格中位数</div></div>
      <div class="card"><div class="label">已售精度覆盖</div><div class="value">${fmtPct(m.prec_exact_cover)}</div><div class="hint">exact ${fmt(m.prec.exact)} / approximate ${fmt(m.prec.approximate)} / missing ${fmt(m.prec.missing)}</div></div>
    </div>
    <div class="chart-card" style="margin-top:16px">
      <h3>口径与免责</h3>
      <div class="note">本地历史参考数据，非实时、非官方；已售为前台档位概数，GMV 为价格 × 已售的粗估量级，仅用于结构判断，不做金额核算。本页不含采集、登录或对外售卖功能。</div>
    </div>`;
}

/* ---------- 商品表 ---------- */
function goodsFiltered() {
  const st = state.goods;
  const kw = st.kw.trim().toLowerCase();
  let rows = G.filter((g) => {
    if (st.pMin !== "" && (g[4] == null || g[4] < +st.pMin)) return false;
    if (st.pMax !== "" && (g[4] == null || g[4] > +st.pMax)) return false;
    if (st.sMin !== "" && (g[5] == null || g[5] < +st.sMin)) return false;
    if (st.sMax !== "" && (g[5] == null || g[5] > +st.sMax)) return false;
    if (st.cate && g[1] !== st.cate) return false;
    if (st.stage && g[2] !== st.stage) return false;
    if (kw && !((g[0] || "").toLowerCase().includes(kw) || (g[3] || "").toLowerCase().includes(kw))) return false;
    return true;
  });
  const colMap = { name: 0, cate: 1, stage: 2, shop: 3, price: 4, sales: 5, fans: 6, growth: 7 };
  const ci = colMap[st.sortCol];
  rows.sort((a, b) => {
    const av = a[ci], bv = b[ci];
    if (av == null) return 1;
    if (bv == null) return -1;
    if (typeof av === "string") return av.localeCompare(bv, "zh-CN") * st.sortDir;
    return (av - bv) * st.sortDir;
  });
  return rows;
}

function renderGoods() {
  const st = state.goods;
  const el = $("#goods");
  const stageOpts = A.stages.map((x) => x.stage).concat(["未归类"]);
  el.innerHTML = `
    <div class="filters">
      <label>关键词</label><input type="text" id="f-kw" placeholder="标题 / 店铺" value="${escHtml(st.kw)}">
      <label>价格</label><input type="number" id="f-pmin" placeholder="最低" value="${st.pMin}">
      <label>~</label><input type="number" id="f-pmax" placeholder="最高" value="${st.pMax}">
      <label>已售</label><input type="number" id="f-smin" placeholder="最低" value="${st.sMin}">
      <label>~</label><input type="number" id="f-smax" placeholder="最高" value="${st.sMax}">
      <label>分类</label><select id="f-cate">
        <option value="">全部</option>
        <option value="K12" ${st.cate === "K12" ? "selected" : ""}>K12</option>
        <option value="PPT" ${st.cate === "PPT" ? "selected" : ""}>PPT</option>
      </select>
      <label>赛道</label><select id="f-stage">
        <option value="">全部</option>
        ${stageOpts.map((x) => `<option value="${escHtml(x)}" ${st.stage === x ? "selected" : ""}>${escHtml(x)}</option>`).join("")}
      </select>
      <button class="btn ghost" id="f-reset">重置</button>
      <button class="btn" id="f-csv">导出当前结果 CSV</button>
      <span class="count" id="g-count"></span>
    </div>
    <div class="table-wrap">
      <table>
        <thead><tr id="g-head"></tr></thead>
        <tbody id="g-body"></tbody>
      </table>
    </div>
    <div class="pager" id="g-pager"></div>`;

  const cols = [
    ["name", "标题"], ["cate", "分类"], ["stage", "赛道"], ["shop", "店铺"],
    ["price", "价格"], ["sales", "已售"], ["fans", "粉丝"], ["growth", "日增"],
  ];
  $("#g-head").innerHTML = cols.map(([k, label]) => {
    const arrow = st.sortCol === k ? (st.sortDir === -1 ? " ▼" : " ▲") : "";
    return `<th data-col="${k}">${label}<span class="arrow">${arrow}</span></th>`;
  }).join("");

  el.querySelectorAll(".filters input, .filters select").forEach((inp) => {
    inp.addEventListener("input", () => {
      st.kw = $("#f-kw").value; st.pMin = $("#f-pmin").value; st.pMax = $("#f-pmax").value;
      st.sMin = $("#f-smin").value; st.sMax = $("#f-smax").value;
      st.cate = $("#f-cate").value; st.stage = $("#f-stage").value;
      st.page = 1; drawGoods();
    });
  });
  $("#f-reset").addEventListener("click", () => {
    Object.assign(st, { kw: "", pMin: "", pMax: "", sMin: "", sMax: "", cate: "", stage: "", page: 1 });
    renderGoods();
  });
  $("#f-csv").addEventListener("click", () => {
    const rows = goodsFiltered().map((g) => ({
      标题: g[0], 分类: g[1] || "未分类", 赛道: g[2], 店铺: g[3],
      价格: g[4], 已售: g[5], 粉丝: g[6], 日增: g[7] == null ? "" : g[7],
    }));
    exportCSV(rows, ["标题", "分类", "赛道", "店铺", "价格", "已售", "粉丝", "日增"],
      ["标题", "分类", "赛道", "店铺", "价格", "已售", "粉丝", "日增"]);
  });
  $("#g-head").addEventListener("click", (e) => {
    const th = e.target.closest("th"); if (!th) return;
    const c = th.dataset.col;
    if (st.sortCol === c) st.sortDir *= -1; else { st.sortCol = c; st.sortDir = -1; }
    drawGoodsHead();
    drawGoods();
  });

  drawGoods();
}

function drawGoodsHead() {
  const st = state.goods;
  const cols = [["name", "标题"], ["cate", "分类"], ["stage", "赛道"], ["shop", "店铺"],
    ["price", "价格"], ["sales", "已售"], ["fans", "粉丝"], ["growth", "日增"]];
  $("#g-head").innerHTML = cols.map(([k, label]) => {
    const arrow = st.sortCol === k ? (st.sortDir === -1 ? " ▼" : " ▲") : "";
    return `<th data-col="${k}">${label}<span class="arrow">${arrow}</span></th>`;
  }).join("");
}

function drawGoods() {
  const st = state.goods;
  const rows = goodsFiltered();
  const total = rows.length;
  const pages = Math.max(1, Math.ceil(total / st.pageSize));
  st.page = Math.min(st.page, pages);
  const slice = rows.slice((st.page - 1) * st.pageSize, st.page * st.pageSize);

  $("#g-count").textContent = `共 ${fmt(total)} 条`;
  $("#g-body").innerHTML = slice.map((g) => `
    <tr>
      <td><div class="title">${escHtml(g[0])}</div></td>
      <td>${g[1] || '<span class="tag">未分类</span>'}</td>
      <td><span class="tag stage">${escHtml(g[2])}</span></td>
      <td><span class="shop">${escHtml(g[3])}</span></td>
      <td class="num">${g[4] == null ? "—" : "¥" + fmt2(g[4])}</td>
      <td class="num">${fmt(g[5])}</td>
      <td class="num">${fmt(g[6])}</td>
      <td class="num">${g[7] == null ? "—" : fmt2(g[7])}</td>
    </tr>`).join("") || `<tr><td colspan="8" style="color:#6e6e73">无匹配结果</td></tr>`;

  const pg = $("#g-pager");
  pg.innerHTML = `
    <button ${st.page <= 1 ? "disabled" : ""} id="gp-prev">上一页</button>
    <span class="info">第 ${st.page} / ${pages} 页 · ${fmt(total)} 条</span>
    <button ${st.page >= pages ? "disabled" : ""} id="gp-next">下一页</button>`;
  $("#gp-prev").onclick = () => { st.page--; drawGoods(); };
  $("#gp-next").onclick = () => { st.page++; drawGoods(); };
}

/* ---------- 店铺表 ---------- */
function shopsFiltered() {
  const st = state.shops;
  const kw = st.kw.trim().toLowerCase();
  let rows = S.filter((s) => {
    if (st.lowFan && !(s[2] != null && s[2] < 1000 && (s[1] || 0) > 1000)) return false;
    if (kw && !(s[0] || "").toLowerCase().includes(kw)) return false;
    return true;
  });
  const colMap = { sales: 1, fans: 2, growth: 3, goods_n: 5, goods_sales: 6 };
  const ci = colMap[st.sortCol];
  rows.sort((a, b) => {
    const av = a[ci], bv = b[ci];
    if (av == null) return 1; if (bv == null) return -1;
    return (av - bv) * st.sortDir;
  });
  return rows;
}

function renderShops() {
  const st = state.shops;
  const el = $("#shops");
  el.innerHTML = `
    <div class="filters">
      <label>关键词</label><input type="text" id="s-kw" placeholder="店铺名" value="${escHtml(st.kw)}">
      <label><input type="checkbox" id="s-low" ${st.lowFan ? "checked" : ""}> 低粉高销（粉丝<1000 且已售>1000）</label>
      <button class="btn" id="s-csv">导出当前结果 CSV</button>
      <span class="count" id="s-count"></span>
    </div>
    <div class="table-wrap">
      <table>
        <thead><tr id="s-head"></tr></thead>
        <tbody id="s-body"></tbody>
      </table>
    </div>
    <div class="pager" id="s-pager"></div>`;

  const cols = [["sales", "累计已售"], ["fans", "粉丝"], ["growth", "日增"], ["goods_n", "在售商品"], ["goods_sales", "商品已售合计"]];
  $("#s-head").innerHTML = `<th>店铺</th>` + cols.map(([k, label]) => {
    const arrow = st.sortCol === k ? (st.sortDir === -1 ? " ▼" : " ▲") : "";
    return `<th class="num" data-col="${k}">${label}<span class="arrow">${arrow}</span></th>`;
  }).join("");

  $("#s-kw").addEventListener("input", () => { st.kw = $("#s-kw").value; st.page = 1; drawShops(); });
  $("#s-low").addEventListener("change", () => { st.lowFan = $("#s-low").checked; st.page = 1; drawShops(); });
  $("#s-csv").addEventListener("click", () => {
    const rows = shopsFiltered().map((s) => ({
      店铺: s[0], 累计已售: s[1], 粉丝: s[2], 日增: s[3] == null ? "" : s[3],
      在售商品: s[5], 商品已售合计: s[6],
    }));
    exportCSV(rows, ["店铺", "累计已售", "粉丝", "日增", "在售商品", "商品已售合计"],
      ["店铺", "累计已售", "粉丝", "日增", "在售商品", "商品已售合计"]);
  });
  $("#s-head").addEventListener("click", (e) => {
    const th = e.target.closest("th"); if (!th || !th.dataset.col) return;
    const c = th.dataset.col;
    if (st.sortCol === c) st.sortDir *= -1; else { st.sortCol = c; st.sortDir = -1; }
    drawShops();
  });
  drawShops();
}

function drawShops() {
  const st = state.shops;
  const rows = shopsFiltered();
  const total = rows.length;
  const pages = Math.max(1, Math.ceil(total / st.pageSize));
  st.page = Math.min(st.page, pages);
  const slice = rows.slice((st.page - 1) * st.pageSize, st.page * st.pageSize);

  $("#s-count").textContent = `共 ${fmt(total)} 家`;
  $("#s-body").innerHTML = slice.map((s) => `
    <tr data-shop="${escHtml(s[0])}" style="cursor:pointer">
      <td>${escHtml(s[0])}</td>
      <td class="num">${fmt(s[1])}</td>
      <td class="num">${fmt(s[2])}</td>
      <td class="num">${s[3] == null ? "—" : fmt2(s[3])}</td>
      <td class="num">${fmt(s[5])}</td>
      <td class="num">${fmt(s[6])}</td>
    </tr>`).join("") || `<tr><td colspan="6" style="color:#6e6e73">无匹配结果</td></tr>`;

  $("#s-body").querySelectorAll("tr[data-shop]").forEach((tr) => {
    tr.onclick = () => openShop(tr.dataset.shop);
  });

  const pg = $("#s-pager");
  pg.innerHTML = `
    <button ${st.page <= 1 ? "disabled" : ""} id="sp-prev">上一页</button>
    <span class="info">第 ${st.page} / ${pages} 页</span>
    <button ${st.page >= pages ? "disabled" : ""} id="sp-next">下一页</button>`;
  $("#sp-prev").onclick = () => { st.page--; drawShops(); };
  $("#sp-next").onclick = () => { st.page++; drawShops(); };
}

function openShop(name) {
  const shop = S.find((x) => x[0] === name);
  const goods = G.filter((g) => g[3] === name).sort((a, b) => (b[5] || 0) - (a[5] || 0));
  const ov = $("#overlay");
  ov.innerHTML = `
    <button class="close" id="ov-close">×</button>
    <h3>${escHtml(name)}</h3>
    <div class="meta">累计已售 ${fmt(shop ? shop[1] : null)} · 粉丝 ${fmt(shop ? shop[2] : null)} · 在售商品 ${goods.length} 件 · 商品已售合计 ${fmt(goods.reduce((t, g) => t + (g[5] || 0), 0))}</div>
    <table><thead><tr><th>标题</th><th>赛道</th><th>价格</th><th>已售</th><th>粉丝</th><th>日增</th></tr></thead>
    <tbody>${goods.map((g) => `
      <tr><td>${escHtml(g[0])}</td><td><span class="tag stage">${escHtml(g[2])}</span></td>
      <td class="num">${g[4] == null ? "—" : "¥" + fmt2(g[4])}</td>
      <td class="num">${fmt(g[5])}</td><td class="num">${fmt(g[6])}</td>
      <td class="num">${g[7] == null ? "—" : fmt2(g[7])}</td></tr>`).join("") || `<tr><td colspan="6">该店无商品记录</td></tr>`}
    </tbody></table>`;
  $("#mask").classList.add("show");
  $("#ov-close").onclick = closeOverlay;
}
function closeOverlay() { $("#mask").classList.remove("show"); }
$("#mask").addEventListener("click", (e) => { if (e.target === $("#mask")) closeOverlay(); });

/* ---------- 赛道视图 ---------- */
function renderStages() {
  const el = $("#stages");
  const rows = A.stages;
  el.innerHTML = `
    <div class="chart-card">
      <h3>各赛道商品数（条形图）</h3>
      <div class="note">赛道为按标题关键词重打的粗分标签，桶间可重叠，仅作方向性判断。</div>
      <canvas id="stage-chart" height="360"></canvas>
    </div>
    <div class="table-wrap">
      <table>
        <thead><tr>
          <th>赛道</th><th class="num">商品数</th><th class="num">商品占比</th>
          <th class="num">累计已售</th><th class="num">已售占比</th>
          <th class="num">价格中位</th><th class="num">单品已售中位</th>
        </tr></thead>
        <tbody id="stage-body"></tbody>
      </table>
    </div>`;
  $("#stage-body").innerHTML = rows.map((r) => `
    <tr><td><span class="tag stage">${escHtml(r.stage)}</span></td>
      <td class="num">${fmt(r.n)}</td><td class="num">${fmtPct(r.share)}</td>
      <td class="num">${fmt(r.sales)}</td><td class="num">${fmtPct(r.sales_share)}</td>
      <td class="num">${r.price_median == null ? "—" : "¥" + fmt2(r.price_median)}</td>
      <td class="num">${fmt(r.sales_median)}</td></tr>`).join("");
  barChart($("#stage-chart"), rows.map((r) => r.stage), [rows.map((r) => r.n)], ["商品数"], ["#0071e3"]);
}

/* ---------- 价格 × GMV ---------- */
function renderPriceGmv() {
  const el = $("#price");
  const b = A.buckets;
  el.innerHTML = `
    <div class="chart-card">
      <h3>价格分桶：累计已售（柱）与 GMV 粗估（线）</h3>
      <div class="note">柱为各价带累计已售件数，线为价格 × 已售的 GMV 粗估（元），双轴仅作量级参考。</div>
      <canvas id="pb-chart" height="340"></canvas>
    </div>
    <div class="table-wrap">
      <table>
        <thead><tr><th>价带</th><th class="num">商品数</th><th class="num">累计已售</th><th class="num">GMV 粗估（元）</th></tr></thead>
        <tbody>${b.map((x) => `<tr><td>${x.bucket}</td><td class="num">${fmt(x.n)}</td>
          <td class="num">${fmt(x.sales)}</td><td class="num">${fmt(x.gmv)}</td></tr>`).join("")}</tbody>
      </table>
    </div>`;
  barLineChart($("#pb-chart"), b.map((x) => x.bucket),
    b.map((x) => x.sales), b.map((x) => x.gmv));
}

/* ---------- 单件产出散点 ---------- */
function renderScatter() {
  const el = $("#scatter");
  const prices = G.map((g) => g[4]).filter((x) => x != null);
  const sales = G.map((g) => g[5]).filter((x) => x != null);
  const pm = med(prices), sm = med(sales), p90p = quantile(prices, .9), p90s = quantile(sales, .9);
  el.innerHTML = `
    <div class="chart-card">
      <h3>单件产出：价格 × 已售（散点）</h3>
      <div class="note">每点为一件商品；横线为已售中位，竖线为价格中位；虚线标出 P90。散点较多时以低透明度叠绘。</div>
      <canvas id="sc-chart" height="420"></canvas>
    </div>
    <div class="stat-row">
      <div class="item"><div class="k">价格中位 / P90</div><div class="v">¥${fmt2(pm)} / ¥${fmt2(p90p)}</div></div>
      <div class="item"><div class="k">已售中位 / P90</div><div class="v">${fmt(sm)} / ${fmt(p90s)}</div></div>
    </div>`;
  scatterChart($("#sc-chart"), G.filter((g) => g[4] != null && g[5] != null).map((g) => [g[4], g[5]]),
    { pm, sm, p90p, p90s });
}

/* ---------- 日增榜 ---------- */
function renderDaily() {
  const el = $("#daily");
  const cov = A.daily_coverage;
  const rows = A.daily.slice(0, state.dailyTop);
  el.innerHTML = `
    <div class="alert">覆盖率：有日增值 ${fmt(cov.present)} / ${fmt(cov.total)}（${fmtPct(cov.present / cov.total * 100)}）；零日增 ${fmt(cov.zero)} 条，正日增 ${fmt(cov.positive)} 条；日增为两次采样差分折算 24 小时，采样间隔不均，样本不足时仅供量级参考。</div>
    <div class="filters">
      <label>展示 Top</label>
      <select id="d-top">
        <option value="20" ${state.dailyTop === 20 ? "selected" : ""}>20</option>
        <option value="50" ${state.dailyTop === 50 ? "selected" : ""}>50</option>
        <option value="100" ${state.dailyTop === 100 ? "selected" : ""}>100</option>
      </select>
      <span class="count">按日增排序（仅含正日增商品）</span>
    </div>
    <div class="chart-card"><canvas id="d-chart" height="${Math.max(300, rows.length * 22)}"></canvas></div>
    <div class="table-wrap"><table>
      <thead><tr><th>#</th><th>标题</th><th>店铺</th><th>赛道</th><th class="num">价格</th><th class="num">已售</th><th class="num">日增</th></tr></thead>
      <tbody>${rows.map((r, i) => `<tr>
        <td>${i + 1}</td><td>${escHtml(r.name)}</td><td><span class="shop">${escHtml(r.shop)}</span></td>
        <td><span class="tag stage">${escHtml(r.stage)}</span></td>
        <td class="num">${r.price == null ? "—" : "¥" + fmt2(r.price)}</td>
        <td class="num">${fmt(r.sales)}</td><td class="num">${fmt2(r.growth)}</td></tr>`).join("")}
      </tbody></table></div>`;
  $("#d-top").addEventListener("change", (e) => { state.dailyTop = +e.target.value; renderDaily(); });
  hbarChart($("#d-chart"), rows.map((r) => ({ label: r.name.slice(0, 18), value: r.growth })));
}

/* ---------- 同款竞争 ---------- */
function renderSame() {
  const el = $("#same");
  const rows = A.same;
  el.innerHTML = `
    <div class="chart-card">
      <h3>同题多店竞争（按归一化标题聚组，≥2 件同款）</h3>
      <div class="note">标题去标点归一化后精确/近似聚组；组内为同一份资料在不同店铺的在售链接，价差与销量差并列展示。</div>
    </div>
    <div class="table-wrap"><table>
      <thead><tr><th>归一化标题</th><th class="num">在售店铺数</th><th class="num">商品件数</th>
        <th class="num">合计已售</th><th class="num">GMV 粗估（元）</th><th>价格区间</th></tr></thead>
      <tbody>${rows.map((r) => `<tr>
        <td>${escHtml(r.title)}</td><td class="num">${fmt(r.shops)}</td><td class="num">${fmt(r.goods_n)}</td>
        <td class="num">${fmt(r.sales)}</td><td class="num">${fmt(r.gmv)}</td>
        <td>${r.price_min == null ? "—" : "¥" + fmt2(r.price_min) + " ~ ¥" + fmt2(r.price_max)}</td></tr>`).join("")}
      </tbody></table></div>`;
}

/* ---------- 数据质量 ---------- */
function renderQuality() {
  const m = META, q = m.quality;
  const el = $("#quality");
  const pc = m.prec;
  const rows = [
    ["exact（已售为精确值）", pc.exact],
    ["approximate（概数档位）", pc.approximate],
    ["missing（无销量数据）", pc.missing],
  ];
  el.innerHTML = `
    <div class="chart-card">
      <h3>数据版本与生成时间</h3>
      <div class="stat-row">
        <div class="item"><div class="k">数据版本（站点自报）</div><div class="v">${escHtml(m.version)}</div></div>
        <div class="item"><div class="k">页面数据生成时间</div><div class="v">${escHtml(m.generated_at)}</div></div>
      </div>
    </div>
    <div class="chart-card">
      <h3>销量精度分布</h3>
      <table><thead><tr><th>精度</th><th class="num">条数</th><th class="num">占比</th></tr></thead>
      <tbody>${rows.map(([k, v]) => `<tr><td>${k}</td><td class="num">${fmt(v)}</td>
        <td class="num">${fmtPct(v / m.goods_n * 100)}</td></tr>`).join("")}</tbody></table>
    </div>
    <div class="chart-card">
      <h3>字段缺失与零值计数</h3>
      <table><thead><tr><th>项目</th><th class="num">条数</th><th class="num">占比</th></tr></thead><tbody>
        <tr><td>分类字段为空（未分类）</td><td class="num">${fmt(q.cate_null)}</td><td class="num">${fmtPct(q.cate_null / m.goods_n * 100)}</td></tr>
        <tr><td>日增缺失（无值）</td><td class="num">${fmt(q.growth_null)}</td><td class="num">${fmtPct(q.growth_null / m.goods_n * 100)}</td></tr>
        <tr><td>日增为零</td><td class="num">${fmt(q.growth_zero)}</td><td class="num">${fmtPct(q.growth_zero / m.goods_n * 100)}</td></tr>
        <tr><td>无销量数据</td><td class="num">${fmt(q.sales_missing)}</td><td class="num">${fmtPct(q.sales_missing / m.goods_n * 100)}</td></tr>
      </tbody></table>
    </div>
    <div class="alert">已知缺陷：站点分类仅 K12 / PPT / 空三值；日增大半为零、采样间隔不均；数据为 2026-12-20 快照，读取时已过期；已售为档位概数，合计可能存在同店同品重复挂链的少量重复计数。</div>`;
}

/* ================= 画布图表自绘 ================= */
function setupCanvas(canvas, height) {
  const dpr = window.devicePixelRatio || 1;
  const w = canvas.clientWidth || canvas.parentElement.clientWidth;
  canvas.width = w * dpr; canvas.height = height * dpr;
  canvas.style.height = height + "px";
  const ctx = canvas.getContext("2d");
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return { ctx, w, h: height };
}

function barChart(canvas, labels, series, names, colors) {
  const { ctx, w, h } = setupCanvas(canvas, canvas.height || 360);
  const padL = 60, padR = 20, padT = 16, padB = 60;
  const maxV = Math.max(...series.flat(), 1);
  const iw = w - padL - padR, ih = h - padT - padB;
  const bw = iw / labels.length * 0.6;
  labels.forEach((lab, i) => {
    const x = padL + iw / labels.length * i + (iw / labels.length - bw) / 2;
    series.forEach((s, si) => {
      const bh = (s[i] / maxV) * ih;
      ctx.fillStyle = colors[si];
      ctx.fillRect(x, padT + ih - bh, bw, bh);
    });
    ctx.fillStyle = "#6e6e73"; ctx.font = "11px sans-serif";
    ctx.save();
    ctx.translate(x + bw / 2, h - padB + 8);
    ctx.rotate(-Math.PI / 5);
    ctx.textAlign = "right"; ctx.fillText(lab, 0, 0);
    ctx.restore();
  });
  ctx.strokeStyle = "#e5e5ea"; ctx.beginPath();
  for (let i = 0; i <= 4; i++) {
    const y = padT + ih * i / 4;
    ctx.moveTo(padL, y); ctx.lineTo(w - padR, y);
    ctx.fillStyle = "#6e6e73"; ctx.font = "10px sans-serif";
    ctx.textAlign = "right"; ctx.fillText(Math.round(maxV * (4 - i) / 4), padL - 6, y + 3);
  }
  ctx.stroke();
}

function barLineChart(canvas, labels, bars, line) {
  const { ctx, w, h } = setupCanvas(canvas, 340);
  const padL = 60, padR = 60, padT = 16, padB = 60;
  const iw = w - padL - padR, ih = h - padT - padB;
  const maxB = Math.max(...bars, 1), maxL = Math.max(...line, 1);
  const bw = iw / labels.length * 0.55;
  bars.forEach((v, i) => {
    const x = padL + iw / labels.length * i + (iw / labels.length - bw) / 2;
    const bh = (v / maxB) * ih;
    ctx.fillStyle = "#7fb8f0";
    ctx.fillRect(x, padT + ih - bh, bw, bh);
  });
  ctx.strokeStyle = "#0071e3"; ctx.lineWidth = 2; ctx.beginPath();
  line.forEach((v, i) => {
    const x = padL + iw / labels.length * i + iw / labels.length / 2;
    const y = padT + ih - (v / maxL) * ih;
    i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
  });
  ctx.stroke();
  line.forEach((v, i) => {
    const x = padL + iw / labels.length * i + iw / labels.length / 2;
    const y = padT + ih - (v / maxL) * ih;
    ctx.fillStyle = "#0071e3"; ctx.beginPath(); ctx.arc(x, y, 3, 0, Math.PI * 2); ctx.fill();
  });
  ctx.fillStyle = "#6e6e73"; ctx.font = "11px sans-serif";
  labels.forEach((lab, i) => {
    const x = padL + iw / labels.length * i + iw / labels.length / 2;
    ctx.save(); ctx.translate(x, h - padB + 8); ctx.rotate(-Math.PI / 5);
    ctx.textAlign = "right"; ctx.fillText(lab, 0, 0); ctx.restore();
  });
}

function hbarChart(canvas, rows) {
  const { ctx, w, h } = setupCanvas(canvas, canvas.height || 360);
  const padL = 170, padR = 60, padT = 10, padB = 20;
  const ih = h - padT - padB;
  const maxV = Math.max(...rows.map((r) => r.value), 1);
  const rh = ih / rows.length;
  rows.forEach((r, i) => {
    const y = padT + rh * i + rh * 0.25;
    ctx.fillStyle = "#6e6e73"; ctx.font = "11px sans-serif"; ctx.textAlign = "right";
    ctx.fillText(r.label, padL - 8, y + rh * 0.55);
    const bw = ((r.value / maxV) * (w - padL - padR));
    ctx.fillStyle = "#0071e3"; ctx.fillRect(padL, y, bw, rh * 0.5);
    ctx.fillStyle = "#1d1d1f"; ctx.textAlign = "left";
    ctx.fillText(r.value.toFixed(2), padL + bw + 6, y + rh * 0.55);
  });
}

function scatterChart(canvas, pts, mark) {
  const { ctx, w, h } = setupCanvas(canvas, canvas.height || 420);
  const padL = 60, padR = 20, padT = 16, padB = 40;
  const iw = w - padL - padR, ih = h - padT - padB;
  const maxP = mark.p90p * 1.1, maxS = mark.p90s * 1.1;
  pts.forEach(([p, s]) => {
    const x = padL + (p / maxP) * iw;
    const y = padT + ih - Math.min(s / maxS, 1) * ih;
    ctx.fillStyle = "rgba(0,113,227,.18)";
    ctx.fillRect(x, y, 1.5, 1.5);
  });
  ctx.strokeStyle = "#999"; ctx.setLineDash([4, 4]);
  ctx.beginPath();
  const xm = padL + (mark.pm / maxP) * iw; ctx.moveTo(xm, padT); ctx.lineTo(xm, padT + ih);
  const ym = padT + ih - (mark.sm / maxS) * ih; ctx.moveTo(padL, ym); ctx.lineTo(padL + iw, ym);
  ctx.stroke();
  ctx.setLineDash([]);
  ctx.fillStyle = "#6e6e73"; ctx.font = "10px sans-serif";
  ctx.fillText("价格中位 ¥" + mark.pm, xm + 4, padT + 10);
  ctx.fillText("已售中位 " + fmt(mark.sm), padL + 4, ym - 4);
}

/* ---------- 启动 ---------- */
$("#freshness").textContent = META.freshness;
$("#disclaimer").textContent = "本地历史参考数据，非实时、非官方；已售为前台档位概数，GMV 为价格 × 已售的粗估量级，仅用于结构判断，不做金额核算；本页不含采集、登录或对外售卖功能。";
renderOverview();
