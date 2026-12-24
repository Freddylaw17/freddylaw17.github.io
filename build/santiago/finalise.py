# Final congregation records: names, family, denomination with its evidence, placement, address privacy, zone.
import pickle,re,json,collections,sys,math
sys.path.insert(0,'/tmp/sc/build')
from churches import *
from zone_of import zone
W='/tmp/sc/work/'
M=pickle.load(open(W+'merged.pkl','rb')); A=pickle.load(open(W+'areas.pkl','rb')); areas=A['areas']
WD=json.load(open(W+'webden.json'))
WEB_OK=lambda n: n not in('Iglesia del Señor','Churches of Christ','Brethren')
SMALL={'De','Del','La','Las','Los','El','Y','En','A','Al','O','E'}
def tc(s):
    s=re.sub(r'\s+',' ',s.strip()).strip('"“” .')
    if s.upper()==s or s.lower()==s:
        w=s.lower().split(' '); s=' '.join(x if (i and x.title() in SMALL) else x[:1].upper()+x[1:] for i,x in enumerate(w))
        s=re.sub(r'\b(Imp|Iump|Iep|Primp|Mci|Mmm|Ad|Ilch|Ielch|Ipch|Ubach)\b',lambda m:m.group(1).upper(),s)
    return s
FLAT=re.compile(r'\bDEPTO|DEPARTAMENTO|\bDPTO|\bOF\.|\bOFICINA|\bPISO\b|\bTORRE\b|\bBLOCK\b|\bBLOQUE|\bLOCAL\b',re.I)
cat=[o for o in M['cong'] if o['f']=='C' and ('A' in o['srcs'] or 'G' in o['srcs'])]
def nearest_dio(la,lo):
    b=min(cat,key=lambda o:(o['la']-la)**2+((o['lo']-lo)*0.84)**2)
    return b['d'] if b['d'] and not b['d'].startswith('Military') else 'Archdiocese of Santiago'
cong=[]
for o in M['cong']:
    srcs=list(dict.fromkeys(o['srcs']))
    nm=o['name']
    for s in 'AGOV':
        hit=[c_n for c_s,c_n in zip(o['srcs'],o['names']) if c_s==s and c_n and not c_n.startswith('Capilla católica (sin nombre')]
        if hit: nm=hit[0]; break
    nm=tc(nm)
    f,d=o['f'],o['d']; ds=''
    if d: ds='a' if ('A' in srcs or 'G' in srcs) and f=='C' else ('o' if o.get('extra') and not family(o['name'])[1] else 'n')
    if not d:
        for w in o.get('webs',[]):
            w2=w if w.startswith('http') else 'http://'+w
            h=WD.get(w2)
            if h and WEB_OK(h[1]) and f!='C': f,d,ds=h[0],h[1],'w'; break
    if f=='C' and not d: d=nearest_dio(o['la'],o['lo']); ds='t'
    addr=''
    if 'A' in srcs: addr=o.get('addr') or ''
    elif 'O' in srcs:
        for c_s,c in [(s,o)]: pass
        t=o.get('tags') or {}
        if t.get('addr:street') and t.get('addr:housenumber'): addr=t['addr:street']+' '+t['addr:housenumber']
    addr=re.sub(r'\s+',' ',addr).strip(' ,')
    la,lo=o['la'],o['lo']; p=o['p']
    if addr and FLAT.search(addr): addr=''
    chap=1 if re.match(r'(CAPILLA|ERMITA|ORATORIO)\b',norm(nm)) else 0
    ti='a' if ('A' in srcs or 'G' in srcs) else 's' if 'O' in srcs else 'v'
    web=''
    for w in o.get('webs',[]):
        if w and not re.search(r'youtube|instagram|facebook|twitter|linktr|wa\.me|whatsapp|tiktok|goo\.gl|google\.com|forms\.gle|bit\.ly|youtu\.be|beacons|t\.me|about\.me|spotify|wa\.link|gcatholic',w): web=w; break
    ai=o['zi'] if o.get('zi') is not None else zone(la,lo)
    cong.append(dict(n=nm,g=f,dn=d,ds=ds,a=addr,la=la,lo=lo,p=p,ti=ti,srcs=''.join(sorted(set(srcs),key='AGOV'.index)),ai=ai,w=web,ch=chap,lt=langs(nm)))
print(len(cong),collections.Counter(c['g'] for c in cong),collections.Counter(c['ti'] for c in cong),collections.Counter(c['p'] for c in cong))
nc=[c for c in cong if c['g']!='C']
print('denomination found (non-Catholic):',sum(1 for c in nc if c['dn']),'of',len(nc))
print(collections.Counter(c['dn'] for c in nc).most_common(45))
print(collections.Counter(c['dn'] for c in cong if c['g']=='C').most_common(8))

# Late fixes (23 Dec): leave out ICOC, Christadelphians, New Apostolic; listing-only "Catholic" with evangelical names -> not stated
XL=re.compile(r'INTERNACIONAL DE CRISTO|CRISTADELF|NUEVA APOST',re.I)
n0=len(cong);cong=[c for c in cong if not XL.search(c['n'])];print('late excluded',n0-len(cong))
EV=re.compile(r'PROTESTANTE|ALABANZA|AVIVAMIENTO|\bMOVER\b|MARANAT|\bVI[NÑ]A\b|VISION|PRIMERA|REY DE REYES|\bTEMPLO\b|\bUCB\b|\bANJ\b|\bIACH\b|TRINIDAD',re.I)
k=0
for c in cong:
    if c['g']=='C' and c['ti']=='v' and EV.search(c['n']) and not re.search(r'PARROQUIA|CAPILLA|SANTUARIO',c['n'],re.I):
        c['g']='I';c['dn']='';c['ds']='';k+=1
print('listing-only Catholic -> not stated',k)
pickle.dump(cong,open(W+'cong.pkl','wb'))
