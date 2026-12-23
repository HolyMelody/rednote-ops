const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
const u = 'https://mp.weixin.qq.com/s?__biz=MzkzNTc1MDQyOA==&mid=2247500370&idx=1&sn=ed2de34d1c3c42633d803bc4e0c090ae&chksm=c3ad3e63a4fc0f98565701e7cea7cf43c2525f9346015e4289f3673b7f6552fbe1027004947b';
const r = await fetch(u, { headers: { 'User-Agent': UA }, signal: AbortSignal.timeout(15000) });
const t = await r.text();
console.log('status', r.status, 'len', t.length);
for (const re of [/msg_title[^\n]{0,80}/, /activity-name[\s\S]{0,160}/, /data-nickname[^\s>]{0,60}/, /"nickname":"[^"]*"/, /var nickname[^\n]{0,60}/, /var read_num[^\n]*/, /var like_num[^\n]*/]) {
  const m = t.match(re);
  console.log(re.source, '=>', m ? m[0].replace(/\s+/g,' ').slice(0,160) : 'NONE');
}
// 是否环境异常/过期提示
for (const kw of ['环境异常', '已被删除', '参数错误', '该内容', 'warning', 'verify']) {
  if (t.includes(kw)) console.log('KW:', kw);
}
