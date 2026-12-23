const url = 'https://github.com/qiye45/wechatDownload/releases/download/4.7/wechatDownload4.7.zip';
const mirrors = [
  ['direct', url],
  ['gh-proxy.com', 'https://gh-proxy.com/' + url],
  ['ghfast.top', 'https://ghfast.top/' + url],
  ['ghproxy.net', 'https://ghproxy.net/' + url],
  ['hk.gh-proxy.com', 'https://hk.gh-proxy.com/' + url],
  ['proxy-7890', url],
];
for (const [name, u] of mirrors) {
  const t0 = Date.now();
  try {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 12000);
    const opts = { redirect: 'follow', signal: ctrl.signal, headers: { 'User-Agent': 'Mozilla/5.0' } };
    const r = await fetch(u, opts);
    clearTimeout(timer);
    const len = r.headers.get('content-length');
    // 只读前 64KB 判断是否真的在传
    let got = 0;
    if (r.body) {
      const reader = r.body.getReader();
      while (got < 65536) { const { done, value } = await reader.read(); if (done) break; got += value.length; }
      reader.cancel().catch(() => {});
    }
    console.log(`${name.padEnd(16)} ${r.status} ct=${r.headers.get('content-type')} total=${len} got=${got} ${Date.now() - t0}ms`);
  } catch (e) {
    console.log(`${name.padEnd(16)} ERR ${e.message} ${Date.now() - t0}ms`);
  }
}
