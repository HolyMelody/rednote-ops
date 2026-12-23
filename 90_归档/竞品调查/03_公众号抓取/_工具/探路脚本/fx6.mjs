const H = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/158.0' };
for (const u of ['https://liuliangfeng.com/', 'https://caiji.liuliangfeng.com/', 'https://data.liuliangfeng.com/', 'https://ai.liuliangfeng.com/']) {
  try {
    const r = await fetch(u, { headers: H, signal: AbortSignal.timeout(20000) });
    const t = await r.text();
    const mp = [...new Set([...t.matchAll(/https?:\/\/mp\.weixin\.qq\.com[^"'<>\s]*/g)].map(m => m[0]))];
    const gh = [...new Set([...t.matchAll(/gh_[a-f0-9]{8,}/g)].map(m => m[0]))];
    const qr = [...new Set([...t.matchAll(/weixin\.qq\.com\/r\/[^"'\s]+/g)].map(m => m[0]))];
    const imgs = [...new Set([...t.matchAll(/src="([^"]*(?:qr|code|gzh|wechat|wx)[^"]*)"/gi)].map(m => m[1]))];
    console.log(`\n${u} ${r.status} len=${t.length}`);
    console.log('  mp links:', mp.slice(0, 5));
    console.log('  gh_:', gh.slice(0, 5), ' qr:', qr.slice(0, 5));
    console.log('  qr imgs:', imgs.slice(0, 6));
  } catch (e) { console.log(u, 'ERR', e.message); }
}
