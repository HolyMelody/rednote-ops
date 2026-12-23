// p1_fetch.mjs — 只读 fetch 探测：zoro / wechat2rss / RSSHub / 聚合站 / 通用搜索（非浏览器）
// 直连，不走代理。每条记录：URL、状态码、body 长度、前 200 字纯文本摘录。
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
const OUT = [];

async function g(u, extra = {}) {
  const rec = { u, status: 0, len: 0, snippet: '', err: '' };
  try {
    const r = await fetch(u, {
      headers: { 'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9', ...extra },
      redirect: 'follow',
      signal: AbortSignal.timeout(20000),
    });
    const t = await r.text();
    rec.status = r.status;
    rec.len = t.length;
    rec.snippet = t.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<style[\s\S]*?<\/style>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 300);
    rec._raw = t;
  } catch (e) {
    rec.err = e.message;
  }
  OUT.push(rec);
  return rec;
}

const log = (r) => {
  console.log(`\n### ${r.u}\nstatus=${r.status} len=${r.len} err=${r.err}`);
  console.log('snippet:', r.snippet.slice(0, 280));
};

// ---------- 通道3 feed.zoro.build（取阅） ----------
console.log('========== 通道3 feed.zoro.build ==========');
for (const u of [
  'https://feed.zoro.build/',
  'https://feed.zoro.build/history',
  'https://feed.zoro.build/wechat',
]) log(await g(u));

// 抓取首页 JS，找 api 路径与“登录/付费/额度”关键词
const home = OUT.find(r => r.u === 'https://feed.zoro.build/');
if (home && home._raw) {
  const js = [...new Set([...home._raw.matchAll(/\/_v2\/assets\/[A-Za-z0-9.-]+\.js/g)].map(m => m[0]))];
  console.log('\nhome JS bundles:', js.join(', '));
  for (const j of js.slice(0, 12)) {
    const r = await g('https://feed.zoro.build' + j);
    if (r._raw) {
      const apis = [...new Set([...r._raw.matchAll(/(\/api\/[a-z0-9/_{}.-]{2,50})/gi)].map(m => m[1]))];
      const kw = [...new Set([...r._raw.matchAll(/[\u4e00-\u9fa5]{3,20}/g)].map(m => m[0]))];
      const guard = kw.filter(w => /登录|注册|付费|会员|额度|订阅|微信扫码|鉴权|token|到期|价格|套餐|免费/.test(w));
      console.log(`\n-- ${j} status=${r.status} len=${r.len}`);
      console.log('apis:', apis.slice(0, 30).join(', '));
      console.log('guard words:', guard.slice(0, 25).join(' | '));
    }
  }
}

// ---------- 通道4 wechat2rss / RSSHub ----------
console.log('\n========== 通道4 wechat2rss / RSSHub ==========');
for (const u of [
  'https://wechat2rss.xlab.app/',
  'https://wechat2rss.xlab.app/feed/',
  'https://wechat2rss.bestblogs.dev/',
  'https://rsshub.app/',
  'https://rsshub.app/wechat',
  'https://docs.rsshub.app/routes/new-media',
]) log(await g(u));

// ---------- 通道6 聚合站 ----------
console.log('\n========== 通道6 聚合站 ==========');
for (const u of [
  'https://chuansong.me/',
  'https://ershicimi.com/',
  'https://mptext.top/',
  'https://weixin.sogou.com/',
]) log(await g(u, { Referer: 'https://www.baidu.com/' }));

// ---------- 通道2 通用搜索（fetch 直连，先记录是否被拦） ----------
console.log('\n========== 通道2 搜索引擎 fetch 直连 ==========');
const queries = [
  ['bing', 'https://www.bing.com/search?q='],
  ['bing-cn', 'https://cn.bing.com/search?q='],
  ['so360', 'https://www.so.com/s?q='],
  ['toutiao', 'https://so.toutiao.com/search?keyword='],
  ['baidu', 'https://www.baidu.com/s?wd='],
];
const qs = [
  'site:mp.weixin.qq.com 裴同学玩AI',
  '"裴同学玩AI"',
  '裴同学玩AI 公众号',
  '流量蜂 公众号',
];
for (const [name, base] of queries) {
  for (const q of qs) {
    const r = await g(base + encodeURIComponent(q), { Referer: base });
    const hit = /裴同学|流量蜂|mp\.weixin\.qq\.com/.test(r._raw || '');
    console.log(`\n-- [${name}] q=${q}\nstatus=${r.status} len=${r.len} bodyContainsTarget=${hit} err=${r.err}`);
    console.log('snippet:', r.snippet.slice(0, 220));
  }
}

// 落盘原始摘录供报告引用
import { writeFileSync } from 'node:fs';
const dump = OUT.map(r => ({ u: r.u, status: r.status, len: r.len, err: r.err, snippet: r.snippet }));
writeFileSync(new URL('./p1_fetch_result.json', import.meta.url), JSON.stringify(dump, null, 2), 'utf8');
console.log('\nDONE. result -> p1_fetch_result.json');
