import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
const CHROME = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const PROFILE = 'D:\\RedNoteOps\\90_归档\\竞品调查\\03_公众号抓取\\_工具\\_chrome-profile';
const OUT = 'D:\\RedNoteOps\\90_归档\\竞品调查\\03_公众号抓取\\_工具';
const browser = await puppeteer.launch({ executablePath: CHROME, headless: true, userDataDir: PROFILE,
  args: ['--no-first-run','--no-default-browser-check','--disable-blink-features=AutomationControlled','--lang=zh-CN','--window-size=1440,900'],
  defaultViewport: { width: 1440, height: 900 } });
const page = await browser.newPage();
await page.setUserAgent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36');
await page.setExtraHTTPHeaders({ 'Accept-Language': 'zh-CN,zh;q=0.9' });
page.on('response', async r => { if (r.url().includes('sogou')) console.log('  resp', r.status(), r.url().slice(0, 110)); });

try {
  const r = await page.goto('https://weixin.sogou.com/', { waitUntil: 'networkidle2', timeout: 45000 });
  console.log('home', r.status(), 'len', (await page.content()).length);
  fs.writeFileSync(`${OUT}\\_sogou_home.html`, await page.content());
  console.log((await page.evaluate(() => document.body.innerText)).replace(/\s+/g, ' ').slice(0, 500));
  console.log('cookies', (await page.cookies()).map(c => c.name + '=' + c.value.slice(0, 12)).join(' '));
  // 在输入框里搜
  const sel = 'input#query, input[name="query"], input[type="text"]';
  if (await page.$(sel)) {
    await page.click(sel, { clickCount: 3 });
    await page.type(sel, '裴同学玩AI', { delay: 60 });
    await Promise.all([page.waitForNavigation({ waitUntil: 'networkidle2', timeout: 40000 }).catch(e => console.log('nav', e.message)), page.keyboard.press('Enter')]);
    await new Promise(r2 => setTimeout(r2, 3000));
    const html = await page.content();
    fs.writeFileSync(`${OUT}\\_sogou_search.html`, html);
    console.log('\nsearch url', page.url(), 'len', html.length);
    console.log((await page.evaluate(() => document.body.innerText)).replace(/\s*\n\s*/g, ' | ').slice(0, 1500));
  } else console.log('no input found');
} catch (e) { console.log('ERR', e.message); }
await browser.close();
