const r = await fetch('https://api.github.com/search/issues?q=' + encodeURIComponent('"mp.weixin.qq.com/s?__biz"') + '&per_page=5');
const j = await r.json();
console.log(r.status, j.total_count);
for (const it of j.items || []) {
  const m = (it.body || '').match(/https?:\/\/mp\.weixin\.qq\.com\/s\?__biz=[-\w=&%]+/);
  if (m) console.log(' -', m[0]);
}
