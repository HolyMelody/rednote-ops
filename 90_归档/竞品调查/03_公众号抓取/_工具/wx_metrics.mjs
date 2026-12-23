// 从微信内置浏览器 localStorage(leveldb) 提取每篇的 read/like/在看/评论
import fs from 'node:fs';
import path from 'node:path';

const dirs = [
  'C:\\Users\\xyh\\AppData\\Roaming\\Tencent\\xwechat\\radium\\web\\profiles\\multitab_690315e841218c914148262baf637ad9\\Local Storage\\leveldb',
];
const files = [];
for (const d of dirs) if (fs.existsSync(d)) for (const e of fs.readdirSync(d, { withFileTypes: true })) {
  if (e.isFile()) files.push(path.join(d, e.name));
  else if (e.isDirectory()) for (const f of fs.readdirSync(path.join(d, e.name))) files.push(path.join(d, e.name, f));
}

const found = new Map();
const RE = /"([A-Za-z0-9+/=]+)_([0-9a-f]{20,40})_(\d{6,})_(\d+)":\{"val":\{([^}]*)\}/g;

for (const f of files) {
  let s; try { s = fs.readFileSync(f).toString('utf8'); } catch { continue; }
  let m;
  while ((m = RE.exec(s))) {
    const [, biz, sn, mid, idx, body] = m;
    const kv = {};
    for (const p of body.split(',')) { const [k, v] = p.split(':').map(x => x && x.trim().replace(/^"|"$/g, '')); if (k) kv[k] = v; }
    const key = `${biz}_${sn}_${mid}_${idx}`;
    const prev = found.get(key) || { biz, sn, mid, idx };
    for (const [k, v] of Object.entries(kv)) if (v !== undefined && v !== '') prev[k] = v;
    prev.file = path.basename(f);
    found.set(key, prev);
  }
}

const out = [...found.entries()].map(([k, v]) => ({ key: k, ...v }));
console.log(`条目 ${out.length}`);
for (const v of out) {
  const url = `https://mp.weixin.qq.com/s?__biz=${encodeURIComponent(v.biz)}&mid=${v.mid}&idx=${v.idx}&sn=${v.sn}`;
  console.log(`${v.key}\n  read=${v.read_num ?? '-'} like=${v.like_count ?? '-'} old_like=${v.old_like_count ?? '-'} comment=${v.comment_count ?? '-'}\n  ${url}`);
}
fs.writeFileSync('D:\\RedNoteOps\\90_归档\\竞品调查\\03_公众号抓取\\_工具\\_wx_metrics.json', JSON.stringify(out, null, 2), 'utf8');
