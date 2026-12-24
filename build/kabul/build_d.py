# Kabul D.json: 1,2xx H3 res-8 hexagons inside the 22 municipal districts (OSM), residents = WorldPop R2025A 2025 (2020 for change),
# road distance to the nearest public church in Peshawar (Torkham crossing), straight-line distance; 22 districts as the second level.
import json,pickle,math,re
import h3,pyproj
from shapely import wkt
from shapely.geometry import mapping,Polygon,Point
from shapely.ops import transform
A=pickle.load(open('/tmp/kb/areas.pkl','rb'));RD=json.load(open('/tmp/kb/road.json'));O=pickle.load(open('/tmp/kb/osm.pkl','rb'))
pr=pyproj.Transformer.from_crs(4326,32642,always_xy=True).transform
def hv(a,b,c,d):
    R=6371.0088;p1,p2=math.radians(a),math.radians(c);dp=p2-p1;dl=math.radians(d-b)
    return 2*R*math.asin(math.sqrt(math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2))
cong=json.load(open('/tmp/kb/build/abroad.json'))
DN=['District %d'%i for i in range(1,23)]
FA=[x[1] for x in A['names']]
# CSO projection 2020 (Central Statistics Office, via citypopulation.de); 14 and 18-22 not published
CSO={1:117810,2:143303,3:173165,4:369455,5:341413,6:377649,7:451758,8:375646,9:325026,10:398589,11:312097,12:57357,13:263662,15:426448,16:185183,17:115989}
# landmarks for naming cells: Latin-named OSM places (not the district labels)
PL=[(la,lo,t.get('name:en') or t.get('name')) for la,lo,t in O['places'] if t['place'] in('suburb','neighbourhood','quarter','village','locality','town','square','hamlet')
    and (t.get('name:en') or t.get('name','')).isascii() and (t.get('name:en') or t.get('name')) and 'District' not in (t.get('name:en') or t.get('name'))]
print('landmarks',len(PL))
H=sorted(A['hex'],key=lambda x:(x['d'],-x['pc'][0],x['pc'][1]))
idx={id(x):i for i,x in enumerate(A['hex'])}
feats=[];k={}
for x in H:
    r=RD[idx[id(x)]];d=x['d'];k[d]=k.get(d,0)+1
    la,lo=x['pc'];bd=h3.cell_to_boundary(x['h']);G=Polygon([(b,a) for a,b in bd]);km2=transform(pr,G).area/1e6
    p=x['p25'];p0=x['p20'];res=p>=100
    near=min(PL,key=lambda q:hv(la,lo,q[0],q[1]));nd=hv(la,lo,near[0],near[1])
    n='%s · cell %d'%(DN[d-1],k[d])+(' (near %s)'%near[2] if nd<=1.5 else '')
    line=min(hv(la,lo,c['la'],c['lo']) for c in cong if c['b']=='Pakistan')
    chg=round(100*(p-p0)/p0,1) if p0>=200 and p>=200 else None
    m={'pop':[round(p),None,True],'dens':[round(p/km2,1),None,res],'road':[r['road'],None,True],'line':[round(line,1),None,True],'chg':[chg,None,chg is not None]}
    feats.append({'type':'Feature','properties':{'id':'K%04d'%len(feats),'n':n,'ar':FA[d-1],'code':x['h'],'b':DN[d-1],'res':res,'m':m,'cc':'','gr':None,
        'site':"St John's Cathedral, Peshawar (Pakistan)",'pc':[round(la,5),round(lo,5)],'pcs':'cell centre','km2':round(km2,2)},'geometry':mapping(G)})
assert len({f['properties']['n'] for f in feats})==len(feats)
boro=[];dist=[]
for i,g in enumerate(A['geoms']):
    G=wkt.loads(g);c=G.representative_point();F=[f for f in feats if f['properties']['b']==DN[i]]
    P=sum(f['properties']['m']['pop'][0] for f in F);P0=sum(x['p20'] for x in H if x['d']==i+1)
    road=sum(f['properties']['m']['road'][0]*f['properties']['m']['pop'][0] for f in F)/P
    km2=transform(pr,G).area/1e6
    boro.append({'type':'Feature','properties':{'n':DN[i],'c':[round(c.y,4),round(c.x,4)]},'geometry':mapping(G.simplify(0.0003))})
    dist.append(dict(n=DN[i],fa=FA[i],wp=round(A['dpix'][i+1]),wp20=round(P0),hexp=P,cso=CSO.get(i+1),km2=round(km2,1),road=round(road,1),cells=len(F),inK=(i+1)<=17))
P=sum(f['properties']['m']['pop'][0] for f in feats)
cla=sum(f['properties']['pc'][0]*f['properties']['m']['pop'][0] for f in feats)/P;clo=sum(f['properties']['pc'][1]*f['properties']['m']['pop'][0] for f in feats)/P
for c in cong:c['km']=round(hv(cla,clo,c['la'],c['lo']))
def rnd(o):
    if isinstance(o,float):return round(o,5)
    if isinstance(o,(list,tuple)):return [rnd(v) for v in o]
    if isinstance(o,dict):return {k:rnd(v) for k,v in o.items()}
    return o
D={'nta':{'type':'FeatureCollection','features':rnd(feats)},'boro':rnd(boro),'fam':[['U','Church of Pakistan','#7d3c98'],['O','Orthodox','#1f6fd1'],['C','Catholic','#b23a3a']],
   'cong':cong,'lay':{'lines':[],'st':[],'hs':[],'sch':[]},'gap':{'n':0,'k':0,'sens':{},'drop':[]},'sites':{},'centre':[round(cla,4),round(clo,4)],
   'wp':P,'wp20':round(sum(x['p20'] for x in H)),'nsia':5333284,'dist':dist}
json.dump(D,open('/tmp/kb/D.json','w'),ensure_ascii=False,separators=(',',':'))
print('cells',len(feats),'res',sum(f['properties']['res'] for f in feats),'pop',P,'2020',D['wp20'],'centre',cla,clo)
print([(c['n'],c['km']) for c in cong])
for r in dist:print(r)
