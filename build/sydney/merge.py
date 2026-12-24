# Merge register congregations with OpenStreetMap churches; classify family; place; privacy.
import json,pickle,re,math,collections,numpy as np
from rapidfuzz import fuzz
W='/tmp/syd/work/'
o=pickle.load(open(W+'osm.pkl','rb'));K=json.load(open(W+'acnc_geo.json'));SAL=pickle.load(open(W+'sal_gsyd.pkl','rb'))
BAD=re.compile(r"jehovah|kingdom hall|latter[- ]day|mormon|christadelphian|christian science|church of christ,? scientist|new apostolic|unitarian|spiritualis|plymouth brethren|gospel hall trust|exclusive brethren|universal medicine|unification|iglesia ni cristo|true jesus|shincheonji|church of god world mission|world mission society|church in sydney\b|local church|oneness|united pentecostal|swedenborg|theosoph|christian israelite|bah[aá]'?i|mosque|temple of|gurdwara|synagogue|masonic",re.I)
BADDEN={'jehovahs_witness','mormon','latter-day_saints','latter_day_saints','christadelphian','christian_science','new_apostolic','unitarian','unitarian_universalist','exclusive_brethren','spiritualist','iglesia_ni_cristo','la_luz_del_mundo','local_church'}
FAM=[('C','Catholic','#b23a3a'),('O','Orthodox and Eastern','#8a6d1f'),('E','Anglican','#7d3c98'),('U','Uniting','#2f6fb0'),('P','Presbyterian and Reformed','#0f7c86'),('B','Baptist','#d2691e'),('T','Pentecostal and Charismatic','#c2185b'),('L','Lutheran','#4a6fa5'),('H','Churches of Christ','#6b8e23'),('S','Salvation Army','#e53935'),('A','Seventh-day Adventist','#5d7a1f'),('R','Brethren and gospel halls','#8d6e63'),('G','Methodist, Congregational and other Protestant','#2e8b57'),('I','Independent and other','#455a64')]
FN={k:n for k,n,_ in FAM}
MAINLINE=set('COEUPBLHSAR')
DEN={'catholic':'C','roman_catholic':'C','maronite':'C','melkite':'C','chaldean_catholic':'C','ukrainian_greek_catholic':'C','syro-malabar':'C','orthodox':'O','greek_orthodox':'O','russian_orthodox':'O','serbian_orthodox':'O','coptic_orthodox':'O','coptic':'O','antiochian_orthodox':'O','romanian_orthodox':'O','macedonian_orthodox':'O','armenian_apostolic':'O','assyrian':'O','syriac_orthodox':'O','ethiopian_orthodox':'O','anglican':'E','uniting':'U','uniting_church':'U','united':'U','presbyterian':'P','reformed':'P','baptist':'B','pentecostal':'T','Hillsong':'T','hillsong':'T','c3':'T','assemblies_of_god':'T','lutheran':'L','church_of_christ':'H','churches_of_christ':'H','salvation_army':'S','seventh_day_adventist':'A','brethren':'R','methodist':'G','united_methodist':'G','congregational':'G','quaker':'G','evangelical':'I','protestant':'I','christian':'I','nondenominational':'I','wesleyan':'G','nazarene':'G'}
def family(n,den=''):
    s=n.lower()
    if re.search(r'orthodox|coptic|antiochian|armenian|assyrian church of the east|ancient church of the east|syriac|jacobite|mar thoma|ethiopian|eritrean tewahedo',s): return 'O'
    if re.search(r'catholic|maronite|melkite|chaldean|syro[- ]malabar|syro[- ]malankara|basilica',s): return 'C'
    if re.search(r'anglican|\bacpt\b|church of england',s): return 'E'
    if re.search(r'uniting|\buca\b',s): return 'U'
    if re.search(r'presbyterian|reformed|free church|\bpcea\b',s): return 'P'
    if 'baptist' in s: return 'B'
    if 'lutheran' in s: return 'L'
    if re.search(r'church(es)? of christ',s): return 'H'
    if re.search(r'salvation army|\bcorps\b',s): return 'S'
    if 'adventist' in s: return 'A'
    if re.search(r'gospel hall|gospel chapel|brethren|bible chapel',s): return 'R'
    if re.search(r'assembly of god|assemblies of god|pentecost|\bc3\b|hillsong|christian life centre|\bclc\b|australian christian churches|\bcrc\b|foursquare|vineyard|planetshakers|elim|full gospel|apostolic|revival|harvest|charismatic|influencers|hope ?unlimited|\bshire christian|citipointe|church on the rock|rhema',s): return 'T'
    if re.search(r'methodist|wesleyan|congregational|nazarene|christian and missionary alliance|\bcma\b|quaker|religious society of friends|evangelical free|free methodist',s): return 'G'
    if den in DEN: return DEN[den]
    return 'I'
LANGS=[('Chinese',r'chinese|mandarin|cantonese|formosan|taiwanese|\bhua\b|chung|ling liang|cecc|\bcecs?\b|hakka|teochew'),('Korean',r'korean|hanin|\bkpc\b'),('Arabic',r'arabic|\barab\b|lebanese|maronite|melkite|antiochian|egyptian'),('Coptic',r'coptic'),('Greek',r'greek|hellenic'),('Samoan',r'samoan|\bekalesia|\bekalesia faapotopotoga|\bcccs\b|\befkas\b'),('Tongan',r'tongan|\bsiasi\b|uesiliana'),('Fijian',r'fijian'),('Cook Islands',r'cook islands'),('Indonesian',r'indonesian|\bgereja\b|\bgki\b|\bgkin\b|\bifgf\b'),('Vietnamese',r'vietnamese|viet\b'),('Filipino',r'filipino|tagalog|philippine'),('Tamil',r'tamil'),('Malayalam',r'malayalam|mar thoma|syro[- ]malabar|kerala|\bipc\b|indian pentecostal'),('Telugu',r'telugu'),('Hindi',r'hindi'),('Nepali',r'nepal'),('Japanese',r'japanese'),('Spanish',r'spanish|hispan|latino|latin american|iglesia|hispano'),('Portuguese',r'portuguese|brazil|igreja'),('Persian',r'persian|farsi|iranian'),('Assyrian',r'assyrian|chaldean'),('Armenian',r'armenian'),('Serbian',r'serbian'),('Russian',r'russian'),('Ukrainian',r'ukrain'),('Romanian',r'romanian'),('Macedonian',r'macedonian'),('Croatian',r'croatian'),('Polish',r'polish'),('Italian',r'italian'),('German',r'german'),('Dutch',r'dutch'),('Hungarian',r'hungarian'),('Thai',r'\bthai\b'),('Burmese',r'burmese|myanmar|karen|\bchin\b'),('African',r'african|sudanese|nigerian|ghanaian|congolese|kenyan|eritrean|ethiopian'),('Aboriginal',r'aboriginal|indigenous|first nations')]
def langs(n): return [l for l,rx in LANGS if re.search(rx,n,re.I)]
def title(n):
    n=re.sub(r'\s+',' ',n).strip().strip('"\u201c\u201d').strip()
    if n.isupper() or n.islower():
        t=n.title(); t=re.sub(r"'S\b","'s",t)
        for a in ['Of','The','And','In','At','For','On']: t=re.sub(r'(?<=\s)'+a+r'\b',a.lower(),t)
        t=re.sub(r'\bC3\b','C3',t.replace('Uca ','UCA ').replace('Ccc','CCC'))
        n=t
    n=re.sub(r"\b(Incorporated|Inc\.?|Limited|Ltd\.?|LTD|INC|Pty|Co-?operative|Assn)\b\.?",'',n,flags=re.I)
    n=re.sub(r'^Uca\s*-?\s*','',n); n=re.sub(r'^UCA\s*-?\s*','',n)
    n=re.sub(r'\s+',' ',n).strip(' ,.-&')
    return n
def km(a,b,c,d): return math.hypot((a-c)*111.0,(b-d)*92.3)
GEN=re.compile(r"\b(the|church|churches|parish|of|and|in|inc|incorporated|ltd|limited|anglican|catholic|uniting|presbyterian|baptist|congregation|community|australia|nsw|sydney|st|saint|saints|christian|centre|center|fellowship|assembly|ministries|ministry|acpt|trustee|for|trust|uca|-)\b",re.I)
def core(n): return re.sub(r'\s+',' ',GEN.sub(' ',re.sub(r"[^\w ]",' ',n.lower()))).strip()
# OSM churches
osm=[];drop=collections.Counter()
for typ,i,la,lo,t in o['pow']+[x for x in o['bchurch']]:
    nm=t.get('name') or t.get('name:en') or ''
    den=t.get('denomination','')
    if den in BADDEN or BAD.search(nm): drop['osm non-mainstream']+=1; continue
    if not nm: drop['osm unnamed']+=1; continue
    if re.search(r'\bhall\b$|school|college|chapel of rest|funeral|crematorium|cemetery|hospital|op shop|parish (centre|office)|presbytery|rectory|manse|kindergarten|preschool|retirement|aged care|nursing',nm,re.I) and not re.search(r'gospel hall|church',nm,re.I): drop['osm hall/school/chapel']+=1; continue
    if la is None: drop['osm relation without point']+=1; continue
    osm.append(dict(src='osm',id=f'{typ}{i}',n=nm,den=den,la=la,lo=lo,w=t.get('website') or t.get('contact:website') or '',addr=(t.get('addr:housenumber','')+' '+t.get('addr:street','')).strip(),sub=(t.get('addr:suburb') or t.get('addr:city') or ''),pc=t.get('addr:postcode',''),bld=typ=='w' or typ=='r',fam=family(nm,den),acnc=[]))
# drop duplicate OSM points (same name within 120 m: node inside building)
osm.sort(key=lambda x:(not x['bld']))
keep=[]
for x in osm:
    if any(km(x['la'],x['lo'],y['la'],y['lo'])<0.12 and (fuzz.token_set_ratio(x['n'],y['n'])>=85 or core(x['n'])==core(y['n'])) for y in keep): drop['osm duplicate']+=1; continue
    keep.append(x)
osm=keep
OA=np.array([[x['la'],x['lo']] for x in osm])
print('osm churches',len(osm),drop)
# register congregations
K=[k for k in K if not BAD.search(k['name']+' '+k['alt']) and not re.search(r"\b(in|of) (nsw|new south wales|australia)\s*$",k['name'],re.I)]
AC=collections.Counter(re.sub(r'\W','',k['a'].lower())+k['town'] for k in K if k['a'])
SN=sorted(SAL,key=len,reverse=True)
def name_sub(n):
    u=' '+re.sub(r"[^A-Z ]",' ',n.upper())+' '
    for s_ in SN:
        if len(s_)>3 and ' '+s_+' ' in u: return s_
    return None
for k in K:
    k['fam']=family(k['name']+' '+k['alt'])
    ns=name_sub(k['name'])
    if k['a'] and AC[re.sub(r'\W','',k['a'].lower())+k['town']]>=3:
        k['office']=True; k['g']=None
    if (k['office'] or k['acpt']) and ns: k['town']=ns
    k['pt']=(k['g']['la'],k['g']['lo']) if k['g'] else None
    k['subc']=SAL.get(k['town'])
def cands(la,lo,r):
    d=np.hypot((OA[:,0]-la)*111.0,(OA[:,1]-lo)*92.3); ix=np.where(d<=r)[0]; return [(osm[i],d[i]) for i in ix]
stats=collections.Counter();regonly=[]
for k in K:
    best=None;nm=k['name']+' '+k['alt']
    def sc(x,d):
        s=max(fuzz.token_set_ratio(core(nm),core(x['n'])) if core(x['n']) and core(nm) else 0, 0)
        famok= x['fam']==k['fam'] or 'I' in (x['fam'],k['fam'])
        return s,famok
    if k['pt']:
        for x,d in cands(*k['pt'],0.4):
            s,famok=sc(x,d)
            ok=(d<=0.08 and famok) or (s>=75 and famok) or (d<=0.15 and famok and x['fam']==k['fam'] and k['fam']!='I')
            if ok and (best is None or d<best[1]): best=(x,d,'addr',s)
    if not best and k['subc']:
        for x,d in cands(*k['subc'],2.5):
            s,famok=sc(x,d)
            if famok and (s>=85 or (k['acpt'] and x['fam']=='E' and d<=1.6)):
                if best is None or (s,-d)>(best[2] if False else (0,-best[1])): best=(x,d,'suburb')
    if best and best[2]=='addr' and best[3]<50 and not (k['fam']==best[0]['fam'] and k['fam']!='I') and core(nm):
        # a different congregation meeting in the same building (common for migrant churches)
        k['share']=best[0]; regonly.append(k); stats['shares a building']+=1
    elif best:
        best[0]['acnc'].append(k); stats['matched '+best[2]]+=1
    else: regonly.append(k); stats['register only']+=1
print(stats)
# register-only: merge duplicates (same family, same suburb, similar name or ACPT duplicate of a named parish)
ro=[];
for k in sorted(regonly,key=lambda k:k['acpt']):
    dup=None
    for y in ro:
        if y['town']==k['town'] and y['fam']==k['fam'] and not k.get('share') and not y.get('share') and (fuzz.token_set_ratio(core(k['name']),core(y['name']))>=85 or (k['acpt'] and k['fam']=='E')): dup=y;break
    if dup: dup.setdefault('dups',[]).append(k); stats['register duplicate merged']+=1
    else: ro.append(k)
# ACPT records already represented by an OSM Anglican church in the suburb via another register record: drop
cong=[]
def rec(c): return c
for x in osm:
    regs=x['acnc']
    nm=x['n']
    ab=[r['abn'] for r in regs]
    web=x['w'] or next((r['web'] for r in regs if r['web']),'')
    fam=x['fam'] if x['fam']!='I' or not regs else next((r['fam'] for r in regs if r['fam']!='I'),'I')
    cong.append(dict(n=title(nm),g=fam,la=round(x['la'],6),lo=round(x['lo'],6),p='building',a=(x['addr']+(', '+x['sub'] if x['sub'] else '')).strip(', '),z=x['pc'],w=web,ti='d' if regs else 's',reg=[dict(abn=r['abn'],n=title(r['name']),size=r['size'],est=r['est']) for r in regs],src_osm=x['id'],L=langs(nm+' '+' '.join(r['name']+' '+r['alt'] for r in regs))))
for k in ro:
    g=k['g'];safe=False
    unit=bool(re.search(r"^\s*(u|unit|apt|flat|suite|shop|level|l)\b|\d+\s*/\s*\d+",k['a'],re.I))
    if g and (g.get('mb') not in ('Residential','Primary Production','') or re.search(r'church|chapel|parish|cathedral|hall|centre',g.get('bn',''),re.I)): safe=True
    # mainline denominations register the church site itself; a unit number suggests a flat or office suite
    if g and k['fam'] in MAINLINE and not unit: safe=True
    if g and g.get('mb')=='Residential' and unit: safe=False
    if k.get('share'):
        x=k['share'];la,lo,p=x['la'],x['lo'],'building';a=((x['addr']+', ' if x['addr'] else '')+'at '+title(x['n'])).strip()
    elif g and safe: la,lo,p,a=g['la'],g['lo'],'address',k['a']+', '+k['town'].title()
    elif k['subc']: la,lo=k['subc'];p='area';a=k['town'].title()+(' '+k['pc'] if not k['acpt'] else '')
    else: la=lo=None;p='none';a=''
    nm=k['name']
    if k['acpt']: nm='Anglican Parish of '+re.sub(r'\s+',' ',k['town'].title())
    regs=[k]+k.get('dups',[])
    cong.append(dict(n=title(nm),g=k['fam'],la=round(la,6) if la else None,lo=round(lo,6) if lo else None,p=p,a=a,z=k['pc'] if not k['acpt'] else '',w=k['web'],ti='d',reg=[dict(abn=r['abn'],n=title(r['name']),size=r['size'],est=r['est']) for r in regs],src_osm='',L=langs(k['name']+' '+k['alt'])))
print(stats)
print('total',len(cong),collections.Counter(c['p'] for c in cong),collections.Counter(c['ti'] for c in cong))
print(collections.Counter(FN[c['g']] for c in cong).most_common())
json.dump(dict(cong=cong,fam=FAM,drop=dict(drop),stats=dict(stats)),open(W+'churches.json','w'))
