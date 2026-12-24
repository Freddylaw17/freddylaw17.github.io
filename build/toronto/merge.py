# Merge CRA-registered congregations with OpenStreetMap churches (City of Toronto); family; placement; privacy.
import json,pickle,re,math,collections,numpy as np,geopandas as gpd
from shapely.geometry import Point,shape
from shapely.strtree import STRtree
from rapidfuzz import fuzz
W='/tmp/tor/work/'
o=pickle.load(open(W+'osm.pkl','rb'));K=json.load(open(W+'cra.json'))
CITY=gpd.read_file('/tmp/tor/raw/former.geojson').dissolve().geometry.iloc[0]
def incity(la,lo): return la is not None and CITY.contains(Point(lo,la))
NB=json.load(open(W+'areas.json'))['features'];NBP=[shape(f['geometry']) for f in NB];NBT=STRtree(NBP)
def nbhd(la,lo):
    p=Point(lo,la)
    for i in NBT.query(p):
        if NBP[i].contains(p): return NB[i]['properties']
BAD=re.compile(r"jehovah|kingdom hall|latter[- ]day|mormon|christadelphian|christian science|church of christ,?\s+scientist|uni+tarian|universal church|\buckg\b|sungrak|church of god international|olivet new church|israelite|unity church of (truth|agape)|gnostic|samael|church of god \(7th day\)|church of god \(seventh day\)|apostolic church of jesus christ|church at toronto\b|first church of christ|new apostolic|unitarian|spiritualis|exclusive brethren|plymouth brethren christian church|unification|family federation|iglesia ni cristo|la luz del mundo|true jesus|shincheonji|church of god world mission|world mission society|church in toronto\b|living stream|local church|oneness|united pentecostal|jesus name|jesus only|swedenborg|church of the new jerusalem|theosoph|bah[aá]'?i|mosque|masjid|islam|gurdwara|sikh|hindu|mandir|jain|zoroastr|buddh|synagogue|jewish|torah|masonic|scientolog|eckankar|wicca|krishna|vedanta|sufi|ahmadiyya|dawoodi|ismaili|druze|baha",re.I)
NONCONG=re.compile(r"foundation|\bfund\b|endowment|bequest|cemetery|\bcamp\b|camps\b|school|academy|college|seminary|universit|institute|bible society|\bsociety\b|association|\bcouncil\b|convention|conference(?! church)|synod|presbytery of|diocese(?!.*(parish|church))|archdiocese|charitable|benevolent|housing|senior|home for|hospital|library|radio|television|\btv\b|media|publish|press\b|book|youth for christ|inter-?varsity|navigators|gideons|campus crusade|power to change|prison|chaplain|scholarship|relief|aid\b|orphan|outreach centre|food bank|shelter|counsel|retreat|sisters of|brothers of|congregation of (the )?(sisters|brothers|holy cross|christian brothers)|order of|jesuit|oblate|franciscan|dominican|redemptorist|basilian|missionary society|mission society|missions? (canada|international|inc)|ministries international$|evangelistic association|\bauxiliary|women'?s|\bcwl\b|knights of|holy name society|\bguild\b|alumni|teaching|education|trust\b",re.I)
KEEPWORD=re.compile(r"church|parish|cathedral|chapel|congregation|fellowship|assembly|tabernacle|temple|worship|sanctuary|basilica|mission|gospel|corps|citadel|kirk|iglesia|igreja|eglise|église|chiesa|kosciol|parafia|parafia|tserkva|parish|ministr|community|centre|center|house of|christian|evangelical|pentecostal|baptist|apostolic|bethel|bethany|zion|calvary|grace|hope|life|faith|redeem|victory|praise|glory|light|harvest|revival|covenant",re.I)
FAM=[('C','Catholic','#b23a3a'),('O','Orthodox and Eastern','#8a6d1f'),('E','Anglican','#7d3c98'),('U','United Church','#2f6fb0'),('P','Presbyterian and Reformed','#0f7c86'),('B','Baptist','#d2691e'),('T','Pentecostal and Charismatic','#c2185b'),('L','Lutheran','#4a6fa5'),('M','Mennonite and Brethren','#6b8e23'),('S','Salvation Army','#e53935'),('A','Seventh-day Adventist','#5d7a1f'),('G','Methodist, Alliance and other Protestant','#2e8b57'),('I','Independent and other','#455a64')]
FN={k:n for k,n,_ in FAM};MAINLINE=set('COEUPBLMSA')
SUBF={'0001':'A','0002':'E','0003':'T','0004':'B','0005':'C','0009':'M','0010':'O','0011':'T','0012':'P','0014':'S','0015':'U'}
DEN={'catholic':'C','roman_catholic':'C','ukrainian_greek_catholic':'C','maronite':'C','melkite':'C','chaldean_catholic':'C','orthodox':'O','greek_orthodox':'O','russian_orthodox':'O','serbian_orthodox':'O','coptic_orthodox':'O','romanian_orthodox':'O','macedonian_orthodox':'O','ukrainian_orthodox':'O','armenian_apostolic':'O','ethiopian_orthodox':'O','eritrean_orthodox':'O','anglican':'E','united':'U','united_church_of_canada':'U','presbyterian':'P','reformed':'P','christian_reformed':'P','baptist':'B','pentecostal':'T','lutheran':'L','mennonite':'M','brethren':'M','salvation_army':'S','seventh_day_adventist':'A','methodist':'G','free_methodist':'G','alliance':'G','nazarene':'G','wesleyan':'G'}
def family(n,sub='',den=''):
    s=n.lower()
    if re.search(r'orthodox|coptic|antiochian|armenian|assyrian church of the east|syriac|mar thoma|tewahedo|ethiopian|eritrean',s): return 'O'
    if re.search(r'catholic|maronite|melkite|chaldean|syro[- ]malabar|syro[- ]malankara|basilica|\bparish\b.*\b(our lady|st|saint|holy|blessed)',s) and not re.search('anglican|old catholic|liberal catholic|apostolic catholic',s): return 'C'
    if re.search(r'anglican|church of england',s): return 'E'
    if re.search(r'united church',s): return 'U'
    if re.search(r'presbyterian|reformed|free church',s): return 'P'
    if 'baptist' in s: return 'B'
    if 'lutheran' in s: return 'L'
    if re.search(r'mennonite|brethren|anabaptist|hutterite',s): return 'M'
    if re.search(r'salvation army|\bcorps\b|citadel',s): return 'S'
    if 'adventist' in s: return 'A'
    if sub in SUBF: return SUBF[sub]
    if re.search(r'pentecost|apostolic|full gospel|assembl(y|ies) of god|foursquare|vineyard|elim|charismatic|revival|redeemed christian church of god|\brccg\b|deeper life|winners|church of god in christ|church of god of prophecy|new testament church of god|\bpaoc\b|deliverance|miracle|holy ghost|holy spirit|anointed',s): return 'T'
    if re.search(r'methodist|wesleyan|nazarene|christian and missionary alliance|\balliance church\b|free methodist|evangelical missionary|congregational|quaker|friends meeting|church of christ',s): return 'G'
    if den in DEN: return DEN[den]
    return 'I'
LANGS=[('Chinese',r'chinese|mandarin|cantonese|taiwanese|\bhua\b|toronto chinese|\bcbc\b|ling liang|cecc|hakka|teochew|chinese'),('Korean',r'korean|\bhan ?in\b|young ?nak|\bsarang\b|onnuri|saehan|sae soon|\bkpc\b'),('Filipino',r'filipino|tagalog|philippine|pinoy'),('Tamil',r'tamil'),('Malayalam',r'malayalam|mar thoma|syro[- ]malabar|kerala|indian pentecostal|\bipc\b|knanaya'),('Telugu',r'telugu'),('Punjabi',r'punjabi'),('Hindi or Urdu',r'hindi|urdu|pakistani'),('Spanish',r'spanish|hispan|latino|latin american|iglesia|hispano'),('Portuguese',r'portuguese|brazil|igreja'),('Italian',r'italian|chiesa'),('Polish',r'polish|kosciol|parafia'),('Ukrainian',r'ukrain'),('Russian',r'russian'),('Hungarian',r'hungarian'),('Greek',r'greek|hellenic'),('Serbian',r'serbian'),('Romanian',r'romanian'),('Macedonian',r'macedonian'),('Croatian',r'croatian'),('Slovak',r'slovak'),('Czech',r'czech'),('German',r'german|deutsch'),('Dutch',r'dutch'),('Estonian or Latvian',r'estonian|latvian|lithuanian'),('Armenian',r'armenian'),('Arabic',r'arabic|\barab\b|lebanese|maronite|melkite|antiochian|egyptian|syrian'),('Coptic',r'coptic'),('Persian',r'persian|farsi|iranian'),('Eritrean or Ethiopian',r'eritrean|ethiopian|tewahedo|amharic|tigrinya'),('African',r'african|nigerian|ghanaian|congolese|kenyan|cameroon|sudanese|somali|rccg|redeemed christian church of god|deeper life|winners chapel|christ apostolic|cherubim|celestial church|presbyterian church of ghana|church of pentecost'),('Caribbean',r'caribbean|jamaica|west indian|haitian|trinidad|guyan'),('French',r'\bfrench|francophone|\béglise\b|\beglise\b'),('Vietnamese',r'vietnam'),('Japanese',r'japanese'),('Indonesian',r'indonesian'),('Sri Lankan',r'sri lank|sinhal'),('Nepali',r'nepal'),('Karen or Burmese',r'karen|burmese|myanmar'),('Indigenous',r'indigenous|first nations|native|aboriginal')]
def langs(n): return [l for l,rx in LANGS if re.search(rx,n,re.I)]
def title(n):
    n=re.sub(r'\s+',' ',n).strip().strip('"\x27').strip()
    if n.isupper() or n.islower():
        t=n.title();t=re.sub(r"'S\b","'s",t)
        for a in ['Of','The','And','In','At','For','On','De','La','Du','Des','Di','Da']: t=re.sub(r'(?<=\s)'+a+r'\b',a.lower(),t)
        n=t
    n=re.sub(r"\b(Incorporated|Inc\.?|Limited|Ltd\.?)\b\.?",'',n,flags=re.I)
    n=re.sub(r'\s*\((toronto|ontario|canada)\)$','',n,flags=re.I)
    return re.sub(r'\s+',' ',n).strip(' ,.-&/')
def km(a,b,c,d): return math.hypot((a-c)*111.0,(b-d)*80.4)
GEN=re.compile(r"\b(the|church|churches|parish|of|and|in|inc|incorporated|ltd|limited|anglican|catholic|united|presbyterian|baptist|congregation|community|canada|ontario|toronto|st|saint|saints|christian|centre|center|fellowship|assembly|ministries|ministry|for|trust|corporation|episcopal|diocese|roman|-)\b",re.I)
def core(n): return re.sub(r'\s+',' ',GEN.sub(' ',re.sub(r"[^\w ]",' ',n.lower()))).strip()
# ---------- OSM
osm=[];drop=collections.Counter()
for typ,i,la,lo,t in o['pow']+o['bchurch']:
    nm=t.get('name') or t.get('name:en') or '';den=t.get('denomination','')
    if la is None or not incity(la,lo): continue
    if den in ('jehovahs_witness','mormon','latter_day_saints','christian_science','unitarian','new_apostolic','iglesia_ni_cristo','spiritualist') or BAD.search(nm): drop['osm non-mainstream']+=1;continue
    if not nm: drop['osm unnamed']+=1;continue
    if re.search(r'school|college|chapel of rest|funeral|cemetery|hospital|parish (hall|centre|office)|rectory|manse|retirement|nursing|residence|university|seminary',nm,re.I) and not re.search(r'church',nm,re.I): drop['osm hall/school/chapel']+=1;continue
    osm.append(dict(id=f'{typ}{i}',n=nm,den=den,la=la,lo=lo,w=t.get('website') or t.get('contact:website') or '',addr=(t.get('addr:housenumber','')+' '+t.get('addr:street','')).strip(),pc=t.get('addr:postcode',''),bld=typ in('w','r'),fam=family(nm,'',den),reg=[]))
osm.sort(key=lambda x:(not x['bld']));keep=[]
for x in osm:
    if any(km(x['la'],x['lo'],y['la'],y['lo'])<0.12 and (fuzz.token_set_ratio(x['n'],y['n'])>=85 or core(x['n'])==core(y['n'])) for y in keep): drop['osm duplicate']+=1;continue
    keep.append(x)
osm=keep;OA=np.array([[x['la'],x['lo']] for x in osm])
print('osm churches in city',len(osm),drop)
# OSM building types + residential landuse for the home-address test
B=o['bld'];BA=np.array([[b[0],b[1]] for b in B]);BT=[b[3] for b in B]
from scipy.spatial import cKDTree
SC=np.array([111000.,80400.]);bkt=cKDTree(BA*SC)
from shapely.geometry import Polygon
RP=[Polygon([(b,a) for a,b in r]) for r in o['resi'] if len(r)>3];RP=[p.buffer(0) for p in RP];RT=STRtree(RP)
def inresi(la,lo):
    p=Point(lo,la);return any(RP[i].contains(p) for i in RT.query(p))
HOUSE={'house','detached','semidetached_house','terrace','residential','apartments','bungalow'}
# OSM address fallback
OADDR={}
for hn,st,sub,pc,la,lo,am,bt,nm in o['addr']:
    import sys
    OADDR.setdefault((hn.split('-')[0].strip(),re.sub(r'\s+',' ',st.upper())),(la,lo))
# ---------- register
stats=collections.Counter();K2=[]
for k in K:
    nm=k['name']+' '+(k['legal'] if k['legal']!=k['name'] else '')
    if k['sub']=='0008' or BAD.search(nm): stats['register non-mainstream or not Christian']+=1;continue
    if NONCONG.search(k['name']) and not re.search(r'church|parish|cathedral|congregation',k['name'],re.I): stats['register not a congregation']+=1;continue
    if not KEEPWORD.search(nm): stats['register not a congregation (name)']+=1;continue
    if k['la'] is not None and not incity(k['la'],k['lo']): stats['register address outside city']+=1;continue
    k['fam']=family(nm,k['sub']);K2.append(k)
K=K2
def cands(la,lo,r):
    d=np.hypot((OA[:,0]-la)*111.0,(OA[:,1]-lo)*80.4);ix=np.where(d<=r)[0];return [(osm[i],d[i]) for i in ix]
regonly=[]
for k in K:
    best=None;nm=k['name']
    if k['la'] is not None:
        for x,d in cands(k['la'],k['lo'],0.35):
            s=fuzz.token_set_ratio(core(nm),core(x['n'])) if core(x['n']) and core(nm) else 0
            famok=x['fam']==k['fam'] or 'I' in (x['fam'],k['fam'])
            ok=(d<=0.08 and famok and (s>=40 or x['fam']==k['fam']!='I')) or (s>=75 and famok)
            if ok and (best is None or d<best[1]): best=(x,d,s)
    if not best:   # name match anywhere within 3 km (registered at an office or home)
        cc=cands(k['la'],k['lo'],3.0) if k['la'] is not None else []
        for x,d in cc:
            if core(nm) and len(core(nm))>3 and fuzz.token_set_ratio(core(nm),core(x['n']))>=92 and x['fam']==k['fam']:
                if best is None or d<best[1]: best=(x,d,100)
    if best and best[1]<=0.08 and best[2]<45 and k['fam']!=best[0]['fam'] and core(nm):
        k['share']=best[0];regonly.append(k);stats['shares a building']+=1
    elif best: best[0]['reg'].append(k);stats['matched to OSM church']+=1
    else: regonly.append(k);stats['register only']+=1
cong=[]
def regrec(r):
    rev=r['fin'][0] if r.get('fin') else None
    return dict(bn=r['bn'],n=title(r['legal']),acct=title(r['name']),rev=rev,yr=r['fin'][2] if r.get('fin') else r['yr'])
for x in osm:
    regs=x['reg'];web=x['w'] or next((r['web'] for r in regs if r['web']),'')
    fam=x['fam'] if x['fam']!='I' or not regs else next((r['fam'] for r in regs if r['fam']!='I'),'I')
    nm=x['n'] if not regs or len(x['n'])>4 else title(regs[0]['name'])
    cong.append(dict(n=title(nm),g=fam,la=round(x['la'],6),lo=round(x['lo'],6),p='building',a=x['addr'],z=x['pc'],w=web,ti='d' if regs else 's',reg=[regrec(r) for r in regs],src_osm=x['id'],L=langs(nm+' '+' '.join(r['name']+' '+r['legal'] for r in regs))))
for k in regonly:
    la,lo=k['la'],k['lo']
    if la is None:
        p0=None
        import importlib
        g=None
    if k.get('share'):
        x=k['share'];cong.append(dict(n=title(k['name']),g=k['fam'],la=round(x['la'],6),lo=round(x['lo'],6),p='building',a=((x['addr']+', ' if x['addr'] else '')+'at '+title(x['n'])),z=x['pc'],w=k['web'],ti='d',reg=[regrec(k)],src_osm='',L=langs(k['name']+' '+k['legal'])));continue
    if la is None:
        import importlib.util
        for a in (k['a1'],k['a2']):
            m=re.match(r'\s*(?:\w+\s*-\s*)?(\d+)\s+(.+?)\s*$',a.upper().replace('.',''))
            if m:
                st=m.group(2);st=re.sub(r'\bAVE\b','AVENUE',st);st=re.sub(r'\bRD\b','ROAD',st);st=re.sub(r'\bST\b','STREET',st);st=re.sub(r'\bDR\b','DRIVE',st);st=re.sub(r'\bBLVD\b','BOULEVARD',st);st=re.sub(r'\bW\b','WEST',st);st=re.sub(r'\bE\b','EAST',st)
                g=OADDR.get((m.group(1),st))
                if g and incity(*g): la,lo=g;stats['register geocoded on OSM addresses']+=1;break
    if la is None: stats['register not placed']+=1;cong.append(dict(n=title(k['name']),g=k['fam'],la=None,lo=None,p='none',a='',z='',w=k['web'],ti='d',reg=[regrec(k)],src_osm='',L=langs(k['name'])));continue
    d,i=bkt.query([la*SC[0],lo*SC[1]])
    btype=BT[i] if d<30 else ''
    home=(btype in HOUSE) or (inresi(la,lo) and btype in ('','yes','house','garage'))
    if k['fam'] in MAINLINE and not k['unit'] and not k['box']: home=home and btype in HOUSE and k['fam'] not in 'CEUPLS'
    if k['box']: home=True
    if home:
        nb=nbhd(la,lo);c=shape([f for f in NB if f['properties']['id']==nb['id']][0]['geometry']).representative_point() if nb else None
        stats['register placed at neighbourhood centre']+=1
        cong.append(dict(n=title(k['name']),g=k['fam'],la=round(c.y,6) if c else None,lo=round(c.x,6) if c else None,p='area' if c else 'none',a='',z='',w=k['web'],ti='d',reg=[regrec(k)],src_osm='',L=langs(k['name']+' '+k['legal']),hood=nb['n'] if nb else '',tla=la,tlo=lo))
    else:
        stats['register placed at address']+=1
        a=re.sub(r'\s+',' ',(k['a1']+' '+k['a2']).strip()).title()
        cong.append(dict(n=title(k['name']),g=k['fam'],la=round(la,6),lo=round(lo,6),p='address',a=a,z=k['pc'][:3]+' '+k['pc'][3:],w=k['web'],ti='d',reg=[regrec(k)],src_osm='',L=langs(k['name']+' '+k['legal'])))
# merge repeats: same family, near-identical name, within 500 m
cong.sort(key=lambda c:({'building':0,'address':1,'area':2,'none':3}[c['p']],c['ti']!='d'))
kept=[]
for c in cong:
    dup=None
    if c['la'] is not None:
        for y in kept:
            if y['la'] is not None and y['g']==c['g'] and km(c['la'],c['lo'],y['la'],y['lo'])<0.5 and fuzz.ratio(core(c['n']),core(y['n']))>=90: dup=y;break
    if dup:
        have={r['bn'] for r in dup['reg']};dup['reg']+= [r for r in c['reg'] if r['bn'] not in have]
        if dup['reg']: dup['ti']='d'
        dup['w']=dup['w'] or c['w'];stats['repeat merged']+=1
    else: kept.append(c)
cong=kept
print(stats)
print('total',len(cong),collections.Counter(c['p'] for c in cong),collections.Counter(c['ti'] for c in cong))
print(collections.Counter(FN[c['g']] for c in cong).most_common())
json.dump(dict(cong=cong,fam=FAM,drop=dict(drop),stats=dict(stats)),open(W+'churches.json','w'))
