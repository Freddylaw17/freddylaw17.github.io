# Oslo churches: Kirkesøk (Church of Norway buildings) + curated seeds; geocode with Kartverket; confirm with OSM, Overture, Wikidata, Brønnøysund
import json,re,math,os,subprocess,urllib.parse,unicodedata,duckdb
exec(open('/tmp/os/build/seeds.py').read())
W='/tmp/os/'
def fold(s): return ''.join(c for c in unicodedata.normalize('NFD',(s or '').lower()) if unicodedata.category(c)!='Mn').replace('ø','o').replace('æ','ae').replace('å','a')
STOP={'kirke','kirken','church','oslo','menighet','sokn','the','i','of','og','den','det','st','sankt','kyrkan','kapell','chapel','norge','norway','international','kristne'}
def toks(s): return {w for w in re.sub(r'[^a-z0-9]+',' ',fold(s)).split() if len(w)>2 and w not in STOP}
def d(a,b,c,e): return math.hypot((a-c)*111200,(b-e)*111320*math.cos(math.radians(59.9)))
def naddr(a): 
    a=fold(a).replace("'",'');a=re.sub(r'\bgt\b','gate',a);a=re.sub(r'[^a-z0-9 ]','',a);a=re.sub(r'\s+',' ',a).strip()
    m=re.match(r'(.*?)\s*(\d+)\s*([a-z]?)\b',a);return (m.group(1),m.group(2)) if m else (a,'')
CACHE=W+'raw/geocode.json';GC=json.load(open(CACHE)) if os.path.exists(CACHE) else {}
def geocode(a):
    if a not in GC:
        u='https://ws.geonorge.no/adresser/v1/sok?kommunenummer=0301&treffPerSide=3&sok='+urllib.parse.quote(a)
        r=json.loads(subprocess.run(['curl','-s','-m','30',u],capture_output=True,text=True).stdout)
        GC[a]=[(x['adressetekst'],x['representasjonspunkt']['lat'],x['representasjonspunkt']['lon']) for x in r.get('adresser',[])]
        json.dump(GC,open(CACHE,'w'),ensure_ascii=False)
    return GC[a][0] if GC[a] else None
OSM=[x for x in json.load(open(W+'osm_pow.json'))]
OV=duckdb.sql("select name,cat,lo,la,addresses,websites from '/tmp/os/raw/ov.parquet' where cat in ('christian_place_of_worship','place_of_worship','religious_organization')").fetchall()
def ovaddr(a):
    try: return a[0]['freeform'] or ''
    except Exception: return ''
OV=[(n,lo,la,ovaddr(a)) for n,c,lo,la,a,w in OV]
WD=json.load(open(W+'raw/wd.json'))['results']['bindings']
WD=[(x['cLabel']['value'],*map(float,re.findall(r'[-\d.]+',x['coord']['value'])),x['c']['value'].split('/')[-1]) for x in WD]
BR={e['organisasjonsnummer']:e for e in json.load(open(W+'raw/brreg_enheter.json'))}
KS=json.load(open(W+'raw/kirkesok_oslo.json'))
DROP_KS={'Gol stavkirke, Oslo':'museum building','Slottskapellet, Oslo':'royal palace chapel','Jakob kirke, Oslo':'culture church, no congregation'}
rows=[]
for k in KS:
    if k['description'] in DROP_KS: continue
    nm=re.sub(r', Oslo$','',k['description'])
    rows.append(dict(n=nm,g='N',den='Church of Norway, Diocese of Oslo',a=k['street'],br='',ev='Kirkesøk (Church of Norway building register)',hosted=0,ks=k['id'],la=k['coordinates']['lat'],lo=k['coordinates']['lng'],
        sokn=k['parishName'].title().replace(' Og ',' og '),yr=k.get('constructionYear'),cap=k.get('approvedCapacity')))
for n,g,den,a,br,ev,h in S:
    rows.append(dict(n=n,g=g,den=den,a=a,br=br,ev=ev,hosted=h,ks=None,la=None,lo=None))
used_osm=set()
for r in rows:
    t=toks(r['n'])
    if r['la'] is None:
        gg=geocode(r['a']) or geocode(re.sub(r'(\d+)\s*[A-Za-z]$',r'\1',r['a']))
        if not gg: print('NO GEOCODE',r['n'],r['a']);continue
        r['a_off'],r['la'],r['lo']=gg
    src=[]
    if r['ks']: src.append('ks')
    # OSM: name match within 150 m, or any Christian place of worship within 35 m (not for hosted congregations)
    best=None
    for k,i,la,lo,tg in OSM:
        dd=d(r['la'],r['lo'],la,lo);ot=toks(tg.get('name'))
        if tg.get('denomination') in ('jehovahs_witness','mormon'): continue
        if (dd<150 and t&ot) or (dd<35 and not r['hosted'] and r['g']!='N' or dd<35 and r['g']=='N'):
            if best is None or dd<best[0]: best=(dd,k,i,la,lo,tg.get('name'))
    if best and (r['hosted']==0 or toks(best[5] or '')&t):
        src.append('osm');r['osm']=f'{best[1]}{best[2]}'
        if not r['hosted']: r['la'],r['lo']=best[3],best[4];r['p']='building'
    ra=naddr(r['a'])
    for n,lo,la,fa in OV:
        dd=d(r['la'],r['lo'],la,lo)
        if (dd<200 and t&toks(n)) or (fa and naddr(fa)==ra and (t&toks(n) or not r['hosted'])):
            src.append('ov');break
    for n,lo,la,q in WD:
        if d(r['la'],r['lo'],la,lo)<200 and t&toks(n): src.append('wd');r['wd']=q;break
    if r['br'] and r['br'] in BR: src.append('br')
    r['srcs']=sorted(set(src));r.setdefault('p','building' if r['ks'] else 'address')
# spread congregations that share a building (8 m apart) so every dot can be tapped
from collections import defaultdict
grp=defaultdict(list)
for r in rows: grp[(round(r['la'],4),round(r['lo'],4))].append(r)
for v in grp.values():
    for j,r in enumerate(v[1:],1):
        ang=j*2.4;r['la']+=8*math.sin(ang)/111200;r['lo']+=8*math.cos(ang)/(111320*math.cos(math.radians(59.9)))
import collections
print(len(rows),collections.Counter(r['g'] for r in rows),collections.Counter(len(r['srcs']) for r in rows))
for r in rows:
    if len(r['srcs'])<2: print('ONE',r['n'],r['srcs'],r['a'])
json.dump(rows,open(W+'churches1.json','w'),ensure_ascii=False,indent=0)
