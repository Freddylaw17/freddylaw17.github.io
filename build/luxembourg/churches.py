# Churches for the Luxembourg map: OpenStreetMap places of worship (church buildings, not wayside chapels or
# shrines), Wikidata church buildings, and the non-Catholic directory seeds (seeds.py) geocoded with BD-Adresses.
import json,csv,re,unicodedata,collections,math
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
O='/tmp/lx/'
def nz(s): s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower();return re.sub(r'[^a-z0-9]','',s)
L=json.load(open(O+'raw/limadmin.geojson'));CTRY=shape(L['pays']['features'][0]['geometry']).buffer(0)
def dist(a,b,c,d): return math.hypot((a-c)*111200,(b-d)*111320*math.cos(math.radians(a)))
EXCL=re.compile(r'jehovah|témoins|temoins|mormon|latter|saints des derniers|christian_science|science chrétienne|iglesia ni cristo|iglesia_ni_cristo|essén|essen|martinist|scientolog|spiritualist|unitarian|christadelph|swedenborg',re.I)
BADP={'wayside_chapel','wayside_shrine','wayside_cross','lourdes_grotto'};BADB={'wayside_chapel','wayside_shrine','shrine','grotto'}
DEN={'catholic':'C','roman_catholic':'C','orthodox':'O','greek_orthodox':'O','russian_orthodox':'O','serbian_orthodox':'O','romanian_orthodox':'O','coptic_orthodox':'O','anglican':'E','lutheran':'L','protestant':'U','reformed':'R','evangelical':'F','baptist':'B','pentecostal':'T','seventh_day_adventist':'A','new_apostolic':'N'}
CHAP=re.compile(r'kapell|chapelle|chapel|kapelle|oratoire|bildchen|klaus\b',re.I)
osm=[]
FIXG={'w207233997':'I','n2140152396':'B','n2138273388':'T','w161818104':'C'};DROPN={'n5065229698','n5637500443','n2056803053'}  # checked by hand: two forest/field sites, three non-Catholic halls without a denomination tag
drop=collections.Counter()
for k,i,la,lo,t in json.load(open(O+'osm_pow.json')):
    if not CTRY.contains(Point(lo,la)): continue
    n=t.get('name','');d=t.get('denomination','')
    if EXCL.search(d+' '+n): drop['excluded body']+=1;continue
    if t.get('place_of_worship') in BADP or t.get('building') in BADB: drop['wayside chapel or shrine']+=1;continue
    if t.get('building')=='chapel' or CHAP.search(n): drop['chapel']+=1;continue
    if not n and t.get('building')!='church': drop['unnamed, not a church building']+=1;continue
    if f'{k}{i}' in DROPN: drop['not a church (checked)']+=1;continue
    g=FIXG.get(f'{k}{i}') or DEN.get(d,'C' if not d else None)
    if g is None: print('denom?',d,n);g='I'
    osm.append(dict(n=n,g=g,la=la,lo=lo,osm=f'{k}{i}',wd=t.get('wikidata',''),w=t.get('website') or t.get('contact:website') or '',src=['osm'],
        addr=' '.join(x for x in [t.get('addr:street',''),t.get('addr:housenumber','')] if x),pc=t.get('addr:postcode',''),d=d))
# collapse node+building duplicates of the same church
osm.sort(key=lambda c:(0 if c['osm'][0]!='n' else 1))
C=[]
for c in osm:
    m=next((x for x in C if dist(x['la'],x['lo'],c['la'],c['lo'])<40 and (nz(x['n'])==nz(c['n']) or not c['n'] or not x['n'])),None)
    if m:
        for f in ('n','wd','w','addr','pc'):
            if not m[f] and c[f]: m[f]=c[f]
        drop['duplicate OSM object']+=1;continue
    C.append(c)
print('osm kept',len(C),dict(drop))
# Wikidata church buildings
WD=json.load(open(O+'raw/wd.json'))['results']['bindings'];seen={}
OKI={'church building','parish church','Catholic cathedral','abbey church','Jesuit church','basilica','cathedral','Catholic church building'}
for b in WD:
    q=b['i']['value'].rsplit('/',1)[1]
    lo,la=map(float,re.findall(r'[-\d.]+',b['coord']['value'])[:2])
    seen.setdefault(q,dict(q=q,la=la,lo=lo,n=(b.get('fr') or b.get('lb') or b['iLabel'])['value'],lb=b.get('lb',{}).get('value',''),inst=set(),rel=set()))
    seen[q]['inst'].add(b['instLabel']['value']);seen[q]['rel'].add(b.get('relLabel',{}).get('value',''))
nadd=nmatch=0
for q,w in seen.items():
    if not CTRY.contains(Point(w['lo'],w['la'])): continue
    m=next((c for c in C if c['wd']==q),None) or min(C,key=lambda c:dist(c['la'],c['lo'],w['la'],w['lo']))
    if m['wd']==q or dist(m['la'],m['lo'],w['la'],w['lo'])<120:
        m['wd']=m['wd'] or q;m['src'].append('wd');nmatch+=1
        if not m['n']: m['n']=w['n']
        continue
    if not (w['inst']&OKI) or 'chapel' in w['inst'] or re.search(r'^Q\d+$',w['n']) or CHAP.search(w['n']+' '+w['lb']): continue
    rel=' '.join(w['rel'])
    g='O' if 'Orthodox' in rel else 'U' if 'Protestant' in rel else 'C'
    C.append(dict(n=w['n'],g=g,la=w['la'],lo=w['lo'],osm='',wd=q,w='',src=['wd'],addr='',pc='',d=''));nadd+=1
print('wikidata matched',nmatch,'added',nadd)
# directory seeds
R=list(csv.DictReader(open(O+'raw/addresses.csv',encoding='utf-8-sig'),delimiter=';'))
I={(r['code_postal'],nz(r['rue']),r['numero'].upper()):r for r in R};I2=collections.defaultdict(list);I3=collections.defaultdict(list)
for r in R: I2[(r['code_postal'],r['numero'].upper())].append(r);I3[nz(r['localite'])].append(r)
exec(open(O+'build/seeds.py').read())
for name,g,net,st,no,pc,loc,src,web,lt in S:
    r=I.get((pc,nz(st),no.upper()))
    if not r and st:
        c=[x for x in I2[(pc,no.upper())] if nz(st)[-6:] in nz(x['rue']) or nz(x['rue'])[-6:] in nz(st)];r=c[0] if c else None
    p='address'
    if not r and st:
        c=[x for x in R if x['code_postal']==pc and nz(st)[-8:] in nz(x['rue'])];r=c[len(c)//2] if c else None;p='street'
    if r: la,lo=float(r['lat_wgs84']),float(r['lon_wgs84'])
    else:
        c=I3[nz(loc)];la=sum(float(x['lat_wgs84']) for x in c)/len(c);lo=sum(float(x['lon_wgs84']) for x in c)/len(c);p='locality'
    s=src.split(',')
    m=next((c for c in C if not c.get('seeded') and dist(c['la'],c['lo'],la,lo)<90 and (c['g']==g or c['g'] in ('I','F') or (c['g']!='C' and g in ('I','F')))),None)
    if m and g!='C':
        m.update(n=name,net=net,lt=lt,addr=f'{no} {st}'.strip(),pc=pc,p=p,g=g,seeded=1);m['w']=m['w'] or web;m['src']=sorted(set(m['src']+s));continue
    C.append(dict(seeded=1,n=name,g=g,la=la,lo=lo,osm='',wd='',w=web,src=s,addr=f'{no} {st}'.strip() if st else '',pc=pc,d='',net=net,lt=lt,p=p))
NETO={'n2138273388':('Centre d\'Accueil Universel (Igreja Universal do Reino de Deus)','Universal Church of the Kingdom of God',['Portuguese','French'])}
for c in C:
    if c['osm'] in NETO: c['n'],c['net'],c['lt']=NETO[c['osm']]
    c.pop('seeded',None)
    c.setdefault('p','address' if c['src']!=['wd'] else 'building');c.setdefault('net','');c.setdefault('lt',[])
    if c['osm'] and c['p']=='address': c['p']='building'
    if not c['n']: c['n']='Church'
json.dump(C,open(O+'churches0.json','w'),ensure_ascii=False)
print(len(C),collections.Counter(c['g'] for c in C),collections.Counter(tuple(sorted(set(c['src']))) for c in C).most_common(12))
