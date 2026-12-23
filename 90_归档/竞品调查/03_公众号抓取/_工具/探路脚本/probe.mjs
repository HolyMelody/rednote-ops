// 探路脚本：探测 down.mptext.top 开放接口
const base = 'https://down.mptext.top';
const H = { 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0' };

async function call(path, body) {
  const url = base + path;
  try {
    const r = await fetch(url, { method: body ? 'POST' : 'GET', headers: H, body: body ? JSON.stringify(body) : undefined });
    const t = await r.text();
    console.log(`\n=== ${path} -> ${r.status} ${r.headers.get('content-type')}`);
    console.log(t.slice(0, 1200));
  } catch (e) {
    console.log(`\n=== ${path} -> ERROR ${e.message}`);
  }
}

await call('/api/public/v1/account', { keyword: '裴同学玩AI', begin: 0, size: 5 });
await call('/api/public/v1/account', { keyword: '流量蜂', begin: 0, size: 5 });
await call('/api/public/v1/searchbiz', { keyword: '裴同学玩AI', begin: 0, size: 5 });
const root = await fetch(base + '/', { headers: H });
const html = await root.text();
console.log('\n=== root status', root.status, 'len', html.length);
console.log(html.slice(0, 600));
const m = [...html.matchAll(/src="([^"]+\.js)"/g)].map(x => x[1]);
console.log('js:', m.slice(0, 10));
