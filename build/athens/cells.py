import pandas as pd,geopandas as gpd,numpy as np,math
W='/tmp/at/'
pts=pd.read_pickle(W+'pts.pkl')
KX=math.cos(math.radians(38.0));pts['gx']=(pts.lo*111320*KX//50).astype(int);pts['gy']=(pts.la*111200//50).astype(int)
c=pts.groupby(['uid','gx','gy']).agg(la=('la','mean'),lo=('lo','mean'),res=('r21s','sum')).reset_index().rename(columns={'uid':'id'})
c=c[c.res>0];c.to_pickle(W+'cells.pkl');print('squares',len(c),round(c.res.sum()))
