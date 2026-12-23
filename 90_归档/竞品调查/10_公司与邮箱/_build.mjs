import fs from 'fs';
const D = 'D:/RedNoteOps/90_归档/竞品调查/10_公司与邮箱/_拆解';
const OUT = 'D:/RedNoteOps/90_归档/竞品调查/10_公司与邮箱/公司与邮箱.json';

const parts = {
  P1: ['P1_邮箱代码面.json', '邮箱·代码平台足迹'],
  P2: ['P2_邮箱站点论坛.json', '邮箱·站点与论坛'],
  P3: ['P3_三人关联企业.json', '三人关联企业全谱'],
  P4: ['P4_产品与经营.json', '四工具·JD·店群'],
  P5: ['P5_学员侧口碑.json', '学员侧公开口碑'],
};

const tiers = { '已证实': [], '高度可能': [], '待核': [] };
const partitions = {};
let total = 0;
for (const [k, [file, label]] of Object.entries(parts)) {
  let j;
  try { j = JSON.parse(fs.readFileSync(`${D}/${file}`, 'utf8')); } catch (e) { partitions[k] = { label, error: String(e.message) }; continue; }
  const entries = (j.entries || []).map(e => ({
    partition: k, channel: e.channel ?? null, query: e.query ?? null, url: e.url ?? null,
    fetched_at: e.fetched_at ?? null, result: e.result ?? null, quote: e.quote ?? null,
    note: e.note ?? null, verdict: e.verdict ?? '待核',
  }));
  total += entries.length;
  for (const e of entries) (tiers[e.verdict] || tiers['待核']).push(e);
  partitions[k] = { label, entry_count: entries.length, extra: j.persons ? { persons: j.persons, questions: j.questions, blocked_log: j.blocked_log ?? null } : (j.tools ? { tools: j.tools, chrome_store: j.chrome_store, data_site: j.data_site, github_release: j.github_release, jd: j.jd, jd_trend: j.jd_trend, stores: j.stores, not_found: j.not_found } : { findings: j.findings ?? null }) };
}

tiers['高度可能'].push(
  {
    partition: 'P1+P4', channel: 'cross', query: '邮箱属主 = 主体股东尹胜？',
    url: 'https://chrome-stats.com/d/anglfaefjceecjicpddeidjdfdmpgeac', fetched_at: '2026-12-23',
    quote: '作者：yinsheng508；用户数 222；版本 2.1.', verdict: '高度可能',
    note: '链条：邮箱 → Chrome 应用店开发者 yinsheng508 → 扩展「流量蜂小红书采集助手」→ 官网第一件工具 → 主体产品。缺工商字段（手机/邮箱）与账号实名的显式交叉，故不升已证实',
  },
  {
    partition: 'P1', channel: 'github_user', query: 'yinxinhe-intel 与邮箱持有者是否同一人',
    url: 'https://github.com/yinxinhe-intel', fetched_at: '2026-12-23',
    quote: '{"login":"yinxinhe-intel","id":227851939,"name":"Yinxin He"}；注册 2025-08-21',
    verdict: '高度可能',
    note: '邮箱在同词根登录名 yinxinhe 的提交中出现过，账号同源；但 name 字段「Yinxin He」与「尹胜 Yin Sheng」拼写不同，不得据此认定实名',
  }
);

const out = {
  meta: {
    title: '公司与邮箱 · 公开源深挖（第二轮）',
    as_of: '2026-12-23',
    subject: '成都流量蜂文化传媒有限公司 91510100MAED2K3K2D / 杨豪 51% · 尹胜 30% · 裴明亮 19%',
    anchor_email: 'yinsheng508@gmail.com',
    inputs: ['P1 邮箱代码面', 'P2 邮箱站点论坛（含域名 whois/DNS）', 'P3 三人关联企业', 'P4 四工具/JD/店群', 'P5 学员侧口碑', '既有底稿 01_原始证据/A~E'],
    discipline: '只读公开页面；未登录/未注册/未加好友；请求间隔>=5 秒；未使用泄露库/社工库/付费反查接口；产物不含 cookie/token/webhook/登录态',
    tiers: '已证实=公开页面可直接回读；高度可能=链条成立但缺一环交叉（如工商字段）；待核=仅线索或入口被拦',
    boundary: ['淄博同名「裴明亮」（11 家房产经纪，2015 起）已排除，未计入', '哲宇258 与主体关系仍 unverified，未并入', '尹胜 7 家中有 6 家属同名档案，不并入画像', '被拦入口一律记 blocked，不记为「没有」'],
    counts: { entries_total: total, 已证实: tiers['已证实'].length, 高度可能: tiers['高度可能'].length, 待核: tiers['待核'].length },
  },
  key_findings: [
    '邮箱在公开互联网上仅存在于 git 元数据：GitHub commit 搜索 51 条（author-email），作者名只有 yinsheng508-byte 与 yinxinhe 两个；网页、论坛、npm、Gitee、whois 均无该邮箱字符串',
    '未检出「在别人项目里的提交」：51 条邮箱锚定提交集中在自有仓，跨账号协作痕迹为 0',
    '邮箱→人最后一环仍是高度可能：邮箱 → Chrome 开发者名 yinsheng508 → 扩展「流量蜂小红书采集助手」（222 用户/v2.1.0）→ 主体产品 → 股东尹胜；缺工商字段交叉',
    '域名 liuliangfeng.com 2025-11-19 由 DNSPod 注册、隐私保护；子站 data=华为云 1.117.60.101、ai=腾讯云 124.222.245.65；三站都不留邮箱，只留微信 gengxu04 / teaxh613',
    '三人除主体外无可确认的同类在业公司，无交叉持股；主体零司法、零经营异常、2025 年报已公示',
    '四件工具只 2 件公开可达：采集助手免费但需关注公众号取验证码、AI 工作站可直接打开；发布助手与虚拟笔记工具只能加微信',
    '招聘公开只剩 1 条已关闭的小红书电商运营，无转向 AI 产品开发的招聘信号',
    '「20 多家店 / 1000+ 学员 / 100+ 账号」全部自述，第三方佐证 0；「20 多家」与「5 家被封 + 一人管三家」自相矛盾',
    '学员侧口碑：公开可索引范围 0 条，16 个入口全部 blocked / not_found，已逐条登记',
  ],
  tiers,
  partitions,
};

fs.writeFileSync(OUT, JSON.stringify(out, null, 1), 'utf8');
console.log('total entries', total, JSON.stringify(out.meta.counts));
