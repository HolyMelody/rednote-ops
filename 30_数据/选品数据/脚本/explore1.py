import json, pandas as pd, numpy as np
rows=json.load(open('数据/llf_goods_all.json'))
cols=['name','cate','shop','price','sales','fans','shop_sales','shop_growth','growth','prec','pid']
df=pd.DataFrame(rows,columns=cols)
print(df.shape)
for c in ['price','sales','fans','shop_sales','shop_growth','growth']:
    s=pd.to_numeric(df[c],errors='coerce')
    print(c, 'null',s.isna().sum(), 'zero',(s==0).sum(), 'min',s.min(),'med',s.median(),'max',s.max())
print(df['prec'].value_counts(dropna=False))
print(df['cate'].value_counts(dropna=False))
print(df['name'].str.len().describe())
print(df['name'].head(40).tolist())
