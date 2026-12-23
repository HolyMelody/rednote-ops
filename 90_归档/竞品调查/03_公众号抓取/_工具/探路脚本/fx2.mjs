import fs from 'node:fs';
const u = 'https://mp.weixin.qq.com/s?__biz=MzAwNTgyODU3NQ==&mid=2651145592&idx=1&sn=406d18bba3d82f69bd358d9158d0b9dd';
const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.49 NetType/WIFI Language/zh_CN';
const r = await fetch(u, { headers: { 'User-Agent': UA, 'Accept-Language': 'zh-CN' } });
const t = await r.text();
fs.writeFileSync('D:/RedNoteOps/90_归档/竞品调查/03_公众号抓取/_工具/_fx.html', t);
console.log('status', r.status, 'cookies', (r.headers.getSetCookie?.() || []).join(' ; '));
// 找出所有提示文案
const cn = [...new Set([...t.matchAll(/[\u4e00-\u9fa5，。！？、；：（）“”]{4,40}/g)].map(m => m[0]))];
console.log(cn.slice(0, 40).join(' || '));
console.log('\n--- 关键标记 ---');
for (const k of ['环境异常', '完成验证', 'js_content', 'weui-msg', 'global_error_msg', '该内容', '参数错误', '请在微信']) console.log(k, t.includes(k));
