const EP = 'https://changfengbox.top/api/mcp';
async function rpc(method, params, id = 1) {
  const r = await fetch(EP, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Accept: 'application/json, text/event-stream' },
    body: JSON.stringify({ jsonrpc: '2.0', method, id, params }),
    signal: AbortSignal.timeout(30000),
  });
  const t = await r.text();
  return { status: r.status, ct: r.headers.get('content-type'), t };
}
let r = await rpc('initialize', { protocolVersion: '2024-11-05', capabilities: {}, clientInfo: { name: 'probe', version: '1.0' } });
console.log('initialize', r.status, r.ct, r.t.slice(0, 400));
r = await rpc('tools/list', {}, 2);
console.log('\ntools/list', r.status, r.t.slice(0, 1500));
