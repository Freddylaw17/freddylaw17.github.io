# Milan churches: Archdiocese of Milan church list (orarimesse.it, the diocese's official mass-times directory),
# Comune di Milano register of religious organisations (Albo), Council of Christian Churches of Milan member pages,
# Assemblies of God in Italy (ADI) church finder, Waldensian Church local churches page, OpenStreetMap.
import json,re,csv,math,collections,unicodedata
from shapely.geometry import shape,Point
from shapely.ops import unary_union
O='/tmp/mil/'
NIL=json.load(open(O+'raw/nil.geojson'))['features'];CITY=unary_union([shape(f['geometry']) for f in NIL]).buffer(0)
K=math.cos(math.radians(45.47))
def dist(a,b): return math.hypot((a[0]-b[0])*111132,(a[1]-b[1])*111320*K)
def norm(s):
    s=unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode().replace("'",' ')
    return re.sub(r'[^a-z0-9 ]',' ',s)
STOP=set('chiesa di del della dei degli delle in a al alla s san santa santo santi ss e the church milano parrocchia cristiana evangelica evangelico chiese'.split())
def toks(s): return {t for t in norm(s).split() if t not in STOP and len(t)>1}
def sim(a,b):
    A,B=toks(a),toks(b)
    if not A or not B: return 0
    return len(A&B)/min(len(A),len(B))
C=[]
def add(**k):
    k.setdefault('w','');k.setdefault('src',[]);k.setdefault('addr','');k.setdefault('p','address');k.setdefault('osm','');k.setdefault('lt',[]);k.setdefault('gev','');k.setdefault('kind','')
    C.append(k)
# 1 Archdiocese
KEEP={'chiesa parrocchiale','basilica parrocchiale','santuario parrocchiale','chiesa cattedrale','chiesa sussidiaria','chiesa rettoria','chiesa rettoriale','chiesa santuario','chiesa conventuale','chiesa periferica'}
for c in json.load(open(O+'oc.json'))['data'][0]['listaChiese']:
    la,lo=float(c['lat'].replace(',','.')),float(c['lon'].replace(',','.'))
    if not CITY.contains(Point(lo,la)): continue
    if c['tipologia'] not in KEEP: continue
    n=re.sub(r'\s*\((?:[^()]*,\s*)?Milano\)\s*$','',c['name']).strip()
    n=re.sub(r'\s+',' ',n)
    add(n=n,g='C',la=la,lo=lo,addr=c['address'].strip(),src=['arch'],w=c.get('sito') or '',kind=c['tipologia'],icsc=c['icsc'])
print('archdiocese',len(C),collections.Counter(c['kind'] for c in C))
# 2 Albo (Comune di Milano register of religious associations and organisations)
EXCL=re.compile(r'testimoni di geova|nel nome di ges|ministeriale di ges',re.I)
for r in csv.DictReader(open(O+'raw/albo.csv',encoding='utf-8-sig'),delimiter=';'):
    n=r['DENOMINAZIONE ENTE DI APPARTENENZA'].strip();t=r['TRADIZIONE RELIGIOSA']
    if not re.search(r'crist|chiesa|ortodoss|evangel|cop|anglic',t,re.I) or EXCL.search(n): continue
    if not r['LAT_Y_4326']: continue
    add(n=n,g='?',tr=t,la=float(r['LAT_Y_4326']),lo=float(r['LONG_X_4326']),addr=r['SEDE'].replace(' n.',' ').replace('n. ',' '),src=['albo'])
print('albo',sum('albo' in c['src'] for c in C))
# 3 directories without coordinates (geocoded below)
DIR=[('Chiesa Evangelica Battista (Via Pinamonte)','B','Via Pinamonte da Vimercate',"10",'cccm'),('Chiesa Evangelica Battista (Via Jacopino da Tradate)','B','Via Jacopino da Tradate','16','cccm'),
('Esercito della Salvezza, Milano','S','Via Paolo Sarpi','44','cccm'),('Chiesa Apostolica Armena di Santa Maria','O','Via Niccolò Jommelli','30','cccm'),
('Chiesa Ortodossa Eritrea Debre Ghenet Santa Maria','O','Via Ippocrate','45','cccm'),('Chiesa di Svezia (Svenska kyrkan) a Milano','L','Via Solferino','17','cccm'),
('Chiesa Evangelica Metodista di Milano','W','Via Luigi Porro Lambertenghi','28','valdese'),('Chiesa Evangelica Valdese di Milano','R','Via Francesco Sforza','12/A','valdese'),
('Chiesa Presbiteriana Coreana Chanyang','R','Via Francesco Sforza','12/A','valdese'),('Chiesa Cristiana Evangelica Hanmaum','R','Via Luigi Dottesio','15','valdese')]
for x in json.load(open(O+'adi.json')):
    if x['citta'].lower().startswith('milano'):
        add(n='Chiesa Cristiana Evangelica ADI '+x['nome'],g='T',la=float(x['lat']),lo=float(x['lng']),addr=x['indirizzo'],src=['adi'],w=x.get('sito',''))
ad={}
for pc,st,hn,la,lo in json.load(open(O+'osm_addr.json')): ad[(norm(st),hn.lower().replace(' ',''))]=(la,lo)
for n,g,st,hn,s in DIR:
    k=(norm(st),hn.lower())
    ll=ad.get(k) or ad.get((norm(st),hn.split('/')[0].lower()))
    if not ll: print('NOT GEOCODED',n,st,hn);continue
    add(n=n,g=g,la=ll[0],lo=ll[1],addr=f'{st} {hn}',src=[s])
# 4 OSM
OSMX=re.compile(r'testimoni di geova|sala del regno|ultimi giorni|neo-?apostolic|cimitero|ospedal|clinica|casa di cura|istituto|collegio|scuola|universit|rsa\b|edicola|policlinico|carcere|seminario',re.I)
osm=[]
for k,i,la,lo,t in json.load(open(O+'osm_pow.json')):
    if not CITY.contains(Point(lo,la)): continue
    n=t.get('name','');d=t.get('denomination','')
    if d in ('latter_day_saints','jehovahs_witness','new_apostolic') or (n and OSMX.search(n)): continue
    osm.append(dict(n=n,d=d,la=la,lo=lo,id=f'{ {"n":"node","w":"way","r":"relation"}[k]}/{i}',w=t.get('website') or t.get('contact:website') or '',b=t.get('building',''),t=t))
print('osm in city',len(osm))
for o in osm:
    cat=o['d'] in ('catholic','roman_catholic')
    best=None;bd=1e9
    for c in C:
        dd=dist((o['la'],o['lo']),(c['la'],c['lo']))
        if dd>150: continue
        s=sim(o['n'],c['n'])
        if (cat and c['g']=='C' and (s>=0.5 or dd<40)) or (not cat and c['g']!='C' and (s>=0.5 or (dd<40 and not o['n']))) or (not cat and c['g']=='?' and dd<60 and s>=0.34):
            if dd<bd: best,bd=c,dd
    if best:
        best['src'].append('osm');best['osm']=o['id'];best['p']='building' if o['b'] in ('church','cathedral','chapel','basilica','yes','religious') or o['id'][0]!='n' else best['p']
        if o['id'][0]!='n' or o['b']: best['la'],best['lo']=o['la'],o['lo']
        if not best['w'] and o['w']: best['w']=o['w']
        best.setdefault('osmd',o['d'])
        continue
    if not o['n']: continue
    if cat:
        if re.match(r'(?i)(cappella|oratorio|ave maria|maria di fatima|madonnina)',o['n']) and o['b'] not in ('church','basilica'): continue
        if o['b'] not in ('church','basilica','cathedral') and not re.match(r'(?i)(chiesa|basilica|santuario|parrocchia)',o['n']): continue
    add(n=o['n'],g='C' if cat else '?',osmd=o['d'],la=o['la'],lo=o['lo'],src=['osm'],osm=o['id'],w=o['w'],p='building' if (o['id'][0]!='n' or o['b']) else 'address',
        addr=(o['t'].get('addr:street','')+' '+o['t'].get('addr:housenumber','')).strip())
# families for non-Catholic
def fam(c):
    s=norm(c['n'])+' '+norm(c.get('tr',''))+' '+(c.get('osmd') or '')
    rules=[('O',r'ortodoss|orthodox|copt[ao] ortod|armen|eritre|etiop|georgi|serb|bulgar|romena|russa|greco ortod|ellenic|siro|malankar|san pietro celestino|santa maria del podone|ss sergio|sergio serafino|lazzaretto|longobardia|debre'),
           ('E',r'anglican|all saints|episcopal'),('L',r'luteran|lutheran|protestante in milano|svezia|svenska'),
           ('A',r'avventist|adventist'),('S',r'esercito della salvezza|salvation'),('W',r'metodist|methodist'),
           ('B',r'battist|baptist'),('R',r'valdes|presbiterian|presbyterian|reformed|riformat|hanmaum|chanyang'),
           ('T',r'pentecost|assemble[ae] di dio|\badi\b|apostolica in italia|fuoco|miracol|cattedrale di fede|restaurazione|parola della fede|sabaoth|alleanza e vita|gospel|ministero|ministry|ministries|betel|oikos|corpo di cristo|body of christ|vivere per cristo|riconciliazione|semplicemente amore'),
           ('H',r'chiesa di cristo'),('F',r'cinese|chinese|international|internazionale'),
           ('V',r'evangel|protestant|cristian')]
    for g,p in rules:
        if re.search(p,s): return g
    return 'I'
for c in C:
    if c['g']=='?': c['g']=fam(c)
# network evidence notes for non-Catholic
NET=[(r'\badi\b|assemblee di dio','Assemblies of God in Italy (ADI) church finder' ),(r'apostolica in italia','Apostolic Church in Italy (registered with the City of Milan)')]
# dedupe non-Catholic duplicates across directory sources (same place, similar name)
out=[]
for c in sorted(C,key=lambda c:-len(c['src'])):
    dup=None
    for o in out:
        if o['g']==c['g'] and dist((o['la'],o['lo']),(c['la'],c['lo']))<80 and (sim(o['n'],c['n'])>=0.5 or (o['g']!='C' and {'albo','cccm','valdese','adi'}&set(o['src']) and 'osm' in c['src'] and len(c['src'])==1 and sim(o['n'],c['n'])>=0.34)):
            dup=o;break
    if dup:
        for s in c['src']:
            if s not in dup['src']: dup['src'].append(s)
        if c.get('osm') and not dup.get('osm'): dup['osm']=c['osm']
        if c['p']=='building': dup['p']='building';dup['la'],dup['lo']=c['la'],c['lo']
        if not dup['w']: dup['w']=c['w']
        continue
    out.append(c)
C=out

# ---- manual review (23 Dec 2026): duplicates across sources, chapels, families from source pages
def find(p,src=None):
    r=[c for c in C if re.search(p,c['n'],re.I) and (src is None or (c['src']==[src[1:]] if src[0]=='=' else src in c['src']))]
    assert len(r)==1,(p,[c['n'] for c in r]);return r[0]
def merge(keep,drop,name=None,usepos=False):
    k=find(*keep) if isinstance(keep,tuple) else find(keep);d=find(*drop) if isinstance(drop,tuple) else find(drop)
    for s in d['src']:
        if s not in k['src']: k['src'].append(s)
    if d.get('osm') and not k.get('osm'): k['osm']=d['osm']
    if usepos or (d['p']=='building' and k['p']!='building'): k['la'],k['lo'],k['p']=d['la'],d['lo'],d['p']
    if not k['w']: k['w']=d['w']
    if not k['addr']: k['addr']=d['addr']
    if name: k['n']=name
    C.remove(d)
LENT=[]
for p in ('^Chiesa di San Pietro Celestino$','^Chiesa di Santa Maria della Vittoria$','^Chiesa di Santa Maria Podone$'):
    for c in [c for c in C if re.search(p,c['n']) and c['g']=='C']:
        LENT.append(c['n']);C.remove(c)   # Catholic-owned churches lent to Orthodox parishes: shown once, as the congregation that worships there
print('lent',LENT)
merge(('^Chiesa di Santa Maria Nascente$','=arch'),'^Duomo di Milano',name='Duomo di Milano (Cathedral of Santa Maria Nascente)')
merge(('Santi Apostoli e Nazaro','arch'),'^Basilica San Nazaro in Brolo')
merge(('^Chiesa di Santa Maria e San Pietro$','arch'),'^Abbazia di Chiaravalle',name='Abbazia di Chiaravalle (Santa Maria e San Pietro)')
merge('^Chiesa di San Pietro Celestino$','COPTA ORTODOSSA DI MILANO',name='Chiesa Copta Ortodossa di San Pietro Celestino')
merge("^All Saints' Anglican Church$",'^CHIESA DI ALL SAINTS',name="All Saints' Anglican Church")
merge('^Chiesa di Santa Maria della Vittoria$','ROMENA DELLA PENTECOSTE',name='Parrocchia Ortodossa Romena della Pentecoste (Santa Maria della Vittoria)')
merge('Hanmaum','CENTRO CRISTIANO EVANGELICO',usepos=True) if any('Hanmaum' in c['n'] for c in C) else None
for c in C:
    if 'CENTRO CRISTIANO EVANGELICO' in c['n']: c['n']='Chiesa Cristiana Evangelica Hanmaum';c['g']='R';c['src'].append('valdese')
C.remove(find('ASSOCIAZIONE DEBRE GHENET'))   # moved in 2007 to Via Ippocrate 45 (Council of Christian Churches page)
for p in ('^Cappella$',"^Cappella dell'Oratorio$",'^Cappella di Stazione$','^Ave Maria$','^Maria di Fatima$','^Cappella dei Santi Carlo e Federico','^Cappella di Santa Teresa','^Chiesa del Beccaria'):
    C.remove(find(p))
for c in [c for c in C if c['g']=='I' and c['src']==['osm']]:
    m=[o for o in C if o['g']=='C' and dist((o['la'],o['lo']),(c['la'],c['lo']))<200 and sim(o['n'],c['n'])>=0.5]
    if m:
        m[0]['src'].append('osm');m[0]['osm']=m[0].get('osm') or c['osm'];m[0]['la'],m[0]['lo'],m[0]['p']=c['la'],c['lo'],'building';C.remove(c)
    elif re.match(r'(?i)chiesa (di|della|dei) (san|santa|sant|santi|ss|sacra|beata|madonna)',c['n']): c['g']='C'
find('^Chiesa di Santa Maria del Podone$').update(g='O',n='Chiesa Ortodossa Greca di Santa Maria Podone (Ecumenical Patriarchate)',gev='Council of Christian Churches of Milan, page of the Ecumenical Patriarchate')
for p in ('^Betel$','^Sabaoth Milano$','CORPO DI CRISTO','VIVERE PER CRISTO','DELLA RICONCILIAZIONE','SEMPLICEMENTE AMORE'):
    find(p)['g']='V'
# readable names for register entries written in capitals
SMALL={'of','di','del','della','dei','degli','delle','in','e','a','al','alla','per','tutte','le','il','lo','la','nel'}
def tc(n):
    if n!=n.upper(): return n
    w=n.lower().replace('’',"'").split()
    out=[]
    for i,t in enumerate(w):
        if t in ('gsn',): out.append(t.upper())
        elif i and t in SMALL: out.append(t)
        else: out.append(t[:1].upper()+t[1:])
    return ' '.join(out).replace("Gesu'","Gesù").replace("E'","è").replace('Coopta','Copta')
for c in C: c['n']=tc(c['n'])
print('total',len(C),collections.Counter(c['g'] for c in C))
print(collections.Counter(tuple(sorted(set(c['src']))) for c in C))
json.dump(C,open(O+'churches0.json','w'),ensure_ascii=False,indent=0)
for c in C:
    if c['g']!='C': print(c['g'],'|',c['n'],'|',c['addr'],'|',c['src'],c.get('osmd',''))
