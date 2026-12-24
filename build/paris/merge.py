import json,re,math,collections,pickle,difflib
from shapely.geometry import Point,shape
from shapely.strtree import STRtree
from churches import *
areas=pickle.load(open(W+'areas.pkl','rb'))
polys=[a['geom'] for a in areas]; tree=STRtree(polys)
def which(la,lo):
    p=Point(lo,la)
    for i in tree.query(p):
        if polys[i].contains(p): return areas[i]
    return None
INST=re.compile(r"HOPITAL|HOSPICE|LYCEE|COLLEGE|ECOLE|INSTITUT|INSTITUTION|SEMINAIRE|COUVENT|MONASTERE|CARMEL|ABBAYE|PRIEURE|MAISON (DE|DES|MERE|SAINT)|CIMETIERE|AUMONERIE|EHPAD|RESIDENCE|CLINIQUE|ANCIENNE|DESAFFECT|CRYPTE|SOUS TERRE|LYCEE|PENSIONNAT|FOYER|RETRAITE|PRISON|MAISON D ARRET|UNIVERSIT|CHATEAU|NOVICIAT|ORATOIRE PRIVE")
osm=[];dropped=collections.Counter()
for x in json.load(open(R+'pow.json'))['elements']:
    t=x['tags']
    if t.get('religion')!='christian': continue
    la=x.get('lat') or x['center']['lat']; lo=x.get('lon') or x['center']['lon']
    n=t.get('name') or ''
    den=(t.get('denomination') or '').lower()
    if not n: dropped['osm: no name']+=1; continue
    if den in OSM_EXCL_DEN or EXCL.search(norm(n)): dropped['osm: non-mainstream']+=1; continue
    if INST.search(norm(n)) or t.get('access') in ('private','no') or t.get('disused') or t.get('historic')=='ruins': dropped['osm: chapel of an institution, private or former']+=1; continue
    a=which(la,lo)
    if a is None: dropped['osm: outside area']+=1; continue
    osm.append(dict(src='osm',oid=x['type'][0]+str(x['id']),n=n,den=den,la=la,lo=lo,bld=t.get('building') or '',w=t.get('website') or t.get('contact:website') or '',
                    addr=' '.join(filter(None,[t.get('addr:housenumber'),t.get('addr:street')])),pc=t.get('addr:postcode') or '',area=a,chap=bool(re.search(r'^CHAPELLE',norm(n)) or t.get('building')=='chapel')))
# collapse OSM duplicates (node + building with same name within 60 m)
osm.sort(key=lambda o:(o['bld']=='' ,))
keep=[]
for o in osm:
    if any(dist(o['la'],o['lo'],k['la'],k['lo'])<60 and difflib.SequenceMatcher(None,norm(o['n']),norm(k['n'])).ratio()>.7 for k in keep): dropped['osm: duplicate point']+=1; continue
    keep.append(o)
osm=keep
sites,sd=sirene_sites()
HOME=re.compile(r"\bCHEZ\b|\bC O\b|\bMR\b|\bMME\b|\bMLLE\b|\bMONSIEUR\b|\bMADAME\b|\bM ET MME\b|\bAPP?T?\b|\bAPPART|\bETAGE\b|\bETG\b|\bESC(ALIER)?\b|\bPORTE\b|\bBAL\b|BOITE AUX LETTRES|\bLOGEMENT\b|\bLOT\b|\bRES(IDENCE)?\b|\bPAVILLON\b")
STOP={'EGLISE','PAROISSE','ASS','ASSOCIATION','CULTUELLE','DE','DU','DES','LA','LE','L','D','ET','A','EN','PARIS','FRANCE','SAINT','SAINTE','ST','STE','EVANGELIQUE','PROTESTANTE','CHRETIENNE','CENTRE','COMMUNAUTE','MISSION','INTERNATIONAL','INTERNATIONALE'}
def toks(n): return {w for w in norm(n).split() if w not in STOP and len(w)>2}
def namesim(a,b):
    ta,tb=toks(a),toks(b)
    if not ta or not tb: return 0
    return len(ta&tb)/min(len(ta),len(tb))
# match each Sirene site to an OSM church
used=collections.defaultdict(list)
out=[]
for s in sites:
    if s['la'] is None: s['area']=None
    else: s['area']=which(s['la'],s['lo'])
    best=None
    if s['la'] is not None:
        for o in osm:
            d=dist(s['la'],s['lo'],o['la'],o['lo'])
            if d>200: continue
            sim=namesim(s['n'],o['n'])
            fs,fo=family(s['n']),family(o['n'],o['den'])
            ok=(d<=200 and sim>=.5) or (d<=60 and (fs==fo or 'I' in (fs,fo)))
            if ok and (best is None or (sim,-d)>(best[1],-best[2])): best=(o,sim,d)
    s['match']=best
print('weak',sum(1 for s in sites if s.get('weak')),'weak matched',sum(1 for s in sites if s.get('weak') and s['match']));print('sirene sites',len(sites),'matched',sum(1 for s in sites if s['match']))
# assemble congregations
cong=[];sid=collections.Counter()
osm_by=collections.defaultdict(list)
for s in sites:
    if s['match']: osm_by[s['match'][0]['oid']].append(s)
ACC=[('Pentecotiste','Pentecôtiste'),('Pentecote','Pentecôte'),('Presbyterienne','Presbytérienne'),('Presbyterien','Presbytérien'),('Reformee','Réformée'),('Lutherienne','Luthérienne'),('Chretienne','Chrétienne'),('Chretiens','Chrétiens'),('Chretien','Chrétien'),('Assemblee','Assemblée'),('Coreens','Coréens'),('Coreenne','Coréenne'),('Communaute','Communauté'),('Grace','Grâce'),('Verite','Vérité'),('Esperance','Espérance'),('Eternel','Éternel'),('Fidele','Fidèle'),('Priere','Prière'),('Reveil','Réveil'),('Paturage','Pâturage'),('Revelatrice','Révélatrice'),('Generation','Génération'),('Benediction','Bénédiction'),('Freres','Frères'),('Frere','Frère'),('Evangile','Évangile'),('Evangeliste','Évangéliste'),('Evangeliques','Évangéliques'),('Methodiste','Méthodiste'),('Armenienne','Arménienne'),('Apotre','Apôtre'),('Bapteme','Baptême'),('Celebration','Célébration'),('Delivrance','Délivrance'),('Esprit','Esprit'),('Eglises','Églises'),('Eglise','Église'),('Ecclesiale','Ecclésiale'),('Misericorde','Miséricorde'),('Federation','Fédération'),('Coeur','Cœur'),('Epiphanie','Épiphanie'),('Notre Dame','Notre-Dame'),('Saint Esprit','Saint-Esprit'),('Paroissse','Paroisse')]
def title(n):
    t=n.title()
    for a in [' De ',' Du ',' Des ',' La ',' Le ',' Les ',' Et ',' En ',' A ',' Au ',' Aux ',' D\'',' L\'']: t=t.replace(a,a.lower())
    t=re.sub(r"\bSt\b",'Saint',t); t=re.sub(r"\bSte\b",'Sainte',t); t=re.sub(r"\bEgl(ise)?\b",'Église',t); t=re.sub(r'\bN D\b','Notre-Dame',t)
    t=re.sub(r"\bEvangelique\b",'Évangélique',t); t=re.sub(r"\(([A-Za-z\. ]+)\)$",lambda m:'('+m.group(1).upper()+')',t)
    for a,b in ACC: t=re.sub(r'\b'+a+r'\b',b,t)
    t=t.strip()
    for _ in range(4):
        t=re.sub(r"^(Association|Assoc|Asso|Ass|Cult|Cultu|Cultuelle|Culturelle|Loi 1901|De L'|De la|De l'|De|Du|Des|D'|L'|La)\b\.?\s*",'',t,flags=re.I).strip(" -,'")
    return t[0].upper()+t[1:] if t else t
def addr(a):
    t=re.sub(r'\s+',' ',a).title()
    t=re.sub(r"(?<=\s)(De|Du|Des|La|Le|Les|Et|Sur|Sous|En|Aux|Au)\b",lambda m:m.group(1).lower(),t)
    t=re.sub(r"(?<=\s)(D|L)'",lambda m:m.group(1).lower()+"'",t)
    return t
for o in osm:
    reg=osm_by.get(o['oid'],[])
    fam=family(o['n'],o['den'])
    if fam=='I' and reg: fam=family(reg[0]['n'])
    a=o['area']
    cong.append(dict(n=o['n'],g=fam,dn='; '.join(sorted({'SIREN '+r['siren']+' ('+title(r['n'])+')' for r in reg})),a=o['addr'] or (addr(reg[0]['a']) if reg and not HOME.search(norm(reg[0]['a']+' '+reg[0]['comp'])) else ''),
                     z=o['pc'],la=o['la'],lo=o['lo'],p='building',w=o['w'],ti='d' if reg else 's',osm=o['oid'],chap=o['chap'],area=a,den=o['den']))
for s in sites:
    if s['match']: continue
    if s.get('weak'): continue
    if s['la'] is None or s['area'] is None: continue
    home=bool(HOME.search(norm(s['a']+' '+s['comp'])))
    a=s['area']
    if home:
        c=a['geom'].representative_point(); la,lo=c.y,c.x
    else: la,lo=s['la'],s['lo']
    # dedupe: same SIREN already added at same area
    key=(s['siren'],a['id'])
    if key in sid: continue
    sid[key]+=1
    addr_='' if home else addr(s['a'])
    cong.append(dict(n=title(s['n']),g=family(s['n']),dn='SIREN '+s['siren'],a=addr_,z=s['cp'] or '',la=la,lo=lo,p='area' if home else 'address',w='',ti='d',osm='',chap=False,area=a,den=''))
kept=[]
for c in cong:
    if c['osm']=='' :
        dup=next((k for k in kept if k['osm']=='' and dist(c['la'],c['lo'],k['la'],k['lo'])<20 and namesim(c['n'],k['n'])>=.5),None)
        if dup: dup['dn']+='; '+c['dn']; continue
    kept.append(c)
print('deduped',len(cong)-len(kept)); cong=kept
print('congregations',len(cong),collections.Counter(c['ti'] for c in cong),collections.Counter(c['g'] for c in cong))
print(dropped, sd)
pickle.dump(dict(cong=cong,dropped=dropped,sd=sd,nsites=len(sites)),open(W+'cong.pkl','wb'))
