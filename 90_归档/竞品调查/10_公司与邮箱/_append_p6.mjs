// _append_p6.mjs — 把「企查查登录态补取」(P6) 追加进 公司与邮箱.json，并同步 meta 计数
import fs from 'fs';

const FILE = 'D:/RedNoteOps/90_归档/竞品调查/10_公司与邮箱/公司与邮箱.json';
const j = JSON.parse(fs.readFileSync(FILE, 'utf8'));

const FIRM = 'https://www.qcc.com/firm/5d0380461e39488dbcc3387bf7045c7e.html';
const PL_BML = 'https://www.qcc.com/pl/pr324f42ad50befe8c8f32e7bda5fa7d.html';
const PL_YS = 'https://www.qcc.com/pl/pr22d375346f72cd837b9749d6c8503a.html';
const F_TZ = 'https://www.qcc.com/firm/c3de43e4dd50f91a56a83db6f96b1322.html';
const F_PJ = 'https://www.qcc.com/firm/b795512f06e038c1cd2ea352c2ac20c1.html';
const S_BML = 'https://www.qcc.com/web/search?key=%E8%A3%B4%E6%98%8E%E4%BA%AE';
const S_YS = 'https://www.qcc.com/web/search?key=%E5%B0%B9%E8%83%9C';
const ASSETS = 'https://www.qcc.com/assets/5d0380461e39488dbcc3387bf7045c7e.html';

const entries = [
  {
    partition: 'P6', channel: 'qcc_logged_in', query: '成都流量蜂文化传媒有限公司（登录态详情页）',
    url: FIRM, fetched_at: '2026-12-23 16:25', result: 'hit',
    quote: '{"KeyNo":"5d0380461e39488dbcc3387bf7045c7e","Name":"成都流量蜂文化传媒有限公司","CreditCode":"91510100MAED2K3K2D","OperName":"杨豪","Status":"存续（在营、开业、在册）"}；RecCap「1.8005万元」，RealCapiSource{"SourceDesc":"最新年报实缴之和","Year":"2025"}；AnnualReportCount 1；TelSourceDesc「2025年报」；Tags「小微企业」；Scale「微型企业」。',
    note: '登录态下详情页完整可读，返回 200 / 72568 字节 / 标题「成都流量蜂文化传媒有限公司 - 企查查」。本条目只用于固定 firm KeyNo（5d0380461e39488dbcc3387bf7045c7e），后续所有子页都以它为主键。实缴总额 1.8005 万元与年报来源在页面 JSON 直接可回读，属公司口径（全部股东实缴之和），不是单人数字。',
    verdict: '已证实',
  },
  {
    partition: 'P6', channel: 'qcc_logged_in', query: '股东信息三行原始字段（尹胜 30%）',
    url: FIRM, fetched_at: '2026-12-23 16:25', result: 'hit_masked',
    quote: '杨豪：{"StockPercent":"51.00%","IdentifyType":"非公示项","ShouldCapi":"*","ShoudDate":"2030-03-09","RealCapi":"*","CapiDate":"2025-07-31","Job":"董事"}；尹胜：{"KeyNo":"pr22d375346f72cd837b9749d6c8503a","StockPercent":"30.00%","IdentifyType":"非公示项","ShouldCapi":"*","ShoudDate":"2030-03-09","RealCapi":null,"Job":""}；裴明亮：{"KeyNo":"pr324f42ad50befe8c8f32e7bda5fa7d","StockPercent":"19.00%","ShouldCapi":"*","ShoudDate":"2030-03-09"}。',
    note: '尹胜一手页复核结果：持股 30.00%、认缴出资日期 2030-03-09、实缴未公示（RealCapi 为 null）——都读到了；**认缴额读不到**，页面把三名股东的 ShouldCapi 全部标成 "*"，并列 IdentifyType「非公示项」，即企查查自身没有这个数（不是会员墙、不是打码遮罩）。故此前记的「尹胜认缴 30 万 / 杨豪 51 万 / 裴明亮 19 万」应降级为**按注册资本 100 万 × 持股比例推算**，不是披露值。',
    verdict: '已证实',
  },
  {
    partition: 'P6', channel: 'qcc_logged_in', query: '裴明亮自然人实体 pr324f42… 关联企业名单',
    url: PL_BML, fetched_at: '2026-12-23 16:25', result: 'hit',
    quote: '人物页 peopleNav：「相关企业」count 3（全部关联企业 3 / 担任法定代表人 2 / 对外投资 1 / 在外任职 0 / 作为最终受益人 2 / 控制企业 0）；搜索页该人物卡 ProvinceInfo：{"P":"ZJ","C":2,"N":"台州市椒江扉竣电子商务商行（个体工商户）","NS":[...]}、{"P":"SC","C":1,"N":"成都流量蜂文化传媒有限公司"}，MainCompany 为流量蜂，RoleDesc「股东」，Partners 列出杨豪（pr25e1855…）与尹胜（pr22d3753…）。',
    note: '「关联企业 3 家」= 流量蜂（股东 19%）+ 台州椒江扉竣（经营者=法定代表人）+ 浦江扉竣（经营者=法定代表人），结构上正是「法定代表人 2 + 对外投资 1」。人物页的逐行明细表 limits=vip（payImage qbglqy）打不开，名单是从搜索页人物卡的 ProvinceInfo 与两家个体户页的 Oper 字段反查出来的，两处都能回读。',
    verdict: '已证实',
  },
  {
    partition: 'P6', channel: 'qcc_logged_in', query: '台州市椒江扉竣电子商务商行（个体工商户）',
    url: F_TZ, fetched_at: '2026-12-23 16:27', result: 'hit',
    quote: '{"CreditCode":"92331002MAENWP0P0K","Name":"台州市椒江扉竣电子商务商行（个体工商户）","EconKind":"个体工商户","Status":"存续","StartDate":1750608000,"RegistCapi":"1万元","Province":"ZJ","Address":"浙江省台州市椒江区葭沚街道万科心海上城江苑13幢1单元103室（自主申报）"}；Oper{"KeyNo":"pr324f42ad50befe8c8f32e7bda5fa7d","Name":"裴明亮","OperType":4,"CompanyCount":3}。',
    note: '成立日期 1750608000 = 2025-06-23（UTC+8）。Oper 的 KeyNo 与流量蜂股东页裴明亮的 KeyNo **完全相同**，这是「同一自然人」的唯一硬交叉点。经营范围属互联网销售/日用百货一类（页面 Scope 字段可回读）。',
    verdict: '已证实',
  },
  {
    partition: 'P6', channel: 'qcc_logged_in', query: '浦江扉竣电子商务商行（个体工商户）',
    url: F_PJ, fetched_at: '2026-12-23 16:27', result: 'hit',
    quote: '{"CreditCode":"92330726MAENWY8T93","Name":"浦江扉竣电子商务商行（个体工商户）","EconKind":"个体工商户","Status":"存续","StartDate":1750608000,"RegistCapi":"","Province":"ZJ","Address":"浙江省金华市浦江县郑家坞镇上吴店村75号一楼（自主申报）","Scope":"一般项目：互联网销售（除销售需要许可的商品）；日用百货销…"}；Oper{"KeyNo":"pr324f42ad50befe8c8f32e7bda5fa7d","Name":"裴明亮","OperType":4,"CompanyCount":3}。',
    note: '同样成立 2025-06-23，Oper KeyNo 同样是 pr324f42…。资金数额 RegistCapi 为空串 = 个体工商户未公示出资额，这一点按原样记「未公示」，不填数字。',
    verdict: '已证实',
  },
  {
    partition: 'P6', channel: 'qcc_logged_in', query: '知识产权聚合计数（商标/专利/软著/作品著作权）',
    url: FIRM, fetched_at: '2026-12-23 16:25', result: 'hit_zero',
    quote: '页内 tab 树：「知识产权」count 2 = 网络服务备案 2（WebSiteCount 1 + MiniAppRecordCount 1）；TmTotalCount 0（商标信息）、TMCDSCount 0（商标文书）、PatentCountV2 0（专利）、WIPOCount 0（国际专利）、WorkCRCount 0（作品著作权）、SoftCRCount 0（软件著作权）、StandardCount 0（标准）、APPALLCount 0、WPCount 0（小程序信息）、WechatCount 0（微信公众号）、WeiBoCount 0、TikTokCount/KuaiShouCount 0、PatentPledgeCount 0（知产出质）。',
    note: '这是企查查**聚合口径**的计数，不是官方库直查：商标 0、专利 0、软著 0、作品著作权 0 全部为 0，按验收要求写 0 而不是「未见」。明细列表页 https://www.qcc.com/assets/5d0380461e39488dbcc3387bf7045c7e.html 返回 404（标题「404错误页面」，4616 字节），所以只有计数、没有逐条明细；0 条本来也没有明细可缺。',
    verdict: '已证实',
  },
  {
    partition: 'P6', channel: 'qcc_logged_in', query: '年报与备案：AnnualReportCount / WebSiteCount',
    url: FIRM, fetched_at: '2026-12-23 16:25', result: 'partial',
    quote: 'reportyear.data：[{"Id":"b2329466c3e3b314c8308ee960b11a74","No":1,"Year":"2025年度报告","Remarks":"已公布","HasDetailInfo":true,"PublishDate":1780934400}]；备案聚合：「网站」liuliangfeng.com，"IsIcp":true，"SourceDesc":"ICP"；年报来源电话 TelSourceDesc「2025年报」。',
    note: '年报共 1 份（2025 年度，已公布），但年报详情页试了 4 种 URL 形态（/report/{firmKeyNo}.html、/report/{年报Id}.html、/annualreport/{Id}.html、/firm/report/{Id}.html）全部 404，年报内的股东出资明细（若有）本轮**没取到**。备案聚合显示网站 1 条（liuliangfeng.com，确有 ICP 备案）+ 小程序 1 条，但企查查未在页内给出备案号本身，明细页 404，备案号仍记「未取得」。',
    verdict: '待核',
  },
  {
    partition: 'P6', channel: 'qcc_logged_in', query: '尹胜自然人实体 pr22d3753… 关联企业数',
    url: PL_YS, fetched_at: '2026-12-23 16:25', result: 'hit_count_only',
    quote: '人物页 peopleNav：「相关企业」count 4（担任法定代表人 ? / 对外投资 ? 均 limits=vip）；流量蜂股东页该股东 CompanyCount 4。搜索页 https://www.qcc.com/web/search?key=尹胜（125383 字节）首页未出现 pr 人物卡（"pr 卡片数: 0"），人物卡在第 2 页之后。',
    note: '企查查把流量蜂这位尹胜聚合成 **4 家**企业，而此前公开可核的却是 7 家、其中 6 家属同名档案——两种口径的差额来自聚合器把哪些同名主体算进同一自然人。本轮只拿到「4 家」这个数，名单明细 limits=vip 打不开，故旧结论「6 家同名待核」不撤、也不改写成 4 家名单，只把「企查查口径 4 家」登记进待核实清单。',
    verdict: '待核',
  },
  {
    partition: 'P6', channel: 'qcc_logged_in', query: '两家浙江个体户与成都主体是否同一自然人（交叉判定）',
    url: F_TZ + ' | ' + F_PJ + ' | ' + FIRM, fetched_at: '2026-12-23 16:27', result: 'cross_check',
    quote: '三页 Oper / KeyNo 三处一致：流量蜂股东「裴明亮 KeyNo pr324f42ad50befe8c8f32e7bda5fa7d」= 台州椒江扉竣 Oper KeyNo = 浦江扉竣 Oper KeyNo；两台州/浦江个体户均 2025-06-23 成立、名号同一「扉竣」、业态均为互联网销售。',
    note: '判「高度可能」而非「已证实」：企查查对个体工商户经营者是按姓名做实体归并，页面不公示身份证校验；同日注册 + 同一字号「扉竣」+ 同一业态 + 同一 person KeyNo 四条合起来指向同一人，但没有一条是身份证明级的硬证据。跨省同名黑名单（辽宁凌源货运户 pr1d9b4…、南通中纤 p6f617… 等）在本轮搜索结果里是**不同 person Id**，已按铁律排除，未并入。',
    verdict: '高度可能',
  },
];

// 追加分区信息
j.partitions.P6 = {
  label: '企查查登录态补取',
  entry_count: entries.length,
  extra: {
    cookie_note: '本机 qcc 登录态 cookie（Netscape 格式）仅用于本次抓取，未写入任何产物、未提交仓库；脚本只读 cookie 文件拼 Cookie 头，不落盘会话信息。',
    gaps_closed: [
      '缺口①裴明亮另 2 家：台州市椒江扉竣电子商务商行（92331002MAENWP0P0K）、浦江扉竣电子商务商行（92330726MAENWY8T93），均为个体户、裴明亮为经营者，成立均 2025-06-23，存续。',
      '缺口②尹胜 30% 一手页：持股 30.00% 与认缴出资日期 2030-03-09 已读到；认缴额企查查标「非公示项」为 *，未披露 → 此前「30 万」降级为推算值。',
      '缺口③商标/软著/专利：聚合计数全为 0（商标 0、专利 0、软著 0、作品著作权 0），已按 0 写入并标「聚合口径」。',
    ],
    still_blocked: [
      '企查查人物页「全部关联企业/对外投资/在外任职」明细表 limits=vip（payImage qbglqy），未开通会员，名单靠搜索页人物卡与个体户页反向取得。',
      '2025 年度报告详情页 4 种 URL 形态均 404，年报内股东出资明细未取到。',
      '知识产权明细页 /assets/{KeyNo}.html 404，只有聚合计数、无逐条明细。',
      '尹胜企查查聚合 4 家的具体名单未取到（vip）；搜索页第 1 页无其人物卡。',
    ],
  },
};

// 插入 tiers
for (const e of entries) {
  j.tiers[e.verdict].push(e);
}

// 更新 meta
const t = j.tiers;
j.meta.inputs = [...new Set([...j.meta.inputs, 'P6 企查查登录态补取（2026-12-23）'])];
j.meta.counts = {
  entries_total: t['已证实'].length + t['高度可能'].length + t['待核'].length,
  '已证实': t['已证实'].length,
  '高度可能': t['高度可能'].length,
  '待核': t['待核'].length,
};

fs.writeFileSync(FILE, JSON.stringify(j, null, 2), 'utf8');
console.log(JSON.stringify({ added: entries.length, counts: j.meta.counts }, null, 1));
