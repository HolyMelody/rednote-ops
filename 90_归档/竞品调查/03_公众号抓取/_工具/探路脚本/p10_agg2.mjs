// p10_agg2.mjs — chuansong.me 与 ershicimi 找号页实测
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
async function g(u, ref) {
  try {
    const r = await fetch(u, { headers: { 'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9', Referer: ref || '' }, signal: AbortSignal.timeout(15000) });
    const t = await r.text();
    return { status: r.status, len: t.length, t, err: '' };
  } catch (e) { return { status: 0, len: 0, t: '', err: e.message }; }
}

for (const u of [
  'https://chuansong.me/',
  'https://chuansong.me/account',
  'https://chuansong.me/search?q=' + encodeURIComponent('裴同学玩AI'),
  'https://www.ershicimi.com/search/account',
  'https://www.ershicimi.com/login',
]) {
  const r = await g(u);
  const plain = r.t.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
  console.log(`\n=== ${u}\nstatus=${r.status} len=${r.len} err=${r.err}`);
  console.log('plain:', plain.slice(0, 350));
  console.log('phrase 裴同学玩AI=', (r.t.match(/裴同学玩AI/g) || []).length, '流量蜂=', (r.t.match(/流量蜂/g) || []).length);
  const links = [...new Set([...r.t.matchAll(/href="([^"]+)"/g)].map(m => m[1]))].slice(0, 15);
  console.log('links:', links.join(', '));
}
