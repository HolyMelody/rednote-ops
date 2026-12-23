// 本地 MCP 探测：initialize -> tools/list
const BASE = 'http://127.0.0.1:4545/mcp';
let sid = null;

async function rpc(body) {
  const r = await fetch(BASE, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Accept: 'application/json, text/event-stream',
      ...(sid ? { 'Mcp-Session-Id': sid } : {}),
    },
    body: JSON.stringify(body),
    signal: AbortSignal.timeout(15000),
  });
  const s = r.headers.get('mcp-session-id'); if (s) sid = s;
  const ct = r.headers.get('content-type') || '';
  const txt = await r.text();
  let json = null;
  if (ct.includes('text/event-stream')) {
    const dataLines = txt.split('\n').filter(l => l.startsWith('data:'));
    for (const l of dataLines) { try { const o = JSON.parse(l.slice(5).trim()); if (o.id === body.id) json = o; } catch {} }
    if (!json && dataLines.length) { try { json = JSON.parse(dataLines[0].slice(5).trim()); } catch {} }
  } else { try { json = JSON.parse(txt); } catch {} }
  return { status: r.status, ct, sid, raw: txt.slice(0, 400), json };
}

const init = await rpc({ jsonrpc: '2.0', id: 1, method: 'initialize', params: { protocolVersion: '2024-11-05', capabilities: {}, clientInfo: { name: 'doubao-probe', version: '1.0' } } });
console.log('=== initialize ===');
console.log('status', init.status, 'ct', init.ct, 'sid', init.sid);
console.log(JSON.stringify(init.json?.result ?? init.raw, null, 2).slice(0, 1200));

await rpc({ jsonrpc: '2.0', method: 'notifications/initialized' }).catch(() => {});

const tl = await rpc({ jsonrpc: '2.0', id: 2, method: 'tools/list' });
console.log('\n=== tools/list ===');
console.log('status', tl.status);
const tools = tl.json?.result?.tools;
if (tools) {
  console.log(`共 ${tools.length} 个工具`);
  for (const t of tools) {
    console.log(`\n- ${t.name}`);
    console.log(`  desc: ${(t.description || '').replace(/\n/g, ' ').slice(0, 200)}`);
    const props = t.inputSchema?.properties || {};
    const req = t.inputSchema?.required || [];
    const fields = Object.entries(props).map(([k, v]) => `${k}:${v.type || (v.anyOf ? 'anyOf' : '?')}${req.includes(k) ? '*' : ''}${v.description ? '(' + String(v.description).replace(/\n/g, ' ').slice(0, 60) + ')' : ''}`);
    console.log(`  params: ${fields.join(', ') || '无'}`);
  }
} else {
  console.log(JSON.stringify(tl.json ?? tl.raw, null, 2).slice(0, 800));
}
