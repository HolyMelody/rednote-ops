// p11_gate.mjs — zoro register/invite 门控；rsshub 503 正文；百度 link 跳转解析
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
async function g(u, ref) {
  try {
    const r = await fetch(u, { headers: { 'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9', Referer: ref || '' }, signal: AbortSignal.timeout(15000) });
    const t = await r.text();
    return { status: r.status, len: t.length, t, err: '', loc: r.url };
  } catch (e) { return { status: 0, len: 0, t: '', err: e.message }; }
}

for (const u of ['https://feed.zoro.build/register', 'https://feed.zoro.build/invite', 'https://feed.zoro.build/login']) {
  const r = await g(u);
  const plain = r.t.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
  console.log(`\n=== ${u} status=${r.status} len=${r.len} err=${r.err}\n${plain.slice(0, 250)}`);
}

// rsshub 503 正文
const r = await g('https://rsshub.rssforever.com/wechat');
console.log(`\n=== rsshub /wechat ${r.status} len=${r.len}\n${r.t.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').slice(0,250)}`);

// 百度结果跳转：解析落盘 HTML 里的 link?url 列表并跟跳前 5 个
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
const here = dirname(fileURLToPath(import.meta.url));
const bd = readFileSync(join(here, '_p4_baidu.html'), 'utf8');
const links = [...new Set([...bd.matchAll(/href="(https?:\/\/www\.baidu\.com\/link\?url=[^"]+)"/g)].map(m => m[1]))].slice(0, 8);
console.log('\n=== baidu redirects ===', links.length);
for (const l of links) {
  const x = await g(l, 'https://www.baidu.com/');
  const m = x.t.match(/URL=([^\s"'>]+)/) || x.t.match(/location\.href\s*=\s*["']([^"']+)/);
  console.log(`  ${x.status} -> ${m ? m[1].slice(0, 120) : '(no redirect target)'}`);
}
