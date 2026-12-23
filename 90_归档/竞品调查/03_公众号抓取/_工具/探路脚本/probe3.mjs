const H = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)' };
const html = await (await fetch('https://feed.zoro.build/', { headers: H })).text();
console.log(html);
