const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36';
const KW = encodeURIComponent('裴同学玩AI');
const targets = [
  ['anyv-search', `https://www.anyv.net/index.php/search?kw=${KW}`],
  ['anyv-search2', `https://www.anyv.net/search?kw=${KW}`],
  ['weixinyidu', `https://www.weixinyidu.com/search?keyword=${KW}`],
  ['wxnmh', `https://www.wxnmh.com/search.htm?keyword=${KW}`],
  ['pinlue', `https://www.pinlue.com/search?keyword=${KW}`],
  ['wxkol', `https://www.wxkol.com/search?keyword=${KW}`],
  ['ershicimi', `https://www.ershicimi.com/search?q=${KW}`],
  ['chuansongme', `https://chuansongme.com/search?q=${KW}`],
];
for (const [name, u] of targets) {
  try {
    const r = await fetch(u, { headers: { 'User-Agent': UA, 'Accept-Language': 'zh-CN' }, redirect: 'follow', signal: AbortSignal.timeout(15000) });
    const t = await r.text();
    const plain = t.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<style[\s\S]*?<\/style>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
    const hit = plain.includes('裴同学');
    console.log(`\n== ${name} ${r.status} len=${t.length} 命中裴同学=${hit} final=${r.url.slice(0, 80)}`);
    console.log('  ', plain.slice(0, 180));
  } catch (e) { console.log(`\n== ${name} ERR ${e.message}`); }
}
