// p9_album_agg.mjs — 合集接口形状测试；聚合站 DNS/连通性；样本文章里的 album 链接
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { execSync } from 'node:child_process';
const here = dirname(fileURLToPath(import.meta.url));
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
async function g(u, ref) {
  try {
    const r = await fetch(u, { headers: { 'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9', Referer: ref || '' }, signal: AbortSignal.timeout(15000) });
    const t = await r.text();
    return { status: r.status, len: t.length, t, err: '' };
  } catch (e) { return { status: 0, len: 0, t: '', err: e.message }; }
}

// 1. 样本文章里是否含合集/专辑入口
const art = await g('https://mp.weixin.qq.com/s?__biz=MzYyNTA2MzYyOQ==&mid=2247488505&idx=1&sn=98207396ab9b7b0a01cadec944c83a2d');
const albumHits = [...new Set([...art.t.matchAll(/appmsgalbum[^"'\s]*/g)].map(m => m[0]))].slice(0, 10);
const albumIds = [...new Set([...art.t.matchAll(/album_id=(\d+)/g)].map(m => m[1]))];
console.log('=== 样本文章 album 引用 ===', albumHits, 'album_ids=', albumIds);

// 2. 合集公开接口形状（已知 biz + 伪造 album_id；无目标号 biz，无法枚举目标）
const biz = 'MzYyNTA2MzYyOQ==';
for (const aid of ['0', '1', '1234567890']) {
  const u = `https://mp.weixin.qq.com/mp/appmsgalbum?action=getalbum&__biz=${biz}&album_id=${aid}&count=20&f=json`;
  const r = await g(u, 'https://mp.weixin.qq.com/');
  console.log(`\n=== album_id=${aid} status=${r.status} len=${r.len} err=${r.err}`);
  console.log('body:', r.t.slice(0, 300).replace(/\s+/g, ' '));
}

// 3. DNS / 连通性
for (const host of ['chuansong.me', 'www.ershicimi.com', 'mptext.top', 'rsshub.app', 'feed.zoro.build', 'wechat2rss.xlab.app']) {
  let dns = '';
  try { dns = execSync(`nslookup ${host}`, { encoding: 'utf8', timeout: 10000 }).split('\n').filter(l => /Address|地址/.test(l)).join(' | '); }
  catch (e) { dns = 'DNS FAIL: ' + e.message.split('\n')[0]; }
  const r = await g('https://' + host + '/');
  console.log(`\n[${host}] http=${r.status} len=${r.len} err=${r.err}\n  dns: ${dns}`);
}

// 4. ershicimi landing：找 API 与门控文案
const es = await g('https://www.ershicimi.com/');
console.log('\n=== ershicimi landing 关键词 ===');
for (const kw of ['登录', '注册', '会员', 'API', '找号', '免费', '付费']) {
  const i = es.t.indexOf(kw);
  console.log(`  ${kw}: ${i >= 0 ? es.t.slice(Math.max(0,i-40), i+60).replace(/\s+/g,' ') : '未出现'}`);
}
const apis = [...new Set([...es.t.matchAll(/(https?:\/\/[a-z0-9.-]+\/[a-z0-9_/-]*(?:api|account|search|article)[a-z0-9_/-]*)/gi)].map(m => m[1]))];
console.log('  api hosts:', apis.slice(0, 15).join(', '));
