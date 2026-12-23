const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
const H = { 'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8', 'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8' };
const KW = '裴同学玩AI';

async function get(url, headers = {}) {
  try {
    const r = await fetch(url, { headers: { ...H, ...headers }, redirect: 'follow', signal: AbortSignal.timeout(25000) });
    return { status: r.status, text: await r.text(), finalUrl: r.url };
  } catch (e) { return { status: 0, text: '', error: e.message }; }
}
function urls(t) {
  const a = [...new Set([...t.matchAll(/https?:\/\/mp\.weixin\.qq\.com\/s[^"'&<>\\ ]+/g)].map(m => m[0]))];
  return a;
}
const engines = [
  ['bing-intl', 'https://www.bing.com/search?q=' + encodeURIComponent(`site:mp.weixin.qq.com "${KW}"`) + '&setmkt=zh-CN&setlang=zh-Hans'],
  ['bing-nosite', 'https://www.bing.com/search?q=' + encodeURIComponent(`"${KW}" 公众号`) + '&setmkt=zh-CN'],
  ['baidu', 'https://www.baidu.com/s?wd=' + encodeURIComponent(`site:mp.weixin.qq.com ${KW}`)],
  ['so360', 'https://www.so.com/s?q=' + encodeURIComponent(`site:mp.weixin.qq.com ${KW}`)],
  ['sogou-web', 'https://www.sogou.com/web?query=' + encodeURIComponent(`site:mp.weixin.qq.com ${KW}`)],
  ['ddg', 'https://html.duckduckgo.com/html/?q=' + encodeURIComponent(`site:mp.weixin.qq.com "${KW}"`)],
];
for (const [name, u] of engines) {
  const r = await get(u);
  const found = urls(r.text || '');
  const hasKw = (r.text || '').includes('裴同学');
  console.log(`== ${name} ${r.status} len=${(r.text || '').length} kw=${hasKw} mp=${found.length}`);
  found.slice(0, 5).forEach(x => console.log('   ', x.slice(0, 160)));
}
