# Merge OpenStreetMap churches with directory entries, filter to mainstream churches, place each one
import json,pickle,re,math,urllib.request,urllib.parse,time,unicodedata,collections
from shapely.geometry import Point
from shapely.strtree import STRtree
U=pickle.load(open('/tmp/gva/units.pkl','rb'))
G=[u['geom'] for u in U]; TR=STRtree(G)
def unit(la,lo):
    p=Point(lo,la)
    for i in TR.query(p):
        if G[i].contains(p): return U[i]
    return None
def dist(a,b,c,d): return math.hypot((a-c)*111132,(b-d)*111320*math.cos(math.radians(46.2)))
def norm(s): return re.sub(r'[^a-z0-9 ]','',unicodedata.normalize('NFD',(s or '').lower()).encode('ascii','ignore').decode())
CACHE='/tmp/gva/raw/geocode_cache.json'
try: GC=json.load(open(CACHE))
except: GC={}
RETRY=set()
def geocode(addr):
    if addr in GC: return GC[addr]
    r=None
    try:
        if re.search(r'\b(01|74)\d{3}\b',addr):
            d=json.loads(urllib.request.urlopen('https://api-adresse.data.gouv.fr/search/?'+urllib.parse.urlencode({'q':addr,'limit':1}),timeout=30).read())
            f=d['features'][0]; p=f['properties']
            r=dict(la=f['geometry']['coordinates'][1],lo=f['geometry']['coordinates'][0],how='address' if p['type']=='housenumber' else 'street',score=p['score'],label=p['label'])
        else:
            q=re.sub(r'(\d+)bis',r'\1',addr)
            d=json.loads(urllib.request.urlopen('https://api3.geo.admin.ch/rest/services/api/SearchServer?'+urllib.parse.urlencode({'searchText':q,'type':'locations','origins':'address','limit':1}),timeout=30).read())
            if d['results']:
                a=d['results'][0]['attrs']; r=dict(la=a['lat'],lo=a['lon'],how='address',label=re.sub('<[^>]+>','',a['label']))
            else:
                # street only
                q2=re.sub(r'\s\d+\w?,',',',q)
                d=json.loads(urllib.request.urlopen('https://api3.geo.admin.ch/rest/services/api/SearchServer?'+urllib.parse.urlencode({'searchText':q2,'type':'locations','limit':1}),timeout=30).read())
                if d['results']:
                    a=d['results'][0]['attrs']; r=dict(la=a['lat'],lo=a['lon'],how='street',label=re.sub('<[^>]+>','',a['label']))
    except Exception as e:
        print('geocode retry',addr,e); time.sleep(3)
        if addr not in RETRY: RETRY.add(addr); return geocode(addr)
        return None
    GC[addr]=r; json.dump(GC,open(CACHE,'w'),ensure_ascii=False); time.sleep(0.1)
    return r
# ---------- families
FAM=[('C','Catholic','#b23a3a'),('K','Christ-Catholic (Old Catholic)','#c46a6a'),('O','Orthodox and Eastern','#8a6d1f'),('P','Reformed and United Protestant','#0f7c86'),('E','Anglican and Episcopal','#7d3c98'),('L','Lutheran','#2f6fb0'),('F','Evangelical and free churches','#2e8b57'),('B','Baptist','#d2691e'),('T','Pentecostal and charismatic','#c2185b'),('S','Salvation Army','#e0a020'),('A','Adventist','#5d7a1f'),('M','Mennonite','#8d6e63'),('I','Independent and international','#455a64')]
FN={k:n for k,n,_ in FAM}
EXCL_DEN={'jehovahs_witness','latter_day_saints','new_apostolic','christian_science','mormon'}
EXCL_NAME=re.compile(r't[eé]moins? de j[eé]hovah|salle du royaume|saints des derniers jours|latter|n[eé]o-?apostolique|scientiste|christian science|grotte|oratoire saint|calvaire|^croix|lumi[eè]re au temps du soir|unitarian|unitarien',re.I)
def osmfam(t,country):
    d=(t.get('denomination') or '').lower(); n=(t.get('name') or '')
    s=n.lower()
    if 'christ' in d and 'catholic' in d or 'catholique-chr' in s or 'catholique chr' in s or 'vieille-catholique' in s: return 'K'
    if d in ('catholic','roman_catholic') or re.search(r'\b(église|eglise|chapelle|basilique|paroisse)\b.*\b(saint|sainte|st|ste|notre-dame|notre dame|sacr[ée]|christ-roi|trinit|visitation|[ée]piphanie|j[ée]sus|jean xxiii)',s) and d=='' and country=='FR': return 'C'
    if 'orthodox' in d or 'armenian' in d or 'coptic' in d or 'orthodox' in s or 'orthodoxe' in s or 'parohia' in s: return 'O'
    if d in ('anglican','episcopal'): return 'E'
    if d=='lutheran' or 'luth' in s: return 'L'
    if d=='baptist' or 'baptiste' in s: return 'B'
    if d=='pentecostal' or re.search(r'pentec|assembl[ée]e de dieu|apostolique|full gospel|moisson',s): return 'T'
    if d=='seventh_day_adventist' or 'adventiste' in s: return 'A'
    if d=='mennonite' or 'mennonite' in s: return 'M'
    if d=='salvation_army' or 'armée du salut' in s: return 'S'
    if d=='evangelical' or 'évangélique' in s or 'evangelique' in s or 'eelg' in s: return 'F'
    if d in ('protestant','reformed','presbyterian') or re.search(r'\btemple\b|protestant|réformée|reformee',s): return 'P'
    if d=='quaker' or 'quaker' in s: return 'I'
    if d=='' and re.search(r'\b(église|eglise|chapelle)\b',s) and country=='CH':
        return 'C' if re.search(r'saint|sainte|notre-dame|sacr|christ-roi|trinit',s) else None
    if d.startswith('catholique;'): return 'I'
    if re.match(r'(christ-roi|notre-dame|chapelle ange)',s): return 'C'
    if re.search(r'paroisse des buis|paroisse de l.oratoire',s): return 'F'
    if 'norv' in s: return 'L'
    if 'sauveur vivant' in s: return 'F'
    if 'chapelle des cr' in s: return 'P'
    return None
pw=json.load(open('/tmp/gva/raw/pow.json'))
C=[]; dropped=collections.Counter()
for typ,oid,la,lo,t in pw:
    u=unit(la,lo)
    if not u: continue
    d=(t.get('denomination') or '').lower(); n=t.get('name') or ''
    if d in EXCL_DEN or EXCL_NAME.search(n): dropped['not mainstream or not a church']+=1; continue
    f=osmfam(t,u['country'])
    if f is None and u.get('canton')=='VD' and d=='' and re.match(r"(église|eglise|vich)",n.lower()) and 'ancienne' not in n.lower(): f='P'
    if not n:
        if f=='C' or d in ('catholic','roman_catholic'): f='C'; n=('Église catholique' if u['country']=='FR' else 'Église catholique')
        elif f=='P' or d in ('protestant','reformed'): f='P'; n='Temple protestant'
        else: dropped['no name, no denomination']+=1; continue
        n+=' ('+(u['name'] or '').title()+')' if u['kind']=='commune' else ''
    if f is None:
        dropped['family unclear: '+n]+=1; continue
    b=t.get('building','')
    if u['country']=='FR' and f=='C' and (b=='chapel' or n.lower().startswith('chapelle')): dropped['French Catholic chapel']+=1; continue
    C.append(dict(n=n,g=f,la=la,lo=lo,p='building',src=['osm'],osm=f'{ {"n":"node","w":"way","r":"relation"}[typ]}/{oid}',w=t.get('website') or t.get('contact:website') or '',lang=[],u=u['id']))
print('OSM kept',len(C)); print(dropped.most_common(40))
# de-duplicate OSM objects of the same family within 40 m (node inside a building outline)
keep=[]
for c in C:
    dup=next((k for k in keep if k['g']==c['g'] and dist(k['la'],k['lo'],c['la'],c['lo'])<40),None)
    if dup:
        if 'Église catholique' in dup['n'] or 'Temple protestant'==dup['n'][:17]: dup['n']=c['n']
        continue
    keep.append(c)
C=keep; print('after dedupe',len(C))
# ---------- directory entries
DIR=json.load(open('/tmp/gva/raw/directory.json'))
COMMCEN={}
for u in U: COMMCEN[u['id']]=u['geom'].representative_point()
def commune_point(place):
    k,v=place.split(':',1)
    for u in U:
        if (k=='insee' and u.get('insee')==v) or (k=='commune' and (u['name'] or '')==v): return u
    for u in U:
        if k=='commune' and v=='Genève' and u['kind']=='sector' and u['name']=='CITE-CENTRE': return u
merged=0;added=0
for e in DIR:
    g=geocode(e['addr']) if e['addr'] else None
    if g:
        la,lo,how=g['la'],g['lo'],g['how']
        u=unit(la,lo)
        if not u: print('outside area:',e['n'],e['addr']); continue
    else:
        u=commune_point(e['place']) if e['place'] else None
        if not u: print('no place',e['n'],e['addr']); continue
        pt=u['geom'].representative_point(); la,lo,how=pt.y,pt.x,'area'
    # match to an OSM building of a compatible family
    best=None
    for c in C:
        if 'osm' not in c['src'] or len(c['src'])>1: continue
        dd=dist(la,lo,c['la'],c['lo'])
        lim=150 if how=='address' else 300
        if dd<lim and (c['g']==e['fam'] or (e['fam'] in 'FTBI' and c['g'] in 'FTBI')):
            if best is None or dd<best[0]: best=(dd,c)
    eelg=('EELG' in e['n'] or 'Oratoire' in e['n'])
    if not best and how!='area':
        # EELG (free Reformed) buildings are often tagged 'protestant' in OSM
        for c in C:
            if 'osm' in c['src'] and len(c['src'])==1 and eelg and c['g']=='P' and dist(la,lo,c['la'],c['lo'])<30: best=(0,c)
    if not best and e['src']=='ecr' and not e['lang']:
        # parish office address: take the nearest Catholic church in the same commune that no parish has claimed (within 2 km)
        uu=unit(la,lo); com=uu.get('ofs') or uu.get('insee')
        cands=[(dist(la,lo,c['la'],c['lo']),c) for c in C if c['g']=='C' and 'osm' in c['src'] and 'ecr' not in c['src'] and any(x['id']==c['u'] and (x.get('ofs') or x.get('insee'))==com for x in U)]
        cands=[x for x in cands if x[0]<2000]
        if cands: best=min(cands,key=lambda x:x[0])
    if best and (not e['lang'] or e['src']=='web') and how!='area':
        if eelg: best[1]['g']='F'
        c=best[1]; c['src'].append(e['src']); merged+=1
        if e['src'] in ('ecr',): c['parish']=e['n']
        if e['src'] in ('res','sirene','web') : c['n']=e['n']; c['lang']=e['lang']
        c['w']=c['w'] or e['w']; continue
    if best and e['lang']:
        la,lo,how=best[1]['la'],best[1]['lo'],'building'
    C.append(dict(n=e['n'],g=e['fam'],la=la,lo=lo,p=how,src=[e['src']],w=e['w'],lang=e['lang'],u=u['id'],addr=e['addr']))
    added+=1
print('directory merged',merged,'added',added,'total',len(C))
pickle.dump(C,open('/tmp/gva/churches.pkl','wb'))
print(collections.Counter(c['g'] for c in C))
print(collections.Counter(tuple(sorted(set(c['src']))) for c in C))
