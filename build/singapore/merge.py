import json,re,math,collections,sys
sys.path.insert(0,'build')
from common import FAM,FN,family,langs,title
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
SZ=json.load(open('raw/sz_bnd.geojson'))['features']
polys=[shape(f['geometry']) for f in SZ]; tree=STRtree(polys)
def locate(la,lo):
    p=Point(lo,la)
    for i in tree.query(p):
        if polys[i].contains(p): return SZ[i]['properties']
    # nearest within 300 m (coastline)
    i=tree.nearest(p)
    if polys[i].distance(p)<0.003: return SZ[i]['properties']
    return None
def dist(a,b,c,d): return math.hypot((a-c)*111320,(b-d)*111320*math.cos(math.radians(1.35)))
STOP={'church','the','of','singapore','ltd','limited','sg','and','chapel','in','congregation','english','service','centre','center','christian'}
def toks(n):
    n=n.lower().replace('bible-presbyterian','bp').replace('bible presbyterian','bp').replace("'s",'').replace('st.','st')
    return {t for t in re.findall(r'[a-z0-9]+',n) if t not in STOP}
reg=json.load(open('churches_reg.json'))['cong']
geo=json.load(open('geocache.json'))
for c in reg:
    if c['la'] is None and isinstance(geo.get(c['z']),list): c['la'],c['lo']=geo[c['z']]; c['p']='postcode'
OFFICE={'309936'}  # Methodist Centre, 70 Barker Road: an office, not a place of worship
for c in reg:
    if c['z'] in OFFICE: c['office']=True; c['la']=c['lo']=None; c['p']=None
NONTRIN=re.compile(r'true jesus|latter|mormon|kingdom hall|jehovah|christian science|christadelphian|iglesia ni cristo|unification',re.I)
osm=[]
for typ,oid,la,lo,t in json.load(open('osm/pow.json')):
    n=t.get('name:en') or t.get('name') or ''
    if la is None or not n or NONTRIN.search(n) or NONTRIN.search(t.get('denomination','')): continue
    if t.get('denomination') in ('jehovahs_witness','mormon','latter-day_saints','iglesia_ni_cristo'): continue
    if not locate(la,lo): continue
    osm.append(dict(osm=f'{typ}{oid}',n=n,la=la,lo=lo,t=t))
print('OSM in SG',len(osm))
used=set(); matched=0
for c in reg:
    ct=toks(c['n'])
    if not ct: continue
    best=None
    for o in osm:
        ot=toks(o['n'])
        if not ot: continue
        j=len(ct&ot)/len(ct|ot)
        d=dist(c['la'],c['lo'],o['la'],o['lo']) if c['la'] is not None else None
        ok=(j>=0.99 and (d is None or d<5000)) or (j>=0.5 and d is not None and d<400) or (d is not None and d<60 and j>0)
        if ok and (best is None or (j,-(d or 0))>best[0]): best=((j,-(d or 0)),o,d)
    if best:
        o=best[1]; matched+=1; c['osm']=o['osm']; used.add(o['osm'])
        if c['la'] is None or c.get('flat') or (best[2] and best[2]>150):
            c['la'],c['lo']=o['la'],o['lo']; c['p']='building'
        elif best[2] is not None and best[2]<=150: c['p']='building'
        c['ev']='Charity Portal; OpenStreetMap'
print('register matched to OSM',matched)
added=[]
OSMDEN={'roman_catholic':'C','catholic':'C','anglican':'E','methodist':'M','presbyterian':'P','bible-presbyterian':'V','baptist':'B','lutheran':'L','evangelical':'I','assemblies_of_god':'T','pentecostal':'T','charismatic':'T','seventh_day_adventist':'A','armenian_apostolic':'O','mar_thoma_syrian':'O','orthodox':'O','greek_orthodox':'O','russian_orthodox':'O','church_of_christ':'I','brethren':'R'}
for o in osm:
    if o['osm'] in used: continue
    t=o['t']; g=OSMDEN.get(t.get('denomination',''),None) or family(o['n'])
    # same building as a register church with a different name: keep, it may be a second congregation
    near=[c for c in reg if c['la'] is not None and dist(c['la'],c['lo'],o['la'],o['lo'])<40]
    if near and g==near[0]['g'] and t.get('denomination') is None and len(toks(o['n']))<=1: continue
    added.append(dict(id='O'+o['osm'],n=o['n'],legal='',g=g,a=', '.join(x for x in [t.get('addr:housenumber',''),t.get('addr:street','')] if x),z=t.get('addr:postcode',''),la=o['la'],lo=o['lo'],p='building',w=t.get('website',''),ph='',reg='',setup='',status='',lt=langs(o['n']),ti='s',src='OpenStreetMap',osm=o['osm'],ev='OpenStreetMap only'))
print('OSM-only added',len(added), collections.Counter(FN[a['g']] for a in added).most_common())
allc=reg+added
# fallback 1: same postcode or same first address line as an already placed church
bypc={};byad={}
for c in allc:
    if c['la'] is not None:
        if c.get('z'): bypc.setdefault(c['z'],(c['la'],c['lo']))
        k=re.sub(r'\W+',' ',(c.get('a') or '').split(',')[0].upper()).strip()
        if k: byad.setdefault(k,(c['la'],c['lo']))
nf=collections.Counter()
for c in allc:
    if c['la'] is not None or c.get('office') or c.get('flat'): continue
    k=re.sub(r'\W+',' ',(c.get('a') or '').split(',')[0].upper()).strip()
    if c.get('z') in bypc: c['la'],c['lo']=bypc[c['z']]; c['p']='building'; nf['samepc']+=1
    elif k and k in byad: c['la'],c['lo']=byad[k]; c['p']='building'; nf['sameaddr']+=1
# fallback 2: street of the address, nearest house point to nearby postcodes (same first 4 digits)
ADDR=json.load(open('osm/addr.json')); PCS=json.load(open('osm/postcodes.json'))
from churches_helpers import norm_street
bystreet={}
for k,v in ADDR.items():
    hn,st=k.split('|',1); bystreet.setdefault(st,[]).append(v)
pc4={}
for p,v in PCS.items(): pc4.setdefault(p[:4],[]).append(v)
for c in allc:
    if c['la'] is not None or c.get('office') or c.get('flat') or not c.get('a'): continue
    st=norm_street(c['a'])
    pts=bystreet.get(st) if st else None
    z=c.get('z') or ''
    near=pc4.get(z[:4]) if len(z)==6 else None
    if pts and near:
        cy=sum(p[0] for p in near)/len(near); cx=sum(p[1] for p in near)/len(near)
        b=min(pts,key=lambda p:(p[0]-cy)**2+(p[1]-cx)**2)
        c['la'],c['lo']=b; c['p']='street'; nf['street+pc']+=1
    elif near and len(near)>=3:
        ys=sorted(p[0] for p in near); xs=sorted(p[1] for p in near)
        if ys[-1]-ys[0]<0.01 and xs[-1]-xs[0]<0.01:
            c['la'],c['lo']=ys[len(ys)//2],xs[len(xs)//2]; c['p']='postcode area'; nf['pc4']+=1
print('fallbacks',dict(nf))
for c in allc:
    if c['la'] is None: c['b']=c['nt']=''; c['reg5']=''; continue
    pr=locate(c['la'],c['lo'])
    if pr is None: c['b']=c['nt']=''; c['la']=c['lo']=None; c['p']=None; continue
    c['b']=pr['PLN_AREA_N'].title(); c['nt']=pr['SUBZONE_N'].title(); c['szid']=pr['SUBZONE_C']; c['reg5']=pr['REGION_N'].title().replace(' Region','')
print('total',len(allc),'placed',sum(1 for c in allc if c['la'] is not None))
print('unplaced',[ (c['n'],c['a']) for c in allc if c['la'] is None][:60])
json.dump({'fam':FAM,'cong':allc},open('churches_all.json','w'))
