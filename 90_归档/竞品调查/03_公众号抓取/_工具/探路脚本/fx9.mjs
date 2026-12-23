const urls = [
  'https://mp.weixin.qq.com/s?__biz=MzYyNTA2MzYyOQ==&mid=2247488505&idx=1&sn=98207396ab9b7b0a01cadec944c83a2d&chksm=f13b6d05f81cac70dd6b597ea8e18e5eaa60db9a88d7cf369b4df16645388d91570279f4b7c2',
  'https://mp.weixin.qq.com/s?__biz=MzkzNTc1MDQyOA==&mid=2247500370&idx=1&sn=ed2de34d1c3c42633d803bc4e0c090ae&chksm=c3ad3e63a4fc0f98565701e7cea7cf43c2525f9346015e4289f3673b7f6552fbe1027004947b',
  'https://mp.weixin.qq.com/s?__biz=MzI5NTE4MDU4Ng==&mid=2248219074&idx=1&sn=93abc388ca5242ebf3949ae0d2c3435d&chksm=eebe4105e818d01bbc6b1b1beab08752e89b612ee30d92c7aa1e39a6a47808e1e74c5dec3ac9',
];
const UAS = {
  iphone: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.49 NetType/WIFI Language/zh_CN',
  win: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36',
};
for (const u of urls) {
  for (const [k, ua] of Object.entries(UAS)) {
    try {
      const r = await fetch(u, { headers: { 'User-Agent': ua, 'Accept-Language': 'zh-CN' }, signal: AbortSignal.timeout(25000) });
      const t = await r.text();
      const ok = t.includes('id="js_content"');
      const read = (t.match(/var\s+read_num\s*=\s*"?(\d+)/) || [])[1] || '';
      const readArea = (t.match(/阅读[^<]{0,12}/g) || []).slice(0, 3).join('/');
      const like = (t.match(/var\s+like_num\s*=\s*"?(\d+)/) || [])[1] || '';
      const nick = (t.match(/var\s+nickname\s*=\s*"([^"]*)"/) || [])[1] || '';
      const ct = (t.match(/var\s+ct\s*=\s*"?(\d+)/) || [])[1] || '';
      console.log(`${k} len=${t.length} body=${ok} nick=${nick} read=${read} like=${like} ct=${ct ? new Date(+ct * 1000).toISOString().slice(0, 10) : ''} 阅读文案=${readArea}`);
    } catch (e) { console.log(k, 'ERR', e.message); }
  }
  console.log('---');
}
