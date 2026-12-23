import fs from 'fs';
import path from 'path';

const ROOT = 'D:/RedNoteOps/90_归档/竞品调查/05_客户面';
const SPLIT = path.join(ROOT, '_拆解');
const FILES = [
  ['001', '001-用AI做原创教辅资料，首月在小红书卖了1.6万，我们是怎么做的？'],
  ['002', '002-一份只卖了几单的资料，让我们收到了法院传票'],
  ['003', '003-2小时AI直出一套PPT课件，效果惊艳'],
  ['004', '004-AI原创虚拟产品+小红书店铺运营陪跑5.0'],
];
const mode = process.argv[2] || '--digest';

const readJson = (p, fb = null) => { try { return JSON.parse(fs.readFileSync(p, 'utf8')); } catch (e) { return fb; } };
const matrix = readJson(path.join(ROOT, '_矩阵数据.json'), {});
const site = readJson(path.join(ROOT, '_官网数据.json'), {});
const ext = readJson(path.join(ROOT, '外部痕迹.json'), {});

const records = [];
for (const [no, name] of FILES) {
  const j = readJson(path.join(SPLIT, no + '.json'));
  if (!j) continue;
  for (const r of (j.records || [])) {
    records.push({
      no,
      source: name + '.md',
      loc: r.loc ?? null,
      kind: r.kind ?? 'other',
      quote: r.quote ?? null,
      customerType: r.customerType ?? null,
      priceBand: r.priceBand ?? null,
      promise: r.promise ?? null,
      blocker: r.blocker ?? null,
      reusable: r.reusable ?? null,
      verdict: r.verdict ?? 'unverified',
      note: r.note ?? null,
    });
  }
}
const siteRecords = (site.records || []).map((r, i) => ({
  no: '官网', source: '官网 https://www.liuliangfeng.com', loc: r.loc, kind: r.kind,
  quote: r.quote, customerType: r.note ?? null, priceBand: null, promise: r.kind === 'promise' ? r.quote : null,
  blocker: null, reusable: null, verdict: 'confirmed', note: r.note ?? null,
}));
const all = [...records, ...siteRecords];

if (mode === '--digest') {
  const lines = [];
  for (const r of all) {
    const q = (r.quote || '').replace(/\s+/g, ' ').slice(0, 110);
    lines.push(`[${r.no}][${r.kind}][${r.verdict}] ${r.loc} :: ${q}`);
  }
  fs.writeFileSync(path.join(ROOT, '_digest.txt'), lines.join('\n'), 'utf8');
  console.log('digest lines:', lines.length);
  process.exit(0);
}

// ---------- final ----------
const byKind = {}, byVerdict = {}, bySource = {};
for (const r of all) {
  byKind[r.kind] = (byKind[r.kind] || 0) + 1;
  byVerdict[r.verdict] = (byVerdict[r.verdict] || 0) + 1;
  bySource[r.no] = (bySource[r.no] || 0) + 1;
}

const out = {
  meta: {
    title: '竞品客户面拆解 · 裴同学玩AI / 成都流量蜂文化传媒',
    account: '裴同学玩AI',
    biz: 'Mzg3MDU3MDU3Mg==',
    generated_at: '2026-12-23',
    inputs: [
      '03_公众号抓取/正文/001~004-*.md（4 篇正文原文）',
      'https://www.liuliangfeng.com（官网，2026-12-23 直读）',
      '01_原始证据/E_股东与账号足迹.md（股东与平台账号足迹，本机既有）',
      '外部痕迹.md / 外部痕迹.json（小红书/GitHub/B站/知乎等检索，多数平台拦截）',
    ],
    caliber: {
      verdict: 'confirmed=原文/页面直接写明；probable=可推断但未直说；unverified=仅线索或缺关键字段',
      quote: '所有 quote 为逐字复制，未改写；数字与单位原样保留，未换算',
      missing: '找不到的字段写 null 并在 note 注明原因，不填推测值',
      interaction: '阅读/在看/点赞只取本机微信 leveldb；取不到写「—」；匿名页计数为空占位',
    },
    discipline: '只读；网络请求间隔 ≥5 秒；不登录/不关注/不私信；产物不含 cookie、token、webhook、登录态',
  },
  subject: matrix.subject_company || {},
  person_link: matrix.person_link || {},
  matrix: matrix,
  official_site: { source: site.source, title: site.title, fetched_at: site.fetched_at, records: site.records || [] },
  stats: { total_records: all.length, by_kind: byKind, by_verdict: byVerdict, by_source: bySource },
  records: all,
  external: {
    file: '外部痕迹.md / 外部痕迹.json',
    conclusion: '未发现任何可核实的买家/学员第三方痕迹；小红书/B站/知乎/微博/贴吧/豆瓣/黑猫投诉均被登录墙或风控拦截',
    hits: (ext.hits || []).map(h => ({ platform: h.platform, url: h.url, quote: h.quote, verdict: h.verdict || 'unverified' })),
  },
  gaps: [
    '11-19 / 10-30 / 10-21 及更早文章仍只有主页卡片信息（mid/sn 未取到，微信只在「该篇被抓打开过」后才落链接缓存）',
    '公众号 004 里的 4580/半年 与官网 3880/年、19800/3个月 是两套报价口径，差在渠道与交付边界，未取得销售话术解释',
    '两张二维码（001/003 文末咨询码、004 公开课进群码）未解码，落地页（个人微信 or 企微）未判定',
    '公众号文章的阅读/在看/点赞来自 leveldb，其余平台（小红书店铺、官网）无互动数据可取',
  ],
};

const esc = s => (s === null || s === undefined || s === '' ? '' : String(s).replace(/\|/g, '\\|').replace(/\r?\n/g, ' '));
const V = v => (v === 'confirmed' ? 'confirmed' : v === 'probable' ? 'probable' : 'unverified');

function table(rows, cols) {
  const head = '| ' + cols.map(c => c.t).join(' | ') + ' |\n|' + cols.map(() => '---').join('|') + '|\n';
  return head + rows.map(r => '| ' + cols.map(c => esc(c.f(r))).join(' | ') + ' |').join('\n') + '\n';
}

const pick = (no, kinds) => all.filter(r => (no === '*' || r.no === no) && kinds.includes(r.kind));

const md = [];
const narr = fs.readFileSync(path.join(ROOT, '_叙事.md'), 'utf8');
md.push(narr.trimEnd() + '\n');

md.push('\n---\n\n## 附录 A · 案例表（学员 / 自营 / 同行，逐条带原文）\n');
md.push(table(pick('*', ['case']), [
  { t: '篇', f: r => r.no }, { t: '位置', f: r => r.loc }, { t: '证据原话（逐字）', f: r => r.quote },
  { t: '客户类型', f: r => r.customerType }, { t: '客单价段', f: r => r.priceBand },
  { t: '判定', f: r => V(r.verdict) }, { t: '说明', f: r => r.note },
]));

md.push('\n## 附录 B · 报价与交付（公众号 vs 官网）\n');
md.push(table(pick('*', ['price', 'product']), [
  { t: '来源', f: r => r.no }, { t: '位置', f: r => r.loc }, { t: '证据原话（逐字）', f: r => r.quote },
  { t: '判定', f: r => V(r.verdict) }, { t: '说明', f: r => r.note },
]));

md.push('\n## 附录 C · 客户痛点与合规风险原话\n');
md.push(table(pick('*', ['painpoint']), [
  { t: '篇', f: r => r.no }, { t: '位置', f: r => r.loc }, { t: '证据原话（逐字）', f: r => r.quote },
  { t: '他们指出的卡点', f: r => r.blocker }, { t: '判定', f: r => V(r.verdict) }, { t: '说明', f: r => r.note },
]));

md.push('\n## 附录 D · 钩子、承诺与联系方式\n');
md.push(table(pick('*', ['hook', 'promise']), [
  { t: '来源', f: r => r.no }, { t: '位置', f: r => r.loc }, { t: '证据原话（逐字）', f: r => r.quote },
  { t: '判定', f: r => V(r.verdict) }, { t: '说明', f: r => r.note },
]));

md.push('\n## 附录 E · 转化路径逐步证据\n');
md.push(table(pick('*', ['funnel']), [
  { t: '来源', f: r => r.no }, { t: '位置', f: r => r.loc }, { t: '证据原话（逐字）', f: r => r.quote },
  { t: '判定', f: r => V(r.verdict) }, { t: '说明', f: r => r.note },
]));

md.push('\n## 附录 F · 账号与主体相关原文\n');
md.push(table(pick('*', ['account', 'positioning']), [
  { t: '来源', f: r => r.no }, { t: '位置', f: r => r.loc }, { t: '证据原话（逐字）', f: r => r.quote },
  { t: '判定', f: r => V(r.verdict) }, { t: '说明', f: r => r.note },
]));

md.push('\n## 附录 G · 其余条目（未归类）\n');
md.push(table(pick('*', ['other']), [
  { t: '来源', f: r => r.no }, { t: '位置', f: r => r.loc }, { t: '证据原话（逐字）', f: r => r.quote },
  { t: '判定', f: r => V(r.verdict) }, { t: '说明', f: r => r.note },
]));

md.push('\n## 附录 H · 未归因的 22 个 __biz（不能当矩阵号用）\n');
md.push((matrix.cache_biz_unattributed || []).map(b => '- `' + b + '`').join('\n') + '\n');
md.push('\n> 判据：这些 biz 只在「本机微信 Share Data 缓存」里出现，与 `Mzg3MDU3MDU3Mg==` 同处一个浏览会话混合池；文件内没有 nick_name / alias 可对应（仅命中 1 个无关 alias `chinanewsweekly`），无法证明与成都流量蜂存在关系，故全部 unverified、不列入矩阵。\n');

fs.writeFileSync(path.join(ROOT, '客户面.md'), md.join('\n'), 'utf8');
fs.writeFileSync(path.join(ROOT, '客户面.json'), JSON.stringify(out, null, 1), 'utf8');
console.log('records:', all.length, JSON.stringify(byKind), JSON.stringify(byVerdict), JSON.stringify(bySource));
