import fs from 'node:fs';
const p = 'C:\\Users\\xyh\\AppData\\Roaming\\Tencent\\xwechat\\radium\\web\\profiles\\multitab_690315e841218c914148262baf637ad9\\Local Storage\\leveldb\\000732.log';
const buf = fs.readFileSync(p);
console.log('size', buf.length);
for (const enc of ['utf8', 'utf16le', 'latin1']) {
  const s = buf.toString(enc);
  const idxs = [];
  let i = -1;
  while ((i = s.indexOf('read_num', i + 1)) !== -1 && idxs.length < 6) idxs.push(i);
  console.log(`\n===== ${enc} 命中 ${idxs.length} 处 =====`);
  for (const k of idxs) console.log('---\n' + s.slice(Math.max(0, k - 600), k + 900).replace(/[\u0000-\u0008\u000b-\u001f]/g, '.'));
}
