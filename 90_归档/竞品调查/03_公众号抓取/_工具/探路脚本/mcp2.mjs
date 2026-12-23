const EP = 'https://changfengbox.top/api/mcp';
async function rpc(method, params, id = 1) {
  const r = await fetch(EP, {
    method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json, text/event-stream' },
    body: JSON.stringify({ jsonrpc: '2.0', method, id, params }), signal: AbortSignal.timeout(90000),
  });
  return { status: r.status, t: await r.text() };
}
const u = 'http://mp.weixin.qq.com/s?__biz=MjM5ODYwMjI2MA==&mid=2649812289&idx=1&sn=b452590bfc0dc45dcd47720af5193cb9&chksm=bfca9201ec136a8a23754caf5f384c56cd720f9eb57434f3fa9d114e5a8a08ed3b90b86159d4&scene=126&sessionid=0';
const r = await rpc('tools/call', { name: 'wechat', arguments: { url: u, config: { HTML: true, MD: true } } }, 3);
console.log('status', r.status);
console.log(r.t.slice(0, 2500));
