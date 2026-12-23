// p6_detail.mjs — wechat2rss /list 匿名清单；zoro JS 内 api 路径与匿名搜索；ershicimi 找号门；chuansong DNS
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

// 1. wechat2rss /list/
{
  const r = await g('https://wechat2rss.xlab.app/list/', 'https://wechat2rss.xlab.app/');
  console.log(`=== wechat2rss /list/ status=${r.status} len=${r.len} err=${r.err}`);
  const plain = r.t.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
  console.log('plain:', plain.slice(0, 600));
  console.log('phrase 裴同学玩AI=', (r.t.match(/裴同学玩AI/g) || []).length, '流量蜂=', (r.t.match(/流量蜂/g) || []).length);
  const feeds = [...new Set([...r.t.matchAll(/\/feed\/[a-z0-9=_-]+/gi)].map(m => m[0]))];
  console.log('feeds:', feeds.slice(0, 20).join(', '));
}

// 2. zoro 前端 JS 内全部 /api/ 路径
{
  const home = await g('https://feed.zoro.build/');
  const js = [...new Set([...home.t.matchAll(/\/_v2\/assets\/[A-Za-z0-9.-]+\.js/g)].map(m => m[0]))];
  const apiSet = new Set();
  for (const j of js.slice(0, 20)) {
    const r = await g('https://feed.zoro.build' + j);
    for (const m of r.t.matchAll(/["'`](\/api\/[a-z0-9/_{}.-]+)["'`]/g)) apiSet.add(m[1]);
  }
  // 再拉 history-fetch / 相关 chunk
  const idx = await g('https://feed.zoro.build/_v2/assets/index-DlSXV93l.js');
  for (const m of idx.t.matchAll(/["'`](\/api\/[a-z0-9/_{}.-]+)["'`]/g)) apiSet.add(m[1]);
  console.log('\n=== zoro api paths ===');
  [...apiSet].sort().forEach(x => console.log(' ', x));

  // 试匿名可能的搜索/采集接口（不带 token）
  for (const ep of ['/api/accounts', '/api/accounts/search', '/api/channels', '/api/history-fetch', '/api/fetch-task', '/api/articles']) {
    const r = await g('https://feed.zoro.build' + ep, 'https://feed.zoro.build/');
    console.log(`  GET ${ep} -> ${r.status} len=${r.len} ${r.t.slice(0, 120).replace(/\s+/g, ' ')}`);
  }
}

// 3. ershicimi 找号页门
{
  for (const u of ['https://www.ershicimi.com/', 'https://www.ershicimi.com/accounts', 'https://www.ershicimi.com/search']) {
    const r = await g(u);
    const plain = r.t.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
    console.log(`\n=== ${u} status=${r.status} len=${r.len} err=${r.err}`);
    console.log('plain:', plain.slice(0, 300));
    console.log('登录/注册/会员命中:', /登录|注册|会员/.test(plain));
  }
}
