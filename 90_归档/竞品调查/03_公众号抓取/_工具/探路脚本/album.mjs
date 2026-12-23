const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.49 NetType/WIFI Language/zh_CN';
const u = 'https://mp.weixin.qq.com/s?__biz=MzI5NTE4MDU4Ng==&mid=2248219074&idx=1&sn=93abc388ca5242ebf3949ae0d2c3435d&chksm=eebe4105e818d01bbc6b1b1beab08752e89b612ee30d92c7aa1e39a6a47808e1e74c5dec3ac9';
const t = await (await fetch(u, { headers: { 'User-Agent': UA } })).text();
const ids = [...new Set([...t.matchAll(/album_id[^0-9]{0,12}(\d{6,})/g)].map(m => m[1]))];
const bizs = [...new Set([...t.matchAll(/"__biz"\s*:\s*"([^"]+)"/g)].map(m => m[1]))];
console.log('album_id:', ids.slice(0, 5), 'biz:', bizs.slice(0, 3));
for (const id of ids.slice(0, 2)) {
  const biz = bizs[0] || 'MzI5NTE4MDU4Ng==';
  const api = `https://mp.weixin.qq.com/mp/appmsgalbum?action=getalbum&__biz=${encodeURIComponent(biz)}&album_id=${id}&count=10&f=json`;
  const r = await fetch(api, { headers: { 'User-Agent': UA }, signal: AbortSignal.timeout(20000) });
  const j = await r.text();
  console.log(`\nalbum ${id} -> ${r.status} ${j.slice(0, 400)}`);
  try {
    const o = JSON.parse(j);
    const g = o.getalbum_resp || {};
    console.log('  article_count=', g.article_count, ' got=', g.article_list?.length, ' first=', g.article_list?.[0]);
  } catch (e) { console.log('  parse fail'); }
}
