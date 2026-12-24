# Sanaa D.json. Units = OSM named places (suburb/neighbourhood/quarter/village/hamlet) in the 10 districts of Amanat al-Asimah
# (OCHA COD-AB Yemen, 2026-12-18), each place given the land nearer to it than to any other place in the same district (Voronoi).
# Residents = WorldPop R2025A 2025 constrained 100 m, scaled per district to the Yemen Population Taskforce 2025 "current estimated
# population" (CSO, UNFPA, IOM, OCHA; includes displaced people). Distance = straight line to the nearest public church abroad.
import json,csv,math,re,collections,sys,numpy as np,rasterio,rasterio.features
from shapely.geometry import shape,mapping,Point,MultiPoint
from shapely.ops import unary_union,voronoi_diagram
sys.path.insert(0,'/tmp/sa/build');from translit import tr
R='/tmp/sa/raw/';W='/tmp/sa/work/'
DEN={'YE1301':('Old City',"Sana'a al-Qadima"),'YE1302':("Shu'ub",None),'YE1303':('Azal',None),'YE1304':('As Safiyah',None),'YE1305':("As Sab'in",None),'YE1306':('Al Wahdah',None),'YE1307':('At Tahrir',None),'YE1308':("Ma'in",None),'YE1309':('Ath Thawrah',None),'YE1310':('Bani al-Harith',None)}
pop={}
for r in csv.reader(open(R+'pop25.csv',encoding='utf-8-sig')):
    r=[x.strip() for x in r]
    if r and r[3] in DEN: pop[r[3]]=dict(est=int(r[4]),idp=int(r[5]),cur=int(r[6]))
assert len(pop)==10,pop
A=[f for f in json.load(open(R+'adm/yem_admin2.geojson'))['features'] if f['properties']['adm2_srcid'] in DEN]
DG={f['properties']['adm2_srcid']:shape(f['geometry']).buffer(0) for f in A}
DAR={f['properties']['adm2_srcid']:f['properties']['adm2_name1'] for f in A}
city=unary_union(list(DG.values()))
KM=lambda g:g.area*(111.32**2)*math.cos(math.radians(15.37))
# seeds
pl=[]
for f in json.load(open(R+'saplace/saplace.geojson'))['features']:
    p=f['properties'];k=p.get('place')
    if k not in('suburb','neighbourhood','quarter','village','hamlet') or not p.get('name'):continue
    pt=shape(f['geometry']).representative_point()
    if not city.contains(pt):continue
    pl.append(dict(ar=p['name'].strip(),en=(p.get('name:en') or '').strip(),k=k,pt=pt))
# dedupe same name within 400 m
S=[]
for q in pl:
    if any(s['ar']==q['ar'] and s['pt'].distance(q['pt'])*111<0.4 for s in S):continue
    S.append(q)
print('seeds',len(pl),'->',len(S),collections.Counter(s['k'] for s in S))
F=[]
for code,G in DG.items():
    sd=[s for s in S if G.contains(s['pt'])]
    if len(sd)<2:
        F.append(dict(ar=DAR[code],en=DEN[code][0],g=G,code=code,k='district'));continue
    V=voronoi_diagram(MultiPoint([s['pt'] for s in sd]),envelope=G.buffer(0.05))
    for cell in V.geoms:
        s=[x for x in sd if cell.contains(x['pt'])]
        if not s:continue
        g=cell.intersection(G).buffer(0)
        if g.is_empty:continue
        F.append(dict(ar=s[0]['ar'],en=s[0]['en'],g=g,code=code,k=s[0]['k']))
G2={}
for f in F:
    k=(f['code'],f['ar'])
    if k in G2: G2[k]['g']=unary_union([G2[k]['g'],f['g']])
    else: G2[k]=f
F=list(G2.values())
print('units',len(F))
with rasterio.open(R+'wp2025.tif') as src:
    for f in F:
        win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
        a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0
        m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,src.window_transform(win),invert=True,all_touched=False)
        a=a*m;f['wp']=float(a.sum())
        T=src.window_transform(win);ys,xs=np.nonzero(a)
        if len(xs):
            w=a[ys,xs];lon=T.c+(xs+.5)*T.a;lat=T.f+(ys+.5)*T.e
            f['pc']=[float((lat*w).sum()/w.sum()),float((lon*w).sum()/w.sum())]
        else:
            c=f['g'].representative_point();f['pc']=[c.y,c.x]
wps=collections.Counter()
for f in F: wps[f['code']]+=f['wp']
for f in F: f['pop']=f['wp']*pop[f['code']]['cur']/wps[f['code']]
# exact totals per district
for code in DEN:
    X=[f for f in F if f['code']==code];r=[round(f['pop']) for f in X];d=pop[code]['cur']-sum(r)
    for f,v in zip(X,r): f['p']=v
    max(X,key=lambda f:f['p'])['p']+=d
print('wp sum',round(sum(wps.values())),'taskforce',sum(v['cur'] for v in pop.values()))
CH=json.load(open('/tmp/sa/build/abroad.json'))
def hv(a,b,c,d):
    R6=6371.0088;p1,p2=math.radians(a),math.radians(c);dp=p2-p1;dl=math.radians(d-b)
    return 2*R6*math.asin(math.sqrt(math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2))
for f in F:
    f['en']=f['en'] or tr(f['ar']);f['km2']=KM(f['g'])
cn=collections.Counter(f['en'] for f in F)
for f in F:
    if cn[f['en']]>1: f['en']+=' ('+DEN[f['code']][0]+')'
cn=collections.Counter(f['en'] for f in F)
seen=collections.Counter()
for f in F:
    if cn[f['en']]>1: seen[f['en']]+=1;f['en']+=' %d'%seen[f['en']]
F.sort(key=lambda f:(list(DEN).index(f['code']),f['en']))
feats=[]
for i,f in enumerate(F):
    la,lo=f['pc'];d=[(hv(la,lo,c['la'],c['lo']),c) for c in CH];d.sort(key=lambda x:x[0])
    res=f['p']>=100;cd=pop[f['code']]
    m={'pop':[f['p'],None,True],'dens':[round(f['p']/f['km2'],1) if f['km2']>0 else None,None,res],
       'line':[round(d[0][0],1),None,True],'idp':[round(100*cd['idp']/cd['cur'],1),None,True]}
    feats.append({'type':'Feature','properties':{'id':'S%03d'%(i+1),'n':f['en'],'ar':f['ar'],'code':f['code'],'b':DEN[f['code']][0],'res':res,'m':m,'cc':'','gr':None,
       'site':d[0][1]['n']+' ('+d[0][1]['b']+')','pc':[round(la,5),round(lo,5)],'pcs':'population grid','km2':round(f['km2'],2),'k':f['k']},
       'geometry':mapping(f['g'].simplify(0.00012,preserve_topology=True))})
boro=[]
for code,G in DG.items():
    c=G.representative_point()
    boro.append({'type':'Feature','properties':{'n':DEN[code][0],'ar':DAR[code],'c':[round(c.y,4),round(c.x,4)],'pop':pop[code]},'geometry':mapping(G.simplify(0.0003))})
def rnd(o):
    if isinstance(o,float):return round(o,5)
    if isinstance(o,(list,tuple)):return [rnd(v) for v in o]
    if isinstance(o,dict):return {k:rnd(v) for k,v in o.items()}
    return o
P=sum(f['p'] for f in F);cla=sum(f['pc'][0]*f['p'] for f in F)/P;clo=sum(f['pc'][1]*f['p'] for f in F)/P
for c in CH: c['km']=round(hv(cla,clo,c['la'],c['lo']))
D={'nta':{'type':'FeatureCollection','features':rnd(feats)},'boro':rnd(boro),'fam':[['O','Orthodox','#2e6db0'],['C','Catholic','#b23a3a'],['P','Protestant','#2e8b57']],
   'cong':CH,'lay':{'lines':[],'st':[],'hs':[],'sch':[]},'gap':{'n':0,'k':0,'sens':{},'drop':[]},'sites':{},'centre':[round(cla,4),round(clo,4)],
   'census':P,'pop':pop}
json.dump(D,open(W+'D.json','w'),ensure_ascii=False,separators=(',',':'))
print('pop',P,'res',sum(f['properties']['res'] for f in feats),'of',len(feats),'centre',cla,clo)
print(sorted([(c['km'],c['n'],c['b']) for c in CH]))
d=[f['properties']['m']['line'][0] for f in feats];print('line min/max',min(d),max(d))
print([f['properties']['n'] for f in feats[:60]])
