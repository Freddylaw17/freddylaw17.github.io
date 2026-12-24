# Collect every candidate church record from the public sources, inside INE's Gran Santiago urban area.
import json,pickle,sys,duckdb,re,unicodedata
sys.path.insert(0,'/tmp/sc/build')
from shapely.geometry import shape,Point
from shapely.ops import unary_union
from shapely.prepared import prep
R='/tmp/sc/raw/';W='/tmp/sc/work/'
Z=json.load(open(R+'zones.geojson'))['features']
GS=unary_union([shape(f['geometry']).buffer(0) for f in Z]).buffer(0.0012); PB=prep(GS)
pickle.dump(GS,open(W+'gs.pkl','wb'))
C=[]
def add(src,sid,name,la,lo,**k):
    if la is None or not PB.contains(Point(lo,la)): return
    C.append(dict(src=src,sid=str(sid),name=(name or '').strip(),la=la,lo=lo,**k))
# A: Archdiocese of Santiago parish directory (name, address, comuna; placed later)
for p in json.load(open(R+'arq_parishes.json')):
    C.append(dict(src='A',sid=p['slug'],name='Parroquia '+p['n'],la=None,lo=None,addr=p['addr'],com=p['com'],web=p['web'],zona=p['zona']))
# G: GCatholic church lists (Archdiocese of Santiago, dioceses of San Bernardo and Melipilla, with map points)
for g in json.load(open(R+'gcatholic.json')):
    add('G',g['url'],g['names'][0],g['la'],g['lo'],dio=g['dio'],typ=g['typ'],place=g['place'],gnames=g['names'])
# O: OpenStreetMap
o=pickle.load(open(W+'osm.pkl','rb'))
for typ,i,la,lo,t in o['pow']:
    if la is None: continue
    add('O',typ+str(i),t.get('name') or t.get('official_name') or '',la,lo,tags={k:v for k,v in t.items() if k in('denomination','religion','amenity','building','name','operator','website','contact:website','alt_name','official_name','disused','abandoned','historic','addr:street','addr:housenumber')})
# V: Overture Maps places
c=duckdb.connect()
for r in c.execute("select id,name,cat,confidence,websites,addresses[1].freeform,la,lo,operating_status from '"+R+"ov.parquet'").fetchall():
    add('V',r[0],r[1],r[6],r[7],cat=r[2],conf=r[3],web=(r[4] or [None])[0],addr=r[5],st=r[8])
import collections;print(collections.Counter(x['src'] for x in C))
pickle.dump(C,open(W+'cands.pkl','wb'))
