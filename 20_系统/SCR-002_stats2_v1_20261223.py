# -*- coding: utf-8 -*-
import json,re,pandas as pd,numpy as np
df=pd.read_pickle('labeled.pkl')
v=df[~df.is_phys].copy()
v['name']=v['name'].fillna('')
# 国际课程/竞赛 & 中职 兜底补标
v.loc[(v.stage=='未归类')&v['name'].str.contains('alevel|A level|A-level|爱德思|IB|AP微积分|Sasmo|AMC|新加坡国际数学',case=False,regex=True),'stage']='国际课程/竞赛'
v.loc[(v.stage=='未归类')&v['name'].str.contains('中职|职高|中专|职业高中'),'stage']='中职'
_teacher=v['name'].str.contains('课件|教案|公开课|说课|逐字稿|教学设计|班会|赛课',regex=True)
v.loc[(v.stage=='办公职场')&_teacher,'stage']='教师备课'
_uni=v['name'].str.contains('大学|本科|高数|高等数学|论文|毕业|答辩|保研|绩点|考研|留学',regex=True)
_grade=v['name'].str.contains(r'[一二三四五六]\s*[上下]|[1-6]\s*年级',regex=True)
v.loc[(v.stage=='大学')&(~_uni)&_grade,'stage']='小学'
v['gmv']=v.price*v.sales
S=lambda x: float(f"{x:.2f}")
out={}
out['总览']={'估算GMV亿元':S(v.gmv.sum()/1e8),'商品数':len(v),'店铺数':int(v['shop'].nunique()),'价格中位':S(v.price.median()),'价格均值':S(v.price.mean()),
 '价格p10':S(v.price.quantile(.1)),'价格p90':S(v.price.quantile(.9)),'销量中位':S(v.sales.median()),'销量均值':S(v.sales.mean()),
 '已售合计':int(v.sales.sum()),'粉丝中位':S(v.fans.median()),'销量>=1万件数':int((v.sales>=10000).sum()),
 '日增>0件数':int((v.growth>0).sum()),'无销量数据':int(v.sales.isna().sum())}
# 分赛道
g=[]
for st,d in v[v.stage!='未归类'].groupby('stage'):
    top=d.nlargest(3,'sales')[['name','price','sales','fans']]
    g.append({'赛道':st,'商品数':len(d),'商品占比':S(len(d)/len(v)*100),'价格中位':S(d.price.median()),'价格均值':S(d.price.mean()),
      '价格p90':S(d.price.quantile(.9)),'销量中位':S(d.sales.median()),'销量合计':int(d.sales.sum()),'销量占比':S(d.sales.sum()/v.sales.sum()*100),
      '万单商品数':int((d.sales>=10000).sum()),'万单率':S((d.sales>=10000).mean()*100),'店铺粉丝中位':S(d.fans.median()),'估算GMV万':S(d.gmv.sum()/1e4),
      'TOP1':top.iloc[0]['name'][:40]+f" ¥{top.iloc[0]['price']:.2f} {int(top.iloc[0]['sales'])}单"})
out['赛道']=sorted(g,key=lambda x:-x['商品数'])
# 价带
bins=[0,1,2,3,5,10,20,30,50,100,300,1e9]
labels=['0-1元','1-2元','2-3元','3-5元','5-10元','10-20元','20-30元','30-50元','50-100元','100-300元','300元以上']
v['价带']=pd.cut(v.price,bins=bins,labels=labels,right=False)
pb=[]
for lab,d in v.groupby('价带',observed=False):
    if len(d)==0: continue
    pb.append({'价带':lab,'商品数':len(d),'商品占比':S(len(d)/len(v)*100),'销量中位':S(d.sales.median()),
      '销量合计':int(d.sales.sum()),'销量占比':S(d.sales.sum()/v.sales.sum()*100),'万单商品数':int((d.sales>=10000).sum()),
      '万单率':S((d.sales>=10000).mean()*100),'店铺粉丝中位':S(d.fans.median()),'估算GMV万':S(d.gmv.sum()/1e4)})
out['价带']=pb
# 形态
fm=[]
for f,d in v.groupby('fmt'):
    fm.append({'形态':f,'商品数':len(d),'价格中位':S(d.price.median()),'价格p90':S(d.price.quantile(.9)),'销量中位':S(d.sales.median()),'销量合计':int(d.sales.sum())})
out['形态']=sorted(fm,key=lambda x:-x['商品数'])
# 帕累托
s=v.sales.dropna().sort_values(ascending=False).values
tot=s.sum(); par={}
for p in [0.01,0.05,0.1,0.2,0.5]:
    k=max(1,int(len(s)*p)); par[f'Top{int(p*100)}%']=S(s[:k].sum()/tot*100)
out['销量集中度']=par
# 店铺集中度
sh=v.groupby('shop').agg(n=('sales','size'),s=('sales','sum'),fans=('fans','median')).sort_values('s',ascending=False)
out['店铺集中度']={'店铺数':int(len(sh)),'CR10':S(sh.s.head(10).sum()/sh.s.sum()*100),'CR50':S(sh.s.head(50).sum()/sh.s.sum()*100),
 'CR100':S(sh.s.head(100).sum()/sh.s.sum()*100),'单店最多在售':int(sh.n.max()),'单店中位在售':S(sh.n.median()),
 'TOP10店铺':[{'店铺':i[:22],'在售':int(r.n),'已售':int(r.s),'粉丝中位':S(r.fans)} for i,r in sh.head(10).iterrows()]}
# 同款竞争
def norm(t):
    t=re.sub(r'[【\[（(].*?[】\]）)]','',t)
    t=re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9]','',t)
    return t[:24]
v['nname']=v['name'].map(norm)
cg=v.groupby('nname').agg(n=('sales','size'),pmin=('price','min'),pmax=('price','max'),smax=('sales','max'),smin=('sales','min')).query('n>=2')
out['同款竞争']={'同款组数':int(len(cg)),'涉及商品数':int(cg.n.sum()),'占虚拟商品比':S(cg.n.sum()/len(v)*100),
 '组内价差倍数中位':S((cg.pmax/cg.pmin.replace(0,np.nan)).median()),'组内销量最高/最低比中位':S((cg.smax/cg.smin.replace(0,np.nan)).median()),
 '最多店在售组':int(cg.n.max()),
 '例子':[{'款':i,'在售':int(r.n),'价':f"{r.pmin:.2f}-{r.pmax:.2f}",'销量':f"{int(r.smin)}-{int(r.smax)}"} for i,r in cg.sort_values('n',ascending=False).head(8).iterrows()]}
# 粉丝分层
def fanband(f):
    if pd.isna(f): return '未知'
    if f<1000: return '素人<1000'
    if f<10000: return '尾部1千-1万'
    if f<100000: return '腰部1-10万'
    return '头部>10万'
v['粉层']=v.fans.map(fanband)
fb=[]
for k,d in v.groupby('粉层'):
    fb.append({'粉丝层':k,'商品数':len(d),'占比':S(len(d)/len(v)*100),'销量中位':S(d.sales.median()),'销量合计占比':S(d.sales.sum()/v.sales.sum()*100),
      '万单商品数':int((d.sales>=10000).sum()),'万单率':S((d.sales>=10000).mean()*100),'价格中位':S(d.price.median())})
out['粉丝分层']=sorted(fb,key=lambda x:-x['商品数'])
# 素人爆款
hot=v[(v.fans<1000)&(v.sales>=5000)]
out['素人爆款']={'件数':int(len(hot)),'占素人商品比':S(len(hot)/max(1,(v.fans<1000).sum())*100),
 '例':[{'名':r['name'][:34],'价':S(r.price),'已售':int(r.sales),'粉':int(r.fans),'赛道':r.stage} for _,r in hot.nlargest(10,'sales').iterrows()]}
# 日增
gr=v[v.growth>0]
out['日增']={'有日增商品数':int(len(gr)),'日增中位':S(gr.growth.median()),'日增合计':S(gr.growth.sum()),
 'TOP15':[{'名':r['name'][:32],'已售':int(r.sales),'日增':S(r.growth),'价':S(r.price)} for _,r in gr.nlargest(15,'growth').iterrows()]}
# 全站TOP30
out['全站TOP30']=[{'名':r['name'][:38],'价':S(r.price),'已售':int(r.sales),'粉':int(r.fans) if pd.notna(r.fans) else None,'赛道':r.stage} for _,r in v.nlargest(30,'sales').iterrows()]
# 特征占比
feat={'含电子版/电子档':r'电子版|电子档|电子资料|电子','含可打印':r'可打印|打印','含含答案':r'含答案|带答案|附答案|有答案',
 '含自动发货':r'自动发货|秒发|自动秒发|秒发货','含网盘':r'网盘|百度云|夸克','含不可编辑':r'不可编辑|不可修改',
 '含2026秋/25秋':r'2026|2025|26秋|25秋|26版|25版','含2027/26版':r'2027|27版|27届|26版','含教材版本':r'人教|部编|统编|苏教|苏科|北师大|北师|外研|沪教|牛津|译林|冀教|湘教|鲁科|浙教|华师大|青岛|西师|鄂教|科粤|商务星球|沪科|岳麓|长春版|教科版|岭南版|河大版|科学版',
 '含更新承诺':r'更新|持续|日更|邮寄更新','含一对一/陪跑':r'一对一|1对1|陪跑|答疑|批改','含1元以下':r''}
fp={}
for k,pat in feat.items():
    if not pat: continue
    fp[k]=S(v['name'].str.contains(pat,case=False,regex=True).mean()*100)
out['标题特征占比%']=fp
# 各赛道 TOP10 细节 存表
rows=[]
for st,d in v.groupby('stage'):
    for _,r in d.nlargest(10,'sales').iterrows():
        rows.append({'赛道':st,'商品名':r['name'],'价格':r.price,'已售':r.sales,'店铺':r['shop'],'粉丝':r.fans,'形态':r.fmt,'日增':r.growth})
pd.DataFrame(rows).to_csv('赛道TOP10.csv',index=False,encoding='utf-8-sig')
json.dump(out,open('stats.json','w'),ensure_ascii=False,indent=1)
v.to_pickle('labeled_v.pkl')
print(json.dumps({k:out[k] for k in ['总览','销量集中度','店铺集中度','同款竞争','日增','标题特征占比%']},ensure_ascii=False,indent=1)[:3500])
