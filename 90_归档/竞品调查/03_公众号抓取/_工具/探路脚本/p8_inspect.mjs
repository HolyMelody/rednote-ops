// p8_inspect.mjs — 深挖一篇文章 HTML：阅读/点赞/在看/留言字段到底在哪、初始值是多少
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
const here = dirname(fileURLToPath(import.meta.url));
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
const url = 'https://mp.weixin.qq.com/s?__biz=MzYyNTA2MzYyOQ==&mid=2247488505&idx=1&sn=98207396ab9b7b0a01cadec944c83a2d&chksm=f13b6d05f81cac70dd6b597ea8e18e5eaa60db9a88d7cf369b4df16645388d91570279f4b7c2';
const r = await fetch(url, { headers: { 'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9' }, signal: AbortSignal.timeout(20000) });
const t = await r.text();
console.log('status', r.status, 'len', t.length);
writeFileSync(join(here, '_p8_sample_article.html'), t, 'utf8');

const keys = ['read_num', 'like_num', 'old_like_num', 'recommendNum', 'appmsgstat', 'comment_count', 'comment_id', 'js_like', 'js_read', 'js_comment', 'rich_media_title', 'profile_nickname', 'nickname'];
for (const k of keys) {
  let idx = -1, n = 0;
  while ((idx = t.indexOf(k, idx + 1)) >= 0 && n < 3) {
    console.log(`\n[${k}] …${t.slice(Math.max(0, idx - 70), idx + 130).replace(/\s+/g, ' ')}…`);
    n++;
  }
  if (n === 0) console.log(`\n[${k}] 未出现`);
}

// 标题与公众号名
const title = t.match(/var msg_title = '([^']*)'/);
const nick = t.match(/var nickname = "([^"]*)"/) || t.match(/"nickname":"([^"]*)"/);
console.log('\nmsg_title:', title?.[1]);
console.log('nickname:', nick?.[1]);
