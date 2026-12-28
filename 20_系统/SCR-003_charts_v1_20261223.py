# -*- coding: utf-8 -*-
import json,re,pandas as pd,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fp='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
fm.fontManager.addfont(fp)
plt.rcParams['font.family']='Noto Sans CJK SC'
plt.rcParams['axes.unicode_minus']=False
plt.rcParams['figure.dpi']=160
plt.rcParams['savefig.dpi']=160
plt.rcParams['axes.edgecolor']='#d8d5cf'
plt.rcParams['axes.labelcolor']='#3a3a38'
plt.rcParams['xtick.color']='#5a5a56'; plt.rcParams['ytick.color']='#5a5a56'
plt.rcParams['text.color']='#2a2a28'
INK='#2a2a28'; ACC='#b5442c'; ACC2='#2f6b6a'; GREY='#b9b4aa'; PAPER='#fbf9f4'
def style(ax):
    ax.set_facecolor(PAPER)
    for s in ['top','right']: ax.spines[s].set_visible(False)
    ax.grid(axis='y',color='#e6e2d8',lw=.8)
    ax.set_axisbelow(True)
v=pd.read_pickle('labeled_v.pkl')
o=json.load(open('stats.json'))
def save(fig,name):
    fig.patch.set_facecolor(PAPER)
    fig.tight_layout()
    fig.savefig(f'图/{name}.png',facecolor=PAPER,bbox_inches='tight')
    plt.close(fig)
    print('ok',name)

# 1 价带：商品数 vs 估算GMV
pb=o['价带']; labs=[r['价带'] for r in pb]
x=np.arange(len(pb)); n=[r['商品数'] for r in pb]; gmv=[r['估算GMV万'] for r in pb]
fig,ax=plt.subplots(figsize=(10,4.6)); style(ax)
ax.bar(x-.2,n,width=.4,color=GREY,label='在售商品数')
ax.set_ylabel('在售商品数'); ax.set_xticks(x); ax.set_xticklabels(labs,rotation=35,ha='right',fontsize=9)
ax2=ax.twinx(); ax2.bar(x+.2,gmv,width=.4,color=ACC,label='估算GMV（万元）'); ax2.set_ylabel('估算GMV（万元）')
for s in ['top']: ax2.spines[s].set_visible(False)
ax.set_title('价带错位：41% 的商品挤在 5–10 元，但 GMV 最厚的带子在 100 元以上',fontsize=12,loc='left',pad=12)
h1,l1=ax.get_legend_handles_labels(); h2,l2=ax2.get_legend_handles_labels()
ax.legend(h1+h2,l1+l2,frameon=False,loc='upper left',fontsize=9)
save(fig,'01价带与GMV')

# 2 单件平均GMV
avg=[r['估算GMV万']*1e4/r['商品数'] for r in pb]
fig,ax=plt.subplots(figsize=(10,4.2)); style(ax)
bars=ax.bar(x,avg,color=[ACC if a>50000 else ACC2 for a in avg])
ax.set_yscale('log'); ax.set_ylabel('每件商品平均产出（元，对数）')
ax.set_xticks(x); ax.set_xticklabels(labs,rotation=35,ha='right',fontsize=9)
for xi,a in zip(x,avg): ax.text(xi,a*1.12,f'{a/1e4:.1f}万' if a>=1e4 else f'{a:.0f}',ha='center',fontsize=8.5,color=INK)
ax.set_title('单件产出：一条 200 元的资料，等于 40 条 9.9 元的资料',fontsize=12,loc='left',pad=12)
ax.grid(axis='y',color='#e6e2d8',lw=.8,which='both')
save(fig,'02单件产出')

# 3 各赛道商品数
st=[r for r in o['赛道'] if r['商品数']>=100]
st=sorted(st,key=lambda r:r['商品数'])
fig,ax=plt.subplots(figsize=(9,5.2)); style(ax)
ax.barh([r['赛道'] for r in st],[r['商品数'] for r in st],color=ACC2,height=.62)
for i,r in enumerate(st):
    ax.text(r['商品数']+120,i,f"{r['商品数']}（{r['商品占比']:.1f}%）",va='center',fontsize=9,color=INK)
ax.set_xlabel('在售商品数'); ax.set_xlim(0,max(r['商品数'] for r in st)*1.28)
ax.set_title('供给结构：K12 三个学段吃掉 54%，考公考研只有 3.8%',fontsize=12,loc='left',pad=12)
ax.grid(axis='y',visible=False); ax.grid(axis='x',color='#e6e2d8',lw=.8)
save(fig,'03赛道供给')

# 4 价格-销量-产出气泡
fig,ax=plt.subplots(figsize=(8.6,5.6)); style(ax)
for r in st:
    s=max(60,r['估算GMV万']/60)
    ax.scatter(r['价格中位'],max(r['销量中位'],1),s=s,color=ACC,alpha=.55,edgecolor='white',lw=1.2)
    ax.annotate(r['赛道'],(r['价格中位'],max(r['销量中位'],1)),textcoords='offset points',xytext=(0,12),ha='center',fontsize=9)
ax.set_xlabel('价格中位数（元）'); ax.set_ylabel('销量中位数（单）')
ax.set_ylim(0,420)
ax.set_title('客单越高，中位销量并不更低；考公是唯一的“高价+低量”孤岛',fontsize=12,loc='left',pad=12)
ax.text(.99,.02,'气泡大小＝该赛道估算GMV',transform=ax.transAxes,ha='right',fontsize=8.5,color='#7a7a74')
save(fig,'04赛道气泡')

# 5 帕累托
s=v.sales.dropna().sort_values(ascending=False).values
cum=np.cumsum(s)/s.sum()*100
pct=np.arange(1,len(s)+1)/len(s)*100
fig,ax=plt.subplots(figsize=(8.6,4.6)); style(ax)
ax.plot(pct,cum,color=ACC,lw=2.2)
ax.fill_between(pct,cum,color=ACC,alpha=.10)
for p in [1,5,10,20,50]:
    y=cum[int(len(s)*p/100)-1]
    ax.plot([p,p],[0,y],color=GREY,ls=':',lw=1); ax.plot([0,p],[y,y],color=GREY,ls=':',lw=1)
    ax.annotate(f'前{p}%商品\n= {y:.1f}%销量',(p,y),textcoords='offset points',xytext=(10,6),fontsize=8.5,color=INK)
ax.set_xlim(0,100); ax.set_ylim(0,101); ax.set_xlabel('商品按销量排序的累计占比（%）'); ax.set_ylabel('累计销量占比（%）')
ax.set_title('销量长尾：前 1% 的商品拿走 22.7%，一半商品几乎不贡献',fontsize=12,loc='left',pad=12)
save(fig,'05销量帕累托')

# 6 价格分布 log
p=v.price[v.price>0]
fig,ax=plt.subplots(figsize=(9,4.2)); style(ax)
ax.hist(p,bins=np.logspace(np.log10(.5),np.log10(2000),60),color=ACC2,alpha=.85)
ax.set_xscale('log'); ax.set_xlabel('价格（元，对数刻度）'); ax.set_ylabel('商品数')
for val,lab in [(0.99,'0.99'),(3.9,'3.9'),(9.9,'9.9'),(19.9,'19.9'),(29.9,'29.9'),(49.9,'49.9'),(99,'99')]:
    ax.axvline(val,color=ACC,ls=':',lw=.9); ax.text(val,ax.get_ylim()[1]*.93,lab,rotation=90,fontsize=7.5,ha='right',color=ACC)
ax.set_title('价格不是一个连续谱，而是被 .9 尾数钉死的几个钉子',fontsize=12,loc='left',pad=12)
save(fig,'06价格分布')

# 7 粉丝分层 × 万单率
fb=[r for r in o['粉丝分层'] if r['粉丝层']!='未知']
labs2=[r['粉丝层'] for r in fb]
fig,ax=plt.subplots(figsize=(8.6,4.2)); style(ax)
x2=np.arange(len(fb))
ax.bar(x2-.2,[r['占比'] for r in fb],width=.4,color=GREY,label='商品数占比%')
ax2=ax.twinx(); ax2.bar(x2+.2,[r['万单率'] for r in fb],width=.4,color=ACC,label='万单率%')
ax.set_xticks(x2); ax.set_xticklabels(labs2,fontsize=9.5); ax.set_ylabel('商品数占比（%）'); ax2.set_ylabel('万单率（%）')
for s in ['top']: ax2.spines[s].set_visible(False)
for xi,r in zip(x2,fb): ax2.text(xi+.2,r['万单率']+.15,f"{r['万单率']:.2f}%",ha='center',fontsize=8.5,color=ACC)
h1,l1=ax.get_legend_handles_labels(); h2,l2=ax2.get_legend_handles_labels(); ax.legend(h1+h2,l1+l2,frameon=False,loc='upper left',fontsize=9)
ax.set_title('粉丝不是门槛：7 成商品来自 1 千–1 万粉的尾部账号',fontsize=12,loc='left',pad=12)
save(fig,'07粉丝分层')

# 8 粉丝-销量散点
d=v[(v.fans>0)&(v.sales>0)].copy()
d['fx']=np.log10(d.fans); d['sy']=np.log10(d.sales)
fig,ax=plt.subplots(figsize=(8.6,5.4)); style(ax)
ax.scatter(d.fx,d.sy,s=4,alpha=.16,color=ACC2,edgecolor='none')
ax.axhline(np.log10(10000),color=ACC,ls='--',lw=1); ax.text(2.1,np.log10(10000)+.06,'万单线',color=ACC,fontsize=8.5)
ax.set_xticks([0,1,2,3,4,5,6]); ax.set_xticklabels(['1','10','100','1千','1万','10万','100万'])
ax.set_yticks([0,1,2,3]); ax.set_yticklabels(['1','10','100','1千']); ax.set_ylim(0,5.3)
ax.set_xlabel('店铺粉丝数（对数）'); ax.set_ylabel('商品累计销量（对数）')
from scipy.stats import spearmanr
rho=spearmanr(d.fans,d.sales).statistic
ax.set_title(f'粉丝×销量只有弱相关（Spearman ρ={rho:.2f}）：大字在右下，小字在左下',fontsize=12,loc='left',pad=12)
save(fig,'08粉丝销量散点')
print('spearman',round(rho,3))

# 9 店铺累计集中度
sh=v.groupby('shop').sales.sum().sort_values(ascending=False)
cs=np.cumsum(sh.values)/sh.sum()*100; pn=np.arange(1,len(sh)+1)/len(sh)*100
fig,ax=plt.subplots(figsize=(8.6,4.4)); style(ax)
ax.plot(pn,cs,color=ACC,lw=2.2); ax.fill_between(pn,cs,color=ACC,alpha=.1)
ax.plot([0,100],[0,100],color=GREY,ls='--',lw=1)
for k in [10,50,100,500]:
    ax.annotate(f'前{k}家店 = {cs[k-1]:.1f}%',(pn[k-1],cs[k-1]),textcoords='offset points',xytext=(8,-2),fontsize=8.5)
ax.set_xlabel('店铺按销量排序的累计占比（%）'); ax.set_ylabel('累计销量占比（%）')
ax.set_title('8,795 家店、单店中位只挂 2 件：这门生意没有寡头',fontsize=12,loc='left',pad=12)
save(fig,'09店铺集中度')

# 10 同款竞争
cg=v.copy()
def norm(t):
    t=re.sub(r'[【\[（(].*?[】\]）)]','',t); t=re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9]','',t); return t[:24]
cg['nn']=cg['name'].map(norm)
g=cg.groupby('nn').size(); g=g[g>=2]
fig,ax=plt.subplots(figsize=(8,3.8)); style(ax)
cnt=g.value_counts().sort_index()
ax.bar(cnt.index.astype(str),cnt.values,color=ACC2)
for i,(k,val) in enumerate(cnt.items()): ax.text(i,val+4,str(val),ha='center',fontsize=9)
ax.set_xlabel('同一款被几家店在卖（按标题归一化）'); ax.set_ylabel('款数')
ax.set_title('搬运并不普遍：2.8% 的商品出现同款，且大多数只有 2 家在卖',fontsize=12,loc='left',pad=12)
save(fig,'10同款竞争')

# 11 日增TOP
gr=v[v.growth>0].nlargest(12,'growth')
fig,ax=plt.subplots(figsize=(9.6,5)); style(ax)
lab=[r['name'][:26]+'…' for _,r in gr.iterrows()][::-1]
ax.barh(lab,gr.growth.values[::-1],color=ACC,height=.62)
for i,val in enumerate(gr.growth.values[::-1]): ax.text(val+2,i,f'+{val:.0f}/天',va='center',fontsize=8.5)
ax.set_xlabel('折算日增（单/天）'); ax.set_xlim(0,gr.growth.max()*1.18)
ax.grid(axis='y',visible=False); ax.grid(axis='x',color='#e6e2d8',lw=.8)
ax.set_title('在涨的是什么：PPT 模板、时政冲刺、期末专项、心理测评',fontsize=12,loc='left',pad=12)
save(fig,'11日增榜')

# 12 标题特征
fp=o['标题特征占比%']
ks=sorted(fp,key=lambda k:fp[k])
fig,ax=plt.subplots(figsize=(8.8,4.4)); style(ax)
ax.barh(ks,[fp[k] for k in ks],color=ACC2,height=.6)
for i,k in enumerate(ks): ax.text(fp[k]+.4,i,f'{fp[k]:.1f}%',va='center',fontsize=9)
ax.set_xlabel('含该特征的标题占比（%）'); ax.set_xlim(0,max(fp.values())*1.25)
ax.grid(axis='y',visible=False); ax.grid(axis='x',color='#e6e2d8',lw=.8)
ax.set_title('标题里写什么：25% 标注教材版本，20% 标注年份，只有 3.6% 敢写“含答案”',fontsize=12,loc='left',pad=12)
save(fig,'12标题特征')
