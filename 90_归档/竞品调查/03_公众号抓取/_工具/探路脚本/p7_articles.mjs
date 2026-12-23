// p7_articles.mjs — 1) wechat2rss 完整清单查号；2) 取 showcase 文章样本；3) 文章 HTML 互动量字段检查
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
const here = dirname(fileURLToPath(import.meta.url));
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
async function g(u, ref) {
  try {
    const r = await fetch(u, { headers: { 'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9', Referer: ref || '' }, signal: AbortSignal.timeout(20000) });
    const t = await r.text();
    return { status: r.status, len: t.length, t, err: '' };
  } catch (e) { return { status: 0, len: 0, t: '', err: e.message }; }
}

// 1. wechat2rss /list/ 内链接
{
  const r = await g('https://wechat2rss.xlab.app/list/');
  const links = [...new Set([...r.t.matchAll(/href="([^"]+)"/g)].map(m => m[1]))];
  console.log('=== /list/ links ===');
  links.forEach(x => console.log(' ', x));
  // 完整列表
  for (const u of ['https://wechat2rss.xlab.app/list/all/', 'https://wechat2rss.xlab.app/list/all.html', 'https://wechat2rss.xlab.app/feed/']) {
    const x = await g(u);
    console.log(`\n${u} -> ${x.status} len=${x.len} err=${x.err} phrase=${(x.t.match(/裴同学玩AI/g)||[]).length}`);
    console.log('  plain:', x.t.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').slice(0,200));
  }
}

// 2. showcase 文章样本
const sh = await g('https://feed.zoro.build/api/showcase');
const items = JSON.parse(sh.t).items.slice(0, 3);
console.log('\n=== sample articles ===');
for (const it of items) console.log(' ', it.account, '|', it.url);

// 3. 拉取文章 HTML，检查互动量字段
const report = [];
for (const it of items) {
  const r = await g(it.url, 'https://mp.weixin.qq.com/');
  const t = r.t;
  const probes = {
    read_num: /(?:read_num|readNum|阅读量)\s*[:=]\s*"?(\d+)/i,
    like_num: /(?:like_num|likeNum|赞同数|点赞)\s*[:=]\s*"?(\d+)/i,
    old_like: /(?:old_like_num|oldLikeNum)\s*[:=]\s*"?(\d+)/i,
    comment: /(?:comment_count|commentCount|留言数|评论数)\s*[:=]\s*"?(\d+)/i,
  };
  const hits = {};
  for (const [k, re] of Object.entries(probes)) {
    const m = t.match(re);
    hits[k] = m ? m[1] : null;
  }
  // 页面内可见「阅读」「点赞」「留言」上下文片段
  const ctx = {};
  for (const kw of ['阅读', '点赞', '留言', '在看']) {
    const i = t.indexOf(kw);
    ctx[kw] = i >= 0 ? t.slice(Math.max(0, i - 60), i + 80).replace(/\s+/g, ' ') : null;
  }
  const title = (t.match(/<h1[^>]*class="rich_media_title"[^>]*>([\s\S]*?)<\/h1>/) || [])[1]?.replace(/\s+/g,' ').trim();
  report.push({ account: it.account, url: it.url, status: r.status, len: t.length, title, hits, ctx });
  console.log(`\n--- ${it.account} [${r.status}] len=${t.length} title=${title || '(无)'}`);
  console.log('  hits:', JSON.stringify(hits));
  console.log('  ctx:', JSON.stringify(ctx, null, 1));
}
writeFileSync(join(here, '_p7_articles.json'), JSON.stringify(report, null, 2), 'utf8');
console.log('\nDONE -> _p7_articles.json');
