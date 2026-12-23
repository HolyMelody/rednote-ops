// 公众号文章抓取器 v2 —— 直读 mp.weixin.qq.com 文章页
// 输入：list.json（[{url,title?}] 或纯 URL 数组）；也可 --url 单篇
// 输出：articles.json、正文/NNN-标题.md、索引.md
// 边界：正文可匿名直读；阅读/在看/点赞/留言 由微信会话异步返回，匿名页不含数值。
//       本脚本对取不到的字段写 null 并在 metricsNote 说明，绝不填估算值。
//
// 用法：
//   node scrape.mjs --list list.json [--out DIR]
//   node scrape.mjs --url "https://mp.weixin.qq.com/s/xxx" [--out DIR]

import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2);
const arg = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const OUT = arg('--out', 'D:\\RedNoteOps\\90_归档\\竞品调查\\03_公众号抓取');
const MD_DIR = path.join(OUT, '正文');
const JSON_PATH = path.join(OUT, 'articles.json');
const IDX_PATH = path.join(OUT, '索引.md');
fs.mkdirSync(MD_DIR, { recursive: true });

const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.49 NetType/WIFI Language/zh_CN';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const nowISO = () => new Date().toISOString();

let seeds = [];
if (arg('--list')) {
  const raw = JSON.parse(fs.readFileSync(arg('--list'), 'utf8'));
  seeds = raw.map(x => (typeof x === 'string' ? { url: x } : x));
} else if (arg('--url')) seeds = [{ url: arg('--url') }];
else { console.error('缺 --list 或 --url'); process.exit(1); }

const db = fs.existsSync(JSON_PATH) ? JSON.parse(fs.readFileSync(JSON_PATH, 'utf8')) : { articles: [] };
db.meta = { target: '裴同学玩AI', source: 'mp.weixin.qq.com 文章页直读（匿名）', generatedAt: nowISO(), ...(db.meta || {}) };
db.articles = db.articles || [];
const done = new Set(db.articles.map(a => a.url));

function html2md(html) {
  let s = html;
  s = s.replace(/<script[\s\S]*?<\/script>/gi, '').replace(/<style[\s\S]*?<\/style>/gi, '');
  s = s.replace(/<img[^>]*>/gi, m => {
    const src = (m.match(/data-src="([^"]+)"/) || m.match(/src="([^"]+)"/) || [])[1] || '';
    const alt = (m.match(/alt="([^"]*)"/) || [])[1] || '';
    return src && !src.startsWith('data:') ? `\n\n![${alt}](${src})\n\n` : '';
  });
  s = s.replace(/<(h[1-6])[^>]*>([\s\S]*?)<\/\1>/gi, (m, tag, x) => `\n\n${'#'.repeat(+tag[1])} ${x.replace(/<[^>]+>/g, '').trim()}\n\n`);
  s = s.replace(/<blockquote[^>]*>([\s\S]*?)<\/blockquote>/gi, (m, x) => `\n\n> ${x.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim()}\n\n`);
  s = s.replace(/<(strong|b)[^>]*>([\s\S]*?)<\/\1>/gi, (m, t, x) => `**${x.replace(/<[^>]+>/g, '')}**`);
  s = s.replace(/<(em|i)[^>]*>([\s\S]*?)<\/\1>/gi, (m, t, x) => `*${x.replace(/<[^>]+>/g, '')}*`);
  s = s.replace(/<li[^>]*>([\s\S]*?)<\/li>/gi, (m, x) => `\n- ${x.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim()}`);
  s = s.replace(/<br\s*\/?>/gi, '\n');
  s = s.replace(/<\/(p|section|div|tr|h[1-6]|ul|ol|table)>/gi, '\n\n');
  s = s.replace(/<t[dh][^>]*>/gi, ' | ');
  s = s.replace(/<a[^>]*href="([^"]*)"[^>]*>([\s\S]*?)<\/a>/gi, (m, href, x) => { const t = x.replace(/<[^>]+>/g, '').trim(); return t ? `[${t}](${href})` : ''; });
  s = s.replace(/<[^>]+>/g, '');
  s = s.replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&ldquo;/g, '“').replace(/&rdquo;/g, '”');
  return s.split('\n').map(l => l.replace(/[ \t]+/g, ' ').trim()).join('\n').replace(/\n{3,}/g, '\n\n').trim();
}

async function fetchArticle(url) {
  const r = await fetch(url, { headers: { 'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9' }, redirect: 'follow', signal: AbortSignal.timeout(30000) });
  const html = await r.text();
  const grab = re => (html.match(re) || [])[1] || '';
  if (!html.includes('id="js_content"')) {
    const why = grab(/weui-msg__title[^>]*>([^<]{2,60})</) || '文章页未返回正文（链接失效或需微信会话）';
    const e = new Error(why); e.code = 'NO_BODY'; throw e;
  }
  const seg = html.split('id="js_content"')[1] || '';
  const inner = seg.slice(seg.indexOf('>') + 1).split('<script')[0];
  const md = html2md(inner);
  const ct = grab(/var\s+ct\s*=\s*"?(\d+)/);
  return {
    status: r.status,
    title: grab(/property="og:title"\s+content="([^"]*)"/) || html2md(grab(/<h1[^>]*rich_media_title[^>]*>([\s\S]*?)<\/h1>/)),
    account: grab(/var\s+nick_?name\s*=\s*(?:htmlDecode\()?"([^"]*)"/) || grab(/var\s+nickname\s*=\s*"([^"]*)"/),
    author: grab(/var\s+author\s*=\s*"([^"]*)"/),
    publishTs: ct ? +ct : null,
    md,
    images: [...new Set([...md.matchAll(/!\[[^\]]*\]\((https?:[^)]+)\)/g)].map(m => m[1]))],
  };
}

const timeText = ts => {
  if (!ts) return '';
  const d = new Date(ts * 1000); const p = x => String(x).padStart(2, '0');
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`;
};

let n = db.articles.filter(a => a.bodyFile).length;
for (const [i, seed] of seeds.entries()) {
  if (done.has(seed.url)) { console.log(`跳过已抓 ${i + 1}/${seeds.length}`); continue; }
  let ok = false;
  for (let attempt = 1; attempt <= 3 && !ok; attempt++) {
    try {
      const a = await fetchArticle(seed.url);
      n++;
      const fname = String(n).padStart(3, '0') + '-' + (a.title || 'untitled').replace(/[\\/:*?"<>|]/g, '_').slice(0, 60) + '.md';
      const rec = {
        id: n, url: seed.url,
        title: a.title || seed.title || '', account: a.account || seed.account || '', author: a.author || '',
        publishTime: timeText(a.publishTs) || seed.publish || '', publishTs: a.publishTs,
        read: null, like: null, looking: null, comments: [],
        metricsNote: '阅读/在看/点赞/留言由微信客户端会话异步返回；匿名页面只有空占位变量，本次未取得，不做估算',
        bodyFile: '正文/' + fname, bodyChars: a.md.length, images: a.images.length,
        httpStatus: a.status, fetchedAt: nowISO(),
        source: 'mp.weixin.qq.com 文章页直读（iPhone MicroMessenger UA，匿名）',
      };
      const front = ['---', `title: ${rec.title}`, `account: ${rec.account}`, `publish: ${rec.publishTime}`,
        'read: 未取得（需微信会话）', 'like: 未取得（需微信会话）', 'looking: 未取得（需微信会话）',
        'comments: 未取得（客户端异步加载）', `url: ${rec.url}`, `fetched_at: ${rec.fetchedAt}`, '---', ''].join('\n');
      fs.writeFileSync(path.join(MD_DIR, fname), front + a.md + '\n', 'utf8');
      db.articles.push(rec); done.add(rec.url);
      console.log(`OK ${i + 1}/${seeds.length} 《${rec.title.slice(0, 30)}》 ${rec.publishTime} ${rec.bodyChars}字 ${rec.images}图`);
      ok = true;
    } catch (e) {
      console.log(`ERR ${i + 1}/${seeds.length} 第${attempt}次 ${e.code || ''} ${e.message.slice(0, 100)}`);
      await sleep(attempt * 4000);
      if (e.code === 'NO_BODY' && attempt === 3) {
        db.articles.push({ url: seed.url, title: seed.title || '', status: 'blocked', error: e.message, fetchedAt: nowISO() });
        done.add(seed.url);
      }
    }
  }
  fs.writeFileSync(JSON_PATH, JSON.stringify(db, null, 2), 'utf8');
  await sleep(3000 + Math.floor(Math.random() * 4000));
}

const okList = db.articles.filter(a => a.bodyFile).sort((x, y) => (y.publishTs || 0) - (x.publishTs || 0));
const failed = db.articles.filter(a => !a.bodyFile);
db.meta.articles = okList.length;
db.meta.updatedAt = nowISO();
fs.writeFileSync(JSON_PATH, JSON.stringify(db, null, 2), 'utf8');

if (!okList.length && !failed.length) {
  console.log('本次没有可写入索引的条目，保留原索引.md 不动');
  process.exit(0);
}
const lines = [
  `# 公众号「${db.meta.target}」文章索引`, '',
  `- 生成时间：${nowISO()}`,
  `- 正文可读：${okList.length} 篇；未取得：${failed.length} 条`,
  `- 来源：${db.meta.source}`,
  `- 口径：阅读 / 在看 / 点赞 / 留言 需微信客户端会话，匿名页无此数值，一律记「—」，不做估算。`, '',
  '| # | 标题 | 发布时间 | 阅读 | 在看 | 点赞 | 字数 | 正文 |',
  '|---|---|---|---|---|---|---|---|',
  ...okList.map(a => `| ${a.id} | ${a.title.replace(/\|/g, '/')} | ${a.publishTime} | — | — | — | ${a.bodyChars} | [${path.basename(a.bodyFile)}](${encodeURI(a.bodyFile)}) |`),
];
if (failed.length) {
  lines.push('', '## 未取得', '', '| 链接 | 原因 |', '|---|---|');
  failed.forEach(f => lines.push(`| ${f.url} | ${f.error || '未知'} |`));
}
fs.writeFileSync(IDX_PATH, lines.join('\n') + '\n', 'utf8');
console.log(`\n完成：正文 ${okList.length} 篇 / 未取得 ${failed.length} 条`);
