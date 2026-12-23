// 本机无头截图驱动（CDP over WebSocket），每次自建标签页，避免摸到别的标签。
// 用法: node shot.js <url> <out.png> [--w=1440] [--h=1040] [--dsf=2] [--wait=<js>] [--then=<js>] [--post=1200] [--clip=x,y,w,h]
const fs = require("fs");
const args = process.argv.slice(2);
const url = args[0];
const out = args[1];
const opt = {};
for (const a of args.slice(2)) {
  const m = a.match(/^--([a-z]+)(?:=(.*))?$/);
  if (m) opt[m[1]] = m[2] === undefined ? true : m[2];
}
const W = parseInt(opt.w || "1440", 10);
const H = parseInt(opt.h || "1040", 10);
const DSF = parseInt(opt.dsf || "2", 10);
const WAIT = opt.wait || "true";
const THEN = opt.then || "";
const PORT = opt.port || "9333";
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  let tgt = null;
  for (let i = 0; i < 30; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${PORT}/json/new?about:blank`, { method: "PUT" });
      if (r.ok) { tgt = await r.json(); break; }
    } catch (e) { }
    await sleep(300);
  }
  if (!tgt) { console.error("cannot create target"); process.exit(2); }

  const ws = new WebSocket(tgt.webSocketDebuggerUrl);
  let id = 0; const pending = new Map();
  ws.onmessage = ev => { const m = JSON.parse(ev.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } };
  const send = (method, params = {}) => new Promise(res => { const mid = ++id; pending.set(mid, res); ws.send(JSON.stringify({ id: mid, method, params })); });
  await new Promise(r => { ws.onopen = r; });

  await send("Page.enable");
  await send("Runtime.enable");
  await send("Emulation.setDeviceMetricsOverride", { width: W, height: H, deviceScaleFactor: DSF, mobile: W < 600 });
  await send("Page.navigate", { url });

  const evalJs = async expr => {
    const r = await send("Runtime.evaluate", { expression: expr, returnByValue: true, awaitPromise: true });
    if (r && r.result && r.result.exceptionDetails) return undefined;
    return r && r.result && r.result.result ? r.result.result.value : undefined;
  };

  let ok = false;
  for (let i = 0; i < 100; i++) {
    await sleep(300);
    let v; try { v = await evalJs(WAIT); } catch (e) { v = false; }
    if (v) { ok = true; break; }
  }
  if (THEN) { try { await evalJs(THEN); } catch (e) { } }
  if (opt.dump) { try { console.log("DUMP " + JSON.stringify(await evalJs(opt.dump))); } catch (e) { } }
  await sleep(parseInt(opt.post || "1200", 10));

  let clip = null;
  if (opt.clip) { const p = String(opt.clip).split(",").map(Number); clip = { x: p[0], y: p[1], width: p[2], height: p[3], scale: 1 }; }
  const shot = await send("Page.captureScreenshot", Object.assign({ format: "png" }, clip ? { clip } : {}));
  if (!shot.result || !shot.result.data) { console.error("capture failed: " + JSON.stringify(shot.error || shot)); process.exit(3); }
  fs.writeFileSync(out, Buffer.from(shot.result.data, "base64"));
  console.log(JSON.stringify({ out, waited: ok, bytes: fs.statSync(out).size }));
  try { await fetch(`http://127.0.0.1:${PORT}/json/close/${tgt.id}`); } catch (e) { }
  ws.close();
  process.exit(0);
})().catch(e => { console.error(String(e)); process.exit(1); });
