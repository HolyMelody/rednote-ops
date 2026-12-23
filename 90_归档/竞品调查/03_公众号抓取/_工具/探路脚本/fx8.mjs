const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36';
async function g(u) {
  try {
    const r = await fetch(u, { headers: { 'User-Agent': UA, 'Accept-Language': 'zh-CN' }, signal: AbortSignal.timeout(18000) });
    const t = await r.text();
    return { s: r.status, t, u: r.url };
  } catch (e) { return { s: 0, t: '', e: e.message }; }
}
const plain = t => t.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<style[\s\S]*?<\/style>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();

const home = await g('https://www.cimidata.com/');
console.log('home', home.s, 'len', home.t.length);
console.log(' links:', [...new Set([...home.t.matchAll(/href="(\/[^"]{2,60})"/g)].map(m => m[1]))].slice(0, 30).join(' '));
console.log(' api:', [...new Set([...home.t.matchAll(/\/(?:api|v1|v2)\/[a-z0-9/_-]{2,40}/gi)].map(m => m[0]))].slice(0, 20).join(' '));

for (const p of ['/api/v1/search?keyword=%E8%A3%B4%E5%90%8C%E5%AD%A6%E7%8E%A9AI', '/api/search?q=%E8%A3%B4%E5%90%8C%E5%AD%A6%E7%8E%A9AI', '/search/account?q=%E8%A3%B4%E5%90%8C%E5%AD%A6%E7%8E%A9AI']) {
  const r = await g('https://www.cimidata.com' + p);
  console.log('\n', p, r.s, 'len', r.t.length);
  console.log(' ', plain(r.t).slice(0, 160) || r.t.slice(0, 160));
}
