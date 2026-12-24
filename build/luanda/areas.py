# Luanda Province (Lei n.º 14/24, 16 municipalities; OCHA COD-AB AGO admin2, 2 Jan 2026 boundaries).
# No open bairro or comuna boundaries exist, so the map uses equal hexagons: H3 resolution 7 (about 5.2 km²) clipped to each
# municipality; pieces with under 1,000 residents are joined into one "rest of <municipality>" area (shown, not ranked).
# Hexagons with over 60,000 residents are split into their seven resolution-8 children (about 0.74 km²).
# Each hexagon is named after the OpenStreetMap place point (suburb, neighbourhood, town, village) inside it nearest its middle,
# or "near <nearest place>" if none is inside; repeats are numbered (1), (2) from north to south.
# Residents: Census 2024 (INE, RGPH 2024, definitive results) total of each municipality, shared out over the WorldPop R2025A
# 100 m grid (2025). Growth = WorldPop 2020 → 2025 (same model). Need = Meta Relative Wealth Index, residents-weighted.
import json,re,collections,numpy as np,rasterio,h3,math
from shapely.geometry import shape,mapping,Point,Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import contains_xy
from scipy.spatial import cKDTree
R='/tmp/lu/raw/'
CEN={'Ingombota':144911,'Sambizanga':177808,'Maianga':727681,'Cacuaco':875071,'Cazenga':823025,'Viana':865863,'Belas':381861,'Kilamba Kiaxi':1120781,
 'Talatona':292919,'Mulenvos':882014,'Camama':667094,'Kilamba':493593,'Hoji ya Henda':642050,'Rangel':190569,'Samba':364986,'Mussulo':15283}
assert abs(sum(CEN.values())-8665510)<=1  # table rows add to 8,665,509 (rounding in the INE table)
MU=[f for f in json.load(open(R+'cod/ago_admin2.geojson'))['features'] if f['properties']['adm1_pcode']=='AGO.013']
MG={f['properties']['adm2_name']:shape(f['geometry']).buffer(0) for f in MU}
assert set(MG)==set(CEN),set(MG)^set(CEN)
# the admin2 polygons leave gaps inside the admin1 outline (central Luanda along the bay, about 1 km wide in the Baixa):
# each gap piece is given to the municipality it shares most border with
L1=[shape(f['geometry']).buffer(0) for f in json.load(open(R+'cod/ago_admin1.geojson'))['features'] if f['properties']['adm1_pcode']=='AGO.013'][0]
gap=L1.difference(unary_union(list(MG.values())))
gp=list(gap.geoms) if hasattr(gap,'geoms') else [gap];moved=collections.Counter()
for g in gp:
    if g.area<1e-9: continue
    k=max(MG,key=lambda k:g.buffer(0.0003).intersection(MG[k]).area if g.distance(MG[k])<0.0003 else -g.distance(MG[k]))
    MG[k]=unary_union([MG[k],g]).buffer(0);moved[k]+=g.area*111320*110600/1e6
print('gap km2',round(gap.area*111320*110600/1e6,2),{k:round(v,2) for k,v in moved.items()})
PROV=unary_union(list(MG.values()))
def grid(f):
    r=rasterio.open(f);w=rasterio.windows.from_bounds(*PROV.bounds,transform=r.transform).round_offsets().round_lengths()
    a=r.read(1,window=w).astype(float);T=r.window_transform(w);a[~np.isfinite(a)]=0;a[a<0]=0
    ys,xs=np.nonzero(a>0);v=a[ys,xs];lon=T.c+(xs+0.5)*T.a;lat=T.f+(ys+0.5)*T.e
    m=contains_xy(PROV,lon,lat);return lon[m],lat[m],v[m]
lon,lat,p25=grid(R+'wp2025.tif');lo0,la0,p20=grid(R+'wp2020.tif')
def mun(lo,la):
    o=np.array(['']*len(lo),dtype=object)
    for k,g in MG.items(): o[contains_xy(g,lo,la)]=k
    return o
M25=mun(lon,lat);M20=mun(lo0,la0)
SC={k:CEN[k]/p25[M25==k].sum() for k in CEN}
print('WorldPop 2025',round(p25.sum()),'2020',round(p20.sum()),'census',sum(CEN.values()));print({k:round(v,2) for k,v in SC.items()})
cpop=p25*np.array([SC[m] for m in M25])
rw=np.array([[float(x) for x in l.split(',')[:3]] for l in open(R+'ago_rwi.csv').read().split('\n')[1:] if l])
rw=rw[(rw[:,0]>-9.6)&(rw[:,0]<-8.5)&(rw[:,1]>12.8)&(rw[:,1]<13.6)];kt=cKDTree(rw[:,:2]);print('rwi pts',len(rw))
_,ri=kt.query(np.c_[lat,lon]);RW=rw[ri,2]
KEEP={'city':0,'town':1,'suburb':2,'quarter':3,'neighbourhood':3,'village':4,'borough':2}
PL=[]
for p in json.load(open('/tmp/lu/osm_places.json')):
    t=p['t'];n=re.sub(r'\s+',' ',t.get('name','')).strip()
    if t['place'] not in KEEP or not n or re.match(r'(?i)quarteir',n) or n=='Luanda': continue
    PL.append((Point(p['lo'],p['la']),n,KEEP[t['place']]))
PT=STRtree([p[0] for p in PL])
F=[];RR=[]
for mn,mg in MG.items():
    cells=set(h3.geo_to_cells(h3.geo_to_h3shape(mapping(mg)),7));ring=set()
    for c in cells: ring.update(h3.grid_disk(c,3))
    if not cells: ring.update(h3.grid_disk(h3.latlng_to_cell(mg.centroid.y,mg.centroid.x,7),4))
    rest=[]
    for c in sorted(ring):
        g=Polygon([(lo,la) for la,lo in h3.cell_to_boundary(c)]).intersection(mg)
        if g.geom_type=='GeometryCollection': g=unary_union([x for x in g.geoms if x.geom_type in ('Polygon','MultiPolygon')])
        if g.is_empty or g.area<1e-7: continue
        F.append(dict(b=mn,g=g,kind='hex',h3=c))
# dense hexagons (over 60,000 residents) are split into their seven resolution-8 children (about 0.74 km² each)
def popin(g):
    return float(cpop[contains_xy(g,lon,lat)].sum())
F2=[]
for f in F:
    if popin(f['g'])<=60000: F2.append(f);continue
    ch=[]
    for c in h3.cell_to_children(f['h3'],8):
        g=Polygon([(lo,la) for la,lo in h3.cell_to_boundary(c)]).intersection(f['g'])
        if g.geom_type=='GeometryCollection': g=unary_union([x for x in g.geoms if x.geom_type in ('Polygon','MultiPolygon')])
        if g.is_empty or g.area<1e-8: continue
        ch.append(dict(b=f['b'],g=g,kind='hex',h3=c))
    # resolution-8 children do not tile their parent exactly: give each leftover sliver to the child it touches most
    left=f['g'].difference(unary_union([x['g'] for x in ch]))
    for p in (list(left.geoms) if hasattr(left,'geoms') else [left]):
        if p.is_empty or p.geom_type not in ('Polygon','MultiPolygon'): continue
        x=max(ch,key=lambda x:p.buffer(1e-6).intersection(x['g']).area-p.distance(x['g']))
        x['g']=unary_union([x['g'],p]).buffer(0)
    F2+=ch
F=F2
for mn,mg in MG.items():
    cov=unary_union([f['g'] for f in F if f['b']==mn]);miss=mg.difference(cov).area*111320*110600/1e6
    assert miss<0.01,(mn,miss)
# residents to pieces
G=[f['g'] for f in F];TR=STRtree(G)
pid=np.full(len(lon),-1);pid0=np.full(len(lo0),-1)
for i,g in enumerate(G):
    m=contains_xy(g,lon,lat);pid[m]=i;m=contains_xy(g,lo0,la0);pid0[m]=i
for q in np.where(pid<0)[0]: pid[q]=int(TR.nearest(Point(lon[q],lat[q])))
for q in np.where(pid0<0)[0]: pid0[q]=int(TR.nearest(Point(lo0[q],la0[q])))
for i,f in enumerate(F):
    m=pid==i;f['pop']=float(cpop[m].sum());f['w25']=float(p25[m].sum());f['w20']=float(p20[pid0==i].sum())
    f['rwi']=float((cpop[m]*RW[m]).sum()/f['pop']) if f['pop']>0 else None
# join small pieces into "rest of" per municipality
keep=[f for f in F if f['pop']>=1000];small=[f for f in F if f['pop']<1000]
for mn in MG:
    s=[f for f in small if f['b']==mn]
    if not s: continue
    g=unary_union([f['g'] for f in s]).buffer(0);pop=sum(f['pop'] for f in s)
    keep.append(dict(b=mn,g=g,kind='rest',h3='',pop=pop,w25=sum(f['w25'] for f in s),w20=sum(f['w20'] for f in s),
      rwi=(sum(f['pop']*(f['rwi'] or 0) for f in s)/pop if pop>0 else None)))
F=keep
for f in F:
    g=f['g'];f['km2']=g.area*111320*math.cos(math.radians(8.9))*110600/1e6
    f['chg']=100*(f['w25']/f['w20']-1) if f['w20']>200 else None
    if f['kind']=='rest': f['en']='Rest of '+f['b'];f['near']=False;continue
    ins=[PL[i] for i in PT.query(g) if g.contains(PL[i][0])];ins.sort(key=lambda p:(g.centroid.distance(p[0])))
    if ins: f['en']=ins[0][1];f['near']=False
    else: f['en']=PL[int(PT.nearest(g.centroid))][1];f['near']=True
F.sort(key=lambda f:(f['b'],f['kind']=='rest',-f['g'].centroid.y,f['g'].centroid.x))
cnt=collections.Counter((f['b'],f['en'],f['near']) for f in F if f['kind']=='hex');k2=collections.Counter()
for f in F:
    if f['kind']=='rest': f['name']=f['en'];continue
    base=('Near '+f['en']) if f['near'] else f['en'];key=(f['b'],f['en'],f['near'])
    if cnt[key]>1: k2[key]+=1;base+=' (%d)'%k2[key]
    f['name']=base
A=[];pts=[]
for i,f in enumerate(F):
    f['id']='LU%03d'%(i+1)
    A.append(dict(id=f['id'],name=f['name'],b=f['b'],kind=f['kind'],h3=f['h3'],pop=f['pop'],p20=f['w20'],chg=f['chg'],rwi=f['rwi'],km2=f['km2'],geom=f['g'].wkt))
idmap={}
for f in F:
    pass
# resident points with area id (by containment in final areas)
AG=[wkt for wkt in [f['g'] for f in F]];T2=STRtree(AG);aid=np.full(len(lon),-1)
for i,g in enumerate(AG): aid[contains_xy(g,lon,lat)]=i
for q in np.where(aid<0)[0]: aid[q]=int(T2.nearest(Point(lon[q],lat[q])))
for q in range(len(lon)): pts.append([round(float(lat[q]),6),round(float(lon[q]),6),round(float(cpop[q]),3),F[aid[q]]['id']])
json.dump(A,open('/tmp/lu/areas.json','w'),ensure_ascii=False);json.dump(pts,open('/tmp/lu/respts.json','w'))
print('areas',len(A),'hex',sum(a['kind']=='hex' for a in A),'pop',round(sum(a['pop'] for a in A)),'rest pop',round(sum(a['pop'] for a in A if a['kind']=='rest')))
print('named inside',sum(1 for f in F if f['kind']=='hex' and not f['near']),'near',sum(1 for f in F if f.get('near')))
print(collections.Counter(a['b'] for a in A))
for a in sorted(A,key=lambda a:-a['pop'])[:12]: print(a['id'],a['b'],a['name'],round(a['pop']),a['chg'] and round(a['chg']),a['rwi'] and round(a['rwi'],2),round(a['km2'],1))
