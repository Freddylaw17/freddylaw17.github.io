# Qatar census zones 2020: boundaries (Planning and Statistics Authority, ArcGIS "Administrative Boundary 2020"),
# census residents 2010/2015/2020 + men/women 2020 (PSA via citypopulation.de), population centre from OSM buildings,
# road distance to the Religious Complex, distance to the nearest Doha Metro station, municipalities, Metro/tram layer.
import json,pickle,math,collections,re,numpy as np
from shapely.geometry import shape,Point,LineString
from shapely import STRtree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
R='/tmp/dq/'
CH=json.load(open(R+'churches.json'))
Z=json.load(open(R+'raw/zones.geojson'))['features']
CP={int(k):v for k,v in json.load(open(R+'raw/cp_zones.json')).items()}
O=pickle.load(open(R+'osm.pkl','rb'));ST=pickle.load(open(R+'stations.pkl','rb'))
MUN={'1':'Doha','2':'Al Rayyan','3':'Al Wakrah','4':'Umm Salal','5':'Al Daayen','6':'Al Khor and Al Thakhira','7':'Al Shamal','8':'Al Shahaniya'}
def ename(c):
    r=CP.get(c)
    if not r: return 'Zone %d'%c
    n=r['name'];b=n[n.index('[')+1:n.index(']')] if '[' in n else n
    b=re.sub(r';.*','',b)
    parts=[p.strip() for p in b.split('/')]
    return ' / '.join(parts[:2])+(' and more' if len(parts)>2 else '')
def full(c):
    r=CP.get(c)
    if not r: return ''
    n=r['name'];return n[n.index('[')+1:n.index(']')] if '[' in n else n
km2=lambda g:g.area*(111.32*math.cos(math.radians(25.3)))*110.57
feat=[];geoms=[]
for f in Z:
    c=int(f['properties']['ZONE_NO']);g=shape(f['geometry']).buffer(0)
    r=CP.get(c,{});p=r.get('p',[None]*6)
    feat.append(dict(c=c,g=g,n=ename(c),full=full(c),ar=r.get('ar',''),mun=MUN[str(f['properties']['MUNICIPAL_CODE'])],p10=p[3],p15=p[4],p20=p[5],m=r.get('m'),f=r.get('f'),area=km2(g)))
    geoms.append(g)
cnt=collections.Counter(x['n'] for x in feat)
for x in feat:
    if cnt[x['n']]>1: x['n']+=' (Zone %d)'%x['c']
tree=STRtree(geoms)
RES={'yes','residential','apartments','house','villa','detached','semidetached_house','terrace','dormitory','hotel'}
acc=collections.defaultdict(lambda:[0.0,0.0,0])
for la,lo,b,lv,nm,nme in O['bld']:
    if b not in RES: continue
    for i in tree.query(Point(lo,la),predicate='within'):
        a=acc[i];a[0]+=la;a[1]+=lo;a[2]+=1;break
for i,x in enumerate(feat):
    a=acc.get(i)
    if a and a[2]>=5: x['pc']=(a[0]/a[2],a[1]/a[2]);x['pcs']='buildings'
    else: rp=x['g'].representative_point();x['pc']=(rp.y,rp.x);x['pcs']='centre'
    x['nb']=a[2] if a else 0
ids={};lat=[];lon=[]
for k,(la,lo) in O['nodes'].items(): ids[k]=len(lat);lat.append(la);lon.append(lo)
lat=np.array(lat);lon=np.array(lon)
rows=[];cols=[];w=[]
for a,b,d,both in O['edges']:
    rows.append(ids[a]);cols.append(ids[b]);w.append(d)
    if both: rows.append(ids[b]);cols.append(ids[a]);w.append(d)
G=coo_matrix((w,(rows,cols)),shape=(len(lat),len(lat))).tocsr();GT=G.transpose().tocsr()
from scipy.sparse.csgraph import connected_components
nc,lab=connected_components(G,directed=True,connection='strong');big=np.bincount(lab).argmax();OK=lab==big
print('components',nc,'largest',OK.sum(),'of',len(lab))
def nearest(la,lo,k=1):
    d=(lat-la)**2+((lon-lo)*0.904)**2;d[~OK]=1e9;return np.argsort(d)[:k]
s=CH['sites']['rc'];DS=dijkstra(GT,indices=nearest(s['la'],s['lo'],5),min_only=True)
def hav(a,b,c,d):
    p=math.pi/180;x=math.sin((c-a)*p/2)**2+math.cos(a*p)*math.cos(c*p)*math.sin((d-b)*p/2)**2;return 12742*math.asin(math.sqrt(x))
for x in feat:
    la,lo=x['pc'];ii=nearest(la,lo,15)
    dd=min(DS[i]+hav(la,lo,lat[i],lon[i])*1000*1.3 for i in ii)
    x['road']=dd/1000 if np.isfinite(dd) else None;x['site']='rc'
    x['line']=hav(la,lo,s['la'],s['lo'])
lines=collections.defaultdict(list)
for pts,t in O['rail']:
    if t.get('service') in('yard','siding','crossover','spur'): continue
    r=t.get('railway');nm=(t.get('name:en') or t.get('name') or '')
    if r=='subway':
        key=next((k for k in('Red','Gold','Green') if k in nm),None)
        if not key: continue
    elif r in('tram','light_rail'): key='Tram'
    else: continue
    lines[key].append([[round(lo,5),round(la,5)] for la,lo in pts])
LC={'Red':'#e2251c','Gold':'#f9b428','Green':'#009530','Tram':'#7c66a4'}
lay=dict(lines=[dict(n=k,c=LC[k],g=v) for k,v in lines.items()])
st=[[round(a,5),round(b,5),n.replace(' (Red Line)',''),'Doha Metro',1] for a,b,n,_,_ in ST]
lay['st']=st
for x in feat:
    la,lo=x['pc'];x['metro']=min(hav(la,lo,q[0],q[1]) for q in st)
pickle.dump(dict(feat=feat,lay=lay),open(R+'areas.pkl','wb'))
print(len(feat),'zones; total 2020',sum(x['p20'] or 0 for x in feat),'missing pop',[x['c'] for x in feat if x['p20'] is None])
print('pc buildings',sum(1 for x in feat if x['pcs']=='buildings'),'road none',[x['c'] for x in feat if x['road'] is None])
for x in sorted(feat,key=lambda x:-(x['p20'] or 0))[:12]: print(x['c'],x['n'],x['mun'],x['p20'],round(x['road'] or -1,1),round(x['line'],1),round(x['metro'],2),x['m'],x['f'])
