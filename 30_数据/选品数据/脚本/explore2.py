import json, pandas as pd, numpy as np, re
rows=json.load(open('数据/llf_goods_all.json'))
df=pd.DataFrame(rows,columns=['name','cate','shop','price','sales','fans','shop_sales','shop_growth','growth','prec','pid'])
df['price']=pd.to_numeric(df['price'],errors='coerce'); df['sales']=pd.to_numeric(df['sales'],errors='coerce')
df['fans']=pd.to_numeric(df['fans'],errors='coerce')
print('=== TOP60 by sales ===')
for i,r in df.sort_values('sales',ascending=False).head(60).iterrows():
    print(f"{r['sales']:>8.0f} | {r['price']:>7.2f} | {r['cate']} | {r['name'][:60]}")
print()
print('=== TOP30 by price ===')
for i,r in df.sort_values('price',ascending=False).head(30).iterrows():
    print(f"{r['price']:>9.2f} | {r['sales']:>7.0f} | {r['name'][:60]}")
print()
rs=df.sample(100,random_state=7)
print('=== RANDOM100 ===')
for i,r in rs.iterrows():
    print(f"{r['sales']:>7.0f} | {r['price']:>6.2f} | {str(r['cate']):5} | {r['name'][:55]}")
