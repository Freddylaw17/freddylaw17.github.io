# Lagos churches: Archdiocese of Lagos parish list + OpenStreetMap + Overture Maps Places (Meta/Microsoft open places), mainstream only, inside Lagos State.
import json,pickle,re,collections,math,duckdb
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
from shapely.ops import unary_union
W='/tmp/lag/work/';R='/tmp/lag/raw/'
o=pickle.load(open(W+'osm.pkl','rb'));P=json.load(open(W+'parishes.json'))
A=json.load(open(W+'areas.json'))['features'];polys=[shape(f['geometry']) for f in A];tree=STRtree(polys)
LA=unary_union(polys).buffer(0.0005)
def inLA(la,lo): return la is not None and LA.contains(Point(lo,la))
def dist(a,b,c,d): return math.hypot((a-c)*110600,(b-d)*110300)
STOP={'church','parish','st','saint','of','the','our','s','and','chapel','lagos','cathedral','catholic','chaplaincy','int','intl','international','nigeria','ministry','ministries','assembly','inc','ltd','mission','global','worldwide','centre','center','christian','saints','ss','sts','sainte','roman','rcm'}
def toks(n): return set((w[:-1] if len(w)>4 and w.endswith('s') and not w.endswith('ss') else w) for w in re.findall(r'[a-z]+',(n or '').lower().replace('’','').replace("'",'')) if w not in STOP and len(w)>1)
# ---------- exclusions (non-Christian, non-mainstream, not a congregation)
BAD=re.compile(r"jehovah|kingdom hall|latter.day|mormon|new apostolic|grail|brotherhood of (the )?cross|olumba|eckankar|god.?s kingdom society|christian science|unification|rosicrucian|amorc|pronaos|mosque|masjid|jamat|jama.?a|islam|muslim|ansar|nasfat|quran|hindu|krishna|buddh|baha|sabbath(?!.*adventist)|oneness|guru|orisa|ifa\b|ogboni|shrine|seminar(y|ies)|bible (college|school|institute)|theolog|fellowship\b|\bmfmcf\b|\bnifes\b|\bfcs\b|\bscm\b|bookshop|book shop|bookstore|school|college|academy|university(?! chapel)|nursery|foundation\b|\bngo\b|radio|\btv\b|television|studio|media|hotel|street|\broad\b|\bbus.?stop|junction|estate office|online|office\b|secretariat|headquarter office|youth (centre|center)|camp ground|campground|prayer (camp|mountain)|retreat|orphanage|hospital|clinic|pharmac|printing|choir|band\b|music|consult|travel|event|hall rental|cemetery|seminary|mission house|vicarage|parsonage|presbytery|convent|monastery|novitiate|renewal movement|legion of mary|\bcyon\b|young catholic|catholic (community|professionals|women|men|youth)|knights of|sodality|\bguild\b|society of|association|\bunion\b(?! church)|domus|movement\b(?! church)|pilgrim|\btours?\b|^church$|teens|youths? (adults )?church|children.?s church|ministers.? conference|council of",re.I)
CHR=re.compile(r"church|chapel|cathedral|parish|basilica|assembl|tabernacle|sanctuary|ministr|\brccg\b|redeemed|\bcac\b|c\.a\.c|\bccc\b|celestial|cherubim|seraphim|\bc ?& ?s\b|aladura|baptist|methodist|anglican|catholic|presbyterian|lutheran|adventist|\bsda\b|pentecost|apostolic|gospel|evangel|deeper life|\bdlbc\b|winners|living faith|mountain of fire|\bmfm\b|foursquare|four square|christ|jesus|\bgod\b|holy ghost|holy spirit|zion|bethel|calvary|revival|deliverance|salvation|redemption|glory|grace|faith|\bag\b|\bwccrm\b|\becwa\b|cathedral",re.I)
# ---------- families and networks
FAM=[['C','Catholic','#b23a3a'],['E','Anglican (Church of Nigeria)','#7d3c98'],['G','Methodist','#2e8b57'],['B','Baptist','#d2691e'],['P','Presbyterian, Reformed and Lutheran','#0f7c86'],['V','Evangelical and other Protestant','#1f63c6'],['T','Pentecostal and Charismatic','#c2185b'],['A','Aladura and other African-instituted','#8a6d1f'],['S','Seventh-day Adventist','#5d6d7e'],['O','Orthodox','#6d4c41'],['I','Independent or not identified','#9aa0aa']]
NET=[ # (regex, family, network name)
 (r"rccg|redeem(ed)? christ(ian|ain) church|redeemed christian|r\.c\.c\.g","T","Redeemed Christian Church of God"),
 (r"\btrem\b|redeemed evangelical mission","T","The Redeemed Evangelical Mission (TREM)"),
 (r"kingsword","T","KingsWord International Church"),(r"\bcamc\b|christ apostolic mission","A","Christ Apostolic Mission Church"),
 (r"white garment","A","Aladura (white-garment church, body not identified)"),
 (r"deeper (christian )?life|\bdlbc\b|\bdclm\b","T","Deeper Christian Life Ministry"),
 (r"living faith|winners?.? ?(chapel|church)","T","Living Faith Church Worldwide (Winners)"),
 (r"mountain of fire|\bmfm\b","T","Mountain of Fire and Miracles Ministries"),
 (r"assembl(y|ies) of god|^ag\b|\ba\.g\.\b","T","Assemblies of God Nigeria"),
 (r"four ?square|\b4 ?sq(uare)?\b","T","Foursquare Gospel Church"),
 (r"christ embassy|love ?world|believers.? ?love ?world","T","Christ Embassy (Believers' LoveWorld)"),
 (r"lord.?s chosen","T","Lord's Chosen Charismatic Revival Movement"),
 (r"gospel faith mission|gofamint","T","Gospel Faith Mission International"),
 (r"\bthe apostolic church\b|^apostolic church|\btac\b|lawna","T","The Apostolic Church Nigeria"),
 (r"church of god mission","T","Church of God Mission International"),
 (r"daystar","T","Daystar Christian Centre"),(r"house on the rock","T","House on the Rock"),(r"dunamis","T","Dunamis International Gospel Centre"),
 (r"salvation ministries","T","Salvation Ministries"),(r"elevation church","T","The Elevation Church"),(r"trinity house","T","Trinity House"),
 (r"fountain of life","T","Fountain of Life Church"),(r"harvesters","T","Harvesters International Christian Centre"),(r"household of god","T","Household of God Church"),
 (r"celebration church","T","Celebration Church International"),(r"covenant christian cent","T","Covenant Christian Centre"),(r"latter rain","T","Latter Rain Assembly"),
 (r"this present house","T","This Present House"),(r"synagogue,? church of all nations?|\bscoan\b","T","Synagogue Church of All Nations"),(r"kingsway","T","Kingsway International"),
 (r"christ life church","T","Christ Life Church"),(r"sword of the spirit","T","Sword of the Spirit Ministries"),(r"\bwccrm\b|wordbase","T","Wordbase / WCCRM"),
 (r"word of life bible church","T","Word of Life Bible Church"),(r"grace of god mission","T","Grace of God Mission"),(r"christian pentecostal mission|\bcpm\b","T","Christian Pentecostal Mission"),
 (r"full gospel","T","Full Gospel churches"),(r"church of god in christ","T","Church of God in Christ"),(r"\bchurch of god\b(?! mission)","T","Church of God"),
 (r"potter.?s house","T","The Potter's House"),(r"\bkicc\b","T","Kingsway International Christian Centre"),(r"\bhillsong\b","T","Hillsong"),(r"\bpentecost","T","Pentecostal (network not identified)"),
 (r"celestial|\bccc|c\.c\.c|\bc c c\b","A","Celestial Church of Christ"),
 (r"cherubim|seraphim|\bc ?& ?s\b|\bc&s\b","A","Cherubim and Seraphim"),
 (r"church of the lord|aladura","A","Church of the Lord (Aladura)"),
 (r"christ apostolic|\bc\.?a\.?c(\b|_)","A","Christ Apostolic Church"),
 (r"african church","A","The African Church"),(r"united african methodist","G","United African Methodist Church"),
 (r"adventist|\bsda\b","S","Seventh-day Adventist Church"),
 (r"orthodox","O","Orthodox"),
 (r"catholic|\brcm\b|basilica|our lady|holy cross cathedral","C","Catholic Church"),
 (r"anglican|cathedral church of (christ|st)|\bcms\b|church of nigeria|vining","E","Church of Nigeria (Anglican Communion)"),
 (r"methodist|wesley","G","Methodist Church Nigeria"),(r"brethren","V","Christian Brethren"),(r"military church prot|protestant chaplaincy","V","Armed forces Protestant chaplaincy"),
 (r"baptist","B","Nigerian Baptist Convention"),
 (r"presbyterian","P","Presbyterian Church of Nigeria"),(r"lutheran","P","Lutheran"),(r"reformed","P","Reformed"),
 (r"\becwa\b|evangelical church (winning all|of west africa)","V","ECWA (Evangelical Church Winning All)"),
 (r"salvation army","V","The Salvation Army"),(r"qua iboe|evangelical church of christ","V","Evangelical churches"),
 (r"\bchurch(es)? of christ\b","V","Churches of Christ"),(r"evangel","V","Evangelical (network not identified)"),
]
NET.insert(0,(r"\blccn\b|lutheran church of christ","P","Lutheran Church of Christ in Nigeria"))
NETC=[(re.compile(a,re.I),b,c) for a,b,c in NET]
DEN={'pentecostal':'T','catholic':'C','roman_catholic':'C','methodist':'G','anglican':'E','baptist':'B','apostolic':'A','evangelical':'V','orthodox':'O','presbyterian':'P','adventist':'S','church_of_god':'T','churches_of_god':'T','protestant':'V'}
def classify(n,den='',ovcat=''):
    for rx,f,net in NETC:
        if rx.search(n):
            # "Christ Apostolic" before "Apostolic Church"; Baptist/Methodist names win over generic words
            return f,net
    if den in DEN: return DEN[den],''
    if re.search(r"ministr|international|\bint.?l\b|\binc\b|chapel|tabernacle|sanctuary|revival|deliverance|miracle|outreach|evangelistic|\bfire\b|power|praise|worship (centre|center)|christian (centre|center)|bible church|word (church|assembly)|\bglory\b|\bgrace\b|victory|kingdom|covenant|harvest|restoration|prophetic|apostolic|faith (church|assembly|centre|center)|assembly|gospel|embassy|\bmission\b|bible|\bjesus\b|\bchrist\b|life church|family church|city church|\bhouse of\b|\bcity of\b|end.?time|holy ghost|holy spirit|anointing|rhema|dominion|liberation|breakthrough|overcomers?|throne|altar|light house|lighthouse",n,re.I):
        return 'T','Independent Pentecostal or charismatic church (judged from its name)'
    oc={'pentecostal_place_of_worship':'T','roman_catholic_place_of_worship':'C','baptist_place_of_worship':'B','anglican_or_episcopal_place_of_worship':'E'}.get(ovcat)
    if oc: return oc,''
    return 'I',''
# order matters: Christ Apostolic must be tested before The Apostolic Church
NETC.sort(key=lambda x:0 if 'christ apostolic' in x[0].pattern else 1)
cands=[]
def add(src,i,n,la,lo,den='',w='',a='',cat='',conf=1.0):
    n=re.sub(r'\s+',' ',(n or '')).strip()
    if not n or len(n)<4 or BAD.search(n) or not inLA(la,lo): return
    if not CHR.search(n) and not (src=='s' and den): return
    if re.search(r'[^\x00-\u024f’‘“”–—]',n): return
    if re.search(r'\b(region|zone|area|province|district|arena|convocation|live)$',n,re.I) and not re.search(r'church|chapel|cathedral|parish|assembly',n,re.I): return
    if re.search(r'healing stream|crusade|conference|summit|convention ground|camp\b',n,re.I): return
    if re.match(r'^[\d\W]+$',n) or re.search(r'^\d+ ',n): return
    cands.append(dict(src=src,id=i,n=n,la=la,lo=lo,den=den,w=w,a=a,cat=cat,conf=conf))
for typ,i,la,lo,t in o['pow']+o['bchurch']:
    add('s',typ[0]+str(i),t.get('name:en') or t.get('name'),la,lo,(t.get('denomination') or '').lower(),t.get('website') or t.get('contact:website') or '',' '.join(x for x in [t.get('addr:housenumber',''),t.get('addr:street','')] if x))
ov=duckdb.connect().execute("select id,name,cat,basic_category,confidence,websites,addresses,lat,lon from '"+R+"ov_lagos.parquet' where basic_category in ('christian_place_of_worship','religious_organization','place_of_worship') or cat ilike '%christian%' or cat ilike '%church%'").fetchall()
for i,n,cat,bc,conf,web,adr,la,lo in ov:
    if conf is None or conf<0.5: continue
    if cat and re.search('muslim|jehovah|mormon|latter|hindu|buddh|sikh|jewish',cat): continue
    a=(adr[0]['freeform'] if adr and adr[0] and adr[0].get('freeform') else '') or ''
    add('o','ov:'+i,n,la,lo,'',(web[0] if web else ''),a,'christian' if bc=='christian_place_of_worship' else bc,conf)
    if cands and cands[-1]['id']=='ov:'+i: cands[-1]['ovcat']=cat
print('candidates',collections.Counter(c['src'] for c in cands))
# ---------- de-duplicate: OSM first (building), then Overture by confidence; same congregation = within 120 m and sharing a name word, or same normalised name within 400 m
def norm(n): return ' '.join(sorted(toks(n)))
cands.sort(key=lambda c:(0 if c['src']=='s' else 1,-c['conf']))
from scipy.spatial import cKDTree
import numpy as np
kept=[];pts=[]
for c in cands:
    dup=None
    for d in kept:
        dd=dist(c['la'],c['lo'],d['la'],d['lo'])
        if dd>400: continue
        tc,td=toks(c['n']),toks(d['n'])
        if (dd<120 and (tc&td)) or (norm(c['n'])==norm(d['n']) and dd<400):
            dup=d;break
    if dup:
        for k in ('w','a'):
            if not dup[k] and c[k]: dup[k]=c[k]
        dup.setdefault('also',[]).append(c['id']);continue
    kept.append(c)
print('after dedupe',len(kept),collections.Counter(c['src'] for c in kept))
# ---------- Archdiocese of Lagos parishes: match to a Catholic candidate by name words near its locality, else place at locality
PL={}
for la,lo,t in o['place']:
    for k in ('name','name:en','alt_name'):
        v=t.get(k)
        if v and inLA(la,lo): PL.setdefault(v.lower().strip(),(la,lo))
for f,g in zip(A,polys):
    c=g.representative_point()
    for nm in [f['properties']['ward']]+[x for x in re.split(r'[/,;]',f['properties']['alt'] or '') if x.strip()]:
        PL.setdefault(nm.lower().strip(),(c.y,c.x))
    PL.setdefault(f['properties']['lga'].lower(),(c.y,c.x)) if False else None
FIXL={'unilag':'akoka','yaba tech':'yaba','luth':'idi-araba','victoria island':'victoria island','falomo':'ikoyi','dodan barracks':'ikoyi','bonny cantonment':'victoria island','obalende':'obalende','clegg':'surulere','oyewole':'agege','gbaja':'surulere','itire':'itire','sanya':'surulere','ilasamaja':'ilasamaja','idumagbo':'lagos island','lafiaji':'lagos island','elegbata':'lagos island','airport road':'ikeja','festac':'festac town','gra':'ikeja','agidingbi':'ikeja','ikeja':'ikeja','lekki':'lekki','ajah':'ajah','epe':'epe','badagry':'badagry','ikorodu':'ikorodu','ojo':'ojo','ikotun':'ikotun','egbe':'egbe','isolo':'isolo','ejigbo':'ejigbo','surulere':'surulere','mushin':'mushin','yaba':'yaba','apapa':'apapa','ajegunle':'ajegunle','agege':'agege','ipaja':'ipaja','ikoyi':'ikoyi','maryland':'maryland','ogba':'ogba','ojodu':'ojodu','ketu':'ketu','magodo':'magodo','gbagada':'gbagada','shomolu':'shomolu','bariga':'bariga','oshodi':'oshodi','ilupeju':'ilupeju','ebute-metta':'ebute metta','ebute metta':'ebute metta','iwaya':'iwaya','akoka':'akoka','aguda':'aguda','lawanson':'lawanson','ijeshatedo':'ijeshatedo','doyin-orile':'orile','satellite town':'satellite town','amuwo odofin':'amuwo odofin','ijanikin':'ijanikin','iba':'iba','igando':'igando','idimu':'idimu','ikotun':'ikotun','ijede':'ijede','imota':'imota','agbede':'agbede','odogunyan':'odogunyan','magbon':'magbon','elepe':'elepe','egbin':'egbin','ishefun':'ishefun','igbo elerin':'igbo elerin','mile 12':'mile 12','bada ayobo':'ayobo','ayobo':'ayobo','abraham adesanya':'ajah','orioke':'ejigbo','ilamose':'ejigbo','paiko':'idimu','isheri olofin':'isheri','ilemba':'ilemba'}
import statistics
LOCP=collections.defaultdict(list)
for la,lo,adr in duckdb.connect().execute("select lat,lon,addresses from '"+R+"ov_lagos.parquet' where addresses is not null").fetchall():
    for a_ in adr or []:
        if a_ and a_.get('locality'): LOCP[a_['locality'].lower().strip()].append((la,lo))
for k,v in LOCP.items():
    if len(v)>=5 and k not in PL:
        m=(statistics.median(x[0] for x in v),statistics.median(x[1] for x in v))
        if inLA(*m): PL[k]=m
def loc_of(name,dean):
    parts=[x.strip() for x in name.split(',')[1:]]
    keys=[]
    for p in reversed(parts):
        q=re.sub(r'\(.*?\)','',p).strip().lower();keys+= [q]+re.findall(r'\(([^)]*)\)',p.lower())
    keys+=[dean.replace(' Deanery','').lower()]
    for k in keys:
        for kk in [k,FIXL.get(k,''),k.replace('-',' ')]+[x.strip() for x in re.split(r'[-/]',k) if len(x.strip())>3]:
            if kk and kk in PL: return kk,PL[kk]
    return None,None
used=set();out=[];miss=[]
cath=[c for c in kept if classify(c['n'],c['den'],c.get('ovcat',''))[0]=='C']
for p in P:
    nm=p['n'];base=nm.split(',')[0]
    loc,ll=loc_of(nm,p['dean'])
    best=None;kp=toks(base)
    for c in cath:
        if c['id'] in used: continue
        d=dist(ll[0],ll[1],c['la'],c['lo']) if ll else 0
        if ll and d>4000: continue
        kc=toks(c['n'])
        import difflib
        okf=kp and all(any(x==y or (len(x)>4 and difflib.SequenceMatcher(None,x,y).ratio()>=0.85) for y in kc) for x in kp)
        if okf:
            sc=(d if ll else 9e9)
            if loc and loc.split()[0] in c['n'].lower(): sc-=5000
            if not best or sc<best[0]: best=(sc,c)
    rec=dict(n=nm,g='C',net='Catholic Church (Archdiocese of Lagos)',ti='d',dean=p['dean'],slug=p['slug'],w='',a='')
    if best and (ll or best[0]<0):
        c=best[1];used.add(c['id']);rec.update(la=c['la'],lo=c['lo'],p='building' if c['src']=='s' else 'listed',ev=c['id'],w=c['w'],a=c['a'])
    elif ll:
        rec.update(la=ll[0],lo=ll[1],p='area',ev='',sub=loc)
    else:
        miss.append(rec);continue
    out.append(rec)
import statistics as _st
for rec in miss:
    v=[r for r in out if r['ti']=='d' and r['dean']==rec['dean'] and r['p']!='area']+[r for r in out if r['ti']=='d' and r['dean']==rec['dean']]
    rec.update(la=_st.median(r['la'] for r in v),lo=_st.median(r['lo'] for r in v),p='deanery',ev='',sub=rec['dean']);out.append(rec)
miss=[r['n'] for r in miss]
print('parishes placed',len(out),collections.Counter(r['p'] for r in out),'missing',len(miss),miss[:40])
for c in kept:
    if c['id'] in used: continue
    g,net=classify(c['n'],c['den'],c.get('ovcat',''))
    if g=='C' and not re.search(r'catholic|parish|basilica|cathedral|chaplaincy',c['n'],re.I): pass
    out.append(dict(n=c['n'],g=g,net=net,ti=c['src'],la=c['la'],lo=c['lo'],p='building' if c['src']=='s' else 'listed',ev=c['id'],w=c['w'],a=c['a'],conf=round(c['conf'],2)))
print('total',len(out),collections.Counter(r['g'] for r in out),collections.Counter(r['ti'] for r in out))
nets=collections.Counter(r['net'] for r in out);print(nets.most_common(40))
json.dump(out,open(W+'churches.json','w'),indent=0,ensure_ascii=False)
json.dump(miss,open(W+'parish_missing.json','w'))
