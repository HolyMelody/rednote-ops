// p3_verify.mjs — 复查：百度 3244 页面性质；RSSHub 实例连通性；bing 结果可见 URL 与短语上下文
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
async function g(u, ref) {
  try {
    const r = await fetch(u, { headers: { 'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9', Referer: ref || '' }, signal: AbortSignal.timeout(20000) });
    return { status: r.status, t: await r.text(), loc: r.url };
  } catch (e) { return { status: 0, t: '', err: e.message }; }
}

// 1) 百度 3244 页面
let r = await g('https://www.baidu.com/s?wd=' + encodeURIComponent('"裴同学玩AI"'), 'https://www.baidu.com/');
console.log(`[baidu] status=${r.status} len=${r.t.length} err=${r.err||''} loc=${r.loc}`);
console.log('plain:', r.t.replace(/<script[\s\S]*?<\/script>/g,' ').replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').slice(0,300));

// 2) RSSHub 实例
for (const u of [
  'https://rsshub.app/',
  'https://rsshub.rssforever.com/',
  'https://rsshub.pseudoyu.com/',
  'https://docs.rsshub.app/',
]) {
  r = await g(u);
  console.log(`\n[rsshub] ${u} status=${r.status} len=${r.t.length} err=${r.err||''}`);
  console.log('  plain:', r.t.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').slice(0,150));
}

// 3) bing 全部短语上下文 + 结果块可见域名
r = await g('https://www.bing.com/search?q=' + encodeURIComponent('"裴同学玩AI"'), 'https://www.bing.com/');
let idx = -1, n = 0;
while ((idx = r.t.indexOf('裴同学玩AI', idx + 1)) >= 0 && n < 10) {
  console.log('\n  ctx#' + n + ':', r.t.slice(Math.max(0, idx - 100), idx + 100).replace(/\s+/g, ' '));
  n++;
}
const dom = [...new Set([...r.t.matchAll(/https?:\/\/([a-z0-9.-]+)\.(com|cn|net|org|io)/gi)].map(m => m[1]))];
console.log('\n  bing result domains:', dom.slice(0, 30).join(', '));
