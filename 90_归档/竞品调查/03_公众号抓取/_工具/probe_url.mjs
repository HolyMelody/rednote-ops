// 单页探测：标题/公众号/时间/__biz/合集标记/正文长度
const url = process.argv[2];
const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.49 NetType/WIFI Language/zh_CN';
const r = await fetch(url, { headers: { 'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9' }, redirect: 'follow', signal: AbortSignal.timeout(30000) });
const html = await r.text();
const grab = re => (html.match(re) || [])[1] || '';
const out = {
  status: r.status, bytes: html.length,
  hasContent: html.includes('id="js_content"'),
  title: grab(/property="og:title"\s+content="([^"]*)"/),
  nickname: grab(/var\s+nick_?name\s*=\s*(?:htmlDecode\()?"([^"]*)"/) || grab(/var\s+nickname\s*=\s*"([^"]*)"/),
  author: grab(/var\s+author\s*=\s*"([^"]*)"/),
  ct: grab(/var\s+ct\s*=\s*"?(\d+)/),
  biz: grab(/var\s+biz\s*=\s*"([^"]*)"/) || grab(/__biz=([A-Za-z0-9%+=]+)/),
  mid: grab(/var\s+mid\s*=\s*"([^"]*)"/) || grab(/mid=(\d+)/),
  idx: grab(/var\s+idx\s*=\s*"([^"]*)"/),
  sn: grab(/var\s+sn\s*=\s*"([^"]*)"/) || grab(/sn=([a-f0-9]+)/),
  albumId: grab(/var\s+album_id\s*=\s*"?(\d+)/) || grab(/album_id["'\s:=]+(\d+)/),
  albumMarkers: [...new Set((html.match(/album_id|appmsgalbum|mp-common-album|js_album|合集/g) || []))],
  albumIdHits: [...new Set([...html.matchAll(/album_id["'\\\s:=]+(\d{6,})/g)].map(m => m[1]))].slice(0, 10),
  msgTitle: grab(/var\s+msg_title\s*=\s*'([^']*)'/),
  readNum: grab(/var\s+read_num\s*=\s*"?([^";]*)/),
  likeNum: grab(/var\s+like_num\s*=\s*"?([^";]*)/),
};
const seg = html.split('id="js_content"')[1] || '';
out.bodyRawLen = seg ? seg.slice(seg.indexOf('>') + 1).split('<script')[0].length : 0;
console.log(JSON.stringify(out, null, 2));
