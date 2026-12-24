# Greater Accra Region: 29 districts (OpenStreetMap admin_level 6 boundaries, extract of 23 Dec 2026; the OCHA COD-AB outlines differ from the 2021 census districts in the west and centre).
# No open boundaries below district level exist, so the map uses equal hexagons: H3 resolution 7 (about 5.2 km²) clipped to each district.
# Hexagon pieces with under 1,000 residents are joined into one "Rest of <district>" area per district (shown, not ranked).
# Each hexagon is named after the OpenStreetMap place point (suburb, neighbourhood, town, village) nearest its middle; repeats numbered.
# Residents 2025: WorldPop R2025A 2025 constrained 100 m grid, scaled so each district adds up to its GSS 2021 census total times its
# modelled WorldPop growth 2021-2025 (about 8% everywhere). District rates (religion, poverty, age) from GSS StatsBank, 2021 PHC.
import json,re,collections,numpy as np,rasterio,h3
from rasterio.windows import from_bounds
from shapely import contains_xy
from shapely.geometry import shape,mapping,Point,Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
R='/tmp/acc/raw/'
from shapely import wkt as _wkt
_ADM=json.load(open('/tmp/acc/osm_adm6.json'))
_REGION=[_wkt.loads(g) for t,g in _ADM if t.get('admin_level')=='4' and t.get('name')=='Greater Accra Region'][0]
DS=[(t['name'].replace(' Sub Metropolitan District','').replace(' Municipal District','').replace(' Metropolitan District','').replace(' District',''),_wkt.loads(g)) for t,g in _ADM if t.get('admin_level')=='6' and _wkt.loads(g).representative_point().within(_REGION)]
CEN=json.load(open(R+'census2021.json'))
# COD district name -> GSS 2021 census name, and the short name shown on the map
CM={'Ada East':('Ada East','Ada East'),'Ada West':('Ada West','Ada West'),'Adenta':('Adentan Municipal','Adentan'),'Ashaiman':('Ashaiman Municipal','Ashaiman'),
'Ga Central':('Ga Central Municipal','Ga Central'),'Ga East':('Ga East Municipal','Ga East'),'Kpone-Katamanso':('Kpone Katamanso Municipal','Kpone Katamanso'),
'La-Dade-Kotopon':('La Dade-Kotopon Municipal','La Dade-Kotopon'),'La-Nkwantanang-Madina':('La Nkwantanang Madina Municipal','La Nkwantanang Madina'),
'Ningo-Prampram':('Ningo-Prampram','Ningo-Prampram'),'Shai-Osudoku':('Shai-Osudoku','Shai-Osudoku'),'Korle-Klottey':('Korle Klottey Municipal','Korle Klottey'),
'Ga South':('Ga South Municipal','Ga South'),'Ga West':('Ga West Municipal','Ga West'),'Ledzokuku':('Ledzokuku Municipal','Ledzokuku'),
'Tema':('Tema Metropolitan Area (TMA)','Tema Metropolitan'),'Weija-Gbawe':('Weija Gbawe Municipal','Weija-Gbawe'),'Ga North':('Ga North Municipal','Ga North'),
'Tema West':('Tema West Municipal','Tema West'),'Krowor':('Krowor Municipal','Krowor'),'Okaikwei North':('Okaikoi North Municipal','Okaikwei North'),
'Ayawaso West':('Ayawaso West Municipal','Ayawaso West'),'Ayawaso East':('Ayawaso East Municipal','Ayawaso East'),'Ayawaso North':('Ayawaso North Municipal','Ayawaso North'),
'Ayawaso Central':('Ayawaso Central Municipal','Ayawaso Central'),'Ablekuma North':('Ablekuma North Municipal','Ablekuma North'),
'Ablekuma West':('Ablekuma West Municipal','Ablekuma West'),'Ablekuma Central':('Ablekuma Central Municipal','Ablekuma Central'),'Accra':('Accra Metropolitan Area (AMA)','Accra Metropolitan'),
'Ashiedu Keteke':('AMA-Ashiedu Keteke','Accra Metropolitan'),'Ablekuma South':('AMA-Ablekuma South','Accra Metropolitan'),'Okaikoi South':('AMA-Okaikoi South','Accra Metropolitan')}
def rates(c):
    T=c['rel_Total']
    return dict(cen=T,chr=100*c['rel_Christian']/T,nc=100*(T-c['rel_Christian'])/T,pent=100*c['rel_Pentecostal/']/T,prot=100*c['rel_Protestant (']/T,cath=100*c['rel_Catholic']/T,
                othc=100*c['rel_Other Christ']/T,isl=100*c['rel_Islam']/T,u15=100*c['age_0 year']/T,o65=100*c['age_65 yea']/T,mpi=c.get('mpi_Incidence of'))
DIST=[];seen=set()
print(sorted(n for n,g in DS))
for n,g in DS:
    cn,sn=CM[n]
    if sn=='Accra Metropolitan' and n!='Accra': continue   # sub-metros are inside the metropolitan polygon
    if sn in seen: continue
    seen.add(sn);DIST.append(dict(cod=n,gss=cn,n=sn,g=g.buffer(0).intersection(_REGION),**rates(CEN[cn])))
REG=unary_union([d['g'] for d in DIST])
print('districts',len(DIST),'area km2',round(sum(d['g'].area for d in DIST)*111320*110600/1e6))
# OSM place points for names
KEEP={'city':0,'town':1,'suburb':2,'quarter':3,'neighbourhood':3,'village':4,'hamlet':5}
PL=[(Point(lo,la),re.sub(r'\s+',' ',en).strip(),KEEP[k]) for la,lo,k,en,n in json.load(open('/tmp/acc/osm_places.json')) if en and re.match(r'^[A-Za-z0-9]',en)]
PT=STRtree([p[0] for p in PL])
def grid(y):
    r=rasterio.open(R+f'wp{y}.tif');minx,miny,maxx,maxy=REG.bounds
    win=from_bounds(minx-0.01,miny-0.01,maxx+0.01,maxy+0.01,r.transform);a=r.read(1,window=win).astype(float);a[a<0]=0
    T_=r.window_transform(win);ys,xs=np.nonzero(a>0);vals=a[ys,xs];lon=T_.c+(xs+0.5)*T_.a;lat=T_.f+(ys+0.5)*T_.e
    m=contains_xy(REG,lon,lat);return lon[m],lat[m],vals[m]
G={y:grid(y) for y in (2015,2021,2025)}
DT=STRtree([d['g'] for d in DIST])
def dist_of(lon,lat):
    w=np.full(len(lon),-1)
    for i,d in enumerate(DIST): w[contains_xy(d['g'],lon,lat)]=i
    return w
DW={y:dist_of(G[y][0],G[y][1]) for y in G}
for i,d in enumerate(DIST):
    d['wp']={y:float(G[y][2][DW[y]==i].sum()) for y in G}
    print(f"{d['n']:24s} census {d['cen']:8,.0f}  wp2021 {d['wp'][2021]:9,.0f} ratio {d['wp'][2021]/d['cen']:.2f}  growth21-25 {100*(d['wp'][2025]/d['wp'][2021]-1):5.1f}%")
RT=CEN['Greater Accra']['rel_Total'];W21=sum(d['wp'][2021] for d in DIST);W25=sum(d['wp'][2025] for d in DIST)
for d in DIST: d['pop25']=d['cen']*d['wp'][2025]/d['wp'][2021];d['fac']=d['pop25']/d['wp'][2025]
from scipy.stats import spearmanr
print('district rank corr census vs WorldPop 2021',round(spearmanr([d['cen'] for d in DIST],[d['wp'][2021] for d in DIST])[0],3),'2025 total',round(sum(d['pop25'] for d in DIST)))
lon,lat,v=G[2025];P=v*np.array([DIST[i]['fac'] for i in DW[2025]])
lo15,la15,v15=G[2015]
# hexagons
A=[]
for i,d in enumerate(DIST):
    cells=set(h3.geo_to_cells(h3.geo_to_h3shape(mapping(d['g'])),7));ring=set()
    for c in cells: ring.update(h3.grid_disk(c,1))
    rest=[]
    for c in sorted(ring):
        hp=Polygon([(lo,la) for la,lo in h3.cell_to_boundary(c)]);g=hp.intersection(d['g'])
        if g.geom_type=='GeometryCollection': g=unary_union([x for x in g.geoms if x.geom_type in ('Polygon','MultiPolygon')])
        if g.is_empty or g.area<2e-7: continue
        m=(DW[2025]==i)&contains_xy(g,lon,lat);pop=float(P[m].sum())
        if pop<1000: rest.append(g);continue
        A.append(dict(b=d['n'],di=i,g=g,h3=c,kind='hex',pop=pop))
    if rest: A.append(dict(b=d['n'],di=i,g=unary_union(rest).buffer(0),h3='',kind='rest',pop=None))
# assign grid points to areas
TR=STRtree([a['g'] for a in A])
def assign(lon,lat,dw):
    w=np.full(len(lon),-1)
    for k,a in enumerate(A):
        m=contains_xy(a['g'],lon,lat)&(dw==a['di']);w[m]=k
    for j in np.where(w<0)[0]: w[j]=int(TR.nearest(Point(lon[j],lat[j])))
    return w
W25=assign(lon,lat,DW[2025]);W15=assign(lo15,la15,DW[2015])
for k,a in enumerate(A):
    a['pop']=float(P[W25==k].sum());a['wp25']=float(v[W25==k].sum());a['wp15']=float(v15[W15==k].sum())
    a['chg']=100*(a['wp25']/a['wp15']-1) if a['wp15']>=200 else None
    a['km2']=a['g'].area*111320*110600/1e6
# names
used=collections.Counter()
for a in A:
    d=DIST[a['di']]
    if a['kind']=='rest': a['name']='Rest of '+d['n'];a['near']=0;continue
    g=a['g'];c=g.representative_point()
    ins=[PL[j] for j in PT.query(g) if g.contains(PL[j][0])]
    ins.sort(key=lambda p:(p[2]>=4,c.distance(p[0])))
    if ins: a['name']=ins[0][1];a['near']=0;a['also']=', '.join(list(dict.fromkeys(p[1] for p in ins[1:4] if p[1]!=ins[0][1]))[:3])
    else: a['name']=PL[int(PT.nearest(c))][1];a['near']=1;a['also']=''
cnt=collections.Counter((a['b'],a['name']) for a in A)
seq=collections.Counter()
for a in sorted(A,key=lambda a:-a['g'].representative_point().y):
    if a['kind']=='hex' and cnt[(a['b'],a['name'])]>1:
        seq[(a['b'],a['name'])]+=1;a['name']=f"{a['name']} ({seq[(a['b'],a['name'])]})"
# ids and district rates
for k,a in enumerate(sorted(A,key=lambda a:(a['b'],a['kind']=='rest',a['name']))):
    a['id']='ACC%03d'%(k+1)
    d=DIST[a['di']]
    for x in ('chr','nc','pent','prot','cath','othc','isl','u15','o65','mpi'): a[x]=d[x]
print('areas',len(A),'hex',sum(a['kind']=='hex' for a in A),'pop',round(sum(a['pop'] for a in A)),'region census',CEN['Greater Accra']['rel_Total'])
pts=[[round(float(la_),6),round(float(lo_),6),float(p),A[w]['id']] for la_,lo_,p,w in zip(lat,lon,P,W25) if p>0]
for a in A: a['geom']=a.pop('g').wkt
json.dump(A,open('/tmp/acc/areas.json','w'));json.dump(pts,open('/tmp/acc/respts.json','w'))
DO=[dict(n=d['n'],gss=d['gss'],geom=d['g'].wkt,pop25=d['pop25'],**{k:d[k] for k in ('cen','chr','nc','pent','prot','cath','othc','isl','u15','o65','mpi')}) for d in DIST]
json.dump(DO,open('/tmp/acc/districts.json','w'))
