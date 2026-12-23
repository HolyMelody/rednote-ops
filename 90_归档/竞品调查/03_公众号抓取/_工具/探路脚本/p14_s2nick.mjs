const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
const u = 'https://mp.weixin.qq.com/s?__biz=MzkzNTc1MDQyOA==&mid=2247500370&idx=1&sn=ed2de34d1c3c42633d803bc4e0c090ae&chksm=c3ad3e63a4fc0f98565701e7cea7cf43c2525f9346015e4289f3673b7f6552fbe1027004947b';
const t = await (await fetch(u, { headers: { 'User-Agent': UA }, signal: AbortSignal.timeout(15000) })).text();
for (const re of [/js_name[^>]*>([^<]*)</, /profile_nickname[^,]{0,40}/, /"user_name":"[^"]*"/, /d-nick="[^"]*"/, /rich_media_meta_nickname[^>]*>[^<]*/, /ogo_circle[^>]*>[^<]*/]) {
  const m = t.match(re);
  console.log(re.source, '=>', m ? m[0].slice(0,120) : 'NONE');
}
const i = t.indexOf('已被删除');
console.log('删除 ctx:', t.slice(Math.max(0,i-80), i+80).replace(/\s+/g,' '));
