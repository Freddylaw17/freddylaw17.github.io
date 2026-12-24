# Population points (2021 mesh blocks, scaled to 2025 SA2 totals) and the walk network as arrays.
import geopandas as gpd,openpyxl,numpy as np,pickle,json
W='/tmp/syd/work/'
mb=gpd.read_file(W+'mb/MB_2021_AUST_GDA2020.shp',columns=['MB_CODE21','SA2_CODE21','GCC_CODE21'],where="GCC_CODE21='1GSYD'")
wb=openpyxl.load_workbook('/tmp/syd/raw/mbcounts.xlsx',read_only=True)
cnt={}
for s in ('Table 1','Table 1.1'):
    for r in wb[s].iter_rows(values_only=True):
        if r and isinstance(r[4],(int,float)) and r[0] and str(r[0]).isdigit(): cnt[str(r[0])]=r[4]
mb['p']=mb.MB_CODE21.map(cnt).fillna(0)
mb=mb[mb.p>0]
pt=mb.to_crs(3308).geometry.representative_point().to_crs(4326)
A={f['properties']['id']:f['properties']['m0'] for f in json.load(open(W+'areas.json'))['features']}
s21=mb.groupby('SA2_CODE21').p.sum()
f=mb.SA2_CODE21.map(lambda c:(A[c]['pop'] or 0)/s21[c] if s21[c] else 0)
P=np.c_[pt.y.values,pt.x.values,(mb.p*f).values]
np.save(W+'pop_pts.npy',P); np.save(W+'pop_sa2.npy',mb.SA2_CODE21.values.astype(str))
print('mesh blocks with people',len(P),'census sum',mb.p.sum(),'scaled',P[:,2].sum())
nodes,edges=pickle.load(open(W+'walk.pkl','rb'))
ids=np.fromiter(nodes.keys(),dtype=np.int64); ix={k:i for i,k in enumerate(ids)}
N=np.array([nodes[k] for k in ids])
E=np.array([(ix[a],ix[b],d) for a,b,d in edges])
np.save(W+'nodes.npy',N); np.save(W+'edges.npy',E); print('net',N.shape,E.shape)
