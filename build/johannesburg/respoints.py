# Residents placed for the walking analysis: each Kontur 400 m hexagon's 2022 estimate (already cut by ward) is shared
# equally over the OpenStreetMap walking-network nodes inside that hexagon piece (homes sit along streets), pooled to 50 m squares.
# A hexagon piece with no network node keeps one point at its centre.
import numpy as np,pandas as pd,h3,math,json
W='/tmp/jhb/'
H=pd.read_pickle(W+'work/hex.pkl');H=H[H.p22>0.5]
N=np.load(W+'net/nodes.npy')
cell=np.array([h3.latlng_to_cell(a,b,8) for a,b in N])
df=pd.DataFrame({'h3':cell,'la':N[:,0],'lo':N[:,1]})
cnt=df.groupby('h3').size()
# a hex can be split over several wards: give each piece the nodes of the hex in proportion (use all hex nodes, weight by piece share)
rows=[]
g=df.groupby('h3')
for r in H.itertuples():
    if r.h3 in cnt.index:
        nd=g.get_group(r.h3);w=r.p22/len(nd)
        rows.append(pd.DataFrame({'ED':r.WardID,'la':nd.la.values,'lo':nd.lo.values,'res':w}))
    else: rows.append(pd.DataFrame({'ED':[r.WardID],'la':[r.la],'lo':[r.lo],'res':[r.p22]}))
c=pd.concat(rows,ignore_index=True)
KX=math.cos(math.radians(26.2));c['gx']=(c.lo*111320*KX//50).astype(int);c['gy']=(c.la*111200//50).astype(int)
c=c.groupby(['ED','gx','gy']).agg(la=('la','mean'),lo=('lo','mean'),res=('res','sum')).reset_index()
print('squares',len(c),'pop',round(c.res.sum()))
c.rename(columns={'ED':'ED_GUID'}).to_pickle(W+'work/cells.pkl')
