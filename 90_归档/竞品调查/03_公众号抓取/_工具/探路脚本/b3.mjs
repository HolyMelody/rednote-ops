import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
const CHROME = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const PROFILE = 'D:\\RedNoteOps\\90_归档\\竞品调查\\03_公众号抓取\\_工具\\_chrome-profile';
const OUT = 'D:\\RedNoteOps\\90_归档\\竞品调查\\03_公众号抓取\\_工具';
const browser = await puppeteer.launch({ executablePath: CHROME, headless: true, userDataDir: PROFILE,
  args: ['--no-first-run','--no-default-browser-check','--disable-blink-features=AutomationControlled','--lang=zh-CN','--window-size=1440,1000'],
  defaultViewport: { width: 1440, height: 1000 } });
const page = await browser.newPage();
await page.setUserAgent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36');

async function look(url, tag) {
  await page.goto(url, { waitUntil: 'networkidle2', timeout: 60000 }).catch(e => console.log(' goto', e.message));
  for (let i = 0; i < 6; i++) {
    await new Promise(r => setTimeout(r, 2000));
    const len = await page.evaluate(() => document.body.innerText.length);
    if (len > 200) break;
  }
  const txt = await page.evaluate(() => document.body.innerText);
  fs.writeFileSync(`${OUT}\\_${tag}.txt`, txt);
  fs.writeFileSync(`${OUT}\\_${tag}.html`, await page.content());
  console.log(`\n===== ${tag} url=${page.url()} textlen=${txt.length}`);
  console.log(txt.replace(/\s*\n\s*/g, ' | ').slice(0, 2000));
}
const KW = '裴同学玩AI';
await look('https://weixin.sogou.com/weixin?type=1&query=' + encodeURIComponent(KW), 's1_acct');
await look('https://weixin.sogou.com/weixin?type=2&query=' + encodeURIComponent(KW), 's2_art');
await browser.close();
