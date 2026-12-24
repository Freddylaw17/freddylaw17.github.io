# Final congregation records for Lima: names, family, denomination with its evidence, placement, address privacy, area.
import pickle,re,json,collections,sys
sys.path.insert(0,'/tmp/li/build')
from churches import *
from shapely.geometry import Point
from shapely.strtree import STRtree
W='/tmp/li/work/'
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
    s=re.sub(r'\b(Iacym|Mmm|Ladp|Adp|Iasd|Iep|Idp|Mci|Icpp|Sjl|Smp|Ves|Vmt|Sjm)\b',lambda m:m.group(1).upper(),s)
    return s
FLAT=re.compile(r'\bDPTO|DEPARTAMENTO|\bINT\b|INTERIOR|\bPISO\b|\bOF\.|\bOFICINA|\bTORRE\b|\bBLOCK|\bEDIFICIO|\bEDIF\b|\bCONDOMINIO|\bSTAND\b|\bTIENDA\b',re.I)
EXTRA_EXCL=re.compile(r'LUZ DEL ATARDECER|TABERNACULO BETHLEHEM|MENSAJE DEL TIEMPO|^LIMA TEMPLO$|TEMPLO DE LIMA$|WATV|IGLESIA DE DIOS SOCIEDAD|SOCIEDAD MISIONERA MUNDIAL|ESTACA |\bLDS\b')
# Catholic diocese by territory (es.wikipedia / diocesan sites); used only where no source names the diocese
CAR={'Ancón','Carabayllo','Comas','Independencia','Los Olivos','Puente Piedra','San Martín de Porres','Santa Rosa'}
CHO={'San Juan de Lurigancho','Santa Anita','Chaclacayo','Lurigancho-Chosica'}
LUR={'San Juan de Miraflores','Villa El Salvador','Villa María del Triunfo','Lurín','Punta Hermosa','Punta Negra','San Bartolo','Santa María del Mar','Pucusana'}
def dio_t(d):
    n=d['n']
    if d['prov']=='Callao': return 'Diocese of Callao'
    if n in CAR: return 'Diocese of Carabayllo'
    if n in CHO: return 'Diocese of Chosica'
    if n in LUR: return 'Diocese of Lurín'
    if n=='Ate': return 'Diocese of Chosica or Archdiocese of Lima (Ate is split)'
    if n=='Pachacámac': return 'Diocese of Lurín or Archdiocese of Lima (not confirmed for Pachacámac)'
    if n=='Cieneguilla': return 'Archdiocese of Lima or Diocese of Chosica (not confirmed for Cieneguilla)'
    return 'Archdiocese of Lima'
NETS=[(r'\bIDP\b','T','Church of God of Prophecy'),(r'ASAMBLES? DE DIOS|ASAMBLEA DE DIOS','T','Assemblies of God of Peru'),(r'ALIANZA CRISTIANA','V','Christian and Missionary Alliance (IACYM)'),
 (r'MINISTERIOS? EBENEZER','I','Ministerios Ebenezer (own network of sites)'),(r'IGLESIA CRISTIANA FILADELFIA','I','Iglesia Cristiana Filadelfia (name shared by several churches; network not confirmed)'),
 (r'CRISTO LA ROCA|CRISTO ES LA ROCA','I','Iglesia Cristo la Roca (name shared by several churches; network not confirmed)'),
 (r'CRISTO VIENE','I','Iglesia Cristo Viene (name shared by several churches; network not confirmed)')]
cong=[];seen=collections.Counter();drop=collections.Counter()
for o in M['cong']:
    srcs=list(dict.fromkeys(o['srcs']))
    allnames=' | '.join(norm(n) for n in o['names'])
    if EXTRA_EXCL.search(allnames) or any(WD.get(w,[[0,'']])[0][1]=='X' for w in o.get('webs',[])): drop['non-mainstream (second pass)']+=1; continue
    nm=o['name']
    for s in 'ALGOV':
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
    if f=='I' and not d:
        for rx,ff,dn in NETS:
            if re.search(rx,norm(nm)): f,d,ds=ff,dn,'n'; break
    if f=='I' and re.search(r'FRANCISCAN|CARMELIT|DOMINIC|AGUSTIN(O|A)S?\b',norm(nm)) and not re.search(r'CRISTIAN|EVANGEL',norm(nm)): f='C'
    ai=which(o['la'],o['lo'])
    dd=dist_of(o['la'],o['lo'])
    if f=='C':
        if o.get('dio'): d=o['dio']; ds='a'
        else: d=dio_t(dd); ds='t'
    addr=(o.get('addr') or '') if ({'A','L'}&set(srcs)) else ''
    addr=re.sub(r'\s+',' ',addr).strip(' ,')
    addr=re.sub(r'\s*[–-]\s*Lima\s*\d+\s*$','',addr)
    la,lo=o['la'],o['lo']
    p='building' if 'O' in srcs else ('address' if srcs[0] in 'AGL' else 'listing')
    if addr and FLAT.search(addr): addr=''
    chap=1 if re.match(r'(CAPILLA|ERMITA|ORATORIO)\b',norm(nm)) else 0
    ti='a' if ({'A','L','G'}&set(srcs)) else ('s' if 'O' in srcs else 'v')
    web=''
    for w in o.get('webs',[]):
        if w and not re.search(r'youtube|instagram|facebook|fb\.me|twitter|linktr|wa\.me|whatsapp|tiktok|goo\.gl|google\.com|forms\.gle|bit\.ly|youtu\.be|beacons|t\.me|about\.me|spotify|zeno|wa\.link|wixsite|blogspot|maps\.app',w): web=w; break
    cong.append(dict(n=nm,g=f,dn=d,ds=ds,a=addr,la=la,lo=lo,p=p,ti=ti,srcs=''.join(sorted(set(srcs),key='ALGOV'.index)),ai=ai,dist=dd['n'],w=web,ch=chap,lt=langs(nm)))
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
print('final clean-up removed',before-len(cong),'now',len(cong))
pickle.dump(cong,open(W+'cong.pkl','wb'))
