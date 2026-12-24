# Merge Auckland church sources: OpenStreetMap places of worship, Overture Maps places, Catholic Diocese of Auckland
# parish list, Anglican Diocese of Auckland church map, Presbyterian parish list (names, for denomination), and the
# Charities Register (registered charities whose name is a congregation). Family, network, placement, privacy.
import json,re,math,collections,duckdb
from shapely.geometry import Point,shape
from shapely.strtree import STRtree
from shapely.ops import unary_union
from rapidfuzz import fuzz
W='/tmp/akl/work/';O='/tmp/akl/'
A=json.load(open(W+'areas.json'))['features'];AP=[shape(f['geometry']) for f in A];AT=STRtree(AP);CO=unary_union(AP)
def area(la,lo):
    p=Point(lo,la)
    for i in AT.query(p):
        if AP[i].contains(p): return A[i]['properties']
def inco(la,lo): return la is not None and CO.contains(Point(lo,la))
FAM=[('C','Catholic','#b23a3a'),('E','Anglican','#7d3c98'),('P','Presbyterian and co-operating','#0f7c86'),('G','Methodist and Wesleyan','#2e8b57'),('B','Baptist','#d2691e'),('T','Pentecostal and Charismatic','#c2185b'),('K','Congregational (Pacific)','#00897b'),('O','Orthodox and Eastern','#8a6d1f'),('L','Lutheran','#4a6fa5'),('M','Brethren','#6b8e23'),('S','Salvation Army','#e53935'),('A','Seventh-day Adventist','#5d7a1f'),('V','Other Protestant and evangelical','#2f6fb0'),('I','Independent and other','#455a64')]
FN={k:n for k,n,_ in FAM}
BAD=re.compile(r"jehovah|kingdom hall|latter[- ]day|\blds\b|mormon|christadelphian|christian science|church of christ,? scientist|unitarian|quaker|friends meeting|religious society of friends|universal church|\buckg\b|new apostolic|spiritualis|unification|iglesia ni cristo|shincheonji|world mission society|church of god world mission|living stream|the local church|^(the )?church in auckland$|聚会处|oneness|united pentecostal|jesus name|swedenborg|theosoph|bah[aá]'?i|mosque|masjid|islam|muslim|hindu|sikh|gurdwara|buddh|synagogue|jewish|hebrew congregation|scientolog|krishna|r[aā]tana|ringat[uū]|temple of|mandir|wat |tao|spirit of truth|eckankar|brahma|sathya|anthroposoph|liberal catholic|exclusive brethren|plymouth brethren christian church|gospel hall \(pbcc\)|family federation|au paia o aso|aso e gata ai|kau m[aā]'?oni|aho ki mui|church of god,? a worldwide|worldwide church of god|united church of god|restored church of god|philadelphia church of god|maharishi|vedic|al mustafa|charity centre|fashion|translators|young adults|adventure kids|brahma kumaris|true jesus church|society of the new church|神的教会|church of god in (auckland|papakura|manukau|the north shore)|education commission|mobili[sz]ation|medical missionary|family service|online church|digital church|young-adults",re.I)
DEN={'roman_catholic':'C','catholic':'C','greek_catholic':'C','anglican':'E','presbyterian':'P','methodist;presbyterian':'P','presbyterian;church_of_christ':'P','church_of_christ;methodist;presbyterian':'P','anglican;methodist':'E','methodist;anglican':'E','methodist':'G','baptist':'B','pentecostal':'T','apostolic':'T','assemblies_of_god':'T','congregational':'K','orthodox':'O','russian_orthodox':'O','greek_orthodox':'O','ethiopian_orthodox':'O','indian_orthodox':'O','serbian_orthodox':'O','coptic_orthodox':'O','romanian_orthodox':'O','lutheran':'L','brethren':'M','salvation_army':'S','seventh_day_adventist':'A','evangelical':'V','protestant':'V','reformed':'V','alliance':'V','church_of_christ':'V','nazarene':'V','evangelical_non-denominational':'I','nondenominational':'I'}
DENN={'roman_catholic':'Catholic Church','catholic':'Catholic Church','anglican':'Anglican Church in Aotearoa, New Zealand and Polynesia','presbyterian':'Presbyterian Church of Aotearoa New Zealand','methodist;presbyterian':'Co-operating parish (Methodist and Presbyterian)','anglican;methodist':'Co-operating parish (Anglican and Methodist)','methodist;anglican':'Co-operating parish (Anglican and Methodist)','methodist':'Methodist','baptist':'Baptist','assemblies_of_god':'Assemblies of God in New Zealand','apostolic':'Apostolic','seventh_day_adventist':'Seventh-day Adventist Church','salvation_army':'Salvation Army','lutheran':'Lutheran Church of New Zealand','reformed':'Reformed','brethren':'Brethren (assembly)','congregational':'Congregational','russian_orthodox':'Russian Orthodox Church','greek_orthodox':'Greek Orthodox Church','ethiopian_orthodox':'Ethiopian Orthodox Tewahedo Church','indian_orthodox':'Malankara Orthodox Syrian Church','serbian_orthodox':'Serbian Orthodox Church','alliance':'Christian and Missionary Alliance'}
NET=[(r'catholic|catholique',None,None),
 (r'\bc3\b','T','C3 Church Global'),(r'hillsong','T','Hillsong Church'),(r'destiny church','T','Destiny Church'),(r'vineyard','T','Vineyard Churches Aotearoa'),(r'\belim\b','T','Elim Church of New Zealand'),
 (r'assembl(y|ies) of god|\baog\b','T','Assemblies of God in New Zealand'),(r'acts church|apostolic church','T','Acts Churches (formerly Apostolic)'),(r'redeemed christian church of god|\brccg\b','T','Redeemed Christian Church of God'),
 (r'foursquare','T','Foursquare Gospel Church'),(r'equippers','T','Equippers Church'),(r'\bcity impact\b','T','City Impact Church'),(r'liberty church','T','Liberty Church'),(r'\bcoc\b|church of christ in the|christ apostolic','T','Christ Apostolic Church'),(r'deeper (christian )?life','T','Deeper Christian Life Ministry'),(r'church of god of prophecy','T','Church of God of Prophecy'),(r'\bupc\b','T',''),
 (r'full gospel','T','Full Gospel'),(r'yoido|sarang','T',''),(r'church of pentecost','T','Church of Pentecost'),(r'mountain of fire','T','Mountain of Fire and Miracles Ministries'),(r'every nation','T','Every Nation'),(r'bread of life','T','Bread of Life Christian Church'),(r'river church|grace church|spirit','T',''),
 (r'efk[a]?s|faapotopotoga|congregational christian church of samoa|\bcccs\b|ekalesia kelisiano','K','Congregational Christian Church of Samoa'),(r'\bcccas\b|american samoa','K','Congregational Christian Church in American Samoa'),(r'\blms\b|london missionary','K','LMS Pasefika (Congregational, London Missionary Society heritage)'),(r'tuvalu','K','Church of Tuvalu'),(r'kiribati','K','Kiribati Uniting Church'),(r'cook islands christian church|\bccic\b|ekalesia kuki','K','Cook Islands Christian Church'),(r'ekalesia niue|niue','K','Ekalesia Kerisiano Niue'),(r'congregational','K','Congregational'),
 (r'siasi \'?o tonga hou|church of tonga','G','Church of Tonga'),(r'free (church of )?tonga|siasi tonga tau[ée]ia|free church','G','Free Church of Tonga'),(r'uesiliana|siasi uesiliana|free wesleyan|fakalotofale|wesleyan church of tonga|vahefonua','G','Methodist Church of New Zealand (Vahefonua Tonga)'),(r'methodist church (of )?samoa|samoan methodist|lotu toga|ekalesia metotisi','G','Methodist Church of Samoa'),(r'wesleyan methodist','G','Wesleyan Methodist Church of New Zealand'),(r'methodist|wesley','G','Methodist Church of New Zealand'),
 (r'co-?operating|union (parish|church)|uniting','P','Co-operating parish'),(r'presbyterian|\bpic\b|p\.i\.c|pacific islanders\'? (presbyterian|congregational)|st andrew\'?s? first','P','Presbyterian Church of Aotearoa New Zealand'),(r'reformed','V','Reformed Churches of New Zealand'),
 (r'baptist','B','Baptist Churches of New Zealand'),(r'lutheran','L','Lutheran Church of New Zealand'),(r'salvation army','S','Salvation Army'),(r'adventist|\bsda\b','A','Seventh-day Adventist Church'),
 (r'tongan orthodox|',None,None),(r'russian orthodox','O','Russian Orthodox Church'),(r'serbian orthodox','O','Serbian Orthodox Church'),(r'greek orthodox','O','Greek Orthodox Church'),(r'coptic','O','Coptic Orthodox Church'),(r'antiochian','O','Antiochian Orthodox Church'),(r'romanian orthodox','O','Romanian Orthodox Church'),(r'ethiopian','O','Ethiopian Orthodox Tewahedo Church'),(r'eritrean','O','Eritrean Orthodox Tewahedo Church'),(r'armenian','O','Armenian Apostolic Church'),(r'malankara|indian orthodox|jacobite|syriac','O','Malankara or Syriac Orthodox'),(r'mar thoma','O','Mar Thoma Syrian Church'),
 (r'syro[- ]malabar','C','Syro-Malabar Catholic Church'),(r'anglican|cathedral of the holy trinity|st matthew-in-the-city','E','Anglican Church in Aotearoa, New Zealand and Polynesia'),
 (r'brethren|gospel hall|gospel chapel','M','Brethren (assembly)'),(r'church of the nazarene|nazarene','V','Church of the Nazarene'),(r'church of christ','V','Churches of Christ'),(r'christian (and|&) missionary alliance|\bcma\b','V','Christian and Missionary Alliance'),(r'evangelical','V','Evangelical'),(r'\bcalvary chapel','V','Calvary Chapel')]
NET=[n for n in NET if n[1]]
FIX={}
def family(n,den=''):
    s=n.lower()
    if s in FIX: return FIX[s]
    if den in DEN and den not in('nondenominational','evangelical_non-denominational'): return DEN[den]
    for rx,f,_ in NET:
        if re.search(rx,s): return f
    if re.search(r'orthodox',s): return 'O'
    if re.search(r'catholic|our lady|sacred heart|immaculate|blessed sacrament|st patrick|mary help|holy cross|holy family|st joseph|st therese|st theresa|st anne|st francis xavier|christ the king|assumption|good shepherd|st benedict|st mary',s) and not re.search('anglican|methodist|presbyterian',s): return 'C'
    if re.search(r'pentecost|charismatic|revival|deliverance|miracle|holy ghost|anointed|tabernacle|kingdom|glory|praise|victory|overcomers|outpouring|harvest|fire',s): return 'T'
    return 'I'
def network(n,den,g):
    s=n.lower()
    for rx,f,nm in NET:
        if re.search(rx,s) and f==g and nm: return nm,'name'
    if den in DENN and DEN.get(den)==g: return DENN[den],'osm'
    if g=='C': return 'Catholic Church','name'
    return '',''
LANGS=[('Samoan',r'samoa|efks|faapotopotoga|ekalesia|lotu samoa|\bcccs\b|\bcccas\b'),('Tongan',r'tonga|siasi|fakalotofale|vahefonua|uesiliana'),('Cook Islands Māori',r'cook islands|kuki|\bccic\b'),('Niuean',r'niue'),('Fijian',r'fiji'),('Tuvaluan',r'tuvalu'),('Kiribati',r'kiribati'),('Māori',r'm[aā]ori|te hahi|hahi|whare karakia|te karaiti|rangatira'),
 ('Chinese',r'chinese|mandarin|cantonese|taiwan|華|中文'),('Korean',r'korean|한인|교회|hanin|onnuri|yoido|sarang'),('Japanese',r'japanese'),('Filipino',r'filipino|philippine|tagalog|iglesia filipina'),('Indian',r'indian|malayalam|tamil|hindi|telugu|kerala|punjabi|gujarati|mar thoma|syro[- ]malabar|malankara'),('Sri Lankan',r'sri lanka|sinhala'),('Indonesian',r'indonesia'),('Burmese or Myanmar',r'myanmar|burmese|karen|chin |zomi'),('Vietnamese',r'vietnam'),
 ('African',r'african|nigeria|ghana|congo|kenya|zimbabwe|redeemed christian church of god|\brccg\b|deeper life|christ apostolic|mountain of fire|church of pentecost|celestial'),('Arabic, Coptic or Middle Eastern',r'arabic|coptic|egyptian|antiochian|assyrian|iraqi|lebanese'),('Ethiopian or Eritrean',r'ethiopia|eritrea'),
 ('Russian or Eastern European',r'russian|ukrain|romanian|serbian|polish|croatian|slavonic'),('Greek',r'greek'),('Spanish or Latin American',r'spanish|latino|hispan|iglesia(?! filipina)|latin america'),('Brazilian or Portuguese',r'brazil|portugu|igreja'),('German',r'german|deutsch'),('Dutch',r'dutch'),('South African',r'south africa|afrikaans'),('Persian',r'persian|farsi|iranian')]
def langs(n): return [l for l,rx in LANGS if re.search(rx,n,re.I)]
GEN=re.compile(r"\b(the|church|of|and|in|parish|st|saint|saints|catholic|roman|chapel|auckland|nz|new zealand|community|centre|center|inc|incorporated|trust|board|charitable|anglican|presbyterian|methodist|baptist)\b",re.I)
def core(n): return re.sub(r'\s+',' ',GEN.sub(' ',re.sub(r"[^\w ]",' ',n.lower().replace('’',"'").replace("'s",'')))).strip()
def km(a,b,c,d): return math.hypot((a-c)*111.2,(b-d)*89.4)
drop=collections.Counter()
INST=re.compile(r'hospital|hospice|school|college|universit|convent|nursing|rest home|retirement|village chapel|chapel of rest|funeral|cemetery|crematorium|airport|prison|correction|barracks|retreat|monastery|seminary|kindergarten|marae\b|op shop|bookshop|library',re.I)
# ---------- OSM
osm=[]
for typ,i,la,lo,t in json.load(open(O+'osm_pow.json')):
    nm=(t.get('name') or t.get('name:en') or '').strip();den=t.get('denomination','')
    if not inco(la,lo): continue
    if t.get('religion') not in('christian',None,''): continue
    if den in('jehovahs_witness','mormon','latter-day_saints','christ_scientist','unitarian','quaker','spiritualist','new_apostolic','exclusive_brethren','plymouth_brethren','liberal_catholic','ratana','ringatu') or BAD.search(nm): drop['OSM: non-mainstream group']+=1;continue
    if t.get('religion') in(None,'') and not re.search(r'church|chapel|parish|cathedral|assembl|fellowship|gospel|baptist|methodist|presbyter|anglican|catholic|christ|ekalesia|efks|siasi|lotu|tabernacle',nm,re.I): drop['OSM: religion not tagged and name not a church']+=1;continue
    if t.get('disused') or t.get('abandoned') or t.get('historic')=='ruins' or re.search(r'^former |\(former\)|\bdisused\b',nm,re.I): drop['OSM: former or disused church']+=1;continue
    if not nm or nm.lower() in('chapel','church'): drop['OSM: no name']+=1;continue
    if INST.search(nm) and not re.search(r'\bparish\b',nm,re.I): drop['OSM: institutional chapel']+=1;continue
    g=family(nm,den);nw,nws=network(nm,den,g)
    osm.append(dict(n=nm,g=g,la=la,lo=lo,den=den,w=t.get('website') or t.get('contact:website') or '',a=' '.join(x for x in [t.get('addr:housenumber',''),t.get('addr:street','')] if x),z=t.get('addr:postcode',''),src='osm',nw=nw,nws=nws,used=False))
print('osm kept',len(osm))
# ---------- Overture (Meta / Foursquare places, via Overture Maps 2026-12-16)
c=duckdb.connect();ovr=[]
CHN=re.compile(r'church|chapel|parish|cathedral|assembl|fellowship|gospel|baptist|methodist|presbyter|anglican|catholic|ekalesia|efks|siasi|lotu|tabernacle|congregation|wesley|adventist|salvation army|pentecost|c3|hillsong|vineyard|elim|ministr',re.I)
for nm,cat,cf,ws,ad,st,la,lo in c.execute("select name,cat,confidence,websites,addresses,operating_status,la,lo from 'raw/ov.parquet'").fetchall():
    nm=(nm or '').strip()
    if cat not in('christian_place_of_worship','religious_organization','place_of_worship') or not nm: continue
    if st and st!='open': drop['Overture: marked closed']+=1;continue
    if not inco(la,lo): continue
    if BAD.search(nm): drop['Overture: non-mainstream group or other faith']+=1;continue
    if cf<0.6: drop['Overture: confidence below 0.6']+=1;continue
    if cat!='christian_place_of_worship' and not CHN.search(nm) and not re.search(r'[\uac00-\ud7a3\u4e00-\u9fff]',nm): drop['Overture: not named as a church']+=1;continue
    if INST.search(nm) or re.search(r'trust|ministries international|foundation|society|office|shop|store|cafe|camp\b|radio|bible college|mission(?! church)',nm,re.I) and not re.search(r'church|parish|chapel',nm,re.I): drop['Overture: institution, office or ministry, not a congregation']+=1;continue
    g=family(nm);nw,nws=network(nm,'',g)
    a=(ad[0].get('freeform') or '') if ad else '';z=(ad[0].get('postcode') or '') if ad else ''
    ovr.append(dict(n=nm,g=g,la=la,lo=lo,den='',w=(ws or [''])[0] or '',a=a,z=z,src='ov',nw=nw,nws=nws,used=False))
print('overture kept',len(ovr))
# join Overture onto OSM: same family-compatible, within 150 m with similar name, or within 40 m
def compat(g1,g2): return g1==g2 or 'I' in(g1,g2) or {g1,g2}<=set('PGEK')
pts=[]
for o in ovr:
    best=None
    for s in osm:
        d=km(o['la'],o['lo'],s['la'],s['lo'])
        if d>0.15 or not compat(o['g'],s['g']): continue
        sc=fuzz.token_set_ratio(core(o['n']),core(s['n'])) if core(o['n']) and core(s['n']) else 0
        if (sc>=70 or d<0.04) and (best is None or sc-100*d>best[0]): best=(sc-100*d,s)
    if best:
        s=best[1];s['ov']=1;s['w']=s['w'] or o['w'];s['a']=s['a'] or o['a'];s['z']=s['z'] or o['z']
        if s['g']=='I' and o['g']!='I': s['g']=o['g'];s['nw'],s['nws']=o['nw'],o['nws']
        drop['Overture: joined to an OpenStreetMap church']+=1
    else:
        if any(km(o['la'],o['lo'],p['la'],p['lo'])<0.05 and core(o['n'])==core(p['n']) for p in pts): drop['Overture: duplicate']+=1;continue
        pts.append(o)
base=osm+pts
print('map points',len(base))
cong=[]
def match(la,lo,g,nm,R):
    best=None
    for o in base:
        d=km(la,lo,o['la'],o['lo'])
        if d>R or not compat(g,o['g']): continue
        s=fuzz.token_set_ratio(core(nm),core(o['n'])) if core(nm) and core(o['n']) else 0
        if (s>=65 or d<0.06) and (best is None or s-60*d>best[0]): best=(s-60*d,o,d)
    return best
def add(n,g,la,lo,p,ti,dn,nw,nws,a='',z='',w='',R=0.3,ch=None):
    m=match(la,lo,g,n,R) if la is not None else None
    ev=''
    if m:
        o=m[1];o['used']=True;la,lo=o['la'],o['lo'];p='building';ev=o['src']+(('+ov' if o.get('ov') else ''))
        w=w or o['w'];a=a or o['a'];z=z or o['z']
    cong.append(dict(n=n,g=g,la=la,lo=lo,p=p,ti=ti,dn=dn,nw=nw,nws=nws,a=a,z=z,w=w,ev=ev,ch=ch))
# ---------- Catholic Diocese of Auckland
for x in json.load(open(W+'cath.json')):
    if x['la'] is None or not inco(x['la'],x['lo']): drop['Catholic: outside the Auckland Region or no map pin']+=1;continue
    nm=x['n'];parts=nm.split(',',1);nm2=(parts[1].strip()+', '+parts[0].strip()) if len(parts)==2 else nm
    if not re.search(r'church|cathedral|parish|chapel',nm2,re.I): nm2=nm2.split(',')[0]+' Catholic Church, '+parts[0].strip() if len(parts)==2 else nm2+' Catholic Church'
    add(nm2,'C',x['la'],x['lo'],'address','d','Catholic Diocese of Auckland (aucklandcatholic.org.nz parish Mass times list)','Catholic Church','directory',a=x['a'],w=x['w'],R=0.35)
# ---------- Anglican Diocese of Auckland
for x in json.load(open(W+'anglican.json')):
    if x['la'] is None or not inco(x['la'],x['lo']): drop['Anglican: outside the Auckland Region']+=1;continue
    if re.search(r'diocese of auckland$|college|school|house|centre$|office|vaughan park|selwyn|hostel',x['n'],re.I): drop['Anglican: office, college or centre']+=1;continue
    a=re.sub(r',?\s*New Zealand$','',x['d']).strip() if re.match(r'^\d',x['d'] or '') else ''
    add(x['n'],'E',x['la'],x['lo'],'address','d','Anglican Diocese of Auckland (aucklandanglican.org.nz church map)','Anglican Church in Aotearoa, New Zealand and Polynesia','directory',a=a,R=0.3)
nd=len(cong)
# ---------- Charities Register (Charities Services, open data): congregations only
ADDR=collections.defaultdict(list)
for pc,st,no,la,lo in json.load(open(O+'osm_addr.json')):
    ADDR[(st.lower(),no.lower())].append((pc,la,lo))
CONG=re.compile(r"church|parish|chapel|assembl(y|ies) of god|fellowship|congregation|ekalesia|efks|siasi|lotu|faapotopotoga|tabernacle|cathedral|\bkorean .*church|gospel hall",re.I)
NOTC=re.compile(r"school|college|kindergarten|pre-?school|early (childhood|learning)|childcare|op shop|foundation|scholarship|property|cemetery|camp\b|youth|radio|publish|bible society|hospital|social service|counsell|music|choir|conference|union of|council of|national|district|synod|mission(ary)? society|fund\b|endowment|retirement|village|housing|museum|heritage|restoration|preservation|friends of|women'?s|men'?s|sports?\b|rugby|netball|pastoral care|chaplain|aged care|prison",re.I)
def geo(r):
    l1=(r.get('StreetAddressLine1') or '').strip();pc=(r.get('StreetAddressPostcode') or '').strip()
    m=re.match(r"^(?:(?:unit|flat|shop|level)\s*\w+[,/ ]+)?(\d+[a-zA-Z]?)(?:[-/]\d+[a-zA-Z]?)?\s+(.+?)$",l1,re.I)
    if not m: return None,l1,pc
    no=m.group(1).lower();st=re.sub(r'\s+',' ',m.group(2)).strip().lower()
    c=ADDR.get((st,no)) or []
    if not c: return None,l1,pc
    best=[x for x in c if x[0]==pc] or c
    return (best[0][1],best[0][2]),l1,pc
SA2NAME=collections.defaultdict(list)
for f in A: SA2NAME[re.sub(r'\s+(north|south|east|west|central|central east|central west|north east|north west|south east|south west|[a-z]* ?(park|domain))$','',f['properties']['n'].lower())].append(f['properties'])
nch=0;chs=[]
for r in json.load(open('/tmp/akl/raw/charities_akl_rel.json')):
    nm=re.sub(r'\s+',' ',(r['Name'] or '')).strip()
    if not CONG.search(nm) or NOTC.search(nm): continue
    if BAD.search(nm): drop['Charity: non-mainstream group or other faith']+=1;continue
    if re.search(r'\b(new zealand|nz|aotearoa)\b',nm,re.I) and not re.search(r'parish|congregation|\b(of|in) [A-Z][a-z]+ (Parish|Branch)|branch|[A-Z][a-z]+ church$',nm) and not re.search(r'\b(auckland|manukau|otahuhu|otara|mangere|papatoetoe|manurewa|henderson|onehunga|ponsonby|grey lynn|avondale|glen innes|panmure|mt|mount|north shore|takapuna|papakura|pukekohe|howick|botany|east tamaki|new lynn|kelston|ranui|massey|glenfield|albany|orewa|grafton|newton|mt albert|mt roskill|epsom|remuera|ellerslie|penrose|sandringham|blockhouse|te atatu|glen eden|titirangi|swanson|waitakere|flat bush|takanini|clendon|wiri|weymouth|favona|ōtāhuhu|ōtara|māngere|ōnehunga)\b',nm,re.I): drop['Charity: national or regional body']+=1;continue
    nm=re.sub(r'\s*(charitable trust|trust board|trust|incorporated|inc\.?|society)\s*$','',nm,flags=re.I).strip(' -,')
    if not nm: continue
    pt,l1,pc=geo(r);g=family(nm);nw,nws=network(nm,'',g)
    dn='Charities Register (Charities Services, Department of Internal Affairs), registration '+r['CharityRegistrationNumber']
    m=match(pt[0],pt[1],g,nm,0.25) if pt else None
    if not m:
        # name match anywhere within 2 km of the address suburb is too loose; only exact name near the point
        pass
    if m:
        o=m[1]
        if o['used']:
            # the point is already a listed church: record the charity as evidence on that church
            for c in cong:
                if c['ev'] and abs(c['la']-o['la'])<1e-9 and abs(c['lo']-o['lo'])<1e-9: c.setdefault('chn',r['CharityRegistrationNumber']);break
            drop['Charity: same church as a list entry']+=1;continue
        o['used']=True
        g2=o['g'] if o['g']!='I' else g;nw2,nws2=(o['nw'],o['nws']) if o['nw'] else (nw,nws)
        cong.append(dict(n=o['n'],g=g2,la=o['la'],lo=o['lo'],p='building',ti='c',dn=dn,nw=nw2,nws=nws2,a=o['a'],z=o['z'],w=o['w'] or (r.get('WebSiteURL') or ''),ev=o['src']+(('+ov' if o.get('ov') else '')),ch=r['CharityRegistrationNumber'],legal=r['Name'].strip()))
        nch+=1;continue
    # charity not on a map: place at the middle of its SA2 (address may be a home), only if its address could be placed in Auckland
    if pt and inco(*pt):
        ar=area(*pt)
        if ar:
            chs.append(dict(n=nm,g=g,la=pt[0],lo=pt[1],p='area',ti='c',dn=dn,nw=nw,nws=nws,a='',z='',w=r.get('WebSiteURL') or '',ev='',ch=r['CharityRegistrationNumber'],legal=r['Name'].strip()));continue
    drop['Charity: congregation not on any map and address not found']+=1
print('charities joined to map points',nch,'charities placed by area',len(chs))
# charity-only rows: skip if a same-family map church with a similar name sits within 1.5 km (likely the same congregation)
for c in chs:
    near=[o for o in base if km(c['la'],c['lo'],o['la'],o['lo'])<1.5 and compat(c['g'],o['g']) and fuzz.token_set_ratio(core(c['n']),core(o['n']))>=85]
    if near: drop['Charity: similar-named map church within 1.5 km']+=1;continue
    cc=core(c['n'])
    if len(cc)>=4 and any(compat(c['g'],x['g']) and fuzz.ratio(cc,core(x['n']))>=90 for x in cong+base): drop['Charity: same name as a church already listed elsewhere in Auckland']+=1;continue
    cong.append(c)
# ---------- map-only points
for o in base:
    if o['used']: continue
    if any(km(o['la'],o['lo'],c['la'],c['lo'])<0.06 and compat(c['g'],o['g']) for c in cong[:nd] if c['la'] is not None): drop['Map point next to a listed church']+=1;continue
    cong.append(dict(n=o['n'],g=o['g'],la=o['la'],lo=o['lo'],p='building',ti='s',dn='',nw=o['nw'],nws=o['nws'],a=o['a'],z=o['z'],w=o['w'],ev=o['src']+(('+ov' if o.get('ov') else '')),ch=None))
# ---------- dedupe: same core name within 300 m
out=[]
for c in cong:
    if any(core(c['n'])==core(o['n']) and core(c['n']) and km(c['la'],c['lo'],o['la'],o['lo'])<0.3 for o in out): drop['duplicate listing']+=1;continue
    out.append(c)
cong=out
WEB=json.load(open(W+'webden.json')) if __import__('os').path.exists(W+'webden.json') else {}
WEBFIX={'http://www.daghewardmills.org/':['T','Lighthouse Chapel International']}
for c in cong:
    h=WEBFIX.get(c['w']) or WEB.get(c['w'])
    if c['g']=='I' and h: c['g'],c['nw'],c['nws']=h[0],h[1],'website'
APROPS={f['properties']['id']:f for f in A}
for c in cong:
    a=area(c['la'],c['lo']);c['sa']=a['id'] if a else '';c['b']=a['b'] if a else '';c['nt']=a['n'] if a else ''
    c['fm']=FN[c['g']];c['L']=langs(c['n']+' '+(c.get('legal') or ''))
    if c['p']=='area' and a:
        pt=shape(APROPS[a['id']]['geometry']).representative_point();c['la'],c['lo']=round(pt.y,5),round(pt.x,5)
    c['t']={'C':'Catholic','O':'Orthodox and Eastern'}.get(c['g'],'Protestant and other')
print('churches',len(cong),collections.Counter(c['ti'] for c in cong),collections.Counter(c['ev'] for c in cong))
print(collections.Counter(c['fm'] for c in cong).most_common())
print(collections.Counter(c['p'] for c in cong))
print('with network',sum(1 for c in cong if c['nw']))
print(drop)
# privacy: no phone numbers in addresses copied from church lists
for c in cong:
    if c.get('a'):
        c['a']=re.sub(r'\s*\b(Ph|Phone|Tel)\b.*$','',c['a']).strip(' ,')
        c['a']=re.sub(r'\b(Rd|St|Ave|Road|Street)([A-Z])',r'\1 \2',c['a'])
json.dump(dict(fam=FAM,cong=cong,drop=dict(drop)),open(W+'churches.json','w'),ensure_ascii=False)
