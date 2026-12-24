# Collect every candidate church record from the public sources, inside Lima Metropolitana (Lima + Callao, 50 districts).
import json,pickle,sys,duckdb,re
sys.path.insert(0,'/tmp/li/build')
from shapely.geometry import Point
from shapely.ops import unary_union
from shapely.prepared import prep
R='/tmp/li/raw/';W='/tmp/li/work/'
A=pickle.load(open(W+'areas.pkl','rb'))
LIM=unary_union([d['g'] for d in A['dist']]); PB=prep(LIM)
C=[]
def add(src,sid,name,la,lo,**k):
    if la is None or not PB.contains(Point(lo,la)): return
    C.append(dict(src=src,sid=str(sid),name=(name or '').strip(),la=la,lo=lo,**k))
# A: Archdiocese of Lima parish finder (name, address, point; phones and e-mails never kept)
for i,p in enumerate(json.load(open(R+'arz.json'))): add('A','arz%d'%i,p['n'],p['la'],p['lo'],addr=p['addr'],dio='Archdiocese of Lima')
# L: Diocese of Lurín parish list (name + address only, no points; placed by name below; contacts never kept)
for i,p in enumerate(json.load(open(R+'lurin_parishes.json'))):
    C.append(dict(src='L',sid='lur%d'%i,name='Parroquia '+p['n'].title().replace(' De ',' de ').replace(' Del ',' del ').replace(' La ',' la ').replace(' Y ',' y '),la=None,lo=None,addr=p['addr'],dio='Diocese of Lurín'))
# G: GCatholic church lists (Archdiocese of Lima, dioceses of Callao and Chosica)
for i,g in enumerate(json.load(open(R+'gcatholic.json'))):
    if g['typ'][:2] not in('c1','c3','c4'): continue
    add('G',g['url'].split('/')[-1],g['names'][0],g['la'],g['lo'],dio=g['dio'],gurl=g['url'])
# O: OpenStreetMap
o=pickle.load(open(W+'osm.pkl','rb'))
for typ,i,la,lo,t in o['pow']:
    if la is None: continue
    add('O',typ+str(i),t.get('name') or t.get('official_name') or '',la,lo,tags={k:v for k,v in t.items() if k in('denomination','religion','amenity','building','name','operator','website','contact:website','alt_name','official_name','disused','abandoned','historic')})
# V: Overture Maps places
c=duckdb.connect()
for r in c.execute("select id,name,cat,confidence,websites,addresses[1].freeform,la,lo,operating_status from '"+R+"ov.parquet'").fetchall():
    add('V',r[0],r[1],r[6],r[7],cat=r[2],conf=r[3],web=(r[4] or [None])[0],addr=r[5],st=r[8])
import collections;print(collections.Counter(x['src'] for x in C))
pickle.dump(C,open(W+'cands.pkl','wb'))
