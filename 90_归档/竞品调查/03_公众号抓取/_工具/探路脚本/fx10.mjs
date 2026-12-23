const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.49 NetType/WIFI Language/zh_CN';
const urls = [
  'https://mp.weixin.qq.com/s?__biz=MzYyNTA2MzYyOQ==&mid=2247488505&idx=1&sn=98207396ab9b7b0a01cadec944c83a2d&chksm=f13b6d05f81cac70dd6b597ea8e18e5eaa60db9a88d7cf369b4df16645388d91570279f4b7c2',
  'https://mp.weixin.qq.com/s?__biz=MzI5NTE4MDU4Ng==&mid=2248219074&idx=1&sn=93abc388ca5242ebf3949ae0d2c3435d&chksm=eebe4105e818d01bbc6b1b1beab08752e89b612ee30d92c7aa1e39a6a47808e1e74c5dec3ac9',
];
for (const u of urls) {
  const r = await fetch(u, { headers: { 'User-Agent': UA }, signal: AbortSignal.timeout(25000) });
  const t = await r.text();
  if (!t.includes('id="js_content"')) { console.log('skip (no body)', u.slice(0, 50)); continue; }
  const albums = [...new Set([...t.matchAll(/appmsgalbum[^"'\s\\]*/g)].map(m => m[0]))].slice(0, 4);
  console.log('\n== 文章', (t.match(/<title>([^<]*)<\/title>/) || [])[1]?.slice(0, 40), 'len', t.length);
  console.log(' nickname 变量:', (t.match(/var\s+nick_?name\s*=\s*(?:htmlDecode\()?"?([^"";)]*)/) || [])[1] || '(无)');
  console.log(' og:title:', (t.match(/property="og:title"\s+content="([^"]*)"/) || [])[1] || '(无)');
  console.log(' 合集链接:', albums.length ? albums : '(本篇不在合集)');
  const m = t.match(/__biz=([A-Za-z0-9+=%]+)[^"']*?album_id=(\d+)/);
  if (m) {
    const api = `https://mp.weixin.qq.com/mp/appmsgalbum?action=getalbum&__biz=${m[1]}&album_id=${m[2]}&count=10&f=json`;
    const r2 = await fetch(api, { headers: { 'User-Agent': UA }, signal: AbortSignal.timeout(20000) });
    const j = await r2.text();
    console.log(' 合集接口 ->', r2.status, j.slice(0, 300));
    try { const o = JSON.parse(j); console.log(' 文章数', o.getalbum_resp?.article_count, '首条', o.getalbum_resp?.article_list?.[0]?.title?.slice(0, 30)); } catch {}
  }
}
