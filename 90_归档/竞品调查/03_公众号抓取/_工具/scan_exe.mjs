import fs from 'node:fs';
const dir = 'D:\\RedNoteOps\\90_归档\\竞品调查\\03_公众号抓取\\_工具\\wechatDownload-4.7';
const exe = fs.readdirSync(dir).find(f => f.endsWith('.exe'));
fs.writeFileSync('D:\\RedNoteOps\\90_归档\\竞品调查\\03_公众号抓取\\_工具\\_names.txt',
  JSON.stringify({ exe, entries: fs.readdirSync(dir), sub: fs.readdirSync(dir + '\\' + fs.readdirSync(dir).find(f => { try { return fs.statSync(dir + '\\' + f).isDirectory(); } catch { return false; } })).slice(0, 20) }, null, 1), 'utf8');

const buf = fs.readFileSync(dir + '\\' + exe);
const s = buf.toString('utf8');
console.log('exe', exe, 'bytes', buf.length);

// 1) MCP 相关
for (const k of ['4545', 'tools/list', 'initialize', 'jsonrpc', 'mcp', 'MCP']) {
  const n = (s.match(new RegExp(k, 'gi')) || []).length;
  console.log(`  ${k}: ${n}`);
}
// 2) 4545 上下文
let idx = -1, shown = 0;
while ((idx = s.indexOf('4545', idx + 1)) > 0 && shown < 3) {
  console.log('\n[4545 ctx]', s.slice(Math.max(0, idx - 160), idx + 160).replace(/[^\x20-\x7e\u4e00-\u9fa5]/g, '·'));
  shown++;
}
// 3) 中文串频率
const cjk = s.match(/[\u4e00-\u9fa5][\u4e00-\u9fa5A-Za-z0-9（）()、：:·\- ]{1,18}/g) || [];
const freq = new Map();
for (const c of cjk) freq.set(c.trim(), (freq.get(c.trim()) || 0) + 1);
const top = [...freq.entries()].filter(([k]) => k.length >= 2).sort((a, b) => b[1] - a[1]).slice(0, 120);
fs.writeFileSync('D:\\RedNoteOps\\90_归档\\竞品调查\\03_公众号抓取\\_工具\\_labels.txt', top.map(([k, v]) => `${v}\t${k}`).join('\n'), 'utf8');
console.log('\n中文串 top20:', top.slice(0, 20).map(([k, v]) => k).join(' | '));
