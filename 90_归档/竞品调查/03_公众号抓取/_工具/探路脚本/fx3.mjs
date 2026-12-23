const r = await fetch('https://api.github.com/search/issues?q=' + encodeURIComponent('"mp.weixin.qq.com/s?__biz"') + '&sort=created&order=desc&per_page=10');
const j = await r.json();
const links = [];
for (const it of j.items || []) {
  const m = (it.body || '').match(/https?:\/\/mp\.weixin\.qq\.com\/s\?__biz=[-\w=&%]+/);
  if (m) links.push({ d: it.created_at, u: m[0] });
}
console.log(links.map(x => x.d + ' ' + x.u).join('\n'));

const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.49 NetType/WIFI Language/zh_CN';
for (const { u } of links.slice(0, 4)) {
  try {
    const resp = await fetch(u, { headers: { 'User-Agent': UA, 'Accept-Language': 'zh-CN' }, signal: AbortSignal.timeout(25000) });
    const t = await resp.text();
    const title = (t.match(/<meta property="og:title" content="([^"]*)"/) || [])[1] || '';
    const err = (t.match(/weui-msg__title[^>]*>([^<]{2,60})</) || [])[1] || '';
    console.log(`\n${resp.status} len=${t.length} js_content=${t.includes('id="js_content"')} title=${title.slice(0, 40)} err=${err}`);
  } catch (e) { console.log('ERR', e.message); }
}
