import fs from 'node:fs';
import path from 'node:path';
const dir = 'D:\\RedNoteOps\\90_归档\\竞品调查\\03_公众号抓取\\_工具\\wechatDownload-4.7';
function walk(d, depth = 0, out = []) {
  for (const e of fs.readdirSync(d, { withFileTypes: true })) {
    const p = path.join(d, e.name);
    const rel = path.relative(dir, p);
    if (e.isDirectory()) { out.push(`${rel}/`); if (depth < 2) walk(p, depth + 1, out); }
    else out.push(`${rel}\t${(fs.statSync(p).size / 1048576).toFixed(2)}MB`);
  }
  return out;
}
console.log(walk(dir).filter(x => !x.endsWith('.zip')).join('\n'));
console.log('\n--- 找 asar / 资源 ---');
const hits = [];
(function s(d) { for (const e of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, e.name); if (e.isDirectory()) s(p); else if (/\.(asar|json|js|html)$/i.test(e.name)) hits.push(path.relative(dir, p)); } })(dir);
console.log(hits.slice(0, 40).join('\n') || '(单文件 exe，无外部 asar)');
