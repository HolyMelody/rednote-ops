const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36';
const H = { 'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml', 'Accept-Language': 'zh-CN,zh;q=0.9' };

async function raw(url, headers = {}) {
  try {
    const r = await fetch(url, { headers: { ...H, ...headers }, redirect: 'follow', signal: AbortSignal.timeout(25000) });
    return { status: r.status, url: r.url, setCookie: r.headers.getSetCookie?.() || [], text: await r.text() };
  } catch (e) { return { status: 0, error: e.message, text: '' }; }
}
const clean = s => s.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<style[\s\S]*?<\/style>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();

// A. 搜狗：先取首页 cookie，再搜索
let home = await raw('https://weixin.sogou.com/');
console.log('== sogou home', home.status, 'cookies', home.setCookie.length, home.setCookie.map(c => c.split(';')[0]).join(' | '));
const cookie = home.setCookie.map(c => c.split(';')[0]).join('; ');
let s = await raw('https://weixin.sogou.com/weixin?type=1&query=' + encodeURIComponent('裴同学玩AI'), cookie ? { Cookie: cookie } : {});
console.log('== sogou search w/ cookie', s.status, 'len', s.text.length);
console.log(clean(s.text).slice(0, 500));

// B. Bing 站内搜索
for (const q of ['"裴同学玩AI" site:mp.weixin.qq.com', '裴同学玩AI 公众号']) {
  const b = await raw('https://cn.bing.com/search?q=' + encodeURIComponent(q) + '&setlang=zh-cn');
  console.log('\n== bing', q, b.status, 'len', b.text.length);
  const urls = [...new Set([...b.text.matchAll(/https?:\/\/mp\.weixin\.qq\.com\/s[^"'&<\s]+/g)].map(m => m[0]))];
  console.log('article urls:', urls.slice(0, 10));
  console.log(clean(b.text).slice(0, 400));
}
