const H = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36' };
const u = 'https://o7nsrridj4.feishu.cn/docx/TneadlCdHoBz07xasMuc4Sbonah';
const r = await fetch(u, { headers: H, signal: AbortSignal.timeout(30000) });
const t = await r.text();
console.log('status', r.status, 'len', t.length);
const hits = {
  mp: [...new Set([...t.matchAll(/mp\.weixin\.qq\.com[^"'<>\s\\]*/g)].map(m => m[0]))],
  gh: [...new Set([...t.matchAll(/gh_[A-Za-z0-9]{8,}/g)].map(m => m[0]))],
  kw: [...t.matchAll(/裴同学|流量蜂|公众号/g)].length,
};
console.log('mp links', hits.mp.slice(0, 8));
console.log('gh ids', hits.gh.slice(0, 8));
console.log('关键词命中', hits.kw);
const i = t.indexOf('公众号');
if (i > 0) console.log('上下文:', t.slice(Math.max(0, i - 200), i + 300).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' '));
