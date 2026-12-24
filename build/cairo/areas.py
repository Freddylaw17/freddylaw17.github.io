# Greater Cairo shiakhas (CAPMAS units via OCHA COD-AB admin3, 2024) grouped by qism (police district, admin2);
# WorldPop R2025A 2020/2025 residents and Meta Relative Wealth Index per shiakha.
import json,numpy as np,rasterio,rasterio.features,csv,collections,sys
sys.path.insert(0,'/tmp/cai/build')
from ar import tr
from shapely.geometry import mapping,shape
R='/tmp/cai/raw/';W='/tmp/cai/work/'
QN={'101':'El Tebbin','102':'Helwan','103':'El Maasara','104':'15th of May','105':'Tura','106':'Maadi','107':'El Basatin','108':'Dar El Salam','109':'Old Cairo (Masr El Qadima)','110':'El Sayeda Zeinab','111':'El Khalifa','112':'El Mokattam','113':'Manshiyet Nasser','114':'El Darb El Ahmar','115':'El Muski','116':'Abdeen','117':'Qasr El Nil','118':'Zamalek','119':'Bulaq','120':'El Azbakiya','121':'Bab El Shaariya','122':'El Gamaliya','123':'El Daher','124':'El Wayli','125':'Hadayek El Qubba','126':'El Sharabiya','127':'Shubra','128':'Rod El Farag','129':'El Sahel','130':'El Zawya El Hamra','131':'El Amiriya','132':'El Zeitoun','133':'El Matariya','134':'Ein Shams','135':'El Marg','136':'El Salam 1','137':'El Salam 2','138':'El Nozha','139':'Heliopolis (Masr El Gedida)','140':'Nasr City 1','141':'Nasr City 2','142':'New Cairo 1','143':'New Cairo 2','144':'New Cairo 3','145':'El Shorouk','146':'Badr',
 '1410':'Shubra El Kheima 1','1411':'Shubra El Kheima 2','1412':'El Khusus','1416':'El Obour','2101':'Imbaba','2102':'El Agouza','2103':'Dokki','2104':'Giza','2105':'Bulaq El Dakrour','2106':'El Omraniya','2107':'El Talbiya','2108':'El Haram','2109':'Abu El Nomros','2117':'El Warraq','2119':'Sheikh Zayed','2120':'6th of October 1','2121':'6th of October 2','2123':'6th of October 3'}
GOV={'Cairo':'Cairo','Giza':'Giza','Qalyubia':'Qalyubia'}
F=[]
for f in json.load(open(W+'sel3.json'))['features']:
    p=f['properties'];g=shape(f['geometry']).buffer(0)
    an=p['adm3_name'].replace('\xa0',' ').strip()
    en=tr(an) or tr(an.replace('شياخه',''))
    if not en: en='Sheyakha '+p['adm3_srcid'][-2:]
    F.append(dict(id='s'+p['adm3_srcid'],na=an,en=en,q=QN[p['adm2_srcid']],qs=p['adm2_srcid'],gov=GOV[p['adm1_name']],km2=g.area*111320*96500/1e6,g=g))
# make English names unique inside a qism
c=collections.Counter((f['q'],f['en']) for f in F)
for f in F:
    if c[(f['q'],f['en'])]>1: f['en']+=' ('+f['id'][-2:]+')'
print(len(F))
def zon(path):
    with rasterio.open(path) as src:
        out=[]
        for f in F:
            win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
            a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0
            m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,src.window_transform(win),invert=True,all_touched=False)
            out.append(float(a[m].sum()))
        return out
p25=zon(R+'wp2025.tif');p20=zon(R+'wp2020.tif')
print('pop 2025',round(sum(p25)),'2020',round(sum(p20)))
rw=[(float(x['latitude']),float(x['longitude']),float(x['rwi'])) for x in csv.DictReader(open(R+'rwi.csv')) if 29.6<float(x['latitude'])<30.45 and 30.6<float(x['longitude'])<32.0]
from scipy.spatial import cKDTree
RT=cKDTree(np.array([(a,b) for a,b,_ in rw]));RV=np.array([v for *_,v in rw]);print('rwi tiles',len(rw))
with rasterio.open(R+'wp2025.tif') as src:
    for f,a25,a20 in zip(F,p25,p20):
        win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
        a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0;tr_=src.window_transform(win)
        m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,tr_,invert=True)
        ii,jj=np.nonzero(m&(a>0))
        if len(ii):
            xs,ys=rasterio.transform.xy(tr_,ii,jj);_,k=RT.query(np.c_[ys,xs]);w=a[ii,jj];f['rwi']=float((RV[k]*w).sum()/w.sum())
        else:
            p=f['g'].representative_point();_,k=RT.query([p.y,p.x]);f['rwi']=float(RV[k])
        f['p25']=a25;f['p20']=a20
fc=dict(type='FeatureCollection',features=[dict(type='Feature',properties={k:v for k,v in f.items() if k!='g'},geometry=mapping(f['g'].simplify(0.00004,preserve_topology=True))) for f in F])
json.dump(fc,open(W+'areas.json','w'),ensure_ascii=False)
L=collections.defaultdict(float)
for f in F: L[f['gov']]+=f['p25']
print(dict(L))
print('under 1000 residents',sum(1 for f in F if f['p25']<1000))
import random;random.seed(2)
for f in random.sample(F,15): print(f['na'],'->',f['en'],'|',f['q'],round(f['p25']))
