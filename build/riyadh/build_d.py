# Riyadh D.json: 189 districts (National Address boundaries), residents = 2022 census city total shared out by the Kontur grid,
# road/straight distance to the nearest public church abroad, metro access; 5 direction sectors; churches abroad.
import json,pickle,math,re
from shapely import wkt
from shapely.geometry import mapping,Point
from shapely.ops import unary_union
import pyproj
from shapely.ops import transform
O=pickle.load(open('/tmp/rx/osm.pkl','rb'));A=pickle.load(open('/tmp/rx/areas.pkl','rb'));RD=json.load(open('/tmp/rx/road.json'))
CENSUS=6924566
pr=pyproj.Transformer.from_crs(4326,32638,always_xy=True).transform
def hv(a,b,c,d):
    R=6371.0088;p1,p2=math.radians(a),math.radians(c);dp=p2-p1;dl=math.radians(d-b)
    return 2*R*math.asin(math.sqrt(math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2))
# metro stations (dedupe within 250 m) and lines
st=[]
for la,lo,t in O['st']:
    if t.get('station')!='subway' and t.get('subway')!='yes':continue
    n=t.get('name:en') or t.get('name') or 'Metro station'
    if any(hv(la,lo,s[0],s[1])<0.25 for s in st):continue
    st.append([round(la,5),round(lo,5),n,'Riyadh Metro station (OpenStreetMap)',1])
COL={'Blue':'#1f6fd1','Red':'#d6202a','Orange':'#f08a00','Yellow':'#e5c400','Green':'#1e9b4a','Purple':'#7b3fa0','Line 4 & 6':'#b08ad0'}
lines={}
for t,g in O['rail']:
    if t.get('railway')!='subway':continue
    n=(t.get('name:en') or t.get('name') or '')
    if 'test' in n.lower() or 'Parking' in n:continue
    k=next((c for c in COL if c.lower() in n.lower()),None) or ('Green' if 'الأخضر' in n else None)
    lines.setdefault(k or 'Other',[]).append([[round(x,5),round(y,5)] for x,y in g])
LINES=[{'n':k,'c':COL.get(k,'#6b6f80'),'g':v} for k,v in lines.items()]
print('stations',len(st),'lines',{k:len(v) for k,v in lines.items()})
# sectors by direction from Qasr Al Hukm
C0=(24.6316,46.7133)
def sector(la,lo):
    d=hv(C0[0],C0[1],la,lo)
    if d<7:return 'Central'
    b=math.degrees(math.atan2((lo-C0[1])*math.cos(math.radians(la)),la-C0[0]))%360
    return 'North' if b<45 or b>=315 else 'East' if b<135 else 'South' if b<225 else 'West'
raw=A['pop'];tot=sum(raw);scale=CENSUS/tot
feats=[];geoms=[]
for i,(x,g,r) in enumerate(zip(A['d'],A['geoms'],RD)):
    G=wkt.loads(g);km2=transform(pr,G).area/1e6
    p=raw[i]*scale
    la,lo=r['pc']
    n=re.sub(r'\s*Dist\.?$','',x['name_en']).strip()
    ar=x['name_ar'].strip()
    # nearest station + share within 1 km of a station (Kontur cells)
    ms=min(hv(la,lo,s[0],s[1]) for s in st)
    cells=A['cells'][i];cp=sum(c[2] for c in cells)
    w1=sum(c[2] for c in cells if min(hv(c[0],c[1],s[0],s[1]) for s in st)<=1.0) if cp else 0
    line=min(r['line'].values())
    res=p>=100
    m={'pop':[round(p),None,True],'dens':[round(p/km2,1) if km2>0 else None,None,res],
       'road':[r['road'],None,True],'line':[line,None,True],'metro':[round(ms,2),None,True],
       'met1':[round(100*w1/cp,1) if cp and p>=1000 else None,None,p>=1000]}
    b=sector(la,lo)
    feats.append({'type':'Feature','properties':{'id':'R%03d'%(i+1),'n':n,'ar':ar,'code':str(x['district_id']),'b':b,'res':res,'m':m,'cc':'','gr':None,
        'site':'Sacred Heart Church, Manama (Bahrain)' if r['site']=='sacred' else r['site'],'pc':[la,lo],'pcs':r['pcs'],'km2':round(km2,2)},
        'geometry':mapping(G.simplify(0.00025,preserve_topology=True))})
    geoms.append((b,G))
# make residents add up exactly to the census total
diff=CENSUS-sum(f['properties']['m']['pop'][0] for f in feats)
big=max(feats,key=lambda f:f['properties']['m']['pop'][0]);big['properties']['m']['pop'][0]+=diff
# de-duplicate names: add sector where a name repeats
from collections import Counter
cn=Counter(f['properties']['n'] for f in feats)
for f in feats:
    if cn[f['properties']['n']]>1: f['properties']['n']+=' ('+f['properties']['b']+')'
cn=Counter(f['properties']['n'] for f in feats);assert max(cn.values())==1,[k for k,v in cn.items() if v>1]
boro=[]
for b in ['Central','North','East','South','West']:
    U=unary_union([g for bb,g in geoms if bb==b]).simplify(0.0004)
    c=U.representative_point()
    boro.append({'type':'Feature','properties':{'n':b,'c':[round(c.y,4),round(c.x,4)]},'geometry':mapping(U)})
def rnd(o):
    if isinstance(o,float):return round(o,5)
    if isinstance(o,(list,tuple)):return [rnd(v) for v in o]
    if isinstance(o,dict):return {k:rnd(v) for k,v in o.items()}
    return o
# city population-weighted centre for distances to churches abroad
P=sum(f['properties']['m']['pop'][0] for f in feats)
cla=sum(f['properties']['pc'][0]*f['properties']['m']['pop'][0] for f in feats)/P;clo=sum(f['properties']['pc'][1]*f['properties']['m']['pop'][0] for f in feats)/P
cong=json.load(open('/tmp/rxb/abroad.json'))
for c in cong: c['km']=round(hv(cla,clo,c['la'],c['lo']))
roads={'sacred':[],'awali':[],'stchris':[]}
D={'nta':{'type':'FeatureCollection','features':rnd(feats)},'boro':rnd(boro),'fam':[['C','Catholic','#b23a3a'],['A','Anglican','#7d3c98']],
   'cong':cong,'lay':{'lines':LINES,'st':st,'hs':[],'sch':[]},'gap':{'n':0,'k':0,'sens':{},'drop':[]},'sites':{},'centre':[round(cla,4),round(clo,4)],'census':CENSUS,'kontur':round(tot)}
json.dump(D,open('/tmp/rx/D.json','w'),ensure_ascii=False,separators=(',',':'))
print('pop',P,'res',sum(f['properties']['res'] for f in feats),'centre',cla,clo)
print([(c['n'],c['km']) for c in cong])
