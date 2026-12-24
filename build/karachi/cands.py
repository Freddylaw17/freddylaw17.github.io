# Candidate churches: OSM (HOT raw-data export, religion=christian / church buildings) + Overture places; prints a merged list for hand review.
import json,re,duckdb,math,collections
from shapely.geometry import shape
R='/tmp/kar/raw/';W='/tmp/kar/work/'
def dist(a,b,c,d): return math.hypot((a-c)*111320,(b-d)*101000)
C=[]
for f in json.load(open(R+'karchr/karchr.geojson'))['features']:
    p=f['properties'];nm=(p.get('name') or '');ne=p.get('name_en') or ''
    if not (p.get('religion')=='christian' or p.get('building') in ('church','chapel','cathedral') or (p.get('religion') is None and re.search('church|chapel|cathedral|چرچ|کلیسا|گرجا',nm+' '+ne,re.I))): continue
    pt=shape(f['geometry']).representative_point()
    C.append(dict(src='s',id=p['osm_type'][0]+str(p['osm_id']),n=nm,ne=ne,den=p.get('denomination') or '',la=pt.y,lo=pt.x,w=p.get('website') or '',conf=1.0))
ov=duckdb.connect().execute("select id,name,cat,confidence,websites,addresses,la,lo,operating_status from '"+R+"ov.parquet'").fetchall()
BADO=re.compile(r'masjid|mosque|imam ?bargah|imambargah|dargah|darbar|mazar|shrine|khanqah|madrs|madras|darul|jamat ?khana|eidgah|sabeel|tabaruk|hindu|parsi|mandir|temple of|gurdwara|qabrastan|graveyard|baba\b|shah\b|roohani|ilaj|makkah|aastana|bargah|mehfil|markaz|jamia|islami|seminary|school|college|academy|tv\b|bible society|head office|office|bishop house|presbytery|youth|convent|friary|diocese of|ministr|trust|foundation|calgary|amynabad|manghopir|mustafa',re.I)
for i,n,cat,conf,web,adr,la,lo,st in ov:
    if not n or (st and st!='open'): continue
    if not re.search(r'church|cathedral|chapel|parish|چرچ|کلیسا|گرجا|adventist|salvation army|monastery',n,re.I): continue
    if BADO.search(n) and not re.search(r'church|cathedral|parish',n,re.I): continue
    if abs(la-24.86)<0.0005 and abs(lo-67.01)<0.0005: continue  # city-centre placeholder point
    a=(adr[0]['freeform'] if adr and adr[0] and adr[0].get('freeform') else '') or ''
    C.append(dict(src='o',id='ov:'+i,n=n,ne='',den=cat or '',la=la,lo=lo,w=(web[0] if web else ''),conf=conf,a=a))
json.dump(C,open(W+'cands.json','w'),ensure_ascii=False,indent=0)
C.sort(key=lambda c:(round(c['la'],2),round(c['lo'],2)))
for k,c in enumerate(C):
    near=[j for j,d in enumerate(C) if j!=k and dist(c['la'],c['lo'],d['la'],d['lo'])<150]
    print(k,c['src'],c['id'][-12:],'|',c['n'][:60],'|',c['ne'][:40],'|',c['den'][:22],'|',round(c['la'],5),round(c['lo'],5),round(c['conf'],2),'near',near)
