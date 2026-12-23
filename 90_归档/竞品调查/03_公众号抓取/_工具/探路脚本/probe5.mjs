const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36';
const H = { 'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9' };

async function raw(url, opts = {}) {
  try {
    const r = await fetch(url, { headers: { ...H, ...(opts.headers || {}) }, redirect: 'follow', signal: AbortSignal.timeout(20000) });
    return { status: r.status, url: r.url, ct: r.headers.get('content-type'), text: await r.text() };
  } catch (e) { return { status: 0, error: e.message }; }
}
const clean = s => s.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<style[\s\S]*?<\/style>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();

// 1 搜狗微信 账号搜索
let r = await raw('https://weixin.sogou.com/weixin?type=1&query=' + encodeURIComponent('裴同学玩AI'));
console.log('== sogou type1', r.status, r.error || '', 'len', r.text?.length);
console.log(clean(r.text || '').slice(0, 600));

// 2 搜狗微信 文章搜索
r = await raw('https://weixin.sogou.com/weixin?type=2&query=' + encodeURIComponent('裴同学玩AI'));
console.log('\n== sogou type2', r.status, r.error || '', 'len', r.text?.length);
console.log(clean(r.text || '').slice(0, 600));

// 3 feed.zoro.build openapi 分包
r = await raw('https://feed.zoro.build/_v2/assets/open-api-B-t42Jxs.js');
console.log('\n== zoro open-api', r.status, 'len', r.text?.length);
if (r.text) {
  const paths = [...new Set([...r.text.matchAll(/["'`](\/[a-z0-9][^"'`\\ ]{2,60})["'`]/g)].map(m => m[1]))];
  console.log(paths.slice(0, 60).join('\n'));
}

// 4 github 可达性
r = await raw('https://api.github.com/repos/qiye45/wechatDownload');
console.log('\n== gh api', r.status, r.text?.slice(0, 300));
