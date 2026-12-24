# Dubai communities: boundaries (Dubai Municipality community divisions), population (Dubai Statistics Center
# via citypopulation.de), men/women 2022, population centre from OSM buildings, road distance to the nearest
# church compound, distance to the nearest Metro station, sectors, Metro/tram layer.
import json,pickle,math,collections,numpy as np
from shapely.geometry import shape,Point,mapping,LineString
from shapely.ops import unary_union
from shapely import STRtree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
R='/tmp/dx/'
CH=json.load(open(R+'churches.json'))
comm=json.load(open(R+'raw/comm.geojson'))['features']
cp={int(r['code'][3:]):r for r in json.load(open(R+'cp_rows.json')) if r['cells'][1]=='Community'}
pg={int(k):v for k,v in json.load(open(R+'cp_pages.json')).items()}
O=pickle.load(open(R+'osm.pkl','rb'))
num=lambda s:int(s.replace(',','')) if s and s.strip() not in('','...','-') else None
def title(s):
    s=s.title().replace("'S","'s")
    for a,b in [(' Ind.',' Industrial Area '),('Ind.','Industrial Area '),('  ',' '),(' First',' 1'),(' Second',' 2'),(' Third',' 3'),(' Fourth',' 4'),(' Fifth',' 5'),(' Sixth',' 6')]: s=s.replace(a,b)
    return s.strip()
# English display names: citypopulation's bracketed common English name where given, else DM name tidied
def ename(c,f):
    r=cp.get(c)
    if r:
        n=r['cells'][0]
        if '[' in n:
            b=n[n.index('[')+1:n.index(']')]
            if not any(ch in b for ch in 'āīūṣḍṭẓḥ\''): return b.replace('Jebal','Jebel')
    return title(f['properties']['CNAME_E'])
SECT={1:'Deira',2:'Al Qusais and Mirdif',3:'Bur Dubai and Jumeirah',4:'Ras Al Khor and Al Warqa',5:'Jebel Ali',6:'Al Barsha South and Nad Al Sheba',7:'Al Awir and Lehbab',8:'Al Rowaiyah and Hatta',9:'Madinat Hind and Al Hathmah'}
km2=lambda g:g.area*(111.32*0.9063)*110.57
feat=[];geoms=[]
for f in comm:
    c=f['properties']['COMM_NUM'];g=shape(f['geometry']).buffer(0)
    r=cp.get(c);p=pg.get(c,{})
    pops=[num(x) for x in r['cells'][3:7]] if r else [None]*4
    feat.append(dict(c=c,g=g,n=ename(c,f),ar=f['properties']['CNAME_A'],sec=c//100,p10=pops[0],p15=pops[1],p20=pops[2],p23=pops[3],m=p.get('m'),f=p.get('f'),area=km2(g)))
    geoms.append(g)
# name clashes
cnt=collections.Counter(x['n'] for x in feat)
for x in feat:
    if cnt[x['n']]>1: x['n']=title(next(f['properties']['CNAME_E'] for f in comm if f['properties']['COMM_NUM']==x['c']))
tree=STRtree(geoms)
# population centre: mean of building centroids (residential types and untyped buildings)
RES={'yes','residential','apartments','house','villa','detached','semidetached_house','terrace','dormitory','hotel'}
acc=collections.defaultdict(lambda:[0.0,0.0,0]);nb=collections.Counter()
for la,lo,b,lv,nm,nme in O['bld']:
    if b not in RES: continue
    pt=Point(lo,la)
    for i in tree.query(pt,predicate='within'):
        a=acc[i];a[0]+=la;a[1]+=lo;a[2]+=1;break
for i,x in enumerate(feat):
    a=acc.get(i)
    if a and a[2]>=5: x['pc']=(a[0]/a[2],a[1]/a[2]);x['pcs']='buildings'
    else:
        rp=x['g'].representative_point();x['pc']=(rp.y,rp.x);x['pcs']='centre'
    x['nb']=a[2] if a else 0
# drive network, distances from the two compounds
ids={};lat=[];lon=[]
for k,(la,lo) in O['nodes'].items(): ids[k]=len(lat);lat.append(la);lon.append(lo)
lat=np.array(lat);lon=np.array(lon)
rows=[];cols=[];w=[]
for a,b,d,both in O['edges']:
    rows.append(ids[a]);cols.append(ids[b]);w.append(d)
    if both: rows.append(ids[b]);cols.append(ids[a]);w.append(d)
G=coo_matrix((w,(rows,cols)),shape=(len(lat),len(lat))).tocsr()
def nearest(la,lo,k=1):
    d=(lat-la)**2+((lon-lo)*0.906)**2
    return np.argsort(d)[:k]
src={s:nearest(v['la'],v['lo'],5) for s,v in CH['sites'].items()}
# distance FROM compound TO home is not the same on one-way roads; use the reverse graph so distances are home -> church
GT=G.transpose().tocsr()
DS={}
for s,ix in src.items():
    DS[s]=dijkstra(GT,indices=ix,min_only=True,limit=200000)
def hav(a,b,c,d):
    p=math.pi/180;x=math.sin((c-a)*p/2)**2+math.cos(a*p)*math.cos(c*p)*math.sin((d-b)*p/2)**2;return 12742*math.asin(math.sqrt(x))
for x in feat:
    la,lo=x['pc'];ii=nearest(la,lo,15)
    best=None
    for s in DS:
        dd=min(DS[s][i]+hav(la,lo,lat[i],lon[i])*1000*1.3 for i in ii)
        if best is None or dd<best[0]: best=(dd,s)
    x['road']=best[0]/1000 if np.isfinite(best[0]) else None;x['site']=best[1]
    x['line']=min(hav(la,lo,v['la'],v['lo']) for v in CH['sites'].values())
# metro / tram (stations further than 100 m from an operating Red or Green line are on the Blue Line, under construction)
AR={'مدينة العالمية 2':'International City 2','واحة دبي السيليكون':'Dubai Silicon Oasis','مدينة الأكاديمية':'Academic City','سوق السيارات':'Al Awir car market','إعمار العقارية':'Emaar Properties','دبي فيستيفال سيتي':'Dubai Festival City'}
lines=collections.defaultdict(list)
for pts,t in O['rail']:
    if t.get('service') in('yard','siding','crossover','spur'): continue
    r=t.get('railway');nm=(t.get('name','')+' '+t.get('name:en',''))
    if r=='subway': key='Green' if ('Green' in nm or 'الأخضر' in nm) else 'Red'
    elif r=='tram': key='Tram'
    else: continue
    lines[key].append([[round(lo,5),round(la,5)] for la,lo in pts])
LC={'Red':'#e21836','Green':'#00a651','Tram':'#f58220'}
lay=dict(lines=[dict(n=k,c=LC[k],g=v) for k,v in lines.items()])
ml=unary_union([LineString([(p[0],p[1]) for p in g]) for k in('Red','Green') for g in lines[k] if len(g)>1])
st=[];seen=set()
for la,lo,t in O['st']:
    n=t.get('name:en') or t.get('name','');n=AR.get(n,n)
    if t.get('station')=='subway' or t.get('subway')=='yes':
        k=n.lower().replace(' ','')
        if k in seen: continue
        seen.add(k);op=ml.distance(Point(lo,la))*100000<100
        st.append([round(la,5),round(lo,5),n,'Dubai Metro' if op else 'Dubai Metro Blue Line, under construction (due 2029)',1 if op else 0])
    elif t.get('railway')=='tram_stop':
        k='t'+n.lower()
        if k in seen: continue
        seen.add(k);st.append([round(la,5),round(lo,5),t.get('name:en',n),'Dubai Tram',0])
lay['st']=st
openst=[s for s in st if s[4]]
for x in feat:
    la,lo=x['pc'];x['metro']=min(hav(la,lo,s[0],s[1]) for s in openst)
pickle.dump(dict(feat=feat,lay=lay),open(R+'areas.pkl','wb'))
print(len(feat),'communities; with pop',sum(1 for x in feat if x['p23'] is not None),'; total 2023',sum(x['p23'] or 0 for x in feat))
print('pc from buildings',sum(1 for x in feat if x['pcs']=='buildings'),'; road none',sum(1 for x in feat if x['road'] is None))
print('stations',len(lay['st']),'open metro',len(openst),'; lines',{k:len(v) for k,v in lines.items()})
for x in sorted(feat,key=lambda x:-(x['p23'] or 0))[:12]: print(x['c'],x['n'],x['p23'],round(x['road'] or -1,1),round(x['line'],1),x['site'],round(x['metro'],2),x['m'],x['f'])
