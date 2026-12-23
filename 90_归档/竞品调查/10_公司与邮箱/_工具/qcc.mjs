// qcc.mjs — 用本机 qcc cookie 取公开页面（登录态），落盘 HTML 并打印标题
// 用法: node qcc.mjs "<url>" <outfile>
import fs from 'fs';

const COOKIE_FILE = 'C:/Users/xyh/.rn-ops/cookies/qcc.txt';
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';

function cookieHeader() {
  const lines = fs.readFileSync(COOKIE_FILE, 'utf8').split(/\r?\n/);
  const pairs = [];
  for (const ln of lines) {
    if (!ln || ln.startsWith('#')) continue;
    const p = ln.split('\t');
    if (p.length < 7) continue;
    const [, , , , expires, name, value] = p;
    if (Number(expires) > 0 && Number(expires) * 1000 < Date.now()) continue;
    pairs.push(`${name}=${value}`);
  }
  return pairs.join('; ');
}

const url = process.argv[2];
const out = process.argv[3];
if (!url || !out) { console.error('usage: node qcc.mjs <url> <outfile>'); process.exit(2); }

const res = await fetch(url, {
  headers: {
    'User-Agent': UA,
    'Cookie': cookieHeader(),
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9',
    'Referer': 'https://www.qcc.com/',
    'Upgrade-Insecure-Requests': '1',
  },
  redirect: 'follow',
});
const buf = Buffer.from(await res.arrayBuffer());
fs.writeFileSync(out, buf);
const html = buf.toString('utf8');
const title = (html.match(/<title>([^<]*)<\/title>/) || [, ''])[1];
console.log(JSON.stringify({ status: res.status, finalUrl: res.url, bytes: buf.length, title }, null, 0));
