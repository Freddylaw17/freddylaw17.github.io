# Merge directory churches (Catholic, Methodist, Anglican, Presbyterian, Lutheran ELCM, Adventist) with OpenStreetMap
# Christian places of worship; mainstream only; geocode; one record per congregation and place.
import json,pickle,re,math,subprocess,os
from shapely.geometry import shape,Point
from shapely.ops import unary_union
import geo
W='/tmp/kl/work/'
AR=json.load(open(W+'areas.json'))['features'];AREA=unary_union([shape(f['geometry']) for f in AR]).buffer(0.002)
def inA(ll): return ll and AREA.contains(Point(ll[1],ll[0]))
def dist(a,b): return math.hypot((a[0]-b[0])*110950,(a[1]-b[1])*110600)
RES=re.compile(r'condo|kondominium|apartment|pangsapuri|residen[cs]|\bflat\b|c/o|astana putra',re.I)
STOP={'church','gereja','chapel','of','the','st','saint','s','kuala','lumpur','kl','centre','center','methodist','chinese','tamil','lutheran','anglican','catholic','katolik','katholik','baptist','baptis','presbyterian','congregation','jemaat','sidang','and','in','malaysia','adventist','seventh','day','sda','assembly','god','of','gospel','hall','community','christian','kristian','international','english','selangor','pj','petaling','jaya','cina'}
def toks(n): return set(w for w in re.findall(r'[a-z0-9]+',(n or '').lower().replace('’','').replace("'",'')) if w not in STOP and len(w)>1)
GCACHE=W+'gmaps.json';GC=json.load(open(GCACHE)) if os.path.exists(GCACHE) else {}
def gpin(url):
    if not url: return None
    if url not in GC:
        u=url
        if 'goo.gl' in url:
            h=subprocess.run(['curl','-sI','-m','20',url],capture_output=True,text=True).stdout
            m=re.search(r'location: (\S+)',h,re.I);u=m.group(1) if m else ''
        m=re.search(r'!3d(-?[\d.]+)!4d(-?[\d.]+)',u) or re.search(r'@(-?[\d.]+),(-?[\d.]+)',u)
        GC[url]=[float(m.group(1)),float(m.group(2))] if m else None
        json.dump(GC,open(GCACHE,'w'))
    return tuple(GC[url]) if GC[url] else None
D=[]
def add(n,a,fam,src,dn,lang=None,pin=None,web='',pc_ok=True):
    ll,how,_=geo.geocode(a) if a else (None,None,None)
    p=None
    if pin and (ll is None or dist(pin,ll)<3000 or how=='postcode' and dist(pin,ll)<6000): ll,how=pin,'pin'
    res=bool(RES.search(a or ''))
    D.append(dict(n=n.strip(),a=a.strip(),g=fam,src=src,dn=dn,L=lang or [],ll=ll,how=how,w=web,res=res))
# Catholic
for c in json.load(open(W+'catholic.json')):
    if not re.search(r'\d{5}|Jalan|Lorong',c['a']): continue
    add(re.sub(r'\s*\(\d{4}\)','',c['n']),c['a'],'C','arch','Archdiocese of Kuala Lumpur'+(' (chapel)' if c['chapel'] else ''),c['lang'],tuple(c['ll']) if c['ll'] else None)
# Methodist
for c in json.load(open('/tmp/kl/raw/mcm.json')):
    a=c['street']+', '+c['city']+', '+c['state']
    conf={'CAC':'Chinese Annual Conference','TRAC':'Trinity Annual Conference','TAC':'Tamil Annual Conference','SAC':'Sarawak Chinese Annual Conference','SIAC':'Sarawak Iban Annual Conference','SCAC':'Sabah Annual Conference'}.get(c['conf'],c['conf'])
    L=sorted(set(x.strip() for l in c['lang'] for x in re.split(r'[-/&]| and ',re.sub(r'\(.*?\)','',l)) if x.strip() and not re.search(r'worship|youth|parents|service|floor',x,re.I)))
    add(re.sub(r'\s*[\u4e00-\u9fff].*$','',c['n']),a,'G','mcm','Methodist Church in Malaysia, '+conf,L,None,c['web'])
# Anglican
for c in json.load(open(W+'anglican.json')):
    if not re.search(r'Kuala Lumpur|Selangor|Putrajaya|Petaling Jaya|47810',c['a']) or re.search(r'Penang|Kedah|Perak|Theological College',c['a']+c['n']): continue
    add(c['n'].rstrip('.').replace('Discliple','Disciple'),c['a'],'E','ang','Anglican Diocese of West Malaysia')
# Presbyterian
for c in json.load(open('/tmp/kl/raw/gpm.json')):
    if not re.search(r'Kuala Lumpur|Selangor|Putrajaya',c['addr']): continue
    add(c['enName'],c['addr'],'P','gpm','Presbyterian Church in Malaysia (GPM)',[],None,c.get('website') or '')
# Lutheran ELCM (one place for the three Zion congregations)
seen=set()
for c in json.load(open(W+'elcm.json')):
    if c['a'] in seen: continue
    seen.add(c['a'])
    n=c['n'].replace('\xa0',' ').replace(' Congregation',' Church')
    if 'Zion' in n: n='Zion Cathedral (three congregations)'
    L=sorted(set(re.findall(r'English|Tamil',c['lang'])))
    add(n,c['a'],'L','elcm','Evangelical Lutheran Church in Malaysia',L)
# Adventist
for c in json.load(open(W+'sda.json')):
    n=c['n'];n=n if re.search(r'adventist|church|centre|center|beacon',n,re.I) else n+' Seventh-day Adventist Church'
    L=[{'BM':'Bahasa Malaysia','Indian':'Tamil'}.get(x,x) for x in c['lang'].split()]
    add(n,c['a'],'A','sda','Seventh-day Adventist Church, Peninsular Malaysia Mission',L,gpin(c['g']))
# Brethren assemblies (public list with map points)
for n,la,lo,a in json.load(open(W+'brethren.json')):
    D.append(dict(n=n,a=a,g='V',src='bre',dn='Christian Brethren (gospel hall)',L=[],ll=(la,lo),how='pin',w='',res=False))
OUT=re.compile(r'kuala kubu|sabak bernam|kuala selangor|banting|batang kali|tanjong karang|tanjung karang|hulu selangor|ulu selangor|serendah|\brasa\b|jenjarom|teluk panglima|seremban|nilai|ministry',re.I)
D=[d for d in D if not OUT.search(d['a']+' '+d['n'])]
print('directory records',len(D))
D=[d for d in D if inA(d['ll'])]
print('inside area',len(D))
# ---- OSM
o=pickle.load(open(W+'osm.pkl','rb'));RELLL=json.load(open(W+'osm_rel.json'))
BAD=re.compile(r'true jesus|jesus sejati|latter|mormon|jehovah|kingdom hall|manmin|new apostolic|christian science|iglesia ni cristo|shincheonji|local church|church in kuala lumpur|convent|tadika|kindergarten|bible college|bible society|persatuan bible|synod of|convention$|prayer tower|issachar|^mrii$|^grace$|kota kinabalu|seminary|ga611|service centre|community centre|communicty',re.I)
osm=[]
for typ,i,la,lo,t in o['pow']+o['bchurch']:
    nm=(t.get('name:en') or t.get('name') or '').strip()
    if typ=='r': ll=RELLL.get(str(i));la,lo=(ll if ll else (None,None))
    if la is None or not nm or BAD.search(nm) or t.get('denomination') in ('mormon','new_apostolic','jehovahs_witness') or not inA((la,lo)): continue
    if re.search(r'[\u4e00-\u9fff]',nm) and t.get('name:en'): nm=t['name:en']
    osm.append(dict(id=typ[0]+str(i),n=nm,ll=(la,lo),den=(t.get('denomination') or '').lower(),w=t.get('website') or t.get('contact:website') or ''))
ded=[]
for c in osm:
    if any((dist(c['ll'],d['ll'])<80 or c['n'].lower()==d['n'].lower() and dist(c['ll'],d['ll'])<1500) and (toks(c['n'])&toks(d['n']) or not toks(c['n']) or not toks(d['n'])) for d in ded): continue
    ded.append(c)
print('osm',len(osm),'after self-dedupe',len(ded))
# match OSM to directory records: same key word within 2.5 km, or any name within 150 m of a street/pin-placed record
used=set();matched=0
for d in D:
    best=None
    for k,c in enumerate(ded):
        if k in used: continue
        dd=dist(d['ll'],c['ll']);sh=toks(d['n'])&toks(c['n'])
        lim=2500 if d['how'] in ('pin','street') else 4000
        if sh and dd<lim or dd<120 and d['g']==fam_of(c) if False else (sh and dd<lim):
            if best is None or dd<best[1]: best=(k,dd)
    if best:
        k=best[0];used.add(k);c=ded[k];matched+=1
        if d['how']!='pin' and not d['res']: d['ll'],d['how']=c['ll'],'building'
        d['osm']=c['id']
        if not d['w']: d['w']=c['w']
print('directory records matched to an OSM building',matched)
REST=[c for k,c in enumerate(ded) if k not in used]
json.dump(dict(D=D,osm=REST),open(W+'merged.json','w'),ensure_ascii=False,indent=0)
for d in D:
    if d['how'] in (None,'postcode','place'): print(d['how'],'|',d['n'],'|',d['a'])
print('OSM-only',len(REST))
for c in REST: print('OSM',c['id'],c['n'],c['den'])
