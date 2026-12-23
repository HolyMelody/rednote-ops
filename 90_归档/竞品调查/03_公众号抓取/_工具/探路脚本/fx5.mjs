import fs from 'node:fs';
const u = 'http://mp.weixin.qq.com/s?__biz=MjM5ODYwMjI2MA==&mid=2649812289&idx=1&sn=b452590bfc0dc45dcd47720af5193cb9&chksm=bfca9201ec136a8a23754caf5f384c56cd720f9eb57434f3fa9d114e5a8a08ed3b90b86159d4&scene=126&sessionid=0';
const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.49 NetType/WIFI Language/zh_CN';
const r1 = await fetch(u, { headers: { 'User-Agent': UA, 'Accept-Language': 'zh-CN' } });
const html = await r1.text();
const ck = (r1.headers.getSetCookie?.() || []).map(c => c.split(';')[0]).join('; ');
console.log('cookies:', ck);

// 从页面里抠出 appmsg_token / uin / key 等
const grab = re => (html.match(re) || [])[1] || '';
const token = grab(/appmsg_token\s*=\s*"([^"]*)"/) || grab(/appmsg_token=([^&"']+)/);
const uin = grab(/var\s+uin\s*=\s*"?([^"']*)/) || grab(/"uin":"?(\d*)/);
const key = grab(/var\s+key\s*=\s*"([^"]*)"/);
console.log('token', token, 'uin', uin, 'key', key ? key.slice(0, 8) + '...' : '');

const body = new URLSearchParams({
  r: '0.123456', __biz: 'MjM5ODYwMjI2MA==', appmsg_type: '9', mid: '2649812289', sn: 'b452590bfc0dc45dcd47720af5193cb9', idx: '1',
  scene: '126', title: '', ct: grab(/var\s+ct\s*=\s*"?(\d+)/), abtest_cookie: decodeURIComponent(''),
  lang: 'zh_CN', f: 'json', uin: uin, key: key, pass_ticket: '', wxtoken: '', devicetype: '', clientversion: '', appmsg_token: token, x5: '0', outq: '1',
});
const r2 = await fetch('https://mp.weixin.qq.com/mp/getappmsgext?f=json&mock=&uin=&key=&pass_ticket=&wxtoken=&devicetype=&clientversion=&appmsg_token=&x5=0', {
  method: 'POST',
  headers: { 'User-Agent': UA, 'Content-Type': 'application/x-www-form-urlencoded', Referer: u, Cookie: ck, 'Accept-Language': 'zh-CN' },
  body,
});
const j = await r2.text();
console.log('getappmsgext', r2.status, j.slice(0, 400));
