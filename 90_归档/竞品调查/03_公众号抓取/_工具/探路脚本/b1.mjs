import puppeteer from 'puppeteer-core';
import fs from 'node:fs';

const CHROME = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const PROFILE = 'D:\\RedNoteOps\\90_归档\\竞品调查\\03_公众号抓取\\_工具\\_chrome-profile';
const OUT = 'D:\\RedNoteOps\\90_归档\\竞品调查\\03_公众号抓取\\_工具';

const browser = await puppeteer.launch({
  executablePath: CHROME,
  headless: true,
  userDataDir: PROFILE,
  args: ['--no-first-run', '--no-default-browser-check', '--disable-blink-features=AutomationControlled', '--lang=zh-CN', '--window-size=1440,900'],
  defaultViewport: { width: 1440, height: 900 },
});
const page = await browser.newPage();
await page.setExtraHTTPHeaders({ 'Accept-Language': 'zh-CN,zh;q=0.9' });
const ua = await browser.userAgent();
console.log('UA', ua);

async function visit(url, name) {
  try {
    const resp = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 });
    await new Promise(r => setTimeout(r, 3500));
    const html = await page.content();
    fs.writeFileSync(`${OUT}\\_${name}.html`, html);
    const text = await page.evaluate(() => document.body.innerText.replace(/\n{2,}/g, '\n').slice(0, 2500));
    console.log(`\n===== ${name} ${resp?.status()} url=${page.url()} len=${html.length}`);
    console.log(text);
    return html;
  } catch (e) { console.log(`\n===== ${name} ERROR ${e.message}`); return ''; }
}

await visit('https://weixin.sogou.com/weixin?type=1&query=' + encodeURIComponent('裴同学玩AI'), 'sogou_acct');
await visit('https://weixin.sogou.com/weixin?type=2&query=' + encodeURIComponent('裴同学玩AI'), 'sogou_art');

await browser.close();
