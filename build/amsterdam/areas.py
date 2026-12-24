import json,sqlite3,numpy as np,collections,re,pickle
from pyproj import Transformer
from shapely.geometry import shape,Point
from shapely import points as spoints
from shapely.strtree import STRtree
T=Transformer.from_crs(28992,4326,always_xy=True)
W=[f for f in json.load(open('/tmp/ams/raw/g_wijken.json'))['features'] if f['properties']['water']!='JA']
G=[shape(f['geometry']).buffer(0) for f in W];ids=[f['properties']['wijkcode'] for f in W];TR=STRtree(G)
print('units',len(W))
def grid(f,yr):
    c=sqlite3.connect(f);t=c.execute("select table_name from gpkg_contents").fetchone()[0]
    rows=c.execute(f"select crs28992res100m,aantal_inwoners from {t} where aantal_inwoners>0").fetchall()
    X=[];V=[]
    for code,p in rows:
        m=re.match(r'E(\d+)N(\d+)',code);x=int(m.group(1))*100+50;y=int(m.group(2))*100+50
        if 105000<x<140000 and 470000<y<500000: X.append((x,y));V.append(p)
    X=np.array(X,float);lo,la=T.transform(X[:,0],X[:,1])
    P=spoints(np.c_[lo,la]);qi,gi=TR.query(P,predicate='within')
    out=[(la[q],lo[q],V[q],ids[g]) for q,g in zip(qi,gi)]
    print(yr,len(out),sum(o[2] for o in out));return out
g24=grid('/tmp/ams/raw/vk_2024.gpkg',2024);g19=grid('/tmp/ams/raw/vk_2019_vol.gpkg',2019)
pickle.dump(g24,open('/tmp/ams/grid24.pkl','wb'))
s24=collections.Counter();s19=collections.Counter()
for la,lo,v,i in g24: s24[i]+=v
for la,lo,v,i in g19: s19[i]+=v
L=lambda f:{r['WijkenEnBuurten'].strip():r for r in json.load(open('/tmp/ams/raw/'+f))['value']}
K24=L('k24_WK0363.json');K23=L('k23.json')
A=[]
for f,g in zip(W,G):
    i=f['properties']['wijkcode'];k=K24[i];k3=K23.get(i,{});pop=k['AantalInwoners_5'] or 0
    chg=None
    if s19[i]>=200 and s24[i]>0: chg=100*((s24[i]/s19[i])**(1/5)-1)
    pc=lambda x:None if x is None or not pop else 100*x/pop
    A.append(dict(id=i,name=f['properties']['wijknaam'],pop=pop,chg=chg,g19=s19[i],g24=s24[i],u15=pc(k['k_0Tot15Jaar_8']),o65=pc(k['k_65JaarOfOuder_12']),
      abroad=pc((k['EuropaExclusiefNederland_23'] or 0)+(k['BuitenEuropa_24'] or 0)) if k['EuropaExclusiefNederland_23'] is not None else None,
      need=k3.get('HuishOnderOfRondSociaalMinimum_88'),inc=k3.get('GemGestandaardiseerdInkomenVanHuish_84'),soc=k['InBezitWoningcorporatie_49'],geom=g.wkt))
json.dump(A,open('/tmp/ams/areas.json','w'))
for a in sorted(A,key=lambda a:a['pop'])[:8]: print(a['id'],a['name'],a['pop'],a['chg'],a['need'])
print('pop',sum(a['pop'] for a in A),'need none',sum(a['need'] is None for a in A if a['pop']>=1000),'chg none',sum(a['chg'] is None for a in A if a['pop']>=1000))
x=[a['chg'] for a in A if a['chg'] is not None and a['pop']>=1000];print('chg range',min(x),max(x),np.median(x))
