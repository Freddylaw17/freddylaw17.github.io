# Collect every candidate church record from the public sources, inside Caracas (5 municipalities, 32 parishes).
import json,pickle,sys,duckdb,collections
from shapely.geometry import Point
from shapely.ops import unary_union
from shapely.prepared import prep
R='/tmp/ca/raw/';W='/tmp/ca/work/'
A=pickle.load(open(W+'areas.pkl','rb'))
PB=prep(unary_union([d['g'] for d in A['dist']]).buffer(0.0005))
C=[]
def add(src,sid,name,la,lo,**k):
    if la is None or not PB.contains(Point(lo,la)): return
    C.append(dict(src=src,sid=str(sid),name=(name or '').strip(),la=la,lo=lo,**k))
# G: GCatholic church lists (Archdiocese of Caracas, dioceses of Petare and Los Teques); only churches (c1/c3/c4)
for g in json.load(open(R+'gcatholic.json')):
    if g['typ'][:2] not in('c1','c3','c4'): continue
    add('G',g['url'].split('/')[-1],g['names'][0],g['la'],g['lo'],dio=g['dio'],gurl=g['url'],approx=g['approx'])
for w in json.load(open(R+'wd_ch.json')):
    n=w['n'][:1].upper()+w['n'][1:]
    add('W',w['q'],n,w['la'],w['lo'],tags={'denomination':{'catolicismo':'catholic','anglicanismo':'anglican','Iglesia apostólica armenia':'armenian_apostolic'}.get(w['d'],'')})
o=pickle.load(open(W+'osm.pkl','rb'))
for typ,i,la,lo,t in o['pow']:
    if la is None: continue
    add('O',typ+str(i),t.get('name') or t.get('official_name') or '',la,lo,tags={k:v for k,v in t.items() if k in('denomination','religion','amenity','building','name','operator','website','contact:website','alt_name','official_name','disused','abandoned','historic')})
c=duckdb.connect()
for r in c.execute("select id,name,cat,confidence,websites,addresses[1].freeform,la,lo,operating_status from '"+R+"ov.parquet'").fetchall():
    add('V',r[0],r[1],r[6],r[7],cat=r[2],conf=r[3],web=(r[4] or [None])[0],addr=r[5],st=r[8])
print(collections.Counter(x['src'] for x in C))
pickle.dump(C,open(W+'cands.pkl','wb'))
