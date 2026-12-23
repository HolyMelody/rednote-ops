const H = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)' };
async function get(url) {
  try {
    const r = await fetch(url, { headers: H, redirect: 'follow' });
    const t = await r.text();
    console.log(`\n=== ${url} -> ${r.status} ${r.headers.get('content-type')} len=${t.length}`);
    console.log(t.replace(/<script[\s\S]*?<\/script>/g, '').replace(/<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').slice(0, 1500));
    return t;
  } catch (e) { console.log(`\n=== ${url} -> ERROR ${e.message}`); }
}
await get('https://feed.zoro.build/');
await get('https://feed.zoro.build/api/accounts?keyword=%E8%A3%B4%E5%90%8C%E5%AD%A6%E7%8E%A9AI');
