# Copenhagen churches: merge OpenStreetMap, the Ministry's register of recognised religious communities (Trossamfundsregistret),
# the Folkekirken/KIT/Tværkulturelt Center migrant church map (migrantmenigheder.dk), FrikirkeNet members and Vineyard Denmark;
# Wikidata as confirmation. Classify family; leave out non-mainstream groups, institutional chapels, orders and office addresses.
import json,re,math,collections,sys
import geopandas as gpd,pandas as pd
from shapely.geometry import Point
from shapely.prepared import prep
sys.path.insert(0,'/tmp/cp/build');from geo import geocode,fold
W='/tmp/cp/';R=W+'raw/'
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326);MO=prep(U.union_all())
def inA(la,lo): return MO.contains(Point(lo,la))
def dist(a,b): return math.hypot((a[0]-b[0])*111200,(a[1]-b[1])*111320*0.5634)
STOP=set('kirke kirken kirkes kirkens menighed menigheden menigheds church copenhagen kobenhavn kobenhavns kbh international internationale sankt skt st the of and i af og for den det de in denmark danmark dansk danske christian kristne kristen kristent sogn sognekirke frikirke frikirken centre center ministry ministries'.split())
def toks(s): return {t for t in re.sub(r'[^0-9a-z ]',' ',fold(s)).split() if len(t)>2 and t not in STOP}
EXCL=re.compile(r"jehova|rigssal|sidste dages hellige|templet i k|mormon|brunstad|kristensamfundet|katolsk[- ]apostolsk|christian science|kristen videnskab|forenings?kirke|unification|kristi menighed i k|scientolog|guds kirke verdensmission|world mission society",re.I)
INST=re.compile(r"hospital|sygehus|fængsel|fængsels|arrest|kapel\b|kapellet|ligkapel|kirkegård|slotskirke|plejehjem|hospice|kollegi|universitets|lufthavn|militær|garnison(?!s kirke)|søstre|kloster|ordenssamfund|benediktiner|kongregation",re.I)
recs=[]
def add(**k): k.setdefault('w','');k.setdefault('den','');k.setdefault('lt',[]);k.setdefault('a','');recs.append(k)
# ---- 1. OpenStreetMap
LUTH_FOREIGN=re.compile(r'svensk|gustaf|norsk|sjømann|sjomann|kong haakon|tysk|sankt petri|sankt petri|finsk|islandsk|færøsk|international church|american',re.I)
for k,i,la,lo,t in json.load(open(W+'osm_pow.json')):
    if not inA(la,lo): continue
    n=t.get('name') or t.get('name:da') or ''
    d=(t.get('denomination') or '').lower()
    add(src='osm',ids=['osm%s%d'%(k,i)],n=n,la=la,lo=lo,den=d,w=t.get('website') or t.get('contact:website') or '',bld=t.get('building',''),
        a=(t.get('addr:street','')+' '+t.get('addr:housenumber','')).strip(),op=t.get('operator',''),en=t.get('name:en',''))
# ---- 2. register of recognised religious communities (Christian)
DROPREG=re.compile(r'^(Baptistkirken i Danmark|Den Katolske Kirke i Danmark|Metodistkirken i Danmark|Frelsens Hær|Københavns Bibeltrænings Center|Forening Evangelist|Den Internationale Kristne Ambassade|Nazaræerens Kirke)',re.I)
for r in json.load(open(R+'tsreg.json')):
    if r['cat']!='Kristne' or DROPREG.search(r['n']): continue
    a=re.sub(r'^'+re.escape(r['n'])+r',\s*','',r['a'])
    if not re.search(r'\b\d{4}\b',a): continue
    ll,how=geocode(a)
    if not ll or not inA(*ll): continue
    priv=bool(re.search(r'c/o|\b(st|kl|kld)\.?\s*(tv|th|mf)?\b\.?,|\b\d+\.?\s*(tv|th|sal|mf)\b|\bst\.?\s?(tv|th)\b|,\s*\d\.\s*,',a,re.I))
    add(src='reg',ids=['reg'+r['id']+r['type'][:3]],n=r['n'],la=ll[0],lo=ll[1],a=a,w=r['w'],parent=r['parent'] if r['type']!='community' else '',priv=priv)
# ---- 3. migrant church map (churches only, not choirs; precise addresses only; contacts never kept)
LANG={'15':'Amharic','75':'Arabic','18':'Armenian','150':'Assyrian','81':'Burmese','151':'Chin','16':'English','77':'Persian (Farsi)','110':'Finnish','20':'French','112':'Faroese','147':'Greek','114':'Greenlandic','85':'Indonesian','116':'Icelandic','127':'Italian','149':'Chaldean (Neo-Aramaic)','63':'Kinyarwanda','61':'Kirundi','90':'Korean','131':'Croatian','133':'Lithuanian','135':'Macedonian','93':'Malayalam','88':'Mandarin','108':'Nepali','118':'Norwegian','129':'Polish','104':'Portuguese','137':'Romanian','145':'Russian','139':'Serbian','105':'Spanish','120':'Swedish','19':'Swahili','84':'Tagalog','95':'Tamil','98':'Thai','51':'Tigrinya','17':'Twi','141':'German','143':'Ukrainian','101':'Urdu','102':'Vietnamese'}
RET={'41':'lutheran','38':'mainline','48':'pentecostal','27':'catholic','22':'orthodox','45':'oriental'}
for d in json.load(open(R+'web/mm.json')):
    cats=d.get('categories') or [c for c in (d.get('category') or '').split(',') if c]
    if '35' in cats or re.search(r'\bkor\b|choir|gospel/solo|kirkesang|tromme|dans\b',d['title'],re.I): continue
    la,lo=float(d['lat']),float(d['lng'])
    if not inA(la,lo): continue
    adr=d['address']
    if not re.search(r'\d',re.sub(r'\b\d{4}\b','',adr)): continue   # town only: cannot be placed
    ll,how=geocode(adr)
    if ll and dist(ll,(la,lo))<400: la,lo=ll
    lt=[LANG[c] for c in cats if c in LANG]
    ret=[RET[c] for c in cats if c in RET]
    add(src='mm',ids=['mm'+d['id']],n=re.sub(r'\s+',' ',d['title']).strip(),la=la,lo=lo,a=re.sub(r',?\s*(Danmark|Kongeriget Danmark)\s*$','',adr).strip(),w=(d.get('link') or '').strip().replace('\ufeff',''),lt=lt,ret=ret)
# ---- 4. FrikirkeNet members (churches only)
for l in open(R+'frikirkenet.txt'):
    typ,net,nm,adr=[x.strip() for x in l.split('|')]
    if typ!='Kirke' or re.search(r'Ambassade|Integrations|Børn & Tro',nm): continue
    adr=adr.replace('Ahornevej','Ahornvej')
    ll,how=geocode(adr)
    if not ll or not inA(*ll): continue
    add(src='fk',ids=['fk'+re.sub(r'\W','',nm)[:20]],n=nm,la=ll[0],lo=ll[1],a=adr,net=net)
# ---- 5. Vineyard Denmark
for d in json.load(open(R+'web/vy.json')):
    la,lo=float(d['lat']),float(d['lng'])
    if inA(la,lo): add(src='vy',ids=['vy'+d['id']],n=d['store'],la=la,lo=lo,a=d['address'],w=d.get('url',''),net='Vineyard')
print(collections.Counter(r['src'] for r in recs))
json.dump(recs,open(W+'recs0.json','w'),ensure_ascii=False)
