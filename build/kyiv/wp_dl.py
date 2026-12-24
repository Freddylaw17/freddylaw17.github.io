import rasterio,numpy as np,os
from rasterio.windows import from_bounds
os.environ['GDAL_HTTP_UNSAFESSL']='NO'
B='https://data.worldpop.org/GIS/'
L={'pop2015':'Population/Global_2015_2030/R2025A/2015/UKR/v1/100m/constrained/ukr_pop_2015_CN_100m_R2025A_v1.tif',
   'pop2025':'Population/Global_2015_2030/R2025A/2025/UKR/v1/100m/constrained/ukr_pop_2025_CN_100m_R2025A_v1.tif'}
for a in ['00','01','05','10','65','70','75','80','85','90']:
    L['t'+a]=f'AgeSex_structures/Global_2015_2030/R2025A/2025/UKR/v1/100m/constrained/ukr_t_{a}_2025_CN_100m_R2025A_v1.tif'
out={}
for k,p in L.items():
    os.system(f'curl -s -m 900 -o /tmp/ky/raw/tmp.tif {B+p}')
    with rasterio.open('/tmp/ky/raw/tmp.tif') as r:
        w=from_bounds(30.22,50.20,30.85,50.60,r.transform);a=r.read(1,window=w).astype('float32');a[a<0]=0
        out[k]=a;T=r.window_transform(w)
        print(k,a.shape,a.sum(),flush=True)
np.savez_compressed('/tmp/ky/raw/wp.npz',**out,transform=np.array(T)[:6])
