// p2_serp.mjs — 精确解析 SERP：提取 mp.weixin.qq.com 链接、完整短语命中次数、结果标题摘录
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
async function g(u, ref) {
  try {
    const r = await fetch(u, { headers: { 'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9', Referer: ref || '' }, signal: AbortSignal.timeout(20000) });
    return { status: r.status, t: await r.text() };
  } catch (e) { return { status: 0, t: '', err: e.message }; }
}

const engines = [
  ['bing', 'https://www.bing.com/search?q='],
  ['so360', 'https://www.so.com/s?q='],
  ['toutiao', 'https://so.toutiao.com/search?keyword='],
  ['baidu', 'https://www.baidu.com/s?wd='],
];
const qs = [
  'site:mp.weixin.qq.com 裴同学玩AI',
  '"裴同学玩AI"',
  '裴同学玩AI 公众号',
  '成都流量蜂文化传媒',
];

for (const [name, base] of engines) {
  for (const q of qs) {
    const { status, t, err } = await g(base + encodeURIComponent(q), base);
    const phrase = (t.match(/裴同学玩AI/g) || []).length;
    const biz = [...new Set([...t.matchAll(/https?:\/\/mp\.weixin\.qq\.com\/[^\s"'<>\\)]+/g)].map(m => m[0]))].slice(0, 10);
    const san = (t.match(/流量蜂/g) || []).length;
    console.log(`\n== [${name}] ${q}\nstatus=${status} len=${t.length} err=${err||''} phrase=${phrase} 流量蜂=${san} wxLinks=${biz.length}`);
    biz.forEach(x => console.log('   wx:', x.slice(0, 160)));
    // 摘录短语上下文
    const i = t.indexOf('裴同学玩AI');
    if (i >= 0) console.log('   ctx:', t.slice(Math.max(0, i - 80), i + 120).replace(/\s+/g, ' '));
  }
}
