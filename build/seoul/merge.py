import json,re,collections,math
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
W='/tmp/seoul/'
C=json.load(open(W+'dir_geo2.json'))
O=json.load(open(W+'raw/osm_ch.json'))['elements']
F=json.load(open(W+'raw/dongs_osm.geojson'))['features'];polys=[shape(f['geometry']) for f in F];tree=STRtree(polys)
def where(la,lo):
    if la is None: return None
    p=Point(lo,la)
    for i in tree.query(p):
        if polys[i].contains(p): return int(i)
    return None
BAD=re.compile(r'성비오\s?10세회|신천지|하나님의\s?교회|하나남의교회|세계복음선교|통일교|가정연합|세계평화통일|여호와|왕국회관|후기\s?성도|몰몬|모르몬|만민중앙|기쁜소식|구원파|기독교복음침례회|대한예수교침례회|은혜로교회|기독교복음선교회|JMS|다락방|세계복음화|천부교|전도관|삼육|크리스천\s?사이언스|Kingdom Hall|Jehovah|Latter|Shincheonji|World Mission Society|Unification',re.I)
BADDEN={'mormon','jehovahs_witness','여호와의증인','unification','new_apostolic','christian_science','shincheonji','iglesia_ni_cristo'}
def fam(n,den):
    'family from name and denomination'
    s=(n or '')+' '+(den or '')
    for k,v in [('안식일|재림|adventist','Seventh-day Adventist'),('성공회|anglican','Anglican'),(r'^(한국|서울)?\s*정교회|정교회\s*(성당|대성당)|니콜라스|orthodox','Orthodox'),('성당|천주교|catholic','Catholic'),('장로|presbyterian','Presbyterian'),('감리|methodist','Methodist'),('성결|holiness|nazarene|나사렛','Holiness'),(r'순복음|하나님의\s?성회|pentecostal|full_gospel','Pentecostal'),('침례|baptist','Baptist'),('구세군|salvation','Salvation Army'),('루터교|lutheran','Lutheran'),(r'그리스도의\s?교회|church_of_christ','Churches of Christ')]:
        if re.search(k,s,re.I): return v
    return 'Protestant, other or not stated'
def key(n):
    n=re.sub(r'\(.*?\)','',n or '')
    n=re.sub(r'\(재단\)|유지재단|한국|주교좌|약현|천주교|대한예수교장로회|기독교대한감리회|기독교대한성결교회|기독교한국침례회|예수교대한성결교회|한국기독교장로회|대한성공회|합동|통합|서울대교구','',n)
    n=re.sub(r'\s|교회|성당|감리|장로|church|cathedral','',n,flags=re.I)
    return n
osm=[];drop=collections.Counter()
for e in O:
    t=e['tags'];n=t.get('name:ko') or t.get('name')
    la,lo=(e['lat'],e['lon']) if 'lat' in e else (e['center']['lat'],e['center']['lon'])
    if not n: drop['no name']+=1;continue
    if BAD.search(' '.join([n,t.get('denomination',''),t.get('name:en','')])) or t.get('denomination') in BADDEN: drop['non-mainstream']+=1;continue
    a=where(la,lo)
    if a is None: drop['outside Seoul']+=1;continue
    if re.search(r'연합회$',n): drop['not a congregation']+=1;continue
    if re.search(r'기도원|수도원|수녀원|신학|선교회|선교센터|채플|채플실|교목|기념관|성지|묘역|박물관',n) and not re.search(r'교회|성당',n): drop['not a congregation']+=1;continue
    if re.search(r'수도회|수녀회|교육관|회관|센터|출판|감시초소|사무소|컨테이너|^Sculpture$|^gged$|^Catacomb$|교육원|두란노관|블레싱하우스|성이냐시오관|보훈병원|^대성당$|본당$|플러스빌|대학교|Bobby Chapel',n): drop['not a congregation']+=1;continue
    n=re.sub(r'(평강|하늘비전|동서울소망)교$',r'\1교회',n)
    den=t.get('denomination','')
    if den in('catholic','roman_catholic') and not re.search(r'성당|천주교|Cathedral|Catholic',n,re.I): den=''
    osm.append(dict(oid=f"{e['type'][0]}{e['id']}",n=n,ne=t.get('name:en',''),la=la,lo=lo,a=a,fam=fam(' '.join([n,t.get('name',''),t.get('name:en','')]),den),k=key(n),web=t.get('website') or t.get('contact:website') or ''))
print('osm kept',len(osm),drop)
# merge
def dist(a,b,c,d): return math.hypot((a-c)*110574,(b-d)*88200)
used=set();m=collections.Counter()
for c in C:
    if c['p']=='area': c['p']='dong'
    c['k']=key(c['n']);c['osm']=None
    lim={'address':400,'near':500,'postcode':800,'street':1500,'dong':2500}.get(c['p'],0)
    best=None
    for j,o in enumerate(osm):
        if j in used or not c['k'] or o['k']!=c['k']: continue
        if (o['fam']=='Seventh-day Adventist')!=(c['fam']=='Seventh-day Adventist'): continue
        if c['la'] is None: continue
        dd=dist(c['la'],c['lo'],o['la'],o['lo'])
        if c['fam']=='Catholic' and o['fam']=='Catholic': lim=max(lim,3000)
        if dd<=lim and (best is None or dd<best[0]): best=(dd,j)
    if best:
        o=osm[best[1]];used.add(best[1]);c['osm']=o['oid'];c['la'],c['lo']=o['la'],o['lo'];c['p']='building';m['merged']+=1
        if not c['web'] and o['web']: c['web']=o['web']
        c['ne']=o['ne']
print(m,'directory',len(C))
out=[]
for c in C:
    a=where(c['la'],c['lo'])
    out.append(dict(id=c['id'],n=c['n'],ne=c.get('ne',''),fam=c['fam'],den=c['den'],ti='d',src=c['src'],p=c['p'] if a is not None else 'none',la=c['la'] if a is not None else None,lo=c['lo'] if a is not None else None,a=a,gu=c['gu'],addr='' if c['home'] else c['addr'],home=c['home'],web=c['web'],fd=c.get('fd',''),osm=c['osm']))
for j,o in enumerate(osm):
    if j in used: continue
    out.append(dict(id='osm-'+o['oid'],n=o['n'],ne=o['ne'],fam=o['fam'],den='',ti='s',src='osm',p='building',la=o['la'],lo=o['lo'],a=o['a'],gu=F[o['a']]['properties']['gu'],addr='',home=False,web=o['web'],fd='',osm=o['oid']))
# OSM-only Catholic points that repeat a directory parish (second OSM point, other spelling)
def ck(n): return re.sub(r'\(.*?\)|천주교|순교성지|기념|대성당|성당|교회|Cathedral|\s|동|-|dong','',n,flags=re.I).lower().replace('banghwa3','방화3')
DC=[c for c in out if c['ti']=='d' and c['fam']=='Catholic' and c['la'] is not None]
keep=[];dup=[]
for c in out:
    if c['ti']=='s' and c['fam']=='Catholic':
        k=ck(c['n'])
        if any(dist(c['la'],c['lo'],d['la'],d['lo'])<1500 and k and (k in ck(d['n']) or ck(d['n']) in k) for d in DC) or c['n']=='고속터미널성당': dup.append(c['n']);continue
    keep.append(c)
out=keep;print('catholic duplicates dropped',dup)
# home addresses: place at area centre
for c in out:
    if c['home'] and c['a'] is not None:
        pt=polys[c['a']].representative_point();c['la'],c['lo']=pt.y,pt.x;c['p']='area'
print(len(out),collections.Counter(c['ti'] for c in out),collections.Counter(c['p'] for c in out),collections.Counter(c['fam'] for c in out).most_common())
json.dump(out,open(W+'churches_final.json','w'),ensure_ascii=False)
