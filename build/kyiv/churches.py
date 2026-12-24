import json,re,math,pickle,duckdb,collections,html as H
from shapely.geometry import Point
from shapely.prepared import prep
W='/tmp/ky/'
AR=pickle.load(open(W+'areas.pkl','rb'));CITY=prep(AR['city'].buffer(0.0005))
recs=[]
def add(src,sid,n,la,lo,**k):
    if la is None or not CITY.contains(Point(lo,la)): return
    recs.append(dict(src=src,sid=str(sid),n=(n or '').strip(),la=la,lo=lo,**k))
# ---------- exclusions
NONC=re.compile(r'Свідк|Зал Царства|Kingdom Hall|мормон|Святих Останніх|Latter|Новоапостол|New Apostolic|Державна|Богородичн|Останнього заповіту|рідн(а|ої) віри|РУНВ|синагог|мечет|mosque|synagog|Krishna|Кришн|буддист|Хабад',re.I)
CHAPEL=re.compile(r'^\s*(Каплиц|Каплич|Часовн|Chapel|Каплиця)',re.I)
OFFICE=re.compile(r'Благочин|управлін|видавн|Headquarters|Офіс|офис|магазин|лавка|крамниц|іконна|школа|семінар|семинар|академ|фонд|благодійн|благотвор|Карітас|Caritas|Паломни|паломни|канцеляр|митрополія|Митрополия|Митрополія|ТВ|радіо|телеканал|видання|журнал|Union of|Союз|союз|Синод|синод|Патріархія|Конференція|конференция|Правління|єпархі|епархи',re.I)
CHW=re.compile(r'церк|храм|собор|костел|костьол|костёл|church|cathedral|парафі|приход|громад|община|общин|монастир|монастыр|лавр|ЄХБ|ЕХБ|християн|христиан|євангел|евангел|адвентист|баптист|п.ятидесятн|пятидесятн|lutheran|лютеран|катол|скинія|скиния|tabernacle|молитовн|молитвен|дім молитви|дом молитвы',re.I)
# ---------- OSM
for e in json.load(open(W+'raw/q3.json'))['elements']:
    t=e['tags'];n=t.get('name') or t.get('name:uk') or ''
    r=t.get('religion')
    if r not in ('christian',None): continue
    ok=t.get('amenity')=='place_of_worship' or (t.get('building') in ('church','cathedral') and re.match(r'(Храм|Церква|Собор|Костел|Церковь)',n))
    if not ok: continue
    if r is None and not (CHW.search(n) or t.get('building') in('church','cathedral','chapel')): continue
    la,lo=(e['lat'],e['lon']) if 'lat' in e else (e['center']['lat'],e['center']['lon'])
    add('osm',e['type'][0]+str(e['id']),n,la,lo,den=t.get('denomination',''),op=t.get('operator','')+' '+t.get('subject','')+' '+t.get('description',''),w=t.get('website') or t.get('contact:website') or '',en=t.get('name:en',''),bld=t.get('building',''),wd=t.get('wikidata',''),adr=(t.get('addr:street','')+(', '+t['addr:housenumber'] if t.get('addr:housenumber') else '')))
# ---------- Wikipedia list "Храми Києва"
SEC={'Римо-католицька церква в Україні':'C','Українська греко-католицька церква':'G','Константинопольська православна церква':'E','Православна церква України':'U','Українська православна церква (Московський патріархат)':'M','Вірменська апостольська церква':'E','Російська православна церква закордоном':'E','Російська православна старообрядська церква':'E','Православні монастирі':'O','Інші православні храми':'O','Лютеранство':'L','Баптизм':'P',"П'ятдесятництво":'T','Адвентизм':'D','Інші Протестанти':'V'}
for i,r in enumerate(json.load(open(W+'wiki_rows.json'))):
    if r['sec'][0]!='Християнство' or not r['coord']: continue
    g=SEC.get(r['sec'][2]);c=r['cells']
    n=re.sub(r'\{\{[^}]*\}\}','',c[0]).strip();adr=re.sub(r'\{\{[^}]*\}\}','',c[2] if len(c)>2 else '').strip()
    conf=c[7] if len(c)>7 else ''
    note=' '.join(c[8:]) if len(c)>8 else ''
    add('wiki',i,n,r['coord'][0],r['coord'][1],g=g,adr=adr,conf=conf,note=note,sec=r['sec'][2])
# ---------- Wikidata
WD=collections.defaultdict(dict)
for b in json.load(open(W+'raw/wd.json'))['results']['bindings']:
    q=b['item']['value'].rsplit('/',1)[1];d=WD[q]
    d['coord']=b['coord']['value'];d.setdefault('rel',set()).add(b.get('relLabel',{}).get('value',''));d.setdefault('inst',set()).add(b.get('instLabel',{}).get('value',''))
    d['uk']=b.get('ukLabel',{}).get('value','');d['en']=b.get('enLabel',{}).get('value','');d['w']=b.get('website',{}).get('value','')
for q,d in WD.items():
    m=re.match(r'Point\(([-\d.]+) ([-\d.]+)\)',d['coord']);lo,la=float(m.group(1)),float(m.group(2))
    rel=' '.join(d['rel']);inst=' '.join(d['inst'])
    if re.search(r'Latter|Jehovah',rel): continue
    if re.search(r'former|destroyed|demolished|ruin|lost|museum',inst,re.I) and not re.search(r'church building|cathedral',inst): continue
    add('wd',q,d['uk'] or d['en'],la,lo,rel=rel,inst=inst,en=d['en'],w=d['w'])
# ---------- Overture
c=duckdb.connect()
for id_,n,cat,conf,web,soc,adrs,lo,la,ds in c.execute("select id,name,cat,confidence,websites,socials,addresses,lo,la,ds from '/tmp/ky/raw/ov.parquet'").fetchall():
    n=n or ''
    if cat=='religious_organization' and not CHW.search(n): continue
    if conf is not None and conf<0.4: continue
    w=(web or [''])[0] if web else ''
    a=(adrs or [{}])[0].get('freeform') if adrs else ''
    add('ov',id_,n,la,lo,cat=cat,conf=conf,w=w or '',adr=a or '',ds=ds)
# ---------- SDA list (adventist.ua)
s=open(W+'raw/sda.html').read()
for m in re.finditer(r'<article class="adv-ch" data-id="(\d+)" data-g="м\. Київ"[^>]*data-lat="([\d.]+)" data-lng="([\d.]+)">(.*?)</article>',s,re.S):
    body=m.group(4);nm=H.unescape(re.sub(r'<[^>]+>','',re.search(r'<h3[^>]*>(.*?)</h3>',body,re.S).group(1))).strip()
    adr=H.unescape(re.sub(r'<[^>]+>','',re.search(r'adv-ch__addr">(.*?)</p>',body,re.S).group(1))).strip()
    la,lo=float(m.group(2)),float(m.group(3))
    if abs(la-50.4500336)<1e-6 and abs(lo-30.5241361)<1e-6: la=lo=None
    url=(re.search(r'href="(https://adventist.ua/churches/[^"]+)"',body) or [None,''])[1] if re.search(r'href="(https://adventist.ua/churches/[^"]+)"',body) else ''
    recs.append(dict(src='sda',sid=m.group(1),n=nm,la=la,lo=lo,adr=re.sub(r'^м\. Київ,\s*','',adr),w=url,g='D'))
# ---------- Baptist Union list (baptyst.com)
for i,b in enumerate(json.load(open(W+'raw/bap_ky2.json'))):
    a=b['adr']
    if not re.match(r'(вул|пров|просп|бул|пл)\.',a or ''): a=''
    m=re.search(r'вул\. [^,]+, [\dа-я/-]+',b['n'])
    if not a and m: a=m.group(0)
    if 'Київець' in b['n'] or 'Борщагівка' in b['n']: continue
    nm=re.sub(r'^м\.\s?Київ,\s*','',H.unescape(b['n'])).replace(' м. Київ','').strip()
    recs.append(dict(src='bap',sid=str(i),n=nm,la=None,lo=None,adr=re.sub(r'\s*\(.*?\)|,?\s*$|^оренда\s+','',a.replace('\u200b','')).strip(' ,'),w=b['url'],g='P'))
json.dump(recs,open(W+'recs0.json','w'),ensure_ascii=False)
print(collections.Counter(r['src'] for r in recs))
