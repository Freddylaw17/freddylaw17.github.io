# Churches for Metro Manila: Catholic = GCatholic parish/shrine/cathedral/quasi-parish entries of the 8 dioceses;
# other churches = OpenStreetMap + Overture Maps places (2026-12-16), classified by name, OSM tag and website, de-duplicated.
import re,json,glob,pickle,unicodedata,collections,math
import pandas as pd
from shapely.geometry import shape,Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
W='/tmp/mn/work/';R='/tmp/mn/raw/'
A=json.load(open(W+'areas.json'))['features'];NCR=unary_union([shape(f['geometry']) for f in A]);NCRb=NCR.buffer(0.0005)
def norm(s):
    s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().upper()
    return re.sub(r'\s+',' ',re.sub(r'[^A-Z0-9 ]',' ',s)).strip()
# ---------- Catholic (GCatholic)
def v(t,e):
    i=ord(t[e]);return (i+205)>>2 if i<48 else i-48-(i>64)*7-(i>96)*6
def dec(t): return ((v(t,0)<<18)+(v(t,1)<<12)+(v(t,2)<<6)+v(t,3))/4e4-90,((v(t,4)<<18)+(v(t,5)<<12)+(v(t,6)<<6)+v(t,7))/4e4-180
DIO={'mani':'Archdiocese of Manila','cuba0':'Diocese of Cubao','kalo1':'Diocese of Kalookan','nova3':'Diocese of Novaliches','para9':'Diocese of Parañaque','pasi0':'Diocese of Pasig','anti4':'Diocese of Antipolo','malo0':'Diocese of Malolos','phil2':'Military Ordinariate of the Philippines'}
TYP={'c1':'Parish church','c3':'Shrine','c4':'Chapel or quasi-parish'}
cat=[];seen=set()
for k,dn in DIO.items():
    s=open(R+'gc_%s.html'%k).read()
    for code,typ,url,name,place in re.findall(r"\['([^']{8,10})','(c[^']*)','([^']*)','([^']*)','([^']*)'\]",s):
        if url in seen: continue
        seen.add(url);la,lo=dec(code)
        if not NCRb.contains(Point(lo,la)): continue
        parts=[re.sub(r'<[^>]+>','',p).strip() for p in name.split('<br>')]
        nm=parts[0];sub=' · '.join(parts[1:])
        cat.append(dict(n=nm,sub=sub,g='C',dn=dn,typ=TYP.get(typ[:2],'Church'),la=la,lo=lo,p='area' if code.endswith('.') else 'building',w='https://gcatholic.org'+url,ti='d',sk='gc',a='',osm='',ov=''))
print('catholic',len(cat),collections.Counter(c['dn'] for c in cat),collections.Counter(c['typ'] for c in cat))
# ---------- exclusions and families
X_NM=r'WORLD MISSION SOCIETY|HISTORIC SEVENTH|IGLESIA NI CRISTO|\bINC\b|LOKAL NG|\bLOCALE OF\b|JEHOVAH|KINGDOM HALL|SAKSI NI JEHOVA|LATTER.?DAY|\bLDS\b|MORMON|ANG DATING DAAN|DATING DAAN|MEMBERS CHURCH OF GOD|\bMCGI\b|CHURCH OF GOD INTERNATIONAL|KINGDOM OF JESUS CHRIST|QUIBOLOY|\bKOJC\b|UNITED PENTECOSTAL|\bUPC\b|\bUPCI\b|JESUS NAME|IN JESUS NAME|ONENESS|TRUE JESUS CHURCH|\bWMSCOG|MOTHER GOD|SHINCHEONJI|CHRISTIAN SCIENCE|UNIFICATION|WATAWAT NG LAHI|RIZALISTA|LAHING KAYUMANGGI|SUPREMO|CHURCH IN (MANILA|QUEZON|MAKATI|PASIG|CALOOCAN|TAGUIG|MANDALUYONG|PASAY|PARANAQUE|LAS PINAS|MUNTINLUPA|MARIKINA|VALENZUELA|MALABON|NAVOTAS|SAN JUAN|PATEROS)\b|LIVING STREAM|LOCAL CHURCH|SPIRITISTA|ESPIRITISTA|UNION ESPIRITISTA|CHRISTADELPHIAN|UNITARIAN|NEW APOSTOLIC|IGLESIA SA DIYOS ESPIRITU SANTO|INTERNATIONAL CHURCH OF CHRIST CONGREGATION|PHILIPPINE INDEPENDENT CATHOLIC CHURCH OF CHRIST|IGLESIA DE JESUCRISTO DE LOS SANTOS|SANTOS DE LOS ULTIMOS|LIGHT OF THE WORLD|LA LUZ DEL MUNDO|SOKA|BAHAI|BAHA I|\bISKCON|HARE KRISHNA|MOSQUE|MASJID|TEMPLE OF (BUDDHA|THE)|BUDDHIST|TAOIST|\bSIKH|GURDWARA|HINDU|SYNAGOGUE|\bMANDIR'
X_NA=r'MEMORIAL CHAPEL|MEMORIAL HOMES?|MEMORIAL SERVICES|FUNERA|PUNERARYA|PUNERARIA|COLUMBARIUM|CEMETERY|SEMENTERYO|MEMORIAL PARK|CREMATOR|\bSCHOOL\b|ACADEMY|\bCOLLEGE\b|UNIVERSITY|LEARNING CENT|DAY ?CARE|PRESCHOOL|KINDER|MONTESSORI|SEMINARY|BIBLE COLLEGE|BIBLE SCHOOL|THEOLOGICAL|BOOKSTORE|BOOK STORE|BOOKSHOP|PRINTING|FOUNDATION\b(?!.*CHURCH)|\bINC\.?$|CORPORATION|\bCORP\b|ENTERPRISE|TRADING|STORE\b|SHOP\b|CAFE\b|RESTAURANT|HOTEL|\bINN\b|DORMITORY|\bDORM\b|APARTMENT|CONDO|RESIDENCES|TOWER\b|BUILDING\b(?!.*CHURCH)|OFFICE\b|HEADQUARTERS|\bHQ\b|SECRETARIAT|COUNCIL|FEDERATION|\bASSOCIATION\b(?!.*CHURCH)|SOCIETY\b|CONVENT\b|MONASTERY|CARMEL|NOVITIATE|FORMATION HOUSE|RETREAT HOUSE|RETREAT CENTER|PASTORAL CENTER|PARISH OFFICE|PARISH HALL|RECTORY|\bCLINIC\b|HOSPITAL|MEDICAL|DENTAL|PHARMACY|DRUGSTORE|SALON|SPA\b|\bGYM\b|FITNESS|BAND\b|CHOIR\b|RADIO|\bTV\b|TELEVISION|STUDIO|PRODUCTION|MUSIC\b|PHOTOGRAPH|CATERING|EVENTS PLACE|EVENT VENUE|WEDDING|GARDEN\b|RESORT|PARKING|MALL\b|MARKET\b|CANTEEN|BAKERY|LAUNDRY|PRAYER MOUNTAIN|YOUTH CAMP|ORPHANAGE|HOME FOR THE AGED|CHILDREN S HOME|SHELTER|REHAB|DRUG REHAB|CHARITIES|CARITAS|EL SHADDAI|COUPLES FOR CHRIST|\bCFC\b|SINGLES FOR CHRIST|KIDS FOR CHRIST|YOUTH FOR CHRIST|LEGION OF MARY|KNIGHTS OF COLUMBUS|CURSILLO|NEOCATECHUMENAL|LIGHT OF JESUS|\bBLD\b|\bLINGKOD\b|CHARISMATIC RENEWAL|BIBLE SOCIETY|GIDEONS|CAMPUS CRUSADE|INTERVARSITY|NAVIGATORS|\bOMF\b|WORLD VISION|COMPASSION|SALVATION ARMY THRIFT|THRIFT|COMMISSARY|GROTTO|\bSTATUE\b|\bCROSS\b$|MONUMENT|MUSEUM|HISTORICAL MARKER|RUINS|PROPOSED|UNDER CONSTRUCTION|\bOLD\b.*SITE|FORMER\b|CLOSED|SAMAHAN|KAPISANAN|COOPERATIVE|MULTIPURPOSE'
FAM=[['C','Catholic','#b23a3a'],['E','Anglican, Episcopal and Aglipayan (IFI)','#7d3c98'],['O','Orthodox','#8a6d1f'],['W','Methodist, Wesleyan and Nazarene','#2e8b57'],['U','UCCP, Presbyterian and Reformed','#0f7c86'],['L','Lutheran','#3b6fb6'],['B','Baptist','#d2691e'],['F','Evangelical networks (CCF, Alliance, Brethren and others)','#6b8e23'],['G','Pentecostal and charismatic','#c2185b'],['D','Seventh-day Adventist','#5d4037'],['I','Evangelical, network not identified','#455a64']]
RULES=[
 ('C',r'ROMAN CATHOLIC|\bRC\b|CATHOLIC CHURCH|\bPARISH\b|PAROKYA|PARROQUIA|CATHEDRAL|BASILICA|\bSHRINE\b|DAMBANA|\bKAPILYA\b|CHAPEL OF (OUR LADY|SAINT|ST|SAN|STA|STO|THE (HOLY|MOST|SACRED|IMMACULATE|BLESSED))|\bSTO NINO\b|SANTO NINO|\bSAN [A-Z]|\bSTA [A-Z]|\bSTO [A-Z]|\bSANTA [A-Z]|\bSANTO [A-Z]|NUESTRA|OUR LADY|MOTHER OF PERPETUAL|BIRHEN|\bINA NG\b|NAZARENO|BLACK NAZARENE|QUIAPO|SACRED HEART|IMMACULATE|HOLY (FAMILY|CROSS|ROSARY|TRINITY PARISH|SPIRIT PARISH|CHILD)|SAINT [A-Z]+ (PARISH|CHAPEL|CHURCH)|\bST [A-Z]+ (PARISH|CHAPEL)|\bMARY\b|DIVINE MERCY|SANTISIMO|SANTISSIMO|BLESSED SACRAMENT|ADORATION CHAPEL|\bMISSION STATION\b|\bSAN\b|\bLORENZO RUIZ\b'),
 ('E',r'EPISCOPAL|ANGLICAN|AGLIPAY|IGLESIA FILIPINA INDEPENDIENTE|PHILIPPINE INDEPENDENT CHURCH|\bIFI\b|CATHEDRAL OF ST MARY AND ST JOHN|ST STEPHEN S PRO CATHEDRAL'),
 ('O',r'ORTHODOX'),
 ('D',r'ADVENTIST|SEVENTH DAY|\bSDA\b|IKAPITONG ARAW'),
 ('W',r'METHODIST|METODISTA|\bUMC\b|IEMELIF|EVANGELICA METODISTA|WESLEYAN|NAZARENE|FREE METHODIST|\bWESLEY\b'),
 ('U',r'\bUCCP\b|UNITED CHURCH OF CHRIST IN THE PHILIPPINES|PRESBYTERIAN|REFORMED|COVENANT REFORMED|CHRISTIAN REFORMED|IGLESIA EVANGELICA UNIDA'),
 ('L',r'LUTHERAN|LUTERANA'),
 ('B',r'BAPTIST|BAUTISTA|BAPTISTA|\bBBF\b|\bFBC\b'),
 ('G',r'ASSEMBL(Y|IES) OF GOD|\bAOG\b|FOURSQUARE|CHURCH OF GOD|IGLESIA DE DIOS|PENTECOST|JESUS IS LORD|\bJIL\b|VICTORY|EVERY NATION|BREAD OF LIFE|JESUS MIRACLE|WORD INTERNATIONAL|WORD FOR THE WORLD|\bCHRIST S COMMISSION OF GOD|\bPMCC\b|4TH WATCH|FOURTH WATCH|FULL GOSPEL|APOSTOLIC|CHARISMATIC|SPIRIT EMPOWERED|HOLY SPIRIT|ELIM\b|JESUS CHRIST THE SAVIOR|HIS LIFE|JESUS THE LIVING|\bLIFE CHURCH\b|CHRIST TO THE WORLD|ABUNDANT LIFE|NEW LIFE|LIVING WORD|TRIUMPHANT|KINGDOM\b|FIRE\b|REVIVAL|GLORY\b|MIRACLE|DELIVERANCE|PROPHETIC|HILLSONG|PROPHECY|CHRIST LIVING|CITY HARVEST|NEW COVENANT|UNITED EVANGELICAL CHURCH|GRACE COMMUNION|HIS SANCTUARY|TERRA|INTERNATIONAL ONE WAY|ONE WAY OUTREACH|KAPATIRANG|JESUS REIGNS|JESUS LIVES|JESUS SAVES|LIGHT OF THE NATIONS|CHRISTIAN WORSHIP CENTER|WORSHIP CENTER|PRAISE\b|HOSANNA|EL ROI|ROCK OF|HOUSE OF PRAYER|PRAYER HOUSE|TABERNACLE'),
 ('F',r'CHRIST S COMMISSION FELLOWSHIP|\bCCF\b|CHRISTIAN AND MISSIONARY ALLIANCE|\bC AND MA\b|\bCAMACOP\b|ALLIANCE|EVANGELICAL FREE|\bEFC\b|BRETHREN|GOSPEL HALL|BIBLE CHURCH|BIBLE FELLOWSHIP|BIBLE CHRISTIAN|CHURCH OF CHRIST\b|DISCIPLES OF CHRIST|CHRISTIAN CHURCH\b|GREENHILLS CHRISTIAN|UNION CHURCH|INTERNATIONAL BAPTIST|CHINESE CHRISTIAN|CHINESE GOSPEL|GOSPEL CHURCH|EVANGELICAL CHURCH|CONVENANT|SALVATION ARMY|NAVIGATORS|CROSSROAD|CHRIST CHURCH|CORNERSTONE|FAITH COMMUNITY|LIVING SPRINGS|CHRIST THE KING CHRISTIAN|UNITED CHRISTIAN CHURCH|GRACE (CHRISTIAN|BIBLE|GOSPEL|CHURCH)|LIGHTHOUSE|MISSION CHURCH|EVANGELICAL'),
]
CR=[(k,re.compile(p)) for k,p in RULES]
TAG={'roman_catholic':'C','catholic':'C','iglesia_ni_cristo':'X','jehovahs_witness':'X','mormon':'X','latter_day_saints':'X','ang_dating_daan':'X','dating_daan':'X','iglesia_filipina_independiente':'E','anglican':'E','episcopal':'E','greek_orthodox':'O','orthodox':'O','methodist':'W','united_methodist':'W','nazarene':'W','wesleyan':'W','presbyterian':'U','reformed':'U','united_church_of_christ':'U','lutheran':'L','baptist':'B','pentecostal':'G','assemblies_of_god':'G','full_gospel':'G','4th_Watch':'G','Jesus Is Lord':'G','seventh_day_adventist':'D','evangelical':'I','protestant':'I','born_again':'I','christian':'I','nondenominational':'I','ICOC':'X','iglesia_ni_kristo':'X'}
WEB=[(r'adventist','D'),(r'jil(church|worldwide)|jesusislord','G'),(r'victory\.org|everynation','G'),(r'ccf\.org','F'),(r'umc|methodist','W'),(r'uccp','U'),(r'baptist','B'),(r'aog|assemblies|agphil','G'),(r'foursquare','G'),(r'episcopal|anglican|ifi\.ph|aglipay','E'),(r'lutheran','L'),(r'cama|alliance','F'),(r'breadoflife','G'),(r'pmcc4thwatch','G'),(r'iglesianicristo|incmedia','X'),(r'lds\.org|churchofjesuschrist','X'),(r'jw\.org','X'),(r'mcgi|angdatingdaan','X')]
ISCH=re.compile(r'CHURCH|IGLESIA|SIMBAHAN|KAPILYA|CHAPEL|PARISH|FELLOWSHIP|CONGREGATION|ASSEMBLY|TABERNACLE|CATHEDRAL|BASILICA|SHRINE|GOSPEL|CHRIST|JESUS|LORD|GOD\b|BIBLE|WORSHIP|SANCTUARY|MINISTR|SAMBAHAN|BAPTIST|METHODIST|ADVENTIST|UCCP|PENTECOST|EVANGELICAL|ALLIANCE|VICTORY|CCF|JIL\b|BETHEL|ZION|EBENEZER|MARANATHA|EMMANUEL|IMMANUEL|SHALOM|HOSANNA|HALLELUJAH|GRACE|FAITH|HOPE|LOVE|LIGHT|KINGDOM|HARVEST|PRAISE|PRAYER|SPIRIT|HOLY|SAINT|\bST\b|\bSAN\b|\bSTA\b|\bSTO\b|NINO|NUESTRA|OUR LADY')
def fam(name,tag='',web=''):
    raw=name or '';t=norm(name)
    if TAG.get(tag)=='X' or re.search(X_NM,t): return 'X'
    if re.search(r'\bCHURCH OF CHRIST\b',t) and re.search(r'LOKAL|LOCALE|\bINC\b',t): return 'X'
    if '교회' in raw: return 'W' if '감리' in raw else 'U' if '장로' in raw else 'I'
    if re.search(r'THE FEAST\b|^FEAST\b|ASSISTANCE|REGISTRATION|LIVELIHOOD|YOUTH CENTER|CONTEMPLATIVE|SISTERS\b|FRANCISCAN|DOMINICAN|AUGUSTINIAN|JESUIT|SALESIAN|CLARETIAN|VINCENTIAN|ROGATIONIST|CONGREGATION OF THE|DAUGHTERS OF|MISSIONARIES OF|BROTHERS\b|FRIENDSHIP HOME|NOVITIATE|SOCIAL APOSTOLATE|AUDITING|DEPARTMENT|CENTER FOR EVANGELIZATION|MEMORIAL CHAPEL|FUNERA|GROTTO|BULACAN|VIGAN|MARINDUQUE|ILOCOS|CAVITE|BATANGAS|LAGUNA|RIZAL PROVINCE|PAMPANGA|HEADQUARTERS|\bHQ\b|STUDIO|OFFICES?\b|SEMINARY|THEOLOGY HOUSE|INSTITUTE|SCHOOL|ACADEMY|COLLEGE\b',t): return 'XA'
    if re.search(r'JOHN THE BAPTIST|JUAN BAUTISTA|BLACK NAZARENE|NAZARENO|QUIAPO CHURCH|\bPARISH\b|PAROKYA|PARROQUIA|BASILICA|\bSHRINE\b|NUESTRA|OUR LADY|STO NINO|SANTO NINO|\bSAN [A-Z]|\bSTA [A-Z]|\bSTO [A-Z]|\bSANTA [A-Z]|\bSANTO [A-Z]|IMMACULATE|SACRED HEART|DIVINE MERCY|BLESSED SACRAMENT|MOTHER OF PERPETUAL|^ST [A-Z]|^SAINT [A-Z]|\bROMAN CATHOLIC|CATHOLIC CHURCH|\bKAPILYA\b|CHAPEL OF (OUR|SAINT|ST|SAN|STA|STO|THE HOLY|THE MOST|THE SACRED|THE IMMACULATE|THE BLESSED)',t) and not re.search(r'METHODIST|EPISCOPAL|ANGLICAN|UCCP|ADVENTIST|AGLIPAY|INDEPENDIENTE|\bIFI\b|BORN AGAIN|EVANGELICAL|FELLOWSHIP|MINISTR|BAPTIST CHURCH|LUTHERAN|PRESBYTERIAN|ALLIANCE|PENTECOST|JESUS IS LORD|VICTORY|CHRISTIAN CHURCH',t.replace('JOHN THE BAPTIST','')): return 'C'
    if re.search(r'SALVATION ARMY',t): return 'F'
    if re.search(r'CALVARY CHAPEL',t): return 'F'
    if re.search(r'^M?IBC\b|INTERNATIONAL BAPTIST|BAPTIST|\bSBC\b',t): return 'B'
    if re.search(r'EVANGELICAL FRIENDS|FRIENDS CHURCH',t): return 'F'
    if re.search(r'^C3\b|^COG\b|WORD FOR THE WORLD|EVERY NATION|^VICTORY\b',t): return 'G'
    k=next((k for k,r in CR if k!='C' and r.search(t)),None)
    if k and (not re.search(X_NA,t) or re.search(r'\bCHURCH\b|IGLESIA|CORPS\b',t)): return k
    if re.search(X_NA,t): return 'XA'
    if not ISCH.search(t) or len(t)<6: return 'XA'
    w=(web or '').lower()
    for p,kk in WEB:
        if re.search(p,w): return kk
    if tag in TAG: return TAG[tag]
    if CR[0][1].search(t) or re.search(r'CHAPEL|KAPILYA',t): return 'C'
    return 'I'
# ---------- OSM
o=pickle.load(open(W+'osm.pkl','rb'))
cand=[]
for typ,i,la,lo,t in o['pow']:
    rel=t.get('religion')
    if rel and rel!='christian': continue
    nm=t.get('name:en') or t.get('name') or ''
    if not nm or not NCR.contains(Point(lo,la)): continue
    if not rel and not ISCH.search(norm(nm)): continue
    w=t.get('website') or t.get('contact:website') or ''
    f=fam(nm,t.get('denomination',''),w)
    addr=' '.join(x for x in [t.get('addr:housenumber'),t.get('addr:street')] if x)
    cand.append(dict(n=nm,g=f,tag=t.get('denomination',''),la=la,lo=lo,w=w,a=addr,z=t.get('addr:postcode',''),src='osm',osm='%s%d'%(typ,i),ov='',p='building' if typ=='w' else 'building'))
print('osm cand',len(cand),collections.Counter(c['g'] for c in cand))
# ---------- Overture
ov=pd.read_parquet(R+'ov.parquet')
for _,r in ov.iterrows():
    nm=r['name'] or ''
    if not nm or (r['operating_status'] or '') in ('permanently_closed','temporarily_closed'): continue
    if not NCR.contains(Point(r['lo'],r['la'])): continue
    t=norm(nm)
    if r['cat']=='christian_place_of_worship':
        if r['confidence']<0.5: continue
    elif r['cat']=='religious_organization':
        if r['confidence']<0.6 or not re.search(r'CHURCH|IGLESIA|SIMBAHAN|PARISH|FELLOWSHIP|CONGREGATION|TABERNACLE|ASSEMBLY OF GOD|CHAPEL|KAPILYA|CATHEDRAL|SHRINE|WORSHIP CENT',t): continue
    else:
        if not re.search(r'CHURCH|IGLESIA|PARISH|CHAPEL',t): continue
    ws=list(r['websites']) if r['websites'] is not None else [];w=ws[0] if ws else ''
    ad=list(r['addresses']) if r['addresses'] is not None else [];a=(ad[0].get('freeform') or '') if ad else ''
    f=fam(nm,'',w)
    cand.append(dict(n=nm,g=f,tag='',la=r['la'],lo=r['lo'],w=w,a=a,z=(ad[0].get('postcode') or '') if ad else '',src='ov',osm='',ov=r['id'],p='listing',conf=float(r['confidence'])))
print('all cand',len(cand),collections.Counter(c['g'] for c in cand))
json.dump(dict(cat=cat,cand=cand),open(W+'cand.json','w'),ensure_ascii=False)
