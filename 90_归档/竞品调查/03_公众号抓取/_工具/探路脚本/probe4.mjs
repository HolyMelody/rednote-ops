const H = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)' };
const js = await (await fetch('https://feed.zoro.build/_v2/assets/index-YBJjteNh.js', { headers: H })).text();
console.log('len', js.length);
const paths = [...new Set([...js.matchAll(/["'`](\/(?:api|v1)[^"'`\\ ]{2,80})["'`]/g)].map(m => m[1]))];
console.log(paths.join('\n'));
const fs = await import('node:fs');
fs.writeFileSync('D:/RedNoteOps/90_归档/竞品调查/03_公众号抓取/_工具/_bundle.js', js);
