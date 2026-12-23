// p4_browser.mjs — puppeteer-core 驱动本机 Chrome：搜狗站内搜索 / 百度 / 取阅 SPA
import puppeteer from 'puppeteer-core';
import { writeFileSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const here = dirname(fileURLToPath(import.meta.url));
const PROFILE = join(here, '_chrome-profile2');
mkdirSync(PROFILE, { recursive: true });

const CHROME = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const UA_PC = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
const UA_MB = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1';

const results = [];
const rec = (tag, data) => { results.push({ tag, ...data }); console.log(`\n[${tag}] ${data.url || ''} status=${data.status} len=${data.len || 0}`); };

const browser = await puppeteer.launch({
  executablePath: CHROME,
  headless: true,
  userDataDir: PROFILE,
  defaultViewport: { width: 1360, height: 900 },
  args: ['--no-sandbox', '--disable-blink-features=AutomationControlled', '--lang=zh-CN'],
});

async function newPage(ua = UA_PC) {
  const p = await browser.newPage();
  await p.setUserAgent(ua);
  await p.setExtraHTTPHeaders({ 'Accept-Language': 'zh-CN,zh;q=0.9' });
  p.on('response', async (r) => {
    const u = r.url();
    if (u.includes('weixin.sogou') || u.includes('feed.zoro') || u.includes('baidu.com/s')) {
      console.log('  resp', r.status(), u.slice(0, 120));
    }
  });
  return p;
}

// ---------- 1. 搜狗微信：先开首页，再站内搜索 ----------
{
  const page = await newPage();
  // 1a 首页
  await page.goto('https://weixin.sogou.com/', { waitUntil: 'domcontentloaded', timeout: 30000 });
  const homeText = await page.evaluate(() => document.body.innerText.slice(0, 300));
  rec('sogou-home', { url: page.url(), status: 200, len: (await page.content()).length, snippet: homeText });

  // 1b 页内搜索：填关键词并点提交（搜文章 type=2）
  await page.waitForSelector('#upquery', { timeout: 10000 });
  await page.type('#upquery', '裴同学玩AI', { delay: 30 });
  await Promise.all([
    page.click('#searchBtn'),
    page.waitForNavigation({ waitUntil: 'domcontentloaded', timeout: 20000 }).catch(() => {}),
  ]);
  await new Promise(r => setTimeout(r, 1500));
  let html = await page.content();
  let text = await page.evaluate(() => document.body.innerText.slice(0, 600));
  rec('sogou-form-submit', { url: page.url(), status: 200, len: html.length, snippet: text });
  writeFileSync(join(here, '_p4_sogou_type1.html'), html, 'utf8');

  // 1c 直接带 Referer GET type=1（浏览器内 fetch）
  const f1 = await page.evaluate(async (q) => {
    const r = await fetch('/weixin?type=1&query=' + encodeURIComponent(q), { headers: { Referer: 'https://weixin.sogou.com/' } });
    const t = await r.text();
    return { status: r.status, len: t.length, snippet: t.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').slice(0, 300) };
  }, '裴同学玩AI');
  rec('sogou-type1-fetch', { url: '/weixin?type=1&query=裴同学玩AI', status: f1.status, len: f1.len, snippet: f1.snippet });

  // 1d type=2 文章
  const f2 = await page.evaluate(async (q) => {
    const r = await fetch('/weixin?type=2&query=' + encodeURIComponent(q), { headers: { Referer: 'https://weixin.sogou.com/' } });
    const t = await r.text();
    return { status: r.status, len: t.length, snippet: t.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').slice(0, 300) };
  }, '裴同学玩AI');
  rec('sogou-type2-fetch', { url: '/weixin?type=2&query=裴同学玩AI', status: f2.status, len: f2.len, snippet: f2.snippet });

  // 1e 移动端 UA 首页 + type=1
  const mpage = await newPage(UA_MB);
  await mpage.goto('https://weixin.sogou.com/', { waitUntil: 'domcontentloaded', timeout: 30000 });
  const mh = await mpage.content();
  rec('sogou-mobile-home', { url: mpage.url(), status: 200, len: mh.length, snippet: await mpage.evaluate(() => document.body.innerText.slice(0, 200)) });
  const mf = await mpage.evaluate(async (q) => {
    const r = await fetch('/weixin?type=1&query=' + encodeURIComponent(q), { headers: { Referer: 'https://weixin.sogou.com/' } });
    const t = await r.text();
    return { status: r.status, len: t.length, snippet: t.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').slice(0, 300) };
  }, '裴同学玩AI');
  rec('sogou-mobile-type1', { url: '/weixin?type=1&query=裴同学玩AI (mobile UA)', status: mf.status, len: mf.len, snippet: mf.snippet });
  await page.close(); await mpage.close();
}

// ---------- 2. 百度真实浏览器 ----------
{
  const page = await newPage();
  await page.goto('https://www.baidu.com/s?wd=' + encodeURIComponent('"裴同学玩AI"'), { waitUntil: 'domcontentloaded', timeout: 30000 });
  await new Promise(r => setTimeout(r, 2500));
  const html = await page.content();
  const text = await page.evaluate(() => document.body.innerText.slice(0, 600));
  const wx = [...new Set([...html.matchAll(/https?:\/\/mp\.weixin\.qq\.com\/[^\s"'<>\\)]+/g)].map(m => m[0]))].slice(0, 10);
  rec('baidu-browser', { url: page.url(), status: 200, len: html.length, snippet: text, wx });
  writeFileSync(join(here, '_p4_baidu.html'), html, 'utf8');
  await page.close();
}

// ---------- 3. 取阅 feed.zoro.build SPA ----------
{
  const page = await newPage();
  const apiCalls = [];
  page.on('request', (req) => {
    const u = req.url();
    if (u.includes('feed.zoro.build') && /\/api\/|\/v2\/|\/v1\//.test(u)) apiCalls.push(u.slice(0, 160));
  });
  await page.goto('https://feed.zoro.build/', { waitUntil: 'networkidle2', timeout: 30000 });
  await new Promise(r => setTimeout(r, 2000));
  const home = await page.evaluate(() => document.body.innerText.slice(0, 500));
  rec('zoro-home', { url: page.url(), status: 200, len: (await page.content()).length, snippet: home });

  // 找历史文章入口链接
  const links = await page.evaluate(() => [...document.querySelectorAll('a')].map(a => ({ t: a.innerText.trim(), h: a.href })).filter(x => x.t));
  console.log('zoro links:', JSON.stringify(links.slice(0, 20)));

  // 尝试常见历史/采集路由
  for (const p of ['/history', '/collect', '/wechat', '/search', '/account']) {
    await page.goto('https://feed.zoro.build' + p, { waitUntil: 'networkidle2', timeout: 20000 }).catch(() => {});
    await new Promise(r => setTimeout(r, 1200));
    const txt = await page.evaluate(() => document.body.innerText.slice(0, 300));
    const wall = /登录|注册|扫码|微信授权|付费|会员|额度|订阅方案/.test(txt);
    rec('zoro-route' + p, { url: page.url(), status: 200, len: (await page.content()).length, snippet: txt, loginWall: wall });
  }
  console.log('zoro api calls:', [...new Set(apiCalls)].slice(0, 30).join('\n'));
  await page.close();
}

writeFileSync(join(here, '_p4_browser_result.json'), JSON.stringify(results, null, 2), 'utf8');
console.log('\nDONE -> _p4_browser_result.json');
try { await browser.close(); } catch (e) { console.log('close warn:', e.message); }
