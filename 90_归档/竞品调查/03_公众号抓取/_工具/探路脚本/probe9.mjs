const H = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0' };
async function g(u) { try { const r = await fetch(u, { headers: H, signal: AbortSignal.timeout(20000) }); return { s: r.status, t: await r.text() }; } catch (e) { return { s: 0, t: '', e: e.message }; } }

// 1 取阅 开放接口说明
for (const p of ['/_v2/assets/OpenApiPage-DE9Z-Pjp.js', '/_v2/assets/HistoryFetchPage-61CojsKR.js']) {
  const r = await g('https://feed.zoro.build' + p);
  console.log(`\n=== ${p} ${r.s} len=${r.t.length}`);
  const txt = r.t.replace(/[`"']/g, ' ');
  const apis = [...new Set([...txt.matchAll(/(\/api\/[a-z0-9/_{}.-]{2,50})/gi)].map(m => m[1]))];
  console.log('apis:', apis.slice(0, 40).join(', '));
  const cn = [...new Set([...txt.matchAll(/[\u4e00-\u9fa5]{4,30}/g)].map(m => m[0]))];
  console.log('cn:', cn.slice(0, 60).join(' | '));
}

// 2 wechat2rss
for (const u of ['https://wechat2rss.xlab.app/', 'https://wechat2rss.bestblogs.dev/', 'https://wechat2rss.xlab.app/feed']) {
  const r = await g(u);
  console.log(`\n=== ${u} ${r.s} len=${r.t.length} ${r.e || ''}`);
  console.log(r.t.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').slice(0, 400));
}
