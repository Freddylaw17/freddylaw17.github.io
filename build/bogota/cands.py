# Collect every candidate church record from the five public sources, inside Bogotá D.C.
import json,glob,pickle,sys,duckdb,re
sys.path.insert(0,'/tmp/bo/build')
from shapely.geometry import shape,Point
from shapely.ops import unary_union
from shapely.prepared import prep
import geocode as G
R='/tmp/bo/raw/';W='/tmp/bo/work/'
BOG=unary_union([shape(f['geometry']).buffer(0) for f in json.load(open(R+'loc_0.geojson'))['features']]); PB=prep(BOG)
C=[]
def add(src,sid,name,la,lo,**k):
    if la is None or not PB.contains(Point(lo,la)): return
    C.append(dict(src=src,sid=str(sid),name=(name or '').strip(),la=la,lo=lo,**k))
# A: Archdiocese of Bogotá parish directory (name + address; contacts never kept)
arq=json.load(open(R+'arq_parishes.json')); ng=0
for p in arq:
    g=G.geocode(p['addr']) if p['addr'] else None
    if g: add('A',p['g'],'Parroquia '+p['n'],g['la'],g['lo'],addr=p['addr'],gq=g['q'])
    else: ng+=1; C.append(dict(src='A',sid=p['g'],name='Parroquia '+p['n'],la=None,lo=None,addr=p['addr'],gq='none'))
G.save(); print('archdiocese',len(arq),'not geocoded',ng)
# R: Secretaría Distrital de Gobierno "Organización religiosa" register (points; phone/e-mail/web never kept)
for f in json.load(open(R+'orgrel.json'))['features']:
    a=f['attributes']; add('R',a['OBJECTID'],a['ORGANIZACION_RELIGIOSA'],f['geometry']['y'],f['geometry']['x'],ent=a['ENTIDAD_RELIGIOSA'],addr=a['DIRECCION'],barrio=a['BARRIO'])
# I: IDECA geographic names (CULT class), IDECA and SDCRD records only
for g in glob.glob(R+'ng_*.json'):
    for f in json.load(open(g)).get('features',[]):
        a=f['attributes']
        if a['NGECLASIFI']!='CULT' or 'Turismo' in (a['NGEFUENTE'] or ''): continue
        add('I',a['NGEIDENTIF'],a['NGENOMBRE'],f['geometry']['y'],f['geometry']['x'],alt=a['NGENALTERN'])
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
