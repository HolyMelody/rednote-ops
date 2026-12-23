const r = await fetch('https://api.github.com/search/issues?q=' + encodeURIComponent('"mp.weixin.qq.com/mp/appmsgalbum"') + '&per_page=10');
const j = await r.json();
const links = [];
for (const it of j.items || []) {
  const m = (it.body || '').match(/https?:\/\/mp\.weixin\.qq\.com\/mp\/appmsgalbum\?[^\s\)\]"'<>]+/);
  if (m) links.push(m[0]);
}
console.log('found', links.length);
links.slice(0, 3).forEach(x => console.log(x));
const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.49 NetType/WIFI Language/zh_CN';
for (const l of links.slice(0, 2)) {
  try {
    const u = l.includes('f=json') ? l : l + '&f=json&count=10';
    const resp = await fetch(u, { headers: { 'User-Agent': UA }, signal: AbortSignal.timeout(20000) });
    const t = await resp.text();
    console.log(`\n${resp.status} len=${t.length} ${t.slice(0, 260)}`);
    const o = JSON.parse(t);
    const g = o.getalbum_resp || {};
    console.log('  count=', g.article_count, 'got=', g.article_list?.length, '首条=', JSON.stringify(g.article_list?.[0]).slice(0, 220));
  } catch (e) { console.log('ERR', e.message); }
}
