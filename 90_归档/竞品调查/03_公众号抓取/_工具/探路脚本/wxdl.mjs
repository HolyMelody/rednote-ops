const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36';
for (const u of ['https://pc.weixin.qq.com/', 'https://weixin.qq.com/', 'https://dldir1.qq.com/weixin/Windows/WeChatSetup.exe']) {
  try {
    const r = await fetch(u, { headers: { 'User-Agent': UA }, method: 'GET', redirect: 'follow', signal: AbortSignal.timeout(20000) });
    const buf = new Uint8Array(await r.arrayBuffer());
    console.log(`${u} -> ${r.status} ${r.headers.get('content-type')} ${(buf.length / 1048576).toFixed(2)}MB ${r.url.slice(0, 60)}`);
    if ((r.headers.get('content-type') || '').includes('html')) {
      const t = new TextDecoder().decode(buf.slice(0, 60000));
      const v = [...new Set([...t.matchAll(/(\d+\.\d+\.\d+[\.\d]*)/g)].map(m => m[1]))].slice(0, 5);
      console.log('   版本号线索:', v.join(' '));
      const dl = [...new Set([...t.matchAll(/https?:\/\/[^"'<>\s]+\.(?:exe|dmg)/g)].map(m => m[0]))].slice(0, 5);
      console.log('   下载链接:', dl.join(' '));
    }
  } catch (e) { console.log(u, 'ERR', e.message); }
}
