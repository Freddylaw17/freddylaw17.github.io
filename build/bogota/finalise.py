# Final congregation records: names, family, denomination with its evidence, placement, address privacy, area.
import pickle,re,json,collections,sys
sys.path.insert(0,'/tmp/bo/build')
from churches import *
from shapely.geometry import Point
from shapely.strtree import STRtree
W='/tmp/bo/work/'
M=pickle.load(open(W+'merged.pkl','rb')); A=pickle.load(open(W+'areas.pkl','rb')); areas=A['areas']
WD=json.load(open(W+'webden.json'))
polys=[a['geom'] for a in areas]; T=STRtree(polys)
def which(la,lo):
    p=Point(lo,la)
    for i in T.query(p):
        if polys[i].contains(p): return i
    return int(T.nearest(p))
SMALL={'De','Del','La','Las','Los','El','Y','En','A','Al','O','E'}
def tc(s):
    s=re.sub(r'\s+',' ',s.strip())
    if s.upper()==s or s.lower()==s:
        w=s.lower().split(' '); s=' '.join(x if (i and x.title() in SMALL) else x[:1].upper()+x[1:] for i,x in enumerate(w))
        s=re.sub(r'\b(Ielco|Mci|Mmm|Ipuc|Ad|Icdc|Ccc|Iccla|Sdc)\b',lambda m:m.group(1).upper(),s)
    return s
FLAT=re.compile(r'\bAPTO|APARTAMENTO|\bAP\b|INTERIOR|\bINT\b|\bPISO\b|\bTORRE\b|\bCASA \d|\bBLOQUE|\bCONJUNTO|\bEDIFICIO|\bOFICINA|\bOF\b|\bLOCAL\b',re.I)
TI={'A':'a','R':'g','I':'g','O':'s','V':'v'}
DIO={'ENGATIVA':'Diocese of Engativá','FONTIBON':'Diocese of Fontibón','KENNEDY':'Diocese of Fontibón','BOSA':'Diocese of Fontibón or Diocese of Soacha (not confirmed for Bosa)','SUBA':'Archdiocese of Bogotá or Diocese of Engativá (Suba is split)'}
cong=[];seen=collections.Counter()
for o in M['cong']:
    srcs=list(dict.fromkeys(o['srcs']))
    # display name: archdiocese directory, register, OSM, IDECA, Overture, in that order
    nm=o['name']
    for s in 'ARIOV':
        for c_s,c_n in zip(o['srcs'],o['names']):
            if c_s==s and c_n and not c_n.startswith('Capilla católica (sin nombre'): nm=c_n; break
        else: continue
        break
    nm=tc(nm)
    f,d=o['f'],o['d']; ds=''
    if d: ds='n' if 'A' not in srcs else 'a'
    if 'R' in srcs and o.get('ent') and d: ds='r'
    for w in o.get('webs',[]):
        h=WD.get(w)
        if h and h[0][1]!='X' and not d:
            hh=h[0]
            if 'Reformed church' in [x[2] for x in h] and any(x[1]=='B' for x in h): hh=(0,'B','Reformed Baptist')
            f,d,ds=hh[1],hh[2],'w'
    ai=which(o['la'],o['lo']); a=areas[ai]
    if f=='C' and not d:
        d=DIO.get(a['loc'],'Archdiocese of Bogotá'); ds='t'
    if f=='C' and d=='Archdiocese of Bogotá' and 'A' not in srcs and a['loc'] in DIO and not DIO[a['loc']].startswith('Arch'): d=DIO[a['loc']]; ds='t'
    if f=='C' and d=='Archdiocese of Bogotá' and not ds: ds='a'
    if f=='C' and d.startswith('Archdiocese') and 'A' not in srcs and ds!='t': ds='t'
    addr=''
    for c_s in ('A','R','O'):
        if c_s in srcs:
            if c_s=='A': addr=o.get('addr') or ''
            elif c_s=='R': addr=o.get('addr') or addr
            break
    addr=re.sub(r'\s+',' ',addr).strip(' ,')
    la,lo=o['la'],o['lo']
    p='building' if 'O' in srcs else ('address' if srcs[0] in 'AR' else ('point' if srcs[0]=='I' else 'listing'))
    if addr and FLAT.search(addr) and p!='building':
        c=a['geom'].representative_point(); la,lo=c.y,c.x; p='area'; addr=''
    elif addr and FLAT.search(addr): addr=''
    chap=1 if re.match(r'(CAPILLA|ERMITA|ORATORIO)\b',norm(nm)) else 0
    ti=TI[srcs[0]] if srcs[0]!='O' else 's'
    if 'A' in srcs: ti='a'
    elif ('R' in srcs or 'I' in srcs): ti='g'
    elif 'O' in srcs: ti='s'
    else: ti='v'
    web=''
    for w in o.get('webs',[]):
        if w and not re.search(r'youtube|instagram|facebook|twitter|linktr|wa\.me|whatsapp|tiktok|goo\.gl|google\.com|forms\.gle|bit\.ly|youtu\.be|beacons|t\.me|about\.me|spotify|zeno|wa\.link|tusanagustin',w): web=w; break
    seen[norm(nm)]+=1
    cong.append(dict(n=nm,g=f,dn=d,ds=ds,a=addr,la=la,lo=lo,p=p,ti=ti,srcs=''.join(sorted(set(srcs),key='AROIV'.index)),ai=ai,w=web,ch=chap,lt=langs(nm)))
print(len(cong),collections.Counter(c['g'] for c in cong),collections.Counter(c['ti'] for c in cong),collections.Counter(c['p'] for c in cong))
print('denomination found (non-Catholic):',sum(1 for c in cong if c['g']!='C' and c['dn']),'of',sum(1 for c in cong if c['g']!='C'))
print(collections.Counter(c['dn'] for c in cong if c['g']!='C').most_common(40))
pickle.dump(cong,open(W+'cong.pkl','wb'))
