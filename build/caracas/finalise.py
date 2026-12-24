# Final congregation records for Caracas: names, family, denomination with its evidence, placement, address privacy, area.
import pickle,re,json,collections,sys
sys.path.insert(0,'/tmp/ca/build')
from churches import *
from shapely.geometry import Point
from shapely.strtree import STRtree
W='/tmp/ca/work/'
M=pickle.load(open(W+'merged.pkl','rb')); A=pickle.load(open(W+'areas.pkl','rb')); areas=A['areas']
WD=json.load(open(W+'webden.json'))
polys=[a['geom'] for a in areas]; T=STRtree(polys)
DP=[d['g'] for d in A['dist']]; TD=STRtree(DP)
def which(la,lo):
    p=Point(lo,la)
    for i in T.query(p):
        if polys[i].contains(p): return i
    return None
def dist_of(la,lo):
    p=Point(lo,la)
    for i in TD.query(p):
        if DP[i].contains(p): return A['dist'][i]
    return A['dist'][int(TD.nearest(p))]
SMALL={'De','Del','La','Las','Los','El','Y','En','A','Al','O','E'}
def tc(s):
    s=re.sub(r'\s+',' ',s.strip())
    if s.upper()==s or s.lower()==s:
        w=s.lower().split(' '); s=' '.join(x if (i and x.title() in SMALL) else x[:1].upper()+x[1:] for i,x in enumerate(w))
    s=re.sub(r'\b(Acym|Acymv|Mmm|Iasd|Ipuv|Cci|Ccn|Mci|Uepv|Cnbv|Adv|Ubf)\b',lambda m:m.group(1).upper(),s)
    return s
FLAT=re.compile(r'\bDPTO|DEPARTAMENTO|\bINT\b|INTERIOR|\bPISO\b|\bOF\.|\bOFICINA|\bTORRE\b|\bBLOCK|\bEDIFICIO|\bEDIF\b|\bCONDOMINIO|\bSTAND\b|\bTIENDA\b',re.I)
EXTRA_EXCL=re.compile(r'SOCIEDAD DE SAN PABLO|^CATEQUISTAS|CAPILLA COLEGIO|PIAS DICIPULAS|IGLESIA UNIVERSAL|NUEVA ERA DEL CRISTO|\bINEC\b|IGLESIA DEL SENOR JESUCRISTO|^IGLESIA DE JESUCRISTO$|ARCA DE MIRA|MINISTERIO DE EDUCACION|SUENOS DE GLORIA|\bPAGINA\b|HOGAR SAN JOSE|FUNERARIA|LUZ DEL ATARDECER|TABERNACULO BETHLEHEM|MENSAJE DEL TIEMPO|^LIMA TEMPLO$|TEMPLO DE LIMA$|WATV|IGLESIA DE DIOS SOCIEDAD|SOCIEDAD MISIONERA MUNDIAL|ESTACA |\bLDS\b')
# Catholic diocese by territory (es.wikipedia / diocesan sites); used only where no source names the diocese
def dio_t(d):
    if d['mun']=='Sucre': return 'Diocese of Petare'
    return 'Archdiocese of Caracas'
NETS=[(r'ALIANZA CRISTIANA','V','Christian and Missionary Alliance of Venezuela (ACyMV)'),
 (r'MINISTERIOS? EBENEZER','I','Ministerios Ebenezer (own network of sites)'),(r'IGLESIA CRISTIANA FILADELFIA','I','Iglesia Cristiana Filadelfia (name shared by several churches; network not confirmed)'),
 (r'CRISTO LA ROCA|CRISTO ES LA ROCA','I','Iglesia Cristo la Roca (name shared by several churches; network not confirmed)'),
 (r'CRISTO VIENE','I','Iglesia Cristo Viene (name shared by several churches; network not confirmed)')]
cong=[];seen=collections.Counter();drop=collections.Counter()
for o in M['cong']:
    srcs=list(dict.fromkeys(o['srcs']))
    allnames=' | '.join(norm(n) for n in o['names'])
    if EXTRA_EXCL.search(allnames) or any(WD.get(w,[[0,'']])[0][1]=='X' for w in o.get('webs',[])): drop['non-mainstream (second pass)']+=1; continue
    nm=o['name']
    for s in 'GWOV':
        hit=[c_n for c_s,c_n in zip(o['srcs'],o['names']) if c_s==s and c_n and not c_n.startswith('Capilla católica (sin nombre')]
        if hit: nm=hit[0]; break
    nm=tc(nm)
    f,d=o['f'],o['d']; ds='n' if d else ''
    for w in o.get('webs',[]):
        h=WD.get(w)
        if h and not d:
            hh=h[0]
            if 'Reformed church' in [x[2] for x in h] and any(x[1]=='B' for x in h): hh=(0,'B','Reformed Baptist')
            if f in('I',hh[1]) or (f=='T' and hh[1]=='T') or (f=='V' and hh[1] in 'VT'): f,d,ds=hh[1],hh[2],'w'
    nn_=norm(nm)
    if re.search(r'NAZARENO DE ARTIGAS',nn_): f,d,ds='E','Church of the Nazarene','n'
    if re.search(r'\bUBF\b',nn_): f,d,ds='V','University Bible Fellowship (UBF)','n'
    if any('cceg12' in (w or '') for w in o.get('webs',[])): f,d,ds='T','International Charismatic Mission (MCI / G12)','w'
    if any('ccpcaracas' in (w or '') for w in o.get('webs',[])): f,d,ds='T','Centro Cristiano Pentecostal (own church)','w'
    if f=='I' and not d and re.search(r'APOSTOLIC|PROFETIC|AVIVAMIENTO|RESTAURA|UNCION|SOBRENATURAL|RHEMA|VINO NUEVO|ESPIRITU SANTO|SHEKINAH|INTERCESION',nn_): f='T'
    if f=='I' and not d:
        for rx,ff,dn in NETS:
            if re.search(rx,norm(nm)): f,d,ds=ff,dn,'n'; break
    if f=='I' and re.search(r'FRANCISCAN|CARMELIT|DOMINIC|AGUSTIN(O|A)S?\b',norm(nm)) and not re.search(r'CRISTIAN|EVANGEL',norm(nm)): f='C'
    ai=which(o['la'],o['lo'])
    dd=dist_of(o['la'],o['lo'])
    if f=='C' and re.search(r'RENACER',nn_): f,d,ds='I','',''
    if f=='C':
        if o.get('dio'): d=o['dio']; ds='a'
        else: d=dio_t(dd); ds='t'
        if re.search(r'SAN JORGE',nn_) and 'G' not in srcs: d='Melkite Greek Catholic Church (Apostolic Exarchate of Venezuela)'; ds='n'
        if re.search(r'CHARBEL|MARONIT',nn_): d='Maronite Catholic Church'; ds='n'
    addr=''
    addr=re.sub(r'\s+',' ',addr).strip(' ,')
    
    la,lo=o['la'],o['lo']
    p='building' if ('O' in srcs or srcs[0]=='W') else ('address' if srcs[0]=='G' else 'listing')
    if addr and FLAT.search(addr): addr=''
    chap=1 if re.match(r'(CAPILLA|ERMITA|ORATORIO)\b',norm(nm)) else 0
    ti='a' if 'G' in srcs else ('s' if ({'O','W'}&set(srcs)) else 'v')
    web=''
    for w in o.get('webs',[]):
        if w and not re.search(r'youtube|instagram|facebook|fb\.me|twitter|linktr|wa\.me|whatsapp|tiktok|goo\.gl|google\.com|forms\.gle|bit\.ly|youtu\.be|beacons|t\.me|about\.me|spotify|zeno|wa\.link|wixsite|blogspot|maps\.app',w): web=w; break
    cong.append(dict(n=nm,g=f,dn=d,ds=ds,a=addr,la=la,lo=lo,p=p,ti=ti,srcs=''.join(sorted(set(srcs),key='GWOV'.index)),ai=ai,dist=dd['n'],mun=dd['mun'],w=web,ch=chap,lt=langs(nm)))
print(drop,len(cong),collections.Counter(c['g'] for c in cong),collections.Counter(c['ti'] for c in cong),collections.Counter(c['p'] for c in cong),'no hex',sum(c['ai'] is None for c in cong))
nc=[c for c in cong if c['g']!='C']
print('denomination found (non-Catholic):',sum(1 for c in nc if c['dn']),'of',len(nc))
print(collections.Counter(c['dn'] for c in nc).most_common(45))
print(collections.Counter(c['dn'] for c in cong if c['g']=='C').most_common(12))
# Final clean-up: places that are not congregations, name casing, wrong Catholic family from listings, near duplicates
NOTCONG=re.compile(r'HOSPITAL|SALUD MENTAL|VELATORIO|CASA HOGAR|TEOTERAPIA|^CONSTRUCTORES\b|CENTRO MEDICO|^HDAD\b|^CONGREG(ACION)?\.? (NTRA|BUEN PASTOR)|OBISPADO|ULTIMOS SANTOS|SANTOS DEL DIA|ULTIMOS DIAS|RED JUVENIL')
def fixcase(n):
    n=re.sub(r'(?<=[a-záéíóúñü])([ÁÉÍÓÚÑÜ][A-ZÁÉÍÓÚÑÜ]*)',lambda m:m.group(0).lower(),n)
    n=re.sub(r'(?<=\b[A-Z])([ÁÉÍÓÚÑ])(?=[a-z])',lambda m:m.group(0).lower(),n)
    n=n.strip()
    if n.startswith('"') and n.endswith('"'): n=n[1:-1].strip()
    if n.count('"')%2: n=n.replace('"','')
    return n
before=len(cong)
cong=[c for c in cong if not NOTCONG.search(norm(c['n']))]
for c in cong:
    c['n']=fixcase(c['n'])
    if c['n']=='Capilla católica (sin nombre en OpenStreetMap)': c['n']='Catholic chapel (no name on OpenStreetMap)'
    if c['g']=='C' and c['ti'] in 'vs' and re.search(r'RESTAURACION|CRISTIAN|EVANGEL|MINISTERIO|PUERTA (AL|DEL) CIELO|BELEN|MISION MUNDIAL|APOSTOLICA|ACYM|ALIANZA|AMISTAD|NUEVOS COMIENZOS',norm(c['n'])) and not re.search(r'PARROQ|CAPILLA|CATOLIC',norm(c['n'])):
        c['g']='I'; c['dn']=''; c['ds']=''
        nn=norm(c['n']).replace('ACYM','IACYM')
        for rx,ff,dn in DENOMS:
            if ff!='C' and re.search(rx,nn): c['g']=ff; c['dn']=dn; c['ds']='n'; break
keep=[];RANK={'a':0,'s':1,'v':2}
for c in sorted(cong,key=lambda c:RANK[c['ti']]):
    k=re.sub(r'[^A-Z]','',norm(c['n']))
    if any(re.sub(r'[^A-Z]','',norm(o['n']))==k and dist(o['la'],o['lo'],c['la'],c['lo'])<300 for o in keep if o['dist']==c['dist']): continue
    keep.append(c)
cong=keep
# second pass: a listing or OSM record whose name, without the generic words, matches a parish-list church nearby
def core(n): return re.sub(r'[^A-Z]','',re.sub(r'\b(IGLESIA|PARROQUIA|CAPILLA|TEMPLO|DE|DEL|LA|EL|LOS|LAS)\b','',norm(n)))
keep=[]
for c in cong:
    if c['ti']!='a' and any(o['ti']=='a' and core(o['n'])==core(c['n']) and dist(o['la'],o['lo'],c['la'],c['lo'])<400 for o in cong): continue
    keep.append(c)
cong=keep
# same listing name twice at two points: keep the first (Betesda Cota 905: the point at La Cancha, near Cota 905)
keep=[]
for c in sorted(cong,key=lambda c:({'a':0,'s':1,'v':2}[c['ti']],-c['lo'])):
    if c['ti']=='v' and any(norm(o['n'])==norm(c['n']) and dist(o['la'],o['lo'],c['la'],c['lo'])<3000 for o in keep): continue
    keep.append(c)
cong=keep
# websites that are not the church's own (link shorteners, site builders, unrelated sites)
for c in cong:
    if re.search(r'icontip|tuiter|antonrivs|metricool|wix\.com/',c.get('w','') or ''): c['w']=''
print('final clean-up removed',before-len(cong),'now',len(cong))
pickle.dump(cong,open(W+'cong.pkl','wb'))
