// 在页面里定位合集痕迹：album 相关片段 + 合集字样上下文
const url = process.argv[2];
const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.49 NetType/WIFI Language/zh_CN';
const r = await fetch(url, { headers: { 'User-Agent': UA }, redirect: 'follow', signal: AbortSignal.timeout(30000) });
const html = await r.text();

const ctx = (kw, n = 6, pad = 90) => {
  const out = []; let i = -1;
  while ((i = html.indexOf(kw, i + 1)) !== -1 && out.length < n) {
    out.push(html.slice(Math.max(0, i - pad), i + pad).replace(/\s+/g, ' '));
  }
  return out;
};
console.log('=== album_id 上下文 ===');
ctx('album_id', 6).forEach((s, i) => console.log(`[${i}] ${s}`));
console.log('\n=== appmsgalbum 上下文 ===');
ctx('appmsgalbum', 4).forEach((s, i) => console.log(`[${i}] ${s}`));
console.log('\n=== mp-common-album ===');
console.log(html.includes('mp-common-album') ? '有' : '无');
console.log('\n=== 合集 上下文 ===');
ctx('合集', 5).forEach((s, i) => console.log(`[${i}] ${s}`));
console.log('\n=== js_album / albumInfo ===');
ctx('albumInfo', 3).forEach((s, i) => console.log(`[${i}] ${s}`));
