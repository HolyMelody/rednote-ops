// 从微信内置浏览器(radium/Chromium)缓存里捞公众号历史消息数据
import fs from 'node:fs';
import path from 'node:path';

const root = 'C:\\Users\\xyh\\AppData\\Roaming\\Tencent\\xwechat\\radium\\web\\profiles';
const out = [];
const files = [];
(function walk(d) {
  for (const e of fs.readdirSync(d, { withFileTypes: true })) {
    const p = path.join(d, e.name);
    if (e.isDirectory()) walk(p);
    else { try { const s = fs.statSync(p); if (s.size > 2000) files.push([p, s.size]); } catch {} }
  }
})(root);

const URL_RE = /https:\/\/mp\.weixin\.qq\.com\/s\?[^"'\\\s<>]{20,400}/g;
const SHORT_RE = /https:\/\/mp\.weixin\.qq\.com\/s\/[A-Za-z0-9_-]{10,30}/g;

for (const [p, size] of files) {
  let buf; try { buf = fs.readFileSync(p); } catch { continue; }
  const txt = buf.toString('latin1');
  const hits = { file: p, size, urls: new Set(), shorts: new Set(), readNum: txt.includes('read_num'), profileExt: txt.includes('profile_ext'), nick: txt.includes('\u88f4\u540c\u5b66') };
  for (const m of txt.match(URL_RE) || []) hits.urls.add(m);
  for (const m of txt.match(SHORT_RE) || []) hits.shorts.add(m);
  if (hits.urls.size || hits.shorts.size && hits.profileExt) out.push(hits);
}

console.log(`扫描 ${files.length} 个缓存文件`);
for (const h of out) {
  console.log(`\n## ${h.file}  ${(h.size / 1024).toFixed(0)}KB profile_ext=${h.profileExt} read_num=${h.readNum}`);
  [...h.urls].slice(0, 10).forEach(u => console.log('  U ' + u.slice(0, 220)));
  [...h.shorts].slice(0, 10).forEach(u => console.log('  S ' + u));
}
const allUrls = [...new Set(out.flatMap(h => [...h.urls])), ...new Set(out.flatMap(h => [...h.shorts]))];
console.log(`\n合计去重链接 ${allUrls.length}`);
fs.writeFileSync('D:\\RedNoteOps\\90_归档\\竞品调查\\03_公众号抓取\\_工具\\_wx_cache_urls.txt', allUrls.join('\n'), 'utf8');
