import json,re,math,collections,sys
sys.path.insert(0,'/tmp/ams/build')
from geo import geocode
from fx import get,addrs,links,text
from shapely.geometry import shape,Point
from shapely.ops import unary_union
W=json.load(open('/tmp/ams/raw/g_wijken.json'))['features']
AREA=unary_union([shape(f['geometry']) for f in W]).buffer(0)
# ---------- directory entries
D=[]
def add(n,fam,src,web,a,note=''):
    if not a: D.append(dict(n=n,g=fam,src=src,w=web,a=None));return
    g=geocode(a[1],a[0])
    if not g: print('nogeo',n,a);return
    D.append(dict(n=n,g=fam,src=src,w=web,la=g['la'],lo=g['lo'],addr=g['addr'],pconly=g['pconly']))
PKA={'bethelkerk':'Bethelkerk','citykerk':'Citykerk','de-ark-noord':'De Ark Noord','de-binnenwaai':'De Binnenwaai','de-thomas':'De Thomas','elthetokerk':'Elthetokerk','hebron':'Hebron','huis-voor-de-ziel':'Huis voor de Ziel','jeruzalemkerk':'Jeruzalemkerk','keizersgrachtkerk':'Keizersgrachtkerk','muiderkerk':'Muiderkerk','nassaukerk':'Nassaukerk','newconnective':'NEWConnective','nieuwendammerkerk':'Nieuwendammerkerk','noorderkerk':'Noorderkerk','oranjekerk':'Oranjekerk','osdorp-sloten':'De Opgang en Sloterkerk','oudekerkgemeente-amsterdam':'Oude Kerk','regenbooggemeente':'Regenbooggemeente','vrijburg':'Vrijburg (Remonstrant)','westerkerk':'Westerkerk','weworship':'We Worship','zinnig-noord':'Zinnig Noord','zondagavondkerk':'Zondagavondkerk'}
for slug,nm in PKA.items():
    u=f'https://www.protestantsamsterdam.nl/kerk/{slug}/';p=get(u);t=text(p);web=''
    if 'Adres:' in t:
        j=t.index('Adres:');web=next((x for x in t[j+1:j+6] if re.match(r'(https?://|www\.|[a-z0-9-]+\.(nl|amsterdam|org))',x)),'')
    A=[a for a in addrs(p) if 'Herengracht 18' not in a[0]]
    if slug=='osdorp-sloten':
        add('De Opgang','P','pka',web,A[0]);add('Sloterkerk','P','pka',web,A[1]);continue
    if slug=='vrijburg': fam='P'
    else: fam='P'
    add(nm,fam,'pka','' if web=='vu.nl' else web,A[0] if A else None)
t=text(get('https://unie-abc.nl/over-ons/aangesloten-gemeenten'));seen=set()
for k,x in enumerate(t):
    if x.startswith('Adres samenkomsten:'):
        nm=t[k-1];a=addrs(x.replace('Adres samenkomsten:',''))
        if a and nm not in seen: seen.add(nm);add(nm,'B','abc','',a[0])
KTF={'NGK':'R','CGK':'R','GG':'R','PKN-P':'P','PKN-H':'P','PKN-ELG':'L','Unie-ABC':'B','EG':'F','Overig':'P'}
for c in json.load(open('/tmp/ams/raw/kt0.json')):
    for l in c['locations']:
        if l['roleName']!='Algemeen adres': continue
        if (l.get('town') or '').lower() in ('amsterdam','weesp') and l.get('zipcode'):
            nm=re.sub(r'^(Amsterdam|Weesp)[^,(]*[,]?\s*','',c['name']).strip(' ,') or c['name']
            nm=re.sub(r'^\((.*)\)$',r'\1',nm)
            add(nm,KTF.get(c['denomination']['abbr'],'I'),'kt',c['website'] or '',(f"{l['street']} {l['number']}",l['zipcode'],l['town']))
for e in json.load(open('/tmp/ams/dir_web.json')):
    a=[x for x in e['addrs'] if 'Postbus' not in x[0]]
    if e['n']=='Doopsgezinde Gemeente Amsterdam (Singelkerk)':
        add('Singelkerk (Mennonite)','M','rvk',e['web'],a[0]);add('Meerpadkerk (Mennonite)','M','rvk',e['web'],a[1]);continue
    if e['n']=='Evangelisch-Lutherse Gemeente Amsterdam':
        for nm,x in zip(['Oude Lutherse Kerk (Handboogstraat)','Lutherse Kerk Amsterdam-Zuid (Uiterwaardenstraat)','Lutherse gemeente Zuidoost (De Nieuwe Stad)'],a[:3]): add(nm,'L','rvk',e['web'],x)
        continue
    if e['n']=='NGK Akergemeente': a=a[:1]
    if e['n']=='Protestantse Gemeente Amsterdam Zuidoost':
        add('De Drie Stromen (PG Zuidoost)','P','rvk',e['web'],a[0]);add('De Nieuwe Stad (PG Zuidoost)','P','rvk',e['web'],a[1]);continue
    if e['n']=='Evangelische Broedergemeente Amsterdam-Stad': a=a[:1]
    if e['n']=='De Duif, oecumenische basisgemeente': a=a[:1]
    add(e['n'],e['fam'],e['src'],e['web'],a[0] if a else None)
json.dump(D,open('/tmp/ams/dir_all.json','w'),ensure_ascii=False,indent=0)
print(len(D),sum(1 for d in D if d.get('la')),collections.Counter(d['src'] for d in D))
for d in D: print(d['src'],d['g'],d['n'],'|',d.get('addr'),d.get('pconly'))
