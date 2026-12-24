# Kampala (KCCA) parishes: UBOS 2016 parish boundaries (98), grouped in 5 divisions.
# Residents 2024 = WorldPop R2025A 2024 constrained 100 m grid, scaled so each division adds up to its UBOS NPHC 2024 total.
# Rates by parish from UBOS NPHC 2024 parish tables (statistics.ubos.org/nphc), matched by name.
# Growth 2015-2024 = WorldPop R2025A 2015 vs 2024 (modelled, census 2014 parish table not reachable).
import json,re,numpy as np,geopandas as gpd,rasterio
from rasterio.windows import from_bounds
from shapely import contains_xy
from shapely.geometry import Point
R='/tmp/kp/raw/'
p=gpd.read_file(R+'ub18/UGANDA BOUNDARIES SHAPEFILES AS OF 17 08 2018/PARISHES_2016_UTM_36N.shp')
q=p[p.DName2016=='KAMPALA'].to_crs(4326).copy()
CITY=q.geometry.union_all().buffer(0)
print('area km2',round(CITY.area*111.32*110.57,1),len(q))
DIVN={'CENTRAL':'Central','KAWEMPE':'Kawempe','MAKINDYE':'Makindye','NAKAWA':'Nakawa','RUBAGA':'Rubaga'}
DIVPOP={'Central':81658,'Kawempe':390170,'Makindye':486762,'Nakawa':428732,'Rubaga':410400}
U=json.load(open(R+'ubos2024_parish.json'))
def k(s): return re.sub(r'[^A-Z0-9]','',s.upper())
ALIAS={'CIVICCENTER':['CIVICCENTRE'],'NAKIVUBOSHAURIYAKO':['NAKIVUBO'],'KAZO':['KAZOANGOLA'],'KIKAAYA':['KIKAYA'],
 'MAKEREREUNIVERSITY':['MUKMULUKAI','MUKMULUKAII','MUKMULUKAIII','MUKMULUKAIV'],'KANSANGAMUYENGA':['KANSANGA','MUYENGA'],
 'NSAMBYARAILWAY':['NSAMBYARAILWAYS'],'BUGOLOBI':['BUGOLOOBI'],'NAKAWAINSTITUTION':['NAKAWAINSTITUTIONS'],
 'NAJJANANKUBII':['NAJJANANKUMBII'],'NAJJANANKUBIII':['NAJJANANKUMBIII'],'NANKULABYE':['NAKULABYE'],'NATETE':['NATEETE']}
UK={(x['div'],k(x['name'])):x for x in U}
used=set()
def T(x,t,c):
    r=x['t'].get(t);return (r or {}).get(c) or 0
def rates(xs):
    if not xs: return {}
    S=lambda t,c:sum(T(x,t,c) for x in xs)
    hh=S('Water & Sanitation','total_households');pop=sum(x['total_popn'] for x in xs)
    o=dict(cen=pop,
      san=100*(S('Water & Sanitation','unimproved_sanitation')+S('Water & Sanitation','open_defecation'))/hh if hh else None,
      neet=100*S('Unemployment & NEET','neet_18_30_number')/S('Age Groups','age_18_30') if S('Age Groups','age_18_30') else None,
      u18=100*S('Age Groups','age_0_17')/pop if pop else None,
      o60=100*S('Age Groups','age_60_plus')/pop if pop else None,
      hpop=100*S('Household Size','household_population')/pop if pop else None,
      hhs=S('Household Size','household_population')/S('Household Size','households') if S('Household Size','households') else None)
    return o
A=[]
for _,r in q.iterrows():
    dv=DIVN[r.SName2016];kk=k(r.PName2016);keys=ALIAS.get(kk,[kk])
    xs=[UK[(dv,x)] for x in keys if (dv,x) in UK]
    for x in xs: used.add((dv,k(x['name'])))
    nm=re.sub(r'\b(I{1,3}|Iv)\b',lambda m:m.group(0).upper(),r.PName2016.title().replace(' Iii',' III').replace(' Ii',' II').replace(' Iv',' IV'))
    nm={'Kansanga-Muyenga':'Kansanga-Muyenga','Upk':'UPK','Nakivubo Shauriyako':'Nakivubo Shauriyako','Civic Center':'Civic Centre'}.get(nm,nm)
    if len(xs)==1 and kk not in ('NANKULABYE','NAKIVUBOSHAURIYAKO'): nm=xs[0]['name'].title()
    nm=re.sub(r'\b(Iv|Iii|Ii|I)\b',lambda m:m.group(0).upper(),nm).replace('Upk','UPK')
    A.append(dict(id='KLA%02d'%(len(A)+1),name=nm,b=dv,g=r.geometry.buffer(0),cn=[x['name'].title() for x in xs],**rates(xs)))
miss=[(x['div'],x['name'],x['total_popn']) for x in U if (x['div'],k(x['name'])) not in used]
print('census parishes without a 2016 boundary',miss)
print('boundaries without a census parish',[(a['b'],a['name']) for a in A if not a['cn']])
# division rates for parishes with no census match
for a in A:
    if not a['cn']:
        a.update({kk:v for kk,v in rates([x for x in U if x['div']==a['b']]).items() if kk!='cen'});a['cen']=None;a['est']=1
def grid(y):
    r=rasterio.open(R+f'wp{y}.tif');minx,miny,maxx,maxy=CITY.bounds
    win=from_bounds(minx-0.01,miny-0.01,maxx+0.01,maxy+0.01,r.transform);a=r.read(1,window=win).astype(float);a[a<0]=0
    T_=r.window_transform(win);ys,xs=np.nonzero(a>0);vals=a[ys,xs];lon=T_.c+(xs+0.5)*T_.a;lat=T_.f+(ys+0.5)*T_.e
    m=contains_xy(CITY,lon,lat);return lon[m],lat[m],vals[m]
lon,lat,v24=grid(2024);lo15,la15,v15=grid(2015)
print('worldpop 2024 in city',round(v24.sum()),'2015',round(v15.sum()))
def assign(lon,lat):
    w=np.array([None]*len(lon),dtype=object)
    for a in A: w[contains_xy(a['g'],lon,lat)]=a['id']
    for i in np.where(w==None)[0]: w[i]=min(A,key=lambda a:a['g'].distance(Point(lon[i],lat[i])))['id']
    return w
w24=assign(lon,lat);w15=assign(lo15,la15)
DV={a['id']:a['b'] for a in A}
dv24=np.array([DV[x] for x in w24]);fac={d:DIVPOP[d]/v24[dv24==d].sum() for d in DIVPOP};print({d:round(f,3) for d,f in fac.items()})
P=v24*np.array([fac[d] for d in dv24])
for a in A:
    m=w24==a['id'];a['pop']=float(P[m].sum());a['wp24']=float(v24[m].sum());a['wp15']=float(v15[w15==a['id']].sum())
    a['chg']=100*(a['wp24']/a['wp15']-1) if a['wp15']>0 else None;a['km2']=a['g'].area*111.32*110.57
from scipy.stats import spearmanr
mm=[a for a in A if a['cen']]
print('spearman grid pop vs census parish',round(spearmanr([a['pop'] for a in mm],[a['cen'] for a in mm])[0],3))
for a in sorted(mm,key=lambda a:-abs(a['pop']-a['cen']))[:8]: print(' diff',a['b'],a['name'],round(a['pop']),a['cen'])
pts=[[round(float(la),6),round(float(lo),6),float(p),w] for la,lo,p,w in zip(lat,lon,P,w24) if p>0]
for a in A: a['geom']=a.pop('g').wkt
json.dump(A,open('/tmp/kp/areas.json','w'));json.dump(pts,open('/tmp/kp/respts.json','w'))
print(len(A),round(sum(a['pop'] for a in A)),len(pts))
