const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.49 NetType/WIFI Language/zh_CN';
const u = 'https://mp.weixin.qq.com/mp/appmsgalbum?action=getalbum&__biz=MzI0MTUwOTgyOQ==&album_id=1630480921197887488&count=3&f=json';
const t = await (await fetch(u, { headers: { 'User-Agent': UA } })).text();
const o = JSON.parse(t);
const g = o.getalbum_resp;
console.log('keys:', Object.keys(g));
console.log('article_count:', g.article_count, 'base_info:', JSON.stringify(g.base_info || {}).slice(0, 200));
console.log('\n首条完整:');
console.log(JSON.stringify(g.article_list[0], null, 1));
