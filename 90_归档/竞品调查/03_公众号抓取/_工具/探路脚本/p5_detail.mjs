// p5_detail.mjs — 百度 HTML 复核；zoro plans/showcase JSON；wechat2rss 结构；RSSHub 镜像路由；聚合站连通性
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
const here = dirname(fileURLToPath(import.meta.url));
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';

async function g(u, ref, raw = false) {
  try {
    const r = await fetch(u, { headers: { 'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9', Referer: ref || '' }, signal: AbortSignal.timeout(20000) });
    const t = await r.text();
    return { status: r.status, len: t.length, t, err: '' };
  } catch (e) { return { status: 0, len: 0, t: '', err: e.message }; }
}

// A. 百度落盘 HTML 复核
const bd = readFileSync(join(here, '_p4_baidu.html'), 'utf8');
console.log('=== baidu HTML ===');
console.log('len', bd.length, 'phrase=', (bd.match(/裴同学玩AI/g) || []).length, 'mp.weixin=', (bd.match(/mp\.weixin\.qq\.com/g) || []).length, 'link?url=', (bd.match(/baidu\.com\/link\?url=/g) || []).length);
for (const m of bd.matchAll(/裴同学玩AI/g)) {
  const i = m.index;
  console.log('ctx:', bd.slice(Math.max(0, i - 90), i + 90).replace(/\s+/g, ' '));
}

// B. zoro 公开 JSON
for (const u of ['https://feed.zoro.build/api/plans', 'https://feed.zoro.build/api/showcase']) {
  const r = await g(u, 'https://feed.zoro.build/');
  console.log(`\n=== ${u} status=${r.status} len=${r.len} err=${r.err}`);
  console.log(r.t.slice(0, 1200));
}

// C. wechat2rss.xlab.app 结构
{
  const r = await g('https://wechat2rss.xlab.app/');
  console.log(`\n=== wechat2rss home status=${r.status} len=${r.len}`);
  const links = [...new Set([...r.t.matchAll(/href="([^"]+)"/g)].map(m => m[1]))].filter(x => !x.startsWith('#'));
  console.log('links:', links.slice(0, 30).join(', '));
  const apis = [...new Set([...r.t.matchAll(/(\/[a-z0-9_/-]*(?:feed|api|channel|account|wechat)[a-z0-9_/-]*)/gi)].map(m => m[1]))];
  console.log('paths:', apis.slice(0, 30).join(', '));
  const plain = r.t.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
  console.log('plain:', plain.slice(0, 500));
}

// D. RSSHub 镜像 wechat 路由探测
for (const u of ['https://rsshub.rssforever.com/', 'https://rsshub.rssforever.com/wechat', 'https://rsshub.rssforever.com/wechat2rss']) {
  const r = await g(u);
  console.log(`\n=== ${u} status=${r.status} len=${r.len} err=${r.err}`);
  console.log(r.t.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').slice(0, 200));
}

// E. 聚合站连通性（详细错误）
for (const u of ['https://chuansong.me/', 'https://ershicimi.com/', 'https://mptext.top/', 'https://www.ershicimi.com/', 'https://chuansong.me/account']) {
  const r = await g(u);
  console.log(`\n=== ${u} status=${r.status} len=${r.len} err=${r.err}`);
  console.log('plain:', r.t.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').slice(0, 150));
}
