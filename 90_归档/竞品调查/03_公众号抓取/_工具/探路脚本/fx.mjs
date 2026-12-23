const urls = [
  'https://mp.weixin.qq.com/s?__biz=MzAwNTgyODU3NQ==&mid=2651145592&idx=1&sn=406d18bba3d82f69bd358d9158d0b9dd',
  'https://mp.weixin.qq.com/s?__biz=MzAxOTM1MDQ1NA==&mid=2451190353&idx=1&sn=4c3691448ad33d0bc8e3dc4f92086cd7',
  'https://mp.weixin.qq.com/s?__biz=MzA5NDYyNDI0MA==&mid=2651960609&idx=1&sn=ffbac33afa76a304512a4c7283a1c85a',
];
const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.49(0x18003128) NetType/WIFI Language/zh_CN';
for (const u of urls) {
  try {
    const r = await fetch(u, { headers: { 'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9', Referer: 'https://mp.weixin.qq.com/' }, signal: AbortSignal.timeout(25000) });
    const t = await r.text();
    const has = /id="js_content"/.test(t);
    const title = (t.match(/<meta property="og:title" content="([^"]*)"/) || [])[1] || '';
    const readNum = (t.match(/var\s+read_num\s*=\s*"?(\d+)/) || [])[1] || '';
    const nick = (t.match(/var\s+nickname\s*=\s*"([^"]*)"/) || [])[1] || '';
    console.log(`\n${r.status} len=${t.length} js_content=${has} title=${title.slice(0, 30)} nick=${nick} read=${readNum}`);
    console.log(t.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<style[\s\S]*?<\/style>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').slice(0, 220));
  } catch (e) { console.log('ERR', u.slice(0, 60), e.message); }
}
