// 通用本地 MCP 调用：node mcp_call.mjs <toolName> '<jsonArgs>'
const BASE = 'http://127.0.0.1:4545/mcp';
const [tool, argsJson] = process.argv.slice(2);
let sid = null;

async function rpc(body) {
  const r = await fetch(BASE, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Accept: 'application/json, text/event-stream', ...(sid ? { 'Mcp-Session-Id': sid } : {}) },
    body: JSON.stringify(body),
    signal: AbortSignal.timeout(300000),
  });
  const s = r.headers.get('mcp-session-id'); if (s) sid = s;
  const ct = r.headers.get('content-type') || '';
  const txt = await r.text();
  let json = null;
  if (ct.includes('text/event-stream')) {
    for (const l of txt.split('\n').filter(l => l.startsWith('data:'))) {
      try { const o = JSON.parse(l.slice(5).trim()); if (o.id === body.id) json = o; } catch {}
    }
  } else { try { json = JSON.parse(txt); } catch {} }
  return { status: r.status, json, raw: txt };
}

await rpc({ jsonrpc: '2.0', id: 1, method: 'initialize', params: { protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'doubao', version: '1.0' } } });
await rpc({ jsonrpc: '2.0', method: 'notifications/initialized' });

const args = argsJson ? JSON.parse(argsJson) : {};
const t0 = Date.now();
const res = await rpc({ jsonrpc: '2.0', id: 3, method: 'tools/call', params: { name: tool, arguments: args } });
console.log(`tool=${tool} status=${res.status} 用时${((Date.now() - t0) / 1000).toFixed(1)}s`);
const out = res.json?.result ?? res.json ?? res.raw;
if (out?.content) {
  for (const c of out.content) console.log(c.type === 'text' ? c.text : JSON.stringify(c).slice(0, 500));
  if (out.isError) console.log('[isError=true]');
} else console.log(JSON.stringify(out, null, 2).slice(0, 3000));
