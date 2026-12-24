# 169 khwaeng (HDX COD-AB 2022) with WorldPop R2025A constrained 100 m residents for 2015, 2025, 2030; residents points for access.
import json,numpy as np,rasterio,rasterio.mask
from shapely.geometry import shape,mapping
A=json.load(open('work/bkk_adm3.geojson'))['features']
out=[];P=[]
srcs={y:rasterio.open('raw/wp%d.tif'%y) for y in (2015,2025,2030)}
for f in A:
    g=shape(f['geometry']);p=f['properties'];r={}
    for y,s in srcs.items():
        arr,tr=rasterio.mask.mask(s,[mapping(g)],crop=True,all_touched=False,nodata=0)
        a=arr[0].astype('float64');a[a<0]=0;r[y]=float(a.sum())
        if y==2025:
            ii,jj=np.nonzero(a>0)
            for i,j in zip(ii,jj):
                x,yy=tr*(j+.5,i+.5);P.append((yy,x,a[i,j],p['adm3_pcode']))
    km2=p['area_sqkm']
    out.append(dict(type='Feature',geometry=f['geometry'],properties=dict(id=p['adm3_pcode'],src=p['adm3_srcid'],n=p['adm3_name'],nth=p['adm3_name1'],b=p['adm2_name'],bth=p['adm2_name1'],bid=p['adm2_pcode'],km2=km2,p15=r[2015],p25=r[2025],p30=r[2030])))
tot={y:sum(o['properties']['p%d'%(y%100)] for o in out) for y in (2015,2025,2030)}
print(tot,len(P))
json.dump(dict(type='FeatureCollection',features=out),open('work/areas.json','w'))
np.save('work/pop_pts_raw.npy',np.array([(a,b,c) for a,b,c,_ in P]));json.dump([d for *_,d in P],open('work/pop_pts_ids.json','w'))
