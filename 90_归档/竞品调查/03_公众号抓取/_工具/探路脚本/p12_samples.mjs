// p12_samples.mjs — 取 3 条样本的标题/公众号名/原始片段；补测 newrank、微小宝门控
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
async function g(u, ref) {
  try {
    const r = await fetch(u, { headers: { 'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9', Referer: ref || '' }, signal: AbortSignal.timeout(15000) });
    const t = await r.text();
    return { status: r.status, len: t.length, t, err: '' };
  } catch (e) { return { status: 0, len: 0, t: '', err: e.message }; }
}

const samples = [
  ['AI合规', 'https://mp.weixin.qq.com/s?__biz=MzYyNTA2MzYyOQ==&mid=2247488505&idx=1&sn=98207396ab9b7b0a01cadec944c83a2d&chksm=f13b6d05f81cac70dd6b597ea8e18e5eaa60db9a88d7cf369b4df16645388d91570279f4b7c2'],
  ['屠龙手段公众号', 'https://mp.weixin.qq.com/s?__biz=MzkzNTc1MDQyOA==&mid=2247500370&idx=1&sn=ed2de34d1c3c42633d803bc4e0c090ae&chksm=c3ad3e63a4fc0f98565701e7cea7cf43c2525f9346015e4289f3673b7f6552fbe1027004947b'],
  ['广州海珠发布', 'https://mp.weixin.qq.com/s?__biz=MzI5NTE4MDU4Ng==&mid=2248219074&idx=1&sn=93abc388ca5242ebf3949ae0d2c3435d&chksm=eebe4105e818d01bbc6b1b1beab08752e89b612ee30d92c7aa1e39a6a47808e1e74c5dec3ac9'],
];
for (const [acc, u] of samples) {
  const r = await g(u);
  const title = r.t.match(/js_title_inner">([^<]*)<\/span>/)?.[1] || r.t.match(/var msg_title = '([^']*)'/ )?.[1];
  const nick = r.t.match(/data-nickname=\\?"([^"\\]*)\\?"/)?.[1] || r.t.match(/"nickname":"([^"]*)"/)?.[1];
  const readLine = r.t.match(/var read_num = [^\n]*/)?.[0];
  const likeLine = r.t.match(/var like_num = [^\n]*/)?.[0];
  console.log(`\n### ${acc}\nstatus=${r.status} len=${r.len}\ntitle=${title}\nnick=${nick}\n${readLine}\n${likeLine}`);
}

for (const u of ['https://www.newrank.cn/', 'https://www.wxb.com/', 'https://dujia.newrank.cn/']) {
  const r = await g(u);
  const plain = r.t.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
  console.log(`\n=== ${u} status=${r.status} len=${r.len} err=${r.err}\n${plain.slice(0, 200)}`);
}
