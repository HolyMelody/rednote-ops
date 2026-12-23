const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36';
async function g(u) {
  try { const r = await fetch(u, { headers: { 'User-Agent': UA }, signal: AbortSignal.timeout(20000) }); return { s: r.status, t: await r.text(), u: r.url }; }
  catch (e) { return { s: 0, t: '', e: e.message }; }
}
const plain = t => t.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<style[\s\S]*?<\/style>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
const r = await g('https://changfengbox.top/');
console.log('home', r.s, 'len', r.t.length, r.e || '');
console.log(plain(r.t).slice(0, 400));
console.log('\nlinks:', [...new Set([...r.t.matchAll(/href="([^"#]{1,80})"/g)].map(m => m[1]))].slice(0, 40).join(' '));
console.log('\nscripts:', [...new Set([...r.t.matchAll(/src="([^"]+\.js)"/g)].map(m => m[1]))].slice(0, 15).join(' '));
for (const p of ['/wechat', '/app', '/wx', '/tool']) {
  const x = await g('https://changfengbox.top' + p);
  console.log(`\n${p} ${x.s} len ${x.t.length}`, plain(x.t).slice(0, 120));
}
