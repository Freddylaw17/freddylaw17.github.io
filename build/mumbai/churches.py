# Churches: Archdiocese of Bombay parish directory + OpenStreetMap Christian places of worship (mainstream only), inside Greater Mumbai.
import json,pickle,re,collections,math
from shapely.geometry import shape,Point
W='/tmp/mum/work/'
o=pickle.load(open(W+'osm.pkl','rb'));P=json.load(open(W+'parishes.json'))
A=json.load(open(W+'areas.json'))['features'];polys=[shape(f['geometry']) for f in A]
from shapely.ops import unary_union
GM=unary_union(polys).buffer(0.0005)
def inGM(la,lo): return la is not None and GM.contains(Point(lo,la))
def dist(a,b,c,d): return math.hypot((a-c)*110950,(b-d)*105200)
STOP={'church','parish','st','saint','of','the','our','lady','s','r','c','rc','and','chapel','mumbai','cathedral','shrine','forane','orthodox','syrian'}
def toks(n): return set((w[:-1] if len(w)>4 and w.endswith('s') and not w.endswith('ss') else w) for w in re.findall(r'[a-z]+',(n or '').lower().replace('’','').replace("'",'')) if w not in STOP and len(w)>1)
# --- OSM candidates
BAD=re.compile(r'jehovah|kingdom hall|latter|mormon|new apostolic|church in mumbai|local church|witness lee|grotto|\bcross\b(?! church)|inri|sister|adorers|ashram|convent|group\b|trust$|^chapel$',re.I)
osm=[]
for typ,i,la,lo,t in o['pow']+[x for x in o['bchurch']]:
    nm=(t.get('name:en') or t.get('name') or '').strip()
    if la is None or not nm or BAD.search(nm) or not inGM(la,lo): continue
    if re.search(r'^(holy cross)$',nm,re.I): pass
    osm.append(dict(id=typ[0]+str(i),n=nm,la=la,lo=lo,den=(t.get('denomination') or '').lower(),w=t.get('website') or t.get('contact:website') or '',a=' '.join(x for x in [t.get('addr:housenumber',''),t.get('addr:street','')] if x),z=(t.get('addr:postcode') or '').replace(' ','')))
# merge duplicate OSM objects (node + way of same church)
ded=[]
for c in osm:
    if any(dist(c['la'],c['lo'],d['la'],d['lo'])<60 and (toks(c['n'])&toks(d['n']) or not toks(c['n'])) for d in ded): continue
    ded.append(c)
osm=ded;print('osm churches',len(osm))
# --- place names for parish addresses
PL={}
for la,lo,t in o['place']:
    for k in ('name','name:en','alt_name'):
        v=t.get(k)
        if v and re.match(r'^[A-Za-z .\'-]+$',v): PL.setdefault(v.lower(),(la,lo,t.get('place')))
FIX={'cavel':'Kalbadevi','thakurdwar':'Girgaon','sasmira marg':'Worli','pestom sagar':'Chembur','kirol':'Vidyavihar','orlem':'Orlem','dahanukarwadi':'Kandivali West','tembipada':'Bhandup West','vazira naka':'Borivali West','jeri-meri':'Saki Naka','marouli':'Mahul','mahul':'Mahul','mount poinsur':'Poisar','poinsur':'Poisar','mt. poinsur':'Borivali West','gorai':'Gorai','manori':'Manori','madh island':'Madh','cheetah camp':'Trombay','shivaji nagar, govandi':'Govandi','pant nagar':'Ghatkopar East','shankarwadi':'Jogeshwari East','oshiwara':'Oshiwara','akurli road':'Kandivali East','sahar':'Sahar','yari road':'Versova','irla':'Vile Parle West','malwani':'Malvani','vakola':'Vakola','kalina':'Kalina','amboli':'Andheri West','juhu':'Juhu','gokuldham':'Goregaon East','triveni nagar':'Malad East','vijay nagar, marol':'Marol','marol':'Marol','parksite':'Vikhroli West','kanjurmarg':'Kanjurmarg','saki naka':'Saki Naka','mankhurd':'Mankhurd','dharavi':'Dharavi','umerkhadi':'Dongri','colaba':'Colaba','powai':'Powai','wadala east':'Wadala','wadala':'Wadala','sewri':'Sewri','sion':'Sion','mahim':'Mahim','dadar':'Dadar','lower parel':'Lower Parel','jacob circle':'Jacob Circle','byculla':'Byculla','mazagaon':'Mazagaon','marine lines':'Marine Lines','mandvi':'Mandvi','girgaum':'Girgaon','cumballa hill':'Cumballa Hill','ballard estate':'Ballard Estate','fort':'Fort','dahisar':'Dahisar','kandivli':'Kandivali','borivli':'Borivali','malad':'Malad','goregaon':'Goregaon','jogeshwari':'Jogeshwari','andheri':'Andheri','vile parle':'Vile Parle','santa cruz':'Santacruz','khar':'Khar','bandra':'Bandra','kurla':'Kurla','chembur':'Chembur','ghatkopar':'Ghatkopar','vikhroli':'Vikhroli','bhandup':'Bhandup','mulund':'Mulund','worli':'Worli','chakala':'Chakala','four bungalows':'Andheri West','pali hill':'Pali Hill','hill road':'Bandra West','chapel road':'Bandra West','kadeshwari':'Bandra West','st theresa marg':'Bandra West','20th road, khar':'Khar West','govandi':'Govandi','deonar':'Deonar','tilaknagar':'Tilak Nagar'}
PIN=pickle.load(open(W+'pin.pkl','rb'))
import statistics
def pin_centre(z):
    v=PIN.get(z,[])
    if len(v)<5: return None
    return statistics.median(x[0] for x in v),statistics.median(x[1] for x in v)
def loc_of(addr,pin):
    pc=pin_centre(pin);a=addr.lower()
    parts=[x.strip() for x in re.sub(r',?\s*(mumbai|maharashtra).*$','',a).split(',') if x.strip()]
    keys=[p for p in reversed(parts)]+[k for k in sorted(FIX,key=len,reverse=True) if any(k==p or p.startswith(k+' ') or p.endswith(' '+k) for p in parts)]
    for k in keys:
        nm=FIX.get(k,k);v=PL.get(nm.lower()) or PL.get(k)
        if v and (dist(v[0],v[1],*pc)<4000 if pc else dist(v[0],v[1],19.07,72.87)<25000 and k not in ('dongri',)): return nm.title() if nm.islower() else nm,v[0],v[1]
    if pc: return 'postcode '+pin,pc[0],pc[1]
    return None,None,None
ALIAS={'olglory':r'^Gloria Church','olsalvation':r'^Portuguese Church','stjohnbosco':r'^Don Bosco Church','stvincentpallotti':r'Vincent Pall?ott?i','mostholytrinity':r'^Holy Trinity Church','olic-borivli':r'Immaculate Conception','cathedraloftheholyname':r'Holy Name'}
LOCFIX={'holymagi':'gorai','olvictories':'mahim','olgoodcounsel-sion':'sion'}
out=[];used=set();miss=[]
FLAT=re.compile(r'\b(floor|room no|block no|flat|bldg|building|\d{3}, [a-z]/\d)',re.I)
for p in P:
    if not p['pin'].startswith('400') or p['pin'] in ('400601','400610','400604','400605','400612','400614','400701','400702','400703','400705','400706','400708','400709'): continue
    nm,la,lo=loc_of(p['a'],p['pin'])
    if p['slug'] in LOCFIX and LOCFIX[p['slug']] in PL: v=PL[LOCFIX[p['slug']]];nm,la,lo=LOCFIX[p['slug']].title(),v[0],v[1]
    if la is None: miss.append(p);continue
    # best OSM match: shares a key word, within 2.5 km of the locality point
    best=None
    for c in osm:
        if c['id'] in used: continue
        d=dist(la,lo,c['la'],c['lo'])
        if d>3000: continue
        kp,kc=toks(p['n']),toks(c['n'])
        if p['slug'] in ALIAS:
            ok=re.search(ALIAS[p['slug']],c['n'],re.I) and d<4000
        else: ok=kp and kp<=kc|{'holy'} and (kp&kc)
        if ok:
            if not best or d<best[0]: best=(d,c)
    name=p['n'] if re.search(r'church|cathedral|basilica|shrine',p['n'],re.I) else p['n']+' Church'
    flat=bool(FLAT.search(p['a']))
    if best:
        c=best[1];used.add(c['id'])
        out.append(dict(n=name,g='C',src='d',osm=c['id'],la=c['la'],lo=c['lo'],p='building',a=p['a'] if not flat else '',z=p['pin'],w=p['w'] or c['w'],L=[l for l in p['langs'] if l!='English'],langs=p['langs'],loc=nm,slug=p['slug']))
    else:
        out.append(dict(n=name,g='C',src='d',osm='',la=la,lo=lo,p='area',a=p['a'] if not flat else '',z=p['pin'],w=p['w'],L=[l for l in p['langs'] if l!='English'],langs=p['langs'],loc=nm,slug=p['slug']))
print('parishes kept',len(out),'matched to OSM building',sum(1 for c in out if c['p']=='building'),'missing locality',[(m['n'],m['a']) for m in miss])
def fam(c):
    n=c['n'].lower();d=c['den']
    if re.search('orthodox|armenian|jacobite|syriac|coptic',n+' '+d) and 'mar thoma' not in n and 'marthoma' not in n: return 'O'
    if re.search(r'mar ?thoma',n): return 'M'
    if re.search(r'c\.?n\.?i|church of north india|anglican|cathedral of st\.? thomas|st\.? thomas cathedral|afghan|all saints|wesley|st\.? john the evangelist church$|christ church|emmanuel|ambroli|st\.? stephen.s church',n+' '+d) and 'catholic' not in d and 'roman' not in d: return 'E'
    if re.search(r'methodist',n+' '+d): return 'G'
    if re.search(r'baptist',n+' '+d): return 'B'
    if re.search(r'pentecost|assembl|full gospel|ipc|\bag\b|worship cent|ministr|revival|new life|bethel|ephphatha|mfc|prayer|alliance',n+' '+d): return 'T'
    if re.search(r'st\.? andrew and st\.? columba|scots|presbyter|columba',n+' '+d): return 'P'
    if re.search(r'catholic|roman|our lady|holy family|holy cross|sacred heart|infant jesus|st\.? |saint|mary|velankanni|fatima|don bosco|prathnalaya|holy trinity|alamatha|christa kanti|christ krupa',n+' '+d): return 'C' if not re.search('protestant',d) else 'I'
    return 'I'
DROP={'w206649283':'St Columba building: one congregation with St Andrew (Scots Kirk) since 1938','n5936660853':'St John the Baptist, Marol: ruin abandoned in 1840'}
FAMFIX={'w1085208100':'E'}
for c in osm:
    if c['id'] in used or c['id'] in DROP: continue
    g=FAMFIX.get(c['id']) or fam(c)
    out.append(dict(n=c['n'],g=g,src='s',osm=c['id'],la=c['la'],lo=c['lo'],p='building',a=c['a'],z=c['z'],w=c['w'],L=[],langs=[],loc='',slug=''))
# languages named in OSM names
for c in out:
    if c['src']=='s':
        for l in ('Marathi','Tamil','Malayalam','Kannada','Telugu','Hindi','Gujarati','Konkani'):
            if l.lower() in c['n'].lower(): c['L'].append(l)
print('total',len(out),collections.Counter((c['src'],c['g']) for c in out))
for c in out:
    if c['src']=='s': print(c['g'],c['n'],c['den'] if 'den' in c else '')
json.dump(out,open(W+'churches.json','w'),indent=0)
