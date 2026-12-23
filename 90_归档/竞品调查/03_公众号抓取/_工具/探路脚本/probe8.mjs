import fs from 'node:fs';
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
const H = { 'User-Agent': UA, 'Accept': 'text/html', 'Accept-Language': 'zh-CN,zh;q=0.9' };
const KW = '裴同学玩AI';
const r = await fetch('https://www.baidu.com/s?wd=' + encodeURIComponent(`site:mp.weixin.qq.com ${KW}`), { headers: H });
const t = await r.text();
fs.writeFileSync('D:/RedNoteOps/90_归档/竞品调查/03_公众号抓取/_工具/_baidu.html', t);
console.log('status', r.status, 'len', t.length);
// 逐条结果：抓 h3 的 mu 属性与标题
const blocks = [...t.matchAll(/<div[^>]*class="result[^"]*"[\s\S]{0,4000}?<\/div>\s*<\/div>/g)].map(m => m[0]);
console.log('blocks', blocks.length);
const re = /mu="([^"]+)"[\s\S]{0,1200}?<h3[^>]*>([\s\S]*?)<\/h3>/g;
let n = 0;
for (const b of blocks) {
  const m = re.exec(b);
  if (m) {
    n++;
    console.log(`\n[${n}] ${m[2].replace(/<[^>]+>/g, '').trim()}`);
    console.log('    ', decodeURIComponent(m[1]).slice(0, 240));
  }
}
// 兜底：全局找 mu=
if (!n) {
  const mus = [...new Set([...t.matchAll(/mu="([^"]+)"/g)].map(m => decodeURIComponent(m[1])))];
  console.log('mu count', mus.length);
  mus.slice(0, 15).forEach(u => console.log(' ', u.slice(0, 220)));
  const idx = t.indexOf('裴同学');
  console.log('\n--- context ---');
  console.log(t.slice(Math.max(0, idx - 800), idx + 800).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' '));
}
