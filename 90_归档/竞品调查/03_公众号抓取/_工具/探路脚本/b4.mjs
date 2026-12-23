import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
const CHROME = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const OUT = 'D:\\RedNoteOps\\90_归档\\竞品调查\\03_公众号抓取\\_工具';
const browser = await puppeteer.launch({ executablePath: CHROME, headless: true, userDataDir: OUT + '\\_chrome-fix',
  args: ['--no-first-run','--no-default-browser-check','--disable-blink-features=AutomationControlled','--lang=zh-CN'], defaultViewport: { width: 1280, height: 900 } });
const page = await browser.newPage();
await page.setUserAgent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36');

const q = encodeURIComponent('site:mp.weixin.qq.com 微信公众平台');
await page.goto('https://www.bing.com/search?q=' + q + '&setlang=zh-Hans&mkt=zh-CN', { waitUntil: 'domcontentloaded', timeout: 45000 });
await new Promise(r => setTimeout(r, 2500));
const links = await page.evaluate(() => [...document.querySelectorAll('#b_results h2 a')].map(a => ({ t: a.innerText.trim(), h: a.href })).filter(x => /mp\.weixin\.qq\.com/.test(x.h)));
console.log('bing mp links:', links.length);
links.slice(0, 6).forEach(l => console.log(' -', l.t.slice(0, 50), l.h.slice(0, 120)));

let target = links[0]?.h;
if (!target) {
  await page.goto('https://cn.bing.com/search?q=' + q, { waitUntil: 'domcontentloaded', timeout: 45000 });
  await new Promise(r => setTimeout(r, 2500));
  const l2 = await page.evaluate(() => [...document.querySelectorAll('a')].map(a => a.href).filter(h => /mp\.weixin\.qq\.com\/s/.test(h)));
  console.log('fallback links', l2.length, l2.slice(0, 3));
  target = l2[0];
}
if (target) {
  await page.goto(target, { waitUntil: 'domcontentloaded', timeout: 45000 });
  await new Promise(r => setTimeout(r, 3000));
  const html = await page.content();
  fs.writeFileSync(OUT + '\\_fixture.html', html);
  const d = await page.evaluate(() => ({
    title: document.querySelector('#activity-name')?.innerText || '',
    acct: document.querySelector('#js_name')?.innerText || '',
    pub: document.querySelector('#publish_time')?.innerText || '',
    readArea: document.querySelector('#js_read_area')?.innerText || '',
    likeArea: document.querySelector('#js_like_area')?.innerText || '',
    contentLen: document.querySelector('#js_content')?.innerHTML.length || 0,
    cmts: [...document.querySelectorAll('#js_cmt_area .comment_item,#js_cmt_area .discuss_item')].length,
    finalUrl: location.href,
  }));
  console.log('\nFIXTURE', JSON.stringify(d, null, 1));
  for (const re of [/var\s+read_num\s*=\s*"?(\d+)/, /var\s+like_num\s*=\s*"?(\d+)/, /var\s+old_like_num\s*=\s*"?(\d+)/, /var\s+biz\s*=\s*"([^"]+)"/, /comment_id\s*[:=]\s*"(\d+)"/]) {
    const m = html.match(re); console.log(re.source, '->', m ? m[1] : 'null');
  }
}
await browser.close();
