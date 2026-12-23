// 合并互动数据（来自微信客户端缓存 localStorage 与公众号主页/文章页截图）到 articles.json，并重建 索引.md
import fs from 'node:fs';
import path from 'node:path';

const OUT = 'D:\\RedNoteOps\\90_归档\\竞品调查\\03_公众号抓取';
const JP = path.join(OUT, 'articles.json');
const IDX = path.join(OUT, '索引.md');
const db = JSON.parse(fs.readFileSync(JP, 'utf8'));

const now = () => new Date().toISOString();
const midOf = u => (u && (u.match(/mid=(\d+)/) || [])[1]) || null;
const snOf = u => (u && (u.match(/sn=([0-9a-f]{20,40})/) || u.match(/\/s\/([A-Za-z0-9_-]{10,30})/) || [])[1]) || null;

// 短链文章（无 mid）用 sn 对齐：sn 46979d57… 即 mid 2247484460
const SN_TO_MID = { '46979d5783b6f9c11d1601ee694c77c4': '2247484460' };

// 证据：微信内置浏览器 localStorage(__WXLS__bottom_interaction_status) + 公众号主页/文章页截图
const METRICS = {
  '2247484460': { read: 370, like: 11, looking: 3, comments: 0, share: 62, src: '微信 localStorage read_num=370/old_like_count=11/like_count=3/comment_count=0；文章页底栏截图 u_i wx4.png 亦显示 11/62/3' },
  '2247484489': { read: 315, like: 7, looking: 2, comments: 0, share: 15, src: '公众号主页卡片截图 _ui/ex1.png「阅读315 赞7」；文章页底栏 a_i ex2.png 显示 7/15/2；localStorage old_like_count=7 like_count=2 comment_count=0' },
  '2247484268': { read: 340, like: 4, looking: 2, comments: null, share: 18, src: '主页卡片截图 _ui/ex3.png「阅读340 赞4」；文章页底栏 ex4.png 显示 4/18/2' },
  '2247484145': { read: 496, like: 5, looking: null, comments: null, share: null, src: '主页卡片截图 _ui/ex7.png「阅读496 赞5」；未进文章页，在看与转发未取' },
};

// 仅拿到主页卡片信息、尚无文章链接的条目（url 为空，正文未取）
const PENDING = [
  { title: '小红书×AI 虚拟产品｜团队月GMV20w，我们让 AI 接…', publishTime: '2026-11-19', read: 457, like: 9, looking: null, share: null, src: '主页卡片截图 _ui/ex7.png「阅读457 赞9 1个朋友转发」；卡片标题被截断，文章链接未取得' },
  { title: 'AI原创产品案例：卖结构化面试资料，一份49，5个月卖…', publishTime: '2026-10-30', read: 504, like: 4, looking: null, share: null, src: '主页卡片截图 _ui/ex7.png「阅读504 赞4」；标题被截断，文章链接未取得' },
  { title: '（10月21日卡片，标题未展开）', publishTime: '2026-10-21', read: null, like: null, looking: null, share: null, src: '主页卡片截图 _ui/ex7.png 底部露出「10月21日」卡片，尚未滚动展开' },
];

// 1) 清理 blocked 占位（同一 mid 已有正文的）
const okMids = new Set(db.articles.filter(a => a.bodyFile).map(a => midOf(a.url)).filter(Boolean));
db.articles = db.articles.filter(a => {
  if (!a.bodyFile && a.status === 'blocked') return !okMids.has(midOf(a.url));
  return true;
});

// 2) 注入互动数据
for (const a of db.articles) {
  const m = METRICS[midOf(a.url) || SN_TO_MID[snOf(a.url)]] ||
    ((a.title || '').startsWith('用AI做原创教辅资料') ? METRICS['2247484460'] : null);
  if (!m) continue;
  a.read = m.read; a.like = m.like; a.looking = m.looking; a.comments = m.comments ?? [];
  a.metricsNote = m.src;
  a.metricsSource = 'wechat-client';
  if (m.share != null) a.metricsNote += `；转发/分享=${m.share}（口径外字段，仅记录在说明里）`;
  a.updatedAt = now();
}

// 3) 追加仅有清单信息的条目（不带 URL，不编数据）
let nextId = Math.max(0, ...db.articles.map(a => a.id || 0)) + 1;
for (const p of PENDING) {
  if (db.articles.some(a => a.title === p.title)) continue;
  db.articles.push({
    id: nextId++, url: null, title: p.title, account: '裴同学玩AI', author: '山醒时分',
    publishTime: p.publishTime, publishTs: null,
    read: p.read, like: p.like, looking: p.looking, comments: [],
    metricsNote: p.src, metricsSource: 'profile-card-screenshot',
    bodyFile: null, bodyChars: null, images: null, httpStatus: null, fetchedAt: now(),
    source: 'mp.weixin.qq.com 公众号主页卡片（微信内置浏览器）',
  });
}

const ok = db.articles.filter(a => a.bodyFile).sort((x, y) => (y.publishTs || 0) - (x.publishTs || 0));
const pend = db.articles.filter(a => !a.bodyFile);
db.status = ok.length ? 'partial' : 'blocked';
db.meta = {
  ...(db.meta || {}),
  target: '裴同学玩AI',
  biz: 'Mzg3MDU3MDU3Mg==',
  generatedAt: db.meta?.generatedAt || now(),
  updatedAt: now(),
  articles: ok.length,
  pending: pend.length,
  metricsCaveat: '阅读/在看/赞取自已登录微信客户端：localStorage 的 read_num/like_count/old_like_count 与公众号主页卡片、文章页底栏截图；微信页面本身对匿名访问只给空占位，故必须借客户端会话。取不到的写 null 并说明，不做估算。',
  fetchRecipe: '匿名可读的文章页需带 chksm 与 scene=38：https://mp.weixin.qq.com/s?__biz=..&mid=..&idx=..&sn=..&chksm=<任意已见值>&scene=38',
  nextInputNeeded: '其余文章（11-19、10-30、10-21 及更早）的 mid/sn：在微信内置浏览器逐篇打开后会落到本地缓存，或直接在客户端点开复制链接',
};

fs.writeFileSync(JP, JSON.stringify(db, null, 2), 'utf8');

// 4) 重建索引
const fmt = v => (v === null || v === undefined ? '—' : v);
const reads = ok.map(a => a.read).filter(v => typeof v === 'number').sort((x, y) => x - y);
const median = reads.length ? (reads.length % 2 ? reads[(reads.length - 1) / 2] : Math.round((reads[reads.length / 2 - 1] + reads[reads.length / 2]) / 2)) : null;
const lines = [
  '# 公众号「裴同学玩AI」文章索引', '',
  `- 更新时间：${now()}`,
  `- 正文已入库：${ok.length} 篇；仅有清单信息（缺链接/正文）：${pend.length} 条`,
  `- 公众号：裴同学玩AI（四川 成都，biz=Mzg3MDU3MDU3Mg==，作者署名「山醒时分」）`,
  `- 正文来源：mp.weixin.qq.com 文章页直读（iPhone MicroMessenger UA + chksm + scene=38，无需登录）`,
  `- 互动数据来源：本机已登录微信内置浏览器的 localStorage（read_num / like_count / old_like_count）与主页卡片、文章页底栏截图`,
  `- 口径：阅读=read_num；赞=old_like_count（页面👍）；在看=like_count（页面♡）；留言=comment_count。取不到记「—」，不做估算。`, '',
  '| # | 标题 | 发布时间 | 阅读 | 在看 | 赞 | 字数 | 正文 |',
  '|---|---|---|---|---|---|---|---|',
  ...ok.map(a => `| ${a.id} | ${a.title.replace(/\|/g, '/')} | ${a.publishTime} | ${fmt(a.read)} | ${fmt(a.looking)} | ${fmt(a.like)} | ${a.bodyChars} | [${path.basename(a.bodyFile)}](${encodeURI(a.bodyFile)}) |`),
];
if (pend.length) {
  lines.push('', '## 仅有清单信息（待补链接与正文）', '', '| 标题 | 日期 | 阅读 | 赞 | 说明 |', '|---|---|---|---|---|');
  pend.forEach(p => lines.push(`| ${p.title.replace(/\|/g, '/')} | ${p.publishTime || '—'} | ${fmt(p.read)} | ${fmt(p.like)} | ${p.metricsNote || (p.error || '')} |`));
}
lines.push('', '## 汇总', '',
  `- 时间跨度：${ok.length ? ok[ok.length - 1].publishTime.slice(0, 10) + ' ~ ' + ok[0].publishTime.slice(0, 10) : '—'}`,
  `- 阅读中位数（已取到阅读数的 ${reads.length} 篇）：${median ?? '—'}`,
  `- 阅读最高：${ok.slice().filter(a => a.read != null).sort((a, b) => b.read - a.read)[0]?.title || '—'}`,
);
fs.writeFileSync(IDX, lines.join('\n') + '\n', 'utf8');

console.log(`正文 ${ok.length} 篇 / 待补 ${pend.length} 条；阅读中位数 ${median}`);
ok.forEach(a => console.log(`  ${a.publishTime.slice(0, 10)}  阅读${fmt(a.read)} 在看${fmt(a.looking)} 赞${fmt(a.like)}  ${a.title.slice(0, 30)}`));

